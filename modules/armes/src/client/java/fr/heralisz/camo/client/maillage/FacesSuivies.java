package fr.heralisz.camo.client.maillage;

import fr.heralisz.camo.fx.Surfaces;
import org.lwjgl.system.MemoryUtil;

/**
 * Faces d'une arme suivies d'une image à l'autre par un effet posé dessus (CamoFx : Inferno, Tempête). Tant que ses pièces
 * visibles ne changent pas, une face garde sa place dans sa pièce : ses normales se tournent en une boucle et ses coins ne sont
 * placés que si l'effet les demande (quelques dizaines par image), au lieu de relever toute l'arme. Fil de rendu seulement.
 */
public final class FacesSuivies implements Surfaces.Placeur {
   private static final int PAR_POSE = EnvoiCarte.OCTETS_PIECE / 4;
   private final Maillage m;
   /** (rang de la pièce, début de la face dans {@link Maillage#plat}) par face. */
   private final int[] reperes;
   /** Normale de chaque face dans le repère de sa pièce, du côté retenu par le relevé. */
   private final float[] normales;
   /** Poses des pièces à la dernière image suivie (24 flottants par rang : {@link EnvoiCarte#pose}). */
   private final float[] poses;

   private FacesSuivies(Maillage m, int[] reperes, float[] normales, float[] poses) {
      this.m = m;
      this.reperes = reperes;
      this.normales = normales;
      this.poses = poses;
   }

   /**
    * Suit les faces d'un relevé, juste après le dessin de l'arme.
    * @param s relevé des faces du modèle qui vient d'être dessiné ({@link Maillages#copier})
    */
   public static FacesSuivies suivre(Surfaces s) {
      Maillage m = Maillages.choisi();
      int[] numeros = java.util.Arrays.copyOf(s.face, s.n);
      FacesSuivies f = new FacesSuivies(m, Maillages.reperer(numeros), new float[s.n * 3], new float[m.debuts.length * PAR_POSE]);
      for (int i = 0; i < s.n; i++) System.arraycopy(m.plat, f.reperes[i * 2 + 1], f.normales, i * 3, 3);
      float[] n = new float[s.n * 3];
      f.tourner(n);
      for (int i = 0; i < s.n * 3; i += 3) {
         if (n[i] * s.nrm[i] + n[i + 1] * s.nrm[i + 1] + n[i + 2] * s.nrm[i + 2] >= 0) continue;
         f.normales[i] = -f.normales[i];
         f.normales[i + 1] = -f.normales[i + 1];
         f.normales[i + 2] = -f.normales[i + 2];
      }
      return f;
   }

   /** Nouvelle image, juste après le dessin de l'arme : garde les poses et tourne les normales du relevé. */
   public void tourner(float[] nrm) {
      int rang = -1;
      float n00 = 0, n10 = 0, n20 = 0, n01 = 0, n11 = 0, n21 = 0, n02 = 0, n12 = 0, n22 = 0;
      for (int i = 0, k = 0; i < this.reperes.length; i += 2, k += 3) {
         if (this.reperes[i] != rang) {
            rang = this.reperes[i];
            long a = EnvoiCarte.pose(rang);
            int p = rang * PAR_POSE;
            for (int c = 0; c < PAR_POSE; c++) this.poses[p + c] = MemoryUtil.memGetFloat(a + c * 4L);
            n00 = this.poses[p + 12]; n10 = this.poses[p + 13]; n20 = this.poses[p + 14];
            n01 = this.poses[p + 16]; n11 = this.poses[p + 17]; n21 = this.poses[p + 18];
            n02 = this.poses[p + 20]; n12 = this.poses[p + 21]; n22 = this.poses[p + 22];
         }
         float x = this.normales[k], y = this.normales[k + 1], z = this.normales[k + 2];
         float vx = n00 * x + n10 * y + n20 * z, vy = n01 * x + n11 * y + n21 * z, vz = n02 * x + n12 * y + n22 * z;
         float l = (float) Math.sqrt(vx * vx + vy * vy + vz * vz);
         if (l > 1.0E-9F) {
            nrm[k] = vx / l;
            nrm[k + 1] = vy / l;
            nrm[k + 2] = vz / l;
         }
      }
   }

   @Override
   public void coins(int i, float[] pos) {
      int p = this.reperes[i * 2] * PAR_POSE, v = this.reperes[i * 2 + 1] + 7;
      float[] f = this.m.plat, m = this.poses;
      for (int c = 0, o = i * 12; c < 4; c++, v += 5, o += 3) {
         float x = f[v], y = f[v + 1], z = f[v + 2];
         pos[o] = m[p] * x + m[p + 1] * y + m[p + 2] * z + m[p + 3];
         pos[o + 1] = m[p + 4] * x + m[p + 5] * y + m[p + 6] * z + m[p + 7];
         pos[o + 2] = m[p + 8] * x + m[p + 9] * y + m[p + 10] * z + m[p + 11];
      }
   }
}
