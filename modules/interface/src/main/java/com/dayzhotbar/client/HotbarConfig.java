package com.dayzhotbar.client;

import net.minecraftforge.common.ForgeConfigSpec;

/** Client configuration, in config/dayzhotbar-client.toml. */
public final class HotbarConfig {
    public static final ForgeConfigSpec SPEC;
    public static final ForgeConfigSpec.BooleanValue ENABLED;
    public static final ForgeConfigSpec.BooleanValue NUMBERS;
    public static final ForgeConfigSpec.BooleanValue GAUGES;

    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        b.push("hotbar");
        ENABLED = b.comment("Barre d'objets de HeraliZ (false : celle de Minecraft).")
                .define("enabled", true);
        NUMBERS = b.comment("Affiche le numero de chaque case dans son coin.")
                .define("slotNumbers", true);
        GAUGES = b.comment("Vie, nourriture, armure et air de HeraliZ, avec leur nombre (false : ceux de Minecraft).")
                .define("gauges", true);
        b.pop();
        SPEC = b.build();
    }

    private HotbarConfig() {
    }
}
