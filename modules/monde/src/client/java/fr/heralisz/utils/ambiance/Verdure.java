package fr.heralisz.utils.ambiance;

/**
 * Verts qui varient d'un endroit à l'autre (24/12) : l'herbe passe doucement du vert frais au vert doré, deux arbres voisins n'ont
 * jamais tout à fait le même vert. Le jeu demande ces couleurs seulement quand il construit un morceau de carte (jamais à chaque
 * image) et la réponse est lue dans une petite table de 256 x 256 blocs calculée au démarrage : aucun coût visible.
 * Branché par {@link AmbianceClient}. Aucune classe de Minecraft ici : le même calcul est refait hors du jeu pour les images de
 * contrôle (maquettes/visuel_24dec/outils/paysage/verdure24.py).
 */
final class Verdure {
    // ------------------------------------------------------------------------------------------------------- RÉGLAGES
    /** Tout couper d'un coup (une seule couleur par biome, comme avant) : false. */
    static final boolean ACTIF = true;
    static final int HERBE = 0, FEUILLES = 1, BOULEAU = 2, EPICEA = 3;
    /** Force des écarts pour chacun des quatre : du doré au bleuté, puis du clair au sombre (0 : aucun). */
    static final float[] FORCE_CHAUD = {0.13f, 0.19f, 0.15f, 0.17f};
    static final float[] FORCE_CLAIR = {0.05f, 0.09f, 0.075f, 0.09f};
    /** Taille des taches (nombre de taches sur 256 blocs, puissance de 2) : herbe, arbres. */
    static final int[] TACHES = {8, 16};
    // ----------------------------------------------------------------------------------------------------------------

    private static final byte[][] CHAUD = new byte[2][], CLAIR = new byte[2][];

    static {
        for (int k = 0; k < 2; k++) {
            CHAUD[k] = melange(TACHES[k], 32, 0.62f, 11 + k);
            CLAIR[k] = melange(32, 64, 0.60f, 31 + k);
        }
    }

    private Verdure() {}

    /** Couleur rgb du biome, nuancée à l'endroit (x, z). */
    static int teinter(int rgb, int x, int z, int sorte) {
        int i = (z & 255) << 8 | (x & 255), t = sorte == HERBE ? 0 : 1;
        float c = CHAUD[t][i] / 127f * FORCE_CHAUD[sorte], l = 1f + CLAIR[t][i] / 127f * FORCE_CLAIR[sorte];
        int r = borne((rgb >> 16 & 255) * (1f + c) * l), g = borne((rgb >> 8 & 255) * (1f + 0.18f * c) * l), b = borne((rgb & 255) * (1f - c) * l);
        return 0xFF000000 | r << 16 | g << 8 | b;
    }

    private static int borne(float v) {
        return v >= 255f ? 255 : (int) (v + 0.5f);
    }

    /** Deux bruits doux mélangés (-127 à 127), 256 x 256 blocs, qui se raccordent d'un bord à l'autre. */
    private static byte[] melange(int gros, int fin, float part, int graine) {
        byte[] t = new byte[65536];
        for (int z = 0; z < 256; z++) {
            for (int x = 0; x < 256; x++) {
                float v = part * bruit(x, z, gros, graine) + (1f - part) * bruit(x, z, fin, graine + 10);
                t[z << 8 | x] = (byte) Math.round(Math.max(-1f, Math.min(1f, v * 2f - 1f)) * 127f);
            }
        }
        return t;
    }

    private static float bruit(int x, int z, int cases, int graine) {
        int pas = 256 / cases, i = z / pas, j = x / pas;
        float fz = (z % pas) / (float) pas, fx = (x % pas) / (float) pas;
        fz = fz * fz * (3f - 2f * fz);
        fx = fx * fx * (3f - 2f * fx);
        int i1 = (i + 1) % cases, j1 = (j + 1) % cases;
        float a = hasard(i, j, graine), b = hasard(i, j1, graine), c = hasard(i1, j, graine), d = hasard(i1, j1, graine);
        return (a + (b - a) * fx) * (1f - fz) + (c + (d - c) * fx) * fz;
    }

    private static float hasard(int i, int j, int graine) {
        int h = i * 374761393 + j * 668265263 + graine * 1274126177;
        h = (h ^ h >>> 13) * 1274126177;
        return ((h ^ h >>> 16) & 0xFFFF) / 65535f;
    }
}
