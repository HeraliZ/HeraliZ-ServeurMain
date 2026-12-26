package fr.heralisz.camo.knife;

import javax.annotation.Nullable;

/**
 * Finitions de couteaux façon CS:GO, rendues par le shader (camo_&lt;shaderId&gt;). Un skin de couteau est un objet TaCZ
 * du pack heralisz_skins dont l'id est « &lt;couteau&gt;__&lt;finition&gt; », ex. heralisz_skins:karambit__doppler_ruby.
 */
public enum KnifeFinish {
   // finitions « ultimes » (gemmes Doppler) ; les ids de shader restent ceux de la collection précédente
   EMERALD("gamma_emerald", 58),
   RUBY("doppler_ruby", 55),
   SAPPHIRE("doppler_sapphire", 56),
   BLACK_PEARL("doppler_black_pearl", 57),
   // finitions CS:GO classiques
   FADE("fade", 59),
   MARBLE_FADE("marble_fade", 60),
   TIGER_TOOTH("tiger_tooth", 61),
   CRIMSON_WEB("crimson_web", 62),
   SLAUGHTER("slaughter", 63),
   CASE_HARDENED("case_hardened", 64),
   LORE("lore", 65),
   AUTOTRONIC("autotronic", 66),
   // skins par paliers (Classique, Raffiné, Prestige, Ultime)
   // <skins_couteaux> : écrit par outils/skins_couteaux.py (catalogue des skins), ne pas modifier à la main
   NIGHT_OPS("night_ops", 120, 121),
   FOREST_DDPAT("forest_ddpat", 121, 121),
   SATIN("satin", 122, 122),
   DAMASCUS_STEEL("damascus_steel", 123, 122),
   BLUE_STEEL("blue_steel", 124, 120),
   OCEAN_FADE("ocean_fade", 125, 120),
   URBAN_MASKED("urban_masked", 126, 121),
   STONEWASH("stonewash", 127, 122),
   COYOTE("coyote", 128, 121),
   COPPER_PATINA("copper_patina", 130, 124),
   SCORCHED("scorched", 133, 122),
   BLUE_CARBON("blue_carbon", 136, 124),
   TIGER_STRIPE("tiger_stripe", 139, 121),
   SATIN_BRONZE("satin_bronze", 140, 122),
   SUNSET("sunset", 142, 120),
   EMERALD_WEB("emerald_web", 143, 123),
   BLACKOUT("blackout", 146, 121),
   FREEHAND("freehand", 147, 123),
   TWIN_TONE("twin_tone", 148, 120),
   PRISM("prism", 149, 120),
   FROSTBITE("frostbite", 105),
   ASH("ash", 152, 122),
   ROSE_GOLD("rose_gold", 153, 120),
   SILVER_LORE("silver_lore", 155, 123),
   GARNET("garnet", 178, 120),
   CHARCOAL("charcoal", 158, 121),
   FORGED_DAMASCUS("forged_damascus", 159, 122),
   DRAGON_GOLD("dragon_gold", 107),
   PHOENIX("phoenix", 109),
   URBAN_DIGITAL("urban_digital", 163, 121),
   HAZARD("hazard", 165, 120),
   TOXIC_FADE("toxic_fade", 166, 120),
   AMETHYST("amethyst", 179, 120),
   SNOW_CAMO("snow_camo", 169, 121),
   AZURE_TEMPER("azure_temper", 170, 120),
   NAVY("navy", 173, 121),
   TIDE_STRIPE("tide_stripe", 176, 121),
   GOLD_HARDENED("gold_hardened", 177, 124),
   BATTLE_WORN("battle_worn", 300, 121),
   LEOPARD("leopard", 303, 123),
   SHARD("shard", 304, 123),
   SAKURA("sakura", 305, 123),
   ARID_DIGITAL("arid_digital", 306, 121),
   BLACK_SATIN("black_satin", 307, 122),
   EMBER_WORN("ember_worn", 308, 121),
   SPLATTER("splatter", 309, 123),
   TITANIUM("titanium", 311, 120),
   FOREST_CAMO("forest_camo", 312, 121),
   POLAR_SPRAY("polar_spray", 314, 121),
   NEON_STRIPE("neon_stripe", 316, 121),
   URBAN_WORN("urban_worn", 318, 121),
   EMBER_SHARD("ember_shard", 321, 123),
   SNOW_LEOPARD("snow_leopard", 322, 123),
   HAMMERED_STEEL("hammered_steel", 325, 122),
   MIDNIGHT_CAMO("midnight_camo", 326, 121),
   INK_SPLATTER("ink_splatter", 328, 123),
   IMPERIAL_MARBLE("imperial_marble", 330, 124),
   TANZANITE("tanzanite", 331, 120),
   NIGHT_DIGITAL("night_digital", 332, 121),
   GILDED("gilded", 334, 122),
   CRIMSON_SHARD("crimson_shard", 336, 123),
   OBSIDIAN_SAKURA("obsidian_sakura", 337, 123),
   MOLTEN_GOLD("molten_gold", 338, 124),
   VOLCANIC("volcanic", 340, 122),
   CITRINE("citrine", 345, 120),
   CHARCOAL_WORN("charcoal_worn", 346, 121),
   TOXIC_SPLATTER("toxic_splatter", 349, 123),
   VIOLET_SHARD("violet_shard", 350, 123),
   NEON_CIRCUIT("neon_circuit", 351, 124),
   ONYX("onyx", 352, 120),
   STEEL_WORN("steel_worn", 355, 121),
   CELESTIAL_SHARD("celestial_shard", 356, 123),
   ROSE_QUARTZ("rose_quartz", 359, 120),
   CORAL_WORN("coral_worn", 360, 121),
   DEEP_HAMMERED("deep_hammered", 362, 122),
   REEF_SPLATTER("reef_splatter", 363, 123),
   TIDAL_MARBLE("tidal_marble", 365, 124),
   AQUAMARINE("aquamarine", 366, 120),
   WALNUT("walnut", 368, 122),
   GRAPHITE("graphite", 371, 121),
   SLUGGER_STRIPES("slugger_stripes", 373, 121),
   GRAFFITI("graffiti", 374, 123),
   TEMPERED_ALLOY("tempered_alloy", 376, 120),
   MIDNIGHT_FADE("midnight_fade", 377, 120),
   RED_CRACKLE("red_crackle", 378, 123),
   MOLTEN_STEEL("molten_steel", 379, 124),
   RANGER_DIGITAL("ranger_digital", 394, 121),
   BLUE_SATIN("blue_satin", 395, 122),
   NAVY_WORN("navy_worn", 397, 121),
   STEEL_BLUE("steel_blue", 399, 121),
   COBALT_DAMASCUS("cobalt_damascus", 400, 122),
   ICE_SHARD("ice_shard", 401, 123),
   ULTRAVIOLET("ultraviolet", 101),
   BLUE_STRIPE("blue_stripe", 402, 121),
   BLUE_CIRCUIT("blue_circuit", 403, 124),
   GLACIER_MARBLE("glacier_marble", 404, 124),
   MOLTEN_SILVER("molten_silver", 406, 124),
   DESERT_DIGITAL("desert_digital", 407, 121),
   RED_WORN("red_worn", 409, 121),
   SUNBURST("sunburst", 413, 123),
   RED_SPLATTER("red_splatter", 415, 123),
   INFERNO_CIRCUIT("inferno_circuit", 417, 124),
   DESERT_SAKURA("desert_sakura", 418, 123),
   STAINED("stained", 421, 120),
   BOREAL_FOREST("boreal_forest", 422, 121),
   BLACK_LAMINATE("black_laminate", 423, 122),
   OSSUARY("ossuary", 424, 123),
   VOLT("volt", 425, 124),
   BLUED_STEEL("blued_steel", 427, 120),
   ARCTIC_CAMO("arctic_camo", 428, 121),
   DAMASCUS("damascus", 429, 122),
   RUST_VEIL("rust_veil", 430, 124),
   NERO_MARBLE("nero_marble", 431, 124),
   VENDETTA("vendetta", 432, 123),
   ROSSO("rosso", 433, 120),
   MIRAGE("mirage", 434, 120),
   CASE_HARDENED_CS("case_hardened_cs", 436, 124),
   SUCRE_ORGE("sucre_orge", 112),
   SAPHIR_GIVRE("saphir_givre", 113),
   GUIRLANDE("guirlande", 114),
   OR_GIVRE("or_givre", 115),
   GLACE_SCULPTEE("glace_sculptee", 116),
   // </skins_couteaux>
   ;

   public final String id;
   /** Numéro de la finition (NBT, cartes de rendu) : jamais changé. */
   public final int shaderId;
   /**
    * Programme de shader à charger, camo_&lt;programme&gt; : le sien, ou celui de sa famille de styles pour les skins par paliers
    * (camo_120 à camo_124, outils/skins_couteaux.py). 24/12 : un seul programme les dessinait tous et demandait jusqu'à 26 s de
    * fabrication d'un seul bloc à la connexion.
    */
   private final int programme;

   KnifeFinish(String id, int shaderId) {
      this(id, shaderId, shaderId);
   }

   KnifeFinish(String id, int shaderId, int programme) {
      this.id = id;
      this.shaderId = shaderId;
      this.programme = programme;
   }

   /** Programme de shader à charger : camo_&lt;programme&gt;. */
   public int programme() {
      return this.programme;
   }

   /** Finitions par identifiant (lu à chaque image pour chaque couteau dessiné : plus de copie de values() à chaque appel). */
   private static final class ParId {
      static final java.util.Map<String, KnifeFinish> MAP = new java.util.HashMap<>();

      static {
         for (KnifeFinish f : values()) {
            MAP.putIfAbsent(f.id, f);
         }
      }
   }

   @Nullable
   public static KnifeFinish byId(String id) {
      return id == null ? null : ParId.MAP.get(id);
   }
}
