package fr.heraliz.noyau.serveur;

import fr.heraliz.noyau.NoyauConfig;
import fr.heraliz.noyau.api.CombatTag;
import fr.heraliz.noyau.pont.Partie;
import fr.heraliz.noyau.serveur.combat.CombatEvents;
import fr.heraliz.noyau.serveur.combat.CombatService;
import fr.heraliz.noyau.serveur.combat.CommandeCombat;
import fr.heraliz.noyau.serveur.chat.Reponse;
import fr.heraliz.noyau.serveur.diag.CommandeDiag;
import fr.heraliz.noyau.serveur.diag.Diag;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.IEventBus;

/**
 * Partie serveur du noyau : règles du combat (tag, déconnexion, commandes), commande du staff {@code /combat}, étiquette
 * des bots de charge réservée aux vrais bots, {@code /r} (répondre au dernier message privé), {@code /diag} (blocages et
 * profil du serveur, façon spark), clic droit avec un objet de mod jugé par WorldGuard comme une main vide
 * ({@link fr.heraliz.noyau.serveur.interactions.ClicObjetBukkit}), commandes retirées ou cachées de la liste
 * ({@link fr.heraliz.noyau.serveur.commandes.CommandesRetirees}, {@link fr.heraliz.noyau.serveur.commandes.CommandesBukkit}),
 * bruits de pas des autres joueurs et des monstres ({@link fr.heraliz.noyau.serveur.sons.PasEntendus}).
 */
public final class NoyauServeur implements Partie {
   @Override
   public void init(IEventBus busMod) {
      CombatTag.APRES_MARQUAGE.brancher(CombatService::apresMarquage);
      CombatTag.APRES_EFFACEMENT.brancher(CombatService::apresEffacement);
      NoyauConfig.APPLIQUES.brancher(v -> {
         CombatService.commandesPermises(NoyauConfig.COMMANDES_COMBAT.get(), NoyauConfig.COMMANDES_CARTE.get());
         fr.heraliz.noyau.serveur.perf.TicsAleatoires.reglagesRelus();
         fr.heraliz.noyau.serveur.commandes.CommandesRetirees.reglagesRelus();
      });
      CombatEvents.enregistrer();
      EtiquetteBots.enregistrer();
      Reponse.enregistrer();
      Diag.enregistrer();
      fr.heraliz.noyau.serveur.diag.Moniteur.enregistrer();
      fr.heraliz.noyau.serveur.diag.DiagClients.enregistrer();
      fr.heraliz.noyau.serveur.maintenance.Maintenance.enregistrer();
      fr.heraliz.noyau.api.EcrituresFond.brancher();   // écrivain en fond commun à tous nos mods (19/11)
      fr.heraliz.noyau.serveur.perf.LevelDatFond.enregistrer();
      fr.heraliz.noyau.serveur.perf.ArriveesServeur.enregistrer();   // téléportations sans gel, /tp compris (19/11)
      fr.heraliz.noyau.serveur.perf.Prechauffage.enregistrer();   // classes des mods et des plugins lues à l'avance (19/11)
      fr.heraliz.noyau.serveur.perf.MondesSansSpawn.enregistrer();
      fr.heraliz.noyau.serveur.perf.TronconsForces.enregistrer();
      fr.heraliz.noyau.serveur.perf.Allege.enregistrer();
      fr.heraliz.noyau.serveur.perf.TicsAleatoires.enregistrer();
      fr.heraliz.noyau.serveur.perf.EnvoisGroupes.enregistrer();   // paquets poussés ensemble vers internet, coupé (23/12)
      fr.heraliz.noyau.serveur.perf.EntitesToujoursActives.enregistrer();   // hélicoptère, caisses, grenades jamais figés (23/12)
      fr.heraliz.noyau.serveur.interactions.ClicObjetBukkit.enregistrer();
      fr.heraliz.noyau.serveur.sols.Socles.enregistrer();   // objets posés pour un temps sur une couche de sol (24/12)
      fr.heraliz.noyau.serveur.sons.PasEntendus.enregistrer();   // pas des autres joueurs et des monstres (03/11)
      fr.heraliz.noyau.serveur.survie.RegenLente.enregistrer();   // vie qui remonte lentement (04/11)
      // 02/01 : le joueur apprend que les bases sont des terrains de clan, avant les autres mods (textes, arbre du clan) ; rien sur « RUST »
      net.minecraftforge.common.MinecraftForge.EVENT_BUS.addListener(net.minecraftforge.eventbus.api.EventPriority.HIGHEST,
            (net.minecraftforge.event.entity.player.PlayerEvent.PlayerLoggedInEvent e) -> {
               if (e.getEntity() instanceof net.minecraft.server.level.ServerPlayer p && fr.heraliz.noyau.api.SystemeBases.terrains()) {
                  fr.heraliz.noyau.net.NoyauNet.versJoueur(p, new fr.heraliz.noyau.net.NoyauNet.TerrainsS2C());
               }
            });
      fr.heraliz.noyau.serveur.combat.PingGarde.enregistrer();   // ping juste après une réapparition ou une connexion (23/12)
      ReglagesGardes.enregistrer();   // réglages SERVER gardés au serveur (audit du 02/11, point 11)
      fr.heraliz.noyau.serveur.commandes.CommandesRetirees.enregistrer();
      fr.heraliz.noyau.serveur.commandes.CommandesBukkit.enregistrer();
      MinecraftForge.EVENT_BUS.addListener((TickEvent.ServerTickEvent e) -> {
         if (e.phase == TickEvent.Phase.END) CombatService.tick(e.getServer());
      });
      MinecraftForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent e) -> {
         CombatService.oublier(e.getEntity().getUUID());
         fr.heraliz.noyau.serveur.diag.DiagClients.oublier(e.getEntity().getUUID());
      });
      MinecraftForge.EVENT_BUS.addListener((ServerStoppedEvent e) -> {
         CombatTag.vider();
         CombatService.vider();
      });
      MinecraftForge.EVENT_BUS.addListener((RegisterCommandsEvent e) -> {
         CommandeCombat.enregistrer(e.getDispatcher());
         Reponse.commande(e.getDispatcher());
         CommandeDiag.enregistrer(e.getDispatcher());
         fr.heraliz.noyau.serveur.maintenance.Maintenance.commandes(e.getDispatcher());
      });
   }
}
