package fr.heraliz.crac.terrains;

import java.util.Locale;
import org.jetbrains.annotations.Nullable;

/**
 * Tout ce qui s'achète pour un terrain de clan, avec ses montants par défaut (hérals) : le déblocage se paie une fois par
 * clan et par saison, l'achat à chaque fois. Les vrais montants sont ceux de {@code config/crac/terrains_prix.json} (côté
 * serveur) ; le joueur les reçoit avec l'état de son terrain. L'ordre ne sert qu'au réseau : ajouter à la fin.
 */
public enum Article {
    TITRE_1(Genre.TITRE, 1, 2_500, 5_000, 0), TITRE_2(Genre.TITRE, 2, 10_000, 40_000, 1), TITRE_3(Genre.TITRE, 3, 50_000, 100_000, 2),
    MAISON_1(Genre.MAISON, 1, 0, 0, 1), MAISON_2(Genre.MAISON, 2, 10_000, 30_000, 2), MAISON_3(Genre.MAISON, 3, 25_000, 75_000, 3),
    CONTOUR_BOIS(Genre.CONTOUR, 1, 0, 30, 1), CONTOUR_GRILLAGE(Genre.CONTOUR, 2, 1_250, 750, 1),
    CONTOUR_TOLE(Genre.CONTOUR, 3, 5_000, 2_500, 2), CONTOUR_BETON(Genre.CONTOUR, 4, 10_000, 25_000, 3),
    GARAGE(Genre.DEPENDANCE, 1, 500, 1_250, 1), ENTREPOT(Genre.DEPENDANCE, 2, 6_500, 5_000, 1),
    ATELIER(Genre.DEPENDANCE, 3, 6_250, 3_750, 1), FONDERIE(Genre.DEPENDANCE, 4, 8_000, 5_500, 1),
    RANGEMENT_PETIT(1, 750, 200, TypePlace.RANGEMENT, 54, false, false),
    RANGEMENT_MOYEN(2, 1_500, 1_450, TypePlace.RANGEMENT, 108, false, false),
    RANGEMENT_GRAND(3, 2_500, 2_250, TypePlace.RANGEMENT, 162, false, false),
    COFFRE_FORT_PETIT(1, 2_500, 1_600, TypePlace.RANGEMENT, 54, false, true),
    COFFRE_FORT_MOYEN(2, 5_000, 3_400, TypePlace.RANGEMENT, 108, false, true),
    COFFRE_FORT_GRAND(3, 7_500, 6_350, TypePlace.RANGEMENT, 162, false, true),
    ETAGERE_PETITE(1, 600, 175, TypePlace.ETAGERE, 6, true, false),
    ETAGERE_MOYENNE(2, 1_250, 1_325, TypePlace.ETAGERE, 9, true, false),
    ETAGERE_GRANDE(3, 2_250, 2_325, TypePlace.ETAGERE, 12, true, false),
    ARMOIRE_SECURISEE_PETITE(1, 2_000, 1_500, TypePlace.ETAGERE, 6, true, true),
    ARMOIRE_SECURISEE_MOYENNE(2, 4_500, 3_500, TypePlace.ETAGERE, 9, true, true),
    ARMOIRE_SECURISEE_GRANDE(3, 6_500, 6_600, TypePlace.ETAGERE, 12, true, true),
    ETABLI(1, 250, 750, TypePlace.ETABLI, 0, false, false),
    TROUSSE(1, 250, 750, TypePlace.TROUSSE, 0, false, false),
    /**
     * Fusibles : de vrais objets, trouvés sur la carte, sans déblocage ni titre ; seul le petit est en vente. Une défense de
     * {@code niveau} chacun, dans n'importe quel boîtier. Un achat de -1 : pas en vente.
     */
    FUSIBLE_PETIT(Genre.FUSIBLE, 1, 0, 1_000, 0), FUSIBLE_MOYEN(Genre.FUSIBLE, 3, 0, -1, 0), FUSIBLE_GROS(Genre.FUSIBLE, 5, 0, -1, 0),
    FUSIBLE_RARE(Genre.FUSIBLE, 20, 0, -1, 0),
    ALARME_1(Genre.ALARME, 1, 750, 1_500, 1), ALARME_2(Genre.ALARME, 2, 1_250, 3_000, 1), ALARME_3(Genre.ALARME, 3, 2_500, 10_000, 1),
    /** Objet de raid (lot 2) : son prix est réglé ici, il ne s'achète pas encore. */
    PASSE_PARTOUT(Genre.RAID, 1, 2_500, 2_750, 1);

    public enum Genre { TITRE, MAISON, CONTOUR, DEPENDANCE, MEUBLE, FUSIBLE, ALARME, RAID }

    public final Genre genre;
    /** Rang dans sa famille ; pour un fusible, ce qu'il ajoute à la défense. */
    public final int niveau;
    public final long deblocage, achat;
    /** Titre de terrain qu'il faut au clan. */
    public final int titre;
    /** Meubles seulement : place, cases, gros objets seulement, fermé à clé. */
    @Nullable
    public final TypePlace place;
    public final int cases;
    public final boolean gros, cle;
    public final String id = this.name().toLowerCase(Locale.ROOT);

    Article(Genre genre, int niveau, long deblocage, long achat, int titre) {
        this(genre, niveau, deblocage, achat, titre, null, 0, false, false);
    }

    /** Meuble : la taille moyenne demande le titre 2, la grande le titre 3. */
    Article(int niveau, long deblocage, long achat, TypePlace place, int cases, boolean gros, boolean cle) {
        this(Genre.MEUBLE, niveau, deblocage, achat, niveau, place, cases, gros, cle);
    }

    Article(Genre genre, int niveau, long deblocage, long achat, int titre, @Nullable TypePlace place, int cases, boolean gros, boolean cle) {
        this.genre = genre;
        this.niveau = niveau;
        this.deblocage = deblocage;
        this.achat = achat;
        this.titre = titre;
        this.place = place;
        this.cases = cases;
        this.gros = gros;
        this.cle = cle;
    }

    private static final Article[] TOUS = values();

    public static Article[] tous() {
        return TOUS;
    }

    @Nullable
    public static Article de(String id) {
        for (Article a : TOUS) {
            if (a.id.equals(id)) {
                return a;
            }
        }
        return null;
    }

    @Nullable
    public static Article de(Genre genre, int niveau) {
        for (Article a : TOUS) {
            if (a.genre == genre && a.niveau == niveau) {
                return a;
            }
        }
        return null;
    }

    public boolean stockage() {
        return this.cases > 0;
    }

    /** Colonnes et lignes montrées d'un coup (au plus 54 cases : le reste par pages). */
    public int colonnes() {
        return this.gros ? 3 : 9;
    }

    public int lignes() {
        return Math.min(6, this.cases / this.colonnes());
    }

    /** Nom du bâtiment (fichiers de {@code data/crac}) d'une maison, d'un contour ou d'une dépendance. */
    public String batiment() {
        return this.id;
    }

    /** Clé de traduction du nom. */
    public String cle() {
        return "crac.terrain.article." + this.id;
    }
}
