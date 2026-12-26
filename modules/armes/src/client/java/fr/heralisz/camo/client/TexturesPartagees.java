package fr.heralisz.camo.client;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.platform.TextureUtil;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.logging.LogUtils;
import fr.heralisz.camo.HeraliszCamo;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.ResourceManager;
import net.minecraft.server.packs.resources.SimplePreparableReloadListener;
import net.minecraft.util.profiling.ProfilerFiller;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL12;
import org.lwjgl.opengl.GL30;
import org.lwjgl.system.MemoryUtil;
import org.slf4j.Logger;

import javax.annotation.Nullable;
import java.io.IOException;
import java.io.InputStream;
import java.nio.FloatBuffer;
import java.nio.IntBuffer;

/**
 * Les trois petites textures lues par tous les dessins des skins (24/12) : nuages, cellules et décor reflété par les métaux
 * ({@link CalculTextures}), calculées une fois par le jeu lui-même (aucun fichier à télécharger), à part, sur un fil lent ;
 * 3 Mo sur la carte graphique en tout. Une lecture y remplace des centaines d'opérations par pixel : c'est ce qui rend les
 * skins 5 à 15 fois moins lourds.
 * <p>
 * Tant qu'elles ne sont pas prêtes (une seconde environ, pendant la connexion), les skins s'affichent sans effet, comme quand
 * leur programme n'est pas encore fabriqué ({@link CamoShaders#get}). Gardées jusqu'à la fermeture du jeu : rien à refaire à
 * une reconnexion ni à un rechargement des ressources.
 * <p>
 * Une quatrième, la planche de dessins ({@link #PLANCHE} : plumes, maillons, fleurs, pochoirs... rangés en distance à leur
 * bord), est une image du mod (5 Mo sur la carte graphique) : lue au chargement des ressources ({@link Planche}), relue à
 * chaque rechargement. Seuls les programmes qui la lisent (« Sampler7 ») l'attendent ; sans elle, leurs skins restent sans effet.
 */
final class TexturesPartagees {
   private static final Logger LOG = LogUtils.getLogger();
   /** Textures (OpenGL) ; 0 : pas encore. Fil du rendu seulement. */
   private static int nuages, cellules, decor;
   /** Calcul fini, à envoyer à la carte graphique (déposé par le fil de calcul). */
   @Nullable
   private static volatile Calcul calcul;
   private static volatile boolean demande, echec;
   /** Planche de dessins : 1024 x 1024, 16 cases de 256 par canal (faite par modules/armes/outils/dessins_skins/planche.py). */
   private static final ResourceLocation PLANCHE = new ResourceLocation(HeraliszCamo.MODID, "textures/decor/dessins.png");
   /** Ses réductions s'arrêtent là : à 8 texels par case, au-delà les cases voisines se mélangeraient. */
   private static final int PLANCHE_NIVEAUX = 5;
   private static int planche;

   /** Résultat du calcul : deux textures de couleurs sur 10 bits et les niveaux du décor (du net au flou). */
   private record Calcul(float[] nuages, float[] cellules, float[][] decor, long ms) {
   }

   private TexturesPartagees() {}

   /** Lance le calcul s'il ne l'a jamais été (n'importe quel fil) : à l'arrivée des dessins du serveur. */
   static synchronized void preparer() {
      if (demande) {
         return;
      }
      demande = true;
      Thread fil = new Thread(() -> {
         long debut = System.nanoTime();
         try {
            float[] n = CalculTextures.nuages(), c = CalculTextures.cellules();
            float[][] d = CalculTextures.decor();
            calcul = new Calcul(n, c, d, (System.nanoTime() - debut) / 1_000_000L);
         } catch (RuntimeException | OutOfMemoryError ex) {
            echec = true;
            LOG.error("[Camos] textures des skins non calculées : les skins restent sans effet", ex);
         }
      }, "HeraliZ-textures-skins");
      fil.setDaemon(true);
      fil.setPriority(Thread.MIN_PRIORITY);
      fil.start();
   }

   /** Vrai si elles ne sont pas encore prêtes mais vont l'être. */
   static boolean attendues() {
      return decor == 0 && demande && !echec;
   }

   /** Vrai si les textures sont sur la carte graphique ; les y envoie dès que le calcul est fini (fil du rendu). */
   static boolean pretes() {
      if (decor != 0) {
         return true;
      }
      Calcul c = calcul;
      if (c == null) {
         preparer();
         return false;
      }
      calcul = null;
      long debut = System.nanoTime();
      int avant = GlStateManager._getInteger(GL11.GL_TEXTURE_BINDING_2D);
      nuages = couleurs(c.nuages(), CalculTextures.NUAGES);
      cellules = couleurs(c.cellules(), CalculTextures.CELLULES);
      decor = niveaux(c.decor());
      GlStateManager._bindTexture(avant);
      LOG.info("[Camos] textures des skins prêtes ({} ms de calcul à part, {} ms d'envoi)", c.ms(), (System.nanoTime() - debut) / 1_000_000L);
      return true;
   }

   /** Pose les textures pour le programme d'un skin : Sampler4 nuages, Sampler5 cellules, Sampler6 décor, Sampler7 dessins. */
   static void poser() {
      RenderSystem.setShaderTexture(4, nuages);
      RenderSystem.setShaderTexture(5, cellules);
      RenderSystem.setShaderTexture(6, decor);
      RenderSystem.setShaderTexture(7, planche);
   }

   /** Vrai si la planche de dessins est sur la carte graphique (fil du rendu). */
   static boolean planchePrete() {
      return planche != 0;
   }

   /**
    * Lecture de la planche de dessins au chargement des ressources (démarrage du jeu, F3+T, packs) : l'image se lit à part, le
    * fil du rendu ne fait que l'envoyer. Absente ou illisible : une erreur au journal, et la planche d'avant reste s'il y en a une.
    */
   static final class Planche extends SimplePreparableReloadListener<NativeImage> {
      @Override
      @Nullable
      protected NativeImage prepare(ResourceManager rm, ProfilerFiller profil) {
         try (InputStream in = rm.open(PLANCHE)) {
            return NativeImage.read(in);
         } catch (IOException | RuntimeException ex) {
            LOG.error("[Camos] planche de dessins des skins illisible ({}) : les skins qui s'en servent restent sans effet", PLANCHE, ex);
            return null;
         }
      }

      @Override
      protected void apply(@Nullable NativeImage image, ResourceManager rm, ProfilerFiller profil) {
         if (image == null) {
            return;
         }
         int avant = GlStateManager._getInteger(GL11.GL_TEXTURE_BINDING_2D);
         try (image) {
            if (planche == 0) planche = TextureUtil.generateTextureId();
            TextureUtil.prepareImage(NativeImage.InternalGlFormat.RGBA, planche, PLANCHE_NIVEAUX, image.getWidth(), image.getHeight());
            // lissée, avec ses réductions, bords tenus
            image.upload(0, 0, 0, 0, 0, image.getWidth(), image.getHeight(), true, true, true, false);
            GL30.glGenerateMipmap(GL11.GL_TEXTURE_2D);
         } finally {
            GlStateManager._bindTexture(avant);
         }
      }
   }

   private static int nouvelle(int bord, int niveauMax) {
      int id = TextureUtil.generateTextureId();
      GlStateManager._bindTexture(id);
      GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MIN_FILTER, GL11.GL_LINEAR_MIPMAP_LINEAR);
      GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MAG_FILTER, GL11.GL_LINEAR);
      GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_WRAP_S, bord);
      GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_WRAP_T, bord);
      GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL12.GL_TEXTURE_MAX_LEVEL, niveauMax);
      // réglages d'envoi laissés n'importe comment par le dernier envoi d'image du jeu
      GlStateManager._pixelStore(GL11.GL_UNPACK_ROW_LENGTH, 0);
      GlStateManager._pixelStore(GL11.GL_UNPACK_SKIP_PIXELS, 0);
      GlStateManager._pixelStore(GL11.GL_UNPACK_SKIP_ROWS, 0);
      GlStateManager._pixelStore(GL11.GL_UNPACK_ALIGNMENT, 4);
      return id;
   }

   /** Texture n x n de trois valeurs (0..1) sur 10 bits, qui se répète, avec ses niveaux réduits. */
   private static int couleurs(float[] v, int n) {
      int id = nouvelle(GL11.GL_REPEAT, 31 - Integer.numberOfLeadingZeros(n));
      IntBuffer b = MemoryUtil.memAllocInt(n * n);
      try {
         for (int i = 0; i < n * n; i++) {
            b.put(i, dixBits(v[i * 3]) | dixBits(v[i * 3 + 1]) << 10 | dixBits(v[i * 3 + 2]) << 20 | 3 << 30);
         }
         GL11.glTexImage2D(GL11.GL_TEXTURE_2D, 0, GL11.GL_RGB10_A2, n, n, 0, GL11.GL_RGBA, GL12.GL_UNSIGNED_INT_2_10_10_10_REV, b);
      } finally {
         MemoryUtil.memFree(b);
      }
      GL30.glGenerateMipmap(GL11.GL_TEXTURE_2D);
      return id;
   }

   private static int dixBits(float v) {
      return Math.max(0, Math.min(1023, Math.round(v * 1023.0F)));
   }

   /** Décor : un tableau de couleurs (au-delà de 1 : lumières) par niveau, du net au flou. */
   private static int niveaux(float[][] niveaux) {
      int id = nouvelle(GL12.GL_CLAMP_TO_EDGE, niveaux.length - 1);
      for (int l = 0; l < niveaux.length; l++) {
         int n = CalculTextures.DECOR >> l;
         FloatBuffer b = MemoryUtil.memAllocFloat(n * n * 3);
         try {
            b.put(0, niveaux[l], 0, n * n * 3);
            GL11.glTexImage2D(GL11.GL_TEXTURE_2D, l, GL30.GL_R11F_G11F_B10F, n, n, 0, GL11.GL_RGB, GL11.GL_FLOAT, b);
         } finally {
            MemoryUtil.memFree(b);
         }
      }
      return id;
   }
}
