package fr.heralisz.camo.decor.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.client.model.bedrock.BedrockCube;
import com.tacz.guns.client.resource.GunDisplayInstance;
import com.tacz.guns.client.model.bedrock.BedrockCubeBox;
import com.tacz.guns.client.model.bedrock.BedrockCubePerFace;
import com.tacz.guns.client.model.bedrock.BedrockPart;
import fr.heralisz.camo.CamoData;
import fr.heralisz.camo.decor.DecorCatalog;
import fr.heralisz.camo.decor.DecorData;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import javax.annotation.Nullable;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

/**
 * Rendu de la personnalisation des armes (stickers, StatTrack), pour toute arme TaCZ, skinnée ou non.
 * <p>Pendant que TaCZ dessine l'arme (BedrockGunModelMixin : début, BedrockPartMixin : chaque pièce), on relève la matrice de
 * chaque pièce et ses cubes ; quand le modèle est fini (BedrockModelRenduMixin, fin du rendu, le lot de l'arme est déjà envoyé)
 * on dessine par-dessus :
 * <ul>
 * <li>stickers : de vrais décalques, projetés sur les faces des cubes de la pièce (ils épousent les arêtes) ;</li>
 * <li>StatTrack : plaquette noire et chiffres orange lumineux (kills de l'arme, 10 000 au plus).</li>
 * </ul>
 * La dernière image en 1re personne est gardée (poses et cubes) pour viser l'arme à la souris dans le menu (DecorPick).
 * <p>
 * 19/11 (audit des images par seconde, point 9) : plus rien de créé à chaque image pour une arme stickée (avant, ≈ 600
 * objets par arme et par image : un os, une pièce et leurs deux matrices pour chaque pièce, la liste des stickers relue dans
 * l'objet) : os et pièces gardés d'une image à l'autre (une pièce par BedrockPart de TaCZ, un os par nom), seules leurs
 * matrices sont recopiées ; stickers et StatTrack lus une fois par données de l'objet ; StatTrack dessiné avec des vecteurs
 * de travail. L'image gardée pour le menu est une vraie copie (faite seulement écran ouvert).
 */
public final class DecorRender {
   public static final ResourceLocation STICKERS = new ResourceLocation("heralisz_camo", "textures/decor/stickers.png");
   public static final ResourceLocation DIGITS = new ResourceLocation("heralisz_camo", "textures/decor/stattrack_digits.png");
   public static final ResourceLocation PLATE = new ResourceLocation("heralisz_camo", "textures/decor/stattrack_plate.png");
   /** Planche des stickers : cases de 128 px, 8 par ligne, 1024 x 512. */
   private static final int COLS = 8, ROWS = 4;
   /** Taille d'un sticker d'échelle 1 (pixels du modèle). */
   public static final float STICKER_PX = 4.2F;
   /** Plaquette StatTrack d'échelle 1 (pixels du modèle). */
   public static final float PLATE_W = 7.2F, PLATE_H = 2.5F;

   /** Os nommé du modèle (repère où sont rangés les éléments posés) : matrice au moment de son dessin (unités = blocs). */
   public record Bone(String name, Matrix4f pose, Matrix3f normal) {
   }

   /**
    * Pièce qui porte des cubes. Chez TaCZ ce sont des sous-pièces sans nom (un cube chacune, avec son pivot et sa rotation),
    * rattachées ici à leur os nommé le plus proche.
    */
   public record Piece(String bone, Matrix4f pose, Matrix3f normal, List<float[]> cubes, List<float[]> faces) {
   }

   /**
    * Cubes et faces d'une pièce, relus une fois, et sa place dans son bloc (null : elle est le bloc). Les boîtes de ses cubes et de
    * ses faces (gonflées chez certains cubes), dans le repère du bloc, écartent d'une comparaison les pièces loin d'un autocollant.
    */
   private record Morceau(List<float[]> cubes, List<float[]> faces, @Nullable Matrix4f place, @Nullable Matrix4f inverse, @Nullable Matrix3f normale,
                          float[] boite, float[] boiteFaces) {
      Morceau(List<float[]> cubes, List<float[]> faces, @Nullable Matrix4f place, @Nullable Matrix3f normale) {
         this(cubes, faces, place, place == null ? null : new Matrix4f(place).invert(), normale, boite(cubes, false, place), boite(faces, true, place));
      }

      private static float[] boite(List<float[]> l, boolean faces, @Nullable Matrix4f place) {
         Vector3f p = new Vector3f(), lo = new Vector3f(Float.MAX_VALUE), hi = new Vector3f(-Float.MAX_VALUE);
         for (float[] c : l) {
            for (int i = 0; i < (faces ? 4 : 8); i++) {
               if (faces) p.set(c[i * 3], c[i * 3 + 1], c[i * 3 + 2]);
               else p.set((i & 1) == 0 ? c[0] : c[3], (i & 2) == 0 ? c[1] : c[4], (i & 4) == 0 ? c[2] : c[5]);
               if (place != null) place.transformPosition(p.div(16F)).mul(16F);
               lo.min(p);
               hi.max(p);
            }
         }
         // un peu large : jamais plus petite que la pièce, malgré les arrondis
         return new float[] {lo.x - 0.01F, lo.y - 0.01F, lo.z - 0.01F, hi.x + 0.01F, hi.y + 0.01F, hi.z + 0.01F};
      }

      /** Repère du bloc -> repère de la pièce. */
      Matrix4f vers(Matrix4f versBloc, Matrix4f out) {
         return this.inverse == null ? out.set(versBloc) : this.inverse.mul(versBloc, out);
      }
   }

   /**
    * Ce qui bouge d'un seul bloc (24/12). Dessinée par TaCZ, chaque pièce est un bloc à elle seule ; dans une arme gardée toute
    * prête (Maillages), une pièce nommée et ses cubes tournés n'en font qu'un : trente blocs à suivre au lieu de trois cents pièces.
    */
   public static final class Bloc {
      private final String os;
      private final Morceau[] morceaux;
      private final float[] boite;
      private final Matrix4f pose = new Matrix4f();
      private final Matrix3f normal = new Matrix3f();

      private Bloc(String os, Morceau[] morceaux, float[] boite) {
         this.os = os;
         this.morceaux = morceaux;
         this.boite = boite;
      }

      private static Bloc de(String os, Morceau[] morceaux) {
         if (morceaux.length == 1) return new Bloc(os, morceaux, morceaux[0].boite);
         float[] b = {Float.MAX_VALUE, Float.MAX_VALUE, Float.MAX_VALUE, -Float.MAX_VALUE, -Float.MAX_VALUE, -Float.MAX_VALUE};
         for (Morceau m : morceaux) {
            for (int i = 0; i < 3; i++) {
               b[i] = Math.min(b[i], m.boite[i]);
               b[i + 3] = Math.max(b[i + 3], m.boite[i + 3]);
            }
         }
         return new Bloc(os, morceaux, b);
      }
   }

   /** Image gardée pour viser l'arme au menu ; gunLen = longueur de l'arme (pixels du modèle). */
   public record Snapshot(Map<String, Bone> bones, List<Piece> pieces, Matrix4f proj, long time, float gunLen) {
   }

   /**
    * Côté d'un sticker d'échelle 1 selon la longueur de l'arme : les armes TaCZ gardent leurs proportions réelles (un Deagle fait
    * ~13 px, un AK ~42 px), donc un sticker de taille fixe couvrirait tout un pistolet.
    */
   public static float stickerPx(float gunLen) {
      return Math.max(2.2F, Math.min(STICKER_PX, gunLen * 0.16F));
   }

   private static boolean active;
   /** Une erreur est sortie du dessin des stickers (voir {@link #endModel}). */
   private static boolean enPanne;
   private static Object gunModel;
   private static ItemStack gun = ItemStack.EMPTY;
   private static ItemDisplayContext ctx = ItemDisplayContext.NONE;
   private static int light;
   private static final Map<String, Bone> BONES = new HashMap<>();
   private static final List<Bloc> BLOCS = new ArrayList<>();
   /** Os nommés en cours de dessin (TaCZ ne renseigne pas toujours BedrockPart.parent). */
   private static final ArrayDeque<BedrockPart> STACK = new ArrayDeque<>();
   /**
    * Cubes d'une pièce (pixels, repère de la pièce) et leurs faces, relus une fois : 4 sommets, leurs UV dans la texture de l'arme
    * et la normale (23 valeurs par face). Les stickers se posent dessus.
    */
   private static final Map<BedrockPart, Morceau[]> MORCEAUX = new WeakHashMap<>();
   private static final Morceau[] AUCUN = new Morceau[0];
   private static final String ROOT = "#root";
   /** Bloc gardé par BedrockPart (ses matrices sont recopiées à chaque image ; cubes et faces sont ceux de la pièce). */
   private static final Map<BedrockPart, Bloc> BLOC_DE = new WeakHashMap<>();
   /** Os gardés par nom (un par nom d'os des modèles : leurs matrices sont recopiées à chaque image). */
   private static final Map<String, Bone> OS_DE = new HashMap<>();
   /** Pièces déjà relevées pour l'arme en cours (vidé à chaque arme ; rien de créé tant qu'il ne grandit pas). */
   private static final java.util.IdentityHashMap<Object, Boolean> VUES = new java.util.IdentityHashMap<>();
   /** Modèle étranger à l'arme, dessiné pendant elle (douille éjectée) : ses pièces ne portent pas les stickers. */
   private static boolean etranger;
   public static volatile Snapshot lastFp;
   /** Aperçu au menu (placement en cours) : élément fantôme dessiné en plus sur l'arme tenue. */
   @Nullable public static volatile Ghost ghost;

   /** Élément en cours de placement : type (0 sticker, 2 StatTrack), dessin, finition, pose ; skip = élément déjà posé masqué. */
   public record Ghost(int kind, String id, int finish, DecorData.Placement at, int skip) {
   }

   private DecorRender() {
   }

   // ------------------------------------------------------------------ relevé pendant le rendu de TaCZ
   public static void beginGun(Object model, ItemStack stack, ItemDisplayContext context, int packedLight) {
      boolean menu = context.firstPerson() && RefitDecorTab.open;
      active = context != ItemDisplayContext.GUI && !enPanne && (DecorData.any(stack) || menu);
      gunModel = model;
      gun = stack;
      ctx = context;
      light = packedLight;
      BONES.clear();
      BLOCS.clear();
      STACK.clear();
      VUES.clear();
      relOs = null;
      etranger = false;
   }

   /** Vrai pendant le dessin d'une arme à autocollants ou StatTrack (accessoires compris) : chaque pièce dessinée par TaCZ est relevée. */
   public static boolean actif() {
      return active && !etranger;
   }

   /** Un modèle TaCZ commence ou finit son dessin : est-ce une douille, qui passe devant l'arme sans en faire partie ? */
   public static void etranger(boolean oui) {
      etranger = oui;
   }

   /**
    * Vrai si l'écran de l'arme garde cette image pour viser à la souris (DecorPick, pièce par pièce) : TaCZ dessine alors l'arme.
    * Sinon une arme gardée toute prête donne ses blocs elle-même ({@link #onBloc}).
    */
   public static boolean photographiee() {
      return ctx.firstPerson() && (RefitDecorTab.open || Minecraft.getInstance().screen != null);
   }

   /** Bloc d'une arme gardée : ses pièces et leur place, repère du bloc (matrice identité pour la pièce nommée elle-même). */
   public static Bloc bloc(String os, List<BedrockPart> pieces, List<Matrix4f> places, List<Matrix3f> normales) {
      List<Morceau> l = new ArrayList<>();
      for (int i = 0; i < pieces.size(); i++) {
         Matrix4f place = places.get(i);
         for (Morceau m : morceaux(pieces.get(i))) {
            l.add(place == null ? m : new Morceau(m.cubes, m.faces, place, normales.get(i)));
         }
      }
      return Bloc.de(os, l.toArray(AUCUN));
   }

   /** Une pièce nommée visible d'une arme gardée ou de son accessoire, dans l'ordre du dessin : le premier os d'un nom est le bon. */
   public static void onOs(String nom, Matrix4f pose, Matrix3f normale) {
      if (!BONES.containsKey(nom)) BONES.put(nom, os(nom, pose, normale));
   }

   /** Ses cubes, juste après. */
   public static void onBloc(Bloc b, Matrix4f pose, Matrix3f normale) {
      if (b.morceaux.length > 0) ajouter(b, pose, normale);
   }

   private static void ajouter(Bloc b, Matrix4f pose, Matrix3f normale) {
      // dessiné deux fois dans la même arme : un bloc à part pour la 2e fois
      if (VUES.put(b.morceaux, Boolean.TRUE) != null) b = new Bloc(b.os, b.morceaux, b.boite);
      b.pose.set(pose);
      b.normal.set(normale);
      BLOCS.add(b);
   }

   private static Morceau[] morceaux(BedrockPart part) {
      return MORCEAUX.computeIfAbsent(part, p -> {
         List<float[]> cubes = readCubes(p);
         return cubes.isEmpty() ? AUCUN : new Morceau[] {new Morceau(cubes, readFaces(p), null, null)};
      });
   }

   /** Juste avant que la pièce dessine ses cubes (pose de la pièce en haut de la pile). */
   public static void onPart(BedrockPart part, PoseStack ps) {
      if (!actif()) return;
      PoseStack.Pose last = ps.last();
      if (part.name != null) {
         STACK.push(part);
         onOs(part.name, last.pose(), last.normal());
      }
      if (part.cubes.isEmpty()) return;
      Morceau[] morceaux = morceaux(part);
      if (morceaux.length == 0) return;
      String bone = part.name != null ? part.name : STACK.isEmpty() ? ROOT : STACK.peek().name;
      if (bone.equals(ROOT)) onOs(ROOT, last.pose(), last.normal());
      Bloc b = BLOC_DE.get(part);
      if (b == null || !b.os.equals(bone)) {
         b = Bloc.de(bone, morceaux);
         if (!VUES.containsKey(morceaux)) BLOC_DE.put(part, b);
      }
      ajouter(b, last.pose(), last.normal());
   }

   /** Os gardé pour ce nom, matrices de l'image en cours. */
   private static Bone os(String nom, Matrix4f pose, Matrix3f normale) {
      Bone b = OS_DE.get(nom);
      if (b == null) {
         b = new Bone(nom, new Matrix4f(), new Matrix3f());
         OS_DE.put(nom, b);
      }
      b.pose().set(pose);
      b.normal().set(normale);
      return b;
   }

   /** Fin du dessin d'une pièce (enfants compris). */
   public static void onPartEnd(BedrockPart part) {
      if (!STACK.isEmpty() && STACK.peek() == part) STACK.pop();
   }

   private static List<float[]> readCubes(BedrockPart part) {
      List<float[]> cubes = new ArrayList<>(part.cubes.size());
      for (BedrockCube c : part.cubes) {
         if (c instanceof BedrockCubeBox b) cubes.add(new float[] {b.minX, b.minY, b.minZ, b.maxX, b.maxY, b.maxZ});
         else if (c instanceof BedrockCubePerFace b) cubes.add(new float[] {b.minX, b.minY, b.minZ, b.maxX, b.maxY, b.maxZ});
      }
      return cubes;
   }

   private static List<float[]> readFaces(BedrockPart part) {
      List<float[]> out = new ArrayList<>();
      for (BedrockCube c : part.cubes) {
         com.tacz.guns.client.model.bedrock.BedrockPolygon[] polys = c instanceof BedrockCubeBox b ? ((fr.heralisz.camo.mixin.BedrockCubeBoxAccessor) b).heralisz$polygons()
            : c instanceof BedrockCubePerFace b ? ((fr.heralisz.camo.mixin.BedrockCubePerFaceAccessor) b).heralisz$polygons() : null;
         if (polys == null) continue;
         for (var poly : polys) {
            if (poly == null || poly.vertices.length != 4) continue;
            float[] f = new float[23];
            for (int i = 0; i < 4; i++) {
               var v = poly.vertices[i];
               f[i * 3] = v.pos.x();
               f[i * 3 + 1] = v.pos.y();
               f[i * 3 + 2] = v.pos.z();
               f[12 + i * 2] = v.u;
               f[13 + i * 2] = v.v;
            }
            // face vide (UV par face absentes) : sommets confondus
            float ex = Math.abs(f[0] - f[6]) + Math.abs(f[1] - f[7]) + Math.abs(f[2] - f[8]);
            if (ex < 1e-4F) continue;
            f[20] = poly.normal.x();
            f[21] = poly.normal.y();
            f[22] = poly.normal.z();
            out.add(f);
         }
      }
      return out;
   }

   public static void endModel(Object model) {
      if (!active || model != gunModel) return;
      active = false;
      STACK.clear();
      // image gardée seulement écran ouvert (seul DecorPick la lit, depuis l'écran de l'arme, et seulement fraîche) : en jeu,
      // plus de copie des os et des pièces à chaque image
      if (photographiee()) lastFp = new Snapshot(copieOs(), copiePieces(),
         new Matrix4f(com.mojang.blaze3d.systems.RenderSystem.getProjectionMatrix()), System.currentTimeMillis(), gunLength());
      try {
         draw();
      } catch (RuntimeException | LinkageError e) {
         // filet : jamais de jeu planté pour un autocollant ; ils ne sont plus dessinés jusqu'au prochain lancement
         enPanne = true;
         com.mojang.logging.LogUtils.getLogger().error("[Armes] autocollants et StatTrack arrêtés après une erreur", e);
      } finally {
         BONES.clear();
         BLOCS.clear();
         gun = ItemStack.EMPTY;
      }
   }

   /** Copies des os et des pièces de l'image (gardés d'une image à l'autre : l'image du menu ne doit pas bouger avec eux). */
   private static Map<String, Bone> copieOs() {
      Map<String, Bone> out = new HashMap<>();
      for (Bone b : BONES.values()) out.put(b.name(), new Bone(b.name(), new Matrix4f(b.pose()), new Matrix3f(b.normal())));
      return out;
   }

   private static List<Piece> copiePieces() {
      List<Piece> out = new ArrayList<>(BLOCS.size());
      for (Bloc b : BLOCS) {
         for (Morceau m : b.morceaux) {
            Matrix4f pose = new Matrix4f(b.pose);
            Matrix3f normale = new Matrix3f(b.normal);
            out.add(new Piece(b.os, m.place == null ? pose : pose.mul(m.place), m.normale == null ? normale : normale.mul(m.normale), m.cubes, m.faces));
         }
      }
      return out;
   }

   // ------------------------------------------------------------------ données lues une fois par objet
   /**
    * Stickers (clés de décalque, null pour un dessin inconnu : l'index reste celui de la liste) et StatTrack d'une arme, lus
    * une fois par données de l'objet : la clé est l'objet même de ses données (le client reçoit une nouvelle pile à chaque
    * changement, le serveur seul les écrit). Quelques armes à la fois à l'écran : 8 places, la plus ancienne remplacée.
    */
   private record Lu(Object donnees, CleSticker[] cles, @Nullable DecorData.Placement statTrak) {
   }

   private static final Lu[] LUS = new Lu[8];
   private static int lusTour;
   private static final Lu RIEN = new Lu(null, new CleSticker[0], null);

   private static Lu lire(ItemStack stack) {
      Object d = DecorData.donnees(stack);
      if (d == null) return RIEN;
      for (Lu l : LUS) {
         if (l != null && l.donnees == d) return l;
      }
      List<DecorData.Sticker> stickers = DecorData.stickers(stack);
      CleSticker[] cles = new CleSticker[stickers.size()];
      for (int i = 0; i < cles.length; i++) {
         DecorData.Sticker s = stickers.get(i);
         DecorCatalog.Sticker c = DecorCatalog.Sticker.byId(s.id());
         cles[i] = c == null ? null : new CleSticker(s.at(), c.ordinal(), s.finish());
      }
      Lu l = new Lu(d, cles, DecorData.statTrak(stack));
      LUS[lusTour] = l;
      lusTour = (lusTour + 1) % LUS.length;
      return l;
   }

   // ------------------------------------------------------------------ dessin
   private static void draw() {
      MultiBufferSource.BufferSource bs = Minecraft.getInstance().renderBuffers().bufferSource();
      Ghost g = ctx.firstPerson() ? ghost : null;
      Lu lu = lire(gun);
      CleSticker[] cles = lu.cles;
      if (cles.length > 0 || g != null && g.kind == 0) {
         RenderType type = StickerRenderType.get(gunTexture());
         VertexConsumer vc = bs.getBuffer(type);
         for (int i = 0; i < cles.length; i++) {
            if (g != null && g.kind == 0 && g.skip == i) continue;
            if (cles[i] != null) sticker(vc, cles[i]);
         }
         if (g != null && g.kind == 0) {
            DecorCatalog.Sticker d = DecorCatalog.Sticker.byId(g.id);
            if (d != null) sticker(vc, new CleSticker(g.at, d.ordinal(), g.finish));
         }
         bs.endBatch(type);
      }
      DecorData.Placement st = lu.statTrak;
      if (g != null && g.kind == 2) st = g.at;
      if (st != null) statTrak(bs, st, Math.min(DecorData.MAX_SHOWN, CamoData.kills(gun)));
   }

   /** Repère local d'un élément posé : point (px), normale, haut (tourné de rot), droite. */
   private static Vector3f[] basis(DecorData.Placement a, float det) {
      Vector3f n = new Vector3f(a.nx(), a.ny(), a.nz()).normalize();
      Vector3f u = new Vector3f(a.ux(), a.uy(), a.uz());
      u.sub(new Vector3f(n).mul(u.dot(n)));
      if (u.lengthSquared() < 1e-6F) u = Math.abs(n.y) < 0.9F ? new Vector3f(0, -1, 0) : new Vector3f(0, 0, -1);
      u.normalize();
      // rotation autour de la normale
      u.rotateAxis((float) Math.toRadians(a.rot()), n.x, n.y, n.z);
      Vector3f r = new Vector3f(u).cross(n);
      if (det < 0) r.negate();
      return new Vector3f[] {new Vector3f(a.px(), a.py(), a.pz()), n, u, r};
   }

   // ------------------------------------------------------------------ stickers : décalques projetés sur les faces
   static final float[][] FACES = {
      {1, 0, 0}, {-1, 0, 0}, {0, 1, 0}, {0, -1, 0}, {0, 0, 1}, {0, 0, -1}};

   /** Texture du modèle d'arme en cours (principal ou simplifié) : le sticker ne se pose que sur ses pixels opaques. */
   private static ResourceLocation gunTexture() {
      GunDisplayInstance d = TimelessAPI.getGunDisplay(gun).orElse(null);
      if (d == null) return WHITE;
      if (d.getGunModel() == gunModel) return d.getModelTexture();
      var lod = d.getLodModel();
      if (lod != null && lod.getLeft() == gunModel) return lod.getRight();
      return d.getModelTexture();
   }

   private static final ResourceLocation WHITE = new ResourceLocation("minecraft", "textures/misc/white.png");

   /**
    * Sticker = vrai décalque qui épouse l'arme :
    * <ul>
    * <li>posé sur les faces réelles des cubes de toutes les pièces autour (culasse, carcasse, garde-main... pas seulement l'os
    * où on l'a collé) : il passe par-dessus une carcasse plus épaisse au lieu de disparaître dessous ;</li>
    * <li>faces tournées vers lui : projection à plat ; faces de côté (dessus de la culasse, rebord) : on « déplie » le sticker
    * par-dessus l'arête (la distance parcourue sur la face prolonge le dessin), il se replie au lieu de s'arrêter net ;</li>
    * <li>chaque sommet porte l'UV de la texture de l'arme dessous : le shader ne dessine pas là où l'arme est transparente
    * (cubes invisibles, découpes) — plus de sticker qui flotte dans le vide.</li>
    * </ul>
    * Audit du 02/11 (mineur 11) : la géométrie du décalque (pièces proches, faces cachées, découpe, dépliage) était refaite
    * à chaque image pour chaque arme visible. Elle est maintenant gardée par modèle d'arme et par sticker (pose, dessin,
    * finition), dans le repère de chaque pièce ; chaque image ne fait plus que vérifier que les pièces n'ont pas bougé les
    * unes par rapport aux autres (sinon, pendant une animation de culasse ou de chargeur, celles qui ont bougé sont refaites :
    * {@link #calculer}) et renvoyer les sommets. Même dessin.
    */
   private static void sticker(VertexConsumer vc, CleSticker cle) {
      DecorData.Placement at = cle.at();
      Bone bone = BONES.get(at.bone());
      if (bone == null) return;
      int n = BLOCS.size();
      float[] rel = relatifs(bone, n);
      Map<CleSticker, Decal[]> parModele = DECALS.get(gunModel);
      if (parModele == null) {
         parModele = new HashMap<>();
         DECALS.put(gunModel, parModele);
      }
      Decal[] gardes = parModele.get(cle);
      if (gardes == null) {
         if (parModele.size() >= DECALS_PAR_MODELE) parModele.clear();
         gardes = new Decal[VARIANTES];
         parModele.put(cle, gardes);
      }
      int i = 0;
      while (i < VARIANTES && gardes[i] != null && !gardes[i].valable(rel, n, at)) i++;
      Decal d = i < VARIANTES ? gardes[i] : null;
      if (d == null) {
         // mêmes pièces, ailleurs (culasse, chargeur) : on repart du plus ancien de ces calculs
         for (int j = i - 1; d == null && j >= 0; j--) {
            if (!gardes[j].memesBlocs()) continue;
            d = gardes[j];
            i = j;
         }
         if (d == null) {
            d = new Decal(n, cle.finish());
            i = Math.min(i, VARIANTES - 1);
         }
         calculer(d, rel, bone, cle.cell(), at);
      }
      // le dernier servi passe devant : c'est le plus ancien qui laisse sa place
      System.arraycopy(gardes, 0, gardes, 1, i);
      gardes[0] = d;
      d.emettre(vc);
   }

   /** Repère os -> bloc de chaque bloc de l'image (16 nombres chacun), dans un tableau réutilisé (stickers du même os : une fois). */
   private static float[] relatifs(Bone bone, int n) {
      if (relOs == bone) return REL;
      if (REL.length < n * 16) REL = new float[Math.max(n * 16, REL.length * 2)];
      for (int i = 0; i < n; i++) {
         SCRATCH.set(BLOCS.get(i).pose).invert().mul(bone.pose).get(REL, i * 16);
      }
      relOs = bone;
      return REL;
   }

   /** Os dont REL donne les repères, pour l'arme en cours. */
   @Nullable private static Bone relOs;

   private static float[] REL = new float[64 * 16];
   private static final Matrix4f SCRATCH = new Matrix4f();
   /** Écart toléré entre deux images pour une pièce « qui n'a pas bougé » (bruit des calculs ; 1/1000 de bloc). */
   private static final float EPS_RELATIF = 1e-3F;
   private static final int DECALS_PAR_MODELE = 128;
   /**
    * Calculs gardés par sticker. La même arme se dessine souvent de plusieurs façons dans la même image : en main par TaCZ
    * ({@link #photographiee}) et gardée toute prête sur le personnage, inventaire ouvert ; culasse en mouvement chez un joueur, au
    * repos chez un autre. Avec un seul, chaque dessin déferait le calcul de l'autre, et tout serait refait à chaque image.
    */
   private static final int VARIANTES = 3;
   /** Géométrie gardée : modèle d'arme -> sticker -> ses derniers décalques, le plus récent d'abord (oubliée avec le modèle). */
   private static final Map<Object, Map<CleSticker, Decal[]>> DECALS = new WeakHashMap<>();

   private record CleSticker(DecorData.Placement at, int cell, int finish) {
   }

   /**
    * Décalque d'un sticker, rangé par bloc et dans le repère de chacun (24/12) : quand une pièce bouge (culasse à chaque tir,
    * chargeur), elle seule est refaite, et ce qu'elle cache ou découvre ; avant, tout ce qui entoure le sticker l'était.
    */
   private static final class Decal {
      final int nbBlocs;
      /** Repère os -> bloc de chaque bloc, à son dernier calcul. */
      final float[] relatifs;
      final Object[] blocs;
      /** Pièces de chaque bloc à portée du sticker (null : aucune), les seules dont son dessin dépend ; et leurs faces qu'il touche. */
      final Proche[][] proches;
      final Face[][] faces;
      final float rouge;
      boolean neuf = true;

      Decal(int n, int finish) {
         this.nbBlocs = n;
         this.relatifs = new float[n * 16];
         this.blocs = new Object[n];
         this.proches = new Proche[n][];
         this.faces = new Face[n][];
         for (int i = 0; i < n; i++) this.blocs[i] = BLOCS.get(i).morceaux;
         this.rouge = finish / 255F + 0.5F / 255F;
      }

      /** Mêmes pièces dans l'image en cours (mêmes faces, même ordre), où qu'elles soient. */
      boolean memesBlocs() {
         if (BLOCS.size() != nbBlocs) return false;
         for (int i = 0; i < nbBlocs; i++) if (blocs[i] != BLOCS.get(i).morceaux) return false;
         return true;
      }

      /**
       * Mêmes pièces, et aucune de celles qui comptent n'a bougé par rapport à l'os du sticker. Une pièce qui bouge loin de lui
       * (chargeur, culasse) ne change rien à son dessin.
       */
      boolean valable(float[] rel, int n, DecorData.Placement at) {
         if (!memesBlocs()) return false;
         float portee = 0;
         for (int i = 0; i < n; i++) {
            if (!bouge(rel, i * 16)) continue;
            if (portee == 0) portee = portee(at);
            if (proches[i] != null) return false;
            Bloc b = BLOCS.get(i);
            DEPLACEE.set(rel, i * 16).transformPosition(PLACE.set(at.px(), at.py(), at.pz()).div(16F)).mul(16F);
            if (!loin(b.boite, PLACE, portee)) {
               for (Morceau m : b.morceaux) if (!loin(m.boite, PLACE, portee) && proche(m, m.vers(DEPLACEE, VERS), at, portee)) return false;
            }
            System.arraycopy(rel, i * 16, relatifs, i * 16, 16);
         }
         return true;
      }

      /** Une pièce réduite à rien par une animation (chargeur caché par une échelle nulle) n'a plus de repère (NaN) : elle « bouge ». */
      boolean bouge(float[] rel, int o) {
         for (int i = o; i < o + 16; i++) if (!(Math.abs(rel[i] - relatifs[i]) <= EPS_RELATIF)) return true;
         return false;
      }

      void emettre(VertexConsumer vc) {
         Vector3f nn = NORMALE, p = POINT;
         for (int i = 0; i < nbBlocs; i++) {
            if (faces[i] == null) continue;
            Bloc b = BLOCS.get(i);
            for (Face f : faces[i]) {
               if (f.cache >= 0) continue;
               float[] s = f.sommets;
               for (int o = 0; o < s.length; o += 10) {
                  nn.set(s[o + 7], s[o + 8], s[o + 9]);
                  b.normal.transform(nn);
                  b.pose.transformPosition(p.set(s[o], s[o + 1], s[o + 2]));
                  vc.vertex(p.x, p.y, p.z, rouge, 0, 0, 1, s[o + 3], s[o + 4], Math.round(s[o + 5]) & 0xFFFF | Math.round(s[o + 6]) << 16, light,
                     nn.x, nn.y, nn.z);
               }
            }
         }
      }
   }

   /** Morceau de sticker posé sur une face d'une pièce : 10 nombres par sommet (x y z, u v, recouvrement, normale), repère du bloc. */
   private static final class Face {
      final float[] sommets;
      /** Point juste devant la face (repère de l'os) : dans un cube collé contre elle, elle est cachée. */
      final float x, y, z;
      /** Bloc qui la cache, ou -1. */
      int cache = -1;

      Face(float[] sommets, Vector3f devant) {
         this.sommets = sommets;
         this.x = devant.x;
         this.y = devant.y;
         this.z = devant.z;
      }
   }

   private static final Vector3f NORMALE = new Vector3f(), POINT = new Vector3f(), PLACE = new Vector3f();
   private static final Matrix4f DEPLACEE = new Matrix4f(), VERS = new Matrix4f();

   /** Distance (pixels) au-delà de laquelle une pièce ne compte pas pour cet autocollant. */
   private static float portee(DecorData.Placement at) {
      return stickerPx(gunLength()) * at.scale() * 0.75F + 1F;
   }

   /** La boîte est tout entière hors de portée du point : inutile de regarder ses cubes. */
   private static boolean loin(float[] b, Vector3f p, float portee) {
      float ex = Math.max(Math.max(b[0] - p.x, p.x - b[3]), 0), ey = Math.max(Math.max(b[1] - p.y, p.y - b[4]), 0),
         ez = Math.max(Math.max(b[2] - p.z, p.z - b[5]), 0);
      return ex * ex + ey * ey + ez * ez >= portee * portee;
   }

   /** Un cube au moins de la pièce est à portée du point de pose ({@code versPiece} : repère de l'os vers celui de la pièce). */
   private static boolean proche(Morceau m, Matrix4f versPiece, DecorData.Placement at, float portee) {
      Vector3f p = versPiece.transformPosition(POINT.set(at.px(), at.py(), at.pz()).div(16F)).mul(16F);
      for (float[] c : m.cubes) {
         float ex = Math.max(Math.max(c[0] - p.x, p.x - c[3]), 0), ey = Math.max(Math.max(c[1] - p.y, p.y - c[4]), 0),
            ez = Math.max(Math.max(c[2] - p.z, p.z - c[5]), 0);
         if (ex * ex + ey * ey + ez * ez < portee * portee) return true;
      }
      return false;
   }

   /** Pièce à portée de l'autocollant : les repères de l'os vers son bloc, vers elle et depuis elle. */
   private static final class Proche {
      final Morceau piece;
      final Matrix4f versBloc, vers;
      /** Faux : toutes ses faces sont trop loin du plan de l'autocollant ; elle ne peut que cacher les autres. */
      final boolean recoit;
      private Matrix4f depuis;

      Proche(Morceau piece, Matrix4f versBloc, Matrix4f vers, boolean recoit) {
         this.piece = piece;
         this.versBloc = versBloc;
         this.vers = vers;
         this.recoit = recoit;
      }

      Matrix4f depuis() {
         if (this.depuis == null) this.depuis = new Matrix4f(this.vers).invert();
         return this.depuis;
      }
   }

   /** Une face de cette boîte peut être assez près du plan de l'autocollant (point p, normale n) pour le porter : voir decal(). */
   private static boolean presDuPlan(float[] b, Vector3f p, Vector3f n, float size) {
      float profondeur = ((b[0] + b[3]) * 0.5F - p.x) * n.x + ((b[1] + b[4]) * 0.5F - p.y) * n.y + ((b[2] + b[5]) * 0.5F - p.z) * n.z;
      float demi = ((b[3] - b[0]) * Math.abs(n.x) + (b[4] - b[1]) * Math.abs(n.y) + (b[5] - b[2]) * Math.abs(n.z)) * 0.5F;
      return !(Math.abs(profondeur) - demi > 0.45F * size + 0.65F);
   }

   /** Blocs à portée du sticker, et ceux qui viennent d'être refaits (rangs), le temps d'un calcul. */
   private static int[] PRES = new int[64], REFAITS = new int[64];

   /** Calcul du décalque : tout la première fois, puis seulement les blocs qui ont bougé et les faces qu'ils cachent ou découvrent. */
   private static void calculer(Decal d, float[] rel, Bone bone, int cell, DecorData.Placement at) {
      Vector3f[] bb = basis(at, bone.pose.determinant());
      float size = stickerPx(gunLength()) * at.scale(), portee = portee(at);
      float u0 = (cell % COLS) / (float) COLS, v0 = (cell / COLS) / (float) ROWS;
      int n = d.nbBlocs, pres = 0, refaits = 0;
      if (PRES.length < n) {
         PRES = new int[n * 2];
         REFAITS = new int[n * 2];
      }
      boolean[] change = new boolean[n];
      for (int i = 0; i < n; i++) {
         if (d.neuf || d.bouge(rel, i * 16)) {
            System.arraycopy(rel, i * 16, d.relatifs, i * 16, 16);
            boolean avant = d.proches[i] != null;
            d.proches[i] = aPortee(i, rel, bb, at, portee, size);
            d.faces[i] = d.proches[i] == null ? null : poser(d.proches[i], bb, size, u0, v0);
            if (avant || d.proches[i] != null) {
               change[i] = true;
               REFAITS[refaits++] = i;
            }
         }
         if (d.proches[i] != null) PRES[pres++] = i;
      }
      d.neuf = false;
      if (refaits == 0) return;
      for (int k = 0; k < pres; k++) {
         int i = PRES[k];
         for (Face f : d.faces[i]) {
            boolean tout = change[i] || f.cache >= 0 && change[f.cache];
            if (!tout && f.cache >= 0) continue;   // toujours cachée par une pièce qui n'a pas bougé
            f.cache = -1;
            int[] l = tout ? PRES : REFAITS;
            for (int m = 0, nb = tout ? pres : refaits; m < nb && f.cache < 0; m++) {
               if (d.proches[l[m]] != null && cachee(f, d.proches[l[m]])) f.cache = l[m];
            }
         }
      }
   }

   /** Pièces d'un bloc à portée du sticker, ou null. */
   @Nullable
   private static Proche[] aPortee(int i, float[] rel, Vector3f[] bb, DecorData.Placement at, float portee, float size) {
      Bloc b = BLOCS.get(i);
      DEPLACEE.set(rel, i * 16).transformPosition(PLACE.set(bb[0]).div(16F)).mul(16F);
      if (loin(b.boite, PLACE, portee)) return null;
      List<Proche> l = null;
      Matrix4f versBloc = null;
      Vector3f normale = null;
      for (Morceau m : b.morceaux) {
         if (loin(m.boite, PLACE, portee) || !proche(m, m.vers(DEPLACEE, VERS), at, portee)) continue;
         if (l == null) {
            l = new ArrayList<>();
            versBloc = new Matrix4f(DEPLACEE);
            normale = versBloc.transformDirection(new Vector3f(bb[1])).normalize();
         }
         l.add(new Proche(m, versBloc, m.place == null ? versBloc : new Matrix4f(VERS), presDuPlan(m.boiteFaces, PLACE, normale, size)));
      }
      return l == null ? null : l.toArray(new Proche[0]);
   }

   /** Morceaux du sticker sur les faces de ces pièces (le dessin d'avant, mot pour mot, mais gardé au lieu d'être envoyé). */
   private static Face[] poser(Proche[] pieces, Vector3f[] bb, float size, float u0, float v0) {
      List<Face> l = new ArrayList<>();
      Vector3f tmp = new Vector3f();
      for (Proche pr : pieces) {
         if (!pr.recoit) continue;
         Vector3f P = pr.vers.transformPosition(tmp.set(bb[0]).div(16F), new Vector3f()).mul(16F);
         Vector3f N = pr.vers.transformDirection(new Vector3f(bb[1])).normalize();
         Vector3f V = pr.vers.transformDirection(new Vector3f(bb[2])).normalize();
         Vector3f R = pr.vers.transformDirection(new Vector3f(bb[3])).normalize();
         for (float[] f : pr.piece.faces) {
            Face x = decal(pr, f, P, N, V, R, size, u0, v0);
            if (x != null) l.add(x);
         }
      }
      return l.toArray(new Face[0]);
   }

   /** Un cube de ces pièces (toutes du même bloc) est collé contre la face (faces internes d'un empilement) : on n'y pose rien. */
   private static boolean cachee(Face f, Proche[] pieces) {
      Vector3f b = pieces[0].versBloc.transformPosition(PLACE.set(f.x, f.y, f.z)).mul(16F), q = NORMALE;
      for (Proche pr : pieces) {
         float[] o = pr.piece.boite;
         if (b.x < o[0] || b.x > o[3] || b.y < o[1] || b.y > o[4] || b.z < o[2] || b.z > o[5]) continue;
         pr.vers.transformPosition(q.set(f.x, f.y, f.z)).mul(16F);
         for (float[] c : pr.piece.cubes) {
            if (q.x > c[0] + 0.01F && q.x < c[3] - 0.01F && q.y > c[1] + 0.01F && q.y < c[4] - 0.01F && q.z > c[2] + 0.01F && q.z < c[5] - 0.01F) return true;
         }
      }
      return false;
   }

   private static final float[] COINS = new float[8];

   /** Morceau du sticker sur cette face (4 coins et leurs textures, normale : readFaces), ou null s'il ne la touche pas. */
   @Nullable
   private static Face decal(Proche pr, float[] f, Vector3f P, Vector3f N, Vector3f V, Vector3f R, float size, float u0, float v0) {
      float fnx = f[20], fny = f[21], fnz = f[22];
      float facing = fnx * N.x + fny * N.y + fnz * N.z;
      if (facing <= -0.1F) return null;                 // face tournée à l'opposé
      boolean wrap = facing < 0.35F;                     // face de côté : on déplie par-dessus l'arête
      float tr = 0, tv = 0;
      if (wrap) {
         float tx = fnx - N.x * facing, ty = fny - N.y * facing, tz = fnz - N.z * facing;
         float tl = (float) Math.sqrt(tx * tx + ty * ty + tz * tz);
         if (tl < 1e-3F) return null;
         tr = (tx * R.x + ty * R.y + tz * R.z) / tl;
         tv = (tx * V.x + ty * V.y + tz * V.z) / tl;
      }
      // sommets dans le repère du sticker (r, v en tailles de sticker)
      float minDepth = Float.MAX_VALUE;
      float r0 = Float.MAX_VALUE, r1 = -Float.MAX_VALUE, w0 = Float.MAX_VALUE, w1 = -Float.MAX_VALUE;
      float[] rv = COINS;
      for (int i = 0; i < 4; i++) {
         float x = f[i * 3], y = f[i * 3 + 1], z = f[i * 3 + 2];
         float dx = x - P.x, dy = y - P.y, dz = z - P.z;
         float depth = -(dx * N.x + dy * N.y + dz * N.z);    // > 0 : derrière le plan du sticker
         minDepth = Math.min(minDepth, Math.abs(depth));
         float r = dx * R.x + dy * R.y + dz * R.z, v = dx * V.x + dy * V.y + dz * V.z;
         if (wrap) {
            r += depth * tr;
            v += depth * tv;
         }
         rv[i * 2] = r /= size;
         rv[i * 2 + 1] = v /= size;
         r0 = Math.min(r0, r);
         r1 = Math.max(r1, r);
         w0 = Math.min(w0, v);
         w1 = Math.max(w1, v);
      }
      // face trop loin du plan du sticker (autre côté de la pièce, fond d'une rainure...), ou tout entière d'un côté du carré
      if (minDepth > (wrap ? 0.25F : 0.45F) * size + 0.6F || r0 > 0.5F || r1 < -0.5F || w0 > 0.5F || w1 < -0.5F) return null;
      // [r, v, x, y, z, u, v]
      for (int i = 0; i < 4; i++) {
         int o = i * 7;
         DECOUPE[o] = rv[i * 2];
         DECOUPE[o + 1] = rv[i * 2 + 1];
         DECOUPE[o + 2] = f[i * 3];
         DECOUPE[o + 3] = f[i * 3 + 1];
         DECOUPE[o + 4] = f[i * 3 + 2];
         DECOUPE[o + 5] = f[12 + i * 2];
         DECOUPE[o + 6] = f[13 + i * 2];
      }
      int nb = clip();
      if (nb < 3) return null;
      float off = 0.03F, du = 1F / COLS, dv = 1F / ROWS;
      // polygone plat et convexe, en éventail de quadrilatères depuis son premier coin (le dernier plié en triangle s'il le faut) :
      // les mêmes triangles qu'un par un, en deux fois moins de sommets
      float[] s = new float[(nb - 1) / 2 * 40];
      Morceau m = pr.piece;
      Vector3f p = POINT, normale = NORMALE.set(fnx, fny, fnz);
      if (m.place != null) m.normale.transform(normale);
      for (int i = 1, o = 0; i + 1 < nb; i += 2) {
         for (int k = 0; k < 4; k++, o += 10) {
            int q = 7 * (k == 0 ? 0 : Math.min(i + k - 1, nb - 1));
            p.set((DECOUPE[q + 2] + fnx * off) / 16F, (DECOUPE[q + 3] + fny * off) / 16F, (DECOUPE[q + 4] + fnz * off) / 16F);
            if (m.place != null) m.place.transformPosition(p);   // repère de la pièce -> repère de son bloc
            s[o] = p.x;
            s[o + 1] = p.y;
            s[o + 2] = p.z;
            s[o + 3] = u0 + (DECOUPE[q] + 0.5F) * du;
            s[o + 4] = v0 + (0.5F - DECOUPE[q + 1]) * dv;
            s[o + 5] = DECOUPE[q + 5] * 32767F;
            s[o + 6] = DECOUPE[q + 6] * 32767F;
            s[o + 7] = normale.x;
            s[o + 8] = normale.y;
            s[o + 9] = normale.z;
         }
      }
      return new Face(s, pr.depuis().transformPosition(p.set((f[0] + f[3] + f[6] + f[9]) * 0.25F + f[20] * 0.12F,
         (f[1] + f[4] + f[7] + f[10]) * 0.25F + f[21] * 0.12F, (f[2] + f[5] + f[8] + f[11]) * 0.25F + f[22] * 0.12F).div(16F)));
   }

   /** Les 4 coins d'une face d'un cube (pixels). */
   static float[][] face(float[] c, int f) {
      float x0 = c[0], y0 = c[1], z0 = c[2], x1 = c[3], y1 = c[4], z1 = c[5];
      return switch (f) {
         case 0 -> new float[][] {{x1, y0, z0}, {x1, y1, z0}, {x1, y1, z1}, {x1, y0, z1}};
         case 1 -> new float[][] {{x0, y0, z0}, {x0, y0, z1}, {x0, y1, z1}, {x0, y1, z0}};
         case 2 -> new float[][] {{x0, y1, z0}, {x0, y1, z1}, {x1, y1, z1}, {x1, y1, z0}};
         case 3 -> new float[][] {{x0, y0, z0}, {x1, y0, z0}, {x1, y0, z1}, {x0, y0, z1}};
         case 4 -> new float[][] {{x0, y0, z1}, {x1, y0, z1}, {x1, y1, z1}, {x0, y1, z1}};
         default -> new float[][] {{x0, y0, z0}, {x0, y1, z0}, {x1, y1, z0}, {x1, y0, z0}};
      };
   }

   /** Polygone en cours de découpe, 7 nombres par coin (4 coins, un de plus par côté du carré ; large, pour les arrondis), et son double. */
   private static float[] DECOUPE = new float[32 * 7], DOUBLE = new float[32 * 7];
   private static final float[][] COTES = {{1, 0, 0.5F}, {-1, 0, 0.5F}, {0, 1, 0.5F}, {0, -1, 0.5F}};

   /** Découpe des 4 coins de DECOUPE (plan du sticker) au carré [-0.5, 0.5]² (Sutherland-Hodgman) ; rend le nombre de coins restants. */
   private static int clip() {
      int n = 4;
      for (float[] pl : COTES) {
         float[] p = DECOUPE, out = DOUBLE;
         int nb = 0;
         for (int i = 0; i < n; i++) {
            int a = i * 7, b = (i + 1) % n * 7;
            float da = pl[2] - (p[a] * pl[0] + p[a + 1] * pl[1]), db = pl[2] - (p[b] * pl[0] + p[b + 1] * pl[1]);
            if (da >= 0) System.arraycopy(p, a, out, nb++ * 7, 7);
            if (da >= 0 != db >= 0) {
               float t = da / (da - db);
               for (int j = 0, o = nb++ * 7; j < 7; j++) out[o + j] = p[a + j] + (p[b + j] - p[a + j]) * t;
            }
         }
         DECOUPE = out;
         DOUBLE = p;
         n = nb;
         if (n == 0) break;
      }
      return n;
   }

   // ------------------------------------------------------------------ StatTrack : plaquette et chiffres
   /** Vecteurs de travail du StatTrack (rendu sur le fil du rendu seulement). */
   private static final Vector3f[] T = new Vector3f[16];
   private static final int[] CHIFFRES = new int[5];
   private static final float[][] UV_FACE = {{0, 1}, {1, 1}, {1, 0}, {0, 0}};
   private static final float[][] UV_TRANCHE = {{0, 0.02F}, {0.02F, 0.02F}, {0.02F, 0}, {0, 0}};

   static {
      for (int i = 0; i < T.length; i++) T[i] = new Vector3f();
   }

   /** Repère de basis(), dans T[0..3] (point, normale, haut, droite) : mêmes calculs, sans rien créer. */
   private static void basisT(DecorData.Placement a, float det) {
      Vector3f n = T[1].set(a.nx(), a.ny(), a.nz()).normalize();
      Vector3f u = T[2].set(a.ux(), a.uy(), a.uz());
      u.sub(T[3].set(n).mul(u.dot(n)));
      if (u.lengthSquared() < 1e-6F) {
         if (Math.abs(n.y) < 0.9F) u.set(0, -1, 0);
         else u.set(0, 0, -1);
      }
      u.normalize();
      u.rotateAxis((float) Math.toRadians(a.rot()), n.x, n.y, n.z);
      Vector3f r = T[3].set(u).cross(n);
      if (det < 0) r.negate();
      T[0].set(a.px(), a.py(), a.pz());
   }

   private static void statTrak(MultiBufferSource.BufferSource bs, DecorData.Placement at, int kills) {
      Bone part = BONES.get(at.bone());
      if (part == null) return;
      basisT(at, part.pose.determinant());
      Vector3f P = T[0], N = T[1], V = T[2], R = T[3];
      float s = at.scale();
      float w = PLATE_W * s, h = PLATE_H * s, th = 0.3F * s;
      Vector3f c = T[4].set(N).mul(th * 0.5F + 0.02F).add(P);
      // plaquette (boîte fine) texturée
      RenderType plaque = RenderType.entityCutoutNoCull(PLATE);
      VertexConsumer plate = bs.getBuffer(plaque);
      box(plate, part, c, T[5].set(R).mul(w * 0.5F), T[6].set(V).mul(h * 0.5F), T[7].set(N).mul(th * 0.5F), light);
      bs.endBatch(plaque);
      // chiffres : 5 cases, zéros de tête éteints (seulement le fantôme « 8 »)
      int[] dg = CHIFFRES;
      int v = kills;
      for (int i = 4; i >= 0; i--) {
         dg[i] = v % 10;
         v /= 10;
      }
      int lead = 0;
      while (lead < 4 && dg[lead] == 0) lead++;
      RenderType yeux = RenderType.eyes(DIGITS);
      VertexConsumer vc = bs.getBuffer(yeux);
      Vector3f front = T[8].set(N).mul(th * 0.5F + 0.03F).add(c).add(T[9].set(V).mul(0.18F * h));
      Vector3f ax = T[10].set(R).mul(0.5F * s), ay = T[11].set(V).mul(0.72F * s);
      for (int i = 0; i < 5; i++) {
         Vector3f dc = T[12].set(R).mul((i - 2) * 1.2F * s).add(front);
         digitQuad(vc, part, dc, ax, ay, 10, 0.35F);
         if (i >= lead) digitQuad(vc, part, dc, ax, ay, dg[i], 1F);
      }
      bs.endBatch(yeux);
   }

   /** Coin k (0 à 3) d'un quadrilatère centré en c : c - ax - ay, c + ax - ay, c + ax + ay, c - ax + ay. */
   private static Vector3f coin(Vector3f out, Vector3f c, Vector3f ax, Vector3f ay, int k) {
      float sx = k == 1 || k == 2 ? 1 : -1, sy = k >= 2 ? 1 : -1;
      return out.set(c.x + sx * ax.x + sy * ay.x, c.y + sx * ax.y + sy * ay.y, c.z + sx * ax.z + sy * ay.z);
   }

   private static void digitQuad(VertexConsumer vc, Bone part, Vector3f c, Vector3f ax, Vector3f ay, int cell, float alpha) {
      float u0 = cell / 11F, u1 = (cell + 1) / 11F;
      Vector3f n = T[13].set(ax).cross(ay).normalize();
      part.normal.transform(n);
      Vector3f q = T[14];
      for (int k = 0; k < 4; k++) {
         coin(q, c, ax, ay, k);
         vc.vertex(part.pose, q.x / 16F, q.y / 16F, q.z / 16F).color(alpha, alpha, alpha, 1F).uv(k == 0 || k == 3 ? u0 : u1, k < 2 ? 1 : 0)
            .overlayCoords(OverlayTexture.NO_OVERLAY).uv2(LightTexture.FULL_BRIGHT).normal(n.x, n.y, n.z).endVertex();
      }
   }

   /** Boîte (centre, demi-axes) dans le repère d'une pièce ; UV 0..1 sur chaque face. */
   private static void box(VertexConsumer vc, Bone part, Vector3f c, Vector3f ax, Vector3f ay, Vector3f az, int lt) {
      for (int k = 0; k < 3; k++) {
         Vector3f n = k == 0 ? ax : k == 1 ? ay : az, u = k == 0 ? ay : k == 1 ? az : ax, w = k == 0 ? az : k == 1 ? ax : ay;
         for (int sg = -1; sg <= 1; sg += 2) {
            Vector3f fc = T[13].set(n).mul(sg).add(c);
            Vector3f nn = T[15].set(n).normalize().mul(sg);
            part.normal.transform(nn);
            float[][] uv = k == 2 ? UV_FACE : UV_TRANCHE;
            Vector3f q = T[14];
            for (int i = 0; i < 4; i++) {
               coin(q, fc, u, w, i);
               vc.vertex(part.pose, q.x / 16F, q.y / 16F, q.z / 16F).color(1F, 1F, 1F, 1F).uv(uv[i][0], uv[i][1]).overlayCoords(OverlayTexture.NO_OVERLAY)
                  .uv2(lt).normal(nn.x, nn.y, nn.z).endVertex();
            }
         }
      }
   }

   /**
    * Longueur de l'arme (pixels du modèle), mesurée une fois par modèle : plus grande étendue des cubes dans le repère de l'os
    * qui porte le plus de pièces (le corps de l'arme ; pas les os techniques de TaCZ comme « camera », qui peuvent être tournés).
    */
   private static final Map<Object, Float> GUN_LEN = new WeakHashMap<>();

   private static float gunLength() {
      if (BLOCS.isEmpty()) return 40F;
      return GUN_LEN.computeIfAbsent(gunModel, k -> {
         Map<String, Integer> count = new HashMap<>();
         for (Bloc b : BLOCS) count.merge(b.os, b.morceaux.length, Integer::sum);
         String main = count.entrySet().stream().max(Map.Entry.comparingByValue()).map(Map.Entry::getKey).orElse(null);
         Bone bone = main == null ? null : BONES.get(main);
         if (bone == null) return 40F;
         Matrix4f inv = new Matrix4f(bone.pose).invert(), m = new Matrix4f();
         Vector3f t = new Vector3f(), lo = new Vector3f(Float.MAX_VALUE), hi = new Vector3f(-Float.MAX_VALUE);
         for (Bloc b : BLOCS) {
            for (Morceau p : b.morceaux) {
               m.set(inv).mul(b.pose);
               if (p.place != null) m.mul(p.place);
               for (float[] c : p.cubes) {
                  for (int i = 0; i < 8; i++) {
                     m.transformPosition(t.set((i & 1) == 0 ? c[0] : c[3], (i & 2) == 0 ? c[1] : c[4], (i & 4) == 0 ? c[2] : c[5]).div(16F)).mul(16F);
                     lo.min(t);
                     hi.max(t);
                  }
               }
            }
         }
         float len = Math.max(hi.x - lo.x, Math.max(hi.y - lo.y, hi.z - lo.z));
         return len > 0 && len < 400 ? len : 40F;
      });
   }
}
