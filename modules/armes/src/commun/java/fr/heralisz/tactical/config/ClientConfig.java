package fr.heralisz.tactical.config;

import net.minecraftforge.common.ForgeConfigSpec;
import net.minecraftforge.common.ForgeConfigSpec.BooleanValue;
import net.minecraftforge.common.ForgeConfigSpec.Builder;
import net.minecraftforge.common.ForgeConfigSpec.DoubleValue;
import net.minecraftforge.common.ForgeConfigSpec.EnumValue;

public class ClientConfig {
   public static BooleanValue BLACK_FLASH;
   public static DoubleValue EXPLODE_SCREEN_SHAKE_MULTIPLIER;
   /** HeraliZ : dessin des armes choisi par le joueur avec /dessinarmes (fr.heralisz.camo.client.maillage.ReglageDessin, 24/12). */
   public static EnumValue<ChoixDessin> DESSIN_ARMES;

   /** serveur : le réglage du serveur ; les autres : voir ServerConfig.DessinArmes. */
   public enum ChoixDessin { SERVEUR, ORIGINE, MAILLAGE, AUTO, CARTE }

   public static ForgeConfigSpec init() {
      Builder builder = new Builder();
      builder.comment("Use black overlay instead of white when blinded by flashbang");
      BLACK_FLASH = builder.define("blackFlash", false);
      EXPLODE_SCREEN_SHAKE_MULTIPLIER = builder.comment("Screen shake multiplier for explosions, default is 1.0")
         .defineInRange("explodeScreenShakeMultiplier", 1.0, 0.0, 128.0);
      DESSIN_ARMES = builder.comment("Dessin des armes (/dessinarmes) : SERVEUR (son réglage), ORIGINE (TaCZ), MAILLAGE, AUTO ou CARTE")
         .defineEnum("dessinArmes", ChoixDessin.SERVEUR);
      return builder.build();
   }
}
