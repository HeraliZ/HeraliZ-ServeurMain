package fr.heralisz.utils.zombies.animaux;

/**
 * Les morceaux d'un animal zombie qui s'abîment sous les balles (28/12) : la tête et les quatre pattes, deux bits chacun dans un seul petit
 * nombre, envoyé aux joueurs seulement quand il change. Mêmes numéros et mêmes états que modules/monde/outils/zombies_28dec/animaux.py, qui
 * écrit les faces de chaque état : les deux se changent ensemble.
 * <pre>
 * tête 0 : intacte, crâne à nu, partie (il tombe)
 * pattes 1 à 4 (avant droite, avant gauche, arrière droite, arrière gauche) : en poil, à l'os (il boite), partie (il se traîne)
 * corps 5 : le tronc et le cou, touchés par une balle mais jamais changés (des dégâts seulement)
 * </pre>
 */
public final class MorceauxAnimal {
    private MorceauxAnimal() {
    }

    public static final int TETE = 0, PATTE = 1, PATTES = 4, CORPS = 5;
    /** Morceaux qui ont un état. */
    public static final int NOMBRE = 5;
    public static final int INTACT = 0, OS = 2, PARTI = 3;
    private static final String[] NOMS = {"tete", "patte_avant_d", "patte_avant_g", "patte_arriere_d", "patte_arriere_g"};

    public static int etat(int corps, int morceau) {
        return corps >>> (2 * morceau) & 3;
    }

    public static int mettre(int corps, int morceau, int etat) {
        return corps & ~(3 << (2 * morceau)) | etat << (2 * morceau);
    }

    public static boolean sansTete(int corps) {
        return etat(corps, TETE) == PARTI;
    }

    /** Pattes parties. */
    public static int parties(int corps) {
        int n = 0;
        for (int i = 0; i < PATTES; i++) if (etat(corps, PATTE + i) == PARTI) n++;
        return n;
    }

    /** Pattes abîmées depuis son arrivée (à l'os alors qu'elles ne l'étaient pas, ou parties) : celles qui le ralentissent. */
    public static int cassees(int corps, int depart) {
        int n = 0;
        for (int i = 0; i < PATTES; i++) {
            int e = etat(corps, PATTE + i);
            if (e == PARTI || e == OS && etat(depart, PATTE + i) != OS) n++;
        }
        return n;
    }

    public static String[] noms() {
        return NOMS.clone();
    }

    /** Numéro d'un morceau d'après son nom, -1 s'il n'existe pas. */
    public static int parNom(String nom) {
        for (int i = 0; i < NOMS.length; i++) if (NOMS[i].equals(nom)) return i;
        return -1;
    }
}
