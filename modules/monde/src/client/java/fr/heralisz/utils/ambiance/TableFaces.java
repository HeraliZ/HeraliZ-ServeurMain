package fr.heralisz.utils.ambiance;

/**
 * Faces éclairées selon l'heure (26/12) : un mur tourné vers le soleil est plus clair et plus chaud, celui d'en face un peu plus froid. Minecraft donne à chaque
 * côté la même ombre du matin au soir ; ici, ce côté reçoit en plus un facteur (rouge, vert, bleu) refait quand le soleil a bougé, lu tel quel par la carte
 * graphique : aucune ombre portée, rien à reconstruire, aucun calcul de lumière par point de l'écran.
 * <p>
 * Règles : le dessus et le dessous ne changent jamais (un sol garde sa clarté, et une route dessinée à part reste de la même couleur que lui) ; à midi, aucun
 * côté n'est plus sombre qu'avant ; la nuit et sous la pluie, tous les facteurs valent 1 : c'est l'image d'avant. Les entités reçoivent une part de ces
 * facteurs ({@link #ENTITES}), pour qu'un joueur ressorte le moins possible plus qu'avant. Aucune classe de Minecraft ici (banc d'essai hors du jeu).
 */
public final class TableFaces {
    // ------------------------------------------------------------------------------------------------------- RÉGLAGES
    /** Le soleil passe un peu au sud (0 : au zénith à midi) : la façade sud est la plus claire à midi. */
    static final float PENCHE = 0.42f;
    /**
     * Clarté d'un mur en plein soleil, et part du chemin faite vers elle. Minecraft : 0,6 à l'est et à l'ouest, 0,8 au nord et au sud. Jamais plus de 0,80, à aucune
     * heure : un joueur ne ressort devant aucun mur plus que devant un mur nord ou sud d'avant. Le soleil se lit donc surtout à la teinte ({@link #DORE}).
     */
    static final float MUR = 0.80f, PART = 0.90f;
    /** Part de la couleur du soleil rendue en plus aux murs qui lui font face, à clarté égale : dorés matin et soir, presque rien à midi. */
    static final float DORE = 0.30f;
    /** Le soleil éclaire encore un peu les murs de biais. */
    static final float BIAIS = 0.15f;
    /** Soleil bas : ce que perd un mur dos à lui (0 à midi). */
    static final float DOS = 0.07f;
    /** Part de la teinte froide rendue aux murs à l'ombre (la carte de lumière dore tout ce qui voit le ciel, même dos au soleil). */
    static final float FROID = 0.25f;
    /** Arbres modelés (leur ombre est déjà peinte dans leurs couleurs) : part de l'effet. */
    static final float ARBRE = 0.40f;
    /**
     * Joueurs, zombies, objets : part de l'effet. Choisie par le calcul (26/12, 1 600 cas : cinq tenues, cinq fonds, quatre côtés, huit heures, 30 et 80 blocs) :
     * à 0, une tenue claire ressort devant un mur doré ; à 1, un joueur ressort devant l'herbe.
     */
    static final float ENTITES = 0.60f;
    // ----------------------------------------------------------------------------------------------------------------

    /** Sortes de faces : 0 et 31 sans effet, 1 à 26 une direction ({@link #sorte}), 27 à 30 un arbre tourné vers l'est, l'ouest, le sud, le nord. */
    public static final int SANS = 0, ARBRES = 27, SORTES = 32;
    private static final float[] AVANT = {0.6f, 0.6f, 0.8f, 0.8f}, X = {1, -1, 0, 0}, Z = {0, 0, 1, -1};

    /** Facteurs des quatre côtés, est (+x), ouest, sud (+z), nord : rouge, vert, bleu. */
    public final float[] cotes = new float[12];
    /** Les mêmes pour les entités, adoucis ({@link #ENTITES}). */
    public final float[] entites = new float[12];
    /** Facteurs des 32 sortes de faces : rouge, vert, bleu, 0. */
    public final float[] faces = new float[SORTES * 4];
    private final float[] soleil = new float[3], ombre = new float[3], froide = new float[3], doree = new float[3];

    public TableFaces() {
        calculer(0f, 1f, 1f, 0f, 0f);
    }

    /** soleilX, soleilY : direction du soleil dans le plan est-ouest (longueur 1) ; nuit, nuages, pluie : 0 à 1. */
    public void calculer(float soleilX, float soleilY, float nuit, float nuages, float pluie) {
        float force = (1f - nuit) * (1f - 0.9f * nuages) * (1f - pluie), y = Math.max(0f, soleilY);
        float n = (float) Math.sqrt(soleilX * soleilX + y * y + PENCHE * PENCHE), lx = soleilX / n, lz = PENCHE / n;
        Lumiere.parHauteur(y, Lumiere.HAUTEURS, Lumiere.PLEIN_SOLEIL, soleil);
        Lumiere.parHauteur(y, Lumiere.HAUTEURS, Lumiere.OMBRE, ombre);
        float l = 0f, d = 0f;
        for (int c = 0; c < 3; c++) {
            froide[c] = (float) Math.pow(ombre[c] / soleil[c], FROID);
            doree[c] = (float) Math.pow(soleil[c], DORE);
            l += froide[c] / 3f;                                         // moyenne des trois : le bleu n'ajoute aucun écart avec un joueur sombre
            d += doree[c] * (c == 0 ? 0.2126f : c == 1 ? 0.7152f : 0.0722f);
        }
        for (int k = 0; k < 4; k++) {
            float s = Math.max(0f, (X[k] * lx + Z[k] * lz + BIAIS) / (1f + BIAIS));
            float clair = (AVANT[k] + (MUR - AVANT[k]) * PART * s) / AVANT[k] * (1f - DOS * (1f - y) * (1f - s));
            float chaud = Math.min(1f, s / 0.35f);
            for (int c = 0; c < 3; c++) {
                float t = froide[c] / l;
                cotes[k * 3 + c] = 1f + (clair * (t + (doree[c] / d - t) * chaud) - 1f) * force;
                entites[k * 3 + c] = 1f + (cotes[k * 3 + c] - 1f) * ENTITES;
            }
        }
        for (int i = 0; i < SORTES; i++) {
            float x = 0, h = 0, z = 0;
            if (i >= 1 && i <= 26) {
                int k = i <= 13 ? i - 1 : i;                             // 13 : le centre du cube, qui n'est pas une direction
                x = k / 9 - 1;
                h = k / 3 % 3 - 1;
                z = k % 3 - 1;
            }
            float m = Math.max(1f, x * x + h * h + z * z);
            for (int c = 0; c < 3; c++) {
                float f = 1f;
                if (x != 0) f += (cotes[(x > 0 ? 0 : 3) + c] - 1f) * x * x / m;
                if (z != 0) f += (cotes[(z > 0 ? 6 : 9) + c] - 1f) * z * z / m;
                if (i >= ARBRES && i < ARBRES + 4) f = 1f + (cotes[(i - ARBRES) * 3 + c] - 1f) * ARBRE;
                faces[i * 4 + c] = f;
            }
        }
    }

    /** Numéro de la direction la plus proche de (x, y, z), 1 à 26 ; 0 : aucune. */
    public static int sorte(float x, float y, float z) {
        float s = Math.max(Math.abs(x), Math.max(Math.abs(y), Math.abs(z))) * 0.414f;       // tan(22,5°)
        if (!(s > 1e-6f)) return SANS;
        int n = (x > s ? 2 : x < -s ? 0 : 1) * 9 + (y > s ? 2 : y < -s ? 0 : 1) * 3 + (z > s ? 2 : z < -s ? 0 : 1);
        return n < 13 ? n + 1 : n;
    }

    /** Côté le plus proche d'un arbre, 27 à 30 ; 0 si la face regarde surtout le ciel ou le sol. */
    public static int arbre(float x, float y, float z) {
        float ax = Math.abs(x), az = Math.abs(z);
        if (Math.max(ax, az) < Math.abs(y) * 0.75f || ax + az < 1e-6f) return SANS;
        return ARBRES + (ax >= az ? x > 0 ? 0 : 1 : z > 0 ? 2 : 3);
    }
}
