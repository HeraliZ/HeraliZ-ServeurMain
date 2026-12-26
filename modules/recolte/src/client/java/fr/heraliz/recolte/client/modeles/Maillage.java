package fr.heraliz.recolte.client.modeles;

import com.mojang.blaze3d.vertex.VertexConsumer;
import org.joml.Matrix3f;
import org.joml.Matrix4f;

/**
 * Envoi des quadrilatères d'un modèle cuit ({@link ModeleCuit} : x y z u v nx ny nz par sommet) vers le tampon de
 * Minecraft, comme {@code fr.heraliz.casino.client.render.mesh.MeshRender} : la position est transformée ici et chaque
 * sommet part en un seul appel (chemin rapide du tampon des entités). Aucune allocation.
 * <p>Les matrices reçues ne font que tourner, déplacer et (pour la position seulement) mettre à l'échelle de façon
 * uniforme : la matrice des normales reste une rotation, les normales restent unitaires.</p>
 */
public final class Maillage {
    /** Nombres par plan de feuillage ({@link #plans}) : normale (3), distance, éclat vu du côté direct, éclat vu de l'autre. */
    private static final int PAR_PLAN = 6;
    /** Éclat d'un rameau vu par dessous (1 : comme par dessus) ; mêmes valeurs que les vraies feuilles de la carte. */
    private static final float DESSOUS = 0.77F;

    private Maillage() {
    }

    /**
     * @param q       quadrilatères ({@link ModeleCuit#PAR_SOMMET} flottants par sommet)
     * @param m       position : repère du modèle (mètres) vers celui du tampon
     * @param n       normales (rotation seule)
     * @param a       opacité (1 : opaque ; rendu translucide seulement en dessous)
     * @param lumiere lumière de l'endroit (paquet de Minecraft)
     * @param voile   superposition (rouge des coups : {@code OverlayTexture.NO_OVERLAY} ici)
     */
    public static void dessiner(float[] q, Matrix4f m, Matrix3f n, VertexConsumer vc, float a, int lumiere, int voile) {
        if (q.length == 0) {
            return;
        }
        float m00 = m.m00(), m01 = m.m01(), m02 = m.m02(), m10 = m.m10(), m11 = m.m11(), m12 = m.m12();
        float m20 = m.m20(), m21 = m.m21(), m22 = m.m22(), m30 = m.m30(), m31 = m.m31(), m32 = m.m32();
        float n00 = n.m00(), n01 = n.m01(), n02 = n.m02(), n10 = n.m10(), n11 = n.m11(), n12 = n.m12();
        float n20 = n.m20(), n21 = n.m21(), n22 = n.m22();
        float alpha = Math.max(0.0F, Math.min(1.0F, a));
        for (int o = 0; o + ModeleCuit.PAR_SOMMET <= q.length; o += ModeleCuit.PAR_SOMMET) {
            float x = q[o], y = q[o + 1], z = q[o + 2];
            float nx = q[o + 5], ny = q[o + 6], nz = q[o + 7];
            vc.vertex(m00 * x + m10 * y + m20 * z + m30, m01 * x + m11 * y + m21 * z + m31, m02 * x + m12 * y + m22 * z + m32,
                    1.0F, 1.0F, 1.0F, alpha, q[o + 3], q[o + 4], voile, lumiere,
                    n00 * nx + n10 * ny + n20 * nz, n01 * nx + n11 * ny + n21 * nz, n02 * nx + n12 * ny + n22 * nz);
        }
    }

    /** Ce que {@link #dessinerFeuilles} doit savoir de chaque plan de feuillage : calculé une fois, au chargement du modèle. */
    static float[] plans(float[] q) {
        int s = ModeleCuit.PAR_SOMMET;
        float[] r = new float[q.length / ModeleCuit.PAR_QUAD * PAR_PLAN];
        for (int o = 0, k = 0; k < r.length; o += ModeleCuit.PAR_QUAD, k += PAR_PLAN) {
            float ux = q[o + s] - q[o], uy = q[o + s + 1] - q[o + 1], uz = q[o + s + 2] - q[o + 2];
            float vx = q[o + 2 * s] - q[o], vy = q[o + 2 * s + 1] - q[o + 1], vz = q[o + 2 * s + 2] - q[o + 2];
            float x = uy * vz - uz * vy, y = uz * vx - ux * vz, z = ux * vy - uy * vx;
            float l = Math.max(1.0E-6F, (float) Math.sqrt(x * x + y * y + z * z));
            r[k] = x / l;
            r[k + 1] = y / l;
            r[k + 2] = z / l;
            r[k + 3] = (x * q[o] + y * q[o + 1] + z * q[o + 2]) / l;
            r[k + 4] = eclat(y / l);
            r[k + 5] = eclat(-y / l);
        }
        return r;
    }

    /** Éclat selon la pente du côté vu : plein vers le ciel et à la verticale, {@link #DESSOUS} à partir de 30° vers le sol. */
    private static float eclat(float pente) {
        return 1.0F - (1.0F - DESSOUS) * Math.max(0.0F, Math.min(1.0F, -2.0F * pente));
    }

    /**
     * Feuillage : un seul plan par rameau, dessiné des deux côtés. La caméra est ramenée une fois dans le repère de l'arbre ;
     * pour chaque plan, le côté où elle se trouve choisit l'éclat (dessous plus sombre). Autant de sommets que
     * {@link #dessiner}, aucune allocation.
     *
     * @param plans {@link #plans} de ces quadrilatères
     * @param vert  couleur des feuilles à cet endroit (rvb) : les images des rameaux sont pâles, comme celles de la forêt
     */
    public static void dessinerFeuilles(float[] q, float[] plans, int vert, Matrix4f m, Matrix3f n, VertexConsumer vc, float a, int lumiere, int voile) {
        float m00 = m.m00(), m01 = m.m01(), m02 = m.m02(), m10 = m.m10(), m11 = m.m11(), m12 = m.m12();
        float m20 = m.m20(), m21 = m.m21(), m22 = m.m22(), m30 = m.m30(), m31 = m.m31(), m32 = m.m32();
        float n00 = n.m00(), n01 = n.m01(), n02 = n.m02(), n10 = n.m10(), n11 = n.m11(), n12 = n.m12();
        float n20 = n.m20(), n21 = n.m21(), n22 = n.m22();
        float alpha = Math.max(0.0F, Math.min(1.0F, a));
        float r = (vert >> 16 & 255) / 255.0F, v = (vert >> 8 & 255) / 255.0F, b = (vert & 255) / 255.0F;
        // la caméra (origine du tampon) vue de l'arbre : rotation inverse, à l'échelle près
        float e2 = -1.0F / Math.max(1.0E-6F, m00 * m00 + m01 * m01 + m02 * m02);
        float cx = (m00 * m30 + m01 * m31 + m02 * m32) * e2, cy = (m10 * m30 + m11 * m31 + m12 * m32) * e2;
        float cz = (m20 * m30 + m21 * m31 + m22 * m32) * e2;
        for (int k = 0, o = 0; k < plans.length; k += PAR_PLAN) {
            float e = plans[k] * cx + plans[k + 1] * cy + plans[k + 2] * cz > plans[k + 3] ? plans[k + 4] : plans[k + 5];
            float re = r * e, ve = v * e, be = b * e;
            for (int fin = o + ModeleCuit.PAR_QUAD; o < fin; o += ModeleCuit.PAR_SOMMET) {
                float x = q[o], y = q[o + 1], z = q[o + 2];
                float nx = q[o + 5], ny = q[o + 6], nz = q[o + 7];
                vc.vertex(m00 * x + m10 * y + m20 * z + m30, m01 * x + m11 * y + m21 * z + m31, m02 * x + m12 * y + m22 * z + m32,
                        re, ve, be, alpha, q[o + 3], q[o + 4], voile, lumiere,
                        n00 * nx + n10 * ny + n20 * nz, n01 * nx + n11 * ny + n21 * nz, n02 * nx + n12 * ny + n22 * nz);
            }
        }
    }
}
