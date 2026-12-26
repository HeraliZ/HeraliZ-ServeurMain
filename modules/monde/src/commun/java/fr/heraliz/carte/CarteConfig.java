package fr.heraliz.carte;

import net.minecraftforge.common.ForgeConfigSpec;

/**
 * Réglages de la carte propres à chaque joueur (config/heraliz_carte-client.toml) : les calques affichés, retenus d'une partie à l'autre. Écrits à la fermeture de la carte.
 */
public final class CarteConfig {
    private CarteConfig() {
    }

    public static final ForgeConfigSpec CLIENT_SPEC;
    public static final ForgeConfigSpec.BooleanValue CONSTRUCTION, TERRITOIRES, EXTRACTIONS, RECYCLEURS, GARES, LIEUX, CLAN, GRILLE;
    /** Panneau de gauche ouvert (false : replié en une rangée de cases). */
    public static final ForgeConfigSpec.BooleanValue PANNEAU;

    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        b.comment("HeraliZ Carte : calques (changés depuis l'écran de la carte)").push("carte");
        CONSTRUCTION = b.comment("Où l'on ne construit pas").define("construction", true);
        TERRITOIRES = b.comment("Territoires des clans").define("territoires", true);
        EXTRACTIONS = b.comment("Zones d'extraction, ouvertes et fermées").define("extractions", true);
        RECYCLEURS = b.comment("Recycleurs").define("recycleurs", true);
        GARES = b.comment("Gares du train").define("gares", true);
        LIEUX = b.comment("Villes, villages et points d'intérêt").define("lieux", true);
        CLAN = b.comment("Membres et pings de son clan").define("clan", true);
        GRILLE = b.comment("Grille de 500 m").define("grille", false);
        PANNEAU = b.comment("Panneau de gauche ouvert (false : replié)").define("panneau_ouvert", true);
        b.pop();
        CLIENT_SPEC = b.build();
    }
}
