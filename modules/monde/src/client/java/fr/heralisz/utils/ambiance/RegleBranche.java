package fr.heralisz.utils.ambiance;

/**
 * La règle « vraie branche ou vrai portillon » (24/12). Les arbres de la carte utilisent des portillons, des barrières et des trappes en
 * guise de branches ; le jeu les dessine en rameaux ({@link Branches}), mais jamais un portillon de clôture. Un bloc devient une
 * branche seulement si :
 * <ol>
 * <li>il <b>flotte</b> : sous lui, de l'air ou des feuilles (portillon ou trappe : ou une autre branche qui flotte elle-même) ;</li>
 * <li>il ne touche <b>aucun bloc de construction ni de sol</b>, sur les quatre côtés et dessous ;</li>
 * <li>il est <b>dans un arbre</b> : une feuille à deux blocs ou moins (portillon : ou bien il touche un tronc ou une autre branche ;
 * barrière : elle touche en plus une feuille ou un tronc).</li>
 * </ol>
 * Un portillon de clôture est posé sur le sol : il échoue toujours à la première condition. Exception, en plein arbre seulement : un
 * portillon ou une trappe posé contre le tronc devient aussi une branche si <b>pas un</b> bloc de construction ou de sol n'est à deux
 * blocs ou moins, dans toutes les directions ({@link #pleinArbre}) : impossible dans un village.
 * <p>
 * Une barrière cachée au pied d'un buisson devient une simple tige ({@link #coeurDeBuisson}). De plus, l'andésite, les escaliers et les dalles dont les arbres sont aussi faits prennent l'<b>écorce</b> du tronc
 * ({@link #estEcorce}) ; falaises, trottoirs, clochers et maisons gardent leur pierre et leurs planches.
 * <p>
 * Aucune classe de Minecraft ici : la même règle est essayée sur toute la carte hors du jeu
 * (maquettes/visuel_24dec/outils/paysage/regle_branches.py) ; changer l'une oblige à changer l'autre.
 */
final class RegleBranche {
    /** Sortes de blocs (BOIS : andésite, dalles, escaliers et neige posés dans les arbres : tolérés à côté, ils ne prouvent rien). */
    static final int AIR = 0, FEUILLE = 1, TRONC = 2, BRANCHE = 3, MOU = 4, CONSTRUCTION = 5, BOIS = 6, TRONC_BOIS = 7, SOL = 8;
    /** Genres de blocs à redessiner : les trois premiers en rameau, les trois autres en écorce. */
    static final int PORTILLON = 1, BARRIERE = 2, TRAPPE = 3, ANDESITE = 4, ESCALIER = 5, DALLE = 6;
    /** Dessus, nord, sud, ouest, est, dessous : ordre de recherche de la feuille la plus proche. */
    private static final int[][] SIX = {{0, 1, 0}, {0, 0, -1}, {0, 0, 1}, {-1, 0, 0}, {1, 0, 0}, {0, -1, 0}};
    private static final int[] HAUTEURS = {0, 1, -1, 2, -2};

    /** Les blocs autour de celui qu'on dessine (deux blocs au plus de chaque côté). */
    interface Voisins {
        /** Sorte du bloc à cet écart (est, haut, sud). */
        int sorte(int dx, int dy, int dz);

        /** Essence de feuille à cet écart : 0 pas une feuille, 1 épicéa, 2 bouleau, 3 autre. */
        int feuille(int dx, int dy, int dz);
    }

    private RegleBranche() {}

    static boolean estBranche(Voisins v, int genre) {
        int bas = v.sorte(0, -1, 0);
        boolean flotte = bas == AIR || bas == FEUILLE;
        if (!flotte && genre != BARRIERE && bas == BRANCHE) {
            int bas2 = v.sorte(0, -2, 0);
            flotte = bas2 == AIR || bas2 == FEUILLE || bas2 == BRANCHE;
        }
        if (!flotte && (genre == BARRIERE || bas == CONSTRUCTION || bas == SOL)) return false;
        boolean touche = false, voisine = false;
        for (int[] d : SIX) {
            int c = v.sorte(d[0], d[1], d[2]);
            if ((c == CONSTRUCTION || c == SOL) && d[1] != 1) return false;
            if (c == FEUILLE || c == TRONC || c == TRONC_BOIS) {
                touche = true;
            } else if (c == BRANCHE) {
                voisine = true;
            }
        }
        if (flotte && genre == PORTILLON && (touche || voisine)) return true;
        if (genre == BARRIERE && !touche) return false;
        if (flotte && feuille(v) != 0) return true;
        return genre != BARRIERE && (touche || voisine) && pleinArbre(v, true);
    }

    /** Barrière qui sert de pied à un buisson : une feuille dessus, au moins deux autour, et aucun bloc de construction à côté ni dessous. */
    static boolean coeurDeBuisson(Voisins v) {
        if (v.sorte(0, 1, 0) != FEUILLE || v.sorte(0, -1, 0) == CONSTRUCTION) return false;
        int feuilles = 0;
        for (int k = 1; k < 5; k++) {
            int c = v.sorte(SIX[k][0], 0, SIX[k][2]);
            if (c == CONSTRUCTION) return false;
            if (c == FEUILLE) feuilles++;
        }
        return feuilles >= 2;
    }

    /** Pas un bloc de construction (sol vrai : ni de sol) à deux blocs ou moins. */
    private static boolean pleinArbre(Voisins v, boolean sol) {
        for (int dy = -2; dy <= 2; dy++) {
            for (int dz = -2; dz <= 2; dz++) {
                for (int dx = -2; dx <= 2; dx++) {
                    int c = v.sorte(dx, dy, dz);
                    if (c == CONSTRUCTION || sol && c == SOL) return false;
                }
            }
        }
        return true;
    }

    /**
     * Andésite, escalier ou dalle d'un arbre, à prendre en écorce : seulement si pas un bloc de construction n'est à deux blocs ou moins,
     * et :
     * <ul>
     * <li>andésite : du bois de tronc au-dessus ou au-dessous (à deux blocs au plus, à travers une autre andésite), ou sur un côté si
     * elle ne pose ni sur le sol ni sur de la pierre ;</li>
     * <li>escalier : il touche du bois de tronc, ou l'andésite d'un pied de tronc ;</li>
     * <li>dalle, ou andésite et escalier en l'air : un tronc ou une feuille à côté, et pas de sol non plus à deux blocs ou moins.</li>
     * </ul>
     */
    static boolean estEcorce(Voisins v, int genre) {
        int bas = v.sorte(0, -1, 0);
        boolean bois = false, arbre = false, libre = bas == AIR || bas == FEUILLE || bas == BRANCHE || bas == TRONC || bas == TRONC_BOIS;
        for (int[] d : SIX) {
            int c = v.sorte(d[0], d[1], d[2]);
            if (c == TRONC_BOIS) {
                bois |= genre != ANDESITE || d[1] != 0 || libre;
            } else if (c == BOIS) {
                if (genre == ANDESITE && d[1] != 0) bois |= v.sorte(0, 2 * d[1], 0) == TRONC_BOIS;
                if (genre == ESCALIER && d[1] == 0) bois |= v.sorte(d[0], 1, d[2]) == TRONC_BOIS || v.sorte(d[0], 2, d[2]) == TRONC_BOIS;
            } else if (c == FEUILLE || c == TRONC) {
                arbre |= libre || genre == DALLE;
            }
        }
        return (bois || arbre) && pleinArbre(v, genre == DALLE || !bois);
    }

    /** Essence de la feuille la plus proche (les six voisins, puis à deux blocs) ; 0 : aucune, donc un arbre mort. */
    static int feuille(Voisins v) {
        for (int[] d : SIX) {
            int f = v.feuille(d[0], d[1], d[2]);
            if (f != 0) return f;
        }
        for (int dy : HAUTEURS) {
            for (int dz = -2; dz <= 2; dz++) {
                for (int dx = -2; dx <= 2; dx++) {
                    int f = v.feuille(dx, dy, dz);
                    if (f != 0) return f;
                }
            }
        }
        return 0;
    }

    /** Un des deux dessins, d'après l'endroit. */
    static int dessin(int x, int y, int z) {
        return (x * 73856093 ^ y * 19349663 ^ z * 83492791) >> 4 & 1;
    }
}
