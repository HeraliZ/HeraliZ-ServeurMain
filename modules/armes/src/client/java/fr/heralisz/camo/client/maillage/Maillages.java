package fr.heralisz.camo.client.maillage;

import com.mojang.blaze3d.shaders.Uniform;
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
import fr.heralisz.camo.client.CamoShaders;
import fr.heralisz.camo.client.PosMap;
import fr.heralisz.camo.decor.client.DecorRender;
import fr.heralisz.camo.mixin.RenderTypeAccessor;
import fr.heralisz.tactical.config.ServerConfig.DessinArmes;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.ShaderInstance;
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
 * de TaCZ : même ordre, même programme, même état. L'effet 3D d'un skin (CamoFx) relève ici ce qu'il lui faut, juste après le
 * dessin ({@link #copier}, {@link #centres}), et les autocollants la pose de ses pièces ({@link #relever}). Ce qui lit les
 * sommets au passage garde le chemin d'origine : icônes photographiées (IconesArmes), cartes de positions des skins (PosMap),
 * arme ouverte à l'écran de personnalisation (DecorPick).
 * <p>
 * Un modèle est mis à plat en fond à son premier dessin (l'image n'attend jamais, TaCZ dessine en attendant) et oublié quand
 * il n'a pas servi depuis 5 minutes ou que TaCZ l'a rechargé. Interrupteurs, pour revenir au dessin de TaCZ sans nouvelle
 * version : {@code [affichage] dessin_armes} (serveur) et {@code /dessinarmes} (joueur), voir {@link ReglageDessin}. Si une
 * erreur sort d'ici, une ligne au journal, TaCZ dessine l'arme dans la même image et ce modèle lui est laissé ({@link #abandonner}).
 */
@Mod.EventBusSubscriber(modid = HeraliszCamo.MODID, value = Dist.CLIENT)
public final class Maillages {
   private static final Logger LOG = LogUtils.getLogger();
   /** En dessous, rien à gagner : TaCZ choisi. */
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

      /** Rendus que TaCZ a remis à la fin de ce dessin (mains, accessoires, flamme, douilles) : combien, et n'en garder que les premiers. */
      int heralisz$delegues();

      void heralisz$oublierDelegues(int gardes);
   }

   /** Où en est un modèle : mis à plat en fond, puis rangé dans la carte graphique si elle place les sommets. */
   public static final class Suivi {
      @Nullable
      private volatile Maillage maillage;
      /** Le même avec toutes ses faces, si l'arme porte un skin à effet 3D ou des autocollants (voir {@link Maillage#construire}). */
      @Nullable
      private volatile Maillage complet;
      private boolean completDemande;
      @Nullable
      private EnvoiCarte.Modele carte;
      private long vuA;
      /** Plus servi depuis longtemps : à refaire au prochain dessin. */
      private boolean rendu;
      /** Une erreur est sortie de son dessin gardé : TaCZ le dessine, pour de bon (voir {@link #abandonner}). */
      private volatile boolean abandonne;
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

   /** Vrai si le serveur ou le joueur a demandé le dessin d'origine ({@link ReglageDessin}). */
   public static boolean origine() {
      return Duel.choix() == DessinArmes.ORIGINE;
   }

   // ------------------------------------------------------------------ dessin en cours (fil de rendu)

   @Nullable
   private static Suivi enCours;
   /** Maillage dessiné : celui du modèle, ou le complet pour un skin à effet 3D ou des autocollants. */
   private static Maillage choisi;
   /** Un modèle est en train d'être dessiné : un autre qui serait dessiné au milieu passe par TaCZ. */
   private static boolean occupe;
   /** La carte graphique place les sommets du modèle en cours (sinon le processeur). */
   private static boolean parLaCarte;
   private static int couleur, surcouche;
   private static int[] visibles = new int[128];
   private static int nbVisibles, nbSommets;
   /** Rendus que TaCZ avait déjà remis à la fin avant ce dessin. */
   private static int delegues;
   private static Matrix4f[] poses = new Matrix4f[0];
   private static Matrix3f[] normales = new Matrix3f[0];
   /** Pose du nœud : la sienne, ou celle de son parent quand il n'en a pas (SUITE, CONTENU_CHARGEUR). */
   private static Matrix4f[] posesDe = new Matrix4f[0];
   private static Matrix3f[] normalesDe = new Matrix3f[0];
   private static int[] lumieres = new int[0];
   /** Dernier parcours passé par chaque nœud : ceux de l'image en cours sont les pièces visibles. */
   private static int[] passages = new int[0];
   private static int passage;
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
      delegues = ((Porteur) modele).heralisz$delegues();
      try {
         parLaCarte = choisi == s.maillage && s.carte != null && Duel.carte(choisi);
         // comme getBuffer : ce qui attendait d'être dessiné part d'abord (peau du joueur, objet d'avant)
         source.endLastBatch();
         TARDIF.preparer(source, type);
         couleur = octet(r) | octet(g) << 8 | octet(b) << 16 | octet(a) << 24;
         surcouche = superposition;
         parcourir(choisi, 0, choisi.pieces.length, pile.last().pose(), pile.last().normal(), ctx, lumiere);
         if (DecorRender.actif()) relever(0, choisi.pieces.length);
      } catch (RuntimeException | LinkageError e) {
         // le dessin de TaCZ prend la suite ; si l'erreur vient d'une de ses fonctions, elle s'y reproduira comme avant
         abandonner(s, modele, source, type, e);
         return null;
      }
      enCours = s;
      return TARDIF;
   }

   /**
    * À la place de « endBatch » : dessine ce qui a été commencé. Les paramètres sont ceux de {@link #commencer} : si l'envoi
    * échoue, le modèle est redessiné sur-le-champ par le code de TaCZ.
    */
   public static void envoyer(BedrockModel modele, MultiBufferSource.BufferSource source, RenderType type, PoseStack pile, ItemDisplayContext ctx, int lumiere,
                              int superposition, float r, float g, float b, float a) {
      Suivi s = enCours;
      enCours = null;
      if (s != null) {
         try {
            dessiner(s, source, type);
            Duel.fin();
         } catch (RuntimeException | LinkageError e) {
            abandonner(s, modele, source, type, e);
            VertexConsumer tampon = source.getBuffer(type);
            for (BedrockPart p : modele.getShouldRender()) p.render(pile, ctx, tampon, lumiere, superposition, r, g, b, a);
            source.endBatch(type);
            return;
         }
         CamoFx.relever();
      }
      occupe = false;
   }

   /**
    * Filet contre l'imprévu : le modèle est laissé à TaCZ pour de bon (jusqu'à ce qu'il le recharge), une ligne au journal, et tout
    * est remis comme si rien n'avait commencé. Les rendus que ses fonctions avaient remis à la fin sont oubliés : TaCZ, qui
    * redessine dans la même image, les remettra lui-même.
    */
   private static void abandonner(Suivi s, BedrockModel modele, MultiBufferSource.BufferSource source, RenderType type, Throwable e) {
      s.abandonne = true;
      s.maillage = s.complet = null;
      StackTraceElement[] pile = e.getStackTrace();
      LOG.warn("[Armes] un modèle est laissé au dessin de TaCZ : {} ({})", e, pile.length > 0 ? pile[0] : "origine inconnue");
      enCours = null;
      if (TARDIF.finir()) source.endBatch(type);
      ((Porteur) modele).heralisz$oublierDelegues(delegues);
      occupe = false;
   }

   private static void dessiner(Suivi s, MultiBufferSource.BufferSource source, RenderType type) {
      if (nbSommets > 0) {
         int[] peau = couleur == -1 ? peau(type, choisi) : null;
         if (parLaCarte) EnvoiCarte.dessiner(type, s.carte, choisi, visibles, nbVisibles, nbSommets, couleur, surcouche, peau);
         else EnvoiProcesseur.dessiner(type, choisi, visibles, nbVisibles, nbSommets, couleur, surcouche, peau);
      }
      if (TARDIF.finir()) {
         source.endBatch(type);
      }
   }

   /**
    * Position au repos des coins du modèle ({@link PosMap#repos}) si ce rendu est un skin dont le programme sait la lire, sinon
    * null : le programme la cherche alors dans la carte de positions, comme sans maillage gardé.
    */
   @Nullable
   private static int[] peau(RenderType type, Maillage m) {
      CamoRenderType.Info info = CamoRenderType.info(type);
      if (info == null) {
         return null;
      }
      ShaderInstance programme = CamoShaders.get(info.shaderId());
      PosMap carte = programme == null || programme.getUniform(REPOS) == null ? null : PosMap.byGlId(info.posMap());
      return carte == null ? null : carte.repos(m.total);
   }

   /** Prévient le programme du skin (uniforme CamoRepos) que les coins portent leur position au repos ; à remettre à faux après le dessin. */
   static void repos(boolean oui) {
      ShaderInstance programme = RenderSystem.getShader();
      Uniform u = programme == null ? null : programme.getUniform(REPOS);
      if (u != null) u.set(oui ? 1 : 0);
   }

   private static final String REPOS = "CamoRepos";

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
      Maillage m = choisi;
      BedrockPart piece = chemin.get(chemin.size() - 1);
      int noeud = m.noeud(piece);
      if (noeud < 0 || m.sous[noeud] < SOMMETS_MIN) {
         return false;
      }
      occupe = true;
      delegues = ((Porteur) modele).heralisz$delegues();
      MultiBufferSource.BufferSource source = Minecraft.getInstance().renderBuffers().bufferSource();
      try {
         parLaCarte = m == s.maillage && s.carte != null && Duel.parLaCarte() && m.sous[noeud] >= SOMMETS_CARTE;
         source.endLastBatch();
         TARDIF.preparer(source, type);
         couleur = -1;
         surcouche = superposition;
         DEPART.set(pile.last().pose());
         DEPART_NORMALE.set(pile.last().normal());
         for (int i = 0; i < chemin.size() - 1; i++) placer(chemin.get(i), DEPART, DEPART_NORMALE);
         piece.visible = true;
         parcourir(m, noeud, m.fins[noeud], DEPART, DEPART_NORMALE, ctx, lumiere);
         if (DecorRender.actif()) relever(noeud, m.fins[noeud]);
         dessiner(s, source, type);
      } catch (RuntimeException | LinkageError e) {
         abandonner(s, modele, source, type, e);
         return false;
      }
      piece.visible = false;
      occupe = false;
      return true;
   }

   /** Autocollants et StatTrack : les pièces visibles et leur pose, dans l'ordre du dessin, à la place du relevé fait pièce par pièce chez TaCZ. */
   private static void relever(int premier, int fin) {
      Maillage m = choisi;
      // tout est fabriqué avant d'être donné : une erreur ici laisse TaCZ relever l'arme lui-même
      for (int k = 0; k < nbVisibles; k++) if (m.releves[visibles[k]] != null) m.releves[visibles[k]].bloc();
      for (int i = premier; i < fin; i++) {
         if (passages[i] != passage) continue;
         if (m.genres[i] == Maillage.PIECE && m.pieces[i].name != null) DecorRender.onOs(m.pieces[i].name, posesDe[i], normalesDe[i]);
         Maillage.Releve r = m.rangs[i] < 0 ? null : m.releves[m.rangs[i]];
         if (r != null) DecorRender.onBloc(r.bloc(), posesDe[i], normalesDe[i]);
      }
   }

   // ------------------------------------------------------------------ relevé du modèle qui vient d'être dessiné (CamoFx.relever)

   static Maillage choisi() {
      return choisi;
   }

   /** Faces des pièces visibles, sans surface comprises (maillage complet). */
   public static int faces() {
      return nbSommets / 4;
   }

   /** Même signature : même modèle, mêmes pièces visibles, donc mêmes faces dans le même ordre. */
   public static long signature() {
      long h = 0xcbf29ce484222325L ^ System.identityHashCode(choisi) ^ ((long) nbVisibles << 40);
      for (int k = 0; k < nbVisibles; k++) h = (h ^ visibles[k]) * 0x100000001B3L;
      return h;
   }

   /** Premier coin dessiné. */
   public static void premier(float[] p) {
      long a = EnvoiCarte.pose(visibles[0]);
      int v = choisi.debuts[visibles[0]] / 4 * Maillage.PAR_FACE + 7;
      float[] f = choisi.plat;
      for (int l = 0; l < 3; l++, a += 16) {
         p[l] = MemoryUtil.memGetFloat(a) * f[v] + MemoryUtil.memGetFloat(a + 4) * f[v + 1] + MemoryUtil.memGetFloat(a + 8) * f[v + 2] + MemoryUtil.memGetFloat(a + 12);
      }
   }

   /** Voir {@link EnvoiProcesseur#copier}. */
   public static void copier(float[] vues, float[] uv, float[] normales) {
      EnvoiProcesseur.copier(choisi, visibles, nbVisibles, vues, uv, normales);
   }

   /** Où retrouver ces faces (numéros croissants, dans l'ordre du dessin) aux images suivantes : pour {@link #centres}. */
   public static int[] reperer(int[] numeros) {
      int[] r = new int[numeros.length * 2];
      int k = 0, avant = 0;
      for (int i = 0; i < numeros.length; i++) {
         while (numeros[i] >= avant + choisi.nombres[visibles[k]] / 4) avant += choisi.nombres[visibles[k++]] / 4;
         r[i * 2] = visibles[k];
         r[i * 2 + 1] = (choisi.debuts[visibles[k]] / 4 + numeros[i] - avant) * Maillage.PAR_FACE;
      }
      return r;
   }

   /** Centre de ces faces à cette image. */
   public static void centres(int[] reperes, float[] vues) {
      EnvoiProcesseur.centres(choisi, reperes, vues);
   }

   /** Modèle prêt pour ce rendu, ou null : TaCZ le dessine (réglage, pas encore mis à plat, trop petit, abandonné...). */
   @Nullable
   private static Suivi pret(BedrockModel modele, RenderType type, ItemDisplayContext ctx) {
      boolean orne = DecorRender.actif();
      if (origine() || occupe || ctx == ItemDisplayContext.GUI || !RenderSystem.isOnRenderThread() || orne && DecorRender.photographiee()
         || !convient(type)) {
         return null;
      }
      Suivi s = suivi(modele);
      if (s.abandonne) {
         return null;
      }
      Maillage m = orne || CamoFx.effet(type) ? complet(s, modele) : s.maillage;
      if (m == null || m.nbSommets < SOMMETS_MIN || orne && !m.ornable) {
         return null;
      }
      choisi = m;
      if (s.carte == null && s.maillage == m && m.nbSommets >= SOMMETS_CARTE && Duel.carteUtile() && EnvoiCarte.preparer()) {
         try {
            envoyerModele(s, m);
         } catch (RuntimeException | LinkageError e) {
            // pas de place dans la carte graphique, par exemple : ce modèle reste à TaCZ
            s.abandonne = true;
            LOG.warn("[Armes] un modèle est laissé au dessin de TaCZ : {}", e.toString());
            return null;
         }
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
         enFond(() -> neuf.maillage = Maillage.construire(modele, false));
      }
      s.vuA = Util.getMillis();
      return s;
   }

   @Nullable
   private static Maillage complet(Suivi s, BedrockModel modele) {
      if (!s.completDemande) {
         s.completDemande = true;
         enFond(() -> s.complet = Maillage.construire(modele, true));
      }
      return s.complet;
   }

   private static void enFond(Runnable travail) {
      FOND.execute(() -> {
         try {
            travail.run();
         } catch (RuntimeException | LinkageError e) {
            // modèle inhabituel : TaCZ le dessine toujours lui-même
            LOG.warn("[Armes] modèle laissé au dessin de TaCZ", e);
         }
      });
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
      passage++;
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
         passages[i] = passage;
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
      passages = Arrays.copyOf(passages, t);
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
         if (s != null && s.vuA < limite && !s.abandonne) {
            // refait en fond s'il ressert
            s.maillage = s.complet = null;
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
