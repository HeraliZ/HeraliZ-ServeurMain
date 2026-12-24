package fr.heraliz.noyau.client.leger;

import net.minecraftforge.common.ForgeConfigSpec;

/** Réglages du joueur pour les versions légères ({@code config/heraliz_noyau-client.toml}) ; relus à chaud, sans relancer le jeu. */
public final class ReglagesLegers {
    private ReglagesLegers() {}

    public static final ForgeConfigSpec SPEC;
    private static final ForgeConfigSpec.BooleanValue ACTIF;
    private static final ForgeConfigSpec.IntValue DECOR_LOIN, DECOR_PETITS, ARBRES_LOIN, ARBRES_HORIZON, PLANTES_LOIN, PLANTES_FIN, SOL_LOIN;

    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        b.comment("Versions légères des objets et des arbres vus de loin : même allure, dix fois moins de dessin. Distances en blocs.").push("versions_legeres");
        ACTIF = b.comment("false : tout est dessiné en entier à toute distance (moins d'images par seconde).").define("actif", true);
        // quarante : une photo a vingt points par bloc, un écran de 1080 lignes n'en montre pas plus à cette distance (l'échange change 32 points d'écran pour un
        // meuble moyen, 141 à vingt-quatre). Les meubles cachés passent en photo bien avant (Regard) : mesuré en jeu au carrefour garni, 16 000 faces, comme à
        // vingt-quatre, au lieu de 79 000 sans versions légères
        DECOR_LOIN = b.comment("Meubles, conteneurs de loot et objets de décor : version légère au-delà de cette distance, ou plus près s'ils sont cachés.").defineInRange("decor_loin", 40, 12, 128);
        DECOR_PETITS = b.comment("Petits objets sous un toit, trop petits pour cacher un joueur (lampes, tabourets, valises) : plus dessinés au-delà. 0 : toujours dessinés.").defineInRange("decor_petits", 64, 0, 256);
        ARBRES_LOIN = b.comment("Arbres, véhicules et tout modèle livré avec sa version de loin : elle le remplace au-delà de cette distance.").defineInRange("arbres_loin", 32, 16, 192);
        ARBRES_HORIZON = b.comment("Arbres : version d'horizon au-delà de cette distance. 0 : jamais.").defineInRange("arbres_horizon", 72, 0, 256);
        PLANTES_LOIN = b.comment("Herbes, fleurs et plantes d'eau : une sur deux au-delà de cette distance.").defineInRange("plantes_loin", 32, 16, 256);
        PLANTES_FIN = b.comment("Herbes, fleurs et plantes d'eau : plus dessinées au-delà. 0 : jamais retirées.").defineInRange("plantes_fin", 56, 0, 256);
        SOL_LOIN = b.comment("Terrain naturel (herbe, sable, neige) : pentes lisses au lieu de petites marches au-delà de cette distance. 0 : jamais.").defineInRange("sol_loin", 56, 0, 256);
        b.pop();
        SPEC = b.build();
    }

    /** Valeur du réglage, celle d'origine si le fichier n'est pas encore lu (jamais d'exception dans le dessin de la carte). */
    private static int lire(ForgeConfigSpec.IntValue v) {
        return SPEC.isLoaded() ? v.get() : v.getDefault();
    }

    static boolean actif() {
        return !SPEC.isLoaded() || ACTIF.get();
    }

    static void actif(boolean v) {
        if (SPEC.isLoaded()) {
            ACTIF.set(v);
            ACTIF.save();
        }
    }

    static int decorLoin() {
        return lire(DECOR_LOIN);
    }

    static int decorPetits() {
        return lire(DECOR_PETITS);
    }

    static int arbresLoin() {
        return lire(ARBRES_LOIN);
    }

    static int arbresHorizon() {
        return lire(ARBRES_HORIZON);
    }

    static int plantesLoin() {
        return lire(PLANTES_LOIN);
    }

    static int plantesFin() {
        return lire(PLANTES_FIN);
    }

    static int solLoin() {
        return lire(SOL_LOIN);
    }
}
