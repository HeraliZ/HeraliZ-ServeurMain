package fr.heralisz.camo.client.maillage;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.blaze3d.vertex.VertexFormat;
import com.mojang.logging.LogUtils;
import com.tacz.guns.client.model.FunctionalBedrockPart;
import com.tacz.guns.client.model.IFunctionalRenderer;
import com.tacz.guns.client.model.bedrock.BedrockModel;
import com.tacz.guns.client.model.bedrock.BedrockPart;
import fr.heralisz.camo.HeraliszCamo;
import fr.heralisz.camo.client.CamoFx;
import fr.heralisz.camo.client.CamoRenderType;
import fr.heralisz.camo.decor.client.DecorRender;
import fr.heralisz.camo.mixin.RenderTypeAccessor;
import fr.heralisz.tactical.config.ServerConfig.DessinArmes;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.fml.common.Mod;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.lwjgl.system.MemoryUtil;
import org.slf4j.Logger;

import javax.annotation.Nullable;
import java.lang.ref.WeakReference;
import java.nio.ByteBuffer;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.function.Function;

/**
 * Armes gardées toutes prêtes (24/12, images par seconde). TaCZ recalcule toute l'arme à chaque image, cube par cube, en
 * parcourant des milliers d'objets : 13 000 sommets en moyenne, 61 000 pour la plus lourde, et autant pour les accessoires et
 * les armes des autres joueurs. Ici ({@link Maillage}) le modèle est mis à plat une fois ; à chaque image il ne reste que la
 * pose des pièces nommées, puis le placement des sommets : par le processeur, en une boucle ({@link EnvoiProcesseur}, mêmes
 * appels à la carte graphique qu'avant), ou par la carte graphique ({@link EnvoiCarte}), selon le réglage ({@link Duel}).
 * <p>
 * Branché dans BedrockModel.render (BedrockModelFxMixin) et BedrockAttachmentModel.renderTempPart, à la place exacte du dessin
 * de TaCZ : même ordre, même programme, même état. Tout ce qui lit les sommets au passage garde le chemin d'origine : skins à
 * effet 3D (CamoFx), autocollants et StatTrack (DecorRender), icônes photographiées (IconesArmes), cartes de positions des
 * skins (PosMap).
 * <p>
 * Un modèle est mis à plat en fond à son premier dessin (l'image n'attend jamais, TaCZ dessine en attendant) et oublié quand
 * il n'a pas servi depuis 5 minutes ou que TaCZ l'a rechargé. Interrupteurs, pour revenir au dessin de TaCZ sans nouvelle
 * version : {@code [affichage] dessin_armes} (serveur) et {@code /dessinarmes} (joueur), voir {@link ReglageDessin}.
 */
@Mod.EventBusSubscriber(modid = HeraliszCamo.MODID, value = Dist.CLIENT)
public final class Maillages {
   private static final Logger LOG = LogUtils.getLogger();
   /** En dessous, rien à gagner : TaCZ dessine. */
   private static final int SOMMETS_MIN = 100;
   /** En dessous, l'envoi des poses à la carte graphique coûte autant que les sommets eux-mêmes : le processeur les place. */
   private static final int SOMMETS_CARTE = 600;
   /** Modèles envoyés à la carte graphique par image au plus (0,1 ms chacun). */
   private static final int ENVOIS_PAR_IMAGE = 2;
   private static final long OUBLI_MS = 300_000L;
   private static final int PLEINE_LUMIERE = LightTexture.pack(15, 15);

   /** Modèle TaCZ qui garde son maillage (mixin de BedrockModel). */
   public interface Porteur {
      @Nullable
      Suivi heralisz$suivi();

      void heralisz$suivre(@Nullable Suivi suivi);
   }

   /** Où en est un modèle : mis à plat en fond, puis rangé dans la carte graphique si elle place les sommets. */
   public static final class Suivi {
      @Nullable
      private volatile Maillage maillage;
      @Nullable
      private EnvoiCarte.Modele carte;
      private long vuA;
      /** Plus servi depuis longtemps : à refaire au prochain dessin. */
      private boolean rendu;
   }

   private record Garde(WeakReference<Suivi> suivi, EnvoiCarte.Modele carte) {
   }

   /** Modèles rangés dans la carte graphique (lien faible : un modèle rechargé par TaCZ s'en va). */
   private static final List<Garde> GARDES = new ArrayList<>();
   /** Modèles mis à plat (350 Ko chacun en moyenne). */
   private static final List<WeakReference<Suivi>> SUIVIS = new ArrayList<>();
   private static final ExecutorService FOND = Executors.newSingleThreadExecutor(r -> {
      Thread t = new Thread(r, "HeraliZ-armes-maillage");
      t.setDaemon(true);
      t.setPriority(Thread.NORM_PRIORITY - 1);
      return t;
   });
   private static int envois, ticks;
   @Nullable
   private static Boolean autreMoteur;

   private Maillages() {
   }

   // ------------------------------------------------------------------ dessin en cours (fil de rendu)

   @Nullable
   private static Suivi enCours;
   /** Un modèle est en train d'être dessiné : un autre qui serait dessiné au milieu passe par TaCZ. */
   private static boolean occupe;
   /** La carte graphique place les sommets du modèle en cours (sinon le processeur). */
   private static boolean parLaCarte;
   private static int couleur, surcouche;
   private static int[] visibles = new int[128];
   private static int nbVisibles, nbSommets;
   private static Matrix4f[] poses = new Matrix4f[0];
   private static Matrix3f[] normales = new Matrix3f[0];
   /** Pose du nœud : la sienne, ou celle de son parent quand il n'en a pas (SUITE, CONTENU_CHARGEUR). */
   private static Matrix4f[] posesDe = new Matrix4f[0];
   private static Matrix3f[] normalesDe = new Matrix3f[0];
   private static int[] lumieres = new int[0];
   private static final Quaternionf ROTATION = new Quaternionf();
   private static final Matrix4f DEPART = new Matrix4f();
   private static final Matrix3f DEPART_NORMALE = new Matrix3f();
   private static final PoseStack APPEL = new PoseStack();
   private static final Tardif TARDIF = new Tardif();

   /**
    * Début du dessin d'un modèle, à la place de « getBuffer » : ses pièces sont parcourues ici (fonctions de TaCZ comprises).
    * @return le tampon à donner à la suite de TaCZ, ou null : TaCZ dessine lui-même
    */
   @Nullable
   public static VertexConsumer commencer(BedrockModel modele, MultiBufferSource.BufferSource source, RenderType type, PoseStack pile, ItemDisplayContext ctx,
                                          int lumiere, int superposition, float r, float g, float b, float a) {
      Suivi s = pret(modele, type, ctx);
      if (s == null) {
         return null;
      }
      occupe = true;
      parLaCarte = s.carte != null && Duel.carte(s.maillage);
      // comme getBuffer : ce qui attendait d'être dessiné part d'abord (peau du joueur, objet d'avant)
      source.endLastBatch();
      TARDIF.preparer(source, type);
      couleur = octet(r) | octet(g) << 8 | octet(b) << 16 | octet(a) << 24;
      surcouche = superposition;
      Maillage m = s.maillage;
      parcourir(m, 0, m.pieces.length, pile.last().pose(), pile.last().normal(), ctx, lumiere);
      enCours = s;
      return TARDIF;
   }

   /** À la place de « endBatch » : dessine ce qui a été commencé. */
   public static void envoyer(MultiBufferSource.BufferSource source, RenderType type) {
      Suivi s = enCours;
      enCours = null;
      if (s != null) {
         dessiner(s, source, type);
         Duel.fin();
      }
      occupe = false;
   }

   private static void dessiner(Suivi s, MultiBufferSource.BufferSource source, RenderType type) {
      if (nbSommets > 0) {
         if (parLaCarte) EnvoiCarte.dessiner(type, s.carte, s.maillage, visibles, nbVisibles, nbSommets, couleur, surcouche, false);
         else EnvoiProcesseur.dessiner(type, s.maillage, visibles, nbVisibles, nbSommets, couleur, surcouche);
      }
      if (TARDIF.finir()) {
         source.endBatch(type);
      }
   }

   /**
    * Une pièce d'un modèle dessinée à part par TaCZ (BedrockAttachmentModel.renderTempPart : corps de lunette, anneau, verre),
    * avec l'état du moment (pochoir compris). Faux : TaCZ la dessine lui-même.
    * @param chemin de la racine du modèle à la pièce
    */
   public static boolean piece(BedrockModel modele, List<BedrockPart> chemin, RenderType type, PoseStack pile, ItemDisplayContext ctx, int lumiere, int superposition) {
      Suivi s = pret(modele, type, ctx);
      if (s == null) {
         return false;
      }
      Maillage m = s.maillage;
      BedrockPart piece = chemin.get(chemin.size() - 1);
      int noeud = m.noeud(piece);
      if (noeud < 0 || m.sous[noeud] < SOMMETS_MIN) {
         return false;
      }
      occupe = true;
      parLaCarte = s.carte != null && Duel.parLaCarte() && m.sous[noeud] >= SOMMETS_CARTE;
      MultiBufferSource.BufferSource source = Minecraft.getInstance().renderBuffers().bufferSource();
      source.endLastBatch();
      TARDIF.preparer(source, type);
      couleur = -1;
      surcouche = superposition;
      DEPART.set(pile.last().pose());
      DEPART_NORMALE.set(pile.last().normal());
      for (int i = 0; i < chemin.size() - 1; i++) placer(chemin.get(i), DEPART, DEPART_NORMALE);
      piece.visible = true;
      parcourir(m, noeud, m.fins[noeud], DEPART, DEPART_NORMALE, ctx, lumiere);
      dessiner(s, source, type);
      piece.visible = false;
      occupe = false;
      return true;
   }

   /** Modèle prêt pour ce rendu, ou null : TaCZ le dessine (réglage, pas encore mis à plat, trop petit, sommets à copier...). */
   @Nullable
   private static Suivi pret(BedrockModel modele, RenderType type, ItemDisplayContext ctx) {
      if (Duel.choix() == DessinArmes.ORIGINE || occupe || ctx == ItemDisplayContext.GUI || !RenderSystem.isOnRenderThread() || DecorRender.actif()
         || CamoFx.aCopier(type) || !convient(type)) {
         return null;
      }
      Suivi s = suivi(modele);
      Maillage m = s.maillage;
      if (m == null || m.nbSommets < SOMMETS_MIN) {
         return null;
      }
      if (s.carte == null && m.nbSommets >= SOMMETS_CARTE && Duel.carteUtile() && EnvoiCarte.preparer()) {
         envoyerModele(s, m);
      }
      return s;
   }

   /** Comme Minecraft et Embeddium : (int) (c * 255), tronqué. */
   private static int octet(float c) {
      return (int) (c * 255.0F) & 255;
   }

   /** Rendus en quadrilatères au format des entités, sans tri des faces : arme nue (cutout) et skins. */
   private static boolean convient(RenderType type) {
      if (type.format() != DefaultVertexFormat.NEW_ENTITY || type.mode() != VertexFormat.Mode.QUADS || ((RenderTypeAccessor) type).heralisz$trie()) {
         return false;
      }
      if (autreMoteur == null) {
         autreMoteur = ModList.get().isLoaded("oculus") || ModList.get().isLoaded("acceleratedrendering");
      }
      return !autreMoteur;
   }

   private static Suivi suivi(BedrockModel modele) {
      Porteur p = (Porteur) modele;
      Suivi s = p.heralisz$suivi();
      if (s == null || s.rendu) {
         Suivi neuf = new Suivi();
         p.heralisz$suivre(neuf);
         SUIVIS.add(new WeakReference<>(neuf));
         s = neuf;
         FOND.execute(() -> {
            try {
               neuf.maillage = Maillage.construire(modele);
            } catch (RuntimeException | LinkageError e) {
               // modèle inhabituel : TaCZ le dessine toujours lui-même
               LOG.warn("[Armes] modèle laissé au dessin de TaCZ", e);
            }
         });
      }
      s.vuA = Util.getMillis();
      return s;
   }

   /** Range les sommets du modèle dans la carte graphique (deux modèles au plus par image ; le processeur les place en attendant). */
   private static void envoyerModele(Suivi s, Maillage m) {
      if (envois >= ENVOIS_PAR_IMAGE) return;
      envois++;
      ByteBuffer sommets = m.sommets();
      try {
         s.carte = EnvoiCarte.ranger(sommets);
      } finally {
         MemoryUtil.memFree(sommets);
      }
      GARDES.add(new Garde(new WeakReference<>(s), s.carte));
   }

   // ------------------------------------------------------------------ parcours des pièces

   /**
    * Le parcours de TaCZ (BedrockPart.render, FunctionalBedrockPart.render), sans les sommets : pose et lumière de chaque
    * pièce visible, fonctions des pièces spéciales appelées dans le même ordre avec la même pose (mains, flamme, douilles,
    * accessoires, textes, pièces cachées selon les accessoires et les munitions).
    */
   private static void parcourir(Maillage m, int premier, int fin, Matrix4f pose, Matrix3f normale, ItemDisplayContext ctx, int lumiere) {
      if (poses.length < fin) agrandir(fin);
      nbVisibles = nbSommets = 0;
      int i = premier;
      while (i < fin) {
         BedrockPart p = m.pieces[i];
         int parent = m.parents[i];
         boolean racine = parent < premier;
         Matrix4f w = racine ? pose : posesDe[parent];
         Matrix3f n = racine ? normale : normalesDe[parent];
         int l = racine ? lumiere : lumieres[parent];
         byte genre = m.genres[i];
         if (genre == Maillage.CONTENU_CHARGEUR) {
            if (!p.visible) {
               i = m.fins[i];
               continue;
            }
         } else if (genre != Maillage.SUITE) {
            Function<BedrockPart, IFunctionalRenderer> f = m.fonctions[i] ? ((FunctionalBedrockPart) p).functionalRenderer : null;
            if (f == null && !p.visible) {
               i = m.fins[i];
               continue;
            }
            w = poses[i].set(w);
            n = normales[i].set(n);
            placer(p, w, n);
            if (p.illuminated) l = PLEINE_LUMIERE;
            if (f != null) {
               IFunctionalRenderer rendu = f.apply(p);
               if (rendu != null && genre != Maillage.CHARGEUR_BIS) {
                  APPEL.last().pose().set(w);
                  APPEL.last().normal().set(n);
                  rendu.render(APPEL, TARDIF, ctx, l, surcouche);
                  i = m.fins[i];
                  continue;
               }
               if (!p.visible) {
                  i = m.fins[i];
                  continue;
               }
            }
         }
         posesDe[i] = w;
         normalesDe[i] = n;
         lumieres[i] = l;
         int rang = m.rangs[i];
         if (rang >= 0) {
            EnvoiCarte.poser(rang, w, n, l);
            if (nbVisibles == visibles.length) visibles = Arrays.copyOf(visibles, nbVisibles * 2);
            visibles[nbVisibles++] = rang;
            nbSommets += m.nombres[rang];
         }
         i++;
      }
   }

   private static void agrandir(int n) {
      int avant = poses.length, t = Math.max(n, avant * 2);
      poses = Arrays.copyOf(poses, t);
      normales = Arrays.copyOf(normales, t);
      for (int k = avant; k < t; k++) {
         poses[k] = new Matrix4f();
         normales[k] = new Matrix3f();
      }
      posesDe = Arrays.copyOf(posesDe, t);
      normalesDe = Arrays.copyOf(normalesDe, t);
      lumieres = Arrays.copyOf(lumieres, t);
   }

   /** Même pose que BedrockPart.translateAndRotateAndScale (BedrockPartMixin) et que PoseStack, sans pile. */
   private static void placer(BedrockPart p, Matrix4f m, Matrix3f n) {
      m.translate(p.offsetX + p.x / 16.0F, p.offsetY + p.y / 16.0F, p.offsetZ + p.z / 16.0F);
      if (p.zRot != 0.0F || p.yRot != 0.0F || p.xRot != 0.0F) {
         ROTATION.rotationZYX(p.zRot, p.yRot, p.xRot);
         m.rotate(ROTATION);
         n.rotate(ROTATION);
      }
      Quaternionf q = p.additionalQuaternion;
      if (q.x != 0.0F || q.y != 0.0F || q.z != 0.0F || q.w != 1.0F) {
         m.rotate(q);
         n.rotate(q);
      }
      float x = p.xScale, y = p.yScale, z = p.zScale;
      if (x != 1.0F || y != 1.0F || z != 1.0F) {
         m.scale(x, y, z);
         if (x == y && y == z) {
            if (x > 0.0F) return;
            n.scale(-1.0F);
         }
         float f = 1.0F / x, g = 1.0F / y, h = 1.0F / z, k = Mth.fastInvCubeRoot(f * g * h);
         n.scale(k * f, k * g, k * h);
      }
   }

   /** Tampon donné aux fonctions de TaCZ : aucune des siennes n'y écrit ; si une autre le faisait, le vrai tampon s'ouvre alors. */
   private static final class Tardif implements VertexConsumer {
      private MultiBufferSource.BufferSource source;
      private RenderType type;
      @Nullable
      private VertexConsumer vrai;

      void preparer(MultiBufferSource.BufferSource source, RenderType type) {
         this.source = source;
         this.type = type;
         this.vrai = null;
      }

      /** Vrai si le vrai tampon a servi (à envoyer). */
      boolean finir() {
         boolean ouvert = this.vrai != null;
         this.vrai = null;
         return ouvert;
      }

      private VertexConsumer vrai() {
         if (this.vrai == null) this.vrai = this.source.getBuffer(this.type);
         return this.vrai;
      }

      @Override public void vertex(float x, float y, float z, float r, float g, float b, float a, float u, float v, int ov, int l, float nx, float ny, float nz) {
         this.vrai().vertex(x, y, z, r, g, b, a, u, v, ov, l, nx, ny, nz);
      }
      @Override public VertexConsumer vertex(double x, double y, double z) { this.vrai().vertex(x, y, z); return this; }
      @Override public VertexConsumer color(int r, int g, int b, int a) { this.vrai().color(r, g, b, a); return this; }
      @Override public VertexConsumer uv(float u, float v) { this.vrai().uv(u, v); return this; }
      @Override public VertexConsumer overlayCoords(int u, int v) { this.vrai().overlayCoords(u, v); return this; }
      @Override public VertexConsumer uv2(int u, int v) { this.vrai().uv2(u, v); return this; }
      @Override public VertexConsumer normal(float x, float y, float z) { this.vrai().normal(x, y, z); return this; }
      @Override public void endVertex() { this.vrai().endVertex(); }
      @Override public void defaultColor(int r, int g, int b, int a) { this.vrai().defaultColor(r, g, b, a); }
      @Override public void unsetDefaultColor() { this.vrai().unsetDefaultColor(); }
   }

   // ------------------------------------------------------------------ entretien

   @SubscribeEvent
   public static void onRenderTick(TickEvent.RenderTickEvent event) {
      if (event.phase != TickEvent.Phase.START) return;
      envois = 0;
      occupe = false;
   }

   /** Toutes les 5 s : réglages relus ; les modèles rechargés par TaCZ ou plus vus depuis 5 minutes sont oubliés. */
   @SubscribeEvent
   public static void onClientTick(TickEvent.ClientTickEvent event) {
      if (event.phase != TickEvent.Phase.END || ++ticks % 100 != 0) return;
      ReglageDessin.appliquer();
      long limite = Util.getMillis() - OUBLI_MS;
      SUIVIS.removeIf(w -> {
         Suivi s = w.get();
         if (s != null && s.vuA < limite) {
            // refait en fond s'il ressert
            s.maillage = null;
            s.rendu = true;
         }
         return s == null || s.rendu;
      });
      GARDES.removeIf(g -> {
         Suivi s = g.suivi().get();
         if (s != null && !s.rendu && s.carte == g.carte() && Duel.carteUtile()) return false;
         if (s != null && s.carte == g.carte()) s.carte = null;
         g.carte().liberer();
         return true;
      });
   }
}
