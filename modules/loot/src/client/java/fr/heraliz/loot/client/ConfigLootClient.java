package fr.heraliz.loot.client;

import net.minecraftforge.common.ForgeConfigSpec;

/**
 * Réglages du joueur pour HeraliZ Loot (fichier {@code config/heraliz_loot-client.toml} de son jeu).
 */
public final class ConfigLootClient {
    private ConfigLootClient() {
    }

    public static final ForgeConfigSpec SPEC;
    /** Conteneurs T1-T6 allégés (faces cachées retirées, maillage simplifié : environ un cinquième de faces en moins). */
    public static final ForgeConfigSpec.BooleanValue ALLEGES;
    /** Distance (blocs) à partir de laquelle un conteneur prend sa version « de loin » ; 0 : jamais (24/12). */
    public static final ForgeConfigSpec.IntValue LOIN;

    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        b.push("rendu");
        ALLEGES = b.comment("Conteneurs de loot allégés (faces cachées retirées, maillage simplifié) : plus d'images par seconde.",
                        "false : modèles complets (en cas de souci d'affichage). Pris en compte au rechargement des ressources (F3 + T).")
                .define("conteneurs_alleges", true);
        LOIN = b.comment("Distance en blocs au-delà de laquelle les conteneurs de loot sont dessinés avec trois fois moins de faces",
                        "(moitié plus loin en graphismes « Détaillés »). 0 : jamais. Sans effet si conteneurs_alleges vaut false.")
                .defineInRange("conteneurs_loin", 40, 0, 256);
        b.pop();
        SPEC = b.build();
    }

    /** Valeur du réglage, vrai si la config n'est pas encore lue (jamais d'exception dans le rendu du terrain). */
    public static boolean alleges() {
        try {
            return ALLEGES.get();
        } catch (RuntimeException e) {
            return true;
        }
    }

    /** Distance de la version « de loin », 0 : jamais (config pas encore lue : la valeur d'origine). */
    public static int loin() {
        try {
            return ALLEGES.get() ? LOIN.get() : 0;
        } catch (RuntimeException e) {
            return 40;
        }
    }
}
