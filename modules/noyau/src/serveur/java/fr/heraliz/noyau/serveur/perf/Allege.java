package fr.heraliz.noyau.serveur.perf;

import net.minecraft.server.level.ServerLevel;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.level.LevelEvent;
import net.minecraftforge.event.server.ServerAboutToStartEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;

import java.util.Locale;
import java.util.function.Consumer;

/**
 * « Minecraft allégé » (01/11, banc de charge à 80 joueurs : le gros du tick venait de Minecraft lui-même, pas de nos mods).
 * Mixins facultatifs de {@code heraliz_noyau_allege.mixins.json} (jar de Minecraft et de Mohist intacts), chacun coupé par
 * un réglage de {@code [perf]} dans {@code heraliz_noyau-server.toml}, chacun avec le même résultat que Minecraft. Ici :
 * les compteurs, pour voir dans {@code /diag etat} (et chaque rapport du diagnostic) que chaque optimisation tourne
 * vraiment sur ce serveur (un mixin qui ne trouve pas sa cible ne fait rien, sans erreur), et la fin de tick des index.
 * Fil serveur seulement.
 */
public final class Allege {
   private Allege() {
   }

   /** Point 1 : tronçons jugés par la grille des joueurs proches. */
   public static long prochesGrille;
   /** Point 1 : dont ceux sans joueur dans la grille (Minecraft aurait parcouru tous les joueurs du monde pour rien). */
   public static long prochesSansJoueur;
   /** Point 2 : portées de suivi lues sans parcourir les passagers (aucun objet créé). */
   public static long porteeRapide;
   /** Point 4 : tronçons envoyés dont les entités ont été prises dans l'index (au lieu de toutes les entités du monde). */
   public static long entitesParIndex;
   /** Point 4 : index « tronçon → entités » faits. */
   public static long indexFaits;
   /** Point 4 : paquets de tronçon redonnés au lieu d'être refabriqués (même tronçon, même tick). */
   public static long paquetsPartages;

   // étape 2
   /** Paquets de mouvement dont le suivi des entités a été fait par l'index (au lieu de toutes les entités du monde). */
   public static long suiviMouvements;
   /** Entités jugées pour ces paquets (proches ou déjà vues). */
   public static long suiviCandidats;
   /** {@code updatePlayers(liste)} faits sur les seuls joueurs à portée ou qui voient l'entité. */
   public static long suiviListes;
   /** Joueurs qui ont changé de section, jugés par leurs seules entités. */
   public static long suiviSections;
   /** Paires rejugées par Minecraft pour contrôle (même décision attendue). */
   public static long suiviEssais;
   /** Index du suivi refaits (écart de nombre, changement hors du fil serveur, contrôle). */
   public static long suiviIndexRefaits;
   /** Contrôles complets du suivi (toutes les 60 s). */
   public static long suiviControles;
   /** Tests de Bukkit (canSee) répondus par le champ de l'entité. */
   public static long voirRaccourcis;
   /** Tronçons complets rendus sans ticket UNKNOWN. */
   public static long tronconsSansTicket;
   /** Ticks où {@code tickChunks} a parcouru la liste des tronçons qui peuvent tourner. */
   public static long tronconsActifsTicks;
   /** Tronçons de ces listes (somme). */
   public static long tronconsActifsParcourus;
   /** Listes refaites et contrôlées. */
   public static long tronconsActifsRefaits;
   public static long tronconsActifsControles;
   /** Deuxièmes comparaisons de cases de menu évitées. */
   public static long menusComparaisonsEvitees;
   /** Relevés de hauteur à la lecture d'un tronçon : rien à refaire (parcours sauté) et vraiment refaits (ou génération). */
   public static long hauteursSautees;
   public static long hauteursRefaites;
   /** Sauvegarde au fil de l'eau étalée : tranches (une par tick et par monde) et tronçons regardés. */
   public static long sauvegardesTranches;
   public static long sauvegardesRegardes;
   /** Mélanges de la liste des tronçons qui tournent sautés (monde sans apparitions naturelles). */
   public static long melangesEvites;
   /** Contrôles de gel de l'eau et de neige au sol sautés (GelNeigeMixin : ni gel ni neige au sol). */
   public static long gelsEvites;
   public static long neigesEvitees;

   // lenteurs du 18-19/11 (audit, points C1 à C9)
   /** Arrivées (api.Arrivees) : prêtes tout de suite, attendues, ticks attendus (somme), délai de 3 s dépassé, abandonnées, remplacées. */
   public static long arriveesToutDeSuite, arriveesAttendues, arriveesTicksAttendus, arriveesDelaiDepasse, arriveesAbandonnees, arriveesRemplacees;
   /** Arrivées demandées d'avance (sans attente) ; /tp de Minecraft retardés jusqu'à l'arrivée prête. */
   public static long arriveesPrechargees, tpRetardes;
   /** Paquets de mouvement refusés : le joueur entrait dans un tronçon pas encore complet. */
   public static long mouvementsRefuses;
   /** Changements de monde sans attendre un tronçon de l'ancien monde (23/12, AppuiMondeMixin). */
   public static long appuisOublies;
   /** Tronçons relus ou quittés sans changement, pas marqués « à écrire » (23/12, TronconIntactMixin, TronconQuitteMixin). */
   public static long tronconsIntacts;
   /** Réapparitions et changements de monde sans refaire la liste des commandes (23/12, ListesCommandes). */
   public static long listesCommandesEvitees;
   /** Ticks où les déchargements forcés ont été bornés, et déchargements reportés au tick suivant (somme). */
   public static long dechargementsBornes, dechargementsReportes;
   /** Sauvegardes où la partie « fml » de level.dat et les réglages de génération ont été resservis. */
   public static long fmlResservis, reglagesResservis;
   /** Fichiers data/ (SavedData) écrits en fond. */
   public static long donneesEnFond;
   /** Sauvegarde automatique étalée : tours, joueurs écrits par tranches, joueurs écrits tout de suite (menu ouvert). */
   public static long joueursTours, joueursEtales, joueursToutDeSuite;
   /** Sauvegarde automatique étalée des entités : tours (par monde) et tranches. */
   public static long entitesTours, entitesTranches;
   /** Points d'intérêt relus à la lecture des tronçons (C9, mesure seulement) : étages, temps total et pire (ns). */
   public static long poiSections, poiNanos, poiPireNanos;
   /** Étages dont la relecture des points d'intérêt a été sautée (20/11, [perf] poi_sans_relecture). */
   public static long poiSautes;

   // audit du tick (20/11)
   /** tickChunks « au repos » (par tranches) et comme Minecraft (pluie, règle...), par monde et par tick. */
   public static long reposTicks, reposMinecraft;
   /** Au repos : supports laissés de côté par la liste (ni de la tranche, ni de changement à envoyer), tronçons sautés par
    * Minecraft (hors tranche), tics de blocs sautés (tranche). */
   public static long reposLaisses, reposSautes, reposTicsSautes;
   /** Relevés des créatures pour les apparitions naturelles sautés (doMobSpawning à faux). */
   public static long relevesApparitionsEvites;
   /** Revues des tickets de chargement sautées (aucun ticket ne pouvait avoir fini) et faites. */
   public static long revuesTicketsSautees, revuesTicketsFaites;

   /** Une fois, par la partie serveur : début et arrêt du serveur, fin de tick, monde déchargé. */
   public static void enregistrer() {
      MinecraftForge.EVENT_BUS.addListener((ServerAboutToStartEvent e) -> {
         SuiviParTroncon.fil(Thread.currentThread());
         TronconsActifs.fil(Thread.currentThread());
      });
      MinecraftForge.EVENT_BUS.addListener((TickEvent.ServerTickEvent e) -> {
         if (e.phase == TickEvent.Phase.END) {
            EntitesParTroncon.finDuTick();
            PaquetsTroncons.finDuTick();
            int tick = e.getServer().getTickCount();
            SuiviParTroncon.finDuTick(tick);
            TronconsActifs.finDuTick(tick);
            SauvegardesEtalees.tick(e.getServer());
         }
      });
      MinecraftForge.EVENT_BUS.addListener((LevelEvent.Unload e) -> {
         if (e.getLevel() instanceof ServerLevel niveau) {
            SuiviParTroncon.oublierCarte(niveau.getChunkSource().chunkMap);
            TronconsActifs.oublierCarte(niveau.getChunkSource().chunkMap);
         }
      });
      MinecraftForge.EVENT_BUS.addListener((ServerStoppedEvent e) -> {
         EntitesParTroncon.vider();
         PaquetsTroncons.finDuTick();
         SuiviParTroncon.vider();
         TronconsActifs.vider();
         SauvegardesEtalees.vider();
         MemoiresSauvegarde.oublier();
      });
   }

   /** Une ligne pour {@code /diag etat} et les rapports. */
   public static void etat(Consumer<String> ligne) {
      ligne.accept(String.format(Locale.ROOT, "Minecraft allégé (depuis le démarrage) : joueurs proches par grille %d tronçons (%d sans joueur) ;"
                  + " portées de suivi sans flux %d ; tronçons envoyés par index d'entités %d (%d index) ; paquets de tronçon redonnés %d%n",
            prochesGrille, prochesSansJoueur, porteeRapide, entitesParIndex, indexFaits, paquetsPartages));
      StringBuilder s = new StringBuilder("Minecraft allégé, étape 2 :");
      s.append(String.format(Locale.ROOT, " suivi par tronçon %d mouvements (%d entités jugées, %.1f par mouvement), %d listes de joueurs,"
                  + " %d changements de section, %d contrôles de paires, %d contrôles complets, %d index refaits (%s) ; canSee lu sur l'entité %d",
            suiviMouvements, suiviCandidats, suiviMouvements == 0 ? 0.0 : (double) suiviCandidats / suiviMouvements, suiviListes,
            suiviSections, suiviEssais, suiviControles, suiviIndexRefaits, SuiviParTroncon.etat(), voirRaccourcis));
      s.append(String.format(Locale.ROOT, " ; tronçons sans ticket %d", tronconsSansTicket));
      s.append(String.format(Locale.ROOT, " ; tronçons qui tournent par liste %d ticks (%.0f par tick, %d refaites, %d contrôles, %s)",
            tronconsActifsTicks, tronconsActifsTicks == 0 ? 0.0 : (double) tronconsActifsParcourus / tronconsActifsTicks,
            tronconsActifsRefaits, tronconsActifsControles, TronconsActifs.etat()));
      s.append(String.format(Locale.ROOT, " ; comparaisons de menu évitées %d", menusComparaisonsEvitees));
      s.append(String.format(Locale.ROOT, " ; relevés de hauteur : %d sans parcours, %d refaits", hauteursSautees, hauteursRefaites));
      s.append(String.format(Locale.ROOT, " ; sauvegardes étalées : %d tranches (%.0f tronçons regardés par tranche) ; mélanges évités %d",
            sauvegardesTranches, sauvegardesTranches == 0 ? 0.0 : (double) sauvegardesRegardes / sauvegardesTranches, melangesEvites));
      s.append(String.format(Locale.ROOT, " ; contrôles de gel sautés %d, de neige au sol %d", gelsEvites, neigesEvitees));
      ligne.accept(s.append(String.format("%n")).toString());
      StringBuilder l = new StringBuilder("Lenteurs (19/11) :");
      l.append(String.format(Locale.ROOT, " arrivées prêtes tout de suite %d, attendues %d (%.1f ticks en moyenne, %d délais de 3 s dépassés, %d abandonnées,"
                  + " %d remplacées), demandées d'avance %d, /tp retardés %d", arriveesToutDeSuite, arriveesAttendues,
            arriveesAttendues == 0 ? 0.0 : (double) arriveesTicksAttendus / arriveesAttendues, arriveesDelaiDepasse, arriveesAbandonnees,
            arriveesRemplacees, arriveesPrechargees, tpRetardes));
      l.append(String.format(Locale.ROOT, " ; mouvements refusés (tronçon pas prêt) %d ; attentes de tronçon évitées (api.Troncons) %d ;"
                  + " changements de monde sans attente %d ; listes de commandes pas refaites %d ; tronçons intacts pas réécrits %d",
            mouvementsRefuses, fr.heraliz.noyau.api.Troncons.attentesEvitees, appuisOublies, listesCommandesEvitees, tronconsIntacts));
      l.append(String.format(Locale.ROOT, " ; grands déchargements bornés %d ticks (%d déchargements reportés)", dechargementsBornes, dechargementsReportes));
      l.append(String.format(Locale.ROOT, " ; tronçons relus pendant leur écriture %d (copie), écritures reprises %d, abandonnées %d",
            EcritureTroncons.copies, EcritureTroncons.reprises, EcritureTroncons.abandons));
      l.append(String.format(Locale.ROOT, " ; level.dat : partie fml resservie %d fois, réglages de génération %d fois ; fichiers data/ écrits en fond %d",
            fmlResservis, reglagesResservis, donneesEnFond));
      l.append(String.format(Locale.ROOT, " ; sauvegarde automatique étalée : %d tours, %d joueurs par tranches, %d tout de suite (menu ouvert), entités %d tours"
            + " (%d tranches)", joueursTours, joueursEtales, joueursToutDeSuite, entitesTours, entitesTranches));
      l.append(String.format(Locale.ROOT, " ; points d'intérêt relus à la lecture des tronçons : %d étages en %.0f ms (%.3f ms par étage, pire %.1f ms),"
                  + " %d étages sans relecture", poiSections, poiNanos / 1e6, poiSections == 0 ? 0.0 : poiNanos / 1e6 / poiSections,
            poiPireNanos / 1e6, poiSautes));
      ligne.accept(l.append(String.format("%n")).toString());
      ligne.accept(String.format(Locale.ROOT, "Tick (20/11) : tronçons au repos %d ticks de monde (%d comme Minecraft) : %.0f supports laissés et %.0f"
                  + " tronçons sautés par tick au repos, %d tics de blocs sautés ; relevés des apparitions évités %d ; revues des tickets"
                  + " sautées %d, faites %d ; piles des permissions refusées évitées (Mohist) %d%n", reposTicks, reposMinecraft,
            reposTicks == 0 ? 0.0 : (double) reposLaisses / reposTicks, reposTicks == 0 ? 0.0 : (double) reposSautes / reposTicks,
            reposTicsSautes, relevesApparitionsEvites, revuesTicketsSautees, revuesTicketsFaites, PermissionsMohist.pilesEvitees));
      ligne.accept(fr.heraliz.noyau.api.EcrituresFond.etat());
      ligne.accept(Prechauffage.etat());
   }
}
