package fr.heraliz.capture.client;

/**
 * Conducteur de l'étape « conduire » ({@link Conduire}) : garde une voiture sur une ligne (points x, y, z) avec les seules touches d'un
 * joueur : gauche, droite, avancer, freiner. Il regarde un point plus loin sur la ligne, comme on conduit, et lève le pied avant un
 * virage serré. Il tient compte du retard entre une touche et ce qu'il en voit ({@code retard}, en ticks). Aucun accès au jeu : la
 * même classe sert à l'essai sur un serveur sans joueur.
 */
final class Pilote {
    private final double[] x, y, z, s;
    /** Vitesse à ne pas dépasser à chaque point (blocs par tick) : un passage étroit se prend au pas. */
    private final double[] lente;
    /** Chemin fait le long de la ligne (blocs), écart à la ligne (blocs, positif : à droite). */
    double avance, ecart;
    boolean gauche, droite, avant, frein;
    private int i;

    Pilote(double[][] p) {
        int n = p.length;
        x = new double[n];
        y = new double[n];
        z = new double[n];
        s = new double[n];
        lente = new double[n];
        for (int k = 0; k < n; k++) {
            lente[k] = p[k].length > 5 && p[k][5] > 0 ? p[k][5] / 72.0 : 9.0;
            x[k] = p[k][0];
            y[k] = p[k][1];
            z[k] = p[k][2];
            if (k > 0) s[k] = s[k - 1] + Math.hypot(x[k] - x[k - 1], z[k] - z[k - 1]);
        }
    }

    double longueur() {
        return s[s.length - 1];
    }

    /** Numéro du point de la ligne juste derrière la voiture. */
    int etape() {
        return i;
    }

    private void situer(double px, double pz) {
        double mieux = 1e9;
        for (int k = Math.max(0, i - 2), fin = Math.min(x.length - 2, i + 12); k <= fin; k++) {
            double dx = x[k + 1] - x[k], dz = z[k + 1] - z[k], l2 = Math.max(1e-9, dx * dx + dz * dz);
            double t = Math.max(0, Math.min(1, ((px - x[k]) * dx + (pz - z[k]) * dz) / l2));
            double qx = x[k] + t * dx, qz = z[k] + t * dz, d = Math.hypot(px - qx, pz - qz);
            if (d < mieux - 1e-6) {
                mieux = d;
                i = k;
                avance = s[k] + t * Math.sqrt(l2);
                ecart = ((px - qx) * -dz + (pz - qz) * dx) / Math.sqrt(l2);
            }
        }
    }

    /** Point de la ligne à l'abscisse a : {x, y, z}. */
    double[] point(double a) {
        int k = Math.max(0, i - 2);
        while (k < s.length - 2 && s[k + 1] < a) k++;
        double t = Math.max(0, Math.min(1, (a - s[k]) / Math.max(1e-9, s[k + 1] - s[k])));
        return new double[]{x[k] + t * (x[k + 1] - x[k]), y[k] + t * (y[k + 1] - y[k]), z[k] + t * (z[k + 1] - z[k])};
    }

    /** Plus petit rayon de virage sur les {@code loin} blocs qui viennent. */
    private double rayon(double loin) {
        double r = 1e9;
        for (double a = Math.max(0, avance - 4); a < avance + loin; a += 3) {
            double[] p = point(a), q = point(a + 5), t = point(a + 10);
            double c1 = Math.atan2(q[2] - p[2], q[0] - p[0]), c2 = Math.atan2(t[2] - q[2], t[0] - q[0]);
            double d = Math.abs(Math.atan2(Math.sin(c2 - c1), Math.cos(c2 - c1)));
            if (d > 1e-3) r = Math.min(r, 5 / d);
        }
        return r;
    }

    /**
     * Un tick de conduite. {@code lacet} : cap de la voiture (degrés de Minecraft) ; v : vitesse au sol (blocs par tick) ; volant : son
     * angle, de -max à max ; pas : ce que le volant tourne par tick ; vmax : vitesse maximale ; longueur : celle de la voiture ;
     * voulue : vitesse à ne pas dépasser ; retard : ticks entre une touche et son effet vu ici.
     */
    void conduire(double px, double pz, double lacet, double v, double volant, double max, double pas, double vmax, double longueur, double voulue,
                  double retard) {
        situer(px, pz);
        // où sera la voiture quand les touches d'aujourd'hui agiront
        double tourne = Math.toDegrees(Math.atan2(v * (volant / max) * (1 - v / vmax * 0.5), longueur));
        double cap = Math.toRadians(lacet + tourne * retard * 0.5);
        double fx = px - Math.sin(cap) * v * retard, fz = pz + Math.cos(cap) * v * retard, fl = lacet + tourne * retard;
        double[] c = point(avance + v * retard + 3.5 + 6 * v);
        double vers = Math.toDegrees(Math.atan2(-(c[0] - fx), c[2] - fz));
        double e = Math.toRadians(((vers - fl) % 360 + 540) % 360 - 180);
        double d = Math.max(2, Math.hypot(c[0] - fx, c[2] - fz));
        double taux = Math.abs(e) > Math.PI / 2 ? Math.signum(e) * 0.5 : 2 * Math.sin(e) / d * Math.max(0.1, v);
        double tauxMax = Math.atan2(Math.max(0.1, v) * (1 - v / vmax * 0.5), longueur);
        double veut = Math.max(-1, Math.min(1, taux / tauxMax)) * max, marge = pas * Math.max(0.5, retard * 0.35);
        droite = veut > volant + marge || veut > volant && veut > max * 0.8;
        gauche = veut < volant - marge || veut < volant && veut < -max * 0.8;
        double loin = 12 + 34 * v, r = rayon(loin), cible = Math.min(voulue, Math.max(0.2, Math.min(0.2 + 0.021 * r, 2 * vmax * (1 - longueur / (0.72 * r)))));
        for (int k = Math.max(0, i - 1); k < s.length && s[k] < avance + loin; k++) cible = Math.min(cible, lente[k]);
        frein = v > cible + 0.05;
        avant = !frein && v < cible;
    }
}
