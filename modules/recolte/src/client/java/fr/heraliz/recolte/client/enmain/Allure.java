package fr.heraliz.recolte.client.enmain;

/**
 * Comment le joueur bouge, adouci d'un tick à l'autre : course, accroupi, chute. Avancée une fois par tick quand un outil est en
 * main, lue à chaque image par une moyenne des deux derniers ticks. Calcul seul, sans le jeu.
 */
final class Allure {
    private float course, course0, accroupi, accroupi0, chute, chute0;

    /** Un tick : court (et rien d'autre en cours), accroupi, vitesse verticale (blocs par tick, 0 au sol). */
    void avancer(boolean court, boolean bas, float vitesseY) {
        course0 = course;
        accroupi0 = accroupi;
        chute0 = chute;
        course = vers(course, court ? 1.0F : 0.0F, court ? 0.26F : 0.34F);
        accroupi = vers(accroupi, bas ? 1.0F : 0.0F, 0.35F);
        chute = vers(chute, vitesseY, 0.40F);
    }

    private static float vers(float v, float but, float part) {
        v += (but - v) * part;
        return Math.abs(but - v) < 0.002F ? but : v;
    }

    void arreter() {
        course = course0 = accroupi = accroupi0 = chute = chute0 = 0.0F;
    }

    void lire(Attitude a, float partiel) {
        a.course = course0 + (course - course0) * partiel;
        a.accroupi = accroupi0 + (accroupi - accroupi0) * partiel;
        a.chute = chute0 + (chute - chute0) * partiel;
    }
}
