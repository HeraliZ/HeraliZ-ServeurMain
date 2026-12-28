package com.caracrea.perso2;

/**
 * Petit dessin en volume d'un personnage fabriqué ({@link Atelier2}), sans carte graphique : les vignettes du créateur (chaque choix montré
 * sur le vrai personnage, avec ses couleurs). Fait sur un fil d'arrière-plan ; aucune classe de Minecraft.
 */
public final class Apercu2 {
    private static final float[][] PIVOTS = {{0, 0, 0}, {0, 0, 0}, {-5, 2, 0}, {5, 2, 0}, {-1.9F, 12, 0}, {1.9F, 12, 0}};
    /** Lumière : d'en haut, de devant, un peu de gauche. */
    private static final float LX = -0.33F, LY = -0.72F, LZ = -0.61F;

    private Apercu2() {
    }

    /**
     * L'image (ARGB, fond transparent) de {@code w} x {@code h} points. {@code tourne} : angle autour du personnage, en radians (0 : de face) ;
     * {@code milieu} : hauteur regardée, en unités du modèle (0 : le cou, 24 : les pieds) ; {@code hauteur} : unités montrées de haut en bas ;
     * {@code cachees} : familles de volumes à ne pas dessiner.
     */
    public static int[] dessiner(Atelier2.Resultat res, int w, int h, float tourne, float milieu, float hauteur, int cachees) {
        int lw = w * 2, lh = h * 2;                     // dessiné deux fois plus grand, puis réduit : bords lissés
        int[] image = new int[lw * lh];
        float[] fond = new float[lw * lh];
        java.util.Arrays.fill(fond, Float.MAX_VALUE);
        float cos = (float) Math.cos(tourne), sin = (float) Math.sin(tourne);
        float e = lh / hauteur;
        Atelier2.Maille m = res.maille;
        // les cheveux en dernier : leurs bords découpés se mêlent à ce qui est derrière
        for (int passe = 0; passe < 2; passe++) {
            for (int os = 0; os < Atelier2.OS; os++) {
                for (int famille = 0; famille < Atelier2.FAMILLES; famille++) {
                    if ((famille == Atelier2.CHEVEUX) == (passe == 1) && (cachees & 1 << famille) == 0) {
                        faces(m.faces[os * Atelier2.FAMILLES + famille], PIVOTS[os], res, image, fond, lw, lh, cos, sin, e, milieu);
                    }
                }
                if (passe == 0 && (os == 2 || os == 3)) {
                    faces(m.mains[os - 2], PIVOTS[os], res, image, fond, lw, lh, cos, sin, e, milieu);
                }
            }
        }
        int[] out = new int[w * h];
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                int i = 2 * y * lw + 2 * x;
                int a = image[i], b = image[i + 1], c = image[i + lw], d = image[i + lw + 1];
                int alpha = (a >>> 24) + (b >>> 24) + (c >>> 24) + (d >>> 24);
                if (alpha == 0) {
                    continue;
                }
                // moyenne des couleurs pesée par leur opacité
                int r = ((a >> 16 & 255) * (a >>> 24) + (b >> 16 & 255) * (b >>> 24) + (c >> 16 & 255) * (c >>> 24) + (d >> 16 & 255) * (d >>> 24)) / alpha;
                int g = ((a >> 8 & 255) * (a >>> 24) + (b >> 8 & 255) * (b >>> 24) + (c >> 8 & 255) * (c >>> 24) + (d >> 8 & 255) * (d >>> 24)) / alpha;
                int bl = ((a & 255) * (a >>> 24) + (b & 255) * (b >>> 24) + (c & 255) * (c >>> 24) + (d & 255) * (d >>> 24)) / alpha;
                out[y * w + x] = alpha / 4 << 24 | r << 16 | g << 8 | bl;
            }
        }
        return out;
    }

    private static void faces(float[] f, float[] pivot, Atelier2.Resultat res, int[] image, float[] fond, int w, int h, float cos, float sin, float e, float milieu) {
        if (f == null) {
            return;
        }
        float[] sx = new float[4], sy = new float[4], sz = new float[4];
        for (int q = 0; q < f.length; q += Atelier2.PAS) {
            float nx = f[q + 20], ny = f[q + 21], nz = f[q + 22];
            float lumiere = 0.66F + 0.34F * Math.max(0, -(nx * LX + ny * LY + nz * LZ));
            for (int k = 0; k < 4; k++) {
                float x = f[q + k * 5] + pivot[0], y = f[q + k * 5 + 1] + pivot[1], z = f[q + k * 5 + 2] + pivot[2];
                sx[k] = w / 2F + (cos * x + sin * z) * e;
                sy[k] = h / 2F + (y - milieu) * e;
                sz[k] = -sin * x + cos * z;
            }
            triangle(f, q, 0, 1, 2, sx, sy, sz, res, image, fond, w, h, lumiere);
            triangle(f, q, 0, 2, 3, sx, sy, sz, res, image, fond, w, h, lumiere);
        }
    }

    private static void triangle(float[] f, int q, int a, int b, int c, float[] sx, float[] sy, float[] sz, Atelier2.Resultat res, int[] image, float[] fond, int w, int h,
                                 float lumiere) {
        float d = (sy[b] - sy[c]) * (sx[a] - sx[c]) + (sx[c] - sx[b]) * (sy[a] - sy[c]);
        if (Math.abs(d) < 1e-6F) {
            return;
        }
        int x0 = Math.max(0, (int) Math.floor(Math.min(sx[a], Math.min(sx[b], sx[c]))));
        int x1 = Math.min(w - 1, (int) Math.ceil(Math.max(sx[a], Math.max(sx[b], sx[c]))));
        int y0 = Math.max(0, (int) Math.floor(Math.min(sy[a], Math.min(sy[b], sy[c]))));
        int y1 = Math.min(h - 1, (int) Math.ceil(Math.max(sy[a], Math.max(sy[b], sy[c]))));
        int t = res.taille;
        int[] atlas = res.atlas;
        for (int y = y0; y <= y1; y++) {
            for (int x = x0; x <= x1; x++) {
                float px = x + 0.5F, py = y + 0.5F;
                float wa = ((sy[b] - sy[c]) * (px - sx[c]) + (sx[c] - sx[b]) * (py - sy[c])) / d;
                float wb = ((sy[c] - sy[a]) * (px - sx[c]) + (sx[a] - sx[c]) * (py - sy[c])) / d;
                float wc = 1 - wa - wb;
                if (wa < -1e-4F || wb < -1e-4F || wc < -1e-4F) {
                    continue;
                }
                float z = wa * sz[a] + wb * sz[b] + wc * sz[c];
                int i = y * w + x;
                if (z >= fond[i]) {
                    continue;
                }
                float u = (wa * f[q + a * 5 + 3] + wb * f[q + b * 5 + 3] + wc * f[q + c * 5 + 3]) * t - 0.5F;
                float v = (wa * f[q + a * 5 + 4] + wb * f[q + b * 5 + 4] + wc * f[q + c * 5 + 4]) * t - 0.5F;
                int u0 = Math.max(0, Math.min(t - 2, (int) u)), v0 = Math.max(0, Math.min(t - 2, (int) v));
                float fu = Math.max(0, Math.min(1, u - u0)), fv = Math.max(0, Math.min(1, v - v0));
                int p00 = atlas[v0 * t + u0], p10 = atlas[v0 * t + u0 + 1], p01 = atlas[(v0 + 1) * t + u0], p11 = atlas[(v0 + 1) * t + u0 + 1];
                float alpha = mele(p00 >>> 24, p10 >>> 24, p01 >>> 24, p11 >>> 24, fu, fv) / 255F;
                if (alpha < 0.1F) {
                    continue;
                }
                float r = mele(p00 >> 16 & 255, p10 >> 16 & 255, p01 >> 16 & 255, p11 >> 16 & 255, fu, fv) * lumiere;
                float g = mele(p00 >> 8 & 255, p10 >> 8 & 255, p01 >> 8 & 255, p11 >> 8 & 255, fu, fv) * lumiere;
                float bl = mele(p00 & 255, p10 & 255, p01 & 255, p11 & 255, fu, fv) * lumiere;
                int dessous = image[i];
                float reste = (1 - alpha) * (dessous >>> 24) / 255F;
                float total = alpha + reste;
                image[i] = Math.min(255, Math.round(total * 255)) << 24
                        | Math.min(255, Math.round((r * alpha + (dessous >> 16 & 255) * reste) / total)) << 16
                        | Math.min(255, Math.round((g * alpha + (dessous >> 8 & 255) * reste) / total)) << 8
                        | Math.min(255, Math.round((bl * alpha + (dessous & 255) * reste) / total));
                if (alpha > 0.5F) {
                    fond[i] = z;
                }
            }
        }
    }

    private static float mele(int a, int b, int c, int d, float fu, float fv) {
        return (a * (1 - fu) + b * fu) * (1 - fv) + (c * (1 - fu) + d * fu) * fv;
    }
}
