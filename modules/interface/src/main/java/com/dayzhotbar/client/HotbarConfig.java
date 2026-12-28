package com.dayzhotbar.client;

import net.minecraftforge.common.ForgeConfigSpec;

/**
 * Réglages du joueur, dans config/dayzhotbar-client.toml, relus dès que le fichier est enregistré. Barre d'objets : celle d'avant le 24/12, remise le 28/12
 * (demande du propriétaire). Vie et nourriture : deux capsules (CAPSULES), ou les cœurs et boîtes de conserve du 24/12 (COEURS).
 */
public final class HotbarConfig {
    public static final ForgeConfigSpec SPEC;
    public static final ForgeConfigSpec.BooleanValue ENABLED;
    public static final ForgeConfigSpec.IntValue SKEW;
    public static final ForgeConfigSpec.IntValue SPACING;
    public static final ForgeConfigSpec.ConfigValue<String> FRAME_COLOR;
    public static final ForgeConfigSpec.BooleanValue BLOOD;
    public static final ForgeConfigSpec.ConfigValue<String> BLOOD_COLOR;
    public static final ForgeConfigSpec.BooleanValue NUMBERS;
    public static final ForgeConfigSpec.BooleanValue DIM_WHEN_IDLE;
    public static final ForgeConfigSpec.BooleanValue GAUGES;
    public static final ForgeConfigSpec.EnumValue<Style> GAUGE_STYLE;

    /** Dessin de la vie et de la nourriture. */
    public enum Style { CAPSULES, COEURS }

    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        b.push("hotbar");
        ENABLED = b.comment("Barre d'objets de HeraliZ (false : celle de Minecraft).")
                .define("enabled", true);
        SKEW = b.comment("Inclinaison des cases et des barres, en degres (0 = droites).")
                .defineInRange("skew", 12, 0, 25);
        SPACING = b.comment("Espace entre deux cases, en pixels de l'interface.")
                .defineInRange("spacing", 2, 0, 12);
        FRAME_COLOR = b.comment("Couleur du trait de craie des cases (#RRGGBB) ; la case selectionnee reste blanche.")
                .define("frameColor", "#4A4844", HotbarConfig::isColor);
        BLOOD = b.comment("Taches et gouttes de sang sur le cadre de la case selectionnee.")
                .define("blood", true);
        BLOOD_COLOR = b.comment("Couleur du sang (#RRGGBB).")
                .define("bloodColor", "#8E1111", HotbarConfig::isColor);
        NUMBERS = b.comment("Affiche le numero de chaque case dans son coin.")
                .define("slotNumbers", true);
        DIM_WHEN_IDLE = b.comment("Les cadres s'estompent apres quelques secondes sans changer d'objet, comme dans DayZ.")
                .define("dimWhenIdle", true);
        GAUGES = b.comment("Vie, nourriture, armure et air de HeraliZ, avec leur nombre (false : ceux de Minecraft).")
                .define("gauges", true);
        GAUGE_STYLE = b.comment("Dessin de la vie et de la nourriture : CAPSULES (deux capsules lisses), COEURS (dix coeurs, dix boites de conserve).")
                .defineEnum("gaugeStyle", Style.CAPSULES);
        b.pop();
        SPEC = b.build();
    }

    private HotbarConfig() {
    }

    private static boolean isColor(Object value) {
        return value instanceof String s && s.matches("#?[0-9a-fA-F]{6}");
    }

    static int frameColor() {
        return rgb(FRAME_COLOR);
    }

    static int bloodColor() {
        return rgb(BLOOD_COLOR);
    }

    /** A #RRGGBB value as 0xRRGGBB. */
    private static int rgb(ForgeConfigSpec.ConfigValue<String> value) {
        String s = value.get();
        return Integer.parseInt(s.startsWith("#") ? s.substring(1) : s, 16);
    }
}
