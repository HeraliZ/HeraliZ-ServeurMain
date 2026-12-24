package fr.heraliz.noyau.client;

/**
 * Lumière de bloc coupée près du joueur, sans changer la lumière du monde (audit des images par seconde du 19/11, point 2).
 * <p>
 * Un bloc qui fait varier sa propre lumière (réglette qui grésille du casino) fait refaire l'éclairage et reconstruire les
 * morceaux de carte autour, chez chaque joueur proche, à chaque saute. À la place, il garde une lumière fixe et demande
 * ici, à chaque tick, quelle part de la lumière de bloc retirer autour du joueur (0 : rien, 1 : toute) ; la teinte de la
 * lumière de HeraliZ Utils ({@code fr.heraliz.decors.client.AlarmeRouge}, la seule à retoucher la lightmap) l'applique,
 * comme la seconde noire de ses lampes. Aucun coût sans demande.
 */
public final class Eclairage {
    private Eclairage() {}

    private static float demande;
    /** Réglettes allumées autour du joueur à ce tick : leur poids en tout, et la part de ce poids coupée à cet instant. */
    private static float lampes, coupees;

    /** Pendant le tick du client : la plus forte demande du tick l'emporte. */
    public static void demander(float part) {
        if (part > demande) demande = Math.min(1.0F, part);
    }

    /**
     * Pendant le tick du client : une réglette allumée près du joueur, de poids {@code poids} (1 tout près, 0 au loin), coupée pour {@code part} (0 :
     * elle éclaire). La lumière retirée est la part des réglettes coupées, pas la pire d'entre elles : dans un bâtiment qui en a dix, une qui saute ne
     * laisse plus tout le monde dans le noir (24/12, poste de police de Bellerive : noir plus de la moitié du temps).
     */
    public static void lampe(float poids, float part) {
        lampes += poids;
        coupees += poids * part;
    }

    /** Fin du tick du client : la demande du tick, remise à zéro pour le suivant. */
    public static float lire() {
        float d = Math.max(demande, coupees / Math.max(1.0F, lampes));
        demande = lampes = coupees = 0.0F;
        return d;
    }
}
