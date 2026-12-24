package fr.heraliz.recolte.client.enmain;

/**
 * Un geste d'outil, calculé d'avance : une ligne de {@link #N} nombres tous les 120èmes de seconde (écrite par
 * {@link EcritureGeste} au chargement), lue à chaque image par une simple moyenne de deux lignes. Aucune allocation, aucun
 * calcul de courbe pendant le jeu.
 * <pre>
 *    ticks   0 ────── 3,4 ──── 6,0 ── 8 ─────────── 24
 *          repos     élan    impact  arrachage   repos
 * </pre>
 * Repère : celui de la caméra (x à droite, y en haut, -z devant ; mètres), joueur droitier.
 */
final class Geste {
    /** Instant de l'impact (ticks depuis le début du coup) : l'attaque part au serveur à ce moment. Règle du jeu, ne pas changer. */
    static final float IMPACT = 6.0F;
    /** Durée d'un coup (ticks) : un peu moins que la cadence, l'outil est revenu au repos avant le coup suivant. */
    static final float FIN = 24.0F;

    /** Place de la main du bout du manche, orientation de l'outil (quaternion), les deux prises le long du manche (m depuis le bas). */
    static final int X = 0, Y = 1, Z = 2, QX = 3, QY = 4, QZ = 5, QW = 6, BAS = 7, HAUT = 8;
    /** D'où viennent les avant-bras droit et gauche (x, y, z), et mouvement de la caméra (degrés : tangage + en bas, lacet, roulis). */
    static final int COUDE_D = 9, COUDE_G = 12, VUE_T = 15, VUE_L = 16, VUE_R = 17;
    /** Nombres par ligne, lignes par seconde. */
    static final int N = 18, PAR_SECONDE = 120;

    final String nom;
    /** Durée (s). */
    final float duree;
    private final float[] lignes;
    private final int nb;

    Geste(String nom, float duree, float[] lignes) {
        this.nom = nom;
        this.duree = duree;
        this.lignes = lignes;
        this.nb = lignes.length / N;
    }

    /** Écrit dans {@code out} l'état du geste à {@code s} secondes (borné à sa durée). */
    void lire(float s, float[] out) {
        float r = s * PAR_SECONDE;
        int i = r <= 0.0F ? 0 : (int) r;
        if (i >= nb - 1) {
            System.arraycopy(lignes, (nb - 1) * N, out, 0, N);
            return;
        }
        float f = r <= 0.0F ? 0.0F : r - i;
        int a = i * N, b = a + N;
        for (int k = 0; k < N; k++) {
            out[k] = lignes[a + k] + (lignes[b + k] - lignes[a + k]) * f;
        }
        normer(out);
    }

    /** Le quaternion d'une ligne, ramené à une rotation. */
    static void normer(float[] v) {
        float l = v[QX] * v[QX] + v[QY] * v[QY] + v[QZ] * v[QZ] + v[QW] * v[QW];
        float n = 1.0F / (float) Math.sqrt(l);
        v[QX] *= n;
        v[QY] *= n;
        v[QZ] *= n;
        v[QW] *= n;
    }

    /** {@code v} glisse vers {@code vers} de la part f (0 : inchangé, 1 : arrivé), par le plus court chemin. */
    static void meler(float[] v, float[] vers, float f) {
        float d = v[QX] * vers[QX] + v[QY] * vers[QY] + v[QZ] * vers[QZ] + v[QW] * vers[QW];
        float s = d < 0.0F ? -1.0F : 1.0F;
        for (int k = 0; k < N; k++) {
            float b = k >= QX && k <= QW ? vers[k] * s : vers[k];
            v[k] += (b - v[k]) * f;
        }
        normer(v);
    }
}
