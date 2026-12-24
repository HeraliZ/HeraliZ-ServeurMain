package fr.heralisz.camo.client;

/**
 * Calcul des trois petites textures partagées par tous les dessins des skins (24/12, {@link TexturesPartagees}) : aucun appel
 * à Minecraft ni à la carte graphique, peut tourner sur n'importe quel fil.
 * <ul>
 *    <li>nuages : trois bruits lisses indépendants (5 octaves, sans raccord visible), un par couleur ; moyenne 0,5, écart 0,17.
 *    Une lecture remplace 5 octaves de bruit calculées au pixel (environ 550 instructions) ;</li>
 *    <li>cellules : pavage de cellules irrégulières (8 x 8) : R distance au bord de la cellule, V distance à son centre, B numéro
 *    au hasard de la cellule ;</li>
 *    <li>décor : ce que reflètent les métaux (ciel et nuages, soleil, panneaux lumineux, horizon, sol), projeté sur un disque
 *    (surfaces égales), du plus net (niveau 0) au plus flou (dernier niveau).</li>
 * </ul>
 * L'aperçu hors du jeu (outils/apercu_camos) se sert des mêmes tableaux : ce qui est validé est ce que le jeu affiche.
 */
public final class CalculTextures {
   /** Côté de la texture des nuages (texels). */
   public static final int NUAGES = 512;
   /** Côté de la texture des cellules (texels). */
   public static final int CELLULES = 512;
   /** Côté du décor le plus net (texels) ; chaque niveau suivant est deux fois plus petit et plus flou. */
   public static final int DECOR = 256;
   public static final int DECOR_NIVEAUX = 6;

   private CalculTextures() {}

   // ---------------------------------------------------------------- hasard reproductible
   private static int melange(int h) {
      h ^= h >>> 16;
      h *= 0x7feb352d;
      h ^= h >>> 15;
      h *= 0x846ca68b;
      return h ^ (h >>> 16);
   }

   /** Nombre au hasard (0..1), toujours le même pour les mêmes entiers. */
   private static float hasard(int x, int y, int graine) {
      return (melange(x * 0x1f1f1f1f ^ melange(y * 0x5f356495 ^ graine * 0x27d4eb2d)) >>> 8) / 16777216.0F;
   }

   // ---------------------------------------------------------------- nuages
   /** Bruit de gradient (environ -0,7..0,7), pour le décor. */
   private static float gradient(float x, float y, int graine) {
      int ix = (int) Math.floor(x), iy = (int) Math.floor(y);
      float fx = x - ix, fy = y - iy;
      float u = quintique(fx), v = quintique(fy);
      float a = coin(ix, iy, fx, fy, graine), b = coin(ix + 1, iy, fx - 1, fy, graine);
      float c = coin(ix, iy + 1, fx, fy - 1, graine), d = coin(ix + 1, iy + 1, fx - 1, fy - 1, graine);
      return (a + (b - a) * u) * (1 - v) + (c + (d - c) * u) * v;
   }

   private static float coin(int ix, int iy, float dx, float dy, int graine) {
      double a = hasard(ix, iy, graine) * Math.PI * 2;
      return (float) (Math.cos(a) * dx + Math.sin(a) * dy);
   }

   private static float quintique(float f) {
      return f * f * f * (f * (f * 6 - 15) + 10);
   }

   /** Nuages : n x n x 3 (0..1), par lignes. */
   public static float[] nuages() {
      int n = NUAGES;
      float[] out = new float[n * n * 3];
      for (int c = 0; c < 3; c++) {
         float[] s = new float[n * n];
         float amp = 0.5F;
         int p = 8;
         for (int o = 0; o < 5; o++) {
            // pentes des coins calculées une fois par octave : pas de sinus par texel
            float[] gx = new float[p * p], gy = new float[p * p];
            for (int y = 0; y < p; y++) {
               for (int x = 0; x < p; x++) {
                  double a = hasard(x, y, 101 + 31 * c + 7 * o) * Math.PI * 2;
                  gx[y * p + x] = (float) Math.cos(a);
                  gy[y * p + x] = (float) Math.sin(a);
               }
            }
            float pas = (float) p / n;
            for (int y = 0; y < n; y++) {
               float qy = (y + 0.5F) * pas;
               int iy = (int) qy;
               float fy = qy - iy, v = quintique(fy);
               int y0 = iy % p * p, y1 = (iy + 1) % p * p;
               for (int x = 0; x < n; x++) {
                  float qx = (x + 0.5F) * pas;
                  int ix = (int) qx;
                  float fx = qx - ix, u = quintique(fx);
                  int x0 = ix % p, x1 = (ix + 1) % p;
                  float a = gx[y0 + x0] * fx + gy[y0 + x0] * fy, b = gx[y0 + x1] * (fx - 1) + gy[y0 + x1] * fy;
                  float d = gx[y1 + x0] * fx + gy[y1 + x0] * (fy - 1), e = gx[y1 + x1] * (fx - 1) + gy[y1 + x1] * (fy - 1);
                  s[y * n + x] += amp * ((a + (b - a) * u) * (1 - v) + (d + (e - d) * u) * v);
               }
            }
            amp *= 0.5F;
            p *= 2;
         }
         double m = 0, m2 = 0;
         for (float v : s) {
            m += v;
            m2 += v * v;
         }
         m /= s.length;
         float ecart = (float) Math.sqrt(Math.max(m2 / s.length - m * m, 1e-12));
         for (int i = 0; i < s.length; i++) out[i * 3 + c] = borne(0.5F + 0.17F * (s[i] - (float) m) / ecart);
      }
      return out;
   }

   // ---------------------------------------------------------------- cellules
   /** Cellules : n x n x 3 (distance au bord, distance au centre, numéro ; en côtés de cellule), par lignes. */
   public static float[] cellules() {
      int n = CELLULES, p = 8;
      float[] out = new float[n * n * 3];
      for (int y = 0; y < n; y++) {
         for (int x = 0; x < n; x++) {
            float qx = (x + 0.5F) * p / n, qy = (y + 0.5F) * p / n;
            int bx = (int) qx, by = (int) qy;
            float f1 = 9, sx = 0, sy = 0;
            int cx = 0, cy = 0;
            for (int j = -2; j <= 2; j++) {
               for (int i = -2; i <= 2; i++) {
                  float rx = bx + i + centre(bx + i, by + j, p, 1) - qx, ry = by + j + centre(bx + i, by + j, p, 2) - qy;
                  float d = rx * rx + ry * ry;
                  if (d < f1) {
                     f1 = d;
                     sx = rx;
                     sy = ry;
                     cx = bx + i;
                     cy = by + j;
                  }
               }
            }
            // distance exacte au bord : la plus petite distance aux médiatrices avec les cellules voisines
            float bord = 9;
            for (int j = -3; j <= 3; j++) {
               for (int i = -3; i <= 3; i++) {
                  int ux = bx + i, uy = by + j;
                  if (ux == cx && uy == cy) continue;
                  float rx = ux + centre(ux, uy, p, 1) - qx, ry = uy + centre(ux, uy, p, 2) - qy;
                  float ex = rx - sx, ey = ry - sy, l = (float) Math.sqrt(ex * ex + ey * ey);
                  bord = Math.min(bord, (0.5F * (rx + sx) * ex + 0.5F * (ry + sy) * ey) / l);
               }
            }
            int k = (y * n + x) * 3;
            out[k] = borne(bord);
            out[k + 1] = borne((float) Math.sqrt(f1));
            out[k + 2] = hasard(Math.floorMod(cx, p), Math.floorMod(cy, p), 77);
         }
      }
      return out;
   }

   private static float centre(int x, int y, int p, int axe) {
      return 0.12F + 0.76F * hasard(Math.floorMod(x, p), Math.floorMod(y, p), 500 + axe);
   }

   // ---------------------------------------------------------------- décor des reflets
   private static float borne(float v) {
      return v < 0 ? 0 : v > 1 ? 1 : v;
   }

   private static float pente(float a, float b, float x) {
      float t = borne((x - a) / (b - a));
      return t * t * (3 - 2 * t);
   }

   private static float melanger(float a, float b, float t) {
      return a + (b - a) * t;
   }

   /** Panneau lumineux : azimut et hauteur du centre, demi-largeurs, bord doux (radians). */
   private static float panneau(float az, float el, float a0, float e0, float wa, float we, float doux) {
      float d = az - a0;
      d -= (float) (Math.floor(d / (2 * Math.PI) + 0.5) * 2 * Math.PI);
      return pente(wa + doux, wa - doux, Math.abs(d)) * pente(we + doux, we - doux, Math.abs(el - e0));
   }

   private static float bruit(float x, float y, int graine) {
      return gradient(x, y, graine) + 0.5F * gradient(x * 2.1F, y * 2.1F, graine + 1) + 0.25F * gradient(x * 4.3F, y * 4.3F, graine + 2);
   }

   /** Lumière venant de la direction (x, y, z), y vers le haut : ciel et nuages, soleil, panneaux, horizon, sol. */
   private static void lumiere(float x, float y, float z, float[] c) {
      float el = (float) Math.asin(Math.max(-1, Math.min(1, y))), az = (float) Math.atan2(z, x);
      // ciel : blanc chaud à l'horizon, bleu gris en haut ; grands nuages clairs et gris
      float h = pente(0, 1.15F, el);
      float r = melanger(0.98F, 0.40F, h), v = melanger(0.96F, 0.50F, h), b = melanger(0.92F, 0.68F, h);
      float k = 1.6F / (Math.max(y, 0) + 0.30F);
      float n = bruit(x * k + 40.3F, z * k + 71.9F, 900);
      float nuage = pente(0.02F, 0.34F, n), gris = pente(0.05F, 0.42F, -n);
      r = melanger(r, 1.30F, nuage * 0.75F) * (1 - 0.50F * gris);
      v = melanger(v, 1.28F, nuage * 0.75F) * (1 - 0.47F * gris);
      b = melanger(b, 1.24F, nuage * 0.75F) * (1 - 0.40F * gris);
      // sol : gris neutre à brun, grandes plages claires et sombres, plus sombre au pied de l'horizon
      float g = 0.17F + 0.16F * bruit(x * 2.2F + 9.7F, z * 2.2F + 33.1F, 940);
      g = Math.max(g, 0.05F) * melanger(0.35F, 1.15F, pente(-0.02F, -0.75F, el));
      // silhouette de l'horizon (toits, arbres) : bande sombre au bord dentelé
      float sil = 0.045F + 0.05F * bruit(az * 5.0F + 60, 3.3F, 960) + (hasard((int) Math.floor(az * 9.0F) + 100, 5, 961) > 0.55F ? 0.035F : 0);
      float ciel = pente(sil - 0.012F, sil + 0.012F, el), sousSol = pente(0.0F, -0.05F, el);
      float sr = melanger(0.045F, g, sousSol), sv = melanger(0.048F, g * 0.97F, sousSol), sb = melanger(0.055F, g * 0.92F, sousSol);
      r = melanger(sr, r, ciel);
      v = melanger(sv, v, ciel);
      b = melanger(sb, b, ciel);
      // liseré de lumière au ras de l'horizon (le trait clair des chromes)
      float lis = (float) Math.exp(-Math.pow((el - sil - 0.03F) / 0.035F, 2)) * 1.1F;
      r += lis;
      v += lis * 0.96F;
      b += lis * 0.88F;
      // panneaux lumineux de studio, à azimuts fixes tout autour : reflets francs dans toutes les directions
      float d = 0.035F;
      float p = 2.4F * (panneau(az, el, 0.6F, 0.42F, 0.26F, 0.24F, d) + panneau(az, el, 2.4F, 0.34F, 0.18F, 0.34F, d)
            + panneau(az, el, -1.9F, 0.62F, 0.40F, 0.13F, d) + panneau(az, el, -0.45F, 0.20F, 0.09F, 0.20F, d)
            + panneau(az, el, -2.85F, 0.30F, 0.10F, 0.26F, d))
         + 1.0F * (panneau(az, el, 1.5F, -0.34F, 0.48F, 0.07F, d) + panneau(az, el, -2.5F, -0.42F, 0.34F, 0.09F, d)
            + panneau(az, el, -0.9F, -0.30F, 0.22F, 0.06F, d));
      r += p;
      v += p * 0.985F;
      b += p * 0.96F;
      // soleil : disque et couronne
      double s = Math.max(x * SOLEIL[0] + y * SOLEIL[1] + z * SOLEIL[2], 0);
      float so = (float) (Math.pow(s, 2200) * 26 + Math.pow(s, 160) * 1.6 + Math.pow(s, 14) * 0.35);
      c[0] = r + so;
      c[1] = v + so * 0.93F;
      c[2] = b + so * 0.80F;
   }

   /** Direction du soleil (repère du monde), la même que SOLEIL dans camo_gabarit.fsh. */
   private static final double[] SOLEIL = unite(0.42, 0.68, -0.6);

   private static double[] unite(double x, double y, double z) {
      double l = Math.sqrt(x * x + y * y + z * z);
      return new double[] {x / l, y / l, z / l};
   }

   /**
    * Direction du point (u, v) de la carte (0..1) : projection de Lambert (surfaces égales), le haut du monde au centre, le bas
    * sur le bord du disque ; hors du disque : le bas.
    */
   private static void direction(float u, float v, float[] d) {
      float a = (u - 0.5F) * 2, b = (v - 0.5F) * 2, r2 = a * a + b * b;
      if (r2 >= 1) {
         d[0] = 0;
         d[1] = -1;
         d[2] = 0;
         return;
      }
      float k = 2 * (float) Math.sqrt(1 - r2);
      d[0] = a * k;
      d[1] = 1 - 2 * r2;
      d[2] = b * k;
   }

   private static void lire(float[] t, int n, float x, float y, float z, float[] c) {
      float l = (float) Math.sqrt(x * x + y * y + z * z);
      float k = 0.5F / (float) Math.sqrt(2.0001F + 2 * y / l) / l;
      float px = Math.max(0, Math.min(n - 1.001F, (x * k + 0.5F) * n - 0.5F)), py = Math.max(0, Math.min(n - 1.001F, (z * k + 0.5F) * n - 0.5F));
      int ix = (int) px, iy = (int) py;
      float fx = px - ix, fy = py - iy;
      int q = (iy * n + ix) * 3, s = q + n * 3;
      for (int i = 0; i < 3; i++) {
         c[i] = melanger(melanger(t[q + i], t[q + 3 + i], fx), melanger(t[s + i], t[s + 3 + i], fx), fy);
      }
   }

   /** Demi-angle (écart type, radians) du flou de chaque niveau. */
   private static final float[] FLOU = {0, 0.045F, 0.12F, 0.27F, 0.52F, 0.95F};

   /** Décor : un tableau par niveau, côté DECOR >> niveau, 3 valeurs par texel (lumière linéaire, peut dépasser 1). */
   public static float[][] decor() {
      float[][] out = new float[DECOR_NIVEAUX][];
      int n = DECOR;
      float[] d = new float[3], c = new float[3];
      float[] t = new float[n * n * 3];
      for (int y = 0; y < n; y++) {
         for (int x = 0; x < n; x++) {
            for (int e = 0; e < 4; e++) {
               direction((x + 0.25F + 0.5F * (e & 1)) / n, (y + 0.25F + 0.5F * (e >> 1)) / n, d);
               lumiere(d[0], d[1], d[2], c);
               for (int i = 0; i < 3; i++) t[(y * n + x) * 3 + i] += c[i] * 0.25F;
            }
         }
      }
      out[0] = t;
      for (int l = 1; l < DECOR_NIVEAUX; l++) {
         int m = DECOR >> l, src = DECOR >> (l - 1);
         float[] av = out[l - 1], ap = new float[m * m * 3];
         // le niveau d'avant est déjà flou : il ne manque que la différence
         float sigma = (float) Math.sqrt(FLOU[l] * FLOU[l] - FLOU[l - 1] * FLOU[l - 1]);
         int nb = 64;
         for (int y = 0; y < m; y++) {
            for (int x = 0; x < m; x++) {
               direction((x + 0.5F) / m, (y + 0.5F) / m, d);
               float nx = d[0], ny = d[1], nz = d[2];
               // repère autour de la direction
               float ax = Math.abs(ny) < 0.9F ? 0 : 1, ay = Math.abs(ny) < 0.9F ? 1 : 0;
               float ux = ay * nz, uy = -ax * nz, uz = ax * ny - ay * nx;
               float lu = (float) Math.sqrt(ux * ux + uy * uy + uz * uz);
               ux /= lu;
               uy /= lu;
               uz /= lu;
               float vx = ny * uz - nz * uy, vy = nz * ux - nx * uz, vz = nx * uy - ny * ux;
               float sr = 0, sv = 0, sb = 0;
               for (int k = 0; k < nb; k++) {
                  // spirale régulière, rayon en loi normale
                  double r = sigma * Math.sqrt(-2 * Math.log(1 - (k + 0.5) / nb)), a = k * 2.399963229728653;
                  float ca = (float) (Math.cos(a) * r), sa = (float) (Math.sin(a) * r);
                  lire(av, src, nx + ux * ca + vx * sa, ny + uy * ca + vy * sa, nz + uz * ca + vz * sa, c);
                  sr += c[0];
                  sv += c[1];
                  sb += c[2];
               }
               int q = (y * m + x) * 3;
               ap[q] = sr / nb;
               ap[q + 1] = sv / nb;
               ap[q + 2] = sb / nb;
            }
         }
         out[l] = ap;
      }
      return out;
   }
}
