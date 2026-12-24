package fr.heralisz.camo.client.maillage;

import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import fr.heralisz.camo.HeraliszCamo;
import fr.heralisz.tactical.config.ClientConfig;
import fr.heralisz.tactical.config.ClientConfig.ChoixDessin;
import fr.heralisz.tactical.config.ServerConfig;
import fr.heralisz.tactical.config.ServerConfig.DessinArmes;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.RegisterClientCommandsEvent;
import net.minecraftforge.common.ForgeConfigSpec;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import javax.annotation.Nullable;
import java.util.Locale;

/**
 * Interrupteurs du dessin des armes ({@link Maillages}, 24/12), pour revenir à celui de TaCZ sans nouvelle version :
 * <ul>
 *    <li>le serveur, pour tout le monde : {@code [affichage] dessin_armes} de heralisz_tactical-server.toml, reçu à la
 *    connexion ; ORIGINE s'impose à tous ;</li>
 *    <li>le joueur, chez lui : {@code /dessinarmes serveur|origine|maillage|auto|carte}, gardé d'une partie à l'autre ; sans
 *    rien : où il en est.</li>
 * </ul>
 */
@Mod.EventBusSubscriber(modid = HeraliszCamo.MODID, value = Dist.CLIENT)
public final class ReglageDessin {
   private ReglageDessin() {
   }

   /** Relit les deux réglages (connexion, commande, puis toutes les 5 s : {@link Maillages#onClientTick}). */
   static void appliquer() {
      DessinArmes serveur = serveur();
      Duel.imposer(serveur == DessinArmes.ORIGINE ? serveur : switch (joueur()) {
         case SERVEUR -> serveur;
         case ORIGINE -> DessinArmes.ORIGINE;
         case MAILLAGE -> DessinArmes.MAILLAGE;
         case AUTO -> DessinArmes.AUTO;
         case CARTE -> DessinArmes.CARTE;
      });
   }

   private static DessinArmes serveur() {
      return valeur(ServerConfig.DESSIN_ARMES, DessinArmes.MAILLAGE);
   }

   private static ChoixDessin joueur() {
      return valeur(ClientConfig.DESSIN_ARMES, ChoixDessin.SERVEUR);
   }

   private static <T> T valeur(@Nullable ForgeConfigSpec.ConfigValue<T> reglage, T defaut) {
      try {
         return reglage == null ? defaut : reglage.get();
      } catch (IllegalStateException pasEncoreRecu) {
         return defaut;
      }
   }

   @SubscribeEvent
   public static void onConnexion(ClientPlayerNetworkEvent.LoggingIn event) {
      appliquer();
   }

   @SubscribeEvent
   public static void onCommandes(RegisterClientCommandsEvent event) {
      LiteralArgumentBuilder<CommandSourceStack> c = Commands.literal("dessinarmes").executes(x -> dire(x.getSource()));
      for (ChoixDessin d : ChoixDessin.values()) {
         c.then(Commands.literal(d.name().toLowerCase(Locale.ROOT)).executes(x -> {
            ClientConfig.DESSIN_ARMES.set(d);
            if (d == ChoixDessin.CARTE) EnvoiCarte.reessayer();
            appliquer();
            return dire(x.getSource());
         }));
      }
      event.getDispatcher().register(c);
   }

   private static int dire(CommandSourceStack s) {
      s.sendSuccess(() -> switch (joueur()) {
         case SERVEUR -> texte("serveur", "Dessin des armes : réglage du serveur.");
         case ORIGINE -> texte("origine", "Dessin des armes : d'origine (TaCZ).");
         case MAILLAGE -> texte("maillage", "Dessin des armes : gardées en mémoire, placées par le processeur.");
         case AUTO -> texte("auto", "Dessin des armes : gardées en mémoire, placées par le plus rapide des deux sur ce PC.");
         case CARTE -> texte("carte", "Dessin des armes : gardées en mémoire, placées par la carte graphique.");
      }, false);
      DessinArmes c = Duel.choix();
      gris(s, c != DessinArmes.ORIGINE ? Duel.parLaCarte() && !EnvoiCarte.impossible() ? texte("en_carte", "En ce moment : placées par la carte graphique.")
         : texte("en_maillage", "En ce moment : placées par le processeur.")
         : serveur() == DessinArmes.ORIGINE ? texte("en_origine_serveur", "Le serveur garde le dessin d'origine pour tout le monde.")
         : texte("en_origine", "En ce moment : dessin d'origine."));
      if (Duel.carteUtile() && EnvoiCarte.interrompu()) {
         gris(s, texte("interrompu", "Le jeu s'est arrêté net au dernier essai de la carte graphique. Pour réessayer : /dessinarmes carte"));
      } else if (Duel.carteUtile() && EnvoiCarte.impossible()) {
         gris(s, texte("impossible", "Cette carte graphique ne sait pas placer les armes : le processeur s'en charge."));
      }
      float[] m = Duel.medianes();
      if (m[0] > 0) {
         gris(s, Component.translatableWithFallback("heraliz_tactique.dessinarmes.mesure",
            "Mesuré sur ce PC, pour 1 000 sommets d'arme : %s µs par la carte graphique, %s µs par le processeur.", Duel.ecrire(m[0]), Duel.ecrire(m[1])));
      }
      return 1;
   }

   private static void gris(CommandSourceStack s, Component texte) {
      s.sendSuccess(() -> texte.copy().withStyle(ChatFormatting.GRAY), false);
   }

   private static Component texte(String cle, String francais) {
      return Component.translatableWithFallback("heraliz_tactique.dessinarmes." + cle, francais);
   }
}
