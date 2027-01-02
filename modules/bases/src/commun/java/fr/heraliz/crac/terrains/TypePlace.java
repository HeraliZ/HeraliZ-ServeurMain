package fr.heraliz.crac.terrains;

import org.jetbrains.annotations.Nullable;

/** Ce qu'une place d'un bâtiment accepte ({@code places[].type} de {@code data/crac/terrains/<nom>.json}). */
public enum TypePlace {
    RANGEMENT, ETAGERE, ETABLI, FOUR, VEHICULE, TROUSSE, COEUR;

    public final String id = this.name().toLowerCase(java.util.Locale.ROOT);

    /** Un meuble en vente va à cette place (le cœur se pose à la main ; le four est livré avec la fonderie ; la place de véhicule reste vide). */
    public boolean meublable() {
        return this == RANGEMENT || this == ETAGERE || this == ETABLI || this == TROUSSE;
    }

    /** {@code table} : ancien nom de l'établi dans les maquettes. */
    @Nullable
    public static TypePlace de(String id) {
        if ("table".equals(id)) {
            return ETABLI;
        }
        for (TypePlace t : values()) {
            if (t.id.equals(id)) {
                return t;
            }
        }
        return null;
    }
}
