package fr.heraliz.crac.terrains;

import java.util.Locale;
import org.jetbrains.annotations.Nullable;

/**
 * Tout ce qui s'achète pour un terrain de clan : un seul prix, payé en une fois par la banque du clan (hérals), et la maison
 * qu'il faut avoir. Les vrais montants sont ceux de {@code config/crac/terrains_prix.json} (côté serveur) ; le joueur les
 * reçoit avec l'état de son terrain. L'ordre ne sert qu'au réseau : ajouter à la fin.
 */
public enum Article {
    /** Le premier terrain et sa maison. */
    MAISON_1(Genre.MAISON, 1, 7_500, 0), MAISON_2(Genre.MAISON, 2, 90_000, 1), MAISON_3(Genre.MAISON, 3, 250_000, 2),
    CONTOUR_BOIS(Genre.CONTOUR, 1, 30, 1), CONTOUR_GRILLAGE(Genre.CONTOUR, 2, 2_000, 1), CONTOUR_TOLE(Genre.CONTOUR, 3, 7_500, 2),
    CONTOUR_BETON(Genre.CONTOUR, 4, 35_000, 3),
    GARAGE(Genre.DEPENDANCE, 1, 1_750, 1), ENTREPOT(Genre.DEPENDANCE, 2, 11_500, 1), ATELIER(Genre.DEPENDANCE, 3, 10_000, 1),
    FONDERIE(Genre.DEPENDANCE, 4, 13_500, 1),
    RANGEMENT_PETIT(1, 300, TypePlace.RANGEMENT, 54, false, false), RANGEMENT_MOYEN(2, 1_800, TypePlace.RANGEMENT, 108, false, false),
    RANGEMENT_GRAND(3, 2_800, TypePlace.RANGEMENT, 162, false, false),
    COFFRE_FORT_PETIT(1, 2_200, TypePlace.RANGEMENT, 54, false, true), COFFRE_FORT_MOYEN(2, 4_500, TypePlace.RANGEMENT, 108, false, true),
    COFFRE_FORT_GRAND(3, 8_000, TypePlace.RANGEMENT, 162, false, true),
    ETAGERE_PETITE(1, 300, TypePlace.ETAGERE, 6, true, false), ETAGERE_MOYENNE(2, 1_600, TypePlace.ETAGERE, 9, true, false),
    ETAGERE_GRANDE(3, 2_800, TypePlace.ETAGERE, 12, true, false),
    ARMOIRE_SECURISEE_PETITE(1, 2_000, TypePlace.ETAGERE, 6, true, true), ARMOIRE_SECURISEE_MOYENNE(2, 4_500, TypePlace.ETAGERE, 9, true, true),
    ARMOIRE_SECURISEE_GRANDE(3, 8_000, TypePlace.ETAGERE, 12, true, true),
    ETABLI(1, 1_000, TypePlace.ETABLI, 0, false, false), TROUSSE(1, 1_000, TypePlace.TROUSSE, 0, false, false),
    /**
     * Fusibles : de vrais objets, trouvés sur la carte ; seul le petit est en vente. Une défense de {@code niveau} chacun, dans
     * n'importe quel boîtier. Un prix de -1 : pas en vente.
     */
    FUSIBLE_PETIT(Genre.FUSIBLE, 1, 1_000, 0), FUSIBLE_MOYEN(Genre.FUSIBLE, 3, -1, 0), FUSIBLE_GROS(Genre.FUSIBLE, 5, -1, 0),
    FUSIBLE_RARE(Genre.FUSIBLE, 20, -1, 0),
    /** Une par bâtiment : sirène, prévient aussi le chef, prévient tout le clan. */
    ALARME_1(Genre.ALARME, 1, 2_250, 1), ALARME_2(Genre.ALARME, 2, 4_250, 1), ALARME_3(Genre.ALARME, 3, 12_500, 1),
    /** Objet de raid {@code crac:passe_partout} : son prix est réglé ici, aucun écran de terrain ne le vend. */
    PASSE_PARTOUT(Genre.RAID, 1, 2_750, 1);

    public enum Genre { MAISON, CONTOUR, DEPENDANCE, MEUBLE, FUSIBLE, ALARME, RAID }

    public final Genre genre;
    /** Rang dans sa famille ; pour un fusible, ce qu'il ajoute à la défense. */
    public final int niveau;
    public final long prix;
    /** Maison qu'il faut au clan (0 : aucune). */
    public final int maison;
    /** Meubles seulement : place, cases, gros objets seulement, fermé à clé. */
    @Nullable
    public final TypePlace place;
    public final int cases;
    public final boolean gros, cle;
    public final String id = this.name().toLowerCase(Locale.ROOT);

    Article(Genre genre, int niveau, long prix, int maison) {
        this(genre, niveau, prix, maison, null, 0, false, false);
    }

    /** Meuble : toutes les tailles dès la maison 1. */
    Article(int niveau, long prix, TypePlace place, int cases, boolean gros, boolean cle) {
        this(Genre.MEUBLE, niveau, prix, 1, place, cases, gros, cle);
    }

    Article(Genre genre, int niveau, long prix, int maison, @Nullable TypePlace place, int cases, boolean gros, boolean cle) {
        this.genre = genre;
        this.niveau = niveau;
        this.prix = prix;
        this.maison = maison;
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

    /** Ce meuble peut-il prendre la place de l'autre, contenu gardé ? Plus grand, ou à clé à taille égale. */
    public boolean remplace(Article la) {
        return la.stockage() && this != la && (this.cases > la.cases || this.cases == la.cases && this.cle && !la.cle);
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
