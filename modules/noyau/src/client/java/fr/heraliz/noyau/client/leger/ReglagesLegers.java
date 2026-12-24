package fr.heraliz.noyau.client.leger;

import net.minecraftforge.common.ForgeConfigSpec;

/** Réglages du joueur pour les versions légères ({@code config/heraliz_noyau-client.toml}) ; relus à chaud, sans relancer le jeu. */
public final class ReglagesLegers {
    private ReglagesLegers() {}

    public static final ForgeConfigSpec SPEC;
    private static final ForgeConfigSpec.BooleanValue ACTIF;
    private static final ForgeConfigSpec.IntValue DECOR_LOIN, DECOR_PETITS, ARBRES_LOIN, ARBRES_HORIZON;

    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        b.comment("Versions légères des objets et des arbres vus de loin : même allure, dix fois moins de dessin. Distances en blocs.").push("versions_legeres");
        ACTIF = b.comment("false : tout est dessiné en entier à toute distance (moins d'images par seconde).").define("actif", true);
        DECOR_LOIN = b.comment("Meubles et objets de décor : version légère au-delà de cette distance.").defineInRange("decor_loin", 24, 12, 128);
        DECOR_PETITS = b.comment("Petits objets de décor (chaises, cartons, lampes) : plus dessinés au-delà. 0 : toujours dessinés.").defineInRange("decor_petits", 64, 0, 256);
        ARBRES_LOIN = b.comment("Arbres : version de loin au-delà de cette distance.").defineInRange("arbres_loin", 44, 24, 192);
        ARBRES_HORIZON = b.comment("Arbres : version d'horizon au-delà de cette distance. 0 : jamais.").defineInRange("arbres_horizon", 96, 0, 256);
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
}
