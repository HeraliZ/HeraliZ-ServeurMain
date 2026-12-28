package fr.heralisz.utils.zombies;

/**
 * Les 31 morceaux du corps d'un zombie (28/12) et leurs quatre états, deux bits par morceau dans un seul nombre : c'est tout ce
 * que le serveur envoie, et seulement quand il change. Mêmes numéros que modules/monde/outils/zombies_28dec/decoupe.py, qui écrit
 * les faces et leurs conditions : les deux se changent ensemble.
 * <pre>
 * tête 0 à 7 : (gauche ? 1) + (bas ? 2) + (arrière ? 4)      cou 8
 * torse 9 à 14 : poitrine, côtes, ventre, chacun droite puis gauche
 * bras droit 15 à 18 : épaule, bras, avant-bras, main          bras gauche 19 à 22
 * jambe droite 23 à 26 : cuisse, genou, tibia, pied             jambe gauche 27 à 30
 * </pre>
 * Les protections tiennent dans un second petit nombre : coiffe ou casque (2 bits), gilet (4 quarts de 2 bits), tête entière partie.
 */
public final class Morceaux {
    private Morceaux() {
    }

    public static final int NOMBRE = 31;
    public static final int COU = 8, POITRINE = 9, COTES = 11, VENTRE = 13, EPAULE = 15, BRAS = 16, AVANT_BRAS = 17, MAIN = 18,
            CUISSE = 23, GENOU = 24, TIBIA = 25, PIED = 26;
    /** À ajouter aux morceaux d'un bras ou d'une jambe pour le côté gauche. */
    public static final int GAUCHE = 4;
    public static final int INTACT = 0, CREUSE = 1, OS = 2, PARTI = 3;
    /** Le bit du bas de chaque morceau. */
    public static final long BAS = 0x1555555555555555L;
    public static final long TETE = 0xFFFFL;

    /** Protections : la coiffe (chapeau, capuche, cheveux, casque) : 0 neuve, 1 cabossée (casque qui a pris des balles), 3 tombée. */
    public static final int COIFFE_CABOSSEE = 1, COIFFE_PARTIE = 3;
    public static final int SANS_TETE = 1 << 10;

    private static final String[] NOMS = {"tete_haut_avant_d", "tete_haut_avant_g", "tete_bas_avant_d", "tete_bas_avant_g", "tete_haut_arriere_d",
            "tete_haut_arriere_g", "tete_bas_arriere_d", "tete_bas_arriere_g", "cou", "poitrine_d", "poitrine_g", "cotes_d", "cotes_g", "ventre_d",
            "ventre_g", "epaule_d", "bras_d", "avant_bras_d", "main_d", "epaule_g", "bras_g", "avant_bras_g", "main_g", "cuisse_d", "genou_d",
            "tibia_d", "pied_d", "cuisse_g", "genou_g", "tibia_g", "pied_g"};

    public static String nom(int m) {
        return NOMS[m];
    }

    /** Numéro d'un morceau par son nom, -1 s'il n'existe pas. */
    public static int parNom(String nom) {
        for (int i = 0; i < NOMS.length; i++) if (NOMS[i].equals(nom)) return i;
        return -1;
    }

    public static String[] noms() {
        return NOMS.clone();
    }

    public static int etat(long e, int m) {
        return (int) (e >>> (2 * m)) & 3;
    }

    public static long mettre(long e, int m, int v) {
        return (e & ~(3L << (2 * m))) | ((long) v << (2 * m));
    }

    /** Un bit (celui du bas) par morceau parti. */
    public static long partis(long e) {
        return e & (e >>> 1) & BAS;
    }

    /** Quart du gilet (0 poitrine droite, 1 poitrine gauche, 2 côtes droites, 3 côtes gauches) : bit « a pris des balles », bit « percé ». */
    public static int giletTouche(int quart) {
        return 4 << (2 * quart);
    }

    public static int giletPerce(int quart) {
        return 8 << (2 * quart);
    }

    /** Un morceau parti emporte ce qui pend dessous (sans coude, ni avant-bras ni main). */
    public static long effectif(long e) {
        for (int base = EPAULE; base <= CUISSE + GAUCHE; base += 4) {
            for (int m = base; m < base + 3; m++) {
                if (etat(e, m) == PARTI) e |= 3L << (2 * (m + 1));
            }
        }
        return e;
    }

    /** Ce qui se dessine de loin : à mi-distance (1) plus de « creusé » ; au loin (2) seulement les morceaux partis. */
    public static long deLoin(long e, int loin) {
        if (loin == 0) return e;
        long hi = (e >>> 1) & BAS, lo = e & BAS;
        if (loin == 1) return (hi << 1) | (lo & hi);
        long p = lo & hi;
        return p | (p << 1);
    }

    /** Vrai si la jambe (0 droite, 1 gauche) ne porte plus : cuisse, genou ou tibia parti. */
    public static boolean jambePartie(long e, int cote) {
        int b = CUISSE + GAUCHE * cote;
        return etat(e, b) == PARTI || etat(e, b + 1) == PARTI || etat(e, b + 2) == PARTI;
    }

    /** Vrai si la jambe est cassée : cuisse, genou ou tibia à l'os. */
    public static boolean jambeCassee(long e, int cote) {
        int b = CUISSE + GAUCHE * cote;
        return etat(e, b) == OS || etat(e, b + 1) == OS || etat(e, b + 2) == OS;
    }

    /** Vrai pour les quatre coins du haut de la tête, ceux qu'un casque couvre. */
    public static boolean hautDeTete(int m) {
        return m < COU && (m & 2) == 0;
    }

    /**
     * Les blessures reçues depuis l'arrivée du zombie : un morceau resté comme sur sa tenue (un tibia déjà à l'os, un bras déjà
     * arraché sur la maquette) compte comme intact. C'est ce nombre-là qui fait boiter ou frapper moins fort : deux zombies de la
     * même tenue partent à égalité avec les autres.
     */
    public static long acquis(long e, long depart) {
        long d = e ^ depart;
        long change = (d | (d >>> 1)) & BAS;
        return e & (change | (change << 1));
    }

    /** Vrai si la mâchoire est partie (les deux coins du bas, à l'avant). */
    public static boolean sansMachoire(long e) {
        return etat(e, 2) == PARTI && etat(e, 3) == PARTI;
    }

    /** Nombre de coins de la tête partis (0 à 8). */
    public static int coinsDeTetePartis(long e) {
        return Long.bitCount(partis(e) & TETE);
    }

    /** Vrai si le bras (0 droit, 1 gauche) ne frappe plus : épaule, bras ou avant-bras parti. */
    public static boolean brasParti(long e, int cote) {
        int b = EPAULE + GAUCHE * cote;
        return etat(e, b) == PARTI || etat(e, b + 1) == PARTI || etat(e, b + 2) == PARTI;
    }
}
