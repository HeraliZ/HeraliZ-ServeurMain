package fr.heraliz.armory.client;

import net.minecraftforge.common.ForgeConfigSpec;

/** Reglages du joueur pour l'Armurerie (fichier {@code config/heraliz_armory-client.toml} de son jeu). */
public final class ConfigArmurerieClient {
    private ConfigArmurerieClient() {
    }

    public static final ForgeConfigSpec SPEC;
    /** Vue nocturne propre a chaque casque (24/12) ; faux : l'ancien filtre vert, le meme pour tous. */
    private static final ForgeConfigSpec.BooleanValue VUE_NOCTURNE;

    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        b.push("rendu");
        VUE_NOCTURNE = b.comment("Vue à travers les lunettes de vision nocturne propre à chaque casque.",
                        "false : l'ancien filtre vert, le même pour tous (en cas de souci d'affichage). Pris en compte tout de suite.")
                .define("vue_nocturne_par_casque", true);
        b.pop();
        SPEC = b.build();
    }

    /** Vrai si la config n'est pas encore lue (jamais d'exception pendant le dessin de l'ecran). */
    public static boolean vueParCasque() {
        try {
            return VUE_NOCTURNE.get();
        } catch (RuntimeException e) {
            return true;
        }
    }
}
