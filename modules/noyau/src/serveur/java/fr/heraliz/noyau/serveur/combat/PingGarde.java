package fr.heraliz.noyau.serveur.combat;

import java.util.HashSet;
import java.util.Iterator;
import java.util.Set;
import java.util.UUID;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;

/**
 * Ping d'un joueur juste dès qu'il est mesuré (23/12, « les balles touchent bien »).
 * <p>
 * Minecraft mesure le ping toutes les 25 s et ne garde qu'un quart de chaque mesure ({@code (ancien x 3 + mesure) / 4}), en
 * partant de 0 à la connexion ET à chaque réapparition (nouveau ServerPlayer). Un joueur à 80 ms était donc compté à 20 ms
 * pendant 25 s, à 35 ms pendant 50 s... : ses balles étaient jugées sur une place trop récente de la cible (jusqu'à 0,4
 * bloc à côté d'un coureur), pendant une à deux minutes après chaque mort, au moment de repartir au combat.
 * <p>
 * Ici : à la réapparition, le ping d'avant est gardé ; à la connexion, la première mesure compte entière (elle vaut un quart
 * dans le calcul de Minecraft, parti de 0). Les suivantes : comme Minecraft. Les 25 premières secondes d'une connexion
 * restent sans mesure. Aucun travail quand personne n'attend sa première mesure.
 */
public final class PingGarde {
   private static final Set<UUID> SANS_MESURE = new HashSet<>();
   private static int horloge;

   private PingGarde() {
   }

   public static void enregistrer() {
      MinecraftForge.EVENT_BUS.addListener(PingGarde::reapparait);
      MinecraftForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedInEvent e) -> {
         if (e.getEntity() instanceof ServerPlayer p && p.latency <= 0) SANS_MESURE.add(p.getUUID());
      });
      MinecraftForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent e) -> SANS_MESURE.remove(e.getEntity().getUUID()));
      MinecraftForge.EVENT_BUS.addListener((ServerStoppedEvent e) -> SANS_MESURE.clear());
      MinecraftForge.EVENT_BUS.addListener(PingGarde::tick);
   }

   private static void reapparait(PlayerEvent.Clone e) {
      if (e.getOriginal() instanceof ServerPlayer avant && e.getEntity() instanceof ServerPlayer apres) {
         apres.latency = avant.latency;
      }
   }

   /** Une fois par seconde : première mesure reçue (un quart du vrai ping), remise à sa vraie valeur. */
   private static void tick(TickEvent.ServerTickEvent e) {
      if (e.phase != TickEvent.Phase.END || SANS_MESURE.isEmpty() || ++horloge < 20) return;
      horloge = 0;
      MinecraftServer serveur = e.getServer();
      for (Iterator<UUID> it = SANS_MESURE.iterator(); it.hasNext(); ) {
         ServerPlayer p = serveur.getPlayerList().getPlayer(it.next());
         if (p == null) {
            it.remove();
         } else if (p.latency > 0) {
            p.latency *= 4;
            it.remove();
         }
      }
   }
}
