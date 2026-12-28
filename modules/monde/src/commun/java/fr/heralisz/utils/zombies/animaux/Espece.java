package fr.heralisz.utils.zombies.animaux;

import javax.annotation.Nullable;
import java.util.Locale;

/**
 * Les neuf animaux sauvages zombies (28/12, planche gardée par le propriétaire : maquettes/zombies_28dec/planches/animaux_zombies.jpg).
 * L'ordre ne change jamais (mêmes noms que modules/monde/outils/zombies_28dec/fabriquer_animaux.py) : on ajoute à la fin.
 */
public enum Espece {
    CHEVRE("Chèvre zombie"), BOUC("Bouc zombie"), MOUTON("Mouton zombie"), GAZELLE("Gazelle zombie"), CERF("Cerf zombie"), CHIEN("Chien zombie"),
    LOUP("Loup zombie"), SANGLIER("Sanglier zombie"), VACHE("Vache zombie");

    /** values() recopie le tableau à chaque appel ; de() est lu à chaque image pour chaque animal dessiné. */
    private static final Espece[] TOUTES = values();
    /** Nom en minuscules : fin de la clé de texte {@code entity.heralisz_utils.animal_zombie.<cle>}. */
    public final String cle;
    /** Nom français, donné en secours avec la clé de texte. */
    public final String nomFr;

    Espece(String nomFr) {
        this.cle = name().toLowerCase(Locale.ROOT);
        this.nomFr = nomFr;
    }

    public static Espece de(int i) {
        return TOUTES[Math.floorMod(i, TOUTES.length)];
    }

    public static int nombre() {
        return TOUTES.length;
    }

    @Nullable
    public static Espece parNom(String nom) {
        String n = nom.toUpperCase(Locale.ROOT);
        for (Espece e : TOUTES) if (e.name().equals(n)) return e;
        return null;
    }
}
