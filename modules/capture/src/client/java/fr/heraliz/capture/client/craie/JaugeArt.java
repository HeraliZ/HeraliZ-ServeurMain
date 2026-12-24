package fr.heraliz.capture.client.craie;

/**
 * Les dessins de craie des jauges ({@link Jauges}), une cellule chacun, de la même main que les cases de la barre d'objets
 * ({@link SlotArt}) : le cadre et le fond de chaque jauge, le trait qui finit le remplissage, le cœur et la boîte de conserve.
 * L'inclinaison est dans l'image : un point d'image vaut un point d'écran.
 */
final class JaugeArt {
    /** Taille d'une jauge, et place autour pour les traits qui dépassent, en points de l'interface. */
    static final int LARGEUR = 92, HAUTEUR = 7, MARGE = 4;
    /** Cadre et fond de la jauge i (0 vie, 1 faim), bout du remplissage, signes. */
    static final int CADRE = 0, FOND = 2, BOUT = 4, COEUR = 5, BOITE = 6, CELLULES = 7;

    final float scale;
    final float k;
    /** Coin gauche de la jauge (à mi-hauteur) dans sa cellule, et taille d'une cellule. */
    final float origine;
    final int largeur;
    final int hauteur = HAUTEUR + 2 * MARGE;

    JaugeArt(float scale, float k) {
        this.scale = scale;
        this.k = k;
        this.origine = MARGE + (float) Math.ceil(k * hauteur / 2);
        this.largeur = (int) (2 * origine) + LARGEUR;
    }

    int pixelsX() {
        return Math.round(largeur * scale);
    }

    int pixelsY() {
        return Math.round(hauteur * scale);
    }

    Chalk paint(int cellule) {
        Chalk c = new Chalk(pixelsX(), pixelsY(), scale);
        float lean = k * HAUTEUR / 2, x0 = origine, x1 = origine + LARGEUR, y0 = MARGE, y1 = MARGE + HAUTEUR, cy = (y0 + y1) / 2;
        if (cellule < FOND) {
            int g = 5000 + 77 * cellule;
            c.line(x0 + lean, y0, x1 + lean, y0, 1.1f, 0.85f, g);
            c.line(x0 - lean, y1, x1 - lean, y1, 1.1f, 0.85f, g + 7);
            c.line(x0 - lean, y1, x0 + lean, y0, 1.1f, 0.85f, g + 13);
            c.line(x1 - lean, y1, x1 + lean, y0, 1.1f, 0.85f, g + 19);
        } else if (cellule < BOUT) {
            c.fill(new float[]{x0 + lean, x1 + lean, x1 - lean, x0 - lean}, new float[]{y0, y0, y1, y1}, 1, 6000 + cellule);
        } else if (cellule == BOUT) {
            c.line(x0 - lean * 0.9f, y1 - 0.35f, x0 + lean * 0.9f, y0 + 0.35f, 0.9f, 1.1f, 6100);
        } else if (cellule == COEUR) {
            int n = 48;
            float[] xs = new float[n], ys = new float[n];
            for (int i = 0; i < n; i++) {
                double u = 2 * Math.PI * i / n, s = Math.sin(u);
                xs[i] = (float) (x0 + 2.7 * s * s * s);
                ys[i] = (float) (cy - 2.7 * (13 * Math.cos(u) - 5 * Math.cos(2 * u) - 2 * Math.cos(3 * u) - Math.cos(4 * u)) / 16);
            }
            forme(c, xs, ys, 1);
        } else {
            // boîte de conserve : couvercle, corps, étiquette plus sombre
            float l = 2.05f, h = 2.75f;
            ovale(c, x0, cy - h * 0.74f, l, 0.72f, 1);
            forme(c, new float[]{x0 - l, x0 + l, x0 + l, x0 - l}, new float[]{cy - h * 0.42f, cy - h * 0.42f, cy + h * 0.80f, cy + h * 0.80f}, 1);
            ovale(c, x0, cy + h * 0.80f, l, 0.62f, 1);
            retirer(c, x0 - l, cy - h * 0.12f, x0 + l, cy + h * 0.46f, 0.45f);
        }
        return c;
    }

    private static void ovale(Chalk c, float cx, float cy, float rx, float ry, float force) {
        int n = 32;
        float[] xs = new float[n], ys = new float[n];
        for (int i = 0; i < n; i++) {
            xs[i] = cx + rx * (float) Math.cos(2 * Math.PI * i / n);
            ys[i] = cy + ry * (float) Math.sin(2 * Math.PI * i / n);
        }
        forme(c, xs, ys, force);
    }

    /** Une forme pleine à bords lisses (25 points par pixel). */
    private static void forme(Chalk c, float[] xs, float[] ys, float force) {
        int n = xs.length;
        float gauche = Float.MAX_VALUE, droite = 0, haut = Float.MAX_VALUE, bas = 0;
        for (int i = 0; i < n; i++) {
            gauche = Math.min(gauche, xs[i]);
            droite = Math.max(droite, xs[i]);
            haut = Math.min(haut, ys[i]);
            bas = Math.max(bas, ys[i]);
        }
        for (int y = Math.max(0, (int) (haut * c.scale)); y <= Math.min(c.height - 1, (int) (bas * c.scale)); y++) {
            for (int x = Math.max(0, (int) (gauche * c.scale)); x <= Math.min(c.width - 1, (int) (droite * c.scale)); x++) {
                int dedans = 0;
                for (int s = 0; s < 25; s++) {
                    float px = (x + (s % 5 + 0.5f) / 5) / c.scale, py = (y + (s / 5 + 0.5f) / 5) / c.scale;
                    boolean in = false;
                    for (int i = 0, j = n - 1; i < n; j = i++) {
                        if (ys[i] > py != ys[j] > py && px < (xs[j] - xs[i]) * (py - ys[i]) / (ys[j] - ys[i]) + xs[i]) in = !in;
                    }
                    if (in) dedans++;
                }
                int i = y * c.width + x;
                c.alpha[i] = Math.max(c.alpha[i], force * dedans / 25f);
            }
        }
    }

    private static void retirer(Chalk c, float x0, float y0, float x1, float y1, float part) {
        for (int y = 0; y < c.height; y++) {
            for (int x = 0; x < c.width; x++) {
                float px = (x + 0.5f) / c.scale, py = (y + 0.5f) / c.scale;
                if (px > x0 && px < x1 && py > y0 && py < y1) c.alpha[y * c.width + x] *= 1 - part;
            }
        }
    }
}
