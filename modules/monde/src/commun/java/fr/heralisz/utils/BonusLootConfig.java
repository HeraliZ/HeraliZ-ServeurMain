package fr.heralisz.utils;

import net.minecraftforge.common.ForgeConfigSpec;

/**
 * Réglages serveur de HeraliZ Utils (fichier {@code heralisz_utils-server.toml}, dans {@code serverconfig/} du monde) :
 * objet « Bonus de loot » (l'effet, objets plus rares et quantités, est appliqué par HeraliZ Loot à l'ouverture des
 * conteneurs) et, depuis le 02/11 (audit mods-2 §21), délai de {@code /suicide} (avant écrit dans le code), et bunkers
 * montrés ou non sur la carte du monde (24/12 : le serveur décide de ce qu'il envoie). Jamais envoyé aux joueurs : un réglage
 * d'affichage va dans {@code AffichageConfig} du noyau.
 */
public final class BonusLootConfig {
    public static final ForgeConfigSpec SPEC;
    public static final ForgeConfigSpec.IntValue POURCENT;
    public static final ForgeConfigSpec.IntValue MINUTES;
    public static final ForgeConfigSpec.IntValue SUICIDE_MINUTES;
    public static final ForgeConfigSpec.BooleanValue MONTRER_BUNKERS;

    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        b.comment("Objet « Bonus de loot » (boutique) : clic droit = bonus de loot de HeraliZ Loot pendant un temps réel.").push("bonus_loot");
        POURCENT = b.comment("Bonus (%) : chances d'objets plus rares et quantités (munitions, soins...) à l'ouverture des conteneurs.")
                .defineInRange("pourcent", 10, 1, 100);
        MINUTES = b.comment("Durée (minutes de temps réel : 11/11, choix du propriétaire, le temps passe aussi déconnecté, AFK, au spawn",
                        "ou hors de la carte ; fin = heure d'activation + durée). Un deuxième objet ajoute sa durée.",
                        "Les anciens réglages carte_seulement et afk_minutes (temps de jeu, 02/11) n'existent plus.")
                .defineInRange("minutes", 120, 1, 10080);
        b.pop();
        b.comment("/suicide : délai entre deux suicides d'un même joueur (temps réel ; le staff niveau 2 n'en a pas).").push("suicide");
        SUICIDE_MINUTES = b.comment("Minutes (0 : aucun délai).").defineInRange("delai_minutes", 5, 0, 1440);
        b.pop();
        b.comment("Carte du monde (touche M).").push("carte");
        MONTRER_BUNKERS = b.comment("Bunkers : false = cachés (24/12, choix du propriétaire), ni leur nom ni leur zone interdite ne sont envoyés aux joueurs ;",
                        "true = leur nom et la zone où l'on ne construit pas. Vu à la prochaine ouverture de la carte.")
                .define("montrer_bunkers", false);
        b.pop();
        SPEC = b.build();
    }

    private BonusLootConfig() {
    }

    public static int pourcent() {
        return SPEC.isLoaded() ? POURCENT.get() : 10;
    }

    public static int minutes() {
        return SPEC.isLoaded() ? MINUTES.get() : 120;
    }

    /** Bunkers nommés sur la carte du monde. */
    public static boolean montrerBunkers() {
        return SPEC.isLoaded() && MONTRER_BUNKERS.get();
    }

    /** Délai entre deux /suicide, en minutes. */
    public static int suicideMinutes() {
        return SPEC.isLoaded() ? SUICIDE_MINUTES.get() : 5;
    }
}
