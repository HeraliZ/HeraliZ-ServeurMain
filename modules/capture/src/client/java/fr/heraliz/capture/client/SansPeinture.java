package fr.heraliz.capture.client;

import net.minecraft.client.Minecraft;

/**
 * Étape « peindre » (26/12) : {@code {"peindre": false}} : plus aucun dessin n'est envoyé à la carte graphique, tout le reste du jeu travaille comme d'habitude. Sans carte
 * graphique, la peinture prend neuf dixièmes d'une image ; il ne reste ici que le travail du fil de rendu, celui qui limite les images par seconde d'un joueur bien équipé.
 * « mesurer », « profil_cpu » et « acoups » donnent alors ce temps-là. L'écran reste noir ou figé : à remettre avant une photo.
 */
public final class SansPeinture {
    private SansPeinture() {}

    private static boolean actif;

    /** Sans peinture, la limite d'images par seconde du profil graphique est levée aussi : c'est elle qu'on mesurerait. */
    static void regler(Minecraft mc, boolean sans) {
        actif = sans;
        mc.getWindow().setFramerateLimit(sans ? 260 : mc.options.framerateLimit().get());
    }

    public static boolean actif() {
        return actif;
    }
}
