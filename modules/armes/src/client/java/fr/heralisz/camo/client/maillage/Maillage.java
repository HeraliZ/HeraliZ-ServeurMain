package fr.heralisz.camo.client.maillage;

import com.tacz.guns.client.model.BedrockGunModel;
import com.tacz.guns.client.model.FunctionalBedrockPart;
import com.tacz.guns.client.model.bedrock.BedrockCube;
import com.tacz.guns.client.model.bedrock.BedrockCubeBox;
import com.tacz.guns.client.model.bedrock.BedrockCubePerFace;
import com.tacz.guns.client.model.bedrock.BedrockModel;
import com.tacz.guns.client.model.bedrock.BedrockPart;
import com.tacz.guns.client.model.bedrock.BedrockPolygon;
import com.tacz.guns.client.model.bedrock.BedrockVertex;
import fr.heralisz.camo.decor.client.DecorRender;
import fr.heralisz.camo.mixin.BedrockCubeBoxAccessor;
import fr.heralisz.camo.mixin.BedrockCubePerFaceAccessor;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.lwjgl.system.MemoryUtil;

import javax.annotation.Nullable;
import java.nio.ByteBuffer;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.IdentityHashMap;
import java.util.List;

/**
 * Modèle TaCZ mis à plat une fois pour toutes (arme, accessoire, objet de mêlée) : ses sommets au repos, pièce par pièce, dans
 * l'ordre exact du dessin de TaCZ, et la liste de ses pièces utiles. À chaque image il ne reste qu'à calculer la pose des
 * pièces nommées (34 en moyenne) ; les 13 000 sommets, eux, restent dans la carte graphique ({@link EnvoiCarte}).
 * <ul>
 *    <li>Un cube tourné est chez TaCZ une pièce sans nom, à un seul cube et immobile (265 par arme) : sa rotation est
 *    faite ici, dans les sommets de la pièce qui le porte.</li>
 *    <li>Les faces sans surface (faces vides des gunpacks, tranches des cubes plats) ne sont pas gardées : elles ne se
 *    dessinent pas. Sauf pour les skins à effet 3D et les armes à autocollants (complet) : la silhouette de l'arme et les
 *    faces qu'un cube cache se mesurent aussi sur elles.</li>
 *    <li>Les pièces sans aucun sommet ni rendu à appeler dans leur descendance sont laissées de côté (sauf complet : un
 *    autocollant se repère au premier os de son nom, même vide).</li>
 * </ul>
 * Fabriqué hors du fil de rendu ({@link Maillages}) : rien n'y est lu de l'animation en cours, et rien n'y change ensuite.
 */
final class Maillage {
   /** Pièce nommée de TaCZ. */
   static final byte PIECE = 0;
   /** Suite des cubes d'une pièce, dessinée après l'une de ses pièces nommées (même pose que la pièce). */
   static final byte SUITE = 1;
   /** Deuxième chargeur de l'animation de rechargement (« additional_magazine ») : son rendu TaCZ est refait ici. */
   static final byte CHARGEUR_BIS = 2;
   /** Contenu du chargeur de l'arme, redessiné par TaCZ dans la pose du deuxième chargeur. */
   static final byte CONTENU_CHARGEUR = 3;
   /** Octets d'un sommet dans la carte graphique : position (3 flottants), texture (2), normale (3), rang de la pièce dans son lot. */
   static final int OCTETS = 36;
   /** Flottants par face de {@link #plat} : plan (normale géométrique et distance), normale du modèle, 4 x (x, y, z, u, v). */
   static final int PAR_FACE = 27;
   /** Distance du plan d'une face sans surface (maillage complet) : jamais envoyée. */
   static final float SANS_SURFACE = -1.0E30F;

   final BedrockPart[] pieces;
   final byte[] genres;
   /** Pièce à rendu spécial de TaCZ (FunctionalBedrockPart) : sa fonction est relue à chaque image. */
   final boolean[] fonctions;
   final int[] parents;
   /** Premier nœud après la descendance du nœud. */
   final int[] fins;
   /** Rang du nœud parmi ceux qui portent des sommets, ou -1. */
   final int[] rangs;
   /** Premier sommet et nombre de sommets, par rang. */
   final int[] debuts, nombres;
   final int nbSommets;
   /** Sommets du nœud et de sa descendance, visibles ou non. */
   final int[] sous;
   /** Quadrilatères de TaCZ gardés, dans l'ordre de tous ceux du modèle (faces vides comprises) : voir PosMap. */
   final int[] faces;
   /** Faces du modèle, faces vides comprises (toutes celles que PosMap compte). */
   final int total;
   /** Faces au repos, dans le repère de leur pièce ({@link #PAR_FACE}). */
   final float[] plat;
   /** Pièces réunies dans chaque rang, pour les autocollants (maillage complet ; null pour un rang que TaCZ ne leur donne pas). */
   final Releve[] releves;
   /** Toutes les pièces sont relevées : les autocollants peuvent se passer du dessin de TaCZ. */
   final boolean ornable;
   private final IdentityHashMap<BedrockPart, Integer> noeuds = new IdentityHashMap<>();

   /** Pièces de TaCZ réunies dans un nœud, leur place dans ce nœud, et l'os nommé auquel TaCZ les rattache ({@link DecorRender}). */
   static final class Releve {
      @Nullable
      private final String os;
      private final List<BedrockPart> pieces = new ArrayList<>();
      private final List<Matrix4f> places = new ArrayList<>();
      private final List<Matrix3f> normales = new ArrayList<>();
      @Nullable
      private DecorRender.Bloc bloc;

      Releve(@Nullable String os) {
         this.os = os;
      }

      /** Fabriqué au premier dessin orné (fil de rendu). */
      DecorRender.Bloc bloc() {
         if (this.bloc == null) this.bloc = DecorRender.bloc(this.os, this.pieces, this.places, this.normales);
         return this.bloc;
      }
   }

   private Maillage(Constructeur c) {
      int n = c.nb;
      this.pieces = Arrays.copyOf(c.pieces, n);
      this.genres = Arrays.copyOf(c.genres, n);
      this.parents = Arrays.copyOf(c.parents, n);
      this.fins = Arrays.copyOf(c.fins, n);
      this.fonctions = new boolean[n];
      this.rangs = new int[n];
      int geo = 0;
      for (int i = 0; i < n; i++) this.rangs[i] = c.nombres[i] > 0 ? geo++ : -1;
      this.debuts = new int[geo];
      this.nombres = new int[geo];
      for (int i = 0; i < n; i++) {
         if (this.genres[i] != SUITE && this.genres[i] != CONTENU_CHARGEUR) {
            this.fonctions[i] = this.pieces[i] instanceof FunctionalBedrockPart;
            this.noeuds.putIfAbsent(this.pieces[i], i);
         }
         if (this.rangs[i] < 0) continue;
         this.debuts[this.rangs[i]] = c.debuts[i];
         this.nombres[this.rangs[i]] = c.nombres[i];
      }
      this.releves = new Releve[geo];
      boolean tout = c.complet;
      for (int i = 0; i < n; i++) {
         Releve r = c.releves[i];
         if (r == null) continue;
         if (r.os == null || this.rangs[i] < 0) tout = false;
         else this.releves[this.rangs[i]] = r;
      }
      this.ornable = tout;
      this.sous = new int[n];
      for (int i = n - 1; i >= 0; i--) {
         if (this.rangs[i] >= 0) this.sous[i] += this.nombres[this.rangs[i]];
         if (this.parents[i] >= 0) this.sous[this.parents[i]] += this.sous[i];
      }
      this.nbSommets = c.nbQuads * 4;
      this.faces = Arrays.copyOf(c.faces, c.nbQuads);
      this.total = c.vus;
      this.plat = aplatir(c.sommets, c.nbQuads);
   }

   private static float[] aplatir(float[] s, int nb) {
      float[] f = new float[nb * PAR_FACE];
      for (int q = 0; q < nb; q++) {
         int i = q * 32, o = q * PAR_FACE;
         double px = s[i + 16] - s[i], py = s[i + 17] - s[i + 1], pz = s[i + 18] - s[i + 2];
         double qx = s[i + 24] - s[i + 8], qy = s[i + 25] - s[i + 9], qz = s[i + 26] - s[i + 10];
         double nx = py * qz - pz * qy, ny = pz * qx - px * qz, nz = px * qy - py * qx, l = Math.sqrt(nx * nx + ny * ny + nz * nz);
         if (l > 0) {
            nx /= l;
            ny /= l;
            nz /= l;
            f[o] = (float) nx;
            f[o + 1] = (float) ny;
            f[o + 2] = (float) nz;
            f[o + 3] = (float) -(nx * s[i] + ny * s[i + 1] + nz * s[i + 2]);
         } else {
            f[o + 3] = SANS_SURFACE;
         }
         System.arraycopy(s, i + 5, f, o + 4, 3);
         for (int v = 0; v < 4; v++) System.arraycopy(s, i + v * 8, f, o + 7 + v * 5, 5);
      }
      return f;
   }

   /** @param complet garde aussi les faces sans surface, à leur place (relevé des effets 3D : CamoFx ; autocollants : DecorRender) */
   static Maillage construire(BedrockModel modele, boolean complet) {
      Constructeur c = new Constructeur(modele, complet);
      for (BedrockPart racine : modele.getShouldRender()) c.piece(racine, -1);
      return new Maillage(c);
   }

   /** Nœud de cette pièce, ou -1 (pièce sans rien à dessiner). */
   int noeud(BedrockPart piece) {
      Integer i = this.noeuds.get(piece);
      return i == null ? -1 : i;
   }

   /** Sommets au format de la carte graphique (hors du tas Java : à libérer après l'envoi). */
   ByteBuffer sommets() {
      ByteBuffer b = MemoryUtil.memAlloc(Math.max(1, this.nbSommets) * OCTETS);
      long a = MemoryUtil.memAddress(b);
      for (int r = 0; r < this.debuts.length; r++) {
         int dans = r % EnvoiCarte.PIECES_PAR_LOT;
         for (int v = this.debuts[r]; v < this.debuts[r] + this.nombres[r]; v++) {
            long o = a + (long) v * OCTETS;
            int face = v / 4 * PAR_FACE, i = face + 7 + v % 4 * 5;
            for (int k = 0; k < 5; k++) MemoryUtil.memPutFloat(o + k * 4L, this.plat[i + k]);
            for (int k = 0; k < 3; k++) MemoryUtil.memPutFloat(o + 20 + k * 4L, this.plat[face + 4 + k]);
            MemoryUtil.memPutInt(o + 32, dans);
         }
      }
      return b;
   }

   /** Mise à plat : parcours de TaCZ (cubes de la pièce, puis ses enfants dans l'ordre), un nœud par pièce nommée. */
   private static final class Constructeur {
      final BedrockModel modele;
      final boolean complet;
      BedrockPart[] pieces = new BedrockPart[64];
      byte[] genres = new byte[64];
      int[] parents = new int[64], fins = new int[64], debuts = new int[64], nombres = new int[64];
      Releve[] releves = new Releve[64];
      int nb;
      /** Os nommé en cours : celui auquel TaCZ rattache les pièces sans nom. */
      @Nullable
      private String os;
      /** x, y, z, u, v, nx, ny, nz par sommet. */
      float[] sommets = new float[8 * 4 * 1024];
      int[] faces = new int[1024];
      int nbQuads;
      /** Compte de tous les quadrilatères rencontrés, faces vides comprises (ordre de PosMap). */
      int vus;
      private final Matrix4f pose = new Matrix4f();
      private final Matrix3f normale = new Matrix3f();
      private final Quaternionf rotation = new Quaternionf();
      private final Vector3f n = new Vector3f();

      Constructeur(BedrockModel modele, boolean complet) {
         this.modele = modele;
         this.complet = complet;
      }

      private int noeud(byte genre, @Nullable BedrockPart piece, int parent) {
         if (this.nb == this.pieces.length) {
            int t = this.nb * 2;
            this.pieces = Arrays.copyOf(this.pieces, t);
            this.genres = Arrays.copyOf(this.genres, t);
            this.parents = Arrays.copyOf(this.parents, t);
            this.fins = Arrays.copyOf(this.fins, t);
            this.debuts = Arrays.copyOf(this.debuts, t);
            this.nombres = Arrays.copyOf(this.nombres, t);
            this.releves = Arrays.copyOf(this.releves, t);
         }
         int i = this.nb++;
         this.pieces[i] = piece;
         this.genres[i] = genre;
         this.parents[i] = parent;
         this.debuts[i] = this.nbQuads * 4;
         this.nombres[i] = 0;
         this.releves[i] = null;
         return i;
      }

      private void relever(int noeud, BedrockPart p, @Nullable Matrix4f place, @Nullable Matrix3f normale) {
         Releve r = this.releves[noeud];
         if (r == null) r = this.releves[noeud] = new Releve(this.os);
         r.pieces.add(p);
         r.places.add(place);
         r.normales.add(normale);
      }

      void piece(BedrockPart p, int parent) {
         BedrockPart chargeur = "additional_magazine".equals(p.name) && this.modele instanceof BedrockGunModel ? this.modele.getNode("magazine") : null;
         boolean bis = "additional_magazine".equals(p.name) && this.modele instanceof BedrockGunModel;
         int i = this.noeud(bis ? CHARGEUR_BIS : PIECE, p, parent);
         String osAvant = this.os;
         if (!bis && p.name != null) this.os = p.name;
         boolean utile = this.contenu(p, i);
         if (chargeur != null && chargeur != p) {
            // TaCZ (BedrockGunModel.renderAdditionalMagazine) redessine aussi le chargeur de l'arme dans cette pose ; ses quads
            // ont déjà été comptés à leur place : ils gardent leur rang d'origine
            int avant = this.vus;
            this.vus = this.rangDe(chargeur);
            int c = this.noeud(CONTENU_CHARGEUR, chargeur, i);
            boolean u = this.contenu(chargeur, c);
            this.vus = avant;
            this.fins[c] = this.nb;
            if (!u) this.nb = c;
            utile |= u;
         }
         this.os = osAvant;
         this.fins[i] = this.nb;
         // rien à dessiner ni à appeler là-dessous : le nœud et sa descendance sont oubliés
         if (!this.complet && !utile && !(p instanceof FunctionalBedrockPart f && f.functionalRenderer != null)) this.nb = i;
      }

      /** Cubes de la pièce puis ses enfants ; vrai s'il y a quelque chose à dessiner ou à appeler. */
      private boolean contenu(BedrockPart p, int noeud) {
         this.pose.identity();
         this.normale.identity();
         int courant = noeud;
         for (BedrockCube c : p.cubes) this.cube(c, courant);
         // les cubes propres des deux chargeurs du rechargement ne sont pas relevés : TaCZ les dessine sans passer par la pièce
         if (this.complet && this.genres[noeud] == PIECE && !p.cubes.isEmpty()) this.relever(noeud, p, null, null);
         // les adaptateurs d'accessoires cachent aussi leurs cubes tournés, un par un (BedrockGunModel) : jamais fondus
         boolean separer = "attachment_adapter".equals(p.name);
         boolean utile = false;
         for (BedrockPart e : p.children) {
            if (!separer && fondue(e)) {
               if (courant < 0) {
                  courant = this.noeud(SUITE, null, noeud);
                  this.fins[courant] = this.nb;
               }
               this.pose.translation(e.offsetX + e.x / 16.0F, e.offsetY + e.y / 16.0F, e.offsetZ + e.z / 16.0F);
               this.normale.identity();
               if (e.zRot != 0.0F || e.yRot != 0.0F || e.xRot != 0.0F) {
                  this.rotation.rotationZYX(e.zRot, e.yRot, e.xRot);
                  this.pose.rotate(this.rotation);
                  this.normale.rotate(this.rotation);
               }
               for (BedrockCube c : e.cubes) this.cube(c, courant);
               if (this.complet && !e.cubes.isEmpty()) this.relever(courant, e, new Matrix4f(this.pose), new Matrix3f(this.normale));
            } else {
               if (courant >= 0) {
                  utile |= this.nombres[courant] > 0;
                  courant = -1;
               }
               int avant = this.nb;
               this.piece(e, noeud);
               utile |= this.nb > avant;
            }
         }
         return utile | (courant >= 0 && this.nombres[courant] > 0);
      }

      /** Cube tourné de TaCZ : pièce sans nom, sans enfant, que rien n'anime ni ne cache. */
      private static boolean fondue(BedrockPart e) {
         Quaternionf q = e.additionalQuaternion;
         return e.name == null && e.getClass() == BedrockPart.class && e.children.isEmpty() && e.visible && !e.illuminated
            && e.xScale == 1.0F && e.yScale == 1.0F && e.zScale == 1.0F && q.x == 0.0F && q.y == 0.0F && q.z == 0.0F && q.w == 1.0F;
      }

      /** Rang (ordre de PosMap) du premier quadrilatère d'une pièce du modèle. */
      private int rangDe(BedrockPart cible) {
         int[] n = {0};
         for (BedrockPart r : this.modele.getShouldRender()) if (compter(r, cible, n)) break;
         return n[0];
      }

      private static boolean compter(BedrockPart p, BedrockPart cible, int[] n) {
         if (p == cible) return true;
         for (BedrockCube c : p.cubes) {
            BedrockPolygon[] q = polygones(c);
            n[0] += q == null ? 0 : q.length;
         }
         for (BedrockPart e : p.children) if (compter(e, cible, n)) return true;
         return false;
      }

      private void cube(BedrockCube cube, int noeud) {
         BedrockPolygon[] q = polygones(cube);
         if (q == null) throw new IllegalArgumentException("cube inconnu : " + cube.getClass().getName());
         Matrix4f m = this.pose;
         for (BedrockPolygon f : q) {
            int rang = this.vus++;
            if (f == null || f.vertices.length != 4) throw new IllegalArgumentException("face à " + (f == null ? 0 : f.vertices.length) + " sommets");
            if (!this.complet && sansSurface(f.vertices)) continue;
            if (this.nbQuads == this.faces.length) {
               this.faces = Arrays.copyOf(this.faces, this.nbQuads * 2);
               this.sommets = Arrays.copyOf(this.sommets, this.sommets.length * 2);
            }
            this.normale.transform(this.n.set(f.normal));
            int o = this.nbQuads * 32;
            for (BedrockVertex v : f.vertices) {
               float x = v.pos.x() / 16.0F, y = v.pos.y() / 16.0F, z = v.pos.z() / 16.0F;
               this.sommets[o] = m.m00() * x + m.m10() * y + m.m20() * z + m.m30();
               this.sommets[o + 1] = m.m01() * x + m.m11() * y + m.m21() * z + m.m31();
               this.sommets[o + 2] = m.m02() * x + m.m12() * y + m.m22() * z + m.m32();
               this.sommets[o + 3] = v.u;
               this.sommets[o + 4] = v.v;
               this.sommets[o + 5] = this.n.x;
               this.sommets[o + 6] = this.n.y;
               this.sommets[o + 7] = this.n.z;
               o += 8;
            }
            this.faces[this.nbQuads++] = rang;
            this.nombres[noeud] += 4;
         }
      }

      /** Face sans surface (sommets confondus ou alignés) : la carte graphique n'en dessine aucun point. */
      private static boolean sansSurface(BedrockVertex[] v) {
         Vector3f a = v[0].pos, b = v[1].pos, c = v[2].pos, d = v[3].pos;
         float px = c.x - a.x, py = c.y - a.y, pz = c.z - a.z, qx = d.x - b.x, qy = d.y - b.y, qz = d.z - b.z;
         return py * qz - pz * qy == 0.0F && pz * qx - px * qz == 0.0F && px * qy - py * qx == 0.0F;
      }
   }

   @Nullable
   static BedrockPolygon[] polygones(BedrockCube c) {
      if (c instanceof BedrockCubePerFace) return ((BedrockCubePerFaceAccessor) c).heralisz$polygons();
      if (c instanceof BedrockCubeBox) return ((BedrockCubeBoxAccessor) c).heralisz$polygons();
      return null;
   }

   /** Pour les contrôles : noms des pièces, dans l'ordre. */
   List<String> noms() {
      List<String> l = new ArrayList<>();
      for (int i = 0; i < this.pieces.length; i++) l.add(this.genres[i] + ":" + (this.pieces[i] == null ? "" : this.pieces[i].name));
      return l;
   }
}
