package fr.heralisz.camo.client.maillage;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import net.minecraft.client.renderer.RenderType;
import org.joml.Matrix4f;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL15;
import org.lwjgl.system.MemoryUtil;

import javax.annotation.Nullable;
import java.util.IdentityHashMap;
import java.util.Map;

/**
 * Dessin d'une arme par le maillage gardé ({@link Maillage}), sommets placés par le processeur : mêmes octets que TaCZ, mêmes
 * appels à la carte graphique que Minecraft (un tampon rempli puis dessiné), donc rien de nouveau pour elle. Ce qui change :
 * une seule boucle sur des tableaux au lieu de milliers d'objets et d'appels par image, et les faces qui tournent le dos à la
 * caméra ne sont ni calculées ni envoyées (la carte graphique les jetait). Fil de rendu seulement.
 */
final class EnvoiProcesseur {
   private static final int OCTETS_SOMMET = 36;
   /** Une face est laissée si la caméra est à plus d'un millimètre derrière son plan ; de profil, la carte graphique décide. */
   private static final double DERRIERE = -1.0E-3;
   private static long adresse;
   private static int capacite;
   private static Direct sortie;
   /** Rendus qui ne dessinent que les faces tournées vers la caméra (demandé une fois à OpenGL). */
   private static final Map<RenderType, Boolean> UNE_FACE = new IdentityHashMap<>();
   /** Caméra dans le repère des poses, et sens des faces à l'écran ; sens 0 : toutes les faces sont envoyées. */
   private static double oeilX, oeilY, oeilZ;
   private static int sens;

   private EnvoiProcesseur() {
   }

   /** Un tampon de sommets de Minecraft rempli directement. */
   private static final class Direct extends VertexBuffer {
      private final int tampon;
      private int indices;

      Direct() {
         super(Usage.DYNAMIC);
         this.tampon = GlStateManager._glGenBuffers();
         this.bind();
         GlStateManager._glBindBuffer(GL15.GL_ARRAY_BUFFER, this.tampon);
         DefaultVertexFormat.NEW_ENTITY.setupBufferState();
         RenderSystem.getSequentialBuffer(VertexFormat.Mode.QUADS).bind(6);
         VertexBuffer.unbind();
      }

      void remplir(int sommets) {
         GlStateManager._glBindBuffer(GL15.GL_ARRAY_BUFFER, this.tampon);
         GL15.nglBufferData(GL15.GL_ARRAY_BUFFER, (long) sommets * OCTETS_SOMMET, adresse, GL15.GL_DYNAMIC_DRAW);
         this.indices = sommets / 4 * 6;
      }

      @Override
      public void draw() {
         RenderSystem.AutoStorageIndexBuffer s = RenderSystem.getSequentialBuffer(VertexFormat.Mode.QUADS);
         if (!s.hasStorage(this.indices)) s.bind(this.indices);
         RenderSystem.drawElements(GL11.GL_TRIANGLES, this.indices, s.type().asGLType);
      }
   }

   /**
    * Place les sommets visibles puis dessine, avec l'état et le programme de ce rendu ; à la place de « endBatch(type) » de TaCZ.
    * @param peau skin : position au repos de chaque coin du modèle (PosMap.repos), écrite à la place de la couleur et de la
    *             surcouche ; sinon null
    */
   static void dessiner(RenderType type, Maillage m, int[] visibles, int nbVisibles, int nbSommets, int couleur, int surcouche, @Nullable int[] peau) {
      int octets = nbSommets * OCTETS_SOMMET;
      if (octets > capacite) {
         capacite = Math.max(octets, capacite * 2);
         adresse = MemoryUtil.nmemReallocChecked(adresse, capacite);
      }
      Boolean uneFace = UNE_FACE.get(type);
      sens = 0;
      if (uneFace == Boolean.TRUE) viser();
      if (sortie == null) sortie = new Direct();
      int sommets = placer(m, visibles, nbVisibles, couleur, surcouche, peau);
      if (sommets == 0) return;
      try {
         type.setupRenderState();
         if (uneFace == null) {
            if (UNE_FACE.size() > 1000) UNE_FACE.clear();   // rendus refaits à chaque rechargement des ressources
            UNE_FACE.put(type, GL11.glIsEnabled(GL11.GL_CULL_FACE));
         }
         sortie.bind();
         sortie.remplir(sommets);
         if (peau != null) Maillages.repos(true);
         sortie.drawWithShader(RenderSystem.getModelViewMatrix(), RenderSystem.getProjectionMatrix(), RenderSystem.getShader());
      } finally {
         if (peau != null) Maillages.repos(false);
         VertexBuffer.unbind();
         type.clearRenderState();
      }
   }

   /**
    * Centre de la perspective dans le repère des poses : le point que la projection du moment (balancement de la marche compris)
    * envoie en x = y = w = 0. Projection à plat (inventaire) : il n'existe pas, toutes les faces sont envoyées.
    */
   private static void viser() {
      Matrix4f p = RenderSystem.getProjectionMatrix(), v = RenderSystem.getModelViewMatrix();
      double[] x = LIGNES[0], y = LIGNES[1], w = LIGNES[2];
      ligne(x, p.m00(), p.m10(), p.m20(), p.m30(), v);
      ligne(y, p.m01(), p.m11(), p.m21(), p.m31(), v);
      ligne(w, p.m03(), p.m13(), p.m23(), p.m33(), v);
      double a = y[1] * w[2] - y[2] * w[1], b = y[2] * w[0] - y[0] * w[2], c = y[0] * w[1] - y[1] * w[0];
      double det = x[0] * a + x[1] * b + x[2] * c;
      if (!(Math.abs(det) > 1.0E-6)) return;
      double d0 = -x[3] / det, d1 = -y[3] / det, d2 = -w[3] / det;
      oeilX = d0 * a + d1 * (x[2] * w[1] - x[1] * w[2]) + d2 * (x[1] * y[2] - x[2] * y[1]);
      oeilY = d0 * b + d1 * (x[0] * w[2] - x[2] * w[0]) + d2 * (x[2] * y[0] - x[0] * y[2]);
      oeilZ = d0 * c + d1 * (x[1] * w[0] - x[0] * w[1]) + d2 * (x[0] * y[1] - x[1] * y[0]);
      sens = det < 0 ? 1 : -1;
   }

   private static final double[][] LIGNES = new double[3][4];

   /** Ligne de projection x vue. */
   private static void ligne(double[] l, float a, float b, float c, float d, Matrix4f v) {
      l[0] = (double) a * v.m00() + (double) b * v.m01() + (double) c * v.m02() + (double) d * v.m03();
      l[1] = (double) a * v.m10() + (double) b * v.m11() + (double) c * v.m12() + (double) d * v.m13();
      l[2] = (double) a * v.m20() + (double) b * v.m21() + (double) c * v.m22() + (double) d * v.m23();
      l[3] = (double) a * v.m30() + (double) b * v.m31() + (double) c * v.m32() + (double) d * v.m33();
   }

   /** Écrit les sommets des pièces visibles, au format des entités de Minecraft ; rend leur nombre. */
   private static int placer(Maillage m, int[] visibles, int nbVisibles, int couleur, int surcouche, @Nullable int[] peau) {
      final float[] f = m.plat;
      final int[] faces = m.faces;
      long o = adresse;
      for (int k = 0; k < nbVisibles; k++) {
         int r = visibles[k];
         long a = EnvoiCarte.pose(r);
         final float m00 = MemoryUtil.memGetFloat(a), m10 = MemoryUtil.memGetFloat(a + 4), m20 = MemoryUtil.memGetFloat(a + 8), m30 = MemoryUtil.memGetFloat(a + 12);
         final float m01 = MemoryUtil.memGetFloat(a + 16), m11 = MemoryUtil.memGetFloat(a + 20), m21 = MemoryUtil.memGetFloat(a + 24), m31 = MemoryUtil.memGetFloat(a + 28);
         final float m02 = MemoryUtil.memGetFloat(a + 32), m12 = MemoryUtil.memGetFloat(a + 36), m22 = MemoryUtil.memGetFloat(a + 40), m32 = MemoryUtil.memGetFloat(a + 44);
         final float n00 = MemoryUtil.memGetFloat(a + 48), n10 = MemoryUtil.memGetFloat(a + 52), n20 = MemoryUtil.memGetFloat(a + 56);
         final float n01 = MemoryUtil.memGetFloat(a + 64), n11 = MemoryUtil.memGetFloat(a + 68), n21 = MemoryUtil.memGetFloat(a + 72);
         final float n02 = MemoryUtil.memGetFloat(a + 80), n12 = MemoryUtil.memGetFloat(a + 84), n22 = MemoryUtil.memGetFloat(a + 88);
         final int lumiere = (int) MemoryUtil.memGetFloat(a + 60) | (int) MemoryUtil.memGetFloat(a + 76) << 16;
         // caméra dans le repère de la pièce ; pièce écrasée par une échelle nulle : pas de tri
         double ex = 0, ey = 0, ez = 0, signe = 0;
         if (sens != 0) {
            double c0 = (double) m11 * m22 - (double) m12 * m21, c1 = (double) m12 * m20 - (double) m10 * m22, c2 = (double) m10 * m21 - (double) m11 * m20;
            double det = m00 * c0 + m01 * c1 + m02 * c2;
            if (Math.abs(det) > 1.0E-12) {
               double x = (oeilX - m30) / det, y = (oeilY - m31) / det, z = (oeilZ - m32) / det;
               ex = c0 * x + c1 * y + c2 * z;
               ey = ((double) m02 * m21 - (double) m01 * m22) * x + ((double) m00 * m22 - (double) m02 * m20) * y + ((double) m01 * m20 - (double) m00 * m21) * z;
               ez = ((double) m01 * m12 - (double) m02 * m11) * x + ((double) m02 * m10 - (double) m00 * m12) * y + ((double) m00 * m11 - (double) m01 * m10) * z;
               signe = det > 0 ? sens : -sens;
            }
         }
         int q = m.debuts[r] / 4 * Maillage.PAR_FACE, fin = q + m.nombres[r] / 4 * Maillage.PAR_FACE;
         for (; q < fin; q += Maillage.PAR_FACE) {
            if (f[q + 3] == Maillage.SANS_SURFACE || signe * (f[q] * ex + f[q + 1] * ey + f[q + 2] * ez + f[q + 3]) < DERRIERE) continue;
            float px = f[q + 4], py = f[q + 5], pz = f[q + 6];
            int n = octet(n00 * px + n10 * py + n20 * pz) | octet(n01 * px + n11 * py + n21 * pz) << 8 | octet(n02 * px + n12 * py + n22 * pz) << 16;
            int c = peau == null ? 0 : faces[q / Maillage.PAR_FACE] * 8;
            for (int v = q + 7; v < q + 27; v += 5) {
               float x = f[v], y = f[v + 1], z = f[v + 2];
               if (peau != null) {
                  couleur = peau[c++];
                  surcouche = peau[c++];
               }
               MemoryUtil.memPutFloat(o, m00 * x + m10 * y + m20 * z + m30);
               MemoryUtil.memPutFloat(o + 4, m01 * x + m11 * y + m21 * z + m31);
               MemoryUtil.memPutFloat(o + 8, m02 * x + m12 * y + m22 * z + m32);
               MemoryUtil.memPutInt(o + 12, couleur);
               MemoryUtil.memPutFloat(o + 16, f[v + 3]);
               MemoryUtil.memPutFloat(o + 20, f[v + 4]);
               MemoryUtil.memPutInt(o + 24, surcouche);
               MemoryUtil.memPutInt(o + 28, lumiere);
               MemoryUtil.memPutInt(o + 32, n);
               o += OCTETS_SOMMET;
            }
         }
      }
      return (int) ((o - adresse) / OCTETS_SOMMET);
   }

   /** Comme Minecraft et Embeddium : (int) (borné à ± 1, x 127), un octet. */
   private static int octet(float c) {
      return (int) (Math.max(-1.0F, Math.min(1.0F, c)) * 127.0F) & 255;
   }

   // ------------------------------------------------------------------ relevé pour les effets 3D des skins

   /**
    * Toutes les faces des pièces visibles, tournées ou non vers la caméra : 12 flottants par face (4 coins placés), 8 (texture)
    * et 3 (normale transmise, pas normée), les mêmes que TaCZ enverrait.
    */
   static void copier(Maillage m, int[] visibles, int nbVisibles, float[] vues, float[] uv, float[] normales) {
      final float[] f = m.plat;
      int i = 0;
      for (int k = 0; k < nbVisibles; k++) {
         int r = visibles[k];
         long a = EnvoiCarte.pose(r);
         final float m00 = MemoryUtil.memGetFloat(a), m10 = MemoryUtil.memGetFloat(a + 4), m20 = MemoryUtil.memGetFloat(a + 8), m30 = MemoryUtil.memGetFloat(a + 12);
         final float m01 = MemoryUtil.memGetFloat(a + 16), m11 = MemoryUtil.memGetFloat(a + 20), m21 = MemoryUtil.memGetFloat(a + 24), m31 = MemoryUtil.memGetFloat(a + 28);
         final float m02 = MemoryUtil.memGetFloat(a + 32), m12 = MemoryUtil.memGetFloat(a + 36), m22 = MemoryUtil.memGetFloat(a + 40), m32 = MemoryUtil.memGetFloat(a + 44);
         final float n00 = MemoryUtil.memGetFloat(a + 48), n10 = MemoryUtil.memGetFloat(a + 52), n20 = MemoryUtil.memGetFloat(a + 56);
         final float n01 = MemoryUtil.memGetFloat(a + 64), n11 = MemoryUtil.memGetFloat(a + 68), n21 = MemoryUtil.memGetFloat(a + 72);
         final float n02 = MemoryUtil.memGetFloat(a + 80), n12 = MemoryUtil.memGetFloat(a + 84), n22 = MemoryUtil.memGetFloat(a + 88);
         int q = m.debuts[r] / 4 * Maillage.PAR_FACE, fin = q + m.nombres[r] / 4 * Maillage.PAR_FACE;
         for (; q < fin; q += Maillage.PAR_FACE, i++) {
            float px = f[q + 4], py = f[q + 5], pz = f[q + 6];
            normales[i * 3] = n00 * px + n10 * py + n20 * pz;
            normales[i * 3 + 1] = n01 * px + n11 * py + n21 * pz;
            normales[i * 3 + 2] = n02 * px + n12 * py + n22 * pz;
            for (int c = 0, v = q + 7, o = i * 12, t = i * 8; c < 4; c++, v += 5, o += 3, t += 2) {
               float x = f[v], y = f[v + 1], z = f[v + 2];
               vues[o] = m00 * x + m10 * y + m20 * z + m30;
               vues[o + 1] = m01 * x + m11 * y + m21 * z + m31;
               vues[o + 2] = m02 * x + m12 * y + m22 * z + m32;
               uv[t] = f[v + 3];
               uv[t + 1] = f[v + 4];
            }
         }
      }
   }

   /** Centre placé de quelques faces : (rang de la pièce, début de la face dans {@link Maillage#plat}) par face ; 3 flottants par face. */
   static void centres(Maillage m, int[] reperes, float[] vues) {
      final float[] f = m.plat;
      for (int i = 0, o = 0; i < reperes.length; i += 2, o += 3) {
         long a = EnvoiCarte.pose(reperes[i]);
         int q = reperes[i + 1] + 7;
         for (int l = 0; l < 3; l++, a += 16) {
            float mx = MemoryUtil.memGetFloat(a), my = MemoryUtil.memGetFloat(a + 4), mz = MemoryUtil.memGetFloat(a + 8), mw = MemoryUtil.memGetFloat(a + 12);
            float s = 0;
            for (int v = q; v < q + 20; v += 5) s += mx * f[v] + my * f[v + 1] + mz * f[v + 2] + mw;
            vues[o + l] = s * 0.25F;
         }
      }
   }
}
