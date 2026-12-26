package com.caracrea.paint;

/**
 * Une face en cours de peinture, en couleurs à virgule (0..255) : on y superpose des dizaines de couches sans repasser
 * par des entiers à chaque fois. Les coordonnées des peintres restent en « unités » de la peau à 4 points par
 * carreau (la face de la tête fait 32 unités de large), quelle que soit la finesse {@link #f} (points par unité).
 */
final class Surface {
    final int w;
    final int h;
    /** Points par unité (1 sur la peau, 2 sur le corps 3D). */
    final int f;
    final float[] r;
    final float[] g;
    final float[] b;

    Surface(int w, int h, int f) {
        this.w = w;
        this.h = h;
        this.f = f;
        this.r = new float[w * h];
        this.g = new float[w * h];
        this.b = new float[w * h];
    }

    /** Copie (pour peindre un état du visage par-dessus le fond commun). */
    void copier(Surface de, int y0, int y1) {
        System.arraycopy(de.r, y0 * w, r, y0 * w, (y1 - y0) * w);
        System.arraycopy(de.g, y0 * w, g, y0 * w, (y1 - y0) * w);
        System.arraycopy(de.b, y0 * w, b, y0 * w, (y1 - y0) * w);
    }

    void poser(int i, float cr, float cg, float cb) {
        r[i] = cr;
        g[i] = cg;
        b[i] = cb;
    }

    /** Mélange une couleur par-dessus, {@code t} de 0 à 1. */
    void fondre(int i, float cr, float cg, float cb, float t) {
        if (t <= 0) {
            return;
        }
        float k = t >= 1 ? 1 : t;
        r[i] += (cr - r[i]) * k;
        g[i] += (cg - g[i]) * k;
        b[i] += (cb - b[i]) * k;
    }

    void fondre(int i, int rgb, float t) {
        fondre(i, (rgb >> 16) & 255, (rgb >> 8) & 255, rgb & 255, t);
    }

    /** Multiplie chaque voie (ombre teintée). */
    void multiplier(int i, float kr, float kg, float kb) {
        r[i] *= kr;
        g[i] *= kg;
        b[i] *= kb;
    }

    int argb(int i) {
        return 0xFF000000 | octet(r[i]) << 16 | octet(g[i]) << 8 | octet(b[i]);
    }

    private static int octet(float v) {
        return v <= 0 ? 0 : v >= 254.5F ? 255 : (int) (v + 0.5F);
    }

    /** Écrit la face sur la toile (hors de la fenêtre de la toile : ignoré). */
    void ecrire(Canvas toile, Rect face) {
        ecrire(toile, face, 0, h);
    }

    void ecrire(Canvas toile, Rect face, int y0, int y1) {
        for (int y = y0; y < y1; y++) {
            for (int x = 0; x < w; x++) {
                toile.set(face.x() + x, face.y() + y, argb(y * w + x));
            }
        }
    }

    // --------------------------------------------------------------- petits dessins

    private static float pas(float a, float b, float x) {
        return FacePainter.pas(a, b, x);
    }

    /** Assombrit (ou éclaircit, {@code k} au-dessus de 1) un point en gardant sa teinte. */
    void teinter(int i, float k) {
        r[i] *= k;
        g[i] *= k;
        b[i] *= k;
    }

    /** Un trait lissé : multiplie la couleur par {@code k} (une couture, un pli net). */
    void trait(float x0, float y0, float x1, float y1, float larg, float k) {
        tracer(x0, y0, x1, y1, larg, k, 0, 0, 0, 0);
    }

    /** Un trait lissé d'une couleur ; {@code points} : longueur d'un point de couture (0 : trait plein). */
    void trait(float x0, float y0, float x1, float y1, float larg, int rgb, float force, float points) {
        tracer(x0, y0, x1, y1, larg, -1, rgb, force, points, 1);
    }

    private void tracer(float x0, float y0, float x1, float y1, float larg, float k, int rgb, float force, float points, int mode) {
        float m = larg / 2 + 0.6F / f + 0.1F;
        int px0 = Math.max(0, (int) ((Math.min(x0, x1) - m) * f));
        int px1 = Math.min(w - 1, (int) ((Math.max(x0, x1) + m) * f));
        int py0 = Math.max(0, (int) ((Math.min(y0, y1) - m) * f));
        int py1 = Math.min(h - 1, (int) ((Math.max(y0, y1) + m) * f));
        float vx = x1 - x0;
        float vy = y1 - y0;
        float l2 = vx * vx + vy * vy + 1e-6F;
        float l = (float) Math.sqrt(l2);
        float doux = 0.5F / f;
        for (int py = py0; py <= py1; py++) {
            for (int px = px0; px <= px1; px++) {
                float ax = (px + 0.5F) / f - x0;
                float ay = (py + 0.5F) / f - y0;
                float t = (ax * vx + ay * vy) / l2;
                t = t < 0 ? 0 : t > 1 ? 1 : t;
                float dx = ax - t * vx;
                float dy = ay - t * vy;
                float c = (larg / 2 + doux - (float) Math.sqrt(dx * dx + dy * dy)) / (2 * doux);
                if (c <= 0) {
                    continue;
                }
                c = c > 1 ? 1 : c;
                if (points > 0) {
                    float p = t * l / points;
                    if (p - (float) Math.floor(p) > 0.62F) {
                        continue;
                    }
                }
                int i = py * w + px;
                if (mode == 0) {
                    teinter(i, 1 + (k - 1) * c);
                } else {
                    fondre(i, rgb, force * c);
                }
            }
        }
    }

    /** Un bouton ou un œillet : disque ombré dessous, éclairé en haut à gauche. */
    void bouton(float x, float y, float rayon, int rgb) {
        int px0 = Math.max(0, (int) ((x - rayon - 1) * f));
        int px1 = Math.min(w - 1, (int) ((x + rayon + 1) * f));
        int py0 = Math.max(0, (int) ((y - rayon - 1) * f));
        int py1 = Math.min(h - 1, (int) ((y + rayon + 1) * f));
        for (int py = py0; py <= py1; py++) {
            for (int px = px0; px <= px1; px++) {
                float dx = (px + 0.5F) / f - x;
                float dy = (py + 0.5F) / f - y;
                int i = py * w + px;
                float o = (float) Math.sqrt(dx * dx + (dy - 0.25F) * (dy - 0.25F));
                teinter(i, 1 - 0.34F * pas(rayon + 0.55F, rayon - 0.1F, o));
                float d = (float) Math.sqrt(dx * dx + dy * dy);
                float k = 1 - 0.16F * (dx + dy) / rayon;
                fondre(i, Colors.red(rgb) * k, Colors.green(rgb) * k, Colors.blue(rgb) * k, pas(rayon + 0.3F / f, rayon - 0.35F / f, d));
            }
        }
    }
}
