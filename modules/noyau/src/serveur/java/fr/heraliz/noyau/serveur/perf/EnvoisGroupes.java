package fr.heraliz.noyau.serveur.perf;

import com.mojang.logging.LogUtils;
import fr.heraliz.noyau.NoyauConfig;
import io.netty.channel.Channel;
import io.netty.channel.ChannelPipeline;
import io.netty.handler.flush.FlushConsolidationHandler;
import net.minecraft.network.Connection;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.player.PlayerEvent;
import org.slf4j.Logger;

/**
 * Envois groupés (23/12, réseau) : Minecraft 1.20.1 pousse chaque paquet tout seul vers internet
 * ({@code Connection.doSendPacket} : {@code writeAndFlush}). Un paquet de déplacement pèse 12 octets, mais son enveloppe
 * (Ethernet, IP, TCP) en pèse environ 66 : en ville, le serveur envoie surtout des enveloppes.
 * <p>
 * Le regroupeur livré avec Netty ({@link FlushConsolidationHandler}) attend que tous les paquets déjà en file pour ce
 * joueur soient écrits, puis les pousse ensemble : mêmes paquets, même ordre, moins d'un millième de seconde d'attente.
 * Paper, le serveur Minecraft le plus répandu, pose ce même regroupeur sur toutes ses connexions.
 * Essai hors du jeu (vrai Netty, 150 connexions, 13 350 petits paquets par tick) : 13 350 envois par tick sans lui, 150 à
 * 175 avec lui, sans calcul en plus sur le fil du jeu.
 * <p>
 * Posé à l'arrivée du joueur, au bout de sa connexion côté réseau (rien à voir avec les relais de l'anticheat, de la voix
 * et de {@code /diag}, posés à côté de « packet_handler », « decoder » et « encoder »). Réglage {@code [perf]
 * envois_groupes}, pris en compte au redémarrage.
 */
public final class EnvoisGroupes {
   private EnvoisGroupes() {
   }

   private static final Logger LOG = LogUtils.getLogger();
   private static final String NOM = "heraliz_envois_groupes";
   /** Paquets gardés au plus avant de pousser quand même. */
   private static final int MAX = 256;
   private static boolean signale;

   public static void enregistrer() {
      MinecraftForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedInEvent e) -> {
         if (NoyauConfig.envoisGroupes && e.getEntity() instanceof ServerPlayer sp) poser(sp);
      });
   }

   private static void poser(ServerPlayer sp) {
      try {
         Connection connexion = sp.connection == null ? null : sp.connection.connection;
         if (connexion == null || connexion.isMemoryConnection()) return;   // bots du banc de charge : pas de vrai réseau
         Channel canal = connexion.channel();
         if (canal == null) return;
         canal.eventLoop().execute(() -> {
            ChannelPipeline p = canal.pipeline();
            if (canal.isActive() && p.get(NOM) == null) p.addFirst(NOM, new FlushConsolidationHandler(MAX, true));
         });
      } catch (RuntimeException ex) {
         if (!signale) {
            signale = true;
            LOG.warn("[noyau] envois groupés : connexion inconnue, paquets envoyés un par un comme avant", ex);
         }
      }
   }
}
