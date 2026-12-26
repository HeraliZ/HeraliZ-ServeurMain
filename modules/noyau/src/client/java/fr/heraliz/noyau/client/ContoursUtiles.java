package fr.heraliz.noyau.client;

/**
 * Contours d'entités de Minecraft (effet de lueur) : leur image n'est recopiée sur l'écran que si quelque chose y a été dessiné. Minecraft la recopie à
 * chaque image, vide ou non : un écran entier de points pour rien, chez tout le monde (24/12). Même image. Lu par {@code mixin/ContoursUtilesMixin} ; hors
 * du mixin pour que HeraliZ Capture puisse le couper et mesurer.
 */
public final class ContoursUtiles {
    /** Faux : recopiée à chaque image, comme Minecraft. */
    public static boolean actifs = true;

    private ContoursUtiles() {
    }
}
