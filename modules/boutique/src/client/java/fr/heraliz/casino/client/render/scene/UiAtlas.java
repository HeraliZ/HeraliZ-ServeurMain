package fr.heraliz.casino.client.render.scene;

/**
 * Styles des boutons du casino (ecrans des machines et tablette du directeur). Le nom vient de l'ancien atlas d'images de
 * l'interface, remplace le 24/12 par des formes tracees (screen/ui/Pinceau).
 */
public final class UiAtlas {
    private UiAtlas() {
    }

    /** GOLD : l'action du moment ; GREEN, RED, BLUE, PURPLE : choix de jeu ; DARK, GREY : en contour. */
    public static final int GOLD = 0, GREEN = 1, RED = 2, BLUE = 3, DARK = 4, PURPLE = 5, GREY = 6;
}
