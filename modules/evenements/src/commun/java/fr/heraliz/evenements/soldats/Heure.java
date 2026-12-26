package fr.heraliz.evenements.soldats;

import net.minecraft.world.level.Level;

/**
 * L'heure qui place ce qui bouge (véhicules, tireurs portés), en ticks du jeu. Chez le joueur elle est lissée (26/12) : le jeu se
 * recale sur l'heure du serveur toutes les secondes, et un véhicule à 7 blocs par seconde sautait d'un tiers de bloc à chaque
 * recalage. Avancée une fois par tick par la partie client ; sans convoi, personne ne la lit.
 */
public final class Heure {
    private Heure() {
    }

    private static double horloge = Double.NaN, avant = Double.NaN, debit = 1;

    /** Au début de chaque tick du joueur, seulement quand quelque chose en a besoin. */
    public static void avancer(long jeu) {
        double e = jeu - horloge;
        if (Double.isNaN(horloge) || Math.abs(e) > 30) {
            horloge = avant = jeu;
            debit = 1;
            return;
        }
        avant = horloge;
        debit = Math.max(0.6, Math.min(1.4, debit + 0.002 * e));
        horloge += Math.max(0.3, Math.min(1.7, debit + 0.06 * e));
    }

    public static void oublier() {
        horloge = avant = Double.NaN;
    }

    /** Heure du tick en cours. */
    public static double de(Level l) {
        return !l.isClientSide || Double.isNaN(horloge) ? l.getGameTime() : horloge;
    }

    /** Heure du tick d'avant : ce que l'image montre va de l'une à l'autre. */
    public static double avant(Level l) {
        return !l.isClientSide || Double.isNaN(avant) ? l.getGameTime() - 1 : avant;
    }

    /** Heure de l'image. */
    public static double image(Level l, float partiel) {
        double a = avant(l);
        return a + (de(l) - a) * partiel;
    }
}
