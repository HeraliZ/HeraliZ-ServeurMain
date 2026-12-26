package fr.heraliz.capture.client;

/**
 * Chemin de la caméra d'un travelling ({@link Travelling}) : une courbe douce de Catmull-Rom par des points clés (l'œil, le regard, le champ), parcourue
 * à vitesse régulière, départ et arrivée ralentis. Rien de Minecraft ici : {@code outils/film_ile.py} refait le même calcul, mêmes noms, pour vérifier
 * hors du jeu que la caméra ne traverse aucun bloc (essai : {@code python outils/film_ile.py trajet}) ; les changer ensemble.
 */
final class Trajet {
    static final int X = 0, Y = 1, Z = 2, LACET = 3, TANGAGE = 4, CHAMP = 5, N = 6;
    /** Un degré de rotation compte comme ce nombre de blocs de déplacement : la caméra ralentit quand elle tourne beaucoup. */
    private static final double DEGRE = 0.15;
    /** Finesse de la courbe, et adoucissement des changements de vitesse aux points clés (secondes). */
    private static final int FIN = 4000;
    private static final double DOUX = 0.22;

    private final double[][] images;

    /**
     * @param cles   {x, y, z, lacet, tangage, champ} de chaque point clé
     * @param vises  points regardés au lieu des angles : un seul pour tout le plan, ou un par point clé ; null : aucun
     * @param nombre images du plan
     * @param duree  secondes ; {@code elan} : secondes de départ (et d'arrivée) ralentis ; {@code bout} : vitesse aux deux bouts, part de la vitesse normale
     */
    Trajet(double[][] cles, double[][] vises, int nombre, double duree, double elan, double bout) {
        double[][] c = courbe(cles, vises);
        double[] l = new double[c.length];
        for (int i = 1; i < c.length; i++) l[i] = l[i - 1] + Math.max(1e-9, ecart(c[i - 1], c[i]));
        double r = Math.max(1e-6, Math.min(elan, duree / 2.5)), fin = avance(duree, duree, r, bout);
        double[][] b = new double[nombre][];
        for (int k = 0, i = 0; k < nombre; k++) {
            double s = nombre == 1 ? 0 : l[l.length - 1] * avance(duree * k / (nombre - 1), duree, r, bout) / fin;
            while (i < c.length - 2 && l[i + 1] < s) i++;
            double f = Math.max(0, Math.min(1, (s - l[i]) / (l[i + 1] - l[i])));
            b[k] = new double[N];
            for (int j = 0; j < N; j++) b[k][j] = c[i][j] + (c[i + 1][j] - c[i][j]) * f;
        }
        images = adoucir(b, DOUX * nombre / duree);
    }

    int nombre() {
        return images.length;
    }

    /** L'œil, le regard et le champ de l'image k (0 : la première). */
    double[] image(int k) {
        return images[k];
    }

    private static double ecart(double[] a, double[] b) {
        double x = b[X] - a[X], y = b[Y] - a[Y], z = b[Z] - a[Z], u = (b[LACET] - a[LACET]) * DEGRE, v = (b[TANGAGE] - a[TANGAGE]) * DEGRE;
        return Math.sqrt(x * x + y * y + z * z + u * u + v * v);
    }

    /** Chemin fait au bout de t secondes, à vitesse 1 au milieu du plan et « bout » à ses deux extrémités. */
    private static double avance(double t, double duree, double elan, double bout) {
        if (t > duree / 2) return 2 * avance(duree / 2, duree, elan, bout) - avance(duree - t, duree, elan, bout);
        double x = Math.min(1, t / elan);
        return bout * Math.min(t, elan) + (1 - bout) * elan * (x * x * x - x * x * x * x / 2) + Math.max(0, t - elan);
    }

    /** La courbe, en {@link #FIN} morceaux. */
    private static double[][] courbe(double[][] cles, double[][] vises) {
        int n = cles.length;
        boolean suivi = vises != null && vises.length == n && n > 1;
        double[][] p = new double[n][];
        double[] t = new double[n];
        for (int i = 0; i < n; i++) {
            p[i] = new double[N + 3];
            System.arraycopy(cles[i], 0, p[i], 0, N);
            if (vises != null) {
                p[i][LACET] = p[i][TANGAGE] = 0;
                System.arraycopy(vises[suivi ? i : 0], 0, p[i], N, 3);
            }
            if (i == 0) continue;
            p[i][LACET] = proche(p[i][LACET], p[i - 1][LACET]);
            t[i] = t[i - 1] + Math.sqrt(Math.max(1e-3, ecart(p[i - 1], p[i])));
        }
        double[][] m = new double[n][N + 3];
        for (int j = 0; j < N + 3 && n > 1; j++) {
            for (int i = 1; i < n - 1; i++) {
                double a = t[i] - t[i - 1], b = t[i + 1] - t[i];
                m[i][j] = ((p[i + 1][j] - p[i][j]) / b * a + (p[i][j] - p[i - 1][j]) / a * b) / (a + b);
            }
            double d = (p[1][j] - p[0][j]) / (t[1] - t[0]), e = (p[n - 1][j] - p[n - 2][j]) / (t[n - 1] - t[n - 2]);
            m[0][j] = n == 2 ? d : 1.5 * d - 0.5 * m[1][j];
            m[n - 1][j] = n == 2 ? e : 1.5 * e - 0.5 * m[n - 2][j];
        }
        double[][] c = new double[FIN + 1][N];
        for (int k = 0, i = 0; k <= FIN; k++) {
            double u = t[n - 1] * k / FIN;
            while (i < n - 2 && t[i + 1] < u) i++;
            double h = n == 1 ? 1 : t[i + 1] - t[i], x = n == 1 ? 0 : (u - t[i]) / h, x2 = x * x, x3 = x2 * x;
            double[] q = new double[N + 3];
            for (int j = 0; j < N + 3; j++) {
                q[j] = n == 1 ? p[0][j] : (2 * x3 - 3 * x2 + 1) * p[i][j] + (x3 - 2 * x2 + x) * h * m[i][j] + (3 * x2 - 2 * x3) * p[i + 1][j] + (x3 - x2) * h * m[i + 1][j];
            }
            if (vises != null) {
                double a = q[N] - q[X], b = q[N + 1] - q[Y], d = q[N + 2] - q[Z];
                q[LACET] = Math.toDegrees(Math.atan2(-a, d));
                q[TANGAGE] = -Math.toDegrees(Math.atan2(b, Math.sqrt(a * a + d * d)));
                if (k > 0) q[LACET] = proche(q[LACET], c[k - 1][LACET]);
            }
            System.arraycopy(q, 0, c[k], 0, N);
        }
        return c;
    }

    /** Le même angle, à moins d'un demi-tour de l'autre. */
    private static double proche(double a, double autre) {
        return a - 360 * Math.floor((a - autre + 180) / 360);
    }

    /** Moyenne en cloche sur les images voisines : aucun à-coup aux points clés ; le premier et le dernier point ne bougent pas. */
    private static double[][] adoucir(double[][] b, double sigma) {
        int n = b.length, r = (int) Math.min(n - 1, Math.ceil(3 * sigma));
        if (sigma < 0.5 || r < 1) return b;
        double[][] s = new double[n][N];
        for (int k = 0; k < n; k++) {
            double somme = 0;
            for (int d = -r; d <= r; d++) {
                double w = Math.exp(-0.5 * d * d / (sigma * sigma));
                int i = k + d;
                for (int j = 0; j < N; j++) s[k][j] += w * (i < 0 ? 2 * b[0][j] - b[-i][j] : i >= n ? 2 * b[n - 1][j] - b[2 * n - 2 - i][j] : b[i][j]);
                somme += w;
            }
            for (int j = 0; j < N; j++) s[k][j] /= somme;
        }
        return s;
    }
}
