package com.caracrea.paint;

/**
 * Le relief d'une face (hauteur vers l'extérieur, dans les unités du peintre) : on le modèle avec des bosses douces et
 * des plis, puis on en tire la lumière et les creux. C'est lui qui donne du volume à un visage peint sur un cube.
 */
final class Relief {
    private final int w;
    private final int h;
    private final int f;
    /** Largeur du tableau, avec un point de marge de chaque côté pour les pentes. */
    private final int n;
    private final float[] z;
    /** Après {@link #lumiere} : hauteur au-dessus du voisinage (positive sur une arête, négative dans un creux). */
    float[] aretes;
    private final float[] ex;

    Relief(int w, int h, int f) {
        this.w = w;
        this.h = h;
        this.f = f;
        this.n = w + 2;
        this.z = new float[n * (h + 2)];
        this.ex = new float[n];
    }

    private float cx(int i) {
        return (i - 0.5F) / f;
    }

    /** Une bosse (ou un creux si {@code a} est négatif) en cloche. */
    void bosse(float x, float y, float sx, float sy, float a) {
        bosse(x, y, sx, sy, a, -1, 99);
    }

    /** Une bosse limitée aux lignes {@code haut}..{@code bas} (coupée net : le dessous du nez, le bord d'une paupière). */
    void bosse(float x, float y, float sx, float sy, float a, float haut, float bas) {
        int i0 = Math.max(0, (int) ((x - 3 * sx) * f + 0.5F));
        int i1 = Math.min(n - 1, (int) ((x + 3 * sx) * f + 1.5F));
        for (int i = i0; i <= i1; i++) {
            float d = (cx(i) - x) / sx;
            ex[i] = d * d > 9 ? 0 : cloche(0.5F * d * d);
        }
        for (int j = 0; j < h + 2; j++) {
            float y1 = cx(j);
            float d = (y1 - y) / sy;
            float coupe = y1 < haut || y1 > bas + 0.8F ? 0 : y1 > bas ? 1 - (y1 - bas) / 0.8F : 1;
            float e = d * d > 9 ? 0 : cloche(0.5F * d * d) * coupe * a;
            if (e == 0) {
                continue;
            }
            int o = j * n;
            for (int i = i0; i <= i1; i++) {
                z[o + i] += e * ex[i];
            }
        }
    }

    /** La même bosse des deux côtés du milieu du visage (x = 16). */
    void paire(float dx, float y, float sx, float sy, float a) {
        bosse(16 - dx, y, sx, sy, a);
        bosse(16 + dx, y, sx, sy, a);
    }

    private static final float[] CLOCHE = new float[260];

    static {
        for (int i = 0; i < CLOCHE.length; i++) {
            CLOCHE[i] = i >= 256 ? 0 : (float) Math.exp(-i / 64F);
        }
    }

    /** exp(-q) lu dans une table (0 au-delà de 4) : les dégradés doux n'ont pas besoin de plus de précision. */
    static float cloche(float q) {
        int i = (int) (q * 64);
        return i >= 256 ? 0 : CLOCHE[i];
    }

    /**
     * Un pli (creux si {@code a} est négatif) le long d'une courbe à trois points, plus fin aux deux bouts. On le suit
     * colonne par colonne (ou ligne par ligne s'il descend) : seuls les points du pli sont calculés.
     */
    void pli(float x0, float y0, float x1, float y1, float x2, float y2, float s, float a) {
        boolean couche = Math.abs(x2 - x0) >= Math.abs(y2 - y0);
        if (couche) {
            suivre(x0, y0, x1, y1, x2, y2, s, a, true);
        } else {
            suivre(y0, x0, y1, x1, y2, x2, s, a, false);
        }
    }

    /** {@code p} : axe suivi point par point (toujours croissant) ; {@code q} : l'autre. */
    private void suivre(float p0, float q0, float p1, float q1, float p2, float q2, float s, float a, boolean couche) {
        if (p2 < p0) {
            suivre(p2, q2, p1, q1, p0, q0, s, a, couche);
            return;
        }
        p1 = Math.max(p0, Math.min(p2, p1));
        int np = couche ? n : h + 2;
        int nq = couche ? h + 2 : n;
        int i0 = Math.max(0, (int) (p0 * f + 0.5F));
        int i1 = Math.min(np - 1, (int) (p2 * f + 0.5F));
        float ka = p0 - 2 * p1 + p2;
        float kb = 2 * (p1 - p0);
        for (int i = i0; i <= i1; i++) {
            float c = p0 - cx(i);
            // où en est la courbe à cette colonne
            float t;
            if (Math.abs(ka) < 1e-3F) {
                t = kb < 1e-4F ? 0.5F : -c / kb;
            } else {
                float disc = Math.max(0, kb * kb - 4 * ka * c);
                t = (-kb + (float) Math.sqrt(disc)) / (2 * ka);
            }
            t = t < 0 ? 0 : t > 1 ? 1 : t;
            float q = (1 - t) * (1 - t) * q0 + 2 * t * (1 - t) * q1 + t * t * q2;
            float dq = 2 * (1 - t) * (q1 - q0) + 2 * t * (q2 - q1);
            float dp = 2 * (1 - t) * (p1 - p0) + 2 * t * (p2 - p1);
            float pente = dp < 1e-3F ? 2 : Math.min(2, Math.abs(dq / dp));
            float cos = 1 / (float) Math.sqrt(1 + pente * pente);
            float u = 2 * t - 1;
            float amp = a * (1 - u * u * u * u);
            float r = 2.7F * s / cos;
            int j0 = Math.max(0, (int) ((q - r) * f + 0.5F));
            int j1 = Math.min(nq - 1, (int) ((q + r) * f + 1.5F));
            float k = cos * cos * 32 / (s * s);
            for (int j = j0; j <= j1; j++) {
                float d = cx(j) - q;
                int g = (int) (d * d * k);
                if (g < 256) {
                    z[couche ? j * n + i : i * n + j] += amp * CLOCHE[g];
                }
            }
        }
    }

    /** Ajoute une hauteur calculée point par point. */
    void ajouter(Forme forme) {
        for (int j = 0; j < h + 2; j++) {
            for (int i = 0; i < n; i++) {
                z[j * n + i] += forme.hauteur(cx(i), cx(j));
            }
        }
    }

    @FunctionalInterface
    interface Forme {
        float hauteur(float x, float y);
    }

    /**
     * La lumière du relief, 1 à plat : plus de 1 sur les pentes tournées vers la lumière (en haut, un peu à gauche),
     * moins de 1 à l'opposé et dans les creux. {@code force} règle le contraste, {@code creux} l'ombre des creux.
     */
    float[] lumiere(float force, float creux) {
        return lumiere(force, creux, 2.2F);
    }

    /** {@code rayon} : largeur du voisinage auquel on compare pour trouver les creux et les arêtes. */
    float[] lumiere(float force, float creux, float rayon) {
        final float lx = -0.20F;
        final float ly = -0.62F;
        final float lz = 0.76F;
        float[] flou = creux > 0 ? flou(rayon) : null;
        aretes = flou == null ? null : new float[w * h];
        float[] out = new float[w * h];
        float k = f / 2F;
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                int o = (y + 1) * n + x + 1;
                float dx = (z[o + 1] - z[o - 1]) * k;
                float dy = (z[o + n] - z[o - n]) * k;
                float d = (-dx * lx - dy * ly + lz) / (float) Math.sqrt(dx * dx + dy * dy + 1);
                float v = 1 + force * (Math.max(0, d) / lz - 1);
                if (flou != null) {
                    float c = flou[o] - z[o];
                    aretes[y * w + x] = -c;
                    v *= c > 0 ? 1 - Math.min(0.5F, creux * c) : 1 - Math.max(-0.12F, 0.35F * creux * c);
                }
                out[y * w + x] = v;
            }
        }
        return out;
    }

    /** Le relief adouci (moyenne glissante en largeur puis en hauteur). */
    private float[] flou(float rayon) {
        int r = Math.max(1, Math.round(rayon * f * 1.3F));
        return verticale(horizontale(z, r), r);
    }

    private float[] horizontale(float[] s, int r) {
        float[] d = new float[s.length];
        float inv = 1F / (2 * r + 1);
        for (int j = 0; j < h + 2; j++) {
            int o = j * n;
            float somme = 0;
            for (int i = -r; i <= r; i++) {
                somme += s[o + borne(i, n)];
            }
            for (int i = 0; i < n; i++) {
                d[o + i] = somme * inv;
                somme += s[o + borne(i + r + 1, n)] - s[o + borne(i - r, n)];
            }
        }
        return d;
    }

    private float[] verticale(float[] s, int r) {
        float[] d = new float[s.length];
        int m = h + 2;
        float inv = 1F / (2 * r + 1);
        float[] somme = new float[n];
        for (int j = -r; j <= r; j++) {
            int o = borne(j, m) * n;
            for (int i = 0; i < n; i++) {
                somme[i] += s[o + i];
            }
        }
        for (int j = 0; j < m; j++) {
            int o = j * n;
            int plus = borne(j + r + 1, m) * n;
            int moins = borne(j - r, m) * n;
            for (int i = 0; i < n; i++) {
                d[o + i] = somme[i] * inv;
                somme[i] += s[plus + i] - s[moins + i];
            }
        }
        return d;
    }

    private static int borne(int i, int m) {
        return i < 0 ? 0 : i >= m ? m - 1 : i;
    }
}
