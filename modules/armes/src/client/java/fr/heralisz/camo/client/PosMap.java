package fr.heralisz.camo.client;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.platform.TextureUtil;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import com.tacz.guns.client.model.bedrock.BedrockModel;
import com.tacz.guns.client.model.bedrock.BedrockCube;
import com.tacz.guns.client.model.bedrock.BedrockCubeBox;
import com.tacz.guns.client.model.bedrock.BedrockCubePerFace;
import com.tacz.guns.client.model.bedrock.BedrockPart;
import fr.heralisz.camo.knife.KnifeType;
import net.minecraft.resources.ResourceLocation;
import org.joml.Vector3f;
import org.joml.Vector4f;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL12;
import org.lwjgl.opengl.GL30;
import org.lwjgl.system.MemoryUtil;

import javax.annotation.Nullable;
import java.nio.ShortBuffer;
import java.util.ArrayList;
import java.util.List;
import java.util.regex.Pattern;

/**
 * Carte de positions d'une arme : pour chaque texel de la texture de l'arme, la position 3D (au repos, normalisée
 * dans le repère de l'arme) du point du modèle qui l'utilise. Le shader y lit la position et calcule le camo :
 * la couleur ne dépend que de la position -> motif continu d'une pièce à l'autre, sur n'importe quelle arme.
 * RGB = position (x = le long de l'arme, vers le canon ; y = hauteur ; z = côté), divisée par la longueur de l'arme.
 * A = partie de l'arme : 1 corps, 0.75 chargeur, 0.5 canon (couteaux : 1 lame, 0.75 caoutchouc, 0.5 métal couleur, 0.42 métal noir,
 * 0.31 insert, 0.25 manche métal), 0 jamais camouflé (mains, balles, verres, pièces lumineuses), PLUS 2 x (id de face 1..8) :
 * les faces voisines sur la texture ont des id différents, le shader ne mélange au filtrage que les texels de la même face
 * (sinon les petites faces des modèles très détaillés, 4 texels de côté, prennent des positions fausses : points et rayures).
 * Le shader choisit selon le camo quelles parties il couvre (les skins simples laissent chargeur et canon d'origine).
 * <p>Pièces lumineuses ({@code *_illuminated}) : seules leurs faces de couleur vive ou presque blanche (ampoules, tubes, voyants)
 * gardent leur texture ; les faces ternes (boîtiers, vis, caches) prennent le camo, lues sur la vraie texture de l'arme.
 * Quand une face du corps partage ses texels avec une pièce exclue (UV réutilisées par le modèle), le corps l'emporte, sauf
 * sur les texels d'une face lumineuse vive (0.9.13 : Wonder Weapons du gunpack heraliz_wonder).
 * <p>Une carte d'arme se fait en trois temps (PosMapCache) : relevé du modèle sur le fil de rendu ({@link #relever}, seule
 * lecture du modèle TaCZ et de la texture), calcul sur le fil des cartes ({@link #preparer}, le gros du travail, rien de
 * Minecraft ni de TaCZ), envoi à la carte graphique sur le fil de rendu ({@link #televerser}).
 */
public final class PosMap {
   /** Pièces jamais camouflées (le camo suit aussi leurs enfants). */
   private static final Pattern EXCLUDE = Pattern.compile(
      "^(left|right|lefthand|righthand|lefthand_pos|righthand_pos)$|^bullet|762x|shell|muzzle_flash|glass|lens", Pattern.CASE_INSENSITIVE);
   /** Pièces lumineuses : candidates à l'exclusion, leur couleur décide (voir classerLumineuses). */
   private static final Pattern ILLUM = Pattern.compile("illuminated", Pattern.CASE_INSENSITIVE);
   /** Genres de quads : normal, exclu d'office (mains, balles, verres...), pièce lumineuse candidate. */
   static final byte K_NORMAL = 0, K_EXCLU = 1, K_LUMIERE = 2;
   /** Nombre d'id de face (alpha = partie + 2 x id, id 1..ID_MAX). */
   private static final int ID_MAX = 8;
   private static final Pattern MAG = Pattern.compile("(^|_)mag|magazine|clip|drum", Pattern.CASE_INSENSITIVE);
   private static final Pattern BARREL = Pattern.compile("barrel|muzzle|suppress|silenc|canon", Pattern.CASE_INSENSITIVE);
   private static final float BODY = 1.0F, MAGAZINE = 0.75F, BARREL_PART = 0.5F, NONE = 0.0F;
   /**
    * Carcasse de l'arme (Diamond : pavé de diamants) : pièces du corps nommées comme la carcasse (upper, lower, receiver,
    * body, frame, slide…) et leurs sous-pièces, sauf les petites pièces rapportées (détente, sûreté, rail, organes de
    * visée…) ; à défaut de noms, les pièces sans rôle entre l'avant de la crosse et l'arrière du garde-main, à hauteur du
    * haut du chargeur (carcasseParDefaut). Code 0.94 : reste « corps » pour tous les autres camos (seuil 0.9 du shader).
    * Même règle dans l'aperçu des camos (outils/apercu_camos/prep.py).
    */
   static final float RECEIVER = 0.94F;
   private static final Pattern RECEIVER_NAME = Pattern.compile(
      "^(upper|lower|receiver|upper_?receiver|lower_?receiver|body|gun_?body|upper_?body|lower_?body|frame|slide|slide_?base)\\d*$",
      Pattern.CASE_INSENSITIVE);
   private static final Pattern NOT_RECEIVER = Pattern.compile(
      "grip|stock|butt|cheek|sight|scope|rail|mount|carry|handle|trigger|safety|selector|switch|hammer|bolt|charg|release|catch|latch|lever"
         + "|pin|ping|screw|button|guard|gaurd|gas|barrel|muzzle", Pattern.CASE_INSENSITIVE);
   /**
    * Petites pièces rapportées et poignée (Diamond façon Call of Duty : elles restent en or jaune, le reste du corps prend le
    * pavé de diamants) : détente, sûreté, leviers, boutons, vis, culasse, levier d'armement, tube de crosse, bagues…
    * Code 0.97 : reste « corps » pour tous les autres camos (seuil 0.9 du shader). Même règle dans l'aperçu
    * (outils/apercu_camos/prep.py).
    */
   static final float ACCENT = 0.97F;
   private static final Pattern ACCENT_NAME = Pattern.compile(
      "grip|trigger|safety|selector|switch|hammer|bolt|charg|release|catch|latch|lever|(^|_)pin|ping|screw|button|buffer|deco|pull|ring",
      Pattern.CASE_INSENSITIVE);
   /**
    * Poignées (relief d'usinage du shader : grain antidérapant ; Diamond : en or comme les petites pièces). Code 0.985 :
    * « corps » pour les autres camos. En demi-précision dans la carte, 0.94 / 0.97 / 0.985 / 1 restent distincts (voir le
    * gabarit des camos). Même règle dans l'aperçu (prep.py).
    */
   static final float GRIP = 0.985F;
   private static final Pattern GRIP_NAME = Pattern.compile("grip", Pattern.CASE_INSENSITIVE);
   /** Rôle d'une pièce (hérité des parents) pour placer le pavé quand la carcasse n'est pas nommée. */
   static final byte R_NONE = 0, R_STOCK = 1, R_FRONT = 2, R_OTHER = 3;
   private static final Pattern STOCK_NAME = Pattern.compile("stock|butt", Pattern.CASE_INSENSITIVE);
   private static final Pattern FRONT_NAME = Pattern.compile(
      "handguard|hand_guard|^hg$|foregrip|fore_grip|forend|gas|barrel|muzzle|suppress|silenc", Pattern.CASE_INSENSITIVE);
   private static final Pattern OTHER_NAME = Pattern.compile("grip|sight|scope|carry|handle|rail|mount", Pattern.CASE_INSENSITIVE);
   /** Tube de crosse : une petite pièce sobre quelle que soit sa taille ({@link #frontiere}). */
   private static final Pattern BUFFER_NAME = Pattern.compile("buffer", Pattern.CASE_INSENSITIVE);
   /** « left », « right » : une main (un seul cube), sauf une vraie pièce de l'arme (garde-main, bipied). */
   private static final Pattern COTE_NAME = Pattern.compile("^(left|right)$", Pattern.CASE_INSENSITIVE);
   /**
    * Hauteur de l'axe du canon dans le repère d'une arme à feu (celle du M4A1), la même sur toutes les armes (24/12) : un dessin
    * posé sur la carcasse tombe au même endroit partout. Même valeur dans l'aperçu (prep.py) et camo_gabarit.fsh (rond()).
    */
   static final float AXE_CANON = 0.1134F;
   /**
    * Taille de la carte (bornée 256..1024, voir mapSize). Dans une face, la position varie linéairement avec les coordonnées de
    * texture et le filtrage la restitue exactement ; mais au bord d'une face, il mélange les texels de la face voisine sur la
    * texture : il faut donc que les faces couvrent plusieurs texels (FACE_TEXELS). Mémoire vidéo par carte : 256² 0,5 Mo,
    * 512² 2 Mo, 1024² 8 Mo (RGBA16F).
    */
   public static final int MIN_SIZE = 256, MAX_SIZE = 1024;
   /** Côté minimal visé (en texels) des petites faces de l'arme. */
   private static final float FACE_TEXELS = 6F;
   /**
    * Plafond de mémoire vidéo de toutes les cartes (armes, couteaux, sacs) : 256 Mo, soit 32 cartes 1024². Au-delà, les
    * nouvelles armes reprennent la taille plancher (texture déclarée) au lieu de grossir ; les cartes sont vidées au
    * rechargement des ressources.
    */
   private static final long VRAM_BUDGET = 256L << 20;
   private static final java.util.concurrent.atomic.AtomicLong VRAM = new java.util.concurrent.atomic.AtomicLong();

   private static final java.util.Map<Integer, PosMap> BY_GL = new java.util.concurrent.ConcurrentHashMap<>();

   public final int glId;
   /** Côté de la carte (texels). */
   public final int size;
   /** Position au repos et partie de chaque coin (voir {@link #coder}) ; null pour un sac. */
   @Nullable
   private final int[] repos;

   private PosMap(int glId, int size, @Nullable int[] repos) {
      this.glId = glId;
      this.size = size;
      this.repos = repos;
      BY_GL.put(glId, this);
      VRAM.addAndGet(bytes(size));
   }

   /**
    * Position au repos et partie de chaque coin des faces du modèle, dans l'ordre du relevé (faces vides comprises) : 2 entiers par
    * coin, à écrire à la place de la couleur et de la surcouche (toujours blanche et vide sur une arme) quand l'arme est dessinée
    * par le maillage gardé. Les dessins des skins la lisent là (uniforme CamoRepos) au lieu de la chercher dans la carte à chaque
    * pixel : 4 lectures et 80 opérations de moins, et une position juste jusqu'au bord des petites faces (24/12).
    * @param faces nombre de faces du modèle : null s'il ne correspond pas
    */
   @Nullable
   public int[] repos(int faces) {
      return this.repos != null && this.repos.length == faces * 8 ? this.repos : null;
   }

   /** Mémoire vidéo d'une carte de côté n (RGBA16F : 8 octets par texel). */
   static long bytes(int n) {
      return (long) n * n * 8;
   }

   /** Mémoire vidéo occupée par toutes les cartes (octets). */
   public static long vramUsed() {
      return VRAM.get();
   }

   @Nullable
   public static PosMap byGlId(int glId) {
      return BY_GL.get(glId);
   }

   /** Libère la carte (une seule fois, même si plusieurs modèles la partagent). */
   public void release() {
      if (BY_GL.remove(this.glId, this)) {
         VRAM.addAndGet(-bytes(this.size));
         SHARED.values().remove(this);
         RenderSystem.recordRenderCall(() -> TextureUtil.releaseTextureId(this.glId));
      }
   }

   /**
    * Un quadrilatère du modèle : 4 sommets (x, y, z, u, v), sa partie (0 = jamais camouflé), la partie qu'il aurait s'il
    * prenait le camo (pièces lumineuses ternes), son genre (K_NORMAL, K_EXCLU, K_LUMIERE), le rôle de sa pièce (R_*) et cette
    * pièce.
    */
   record Quad(float[][] v, float part, float alt, byte kind, byte role, Piece piece) {
      Quad(float[][] v, float part) {
         this(v, part, part, K_NORMAL, R_NONE, Piece.AUCUNE);
      }

      Quad avec(float part, float alt) {
         return new Quad(this.v, part, alt, this.kind, this.role, this.piece);
      }
   }

   /**
    * Une pièce nommée du modèle (ses cubes tournés, que TaCZ range à part sans nom, en font partie), son groupe (la pièce dont
    * elle tient sa partie : « barrel » et tout ce qu'elle porte), et s'il est un tube de crosse.
    */
   record Piece(int numero, int groupe, boolean tube) {
      static final Piece AUCUNE = new Piece(-1, -1, false);
   }

   /**
    * Cartes partagées entre modèles identiques : TaCZ charge un modèle par affichage, donc les 20 skins de couteaux (et les
    * variantes d'une même arme) ont chacun leur instance d'un même modèle. Même géométrie, mêmes UV, même rôle -> même carte.
    */
   private static final java.util.Map<Long, PosMap> SHARED = new java.util.concurrent.ConcurrentHashMap<>();

   /**
    * Relevé d'un modèle pour sa carte, fait sur le fil de rendu : quads au repos, bouches du canon, taille plancher et
    * empreinte de la forme. Ce sont des copies : le fil de calcul des cartes ne lit jamais le modèle ni la texture.
    */
   static final class Releve {
      final List<Quad> quads;
      final List<Vector3f> muzzles;
      /** Bout du canon (pièce « muzzle_flash », que TaCZ pose sur son axe), ou null. */
      @Nullable
      final Vector3f canon;
      @Nullable
      final KnifeType knife;
      /** Côté plancher de la carte (texture déclarée du modèle). */
      final int plancher;
      /** Empreinte de la forme : même empreinte, même carte (SHARED). */
      final long cle;

      private Releve(List<Quad> quads, List<Vector3f> muzzles, @Nullable Vector3f canon, @Nullable KnifeType knife, int plancher, long cle) {
         this.quads = quads;
         this.muzzles = muzzles;
         this.canon = canon;
         this.knife = knife;
         this.plancher = plancher;
         this.cle = cle;
      }
   }

   /** Carte calculée hors du fil de rendu, en attente d'envoi à la carte graphique. */
   static final class Preparee {
      final int n;
      @Nullable
      final int[] repos;
      /** Texels RGBA en demi-précision, hors du tas Java : libérés à l'envoi, ou si la carte est abandonnée. */
      @Nullable
      private ShortBuffer texels;

      private Preparee(int n, ShortBuffer texels, @Nullable int[] repos) {
         this.n = n;
         this.texels = texels;
         this.repos = repos;
      }

      /** Libère les texels (une seule fois). */
      void liberer() {
         ShortBuffer t = this.texels;
         this.texels = null;
         if (t != null) MemoryUtil.memFree(t);
      }
   }

   /**
    * Relevé du modèle, sur le fil de rendu (lecture du modèle TaCZ, et de sa texture si besoin).
    * @param texture texture de l'arme à feu (relue sur la carte graphique seulement si l'arme a des pièces lumineuses), ou
    *                null : pièces lumineuses exclues en entier
    */
   static Releve relever(BedrockModel model, @Nullable KnifeType knife, @Nullable ResourceLocation texture) {
      List<Quad> quads = new ArrayList<>();
      List<Vector3f> muzzles = new ArrayList<>();
      Parcours parcours = new Parcours(knife, quads, muzzles);
      PoseStack ps = new PoseStack();
      for (BedrockPart root : model.getShouldRender()) {
         walk(root, ps, BODY, BODY, K_NORMAL, R_NONE, Piece.AUCUNE, null, parcours);
      }
      if (knife != null && knife.cut > 0) {
         quads = cut(quads, knife);
      }
      if (knife == null && texture != null && aDesLumineuses(quads)) {
         // relecture de la texture : seulement pour les armes qui ont des pièces lumineuses (la plupart n'en ont pas)
         TexturePixels pixels = TexturePixels.lire(texture);
         if (pixels != null) {
            quads = classerLumineuses(quads, pixels);
         }
      }
      // couteaux : toujours la carte pleine. Les modèles ArkaniaZ déclarent une texture 64² / 128² mais leurs faces ont des UV
      // de fractions de pixel (textures réelles 2048-4096 px) : à 256², la moitié de la surface du Butterfly tombe sur des faces
      // de moins d'un texel -> positions et rôles mélangés entre faces voisines, finitions en taches (régression de la 0.9.9).
      return new Releve(quads, muzzles, knife == null ? parcours.canon : null, knife, knife != null ? MAX_SIZE : mapSize(model), shapeKey(quads, muzzles, knife));
   }

   /** Carte déjà envoyée pour cette forme (même géométrie, mêmes UV, même rôle), ou null. */
   @Nullable
   static PosMap partagee(long cle) {
      return SHARED.get(cle);
   }

   /** Calcul de la carte, sur le fil des cartes : rien de Minecraft ni de TaCZ n'y est lu, rien n'est envoyé à la carte graphique. */
   static Preparee preparer(Releve r) {
      return calculer(r.quads, r.muzzles, r.canon, r.knife, r.knife != null ? MAX_SIZE : mapSize(r.plancher, r.quads), null, 0, 0, r.knife == null ? Genre.ARME : Genre.COUTEAU);
   }

   /** Envoi d'une carte calculée (fil de rendu) ; elle sert ensuite à tous les modèles de même forme. Texels libérés dans tous les cas. */
   static PosMap televerser(Preparee p, long cle) {
      PosMap map = envoyer(p);
      SHARED.put(cle, map);
      return map;
   }

   private static PosMap envoyer(Preparee p) {
      try {
         ShortBuffer t = p.texels;
         if (t == null) throw new IllegalStateException("carte de positions déjà libérée");
         return new PosMap(upload(t, p.n), p.n, p.repos);
      } finally {
         p.liberer();
      }
   }

   /** Libère les cartes partagées qui resteraient (rechargement des ressources) ; celles déjà libérées ne bougent pas. */
   static void libererPartagees() {
      new ArrayList<>(SHARED.values()).forEach(PosMap::release);
      SHARED.clear();
   }

   private static boolean aDesLumineuses(List<Quad> quads) {
      for (Quad q : quads) {
         if (q.kind == K_LUMIERE && q.alt != NONE) return true;
      }
      return false;
   }

   /** Empreinte de ce qui détermine la carte : quads (positions, UV, rôle), bouches du canon, type de couteau. */
   private static long shapeKey(List<Quad> quads, List<Vector3f> muzzles, @Nullable KnifeType knife) {
      long h = mix(0xcbf29ce484222325L, knife == null ? -1 : knife.ordinal());
      for (Quad q : quads) {
         h = mix(mix(h, Float.floatToIntBits(q.part)), q.kind);
         for (float[] vx : q.v) {
            for (float f : vx) h = mix(h, Float.floatToIntBits(f));
         }
      }
      for (Vector3f m : muzzles) {
         h = mix(mix(mix(h, Float.floatToIntBits(m.x)), Float.floatToIntBits(m.y)), Float.floatToIntBits(m.z));
      }
      return mix(h, quads.size());
   }

   private static long mix(long h, int v) {
      h = (h ^ v) * 0x100000001b3L;
      return h ^ (h >>> 29);
   }

   /**
    * Carte d'un sac (BagCamo) : quads du modèle (x, y, z, u, v), coordonnées de texture ramenées à la texture du sac.
    * mask (mw x mh, 0 = pas de camo) : le tissu seul reçoit le camo ; boucles, têtes et visages d'animaux gardent leur texture.
    */
   static PosMap bakeQuads(List<Quad> quads, int n, @Nullable byte[] mask, int mw, int mh) {
      return envoyer(calculer(poserSac(quads, mask, mw, mh), List.of(), null, null, n, mask, mw, mh, Genre.SAC));
   }

   /** Milieu de la carcasse d'un fusil (M4A1) dans le repère de l'arme : posé au milieu du dos d'un sac. */
   private static final float SAC_X = -0.080F, SAC_Y = 0.075F;
   /** Largeur du dos d'un sac, en longueurs d'arme : la partie forte d'un dessin (soleil, trou noir, oeil) y tient en entier. */
   private static final float SAC_LARGEUR = 0.36F;
   /** Demi-épaisseur d'une carcasse : le dos du sac est le côté gauche de l'arme, l'avant son côté droit. */
   private static final float SAC_COTE = 0.03F;

   /**
    * Faces d'un sac dans le repère de l'arme (24/12). Les dessins sont composés pour une arme vue de côté : le dos du sac (z vers
    * l'extérieur, vu par ceux qui suivent le joueur) prend la place de ce côté, bouche à gauche, le milieu de la carcasse au milieu
    * du tissu ; textes et chiffres à l'endroit. Un étui de fusil, étroit, porte l'arme debout, bouche en haut. Aperçu : même
    * calcul, scripts de la refonte des skins (sac.py).
    */
   static List<Quad> poserSac(List<Quad> quads, @Nullable byte[] mask, int mw, int mh) {
      float x0 = Float.MAX_VALUE, x1 = -Float.MAX_VALUE, y0 = Float.MAX_VALUE, y1 = -Float.MAX_VALUE, z1 = -Float.MAX_VALUE;
      for (int passe = 0; passe < 2 && x0 > x1; passe++) {
         for (Quad q : quads) {
            // dos en tissu ; un sac qui n'en a pas : tout le modèle
            if (passe == 0 && (versLeDos(q.v) <= 0.5F || tissu(q.v, mask, mw, mh) < 0.5F)) continue;
            for (float[] p : q.v) {
               x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]);
               y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]);
               z1 = Math.max(z1, p[2]);
            }
         }
      }
      float l = Math.max(x1 - x0, 1e-4F), h = Math.max(y1 - y0, 1e-4F), cx = (x0 + x1) / 2, cy = (y0 + y1) / 2;
      boolean etui = h > 2.2F * l;
      float e = etui ? 0.95F / h : SAC_LARGEUR / l;
      List<Quad> out = new ArrayList<>(quads.size());
      for (Quad q : quads) {
         float dos = versLeDos(q.v);
         float[][] v = new float[4][];
         for (int k = 0; k < 4; k++) {
            float[] p = q.v[k];
            float x = (p[0] - cx) * e, y = (p[1] - cy) * e, z = dos > 0.5F ? SAC_COTE : dos < -0.5F ? -SAC_COTE : SAC_COTE - (z1 - p[2]) * e;
            v[k] = etui ? new float[] {y, SAC_Y + x, z, p[3], p[4]} : new float[] {SAC_X - x, SAC_Y + y, z, p[3], p[4]};
         }
         out.add(new Quad(v, q.part, q.alt, q.kind, q.role, q.piece));
      }
      return out;
   }

   /** 1 : face tournée vers l'extérieur du dos, -1 : vers le joueur, 0 : de côté (z de la normale). */
   private static float versLeDos(float[][] v) {
      float ax = v[2][0] - v[0][0], ay = v[2][1] - v[0][1], az = v[2][2] - v[0][2];
      float bx = v[3][0] - v[1][0], by = v[3][1] - v[1][1], bz = v[3][2] - v[1][2];
      float nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx;
      float l = (float) Math.sqrt(nx * nx + ny * ny + nz * nz);
      return l > 1e-9F ? nz / l : 0;
   }

   /** Part de la face en tissu (masque), sur 5 x 5 points de sa texture. */
   private static float tissu(float[][] v, @Nullable byte[] mask, int mw, int mh) {
      if (mask == null) return 1;
      float u0 = Float.MAX_VALUE, u1 = -Float.MAX_VALUE, v0 = Float.MAX_VALUE, v1 = -Float.MAX_VALUE;
      for (float[] p : v) {
         u0 = Math.min(u0, p[3]); u1 = Math.max(u1, p[3]);
         v0 = Math.min(v0, p[4]); v1 = Math.max(v1, p[4]);
      }
      int n = 0;
      for (int k = 0; k < 25; k++) {
         int x = (int) ((u0 + (u1 - u0) * (k % 5 + 0.5F) / 5) * mw), y = (int) ((v0 + (v1 - v0) * (k / 5 + 0.5F) / 5) * mh);
         if (mask[Math.min(mh - 1, Math.max(0, y)) * mw + Math.min(mw - 1, Math.max(0, x))] != 0) n++;
      }
      return n / 25F;
   }

   /** Ce que la carte représente : une arme à feu (carcasse et canon à repérer), un couteau, ou un sac déjà posé dans le repère. */
   private enum Genre { ARME, COUTEAU, SAC }

   /**
    * Calcul de la carte (aucune lecture de Minecraft ni de TaCZ, aucun appel à la carte graphique : peut tourner sur un autre
    * fil que celui du rendu).
    * @param genre arme à feu, couteau, ou sac (ses faces sont déjà dans le repère : {@link #poserSac})
    */
   private static Preparee calculer(List<Quad> quads, List<Vector3f> muzzles, @Nullable Vector3f canon, @Nullable KnifeType knife, int n,
                                    @Nullable byte[] mask, int mw, int mh, Genre genre) {
      // repère : axe le plus long = longueur, orienté vers le canon (ou la pointe)
      float[] min = {Float.MAX_VALUE, Float.MAX_VALUE, Float.MAX_VALUE};
      float[] max = {-Float.MAX_VALUE, -Float.MAX_VALUE, -Float.MAX_VALUE};
      // couteau : repère calé sur la lame seule (le dégradé d'un Fade va de la garde à la pointe)
      float frameCls = knife == null ? -1 : KnifeType.Part.BLADE.code;
      for (Quad q : quads) {
         if (q.part == NONE || (frameCls > 0 && q.part != frameCls)) continue;
         for (float[] vx : q.v) {
            for (int k = 0; k < 3; k++) {
               min[k] = Math.min(min[k], vx[k]);
               max[k] = Math.max(max[k], vx[k]);
            }
         }
      }
      float[] c = new float[3], ext = new float[3];
      for (int k = 0; k < 3; k++) {
         c[k] = (min[k] + max[k]) / 2;
         ext[k] = Math.max(max[k] - min[k], 1e-4F);
      }
      int a = 0;
      for (int k = 1; k < 3; k++) if (ext[k] > ext[a]) a = k;
      int b = a == 1 ? 0 : 1;
      for (int k = 0; k < 3; k++) if (k != a && ext[k] > ext[b]) b = k;
      if (genre == Genre.SAC) {
         a = 0;
         b = 1;
      } else if (genre == Genre.ARME) {
         // toutes les armes de TaCZ pointent vers -z, le haut vers -y : l'axe le plus long se trompait (un Glock et ses longs
         // chargeurs en réserve, une mitrailleuse et sa boîte de munitions) et le motif sortait couché
         a = 2;
         b = 1;
      }
      int d = 3 - a - b;
      float len = ext[a];
      float sa = 1;
      if (knife != null) {
         // pointe = du côté opposé au manche
         float g = 0, cnt = 0;
         for (Quad q : quads) {
            if (q.part == NONE || q.part == KnifeType.Part.BLADE.code) continue;
            for (float[] vx : q.v) { g += vx[a]; cnt++; }
         }
         if (cnt > 0) sa = g / cnt <= c[a] ? 1 : -1;
      } else if (!muzzles.isEmpty()) {
         float m = 0;
         for (Vector3f v : muzzles) m += v.get(a);
         sa = m / muzzles.size() >= c[a] ? 1 : -1;
      }
      float sb = b == 1 ? -1 : 1; // dans TaCZ, y descend
      if (genre == Genre.SAC) {
         c = new float[3];
         len = sb = 1;
      } else if (genre == Genre.ARME) {
         if (canon != null) {
            // hauteur et milieu calés sur l'axe du canon : le même repère pour toutes les armes
            c[b] = canon.get(b) + AXE_CANON * len;
            c[d] = canon.get(d);
         }
         quads = carcasseParDefaut(quads, a, b, c, ext, len, sa, sb);
         quads = frontiere(quads, a, b, c, len, sa, sb);
      }

      float[] px = new float[n * n * 4];
      boolean[] filled = new boolean[n * n];
      int[] owner = new int[n * n];
      java.util.Arrays.fill(owner, -1);
      // ordre d'écriture (un texel partagé par plusieurs faces garde la dernière) : pièces exclues d'office, puis le corps,
      // puis les faces lumineuses vives ; les couteaux : pièces exclues d'abord, puis l'ordre du modèle (les repères des mains
      // de la batte, dessinés après elle, effaçaient la moitié de ses faces : skin absent par endroits)
      int[] ordre = new int[quads.size()];
      int no = 0;
      if (knife == null) {
         for (byte k : new byte[] {K_EXCLU, K_NORMAL, K_LUMIERE}) {
            for (int qi = 0; qi < quads.size(); qi++) if (quads.get(qi).kind == k) ordre[no++] = qi;
         }
      } else {
         for (int qi = 0; qi < quads.size(); qi++) if (quads.get(qi).part == NONE) ordre[no++] = qi;
         for (int qi = 0; qi < quads.size(); qi++) if (quads.get(qi).part != NONE) ordre[no++] = qi;
      }
      for (int oi = 0; oi < no; oi++) {
         int qn = ordre[oi];
         Quad q = quads.get(qn);
         float umin = Float.MAX_VALUE, umax = -Float.MAX_VALUE, vmin = Float.MAX_VALUE, vmax = -Float.MAX_VALUE;
         for (float[] vx : q.v) {
            umin = Math.min(umin, vx[3]); umax = Math.max(umax, vx[3]);
            vmin = Math.min(vmin, vx[4]); vmax = Math.max(vmax, vx[4]);
         }
         if (umax - umin < 1e-6F || vmax - vmin < 1e-6F) continue;
         // coins : (umin,vmin) (umax,vmin) (umin,vmax) (umax,vmax)
         float[][] corner = new float[4][];
         for (float[] vx : q.v) {
            int i = (Math.abs(vx[3] - umax) < Math.abs(vx[3] - umin) ? 1 : 0) + (Math.abs(vx[4] - vmax) < Math.abs(vx[4] - vmin) ? 2 : 0);
            corner[i] = vx;
         }
         if (corner[0] == null || corner[1] == null || corner[2] == null || corner[3] == null) continue;
         int x0 = (int) Math.floor(umin * n), x1 = (int) Math.ceil(umax * n);
         int y0 = (int) Math.floor(vmin * n), y1 = (int) Math.ceil(vmax * n);
         for (int y = Math.max(y0, 0); y < Math.min(y1, n); y++) {
            float t = clamp01(((y + 0.5F) / n - vmin) / (vmax - vmin));
            for (int x = Math.max(x0, 0); x < Math.min(x1, n); x++) {
               float s = clamp01(((x + 0.5F) / n - umin) / (umax - umin));
               int i = (y * n + x);
               px[i * 4] = sa * (lerp2(corner, a, s, t) - c[a]) / len;
               px[i * 4 + 1] = sb * (lerp2(corner, b, s, t) - c[b]) / len;
               px[i * 4 + 2] = (lerp2(corner, d, s, t) - c[d]) / len;
               px[i * 4 + 3] = q.part;
               filled[i] = true;
               owner[i] = qn;
            }
         }
      }
      dilate(px, filled, owner, n, 2);
      if (mask != null) {
         for (int y = 0; y < n; y++) {
            int my = Math.min(mh - 1, y * mh / n);
            for (int x = 0; x < n; x++) {
               if (mask[my * mw + Math.min(mw - 1, x * mw / n)] == 0) px[(y * n + x) * 4 + 3] = NONE;
            }
         }
      }
      // id de face (1..ID_MAX) : deux faces qui se touchent sur la carte n'ont jamais le même (coloriage glouton)
      int[] id = colorier(owner, n, quads.size());
      for (int i = 0; i < n * n; i++) {
         int o = owner[i];
         px[i * 4 + 3] = clamp01(px[i * 4 + 3]) + 2F * (o < 0 ? 1 : id[o]);
      }
      // texels en demi-précision (format de la texture, RGBA16F) : moitié moins à envoyer qu'en GL_FLOAT, conversion faite ici
      ShortBuffer texels = MemoryUtil.memAllocShort(px.length);
      for (int i = 0; i < px.length; i++) texels.put(i, demi(px[i]));
      return new Preparee(n, texels, genre != Genre.SAC ? coder(quads, a, b, d, c, len, sa, sb) : null);
   }

   /**
    * Par coin de chaque face, dans l'ordre du modèle : x et y au repos (16 bits chacun, de -1 à 1), puis z (16 bits) et la partie
    * (8 bits). Lu par camo_gabarit.vsh (outils/generer_camos.py) : couleur r, g = x ; b, a = y ; surcouche x = z, y = partie.
    */
   private static int[] coder(List<Quad> quads, int a, int b, int d, float[] c, float len, float sa, float sb) {
      int[] r = new int[quads.size() * 8];
      int o = 0;
      for (Quad q : quads) {
         int p = Math.round(clamp01(q.part) * 255.0F) << 16;
         for (float[] vx : q.v) {
            r[o++] = seize(sa * (vx[a] - c[a]) / len) | seize(sb * (vx[b] - c[b]) / len) << 16;
            r[o++] = seize((vx[d] - c[d]) / len) | p;
         }
      }
      return r;
   }

   private static int seize(float v) {
      return Math.max(0, Math.min(65535, Math.round((v + 1.0F) * 32767.5F)));
   }

   /**
    * Flottant -> demi-précision IEEE 754 (arrondi au plus proche, à égalité vers le pair, comme la conversion de la carte
    * graphique quand elle recevait des GL_FLOAT pour une texture RGBA16F). Les valeurs de la carte (positions autour de 0,
    * partie + 2 x id de face jusqu'à 17) sont loin des limites du format.
    */
   static short demi(float f) {
      int b = Float.floatToRawIntBits(f);
      int signe = (b >>> 16) & 0x8000;
      int e = (b >>> 23) & 0xFF;
      int m = b & 0x7FFFFF;
      if (e == 0xFF) {
         return (short) (signe | 0x7C00 | (m != 0 ? 0x200 : 0));   // infini, ou NaN
      }
      int eh = e - 127 + 15;
      if (eh >= 0x1F) {
         return (short) (signe | 0x7C00);   // trop grand : infini
      }
      if (eh <= 0) {
         if (eh < -10) {
            return (short) signe;   // trop petit : zéro
         }
         // nombre dénormalisé : bit implicite remis, mantisse décalée
         m |= 0x800000;
         int decal = 14 - eh;
         int h = m >> decal;
         int reste = m & ((1 << decal) - 1), moitie = 1 << (decal - 1);
         if (reste > moitie || (reste == moitie && (h & 1) != 0)) h++;
         return (short) (signe | h);
      }
      int h = (eh << 10) | (m >> 13);
      int reste = m & 0x1FFF;
      // une retenue passe d'elle-même à l'exposant suivant (ou à l'infini)
      if (reste > 0x1000 || (reste == 0x1000 && (h & 1) != 0)) h++;
      return (short) (signe | h);
   }

   /** Composante k du point (s, t) du quad (coins 0 1 en haut, 2 3 en bas). */
   private static float lerp2(float[][] corner, int k, float s, float t) {
      float top = corner[0][k] + (corner[1][k] - corner[0][k]) * s;
      float bot = corner[2][k] + (corner[3][k] - corner[2][k]) * s;
      return top + (bot - top) * t;
   }

   /**
    * Côté de la carte d'une arme (puissance de 2, MIN_SIZE..MAX_SIZE), d'après le détail réel des UV : les petites faces
    * (quart inférieur des côtés de face, pondéré par la surface 3D) doivent couvrir FACE_TEXELS texels, sinon le filtrage
    * mélange les positions des faces voisines sur la texture (motifs fins en escaliers, taches). La taille déclarée de la
    * texture ne suffit pas : la plupart des modèles posent des UV en fractions de pixel. Modèles détaillés : 1024² (8 Mo de
    * mémoire vidéo) ; modèles LOD (grosses faces) : 256² à 512² (0,5 à 2 Mo).
    */
   static int mapSize(int plancher, List<Quad> quads) {
      int n = plancher;
      float[] side = new float[quads.size()], area = new float[quads.size()];
      int k = 0;
      double total = 0;
      for (Quad q : quads) {
         if (q.part == NONE) continue;
         float umin = Float.MAX_VALUE, umax = -Float.MAX_VALUE, vmin = Float.MAX_VALUE, vmax = -Float.MAX_VALUE;
         for (float[] vx : q.v) {
            umin = Math.min(umin, vx[3]); umax = Math.max(umax, vx[3]);
            vmin = Math.min(vmin, vx[4]); vmax = Math.max(vmax, vx[4]);
         }
         float[] a = q.v[0], b = q.v[1], c = q.v[2], d = q.v[3];
         // aire du quadrilatère : moitié du produit vectoriel de ses diagonales
         float px = c[0] - a[0], py = c[1] - a[1], pz = c[2] - a[2], qx = d[0] - b[0], qy = d[1] - b[1], qz = d[2] - b[2];
         float cx = py * qz - pz * qy, cy = pz * qx - px * qz, cz = px * qy - py * qx;
         float s = Math.min(umax - umin, vmax - vmin), ar = 0.5F * (float) Math.sqrt(cx * cx + cy * cy + cz * cz);
         if (!(s > 0) || !(ar > 0)) continue;
         side[k] = s;
         area[k++] = ar;
         total += ar;
      }
      if (k == 0) return n;
      Integer[] order = new Integer[k];
      for (int i = 0; i < k; i++) order[i] = i;
      java.util.Arrays.sort(order, (i, j) -> Float.compare(side[i], side[j]));
      float small = side[order[k - 1]];
      double acc = 0;
      for (Integer i : order) {
         acc += area[i];
         if (acc >= total * 0.25) {
            small = side[i];
            break;
         }
      }
      int floor = n;
      while (n < MAX_SIZE && small * n < FACE_TEXELS) n <<= 1;
      while (n > floor && VRAM.get() + bytes(n) > VRAM_BUDGET) n >>= 1;   // plafond global : on redescend, jusqu'au plancher
      return n;
   }

   /** Côté de la carte selon la texture déclarée du modèle (puissance de 2, 2 texels par pixel, bornée) : plancher de mapSize. */
   static int mapSize(BedrockModel model) {
      net.minecraft.world.phys.Vec2 tex = model.getSize();
      if (tex == null || !(tex.x > 0) || !(tex.y > 0)) return MAX_SIZE;
      int want = (int) Math.ceil(Math.max(tex.x, tex.y) * 2);
      int n = MIN_SIZE;
      while (n < want && n < MAX_SIZE) n <<= 1;
      return n;
   }

   /**
    * Modèle d'un seul bloc : les quads de lame situés avant knife.cut (fraction de la longueur depuis le pommeau) deviennent
    * le manche (grip dessiné par la finition). Côté de la pointe donné dans le repère de l'aperçu, où x et y sont inversés par rapport à
    * TaCZ (z identique).
    */
   private static List<Quad> cut(List<Quad> quads, KnifeType knife) {
      float[] lo = {Float.MAX_VALUE, Float.MAX_VALUE, Float.MAX_VALUE}, hi = {-Float.MAX_VALUE, -Float.MAX_VALUE, -Float.MAX_VALUE};
      for (Quad q : quads) {
         // pièces à texture d'origine (traînée du coup du marteau, plaque de 11 px devant la tête) hors de la longueur :
         // comptée, elle faisait de la profondeur l'axe long et tout le marteau passait en manche (marron en main)
         if (q.part <= KnifeType.Part.ORIGINAL.code) continue;
         for (float[] vx : q.v) {
            for (int k = 0; k < 3; k++) {
               lo[k] = Math.min(lo[k], vx[k]);
               hi[k] = Math.max(hi[k], vx[k]);
            }
         }
      }
      int a = 0;
      for (int k = 1; k < 3; k++) if (hi[k] - lo[k] > hi[a] - lo[a]) a = k;
      int tip = a == 2 ? knife.tip : -knife.tip;
      List<Quad> out = new ArrayList<>(quads.size());
      for (Quad q : quads) {
         if (q.part == KnifeType.Part.BLADE.code) {
            float c = 0;
            for (float[] vx : q.v) c += vx[a];
            float t = (c / q.v.length - lo[a]) / Math.max(hi[a] - lo[a], 1e-6F);
            if (tip < 0) t = 1 - t;
            if (t < knife.cut) {
               out.add(q.avec(KnifeType.Part.GRIP.code, KnifeType.Part.GRIP.code));
               continue;
            }
         }
         out.add(q);
      }
      return out;
   }

   /** Ce qu'un parcours du modèle relève ({@link #walk}). */
   private static final class Parcours {
      @Nullable
      final KnifeType knife;
      final List<Quad> quads;
      final List<Vector3f> muzzles;
      @Nullable
      Vector3f canon;
      int pieces;

      Parcours(@Nullable KnifeType knife, List<Quad> quads, List<Vector3f> muzzles) {
         this.knife = knife;
         this.quads = quads;
         this.muzzles = muzzles;
      }
   }

   private static int cubes(BedrockPart part) {
      int n = part.cubes.size();
      for (BedrockPart enfant : part.children) n += cubes(enfant);
      return n;
   }

   /** Parcourt les pièces dans leur pose de repos (rotations initiales), sans dépendre de l'animation en cours. */
   private static void walk(BedrockPart part, PoseStack ps, float parentPart, float parentAlt, byte parentKind, byte parentRole,
                            Piece parent, @Nullable Vector3f anchor, Parcours p) {
      KnifeType knife = p.knife;
      List<Quad> out = p.quads;
      ps.pushPose();
      ps.translate(part.x / 16.0F, part.y / 16.0F, part.z / 16.0F);
      if (part.getInitRotZ() != 0) ps.mulPose(Axis.ZP.rotation(part.getInitRotZ()));
      if (part.getInitRotY() != 0) ps.mulPose(Axis.YP.rotation(part.getInitRotY()));
      if (part.getInitRotX() != 0) ps.mulPose(Axis.XP.rotation(part.getInitRotX()));
      String name = part.name == null ? "" : part.name;
      float cls = parentPart, alt = parentAlt;
      byte kind = parentKind;
      byte role = knife == null ? roleOf(parentRole, name) : R_NONE;
      KnifeType.Part kp = knife == null ? null : knife.partOf(name);
      boolean lum = ILLUM.matcher(name).find() || (knife == null && part.illuminated);
      if (cls != NONE && EXCLUDE.matcher(name).find() && !(COTE_NAME.matcher(name).matches() && cubes(part) > 4)) {
         cls = alt = NONE;
         kind = K_EXCLU;
      } else if (cls != NONE && lum) {
         if (knife != null) {
            cls = alt = NONE;
            kind = K_EXCLU;
         } else {
            // pièce lumineuse : exclue, sauf ses faces ternes si la texture est lue (classerLumineuses) -> partie de repli
            alt = classe(cls, name);
            cls = NONE;
            kind = K_LUMIERE;
         }
      } else if (cls == NONE && kind == K_LUMIERE) {
         alt = classe(alt, name);
      } else if (knife != null) {
         if (kp != null) {
            cls = kp.code;
            Vector4f o = new Vector4f(0, 0, 0, 1).mul(ps.last().pose());   // pivot de la pièce nommée (manche…)
            anchor = new Vector3f(o.x, o.y, o.z);
         }
      } else {
         cls = classe(cls, name);
      }
      Piece piece = parent;
      if (!name.isEmpty()) {
         int numero = p.pieces++;
         piece = cls != parentPart ? new Piece(numero, numero, BUFFER_NAME.matcher(name).find()) : new Piece(numero, parent.groupe, parent.tube);
      }
      if (name.toLowerCase().contains("muzzle")) {
         Vector4f o = new Vector4f(0, 0, 0, 1).mul(ps.last().pose());
         Vector3f bout = new Vector3f(o.x, o.y, o.z);
         p.muzzles.add(bout);
         if (p.canon == null && name.equals("muzzle_flash")) p.canon = bout;
      }
      if (knife != null && knife.inlayWidth > 0 && cls == KnifeType.Part.HANDLE.code) {
         // Butterfly : les plaques fines des manches restent en métal sombre, les formes en relief au milieu forment l'insert lisse
         for (BedrockCube cube : part.cubes) {
            float[] b = bounds(cube);
            float code = cls;
            if (b != null && b[3] - b[0] >= knife.inlayWidth) {
               code = KnifeType.Part.INLAY.code;
               if (anchor != null && knife.pivotRadius > 0) {
                  Vector4f w = new Vector4f((b[0] + b[3]) / 32F, (b[1] + b[4]) / 32F, (b[2] + b[5]) / 32F, 1).mul(ps.last().pose());
                  if (new Vector3f(w.x, w.y, w.z).distance(anchor) < knife.pivotRadius / 16F) code = KnifeType.Part.PIN.code;
               }
            }
            cube.compile(ps.last(), new Recorder(out, code, code, K_NORMAL, R_NONE, piece), 0, 0, 1, 1, 1, 1);
         }
      } else {
         part.compile(ps.last(), new Recorder(out, cls, alt, kind, role, piece), 0, 0, 1, 1, 1, 1);
      }
      for (BedrockPart child : part.children) {
         walk(child, ps, cls, alt, kind, role, piece, anchor, p);
      }
      ps.popPose();
   }

   /**
    * Partie d'une pièce d'après son nom quand elle descend du corps : chargeur, canon, petites pièces et poignée (ACCENT),
    * carcasse (et, sous la carcasse, les autres pièces rapportées qui redeviennent du corps).
    */
   private static float classe(float parent, String name) {
      boolean corps = parent == BODY || parent == RECEIVER;
      if (corps && MAG.matcher(name).find()) return MAGAZINE;
      if (corps && BARREL.matcher(name).find() && !name.toLowerCase().contains("muzzle_flash")) return BARREL_PART;
      if (corps && GRIP_NAME.matcher(name).find()) return GRIP;
      if (corps && ACCENT_NAME.matcher(name).find()) return ACCENT;
      if (parent == BODY && RECEIVER_NAME.matcher(name).matches()) return RECEIVER;
      if (parent == RECEIVER && !RECEIVER_NAME.matcher(name).matches() && NOT_RECEIVER.matcher(name).find()) return BODY;
      return parent;
   }

   /** Surface d'un quad (parallélogramme sur ses deux côtés au sommet 0). */
   private static double aire(float[][] v) {
      double ux = v[1][0] - v[0][0], uy = v[1][1] - v[0][1], uz = v[1][2] - v[0][2];
      double wx = v[3][0] - v[0][0], wy = v[3][1] - v[0][1], wz = v[3][2] - v[0][2];
      double cx = uy * wz - uz * wy, cy = uz * wx - ux * wz, cz = ux * wy - uy * wx;
      return Math.sqrt(cx * cx + cy * cy + cz * cz);
   }

   /** Rôle d'une pièce pour la carcasse par défaut : crosse, avant (garde-main, canon), autre (poignée, visée, rail). */
   private static byte roleOf(byte parent, String name) {
      if (STOCK_NAME.matcher(name).find()) return R_STOCK;
      if (FRONT_NAME.matcher(name).find()) return R_FRONT;
      if (OTHER_NAME.matcher(name).find()) return R_OTHER;
      return parent;
   }

   /**
    * Carcasse d'une arme à feu, après le classement par noms :
    * <ul>
    *    <li>une « carcasse » qui couvre plus de 45 % de la surface d'une arme longue (pièce « body » qui contient toute
    *    l'arme) n'en est pas une : elle redevient du corps ;</li>
    *    <li>sans carcasse nommée (ex. modèles en « boneNN ») : les pièces du corps sans rôle dont la longueur tombe surtout entre
    *    l'avant de la crosse et l'arrière du garde-main, et dont le centre est à hauteur du haut du chargeur (± 0.075 longueur
    *    d'arme), deviennent la carcasse.</li>
    * </ul>
    * Repère de la carte : x vers la bouche, y vers le haut. Même règle dans l'aperçu (outils/apercu_camos/prep.py).
    */
   static List<Quad> carcasseParDefaut(List<Quad> quads, int a, int b, float[] c, float[] ext, float len, float sa, float sb) {
      double aRec = 0, aTout = 0;
      for (Quad q : quads) {
         if (q.part == NONE) continue;
         double s = aire(q.v);
         aTout += s;
         if (q.part == RECEIVER) aRec += s;
      }
      if (aRec > 0.45 * aTout && ext[b] / ext[a] < 0.5F) {
         List<Quad> corps = new ArrayList<>(quads.size());
         for (Quad q : quads) {
            corps.add(q.part == RECEIVER || q.alt == RECEIVER
               ? q.avec(q.part == RECEIVER ? BODY : q.part, q.alt == RECEIVER ? BODY : q.alt) : q);
         }
         quads = corps;
      }
      for (Quad q : quads) {
         if (q.part == RECEIVER) return quads;
      }
      float mx0 = Float.MAX_VALUE, mx1 = -Float.MAX_VALUE, my1 = -Float.MAX_VALUE;
      for (Quad q : quads) {
         if (q.part != MAGAZINE) continue;
         for (float[] vx : q.v) {
            float x = sa * (vx[a] - c[a]) / len, y = sb * (vx[b] - c[b]) / len;
            mx0 = Math.min(mx0, x);
            mx1 = Math.max(mx1, x);
            my1 = Math.max(my1, y);
         }
      }
      float rear, front, y0, y1;
      if (mx0 <= mx1) {
         float w = mx1 - mx0, mxc = (mx0 + mx1) / 2;
         float stock = -Float.MAX_VALUE, avant = Float.MAX_VALUE;
         for (Quad q : quads) {
            if (q.part == NONE || (q.role != R_STOCK && q.role != R_FRONT)) continue;
            float qx0 = Float.MAX_VALUE, qx1 = -Float.MAX_VALUE;
            for (float[] vx : q.v) {
               float x = sa * (vx[a] - c[a]) / len;
               qx0 = Math.min(qx0, x);
               qx1 = Math.max(qx1, x);
            }
            if (q.role == R_STOCK && qx1 < mxc) stock = Math.max(stock, qx1);
            if (q.role == R_FRONT && qx0 > mxc) avant = Math.min(avant, qx0);
         }
         rear = stock > -Float.MAX_VALUE ? stock : mx0 - 1.3F * w - 0.03F;
         front = avant < Float.MAX_VALUE ? Math.min(avant, mx1 + 0.03F + 0.5F * w) : mx1 + 0.03F + 0.25F * w;
         y0 = my1 - 0.075F;
         y1 = my1 + 0.075F;
      } else {
         rear = -0.12F;
         front = 0.08F;
         y0 = -0.05F;
         y1 = 0.08F;
      }
      List<Quad> out = new ArrayList<>(quads.size());
      for (Quad q : quads) {
         if (q.part == BODY && q.role == R_NONE) {
            float qx0 = Float.MAX_VALUE, qx1 = -Float.MAX_VALUE, cy = 0;
            for (float[] vx : q.v) {
               float x = sa * (vx[a] - c[a]) / len;
               qx0 = Math.min(qx0, x);
               qx1 = Math.max(qx1, x);
               cy += sb * (vx[b] - c[b]) / len / q.v.length;
            }
            float dedans = (Math.min(qx1, front) - Math.max(qx0, rear)) / Math.max(qx1 - qx0, 1e-6F);
            if (dedans >= 0.6F && cy >= y0 && cy <= y1) {
               out.add(q.avec(RECEIVER, q.alt == BODY ? RECEIVER : q.alt));
               continue;
            }
         }
         out.add(q);
      }
      return out;
   }

   /** Surface et place d'une pièce ou d'un groupe de pièces dans le repère de l'arme. */
   private static final class Etendue {
      double aire;
      float x0 = Float.MAX_VALUE, x1 = -Float.MAX_VALUE, y0 = Float.MAX_VALUE, y1 = -Float.MAX_VALUE;

      void ajouter(Quad q, double s, int a, int b, float[] c, float len, float sa, float sb) {
         this.aire += s;
         for (float[] vx : q.v) {
            float x = sa * (vx[a] - c[a]) / len, y = sb * (vx[b] - c[b]) / len;
            this.x0 = Math.min(this.x0, x);
            this.x1 = Math.max(this.x1, x);
            this.y0 = Math.min(this.y0, y);
            this.y1 = Math.max(this.y1, y);
         }
      }
   }

   private static long cle(int numero, float part) {
      return (long) numero << 32 | Float.floatToIntBits(part);
   }

   /**
    * Seconde matière d'un skin (canon, poignée, petites pièces : camo_gabarit.fsh, seconde()), 24/12 : corrige ce que les noms
    * seuls classent mal, d'après la place et la taille des pièces, pour qu'aucune arme ne devienne presque toute noire :
    * <ul>
    *    <li>une « petite pièce » de la taille d'une glissière ou d'un garde-main (nommée bolt, ring...) est du corps, sauf le
    *    tube de crosse ;</li>
    *    <li>une « poignée » plus longue que haute est la carcasse d'un pistolet (Glock, Desert Eagle) ou une garniture ;</li>
    *    <li>un « canon » à l'arrière et sous l'axe est la poignée (revolver), plus épais qu'un canon il est un garde-main ;</li>
    *    <li>un modèle sans canon nommé (« boneNN ») : à l'avant, tout ce qui ne dépasse pas l'épaisseur d'un canon en est un.</li>
    * </ul>
    * Surfaces : part de l'arme sans ses chargeurs. Même règle dans l'aperçu (outils/apercu_camos/prep.py, frontiere).
    */
   static List<Quad> frontiere(List<Quad> quads, int a, int b, float[] c, float len, float sa, float sb) {
      java.util.Map<Long, Etendue> groupes = new java.util.HashMap<>(), pieces = new java.util.HashMap<>();
      double tout = 0;
      for (Quad q : quads) {
         if (q.part == NONE || q.part == MAGAZINE) continue;
         double s = aire(q.v);
         tout += s;
         groupes.computeIfAbsent(cle(q.piece.groupe, q.part), k -> new Etendue()).ajouter(q, s, a, b, c, len, sa, sb);
         pieces.computeIfAbsent(cle(q.piece.numero, q.part), k -> new Etendue()).ajouter(q, s, a, b, c, len, sa, sb);
      }
      // canons dont l'essentiel est plus épais qu'un canon : il n'y reste de sobre que ce qui est sur l'axe
      java.util.Map<Integer, Double> epais = new java.util.HashMap<>();
      for (Quad q : quads) {
         if (q.part != BARREL_PART) continue;
         Etendue m = pieces.get(cle(q.piece.numero, BARREL_PART));
         if (m.y1 - m.y0 > 0.085F) epais.merge(q.piece.groupe, aire(q.v), Double::sum);
      }
      epais.entrySet().removeIf(e -> e.getValue() <= 0.4 * groupes.get(cle(e.getKey(), BARREL_PART)).aire);
      List<Quad> out = new ArrayList<>(quads.size());
      double canon = 0;
      for (Quad q : quads) {
         float part = q.part;
         if (part == ACCENT) {
            if (groupes.get(cle(q.piece.groupe, part)).aire > 0.09 * tout && !q.piece.tube) part = BODY;
         } else if (part == GRIP) {
            Etendue m = groupes.get(cle(q.piece.groupe, part));
            if (m.aire > 0.12 * tout && m.x1 - m.x0 > m.y1 - m.y0) part = BODY;
         } else if (part == BARREL_PART) {
            Etendue m = pieces.get(cle(q.piece.numero, part));
            float h = m.y1 - m.y0;
            if (m.x1 < 0 && m.y0 + m.y1 < 2 * (AXE_CANON - 0.05F)) part = GRIP;
            else if (m.aire > 0.03 * tout && h > 0.085F) part = BODY;
            else if (epais.containsKey(q.piece.groupe) && (h > 0.05F || Math.abs(m.y0 + m.y1 - 2 * AXE_CANON) > 0.05F)) part = BODY;
            else canon += aire(q.v);
         }
         out.add(part == q.part ? q : q.avec(part, q.alt == q.part ? part : q.alt));
      }
      return canon < 0.02 * tout ? canonSansNom(out, a, b, c, len, sa, sb) : out;
   }

   /** Voir {@link #frontiere} : silhouette par tranches de 1/64 de longueur, de la bouche vers l'arrière, tant qu'elle reste mince. */
   private static List<Quad> canonSansNom(List<Quad> quads, int a, int b, float[] c, float len, float sa, float sb) {
      float[] bas = new float[64], haut = new float[64];
      java.util.Arrays.fill(bas, Float.MAX_VALUE);
      java.util.Arrays.fill(haut, -Float.MAX_VALUE);
      Etendue[] places = new Etendue[quads.size()];
      for (int i = 0; i < places.length; i++) {
         Etendue m = places[i] = new Etendue();
         m.ajouter(quads.get(i), 0, a, b, c, len, sa, sb);
         if (quads.get(i).part == NONE) continue;
         for (int k = Math.max(0, (int) ((m.x0 + 0.5F) * 64 + 0.01F)); k <= Math.min(63, (int) ((m.x1 + 0.5F) * 64 - 0.01F)); k++) {
            bas[k] = Math.min(bas[k], m.y0);
            haut[k] = Math.max(haut[k], m.y1);
         }
      }
      int k = 64;
      while (k > 32 && (haut[k - 1] < bas[k - 1] || haut[k - 1] - bas[k - 1] < 0.062F)) k--;
      float debut = k / 64F - 0.5F;
      if (debut >= 0.46F) return quads;
      List<Quad> out = new ArrayList<>(quads.size());
      for (int i = 0; i < places.length; i++) {
         Quad q = quads.get(i);
         Etendue m = places[i];
         // face surtout dans cette zone, ou tube mince qui y entre
         boolean canon = (q.part == BODY || q.part == RECEIVER || q.part == MAGAZINE) && m.x1 > debut + 0.004F
            && (m.x1 - Math.max(m.x0, debut) >= 0.5F * (m.x1 - m.x0) || m.y1 - m.y0 < 0.045F);
         out.add(canon ? q.avec(BARREL_PART, q.alt == q.part ? BARREL_PART : q.alt) : q);
      }
      return out;
   }

   /**
    * Pièces lumineuses ({@code *_illuminated}, éclairées à fond par TaCZ) : chaque face est lue sur la texture de l'arme. Une
    * face vive (au moins 18 % de texels saturés et lumineux, ou presque blancs : ampoule, tube, voyant, réticule) reste
    * exclue du camo ; une face terne (boîtier, vis, cache gris ou noir) prend la partie de repli et reçoit le camo, comme le
    * reste de l'arme (sinon une Wunderwaffe améliorée garde tout le bloc gris de ses ampoules).
    */
   static List<Quad> classerLumineuses(List<Quad> quads, TexturePixels tex) {
      List<Quad> out = new ArrayList<>(quads.size());
      for (Quad q : quads) {
         if (q.kind != K_LUMIERE || q.alt == NONE) {
            out.add(q);
            continue;
         }
         float umin = Float.MAX_VALUE, umax = -Float.MAX_VALUE, vmin = Float.MAX_VALUE, vmax = -Float.MAX_VALUE;
         for (float[] vx : q.v) {
            umin = Math.min(umin, vx[3]); umax = Math.max(umax, vx[3]);
            vmin = Math.min(vmin, vx[4]); vmax = Math.max(vmax, vx[4]);
         }
         out.add(tex.vive(umin, vmin, umax, vmax) ? q : new Quad(q.v, q.alt, q.alt, K_NORMAL, q.role, q.piece));
      }
      return out;
   }

   /** Boîte d'un cube en pixels du modèle : {minX, minY, minZ, maxX, maxY, maxZ}, ou null si inconnue. */
   @Nullable
   private static float[] bounds(BedrockCube cube) {
      if (cube instanceof BedrockCubePerFace c) return new float[] {c.minX, c.minY, c.minZ, c.maxX, c.maxY, c.maxZ};
      if (cube instanceof BedrockCubeBox c) return new float[] {c.minX, c.minY, c.minZ, c.maxX, c.maxY, c.maxZ};
      return null;
   }

   /**
    * Étend les bords des îlots UV de quelques texels (évite les liserés au filtrage linéaire) : chaque texel vide reprend
    * un voisin rempli tel quel (position, partie et face), le shader le traite alors comme un texel de cette face.
    */
   private static void dilate(float[] px, boolean[] filled, int[] owner, int n, int passes) {
      boolean[] next = new boolean[filled.length];
      for (int pass = 0; pass < passes; pass++) {
         System.arraycopy(filled, 0, next, 0, filled.length);
         for (int y = 0; y < n; y++) {
            for (int x = 0; x < n; x++) {
               int i = y * n + x;
               if (filled[i]) continue;
               int src = -1;
               // voisins directs d'abord, puis diagonaux
               if (x > 0 && filled[i - 1]) src = i - 1;
               else if (x < n - 1 && filled[i + 1]) src = i + 1;
               else if (y > 0 && filled[i - n]) src = i - n;
               else if (y < n - 1 && filled[i + n]) src = i + n;
               else if (x > 0 && y > 0 && filled[i - n - 1]) src = i - n - 1;
               else if (x < n - 1 && y > 0 && filled[i - n + 1]) src = i - n + 1;
               else if (x > 0 && y < n - 1 && filled[i + n - 1]) src = i + n - 1;
               else if (x < n - 1 && y < n - 1 && filled[i + n + 1]) src = i + n + 1;
               if (src >= 0) {
                  System.arraycopy(px, src * 4, px, i * 4, 4);
                  owner[i] = owner[src];
                  next[i] = true;
               }
            }
         }
         System.arraycopy(next, 0, filled, 0, filled.length);
      }
   }

   /**
    * Coloriage glouton des faces d'après leurs contacts sur la carte (texels voisins de faces différentes, diagonales
    * comprises) : id 1..ID_MAX, le plus petit qu'aucune face voisine déjà coloriée n'a pris (si tous sont pris, le moins
    * présent : rarissime). Rend l'id par indice de quad.
    */
   private static int[] colorier(int[] owner, int n, int nq) {
      java.util.List<java.util.Set<Integer>> voisins = new java.util.ArrayList<>(nq);
      for (int q = 0; q < nq; q++) voisins.add(null);
      for (int y = 0; y < n; y++) {
         for (int x = 0; x < n; x++) {
            int o = owner[y * n + x];
            if (o < 0) continue;
            if (x + 1 < n) lier(voisins, o, owner[y * n + x + 1]);
            if (y + 1 < n) {
               lier(voisins, o, owner[(y + 1) * n + x]);
               if (x + 1 < n) lier(voisins, o, owner[(y + 1) * n + x + 1]);
               if (x > 0) lier(voisins, o, owner[(y + 1) * n + x - 1]);
            }
         }
      }
      int[] id = new int[nq];
      int[] compte = new int[ID_MAX + 1];
      for (int q = 0; q < nq; q++) {
         java.util.Set<Integer> vs = voisins.get(q);
         if (vs == null) {
            id[q] = 1;
            continue;
         }
         java.util.Arrays.fill(compte, 0);
         for (int v : vs) compte[id[v]]++;
         int choix = 0;
         for (int k = 1; k <= ID_MAX; k++) {
            if (compte[k] == 0) {
               choix = k;
               break;
            }
         }
         if (choix == 0) {
            choix = 1;
            for (int k = 2; k <= ID_MAX; k++) if (compte[k] < compte[choix]) choix = k;
         }
         id[q] = choix;
      }
      return id;
   }

   private static void lier(java.util.List<java.util.Set<Integer>> voisins, int a, int b) {
      if (b < 0 || b == a) return;
      if (voisins.get(a) == null) voisins.set(a, new java.util.HashSet<>());
      if (voisins.get(b) == null) voisins.set(b, new java.util.HashSet<>());
      voisins.get(a).add(b);
      voisins.get(b).add(a);
   }

   /** Envoi des texels (demi-précision, RGBA) dans une nouvelle texture RGBA16F (fil de rendu). */
   private static int upload(ShortBuffer texels, int n) {
      RenderSystem.assertOnRenderThreadOrInit();
      int id = TextureUtil.generateTextureId();
      GlStateManager._bindTexture(id);
      GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MIN_FILTER, GL11.GL_LINEAR);
      GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MAG_FILTER, GL11.GL_LINEAR);
      GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_WRAP_S, GL12.GL_CLAMP_TO_EDGE);
      GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_WRAP_T, GL12.GL_CLAMP_TO_EDGE);
      GlStateManager._pixelStore(GL11.GL_UNPACK_ROW_LENGTH, 0);
      GlStateManager._pixelStore(GL11.GL_UNPACK_SKIP_PIXELS, 0);
      GlStateManager._pixelStore(GL11.GL_UNPACK_SKIP_ROWS, 0);
      GlStateManager._pixelStore(GL11.GL_UNPACK_ALIGNMENT, 4);
      GL11.glTexImage2D(GL11.GL_TEXTURE_2D, 0, GL30.GL_RGBA16F, n, n, 0, GL11.GL_RGBA, GL30.GL_HALF_FLOAT, texels);
      return id;
   }

   private static float clamp01(float v) {
      return v < 0 ? 0 : (v > 1 ? 1 : v);
   }

   /** Enregistre les sommets émis par TaCZ (position dans le repère du modèle + UV). */
   private static final class Recorder implements ReleveSommets {
      private final List<Quad> out;
      private final float part, alt;
      private final byte kind, role;
      private final Piece piece;
      private final float[][] cur = new float[4][];
      private int k;

      Recorder(List<Quad> out, float part, float alt, byte kind, byte role, Piece piece) {
         this.out = out;
         this.part = part;
         this.alt = alt;
         this.kind = kind;
         this.role = role;
         this.piece = piece;
      }

      @Override
      public void vertex(float x, float y, float z, float r, float g, float b, float a, float u, float v, int overlay, int light, float nx, float ny, float nz) {
         this.cur[this.k++] = new float[]{x, y, z, u, v};
         if (this.k == 4) {
            // face absente du modèle (TaCZ lui donne la coordonnée de texture 0, 0) : jamais dessinée, elle ne compte dans aucune mesure
            boolean absente = true;
            for (float[] c : this.cur) absente &= c[3] == 0 && c[4] == 0;
            this.out.add(absente ? new Quad(this.cur.clone(), NONE, NONE, this.kind, this.role, this.piece)
               : new Quad(this.cur.clone(), this.part, this.alt, this.kind, this.role, this.piece));
            this.k = 0;
         }
      }

      // TaCZ passe toujours par vertex(...) complet ; le reste n'est pas utilisé
      @Override public VertexConsumer vertex(double x, double y, double z) { return this; }
      @Override public VertexConsumer color(int r, int g, int b, int a) { return this; }
      @Override public VertexConsumer uv(float u, float v) { return this; }
      @Override public VertexConsumer overlayCoords(int u, int v) { return this; }
      @Override public VertexConsumer uv2(int u, int v) { return this; }
      @Override public VertexConsumer normal(float x, float y, float z) { return this; }
      @Override public void endVertex() {}
      @Override public void defaultColor(int r, int g, int b, int a) {}
      @Override public void unsetDefaultColor() {}
   }
}
