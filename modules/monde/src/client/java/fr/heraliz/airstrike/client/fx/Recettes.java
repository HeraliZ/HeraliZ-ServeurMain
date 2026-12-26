package fr.heraliz.airstrike.client.fx;

import static fr.heraliz.airstrike.client.fx.Nuee.*;

/**
 * Ce que donne chaque impact (26/12) : explosions en plusieurs temps, napalm, conteneurs, balles, écrasement de l'hélicoptère. Tout est posé
 * d'un coup dans la {@link Nuee}, avec des départs retardés ; {@code q} (0 à 1) est la quantité permise à cette distance et avec les réglages du
 * joueur ({@link FxQuality}) : de loin, moins de bouffées, un peu plus grosses. Aucun appel à Minecraft (aperçu hors du jeu).
 */
public final class Recettes {
    private static final int SUIE = 0x231F1C, FUMEE_GRISE = 0x5C5751;

    private Recettes() {
    }

    private static int nb(float n, float q, int min) {
        return Math.max(min, Math.round(n * q));
    }

    private static float gros(float q) {
        return 1f + 0.35f * (1f - q);
    }

    private static int melange(int a, int b, float t) {
        int r = Math.round((a >> 16 & 255) + ((b >> 16 & 255) - (a >> 16 & 255)) * t), v = Math.round((a >> 8 & 255) + ((b >> 8 & 255) - (a >> 8 & 255)) * t);
        int c = Math.round((a & 255) + ((b & 255) - (a & 255)) * t);
        return r << 16 | v << 8 | c;
    }

    /** Éclair : une étoile vive un instant, un halo qui retombe. */
    public static void eclair(Nuee n, double x, double y, double z, float s, int attente) {
        int i = n.naitre(BOUFFEE, I_ETOILE, LUEUR, x, y, z, 0, 0, 0, 4, false);
        n.taille(i, 9f * s, 13f * s, 0.8f).couleur(i, 0xFFF1D2, 1f).fondu(i, 0.01f, 0.2f).tourne(i, n.r() * 6.28f, 0f).plusTard(i, attente).fondAuSol(i, y - 1.0 * s);
        i = n.naitre(BOUFFEE, I_HALO, LUEUR, x, y, z, 0, 0, 0, 9, false);
        n.taille(i, 9f * s, 14f * s, 0.5f).couleur(i, 0xFF9A45, 0.95f).fondu(i, 0.01f, 0.1f).plusTard(i, attente).fondAuSol(i, y - 1.0 * s);
    }

    /** Boule de feu : bouffées très chaudes chassées du centre, qui montent, noircissent et s'effilochent. */
    private static void boule(Nuee n, double x, double y, double z, float s, float q, int combien, float force, int attente) {
        float gr = gros(q);
        for (int k = 0, m = nb(combien, q, 5); k < m; k++) {
            double a = n.r() * Math.PI * 2, h = n.r();
            double c = Math.sqrt(Math.max(0, 1 - h * h * 0.8));
            float v = force * s * (0.10f + 0.26f * n.r());
            int i = n.naitre(BOUFFEE, I_BOUFFEE + (int) (n.r() * 8), FUMEE, x + Math.cos(a) * c * 0.7 * s * n.r(), y + (0.2 + h) * 0.8 * s, z + Math.sin(a) * c * 0.7 * s * n.r(),
                    Math.cos(a) * c * v, (0.05 + 0.75 * h) * v, Math.sin(a) * c * v, 62 + (int) (n.r() * 46), false);
            n.taille(i, 1.5f * s * gr, (3.6f + 2.2f * n.r()) * s * gr, 0.16f).vol(i, 0.86f, -0.0045f * s, 1f).couleur(i, SUIE, 0.96f).auSol(i, y - 0.3 * s).chaleur(i, 1.14f + 0.12f * n.r(), 9f + 6f * n.r() + 2f * s)
                    .fondu(i, 0.5f, 0.22f).tourne(i, n.r() * 6.28f, n.g() * 0.012f).plusTard(i, attente + (int) (n.r() * 3));
        }
    }

    /** Colonne : la chaleur emporte la fumée vers le haut, en champignon. */
    private static void colonne(Nuee n, double x, double y, double z, float s, float q, int combien, int attente) {
        // jamais deux colonnes pareilles : hauteur, penchant, départ
        float gr = gros(q), monte = 0.62f + 0.62f * n.r();
        double px = n.g() * 0.035 * s, pz = n.g() * 0.035 * s;
        for (int k = 0, m = nb(combien, q, 3); k < m; k++) {
            float h = k / (float) Math.max(1, m - 1);
            int i = n.naitre(BOUFFEE, I_BOUFFEE + (int) (n.r() * 8), FUMEE, x + n.g() * 0.45 * s, y + 0.8 * s + h * 1.6 * s, z + n.g() * 0.45 * s,
                    px * (0.3 + h) + n.g() * 0.03 * s, (0.14 + 0.44 * h) * s * monte, pz * (0.3 + h) + n.g() * 0.03 * s, 120 + (int) (n.r() * 70), false);
            n.taille(i, 2.0f * s * gr, (4.4f + 2.6f * h + n.r()) * s * gr, 0.055f).vol(i, 0.945f, -0.0030f, 1f).couleur(i, melange(SUIE, 0x3A342F, n.r()), 0.94f)
                    .chaleur(i, 1.10f, 11f + 6f * h + 2f * s).fondu(i, 1f, 0.30f).tourne(i, n.r() * 6.28f, n.g() * 0.007f).plusTard(i, attente + (int) (n.r() * 5));
        }
    }

    /** Onde de choc : la poussière qu'elle chasse au ras du sol, en couronne. */
    private static void onde(Nuee n, double x, double y, double z, float s, float q, int sol, int attente) {
        int claire = melange(sol, 0xA08C6C, 0.22f);       // la couleur du sol touché, à peine éclaircie
        float gr = gros(q);
        boolean petit = s < 0.7f;          // petite charge : une couronne basse et légère, pas un chapelet de boules
        for (int k = 0, m = nb(petit ? 11 : 20 + 8 * s, q, 6); k < m; k++) {
            double a = (k + n.r() * 0.8) / m * Math.PI * 2;
            float v = (0.55f + 0.30f * n.r()) * (petit ? 0.42f : 0.55f + 0.5f * s);
            int i = n.naitre(BOUFFEE, I_BOUFFEE + (int) (n.r() * 8), FUMEE, x + Math.cos(a) * 0.8 * s, y + 0.35, z + Math.sin(a) * 0.8 * s, Math.cos(a) * v, 0.012, Math.sin(a) * v,
                    40 + (int) (n.r() * 34), false);
            n.taille(i, (petit ? 1.7f : 0.9f) * s * gr, (petit ? 4.2f + 2f * n.r() : 2.6f + 1.5f * n.r()) * s * gr, 0.11f).vol(i, 0.87f, -0.0008f, 1f).couleur(i, claire, petit ? 0.34f : 0.52f).fondu(i, 1f, 0.15f).auSol(i, y)
                    .tourne(i, n.r() * 6.28f, n.g() * 0.01f).plusTard(i, attente);
        }
    }

    /** Gerbe de terre : jets debout qui montent d'un coup, mottes qui retombent et rebondissent. */
    private static void terre(Nuee n, double x, double y, double z, float s, float q, int sol, int mottes, float penche, int attente) {
        for (int k = 0, m = nb(4 + 3 * s, Math.max(q, 0.5f), 2); k < m; k++) {
            float inc = k == 0 ? penche : n.g() * 0.42f + penche;
            double b = n.r() * Math.PI * 2, e = k == 0 ? 0 : (0.5 + 1.1 * n.r()) * s;
            int i = n.naitre(DEBOUT, I_GERBE, MATIERE, x + Math.cos(b) * e, y - 0.1, z + Math.sin(b) * e, Math.cos(b) * 0.02, 0, Math.sin(b) * 0.02, 24 + (int) (n.r() * 14), false);
            n.taille(i, 1.8f * s, (6.0f + 4.2f * n.r()) * s, 0.22f).longueur(i, 0.62f + 0.25f * n.r()).vol(i, 0.98f, 0.0022f * s, 0f).couleur(i, melange(sol, 0x4A3B2C, 0.4f * n.r()), 0.95f)
                    .fondu(i, 0.5f, 0.30f).tourne(i, inc, 0f).plusTard(i, attente);
        }
        for (int k = 0, m = nb(mottes, q, 4); k < m; k++) {
            double a = n.r() * Math.PI * 2;
            float v = (0.10f + 0.34f * n.r()) * (0.7f + 0.4f * s);
            int i = n.naitre(ECLAT, I_ECLAT + (int) (n.r() * 8), MATIERE, x + Math.cos(a) * 0.4 * s, y + 0.3, z + Math.sin(a) * 0.4 * s, Math.cos(a) * v, 0.30 + n.r() * 0.62 * (0.6 + 0.4 * s),
                    Math.sin(a) * v, 38 + (int) (n.r() * 40), false);
            float t = (0.10f + 0.26f * n.r() * n.r()) * (0.8f + 0.3f * s);
            n.taille(i, t, t, 0.1f).vol(i, 0.985f, 0.042f, 0f).couleur(i, melange(sol, 0x241D18, 0.5f * n.r()), 1f).fondu(i, 0.01f, 0.85f).tourne(i, n.r() * 6.28f, n.g() * 0.22f)
                    .pose(i, (float) y, 0).plusTard(i, attente);
        }
    }

    public static void etincelles(Nuee n, double x, double y, double z, float s, int combien, float haut, int attente) {
        for (int k = 0; k < combien; k++) {
            double a = n.r() * Math.PI * 2;
            float v = (0.15f + 0.65f * n.r()) * s;
            int i = n.naitre(TRAIT, I_TRAIT, LUEUR, x, y, z, Math.cos(a) * v, haut * (0.15 + 0.85 * n.r()) * s, Math.sin(a) * v, 12 + (int) (n.r() * 24), false);
            n.taille(i, 0.10f + 0.07f * n.r(), 0.03f, 0.05f).longueur(i, 0.9f).vol(i, 0.965f, 0.030f, 0f).couleur(i, n.r() < 0.4f ? 0xFFE0A0 : 0xFFA246, 1f).fondu(i, 0.01f, 0.35f).plusTard(i, attente);
        }
    }

    /** Morceaux brûlants lancés loin, avec leur traînée de feu puis de fumée. */
    private static void brandons(Nuee n, double x, double y, double z, float s, int combien, int attente) {
        for (int k = 0; k < combien; k++) {
            double a = (k + n.r()) / combien * Math.PI * 2;
            float v = 0.22f + 0.36f * n.r();
            int i = n.naitre(ECLAT, I_ECLAT + (int) (n.r() * 8), MATIERE, x, y + 0.6, z, Math.cos(a) * v * s, 0.48 + 0.50 * n.r() * s, Math.sin(a) * v * s, 58 + (int) (n.r() * 34), false);
            float t = 0.24f + 0.26f * n.r();
            n.taille(i, t, t, 0.1f).vol(i, 0.988f, 0.036f, 0f).couleur(i, 0x2B2724, 1f).fondu(i, 0.01f, 0.9f).tourne(i, n.r() * 6.28f, n.g() * 0.3f).pose(i, (float) y, 2).plusTard(i, attente);
        }
    }

    // ------------------------------------------------------------------ impacts
    /** Bombe, sous-munition, bombe guidée : {@code s} = 1 pour une bombe. {@code sol} : couleur du terrain touché. */
    public static void explosion(Nuee n, double x, double y, double z, float s, float q, int sol, boolean pres) {
        eclair(n, x, y + 1.0 * s, z, s, 0);
        boule(n, x, y, z, s, q, 11 + 5 * s, 1f, 0);
        if (s > 0.7f) colonne(n, x, y, z, s, q, 5 + 3 * s, 1);
        onde(n, x, y, z, s, q, sol, 0);
        terre(n, x, y, z, s, q, sol, pres ? Math.round(14 + 14 * s) : 5, 0f, 0);
        if (pres) {
            etincelles(n, x, y + 0.6, z, 0.75f + 0.45f * s, nb(16 + 10 * s, q, 4), 1.1f, 0);
            if (s > 0.7f) brandons(n, x, y, z, 0.8f + 0.3f * s, nb(2 + 2 * s, q, 1), 0);
        }
    }

    private static void boule(Nuee n, double x, double y, double z, float s, float q, float combien, float force, int attente) {
        boule(n, x, y, z, s, q, Math.round(combien), force, attente);
    }

    private static void colonne(Nuee n, double x, double y, double z, float s, float q, float combien, int attente) {
        colonne(n, x, y, z, s, q, Math.round(combien), attente);
    }

    /**
     * L'écrasement de l'hélicoptère, en cinq temps : le réservoir (la grande boule de feu, l'onde de choc, la terre), la poutre de queue, les
     * roquettes qui partent dans tous les sens, le second réservoir, puis la colonne noire. (fx, fz) : sens du nez, unitaire.
     */
    public static void ecrasement(Nuee n, double x, double y, double z, double fx, double fz, float q, int sol, boolean pres) {
        // 1. contact : la terre part devant, une première boule basse
        terre(n, x + fx * 3.2, y, z + fz * 3.2, 1.35f, q, sol, pres ? 26 : 6, 0.15f, 0);
        eclair(n, x, y + 1.6, z, 1.5f, 0);
        boule(n, x, y + 0.5, z, 1.35f, q, 15, 1.1f, 0);
        onde(n, x, y, z, 1.75f, q, sol, 1);
        // 2. le réservoir : la grande boule de feu monte en champignon
        eclair(n, x, y + 3.0, z, 2.6f, 4);
        boule(n, x, y + 1.4, z, 2.6f, q, 30, 1.35f, 4);
        colonne(n, x, y + 1.0, z, 2.3f, q, 13, 6);
        if (pres) {
            etincelles(n, x, y + 1.5, z, 1.55f, nb(46, q, 8), 1.25f, 4);
            brandons(n, x, y + 1.0, z, 1.25f, nb(9, q, 3), 4);
        }
        // 3. la poutre de queue
        double tx = x - fx * 5.5 - fz * 1.5, tz = z - fz * 5.5 + fx * 1.5;
        eclair(n, tx, y + 1.4, tz, 1.1f, 13);
        boule(n, tx, y + 0.4, tz, 1.15f, q, 12, 1f, 13);
        terre(n, tx, y, tz, 0.8f, q, sol, pres ? 10 : 0, 0f, 13);
        // 4. les munitions : petites explosions décalées, fusées qui partent en vrille
        for (int k = 0; k < 4; k++) {
            int t = 21 + k * 7 + (int) (n.r() * 4);
            double ax = x + n.g() * 1.6, az = z + n.g() * 1.6;
            eclair(n, ax, y + 1.3, az, 0.55f, t);
            boule(n, ax, y + 0.6, az, 0.62f, q, 6, 1f, t);
            if (!pres) continue;
            etincelles(n, ax, y + 1.0, az, 1.1f, nb(14, q, 3), 1.3f, t);
            double a = n.r() * Math.PI * 2;
            int i = n.naitre(ECLAT, I_ECLAT + k, MATIERE, ax, y + 1.0, az, Math.cos(a) * 0.55, 0.62 + 0.3 * n.r(), Math.sin(a) * 0.55, 62, false);
            n.taille(i, 0.30f, 0.30f, 0.1f).vol(i, 0.992f, 0.030f, 0f).couleur(i, 0x2B2724, 1f).fondu(i, 0.01f, 0.9f).tourne(i, 0f, 0.5f).pose(i, (float) y, 2).plusTard(i, t);
        }
        // 5. second réservoir, plus gras : beaucoup de fumée
        eclair(n, x + fz, y + 1.8, z - fx, 1.5f, 38);
        boule(n, x + fz, y + 0.8, z - fx, 1.9f, q, 16, 1.0f, 38);
        // cendres rouges qui montent en tournant
        for (int k = 0, m = pres ? nb(34, q, 6) : 0; k < m; k++) {
            int i = n.naitre(BOUFFEE, I_HALO, LUEUR, x + n.g() * 2.2, y + 1 + n.r() * 3, z + n.g() * 2.2, n.g() * 0.03, 0.10 + 0.12 * n.r(), n.g() * 0.03, 60 + (int) (n.r() * 70), false);
            n.taille(i, 0.22f, 0.10f, 0.02f).vol(i, 0.985f, -0.0006f, 3f).couleur(i, 0xFF8A3A, 1f).fondu(i, 3f, 0.4f).plusTard(i, 10 + (int) (n.r() * 60));
        }
        // la colonne noire monte longtemps
        for (int k = 0, m = nb(46, q, 14); k < m; k++) {
            int i = n.naitre(BOUFFEE, I_BOUFFEE + (int) (n.r() * 8), FUMEE, x + n.g() * 0.9, y + 1.2 + n.r(), z + n.g() * 0.9, n.g() * 0.015, 0.23 + 0.08 * n.r(), n.g() * 0.015,
                    170 + (int) (n.r() * 60), false);
            n.taille(i, 1.9f * gros(q), (6.0f + 2.5f * n.r()) * gros(q), 0.020f).vol(i, 0.985f, -0.0010f, 2.2f).couleur(i, melange(0x181513, 0x2C2723, n.r()), 0.92f).chaleur(i, 0.95f, 8f)
                    .fondu(i, 3f, 0.35f).tourne(i, n.r() * 6.28f, n.g() * 0.006f).plusTard(i, 14 + k * 5);
        }
    }

    /** Le nez touche et laboure : terre jetée vers l'avant et sur les côtés, étincelles ; à chaque tick de la glissade. */
    public static void labour(Nuee n, double x, double y, double z, double fx, double fz, float q, int sol) {
        for (int k = 0, m = nb(3, q, 1); k < m; k++) {
            double c = n.r() < 0.5f ? -1 : 1, w = 0.10 + 0.16 * n.r();
            int i = n.naitre(BOUFFEE, I_BOUFFEE + (int) (n.r() * 8), FUMEE, x + fz * c * 0.8, y + 0.4, z - fx * c * 0.8, fx * 0.16 + fz * c * w, 0.10 + 0.12 * n.r(), fz * 0.16 - fx * c * w,
                    36 + (int) (n.r() * 22), false);
            n.taille(i, 0.9f, 3.0f + n.r(), 0.10f).vol(i, 0.90f, 0.002f, 1f).couleur(i, melange(sol, 0x8C7C64, 0.15f), 0.72f).auSol(i, y).fondu(i, 1f, 0.15f).tourne(i, n.r() * 6.28f, n.g() * 0.02f);
        }
        terre(n, x + fx * 0.6, y, z + fz * 0.6, 0.55f, q, sol, nb(5, q, 1), 0.2f, 0);
        etincelles(n, x, y + 0.3, z, 0.6f, nb(4, q, 1), 0.7f, 0);
    }

    /** Napalm : nappe de feu qui s'étale, gouttes brûlantes, fumée noire et grasse. */
    public static void napalm(Nuee n, double x, double y, double z, float q, boolean pres) {
        eclair(n, x, y + 1.2, z, 1.3f, 0);
        float gr = gros(q);
        for (int k = 0, m = nb(30, q, 8); k < m; k++) {
            double a = n.r() * Math.PI * 2;
            float v = 0.18f + 0.52f * n.r();
            int i = n.naitre(BOUFFEE, I_BOUFFEE + (int) (n.r() * 8), FUMEE, x, y + 0.7 + n.r(), z, Math.cos(a) * v, 0.03 + 0.17 * n.r(), Math.sin(a) * v, 50 + (int) (n.r() * 40), false);
            n.taille(i, 1.5f * gr, (3.4f + 1.8f * n.r()) * gr, 0.13f).vol(i, 0.87f, -0.0052f, 1f).couleur(i, 0x1B1715, 0.95f).auSol(i, y).chaleur(i, 1.22f, 11f + 8f * n.r()).fondu(i, 0.5f, 0.2f)
                    .tourne(i, n.r() * 6.28f, n.g() * 0.012f).plusTard(i, (int) (n.r() * 5));
        }
        colonne(n, x, y + 1, z, 1.5f, q, 7, 3);
        if (pres) brandons(n, x, y, z, 1.0f, nb(7, q, 2), 0);
        if (pres) etincelles(n, x, y + 0.8, z, 1.0f, nb(22, q, 4), 0.9f, 0);
    }

    /** Ouverture d'une bombe à sous-munitions, en l'air. */
    public static void ouverture(Nuee n, double x, double y, double z, float q) {
        eclair(n, x, y, z, 0.35f, 0);
        for (int k = 0, m = nb(8, q, 3); k < m; k++) {
            int i = n.naitre(BOUFFEE, I_BOUFFEE + (int) (n.r() * 8), FUMEE, x, y, z, n.g() * 0.16, n.g() * 0.10, n.g() * 0.16, 44, false);
            n.taille(i, 0.7f, 2.2f, 0.10f).vol(i, 0.86f, 0f, 1f).couleur(i, FUMEE_GRISE, 0.7f).fondu(i, 1f, 0.2f).tourne(i, n.r() * 6.28f, n.g() * 0.02f);
        }
        etincelles(n, x, y, z, 0.5f, nb(8, q, 2), 0.6f, 0);
    }

    /** Un conteneur (fumée, gaz) touche le sol. */
    public static void conteneur(Nuee n, double x, double y, double z, float q, int sol) {
        terre(n, x, y, z, 0.45f, q, sol, nb(7, q, 2), 0f, 0);
        for (int k = 0, m = nb(6, q, 2); k < m; k++) {
            int i = n.naitre(BOUFFEE, I_BOUFFEE + (int) (n.r() * 8), FUMEE, x, y + 0.3, z, n.g() * 0.09, 0.05, n.g() * 0.09, 36, false);
            n.taille(i, 0.6f, 2.0f, 0.10f).vol(i, 0.88f, 0f, 1f).couleur(i, melange(sol, 0xA08C6C, 0.25f), 0.65f).auSol(i, y).fondu(i, 1f, 0.2f).tourne(i, n.r() * 6.28f, n.g() * 0.02f);
        }
    }

    /** Obus du mitraillage : petit jet de terre, éclat, poussière. */
    public static void obus(Nuee n, double x, double y, double z, float q, int sol, boolean pres) {
        int i = n.naitre(DEBOUT, I_GERBE, MATIERE, x, y - 0.05, z, 0, 0, 0, 13 + (int) (n.r() * 6), false);
        n.taille(i, 0.5f, 2.3f + 1.1f * n.r(), 0.32f).longueur(i, 0.55f).vol(i, 0.98f, 0.002f, 0f).couleur(i, sol, 0.95f).fondu(i, 0.3f, 0.25f).tourne(i, n.g() * 0.25f, 0f);
        i = n.naitre(BOUFFEE, I_BOUFFEE + (int) (n.r() * 8), FUMEE, x, y + 0.35, z, n.g() * 0.03, 0.055, n.g() * 0.03, 26 + (int) (n.r() * 16), true);
        n.taille(i, 0.5f, 1.7f + 0.8f * n.r(), 0.13f).vol(i, 0.92f, 0f, 1f).couleur(i, melange(sol, 0xA08C6C, 0.25f), 0.6f).auSol(i, y).fondu(i, 1f, 0.15f).tourne(i, n.r() * 6.28f, n.g() * 0.02f);
        if (!pres) return;
        i = n.naitre(BOUFFEE, I_ETOILE, LUEUR, x, y + 0.2, z, 0, 0, 0, 3, true);
        n.taille(i, 1.1f, 1.5f, 0.5f).couleur(i, 0xFFC27A, 0.9f).fondu(i, 0.01f, 0.2f).tourne(i, n.r() * 6.28f, 0f);
        etincelles(n, x, y + 0.15, z, 0.45f, nb(3, q, 1), 0.9f, 0);
    }

    /** Atterrissage de la caisse : couronne de poussière. */
    public static void caisse(Nuee n, double x, double y, double z, float q, int sol) {
        terre(n, x, y, z, 0.35f, q, sol, nb(14, q, 3), 0f, 0);
        for (int k = 0, m = nb(18, q, 8); k < m; k++) {
            double a = (k + n.r() * 0.6) / m * Math.PI * 2;
            int i = n.naitre(BOUFFEE, I_BOUFFEE + (int) (n.r() * 8), FUMEE, x + Math.cos(a) * 1.5, y + 0.25, z + Math.sin(a) * 1.5, Math.cos(a) * 0.26, 0.012, Math.sin(a) * 0.26, 34 + (int) (n.r() * 14), false);
            n.taille(i, 0.8f, 2.3f + 0.7f * n.r(), 0.10f).vol(i, 0.87f, 0f, 1f).couleur(i, melange(sol, 0xA08C6C, 0.25f), 0.55f).auSol(i, y).fondu(i, 1f, 0.15f).tourne(i, n.r() * 6.28f, n.g() * 0.012f);
        }
    }

    /** Une pièce saute en vol : éclair, petite boule de feu, étincelles. */
    public static void detache(Nuee n, double x, double y, double z, float s, float q) {
        eclair(n, x, y, z, 0.8f * s, 0);
        boule(n, x, y - 0.3, z, 0.7f * s, q, 9, 1f, 0);
        etincelles(n, x, y, z, 0.8f * s, nb(18, q, 4), 0.8f, 0);
    }

    /** Traînée de feu et de fumée entre deux places (un tick de vol d'un morceau) ; {@code force} de 1 à 0. */
    public static void trainee(Nuee n, double x0, double y0, double z0, double x1, double y1, double z1, float force) {
        for (int k = 0; k < 2; k++) {
            float f = (k + n.r()) * 0.5f;
            int i = n.naitre(BOUFFEE, I_BOUFFEE + (int) (n.r() * 8), FUMEE, x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, z0 + (z1 - z0) * f, n.g() * 0.012, 0.02, n.g() * 0.012, 34 + (int) (n.r() * 26), true);
            n.taille(i, 0.4f + 0.6f * force * n.r(), 1.4f + 1.6f * force * n.r(), 0.055f).vol(i, 0.93f, -0.0012f, 1.4f).couleur(i, 0x29241F, (0.22f + 0.36f * n.r()) * (0.35f + 0.65f * force)).chaleur(i, 1.1f * force, 5f).fondu(i, 1f, 0f)
                    .tourne(i, n.r() * 6.28f, n.g() * 0.02f);
        }
    }

    // ------------------------------------------------------------------ feux qui durent
    /** Un feu posé au sol ou sur l'épave, haut de {@code h} : des langues qui naissent, se dressent et se détachent, et parfois une volute qui roule. */
    public static void flamme(Nuee n, double x, double y, double z, float h, boolean ambiance) {
        if (n.r() < 0.86f) {
            int i = n.naitre(DEBOUT, I_FLAMME, FUMEE, x, y - 0.12, z, 0, 0.002, 0,      // le pied dans le sol
                    13 + (int) (n.r() * 10), ambiance);
            float t = h * (0.78f + 0.42f * n.r());
            n.taille(i, t * 0.9f, t * 1.1f, 0.12f).longueur(i, 0.52f + 0.22f * n.r()).vol(i, 0.98f, 0f, 0f).couleur(i, 0x1A0E06, 1f).chaleur(i, 0.84f + 0.12f * n.r(), 90f).fondu(i, 1f, 0.90f)
                    .tourne(i, 0.06f + n.g() * 0.08f, 0f);
            return;
        }
        int i = n.naitre(BOUFFEE, I_BOUFFEE + (int) (n.r() * 8), FUMEE, x + n.g() * 0.12, y + 0.25 * h, z + n.g() * 0.12, n.g() * 0.008, 0.045 + 0.030 * h * n.r(), n.g() * 0.008, 13 + (int) (n.r() * 11), ambiance);
        n.taille(i, h * 0.34f, h * (0.62f + 0.30f * n.r()), 0.13f).vol(i, 0.98f, -0.0022f, 0.6f).couleur(i, 0x2A1A10, 0.92f).auSol(i, y).chaleur(i, 1.05f, 6f + 3f * n.r()).fondu(i, 2f, 0.30f)
                .tourne(i, n.r() * 6.28f, n.g() * 0.05f);
    }

    /** Une bouffée noire au-dessus d'un feu, encore rouge à sa naissance. */
    public static void fumeeDeFeu(Nuee n, double x, double y, double z, float s, float chaud, int vie) {
        int i = n.naitre(BOUFFEE, I_BOUFFEE + (int) (n.r() * 8), FUMEE, x, y, z, n.g() * 0.012, 0.10 + 0.05 * n.r(), n.g() * 0.012, vie, true);
        // un petit foyer fume léger et effiloché ; une grande colonne, épaisse
        boolean petit = s < 1.3f;
        n.taille(i, (petit ? 0.9f : 0.55f) * s, (petit ? 2.0f + 0.9f * n.r() : 2.1f + 0.9f * n.r()) * s, petit ? 0.045f : 0.022f).vol(i, 0.985f, -0.0011f, petit ? 2.4f : 1.8f)
                .couleur(i, melange(0x1A1715, 0x332D28, n.r()), petit ? 0.42f : 0.95f).chaleur(i, chaud, petit ? 5f : 7f).fondu(i, petit ? 5f : 3f, petit ? 0.05f : 0.30f).tourne(i, n.r() * 6.28f, n.g() * 0.008f);
    }
}
