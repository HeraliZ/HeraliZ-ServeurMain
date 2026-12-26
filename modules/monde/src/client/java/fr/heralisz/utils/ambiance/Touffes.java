package fr.heralisz.utils.ambiance;

/**
 * Forme des vraies feuilles (24/12) : où et comment poser les rameaux d'un bloc de feuilles. Aucune classe de Minecraft ici : le même
 * calcul est refait hors du jeu pour les images de contrôle (maquettes/visuel_24dec/outils/paysage/touffes24.py) ; changer l'un oblige à
 * changer l'autre. Dessin dans le jeu : {@link Feuillage}.
 * <p>
 * Un rameau est un plan penché, coupé au plus près du dessin (quatre sommets) : ce qui est vide autour n'est ni dessiné ni calculé.
 * Chaque bloc choisit, d'après son endroit, une des 128 poses de son arbre : 8 directions (vers le dehors, là où il n'y a pas de feuille)
 * x 16 tirages. Les poses sont calculées une seule fois, au chargement.
 */
final class Touffes {
    // ------------------------------------------------------------------------------------------------------- RÉGLAGES
    /** Largeur des rameaux (1 : validée par le propriétaire). Plus petit : moins de points à dessiner, arbres plus clairsemés. */
    static final float LARGEUR = 0.95f;
    /** Rameaux d'une pointe (bloc de feuilles presque seul) : 2, ou 1 pour alléger encore. */
    static final int PLANS_POINTE = 2;
    /** Une pointe : au moins ce nombre de côtés libres sur 6 (7 : jamais). En dessous, un seul rameau ; aucun côté libre, rien. */
    static final int SEUIL_POINTE = 7;
    /** Rien non plus pour une feuille presque enfermée : pas plus de côtés libres que cela et dessus couvert (jamais un buisson). */
    static final int SEUIL_RIEN = 1;
    // ----------------------------------------------------------------------------------------------------------------
    static final int TIRAGES = 16, DIRECTIONS = 8;
    /** Genres d'arbre et cas d'un bloc. */
    static final int EPICEA = 0, FEUILLU = 1, POINTE = 0, BORD = 1, BUISSON = 2;
    static final String[] IMAGES = {"epicea_rameau", "epicea_rideau", "bouleau", "chene", "azalee", "azalee_fleurs", "neige"};
    static final int IMAGE_NEIGE = 6;
    /** Ce qui est gardé de chaque image : quatre sommets (u vers la droite, v vers le haut), sens direct. */
    private static final float[][] COUPES = {{0.5f, -0.01f, 1f, 0.36f, 0.5f, 1.01f, 0f, 0.36f}, {0.12f, 0.15f, 0.88f, 0.15f, 0.99f, 0.95f, 0.01f, 0.95f},
            {0.01f, 0.01f, 0.99f, 0.01f, 0.99f, 0.99f, 0.01f, 0.99f}, {0.01f, 0.01f, 0.99f, 0.01f, 0.99f, 0.99f, 0.01f, 0.99f},
            {0f, 0f, 1f, 0f, 1f, 1f, 0f, 1f}, {0f, 0f, 1f, 0f, 1f, 1f, 0f, 1f}, {0f, 0f, 1f, 0f, 1f, 1f, 0f, 1f}};
    /**
     * Un rameau par ligne : image (-1 : celle de l'arbre), distance vers le dehors, hauteur, lacet, écart de lacet, penche (0 debout, 90
     * couché, le haut de l'image vers le dehors), écart, écart de roulis, largeur, longueur, part de l'image sous le point d'attache, puis
     * clarté du bas et du haut, vu de dessus et vu de dessous. Angles en degrés, mesures en blocs.
     */
    private static final double[][][][] PLANS = {
            {   // pointe
                    {{0, -0.48, 0.14, 0, 50, 114, 22, 36, 1.50, 1.58, 0.0, 0.84, 1.06, 0.60, 0.80}, {1, 0.12, -0.02, 20, 90, 0, 30, 24, 1.35, 1.20, 0.5, 0.74, 0.98, 0.66, 0.88}},
                    {{-1, 0.06, 0.05, 25, 50, 46, 24, 60, 1.38, 1.38, 0.5, 0.80, 1.06, 0.64, 0.86}, {-1, -0.02, -0.04, 125, 60, 50, 24, 60, 1.30, 1.30, 0.5, 0.75, 1.02, 0.61, 0.84}}},
            {   // bord
                    {{0, -0.48, 0.20, 0, 60, 124, 26, 40, 1.58, 1.64, 0.0, 0.82, 1.06, 0.60, 0.82}},
                    {{-1, 0.04, 0.02, 20, 90, 42, 30, 60, 1.46, 1.46, 0.5, 0.78, 1.06, 0.62, 0.86}}},
            {   // buisson ou haie ; celles d'épicéa ont les plans ronds des autres (image du chêne, couleur de l'épicéa) : leurs rameaux pointus dépassaient des murs en dents de scie
                    {{3, 0.05, -0.06, 20, 40, 28, 20, 30, 1.35, 1.25, 0.5, 0.74, 1.04, 0.62, 0.86}, {3, 0.0, -0.06, 110, 40, 28, 20, 30, 1.35, 1.25, 0.5, 0.74, 1.04, 0.62, 0.86},
                            {3, 0.0, 0.16, 60, 90, 78, 16, 30, 1.35, 1.35, 0.5, 0.92, 1.06, 0.66, 0.76}},
                    {{-1, 0.05, -0.06, 20, 40, 28, 20, 30, 1.35, 1.25, 0.5, 0.74, 1.04, 0.62, 0.86}, {-1, 0.0, -0.06, 110, 40, 28, 20, 30, 1.35, 1.25, 0.5, 0.74, 1.04, 0.62, 0.86},
                            {-1, 0.0, 0.16, 60, 90, 78, 16, 30, 1.35, 1.35, 0.5, 0.92, 1.06, 0.66, 0.76}}}};
    /** Neige en couche sur une feuille : un paquet irrégulier posé sur le rameau, à la place de la plaque carrée. */
    static final double[][] NEIGE = {{6, 0.12, 0.34, 0, 50, 116, 20, 26, 1.45, 1.45, 0.5, 1.06, 1.0, 0.88, 0.80}};
    /** Bloc de neige accroché dans un arbre : trois paquets à la place du cube. */
    static final double[][] PAQUET = {{6, 0.0, 0.20, 0, 360, 90, 26, 26, 1.50, 1.50, 0.5, 0.98, 1.06, 0.80, 0.86}, {6, 0.10, -0.06, 40, 90, 46, 24, 40, 1.30, 1.15, 0.5, 0.92, 1.06, 0.80, 0.92},
            {6, -0.10, -0.10, 160, 90, 46, 24, 40, 1.25, 1.10, 0.5, 0.90, 1.04, 0.78, 0.90}};
    /** Clarté la plus forte ci-dessus : elle est dans les images, une couleur de sommet ne dépasse pas 1. */
    private static final double CLAIR = 1.06;
    private static final double[] OR = {0.6180339887, 0.7548776662, 0.5698402910, 0.8191725134, 0.6710436067, 0.5497004779};
    /** Direction du dehors, d'après les côtés libres : [sud - nord + 1][est - ouest + 1] ; -1 : aucune, au hasard. 0 : sud, 2 : ouest. */
    private static final int[][] VERS = {{3, 4, 5}, {2, -1, 6}, {1, 0, 7}};

    private Touffes() {}

    /** Rameaux d'un bloc : cas (POINTE, BORD, BUISSON) et genre de l'arbre. */
    static double[][] plans(int cas, int genre) {
        double[][] p = PLANS[cas][genre];
        return cas == POINTE && PLANS_POINTE < p.length ? new double[][]{p[0]} : p;
    }

    /** Hasard fixe d'un endroit : tirage sur 4 bits, direction par défaut sur les 3 bits suivants. */
    static int choix(int x, int y, int z) {
        int h = x * 73428767 ^ y * 91278367 ^ z * 43857439;
        h = (h ^ h >>> 15) * 0x2C1B3C6D;
        h ^= h >>> 13;
        return h & 15 | (h >>> 5 & 7) << 4;
    }

    /** Numéro de la pose (direction x 16 + tirage) ; est, sud : +1 ou -1 du côté libre, 0 si les deux côtés se valent. */
    static int pose(int choix, int est, int sud) {
        int d = VERS[sud + 1][est + 1];
        return (d < 0 ? choix >> 4 : d) * TIRAGES + (choix & 15);
    }

    /** Nombre de -1 à 1, bien réparti sur les 16 tirages : k le réglage, i le rameau. */
    private static double tirage(int v, int k, int i) {
        double t = (v + 0.5) * OR[k] + 0.37 * i + 0.13 * k;
        return 2 * (t - Math.floor(t)) - 1;
    }

    /**
     * Les rameaux d'une pose. Par rameau, 1 + 4 x 7 nombres : image, puis pour chaque sommet x, y, z (depuis le coin du bloc), u, v (0 à 1,
     * v vers le bas), clarté vue du côté tourné vers le haut, clarté de l'autre côté. Les sommets tournent dans le sens direct vus du côté
     * tourné vers le haut.
     */
    static float[][] pose(double[][] plans, int image, int pose) {
        float[][] sortie = new float[plans.length][];
        double dehors = Math.toRadians(pose / TIRAGES * 45);
        int v = pose % TIRAGES;
        double dx = -Math.sin(dehors), dz = Math.cos(dehors);
        for (int i = 0; i < plans.length; i++) {
            double[] q = plans[i];
            double a = dehors + Math.toRadians(q[3] + tirage(v, 0, i) * q[4] / 2);
            double p = Math.toRadians(q[5] + tirage(v, 1, i) * q[6] / 2), r = Math.toRadians(tirage(v, 2, i) * q[7] / 2);
            double t = (1 + 0.10 * tirage(v, 3, i)) * LARGEUR, haut = q[9] * t, large = q[8] * t;
            double sa = Math.sin(a), ca = Math.cos(a);
            double[] w = {-Math.sin(p) * sa, Math.cos(p), Math.sin(p) * ca}, cote = {ca, 0, sa}, x = croix(w, cote);
            double[] u = {cote[0] * Math.cos(r) + x[0] * Math.sin(r), cote[1] * Math.cos(r) + x[1] * Math.sin(r), cote[2] * Math.cos(r) + x[2] * Math.sin(r)};
            w = croix(u, croix(w, u));
            double n = Math.sqrt(w[0] * w[0] + w[1] * w[1] + w[2] * w[2]);
            double cx = 0.5 + q[1] * dx + 0.10 * tirage(v, 4, i), cy = 0.5 + q[2] + 0.08 * tirage(v, 5, i), cz = 0.5 + q[1] * dz + 0.10 * tirage(v, 4, i + 1);
            int im = q[0] < 0 ? image : (int) q[0];
            float[] o = new float[29], c = COUPES[im];
            o[0] = im;
            boolean droit = u[2] * w[0] - u[0] * w[2] > 0;               // le côté direct est-il tourné vers le haut ?
            for (int k = 0; k < 4; k++) {
                int s = droit ? k : 3 - k, j = 1 + k * 7;
                double cu = c[2 * s], cv = c[2 * s + 1], du = (cu - 0.5) * large, dv = (cv - q[10]) * haut / n;
                o[j] = (float) (cx + u[0] * du + w[0] * dv);
                o[j + 1] = (float) (cy + u[1] * du + w[1] * dv);
                o[j + 2] = (float) (cz + u[2] * du + w[2] * dv);
                o[j + 3] = (float) cu;
                o[j + 4] = (float) (1 - cv);
                o[j + 5] = (float) ((q[11] + (q[12] - q[11]) * cv) / CLAIR);
                o[j + 6] = (float) ((q[13] + (q[14] - q[13]) * cv) / CLAIR);
            }
            sortie[i] = o;
        }
        return sortie;
    }

    private static double[] croix(double[] a, double[] b) {
        return new double[]{a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]};
    }
}
