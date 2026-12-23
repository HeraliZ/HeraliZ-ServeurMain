package fr.heraliz.noyau.serveur.perf;

import fr.heraliz.noyau.NoyauConfig;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;

import java.util.Collections;
import java.util.Set;
import java.util.WeakHashMap;

/**
 * Liste des commandes d'un joueur (complétion du chat), 23/12, audit avant l'ouverture. Minecraft la refait (chaque commande
 * de chaque mod et plugin, une permission demandée pour chacune) et la renvoie à chaque réapparition et à chaque changement de
 * monde : la moitié d'une connexion (65 à 75 ms sur 132 et 150 ms, rapports du serveur en ligne des 5 et 12/12), et une bonne
 * part des 50 à 63 ms d'un {@code /spawn}. À 150 joueurs, quelqu'un part sur la carte ou en revient toutes les 3 à 4 secondes.
 * <p>Or le jeu du joueur garde sa liste tant qu'il reste connecté, et aucune de nos commandes ne dépend du monde (seulement du
 * niveau d'opérateur, du grade du staff et de la Purge, dont les changements renvoient eux-mêmes la liste par
 * {@code Commands.sendCommands}, jamais arrêté ici). Elle n'est donc envoyée qu'une fois par connexion à un joueur qui n'est
 * pas opérateur ; un opérateur la reçoit à chaque fois, comme avant. Une permission changée à la main dans LuckPerms ne montre
 * ses commandes en complétion qu'à la reconnexion (elles marchent tout de suite si on les tape).</p>
 * Fil du serveur seulement. Réglage {@code [perf] liste_commandes_une_fois}.
 */
public final class ListesCommandes {
   /** Connexions (gardées d'une réapparition à l'autre) qui ont reçu la liste d'un joueur sans niveau d'opérateur. */
   private static final Set<ServerGamePacketListenerImpl> ENVOYEES = Collections.newSetFromMap(new WeakHashMap<>());

   private ListesCommandes() {
   }

   /** Vrai si ce joueur a déjà reçu sa liste avec ce niveau depuis sa connexion : inutile de la refaire. */
   public static boolean dejaEnvoyee(ServerPlayer p, int niveau) {
      ServerGamePacketListenerImpl connexion = p.connection;
      if (!NoyauConfig.listeCommandesUneFois || connexion == null) {
         return false;
      }
      if (niveau > 0) {
         ENVOYEES.remove(connexion);   // op, puis plus op : la liste d'un joueur normal repart
         return false;
      }
      if (ENVOYEES.add(connexion)) {
         return false;
      }
      Allege.listesCommandesEvitees++;
      return true;
   }
}
