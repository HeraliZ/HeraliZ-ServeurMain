package fr.heraliz.noyau.client.leger;

import java.util.Arrays;

/**
 * Le sol d'un morceau de carte vu de loin (24/12), calcul seul, sans Minecraft : seize colonnes de sol voisines, ou quatre là où le terrain tourne,
 * faites de petites marches d'un huitième de bloc, deviennent une seule face en pente. De loin, une marche fait un ou deux points à l'écran et
 * coûtait autant de faces qu'à deux pas.
 * <p>
 * Jamais de fente : le long d'une colonne gardée telle quelle, ou d'un autre morceau, la pente ne passe jamais sous les vraies marches qu'elle
 * remplace, et une jupe descend de son bord jusqu'au pied de ses blocs. Ce que le voisin ne dessine pas (il est caché par la vraie forme) est donc
 * toujours derrière la pente ou la jupe.
 */
final class Pentes {
    private static final int N = 16;
    /** Écart de hauteur admis dans un carré de deux (en huitièmes de bloc), et dans un carré de quatre. */
    private static final int MARCHE_2 = 8, MARCHE_4 = 16;

    /** Par colonne ({@code z << 4 | x}) : hauteur du sol en huitièmes de bloc depuis le bas du morceau (0 : aucun sol), et sa matière. */
    final short[] haut = new short[256];
    final int[] matiere = new int[256];
    /** Côté du carré qui remplace cette colonne (0 : elle garde sa forme). */
    private final byte[] carre = new byte[256];
    /** Hauteur des coins, tous les deux blocs, et ce dont chacun doit monter pour couvrir les marches. */
    private final float[] coins = new float[81], hausse = new float[81];
    /** Coins posés sur le bord d'un carré de quatre, au milieu : rien à cacher entre lui et ses deux petits voisins. */
    private final boolean[] colles = new boolean[81];
    private float plan;

    /**
     * Range le sol en carrés de {@code grand} colonnes de côté (4 ou 2), puis de 2 où la pente ne va pas, et pose leurs coins. {@code plan} : écart admis
     * entre une marche et la pente d'un carré de quatre (en huitièmes de bloc).
     */
    void calculer(int grand, float plan) {
        this.plan = plan;
        Arrays.fill(carre, (byte) 0);
        for (int n = grand; n >= 2; n >>= 1) {
            for (int z = 0; z < N; z += n) {
                for (int x = 0; x < N; x += n) {
                    if (uni(x, z, n)) for (int i = 0; i < n * n; i++) carre[z + i / n << 4 | x + i % n] = (byte) n;
                }
            }
        }
        Arrays.fill(hausse, 0);
        for (int c = 0; c < 81; c++) coins[c] = moyenne(c % 9 * 2, c / 9 * 2);
        for (int z = 0; z < N; z += 2) {
            for (int x = 0; x < N; x += 2) {
                int n = carre[z << 4 | x];
                if (n == 0 || !premier(x, z)) continue;
                for (int s = 2; s < 6; s++) if (bord(x, z, n, s) == 2) couvrir(x, z, n, s);
            }
        }
        for (int c = 0; c < 81; c++) coins[c] += hausse[c];
        Arrays.fill(colles, false);
        for (int z = 0; z < N; z += 4) {
            for (int x = 0; x < N; x += 4) {
                if (carre[z << 4 | x] != 4) continue;
                for (int s = 2; s < 6; s++) {
                    if (bord(x, z, 4, s) != 1) continue;
                    int a = coinA(x, z, 4, s), b = coinB(x, z, 4, s);
                    coins[a + b >> 1] = (coins[a] + coins[b]) / 2;
                    colles[a + b >> 1] = true;
                }
            }
        }
    }

    int carre(int x, int z) {
        return carre[z << 4 | x];
    }

    /** Colonne qui porte les faces de son carré. */
    boolean premier(int x, int z) {
        int m = carre[z << 4 | x] - 1;
        return (x & m) == 0 && (z & m) == 0;
    }

    private boolean uni(int x, int z, int n) {
        int m = matiere[z << 4 | x], bas = Integer.MAX_VALUE, top = 0;
        for (int i = 0; i < n * n; i++) {
            int c = z + i / n << 4 | x + i % n, h = haut[c];
            if (h == 0 || carre[c] != 0 || matiere[c] != m) return false;
            bas = Math.min(bas, h);
            top = Math.max(top, h);
        }
        if (n == 2) return top - bas <= MARCHE_2;
        if (top - bas > MARCHE_4) return false;
        // plan le plus proche des seize colonnes
        float s = 0, sx = 0, sz = 0;
        for (int i = 0; i < 16; i++) {
            int h = haut[z + i / 4 << 4 | x + i % 4];
            s += h;
            sx += h * (i % 4 - 1.5f);
            sz += h * (i / 4 - 1.5f);
        }
        for (int i = 0; i < 16; i++) {
            float p = s / 16 + sx / 20 * (i % 4 - 1.5f) + sz / 20 * (i / 4 - 1.5f);
            if (Math.abs(haut[z + i / 4 << 4 | x + i % 4] - p) > plan) return false;
        }
        return true;
    }

    /** Hauteur moyenne des colonnes en pente qui touchent ce coin. */
    private float moyenne(int x, int z) {
        int s = 0, n = 0;
        for (int i = 0; i < 4; i++) {
            int a = x - (i & 1), b = z - (i >> 1);
            if (a < 0 || b < 0 || a >= N || b >= N || carre[b << 4 | a] == 0) continue;
            s += haut[b << 4 | a];
            n++;
        }
        return n == 0 ? 0 : s / (float) n;
    }

    /** Colonne k du bord s du carré ; s : 2 nord (z-), 3 sud (z+), 4 ouest (x-), 5 est (x+) ; {@code dehors} : 1 pour sa voisine. */
    private static int colonne(int x, int z, int n, int s, int k, int dehors) {
        return switch (s) {
            case 2 -> z - dehors << 4 | x + k;
            case 3 -> z + n - 1 + dehors << 4 | x + k;
            case 4 -> z + k << 4 | x - dehors;
            default -> z + k << 4 | x + n - 1 + dehors;
        };
    }

    /** 0 : même pente de l'autre côté ; 1 : pente d'une autre taille ; 2 : vraies marches, ou autre morceau. */
    private int bord(int x, int z, int n, int s) {
        if (s == 2 && z == 0 || s == 3 && z + n == N || s == 4 && x == 0 || s == 5 && x + n == N) return 2;
        int r = 0;
        for (int k = 0; k < n; k++) {
            int c = carre[colonne(x, z, n, s, k, 1)];
            if (c == 0) return 2;
            if (c != n) r = 1;
        }
        return r;
    }

    /** Bord commun à un carré de quatre et à deux de deux, collés l'un aux autres ? */
    private boolean colle(int x, int z, int n, int s) {
        int a = coinA(x, z, n, s), b = coinB(x, z, n, s);
        if (n == 4) return colles[a + b >> 1];
        int long_ = s < 4 ? a % 9 : a / 9;
        return colles[(long_ & 1) == 1 ? a : b];
    }

    private static int coin(int x, int z) {
        return (z >> 1) * 9 + (x >> 1);
    }

    /** Les deux coins du bord s, dans le sens des k croissants. */
    private static int coinA(int x, int z, int n, int s) {
        return coin(s == 5 ? x + n : x, s == 3 ? z + n : z);
    }

    private static int coinB(int x, int z, int n, int s) {
        return coin(s == 4 ? x : x + n, s == 2 ? z : z + n);
    }

    /** Monte les deux coins de ce bord pour que la pente ne passe jamais sous les marches qu'elle remplace. */
    private void couvrir(int x, int z, int n, int s) {
        int a = coinA(x, z, n, s), b = coinB(x, z, n, s);
        float d = 0, pas = (coins[b] - coins[a]) / n;
        for (int k = 0; k < n; k++) d = Math.max(d, haut[colonne(x, z, n, s, k, 0)] - coins[a] - Math.min(pas * k, pas * (k + 1)));
        hausse[a] = Math.max(hausse[a], d);
        hausse[b] = Math.max(hausse[b], d);
    }

    /**
     * Faces du carré dont le premier coin est cette colonne : la pente, puis ses jupes. {@code p} : par face, quatre points (x et z depuis cette colonne,
     * y depuis le bas du morceau, en blocs), dans le sens des faces de Minecraft ; {@code sens} : 1 dessus, 2 à 5 côtés. Rend leur nombre.
     */
    int faces(int x, int z, float[][] p, int[] sens) {
        int n = carre[z << 4 | x];
        float no = coins[coin(x, z)] / 8, so = coins[coin(x, z + n)] / 8, se = coins[coin(x + n, z + n)] / 8, ne = coins[coin(x + n, z)] / 8;
        poser(p[0], 0, no, 0, 0, so, n, n, se, n, n, ne, 0);
        sens[0] = 1;
        int f = 1;
        for (int s = 2; s < 6; s++) {
            int b = bord(x, z, n, s);
            if (b == 0 || b == 1 && colle(x, z, n, s)) continue;
            float bas = Float.MAX_VALUE;
            for (int k = 0; k < n; k++) bas = Math.min(bas, haut[colonne(x, z, n, s, k, 0)]);
            // jusqu'au pied du bloc de sol le plus bas ; entre deux pentes de tailles différentes, un demi-bloc suffit
            bas = b == 2 ? (float) (((int) bas - 1) / 8) : bas / 8 - 0.75f;
            switch (s) {
                case 2 -> poser(p[f], n, ne, 0, n, Math.min(bas, ne), 0, 0, Math.min(bas, no), 0, 0, no, 0);
                case 3 -> poser(p[f], 0, so, n, 0, Math.min(bas, so), n, n, Math.min(bas, se), n, n, se, n);
                case 4 -> poser(p[f], 0, no, 0, 0, Math.min(bas, no), 0, 0, Math.min(bas, so), n, 0, so, n);
                default -> poser(p[f], n, se, n, n, Math.min(bas, se), n, n, Math.min(bas, ne), 0, n, ne, 0);
            }
            sens[f++] = s;
        }
        return f;
    }

    private static void poser(float[] p, float... v) {
        System.arraycopy(v, 0, p, 0, 12);
    }
}
