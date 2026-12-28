package fr.heralisz.utils.ambiance;

/**
 * Couleur de la lumière (24/12) : plein soleil un peu chaud, ombre un peu bleutée, matin et soir dorés, lampes chaudes.
 * Travaille sur la table de 16 x 16 couleurs que {@link CielHeraliz} calcule déjà 20 fois par seconde : aucun dessin en plus.
 * <p>
 * Règles : chaque case garde sa clarté à l'écran ou en gagne un peu, quel que soit le réglage « luminosité » du joueur, sauf dehors en plein jour, assombri
 * de {@code clarte_jour} (28/12, demande du propriétaire : « trop éclairé », heraliz_affichage-server.toml) ; la nuit garde exactement sa force (sans lampe, la table de nuit est inchangée).
 * Aucune classe de Minecraft ici : le même calcul est refait hors du jeu pour les images de contrôle
 * (maquettes/visuel_24dec/outils/paysage/ambiance24.py, mêmes noms de réglages).
 */
final class Lumiere {
    // ------------------------------------------------------------------------------------------------------- RÉGLAGES
    /** Tout couper d'un coup (retour à la lumière d'avant) : false. */
    static final boolean ACTIF = true;
    /** Hauteurs du soleil des deux tables ci-dessous (0 : à l'horizon, 1 : au plus haut, à midi). */
    static final float[] HAUTEURS = {0.00f, 0.12f, 0.28f, 0.50f, 0.75f, 1.00f};
    /** Couleur (rouge, vert, bleu) d'un endroit en plein soleil ; plus le bleu est bas, plus c'est doré. */
    static final float[][] PLEIN_SOLEIL = {{1.00f, 0.76f, 0.54f}, {1.00f, 0.825f, 0.62f}, {1.00f, 0.895f, 0.74f}, {1.00f, 0.95f, 0.84f},
            {1.00f, 0.98f, 0.90f}, {1.00f, 0.985f, 0.915f}};
    /** Couleur d'un endroit à l'ombre du ciel (sous un arbre, un auvent) ; plus le bleu est haut, plus c'est froid. */
    static final float[][] OMBRE = {{0.90f, 0.86f, 1.08f}, {0.92f, 0.90f, 1.10f}, {0.92f, 0.945f, 1.12f}, {0.93f, 0.975f, 1.13f},
            {0.94f, 0.99f, 1.13f}, {0.95f, 0.99f, 1.12f}};
    /** Soleil des pays froids : or pâle un peu rosé (la neige du soir ne devient pas du sable), et sa part dans le mélange. */
    static final float[] SOLEIL_FROID = {1.00f, 0.945f, 0.91f};
    static final float FROID_PART = 0.70f;
    /** Couleur de la lumière quand le ciel est couvert ou qu'il pleut (ni soleil ni ombre). */
    static final float[] COUVERT = {0.97f, 1.00f, 1.045f};
    /** Niveaux de lumière du ciel (0 à 15) entre lesquels on passe de l'ombre au plein soleil. */
    static final float SOLEIL_DEBUT = 11f, SOLEIL_FIN = 15f;
    /** L'ombre, de jour, un peu plus claire qu'avant (1 : pareil). */
    static final float OMBRE_PLUS = 1.05f;
    /** Le plein soleil bas (matin, soir) un peu plus lumineux qu'avant (1 : pareil). */
    static final float DORE_PLUS = 1.13f;
    /** Couleur d'une lampe ou d'une torche : tout près, puis au bout de sa portée. Blanc un peu chaud : avec l'orange de Minecraft, une pièce entière tournait au brun
     *  et les meubles perdaient leurs couleurs (24/12, photos des bunkers de la nouvelle île). */
    static final float[] LAMPE_PRES = {1.00f, 0.955f, 0.82f}, LAMPE_LOIN = {1.00f, 0.88f, 0.68f};
    /** Tout près d'une lampe, la nuit ou à l'intérieur : clarté laissée à la couleur (1 : blanc comme avant). Un peu plus loin : gain. */
    static final float LAMPE_MAX = 0.955f, LAMPE_PLUS = 1.18f;
    /** Jusqu'à ce niveau de lumière du ciel, une case compte comme l'intérieur d'un bâtiment (lampes traitées comme la nuit). */
    static final float DEDANS = 5f;
    // ----------------------------------------------------------------------------------------------------------------

    private static final float LR = 0.2126f, LG = 0.7152f, LB = 0.0722f;
    /** Inverse de la courbe « luminosité » du joueur (257 cases), refaite seulement si le réglage change. */
    private static final float[] INVERSE = new float[257];
    private static float gamma = Float.NaN;
    private static final float[] SOLEIL = new float[3], OMBRES = new float[3];
    private static float nuit, dore, clarte = 1f;

    private Lumiere() {}

    /** Une fois par table (avant la première case). soleil : hauteur -1 à 1 ; nuages, froid 0 à 1 ; n : nuit 0 à 1. */
    static void preparer(float soleil, float nuages, float n, float luminosite, float froid, float clarteJour) {
        clarte = clarteJour;
        float s = Math.max(0f, soleil);
        parHauteur(s, HAUTEURS, PLEIN_SOLEIL, SOLEIL);
        parHauteur(s, HAUTEURS, OMBRE, OMBRES);
        for (int k = 0; k < 3; k++) {
            SOLEIL[k] += (SOLEIL_FROID[k] - SOLEIL[k]) * FROID_PART * froid;
            SOLEIL[k] += (COUVERT[k] - SOLEIL[k]) * nuages;
            OMBRES[k] += (COUVERT[k] - OMBRES[k]) * nuages;
        }
        nuit = n;
        dore = 1f + (DORE_PLUS - 1f) * (1f - lisse(0.25f, 0.60f, s)) * (1f - nuages);
        float g = Math.max(0f, Math.min(1f, luminosite));
        if (g != gamma) {
            gamma = g;
            for (int i = 0; i <= 256; i++) {
                INVERSE[i] = avantOeil(i / 256f, g);
            }
        }
    }

    /**
     * Une case : c = couleur calculée jusqu'ici (remplacée), lampes et ciel = clarté de chacune des deux lumières dans cette
     * case, bloc et ciel15 = niveaux 0 à 15.
     */
    static void teinter(float[] c, float lampes, float ciel, int bloc, int niveauCiel) {
        float r = oeil(c[0]), g = oeil(c[1]), b = oeil(c[2]);          // ce que le joueur voyait
        float l0 = LR * r + LG * g + LB * b;
        if (l0 <= 1e-4f) return;
        float pb = lampes / Math.max(lampes + ciel, 1e-4f);             // part des lampes dans cette case
        pb = pb * pb * (3f - 2f * pb);
        float w = lisse(SOLEIL_DEBUT, SOLEIL_FIN, niveauCiel), jour = 1f - nuit;
        float tr = OMBRES[0] + (SOLEIL[0] - OMBRES[0]) * w;
        float tg = OMBRES[1] + (SOLEIL[1] - OMBRES[1]) * w;
        float tb = OMBRES[2] + (SOLEIL[2] - OMBRES[2]) * w;
        float lt = LR * tr + LG * tg + LB * tb;
        tr = tr / lt + (r / l0 - tr / lt) * nuit;                       // la nuit : exactement la teinte d'avant
        tg = tg / lt + (g / l0 - tg / lt) * nuit;
        tb = tb / lt + (b / l0 - tb / lt) * nuit;
        float plus = 1f + ((OMBRE_PLUS - 1f) * (1f - w) * lisse(2f, 6f, niveauCiel) + (dore - 1f) * w) * jour;
        plus = Math.min(plus, Math.max(1f, 1f / (Math.max(tr, Math.max(tg, tb)) * l0)));   // pas au point de blanchir la couleur
        float cible = l0 * (plus + (1f - plus) * pb);
        if (pb > 0f) {
            float p = lisse(6f, 14f, bloc);
            float ar = LAMPE_LOIN[0] + (LAMPE_PRES[0] - LAMPE_LOIN[0]) * p;
            float ag = LAMPE_LOIN[1] + (LAMPE_PRES[1] - LAMPE_LOIN[1]) * p;
            float ab = LAMPE_LOIN[2] + (LAMPE_PRES[2] - LAMPE_LOIN[2]) * p;
            float la = LR * ar + LG * ag + LB * ab;
            tr += (ar / la - tr) * pb;
            tg += (ag / la - tg) * pb;
            tb += (ab / la - tb) * pb;
            cible += (Math.min(l0 * LAMPE_PLUS, LAMPE_MAX) - cible) * pb * Math.max(nuit, 1f - lisse(0f, DEDANS, niveauCiel));
        }
        // plein jour dehors : assombri, au soleil plus qu'à l'ombre, jamais dans un bâtiment ni près d'une lampe
        cible *= 1f - (1f - clarte) * (0.8f + 0.2f * w) * lisse(DEDANS, SOLEIL_DEBUT, niveauCiel) * jour * (1f - pb);
        r = tr * cible;
        g = tg * cible;
        b = tb * cible;
        if (r > 1f || g > 1f || b > 1f) {                              // trop fort : vers le blanc, juste ce qu'il faut
            r = Math.min(r, 1f);
            g = Math.min(g, 1f);
            b = Math.min(b, 1f);
            float l1 = LR * r + LG * g + LB * b;
            if (cible > l1) {
                float k = Math.min(1f, (cible - l1) / Math.max(1f - l1, 1e-4f));
                r += (1f - r) * k;
                g += (1f - g) * k;
                b += (1f - b) * k;
            }
        }
        c[0] = inverse(r);
        c[1] = inverse(g);
        c[2] = inverse(b);
    }

    /** Couleur d'une table à une hauteur du soleil (lignes droites entre les points). */
    static void parHauteur(float h, float[] xs, float[][] table, float[] sortie) {
        int i = 0;
        while (i < xs.length - 2 && h > xs[i + 1]) i++;
        float t = Math.max(0f, Math.min(1f, (h - xs[i]) / (xs[i + 1] - xs[i])));
        for (int k = 0; k < 3; k++) {
            sortie[k] = table[i][k] + (table[i + 1][k] - table[i][k]) * t;
        }
    }

    static float lisse(float a, float b, float x) {
        float t = Math.max(0f, Math.min(1f, (x - a) / (b - a)));
        return t * t * (3f - 2f * t);
    }

    /** Réglage « luminosité » du joueur (LightTexture.notGamma, mélangé selon le curseur). */
    private static float oeil(float c) {
        c = Math.max(0f, Math.min(1f, c));
        float q = (1f - c) * (1f - c);
        return c + (1f - q * q - c) * gamma;
    }

    /** La valeur à donner pour voir f (quelques pas de Newton). */
    private static float avantOeil(float f, float g) {
        if (g <= 0f || f >= 0.9995f) return f;
        double c = f / (1 + 3 * g * (1 - f));
        for (int i = 0; i < 8; i++) {
            double q = 1 - c, v = c + (1 - q * q * q * q - c) * g - f, p = 1 + g * (4 * q * q * q - 1);
            c = Math.max(0, Math.min(1, c - v / Math.max(p, 0.05)));
        }
        return (float) c;
    }

    private static float inverse(float f) {
        float x = Math.max(0f, Math.min(1f, f)) * 256f;
        int i = Math.min(255, (int) x);
        return INVERSE[i] + (INVERSE[i + 1] - INVERSE[i]) * (x - i);
    }
}
