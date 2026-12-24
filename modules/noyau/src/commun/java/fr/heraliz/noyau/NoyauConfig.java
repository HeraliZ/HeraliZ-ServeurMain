package fr.heraliz.noyau;

import fr.heraliz.noyau.api.CombatTag;
import fr.heraliz.noyau.pont.Crochet;
import net.minecraftforge.common.ForgeConfigSpec;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.ModLoadingContext;
import net.minecraftforge.fml.config.ModConfig;
import net.minecraftforge.fml.event.config.ModConfigEvent;

import java.util.List;

/**
 * Réglages du noyau ({@code heraliz_noyau-server.toml}, copié par Forge depuis {@code defaultconfigs/} dans chaque monde).
 * Reprend les sections {@code [combat]} et {@code [carte]} de l'ancien {@code heralisz_matchs-moteur.toml}, mêmes clés.
 */
public final class NoyauConfig {
   private NoyauConfig() {}

   // 02/11 (audit point 32) : les commandes d'AuthMe passent maintenant par ces listes (événement Bukkit) : tout ce qu'il faut
   // pour se connecter y est (login, l, log, register, reg, captcha, totp, 2fa), sinon un joueur resté sur la carte ne
   // pourrait plus entrer son captcha ou son code de double authentification
   // 19/11 (choix du propriétaire) : /money, /argent, /profil et /stats ne font que lire : permises partout, combat compris
   public static final List<String> COMMANDES_COMBAT_DEFAUT = List.of("login", "register", "l", "log", "reg", "captcha", "totp", "2fa",
         "msg", "tell", "w", "r", "me", "quetes", "journalieres", "pb", "saison", "extractions", "event", "aide", "money", "argent",
         "profil", "stats");
   // 25/10 (tri des commandes) : /home remplace /delhome, /homes ; /tpa remplace /tpaccept, /tpdeny. 03/11 : /sethome revient
   // (CRac, Homes.COMMANDE_POSER : poser le home de la base de son clan), permise sur la carte ; 21/11 (audit des réglages) :
   // ajoutée ici aussi, elle n'était que dans le fichier de réglages du dépôt. 23/12 (audit) : /spawn laissée à CRac, qui la
   // refuse aussi sur la carte (choix du 23/10) mais répond « on ne revient au spawn que par une extraction » ; ici, elle
   // donnait « /spawn : seulement au spawn »
   public static final List<String> COMMANDES_CARTE_DEFAUT = List.of("tpa", "login", "register", "l", "log", "reg", "captcha", "totp", "2fa",
         "msg", "tell", "w", "r", "me", "quetes", "journalieres", "pb", "saison", "extractions", "event", "clan", "suicide", "home",
         "sethome", "spawn", "base", "purge", "coeur", "canal", "aide", "money", "argent", "profil", "stats");

   public static final ForgeConfigSpec SPEC;
   public static final ForgeConfigSpec.IntValue TAG_COMBAT_S;
   public static final ForgeConfigSpec.BooleanValue MORT_DECONNEXION;
   public static final ForgeConfigSpec.BooleanValue REFUS_COMMANDES;
   public static final ForgeConfigSpec.BooleanValue OPS_EXEMPTES;
   public static final ForgeConfigSpec.ConfigValue<List<? extends String>> COMMANDES_COMBAT;
   public static final ForgeConfigSpec.BooleanValue CARTE_ACTIF;
   public static final ForgeConfigSpec.ConfigValue<List<? extends String>> COMMANDES_CARTE;
   public static final ForgeConfigSpec.BooleanValue DIAG_AUTO;
   public static final ForgeConfigSpec.IntValue DIAG_SEUIL_MS;
   public static final ForgeConfigSpec.BooleanValue DIAG_ANNONCER;
   public static final ForgeConfigSpec.ConfigValue<List<? extends String>> RECHARGER_COMMANDES;
   public static final ForgeConfigSpec.IntValue REDEMARRAGE_CODE;
   public static final ForgeConfigSpec.IntValue TICS_ALEATOIRES;
   /** Gamerule randomTickSpeed de chaque monde (-1 : ne pas toucher), relue avec les réglages (TicsAleatoires du serveur). */
   public static volatile int ticsAleatoires = 0;
   /** Tronçons forcés (/forceload) de chaque monde retirés au démarrage (TronconsForces du serveur, 02/11). */
   public static final ForgeConfigSpec.BooleanValue RETIRER_TRONCONS_FORCES;
   /** Eau qui gèle et neige qui s'entasse dans les biomes froids (19/11, GelNeigeMixin de la partie serveur). */
   public static final ForgeConfigSpec.BooleanValue GEL_EAU;
   public static final ForgeConfigSpec.BooleanValue NEIGE_AU_SOL;
   public static volatile boolean gelEau = false, neigeAuSol = false;
   /** Meubles, conteneurs et véhicules en version légère vus de loin (24/12) : décidé par le serveur, lu chez le joueur ({@code Legers}). */
   public static final ForgeConfigSpec.BooleanValue MEUBLES_LEGERS;
   public static volatile boolean meublesLegers = true;
   public static final ForgeConfigSpec.DoubleValue FAIM_FACTEUR;
   /** Vitesse de la faim, relue avec les réglages (FaimMixin de la partie serveur). */
   public static volatile float faimFacteur = 0.35F;
   // Vie qui remonte (04/11) : lus par la partie serveur seulement (survie.RegenLente)
   public static final ForgeConfigSpec.ConfigValue<String> REGEN_MODE;
   public static final ForgeConfigSpec.DoubleValue REGEN_PV;
   public static final ForgeConfigSpec.IntValue REGEN_INTERVALLE_S;
   public static final ForgeConfigSpec.IntValue REGEN_FAIM_MIN;
   public static final ForgeConfigSpec.IntValue REGEN_APRES_DEGATS_S;
   public static final ForgeConfigSpec.DoubleValue REGEN_FATIGUE_PAR_PV;
   public static volatile String regenMode = "lente";
   public static volatile float regenPv = 2F, regenFatigueParPv = 6F;
   public static volatile int regenIntervalleS = 10, regenFaimMin = 18, regenApresDegatsS = 10;
   // Bruits de pas (03/11) : lus par la partie serveur seulement (PasEntendus) ; ce fichier n'est jamais envoyé aux joueurs
   public static final ForgeConfigSpec.BooleanValue PAS_ACTIF;
   public static final ForgeConfigSpec.IntValue PAS_PORTEE;
   public static final ForgeConfigSpec.DoubleValue PAS_VOLUME_JOUEURS;
   public static final ForgeConfigSpec.DoubleValue PAS_VOLUME_MONSTRES;
   public static final ForgeConfigSpec.DoubleValue PAS_DOUCEUR;
   /** Pas des autres joueurs et des monstres réglés par le serveur, relu avec les réglages. */
   public static volatile boolean pasActif = true;
   /** Distance (blocs) jusqu'à laquelle on entend le pas d'un autre joueur. */
   public static volatile int pasPortee = 24;
   /** Volume du pas d'un autre joueur, tout près, par rapport à Minecraft. */
   public static volatile float pasVolumeJoueurs = 1.3F;
   /** Volume du pas d'un monstre par rapport à avant (sa distance ne change pas). */
   public static volatile float pasVolumeMonstres = 1.0F;
   /** Baisse du pas d'un autre joueur avec la distance : 1 - (d / portée) ^ douceur (1 : en ligne droite comme Minecraft). */
   public static volatile float pasDouceur = 1.2F;
   public static final ForgeConfigSpec.BooleanValue SUCCES_ACTIFS;
   /** Succès de Minecraft suivis, relu avec les réglages (SuccesMixin de la partie serveur). */
   public static volatile boolean succesActifs = false;
   public static final ForgeConfigSpec.BooleanValue LEVEL_DAT_FOND;
   /** level.dat compressé et écrit à côté du fil serveur, relu avec les réglages (LevelDatFond de la partie serveur). */
   public static volatile boolean levelDatEnFond = true;
   public static final ForgeConfigSpec.ConfigValue<List<? extends String>> MONDES_SANS_SPAWN;
   public static final List<String> MONDES_SANS_SPAWN_DEFAUT = List.of("crac:tuto", "heraliz_clashwar:arenes", "heralisz:spawn");
   public static final ForgeConfigSpec.BooleanValue SPAWN_JAMAIS_PREPARE;
   /** Zone de départ des mondes de mondes_sans_spawn jamais préparée (ni au démarrage, ni par /setworldspawn). */
   public static volatile boolean spawnJamaisPrepare = true;
   // « Minecraft allégé » (01/11) : chaque réglage coupe une optimisation des mixins serveur (heraliz_noyau_allege.mixins.json)
   public static final ForgeConfigSpec.BooleanValue JOUEURS_PROCHES_GRILLE;
   /** Joueurs proches des tronçons (apparitions, tics aléatoires) cherchés dans une grille faite une fois par tick. */
   public static volatile boolean joueursProchesGrille = true;
   public static final ForgeConfigSpec.BooleanValue PORTEE_SUIVI_RAPIDE;
   /** Portée de suivi d'une entité sans passager calculée sans parcourir ses passagers (aucun objet créé). */
   public static volatile boolean porteeSuiviRapide = true;
   public static final ForgeConfigSpec.BooleanValue ENTITES_PAR_TRONCON;
   /** Entités d'un tronçon envoyé à un joueur cherchées dans un index par tronçon au lieu de toutes les entités du monde. */
   public static volatile boolean entitesParTroncon = true;
   public static final ForgeConfigSpec.BooleanValue PAQUETS_TRONCONS_PARTAGES;
   /** Paquet d'un tronçon fabriqué une fois par tick et redonné aux joueurs qui le reçoivent dans ce tick. */
   public static volatile boolean paquetsTronconsPartages = true;
   public static final ForgeConfigSpec.BooleanValue ENVOIS_GROUPES;
   /** Paquets d'un joueur poussés ensemble vers internet au lieu d'un par un (23/12 ; coupé tant qu'il n'est pas essayé). */
   public static volatile boolean envoisGroupes = false;
   // « Minecraft allégé », étape 2 (01/11)
   public static final ForgeConfigSpec.BooleanValue SUIVI_PAR_TRONCON;
   /** Suivi des entités par les joueurs : seules les entités proches (index par case) ou déjà vues sont jugées. */
   public static volatile boolean suiviParTroncon = true;
   public static final ForgeConfigSpec.BooleanValue SUIVI_VOIR_RAPIDE;
   /** Test de Bukkit (canSee) du suivi lu directement quand le joueur n'a aucune visibilité inversée. */
   public static volatile boolean suiviVoirRapide = true;
   public static final ForgeConfigSpec.BooleanValue TRONCONS_SANS_TICKET;
   /** Tronçon déjà complet rendu par getChunk sans ticket UNKNOWN (comme Paper). */
   public static volatile boolean tronconsSansTicket = true;
   public static final ForgeConfigSpec.BooleanValue TRONCONS_ACTIFS_LISTE;
   /** tickChunks parcourt la liste des tronçons qui peuvent tourner au lieu de tous les tronçons chargés. */
   public static volatile boolean tronconsActifsListe = true;
   public static final ForgeConfigSpec.BooleanValue MENUS_UNE_COMPARAISON;
   /** broadcastChanges : la 2e comparaison d'une case est sautée quand elle repose la même question que la 1re. */
   public static volatile boolean menusUneComparaison = true;
   public static final ForgeConfigSpec.BooleanValue HAUTEURS_SANS_BALAYAGE;
   /** Lecture d'un tronçon : aucun relevé de hauteur à refaire = pas de parcours des colonnes pour rien. */
   public static volatile boolean hauteursSansBalayage = true;
   public static final ForgeConfigSpec.BooleanValue SAUVEGARDES_ETALEES;
   /** Sauvegarde au fil de l'eau : une tranche des tronçons chargés par tick au lieu de tous. */
   public static volatile boolean sauvegardesEtalees = true;
   public static final ForgeConfigSpec.BooleanValue MELANGE_SI_APPARITIONS;
   /** tickChunks : la liste des tronçons qui tournent n'est mélangée que si des créatures peuvent apparaître. */
   public static volatile boolean melangeSiApparitions = true;
   // Lenteurs du 18-19/11 (audit, points C1 à C9, F2, F5, F7) : lus par la partie serveur seulement
   public static final ForgeConfigSpec.BooleanValue ARRIVEES_PRECHARGEES;
   /** Téléportations de nos mods (api.Arrivees) faites quand l'arrivée est chargée (3 s au plus). */
   public static volatile boolean arriveesPrechargees = true;
   public static final ForgeConfigSpec.BooleanValue TP_PRECHARGE;
   /** /tp de Minecraft d'un joueur vers une arrivée pas chargée : fait par api.Arrivees. */
   public static volatile boolean tpPrecharge = true;
   public static final ForgeConfigSpec.BooleanValue MOUVEMENTS_TRONCONS_PRETS;
   /** Mouvement d'un joueur vers un tronçon pas encore complet refusé (renvoi à sa place, comme Paper). */
   public static volatile boolean mouvementsTronconsPrets = true;
   public static final ForgeConfigSpec.IntValue DECHARGEMENTS_FORCES;
   /** Au-delà de 2 000 tronçons à décharger : au plus autant de déchargements forcés par tick (0 : règle de Minecraft). */
   public static volatile int dechargementsForces = 50;
   public static final ForgeConfigSpec.BooleanValue REGISTRES_EN_MEMOIRE;
   /** Partie « fml » de level.dat et réglages de génération gardés d'une sauvegarde à l'autre. */
   public static volatile boolean registresEnMemoire = true;
   public static final ForgeConfigSpec.BooleanValue TRONCONS_INTACTS;
   /** Tronçon relu du disque, ou quitté par un joueur, sans avoir changé : pas réécrit. */
   public static volatile boolean tronconsIntacts = true;
   public static final ForgeConfigSpec.BooleanValue DONNEES_EN_FOND;
   /** Fichiers data/ des mondes (SavedData) : copiés sur le fil serveur, compressés et écrits en fond. */
   public static volatile boolean donneesEnFond = true;
   public static final ForgeConfigSpec.BooleanValue JOUEURS_ETALES;
   /** Sauvegarde automatique : joueurs écrits quelques-uns par tick pendant 5 s. */
   public static volatile boolean joueursEtales = true;
   public static final ForgeConfigSpec.BooleanValue ENTITES_ETALEES;
   /** Sauvegarde automatique : entités des tronçons écrites par tranches pendant 5 s. */
   public static volatile boolean entitesEtalees = true;
   public static final ForgeConfigSpec.BooleanValue CLASSES_PRECHARGEES;
   /** Classes de nos mods chargées à l'avance, sur un fil à part, après le démarrage. */
   public static volatile boolean classesPrechargees = true;
   public static final ForgeConfigSpec.ConfigValue<List<? extends String>> PLUGINS_PRECHAUFFES;
   // Audit du tick (20/11) : lus par la partie serveur seulement (mixins de heraliz_noyau_allege.mixins.json)
   public static final ForgeConfigSpec.IntValue TRONCONS_TRANCHES;
   /** tickChunks « au repos » : chaque tronçon qui tourne vu une fois tous les N ticks (1 : à chaque tick, comme Minecraft). */
   public static volatile int tronconsTranches = 20;
   public static final ForgeConfigSpec.BooleanValue APPARITIONS_SANS_RELEVE;
   /** Relevé des créatures pour les apparitions naturelles sauté quand doMobSpawning est à faux. */
   public static volatile boolean apparitionsSansReleve = true;
   public static final ForgeConfigSpec.BooleanValue TICKETS_A_ECHEANCE;
   /** Revue des tickets de chargement sautée tant qu'aucun ticket ne peut avoir fini son temps. */
   public static volatile boolean ticketsAEcheance = true;
   public static final ForgeConfigSpec.BooleanValue PERMISSIONS_SANS_PILE;
   /** Mohist : pile d'appels pas relevée à chaque permission refusée quand son journal de débogage est coupé. */
   public static volatile boolean permissionsSansPile = true;
   public static final ForgeConfigSpec.BooleanValue LISTE_COMMANDES_UNE_FOIS;
   /** Liste des commandes ni refaite ni renvoyée à chaque réapparition et changement de monde. */
   public static volatile boolean listeCommandesUneFois = true;
   public static final ForgeConfigSpec.ConfigValue<List<? extends String>> POI_SANS_RELECTURE;
   public static final List<String> POI_SANS_RELECTURE_DEFAUT = List.of("minecraft:overworld");
   /** Mondes dont les points d'intérêt ne sont pas relus (disque) à la lecture de chaque tronçon. */
   public static volatile java.util.Set<String> poiSansRelecture = java.util.Set.copyOf(POI_SANS_RELECTURE_DEFAUT);
   public static final List<String> PLUGINS_PRECHAUFFES_DEFAUT = List.of("WorldEdit", "WorldGuard", "WorldGuardExtraFlags", "LuckPerms", "AuthMe", "LiteBans");
   public static final ForgeConfigSpec.IntValue DIAG_RELEVES_DES_MS;
   /** Le veilleur du diagnostic relève la pile dès ce temps de tick (ms), seul un tick plus long que le seuil fait un rapport. */
   public static volatile int diagRelevesDesMs = 50;
   public static final ForgeConfigSpec.IntValue DIAG_CALME_DEMARRAGE_S;
   /** Après le démarrage : ticks longs notés à part (diag/demarrage-…), sans alerte, pendant ce temps (s). */
   public static volatile int diagCalmeDemarrageS = 180;

   /**
    * Commandes en plus jouées par /recharger : vide (02/11, audit point 36). Les modules HeraliZ inscrivent eux-mêmes leur
    * relecture ({@link fr.heraliz.noyau.api.Rechargements}) : leurs anciennes sous-commandes (quete recharger, heraliz
    * reload, casino reload, armurier recharger...) n'existent plus, armurier recharger comprise.
    */
   public static final List<String> RECHARGER_DEFAUT = List.of();

   // 02/11 (audit, points 34 et 36) : liste des commandes allégée (~500 noms dans le panneau du Fondateur, ~1 000 dans le chat)
   public static final ForgeConfigSpec.ConfigValue<List<? extends String>> COMMANDES_RETIREES;
   public static final ForgeConfigSpec.ConfigValue<List<? extends String>> COMMANDES_CACHEES;
   /**
    * Commandes des mods des autres auteurs et de Minecraft qui ne servent pas ici, retirées pour de bon (console comprise).
    * Gardées (nos outils, le banc, les scripts de capture et le site s'en servent) : tp, gamemode, time, kill, give, clear,
    * effect, summon, gamerule, weather, difficulty, execute, fill, setblock, item, damage, stop, msg, tell, w, me, say,
    * forge, config... ; /curios est seulement cachée (/wipe tape « curios clear »).
    */
   public static final List<String> RETIREES_DEFAUT = List.of(
         // mods des autres auteurs : /kiwi dev_env_rules tue toutes les entités chargées et met keepInventory (audit point 34)
         "tacz", "kiwi", "coro", "modernfix", "mfsrc", "ywzj_vehicle", "matmossettings", "tctcoresettings",
         // Minecraft
         "debug", "jfr", "perf", "datapack", "function", "schedule", "trigger", "return", "bossbar", "team", "teammsg", "tm",
         "advancement", "recipe", "fillbiome", "place", "forceload", "spreadplayers", "ride", "loot", "seed",
         "defaultgamemode", "setidletimeout", "experience", "xp", "enchant", "attribute");
   /**
    * Noms cachés de la liste des commandes (complétion du chat, panneau du staff) mais toujours utilisables si on les tape :
    * autres noms d'une même commande (WorldEdit, LiteBans, AuthMe, WorldGuard, LuckPerms, KauriVPN, Bukkit) et commandes
    * de plugins sans usage ici. Lu dans les jars des plugins le 02/11 (plugin.yml, annotations de WorldEdit et WorldGuard).
    */
   public static final List<String> CACHEES_DEFAUT = List.of(
         // mods : /curios reste pour /wipe (curios clear), doublon de /inspecter pour le staff
         "curios",
         // Bukkit, Spigot
         "about", "ver", "pl", "timings",
         // AuthMe : autres noms ; email (aucun serveur de mail), verification, unregister, logout (audit point 32)
         "log", "2fa", "changepass", "cp", "email", "verification", "unregister", "unreg", "logout",
         // LuckPerms, KauriVPN (antivpn), ConsoleSpamFix (console seulement)
         "perm", "perms", "permission", "permissions", "kaurivpn", "kvpn", "vpn", "avpn", "csf",
         // WorldGuard
         "regions", ";", "stoplag", "haltactivity", "slay", "stack",
         // LiteBans : autres noms (le staff peut toujours taper /namehist...)
         "lban", "lmute", "lwarn", "lkick", "lipban", "banip", "ban-ip", "tempipban", "tempbanip", "iptempban", "lipmute",
         "muteip", "tempipmute", "tempmuteip", "iptempmute", "lunban", "unbanip", "ipunban", "tempunban", "pardon", "pardonip",
         "pardon-ip", "lunmute", "tempunmute", "unmuteip", "ipunmute", "lunwarn", "removewarnings", "rmwarnings", "rmwarn",
         "ltempban", "tban", "tmpban", "ltempmute", "lcheckban", "chkban", "lcheckmute", "chkmute", "lcheckwarn", "chkwarn",
         "lbanlist", "listbans", "lmutelist", "listmutes", "lwarnlist", "listwarns", "lhistory", "hist", "lwarnings",
         "checkwarn", "warnlist", "listwarn", "warninglist", "listwarnings", "lprunehistory", "lstaffhistory", "lshistory",
         "staffhist", "shist", "shistory", "lstaffrollback", "liphistory", "iphist", "lnamehistory", "namehist", "luuid",
         "lgeoip", "geo", "ldupeip", "alts", "checkalts", "listalts", "lipreport", "llockdown", "lbans",
         // LiteBans : commandes sans usage ici
         "ipmute", "checkmute", "mutelist", "prunehistory", "staffrollback", "lockdown", "geoip", "lastuuid", "ipreport",
         // WorldEdit : autres noms (« /re » = //re...)
         "biomels", "/gmask", "/toggleplace", "/searchitem", "/l", "/search", "/gen", "/g", "/genbiome", "/gb", "/undo",
         "/redo", "/clearhistory", "!", "asc", "desc", "j", "/re", "/rep", "/middle", "/outline", "/desel", "/deselect",
         "/restore", "unbind", "/selwand", "/navwand", "flood", "/lrbuild", ",", "/material", "/fixlava", "/fixwater",
         "/removeabove", "/removebelow", "/removenear", "/replacenear", "/snow", "/thaw", "/green", "/ex", "/ext",
         "/extinguish", "ex", "ext", "rem", "rement", "/calc", "/eval", "/evaluate", "/solve", "schem", "/schematic",
         "/schem", "snap", "pickaxe", "sp", "br", "/brush", "/br", "we",
         // WorldEdit : sauvegardes (aucun dossier réglé) et scripts (rien d'installé)
         "snapshot", "restore", "cs", ".s");

   /** Réglages relus : la partie serveur met à jour ses listes de commandes. */
   public static final Crochet<Void> APPLIQUES = new Crochet<>();

   static {
      ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
      b.push("combat");
      TAG_COMBAT_S = b.comment("Duree du tag de combat en secondes (degats infliges ou recus d'un autre joueur)")
            .defineInRange("tag_secondes", 15, 1, 300);
      MORT_DECONNEXION = b.comment("Deconnexion pendant le tag de combat = mort (le corps reste ; jamais a l'arret du serveur ni dans le monde du spawn)")
            .define("mort_deconnexion", true);
      REFUS_COMMANDES = b.comment("Refuser au joueur tague (ou a terre) toute commande absente de commandes_permises_combat")
            .define("refus_commandes", true);
      OPS_EXEMPTES = b.comment("Les operateurs (niveau 2) tagues gardent toutes leurs commandes")
            .define("operateurs_exemptes", false);
      COMMANDES_COMBAT = b.comment("Seules commandes permises au joueur tague ou a terre (racine en minuscules, sans / ni espace de noms)")
            .defineListAllowEmpty(List.of("commandes_permises_combat"), () -> COMMANDES_COMBAT_DEFAUT, o -> o instanceof String);
      b.pop();
      b.push("carte");
      CARTE_ACTIF = b.comment("Sur la carte (minecraft:overworld), en survie ou aventure, hors staff (niveau 2) : refuser toute commande absente de commandes_permises")
            .define("actif", true);
      COMMANDES_CARTE = b.comment("Seules commandes permises sur la carte (racine en minuscules, sans / ni espace de noms)")
            .defineListAllowEmpty(List.of("commandes_permises"), () -> COMMANDES_CARTE_DEFAUT, o -> o instanceof String);
      b.pop();
      b.push("diag");
      DIAG_AUTO = b.comment("Rapport automatique à chaque blocage du serveur (/diag, 24/10). Ne coûte rien tant que tout va bien :",
            "un fil surveille la durée du tick et ne relève la pile du serveur que pendant un tick trop long.")
            .define("auto", true);
      DIAG_SEUIL_MS = b.comment("Durée d'un tick (en ms) à partir de laquelle on parle de blocage. Un tick normal : 50 ms au plus.")
            .defineInRange("seuil_ms", 250, 60, 60000);
      DIAG_ANNONCER = b.comment("Prévenir les opérateurs connectés (niveau 4) à chaque blocage, dans le chat (une fois par 30 s au plus).")
            .define("annoncer", true);
      DIAG_RELEVES_DES_MS = b.comment("Relevés de la pile (19/11, audit des lenteurs) : le veilleur commence à relever la pile du serveur dès que le tick",
            "dure plus que ce temps (ms), pour que le rapport décrive le blocage depuis son début (avant : seulement après seuil_ms, 2 ou",
            "3 relevés pris à la fin d'un tick de 114 ms). Seul un tick plus long que seuil_ms fait un rapport ; les relevés d'un tick",
            "plus court sont jetés. Une valeur plus grande que seuil_ms : comme avant (relevés après le seuil).")
            .defineInRange("releves_des_ms", 50, 10, 60000);
      DIAG_CALME_DEMARRAGE_S = b.comment("Démarrage du serveur (19/11) : pendant ce temps (secondes) après « Done », les ticks longs (classes et données",
            "lues pour la première fois) ne sont pas des alertes : ni message aux opérateurs, ni ligne « [diag] blocage » ; ils sont",
            "écrits dans le journal (« [diag] démarrage ») et dans diag/demarrage-<date>.txt. 0 : alertes dès le démarrage.")
            .defineInRange("calme_demarrage_s", 180, 0, 3600);
      b.pop();
      b.push("recharger");
      RECHARGER_COMMANDES = b.comment("/recharger [module] relit les données de tous les modules (ou d'un seul), sans redémarrer ni déconnecter",
            "personne : quêtes, marchands, recycleur, caisses, casino, raretés, tables de loot, saison, territoires, clans, hérals,",
            "Purge, coffres des bases, zones dangereuses, ClashWar, événements, dégâts des armes, modpack officiel de l'anticheat",
            "(02/11 : chaque module s'inscrit lui-même ; leurs sous-commandes « recharger » n'existent plus). Ici : commandes EN PLUS",
            "jouées ensuite (vide par défaut). Les réglages en .toml ne comptent qu'au redémarrage.")
            .defineListAllowEmpty(List.of("commandes"), () -> RECHARGER_DEFAUT, o -> o instanceof String);
      b.pop();
      b.push("commandes");
      COMMANDES_RETIREES = b.comment("Commandes retirées pour de bon (02/11) : Minecraft et mods, console comprise (racine en minuscules, sans /",
            "ni espace de noms). Appliqué au démarrage ; une commande enlevée de la liste ne revient",
            "qu'au redémarrage. Jamais une commande de plugin (Bukkit) : celles-là, voir cachees.")
            .defineListAllowEmpty(List.of("retirees"), () -> RETIREES_DEFAUT, o -> o instanceof String);
      COMMANDES_CACHEES = b.comment("Noms cachés de la liste des commandes (complétion du chat, panneau du staff), toujours utilisables si on les",
            "tape (02/11) : autres noms des plugins (WorldEdit, LiteBans...) et commandes sans usage. Serveur Bukkit (Mohist)",
            "seulement ; relu à chaque envoi de la liste (connexion, changement de droits).")
            .defineListAllowEmpty(List.of("cachees"), () -> CACHEES_DEFAUT, o -> o instanceof String);
      b.pop();
      b.push("survie");
      FAIM_FACTEUR = b.comment("Vitesse de la faim (25/10) : la fatigue de Minecraft (course, sauts, coups, vie qui remonte) est",
            "multipliée par ce nombre. 1 : comme Minecraft ; 0,35 (28/10) : la barre de faim dure environ trois fois plus longtemps.")
            .defineInRange("faim_facteur", 0.35, 0.1, 2.0);
      REGEN_MODE = b.comment("Vie qui remonte toute seule (04/11, choix du propriétaire : « on récupère nos PV très vite »). « lente » : la",
            "récupération de Minecraft est coupée (règle naturalRegeneration à false, posée par le serveur) et remplacée par la",
            "nôtre, réglée ci-dessous ; « coupee » : aucune récupération, seulement les soins ; « minecraft » : comme Minecraft (le",
            "ventre plein et la saturation rendent 1 cœur par seconde). Compte au redémarrage.")
            .define("regeneration", "lente", o -> o instanceof String s && (s.equals("lente") || s.equals("coupee") || s.equals("minecraft")));
      REGEN_PV = b.comment("Mode « lente » : vie rendue à chaque palier (en PV : 2 = 1 cœur).")
            .defineInRange("regen_pv", 2.0, 0.5, 20.0);
      REGEN_INTERVALLE_S = b.comment("Mode « lente » : secondes entre deux paliers.")
            .defineInRange("regen_intervalle_s", 10, 1, 300);
      REGEN_FAIM_MIN = b.comment("Mode « lente » : barre de faim minimale (sur 20) pour que la vie remonte (Minecraft : 18).")
            .defineInRange("regen_faim_min", 18, 0, 20);
      REGEN_APRES_DEGATS_S = b.comment("Mode « lente » : secondes sans prendre de dégâts avant que la vie recommence à remonter ; jamais",
            "en combat (tag de combat) ni à terre.")
            .defineInRange("regen_apres_degats_s", 10, 0, 300);
      REGEN_FATIGUE_PAR_PV = b.comment("Mode « lente » : fatigue ajoutée par PV rendu (Minecraft : 6), multipliée par faim_facteur.")
            .defineInRange("regen_fatigue_par_pv", 6.0, 0.0, 40.0);
      b.pop();
      b.push("pas");
      PAS_ACTIF = b.comment("Bruits de pas (03/11, retour du propriétaire : « on n'entend pas assez les pas des ennemis »). Le pas d'un joueur",
            "est joué par son propre jeu pour lui-même (jamais touché ici) et envoyé par le serveur aux AUTRES joueurs ; celui d'un",
            "zombie est envoyé par le serveur à tous. true = réglages ci-dessous ; false : comme Minecraft (pas d'un autre joueur",
            "entendu à 16 blocs au plus).")
            .define("actif", true);
      PAS_PORTEE = b.comment("Distance (blocs) jusqu'à laquelle on entend le pas d'un autre joueur, de moins en moins fort avec la",
            "distance (Minecraft : 16). Un joueur accroupi reste silencieux, comme dans Minecraft. Vanish du staff respecté.")
            .defineInRange("portee_joueurs", 24, 8, 64);
      PAS_VOLUME_JOUEURS = b.comment("Volume du pas d'un autre joueur tout près, par rapport à Minecraft (1 : comme Minecraft ; 1,3 (03/11,",
            "choix du propriétaire : « un peu mieux », 2 était trop fort)). Ses propres pas ne changent pas.")
            .defineInRange("volume_joueurs", 1.3, 0.25, 4.0);
      PAS_DOUCEUR = b.comment("Baisse du pas d'un autre joueur avec la distance : volume x (1 - (distance / portee_joueurs) ^ douceur).",
            "1 : en ligne droite, comme Minecraft ; plus grand : baisse plus douce au début, plus rapide vers la fin. 1,2 : à 8 blocs",
            "environ deux fois plus fort que Minecraft, à 16 blocs comme Minecraft à 8, plus rien à 24.")
            .defineInRange("douceur", 1.2, 0.5, 3.0);
      PAS_VOLUME_MONSTRES = b.comment("Volume du pas des zombies et des autres monstres, par rapport à avant (1 : comme avant, soit la moitié",
            "de Minecraft, réglée le 24/10 dans le pack de ressources des joueurs ; 2 : comme Minecraft ; 03/11, choix du",
            "propriétaire : 1). Leur distance ne change pas : 11 blocs pour les zombies.")
            .defineInRange("volume_monstres", 1.0, 0.25, 4.0);
      b.pop();
      b.push("succes");
      SUCCES_ACTIFS = b.comment("Succès (« progrès ») de Minecraft (27/10, perf) : false = ni suivis ni enregistrés. Ils étaient vérifiés à",
            "chaque changement d'inventaire (chaque tir de TaCZ), environ 1 % du serveur à 90 joueurs, et ne servent pas ici (quêtes,",
            "saison et statistiques sont à part ; notifications déjà cachées chez les joueurs). Relu à l'arrivée de chaque joueur.")
            .define("actifs", false);
      b.pop();
      b.push("perf");
      LEVEL_DAT_FOND = b.comment("level.dat (27/10) : true = compressé et écrit à côté du fil serveur à chaque sauvegarde automatique (son",
            "contenu est toujours relevé par Minecraft) ; à l'arrêt du serveur, écrit tout de suite. false : comme Minecraft.")
            .define("level_dat_en_fond", true);
      MONDES_SANS_SPAWN = b.comment("Mondes dont la zone de départ (2 209 tronçons gardés chargés par Mohist, même sans personne) est",
            "libérée après le démarrage (27/10) : ils se chargent quand un joueur y va. Jamais la carte (réapparitions sans lit).",
            "02/11 : crac:bases retiré (ancien monde des bases fermé, plus créé) ; à remettre ici s'il est rouvert. 02/11 : le monde",
            "du spawn (heralisz:spawn) ajouté ; ses deux points d'arrivée (réveil, /spawn) restent gardés par leurs propres tickets.")
            .defineListAllowEmpty(List.of("mondes_sans_spawn"), () -> MONDES_SANS_SPAWN_DEFAUT, o -> o instanceof String);
      SPAWN_JAMAIS_PREPARE = b.comment("Mondes de mondes_sans_spawn (01/11) : true = leur zone de départ n'est même plus préparée au démarrage",
            "(Mohist chargeait encore 441 tronçons par monde, voire les générait, avant de les libérer) ni remise par /setworldspawn.",
            "false : libérée seulement après le démarrage, comme avant. La carte garde la sienne (réapparitions sans lit).")
            .define("spawn_jamais_prepare", true);
      JOUEURS_PROCHES_GRILLE = b.comment("Minecraft allégé (01/11) : à chaque tick, Minecraft cherche pour chaque tronçon actif s'il y a un joueur",
            "(non spectateur) à moins de 128 blocs, en parcourant TOUS les joueurs du monde. true = les joueurs sont rangés une fois",
            "par tick dans une grille de 128 blocs et seuls les voisins sont regardés (même réponse, même règle que Minecraft et",
            "Mohist, mob-spawn-range de spigot.yml compris). false : comme Minecraft.")
            .define("joueurs_proches_grille", true);
      PORTEE_SUIVI_RAPIDE = b.comment("Minecraft allégé (01/11) : la portée de suivi d'une entité (à quelle distance les joueurs la voient) était",
            "calculée pour chaque entité, chaque joueur qui bouge et chaque tick en parcourant ses passagers par un flux Java",
            "(une dizaine d'objets créés à chaque fois). true = sans passager, la boucle ne parcourt rien et ne crée rien (même",
            "portée). false : comme Minecraft.")
            .define("portee_suivi_rapide", true);
      ENTITES_PAR_TRONCON = b.comment("Minecraft allégé (01/11) : pour chaque tronçon envoyé à un joueur, Minecraft parcourait TOUTES les entités",
            "suivies du monde pour trouver celles du tronçon (~170 tronçons x 4 000 entités à chaque arrivée). true = un index par",
            "tronçon, refait dès qu'une entité change de tronçon, apparaît ou disparaît (mêmes entités, même ordre). false : comme",
            "Minecraft.")
            .define("entites_par_troncon", true);
      PAQUETS_TRONCONS_PARTAGES = b.comment("Minecraft allégé (01/11) : quand plusieurs joueurs reçoivent le même tronçon dans le même tick (groupe",
            "extrait ou téléporté ensemble), son paquet n'est fabriqué qu'une fois (mêmes octets ; oublié dès qu'un bloc, une entité",
            "de bloc, la lumière ou les biomes du tronçon changent). false : un paquet par joueur, comme Minecraft.")
            .define("paquets_troncons_partages", true);
      ENVOIS_GROUPES = b.comment("Réseau (23/12) : Minecraft pousse chaque paquet tout seul vers internet (12 octets utiles, environ 66 d'enveloppe).",
            "true = les paquets déjà en file pour un joueur partent ensemble (regroupeur livré avec Netty : mêmes paquets, même",
            "ordre ; Paper le fait par défaut). Pris en compte au redémarrage. false : comme Minecraft.")
            .define("envois_groupes", false);
      SUIVI_PAR_TRONCON = b.comment("Minecraft allégé, étape 2 (01/11) : à chaque paquet de mouvement d'un joueur, Minecraft juge TOUTES les entités",
            "suivies du monde pour lui (77 ms par tick au banc à 150 joueurs, surtout les balles de TaCZ). true = seules celles des",
            "cases de 32 blocs à portée et celles qu'il voit déjà sont jugées, avec la décision de Minecraft refaite à l'identique",
            "(vanish, anti-ESP de Spartan, passagers, spectateurs compris) ; pareil pour une entité ou un joueur qui change de",
            "section. Une paire sur 8 192 est rejugée par Minecraft, et tout est comparé à Minecraft toutes les 60 s : un écart",
            "coupe jusqu'au redémarrage. false : comme Minecraft.")
            .define("suivi_par_troncon", true);
      SUIVI_VOIR_RAPIDE = b.comment("Minecraft allégé, étape 2 (01/11) : test de Bukkit « ce joueur peut-il voir cette entité ? » (vanish), posé par",
            "Mohist pour chaque entité à portée. true = pour un joueur à qui aucun plugin ne cache ni ne montre d'entité, la réponse",
            "est lue directement sur l'entité (même réponse ; le vrai test sinon, et une fois sur 4 096 pour comparer). false : le",
            "vrai test de Bukkit à chaque fois.")
            .define("suivi_voir_rapide", true);
      TRONCONS_SANS_TICKET = b.comment("Minecraft allégé, étape 2 (01/11) : un tronçon déjà complet demandé sur le fil du serveur (getChunk) est rendu",
            "tel quel, sans le ticket « unknown » d'un tick que Minecraft pose à chaque fois (comme Paper ; même tronçon rendu).",
            "Seule différence : un tronçon que plus rien ne tient (aucun joueur, aucun autre ticket) redescend 1 à 2 ticks plus",
            "tôt. false : comme Minecraft.")
            .define("troncons_sans_ticket", true);
      TRONCONS_ACTIFS_LISTE = b.comment("Minecraft allégé, étape 2 (01/11) : à chaque tick, Minecraft parcourt TOUS les tronçons chargés (~23 000) pour",
            "trouver ceux qui tournent. true = liste des tronçons qui peuvent tourner, tenue à jour quand leur niveau change (mêmes",
            "tronçons, Minecraft les mélange ensuite au hasard comme avant ; comparée à Minecraft toutes les 60 s). false : comme",
            "Minecraft.")
            .define("troncons_actifs_liste", true);
      MENUS_UNE_COMPARAISON = b.comment("Minecraft allégé, étape 2 (01/11) : à chaque tick, Minecraft compare deux fois chaque case du menu ouvert de",
            "chaque joueur à ses copies (NBT complet des armes, sacs, armures). true = quand les deux copies sont le même objet et",
            "que la 1re comparaison a dit « pareil », la 2e (la même question) est sautée. false : comme Minecraft.")
            .define("menus_une_comparaison", true);
      HAUTEURS_SANS_BALAYAGE = b.comment("Chargement d'un tronçon (11/11) : quand aucun relevé de hauteur ne manque dans le tronçon lu, Minecraft",
            "parcourt quand même ses 256 colonnes pour ne rien noter (10 à 25 % du temps de lecture sur la carte construite).",
            "true = rien à refaire, rien de parcouru (même résultat). false : comme Minecraft.")
            .define("hauteurs_sans_balayage", true);
      SAUVEGARDES_ETALEES = b.comment("Sauvegarde au fil de l'eau (11/11) : à chaque tick, Minecraft passe en revue TOUS les tronçons chargés pour écrire",
            "ceux qui ont changé (8 ms par tick à 100 joueurs). true = une tranche d'un vingtième par tick, en reprenant où le tick",
            "d'avant s'est arrêté : chaque tronçon est regardé une fois par seconde, mêmes écritures (20 par tick au plus). La",
            "sauvegarde automatique, les déchargements et l'arrêt regardent toujours tout. false : comme Minecraft.")
            .define("sauvegardes_etalees", true);
      MELANGE_SI_APPARITIONS = b.comment("Tronçons qui tournent (11/11) : Minecraft mélange leur liste à chaque tick, pour les apparitions naturelles de",
            "créatures. true = pas de mélange dans un monde où la règle doMobSpawning est à faux (rien n'apparaît : l'ordre ne",
            "sert à rien). false : mélange à chaque tick, comme Minecraft.")
            .define("melange_si_apparitions", true);
      ARRIVEES_PRECHARGEES = b.comment("Téléportations de nos mods (19/11, audit des lenteurs) : warps, extraction, /tpa, éjection du casino, sortie des salles",
            "à carte, ClashWar... passent par le noyau : l'arrivée est demandée à Minecraft (5 x 5 tronçons lus en tâche de fond) et le",
            "joueur part dès que les 3 x 3 tronçons autour du point sont prêts, 3 s au plus (avant : 0,4 à 2,5 s de gel pour tout le",
            "serveur quand l'arrivée n'était pas chargée). false : tout de suite, comme avant.")
            .define("arrivees_prechargees", true);
      TP_PRECHARGE = b.comment("/tp de Minecraft (19/11, staff) : un joueur envoyé vers une arrivée pas encore chargée part dès qu'elle est prête",
            "(3 s au plus) ; le message de Minecraft part tout de suite, un bandeau prévient celui qui a tapé la commande. Arrivée",
            "déjà chargée : tout de suite, comme avant. false : comme Minecraft.")
            .define("tp_precharge", true);
      MOUVEMENTS_TRONCONS_PRETS = b.comment("Mouvements (19/11, comme le réglage prevent-moving-into-unloaded-chunks de Paper) : un joueur qui avance vers un",
            "tronçon encore en lecture (vol rapide du staff, effets de vitesse) est renvoyé à sa place, comme pour « moved too",
            "quickly », au lieu de faire attendre ce tronçon par tout le serveur. Marche normale : jamais (les tronçons sont prêts",
            "bien avant). false : comme Minecraft.")
            .define("mouvements_troncons_prets", true);
      DECHARGEMENTS_FORCES = b.comment("Grands déchargements (19/11) : au-delà de 2 000 tronçons à décharger (après WorldEdit, après le départ d'une grande",
            "zone), Minecraft décharge et écrit tout l'excédent dans le même tick, sans regarder le temps (1,4 et 2 s de gel le 19/11).",
            "Ici : au plus ce nombre de déchargements forcés par tick, en plus de ceux que le temps libre permet (comme Minecraft) ;",
            "le reste suit aux ticks suivants. Au-delà de 20 000 en attente (mémoire) : règle de Minecraft. 0 : règle de Minecraft.")
            .defineInRange("dechargements_forces_par_tick", 50, 0, 100000);
      REGISTRES_EN_MEMOIRE = b.comment("Sauvegarde automatique (19/11) : la partie « fml » de level.dat (registres de Forge, des dizaines de milliers",
            "d'identifiants) et les réglages de génération des mondes étaient refaits à chaque sauvegarde, alors qu'ils ne changent",
            "plus une fois le serveur démarré. true = faits à la première sauvegarde, puis resservis tels quels (même contenu).",
            "false : refaits à chaque fois, comme Forge.")
            .define("registres_en_memoire", true);
      TRONCONS_INTACTS = b.comment("Tronçons relus et jamais changés (23/12, audit avant l'ouverture) : Minecraft marque « à écrire » chaque tronçon qu'il",
            "vient de lire, et réécrit donc tout le bord de la zone de chaque joueur (plus de 1 000 tronçons autour d'une arrivée",
            "isolée) sans que rien n'ait bougé ; Mohist fait pareil de la rangée de tronçons qu'un joueur laisse derrière lui à",
            "chaque pas de 16 blocs. true = pas marqué dans ces deux cas (le second : terrain seul, sans coffre, machine ni pièce de",
            "base) ; le premier vrai changement (bloc, coffre, lumière) le marque comme avant. false : comme Minecraft et Mohist.")
            .define("troncons_intacts", true);
      DONNEES_EN_FOND = b.comment("Fichiers data/ des mondes (19/11) : données de Minecraft, des mods et des nôtres qui n'ont pas leur propre écriture",
            "(territoires, corps, recycleurs, récolte, casino...). Leur contenu est relevé puis copié sur le fil du serveur ; la",
            "compression et l'écriture (fichier à côté puis remplacement) partent sur l'écrivain en fond du noyau. Pendant l'arrêt :",
            "tout de suite, après les écritures en file. false : écrits sur le fil du serveur, comme Minecraft.")
            .define("donnees_en_fond", true);
      JOUEURS_ETALES = b.comment("Sauvegarde automatique des joueurs (19/11) : Minecraft écrivait TOUS les joueurs connectés dans le même tick",
            "(265 à 325 ms à 20-30 bots le 25/10). true = quelques-uns par tick pendant 5 s ; un joueur qui a un coffre ou un autre",
            "menu ouvert est écrit tout de suite (échange en cours), un joueur qui se déconnecte est écrit par Minecraft. /save-all,",
            "l'arrêt et Bukkit écrivent toujours tout. false : comme Minecraft.")
            .define("joueurs_etales", true);
      ENTITES_ETALEES = b.comment("Sauvegarde automatique des entités (19/11) : Minecraft remettait en NBT toutes les entités de tous les tronçons",
            "chargés dans le même tick (zombies, corps, véhicules...). true = par tranches pendant 5 s (comme la sauvegarde étalée",
            "des tronçons de Paper). /save-all flush et l'arrêt écrivent toujours tout. false : comme Minecraft.")
            .define("entites_etalees", true);
      CLASSES_PRECHARGEES = b.comment("Démarrage (19/11) : les classes de nos mods sont lues et préparées à l'avance sur un fil à part, dès le lancement du",
            "serveur, sans être lancées : la première ouverture d'un écran, le premier tournoi ou la première connexion ne les lisent",
            "plus sur le fil du serveur. Jamais les mods des autres auteurs. false : lues à leur première utilisation.")
            .define("classes_prechargees", true);
      PLUGINS_PRECHAUFFES = b.comment("Démarrage (19/11) : classes de ces plugins lues à l'avance, par le chargeur du plugin, sur un fil à part, 20 s après",
            "« Done » : Mohist les traduit alors avant l'arrivée des joueurs (1,4 s de gel à la première connexion, 0,2 à 0,8 s au",
            "premier WorldEdit, le 18/11). Liste vide : rien.")
            .defineListAllowEmpty(List.of("plugins_prechauffes"), () -> PLUGINS_PRECHAUFFES_DEFAUT, o -> o instanceof String);
      TRONCONS_TRANCHES = b.comment("Tronçons qui tournent (20/11, audit du tick : 7,8 ms par tick à 100 joueurs) : à chaque tick, Minecraft passe sur chaque",
            "tronçon autour des joueurs (temps passé, tics de blocs, foudre, glace, neige). Quand rien ne peut y arriver (tics aléatoires",
            "à 0, doMobSpawning à faux, pas de pluie, gel_eau à false), seul compte le temps passé par les joueurs (difficulté locale) :",
            "chaque tronçon n'est alors vu qu'une fois tous les N ticks, avec N ticks de temps d'un coup (même total). Les blocs changés",
            "partent toujours aux joueurs à chaque tick. Dès qu'il pleut ou qu'une règle change : chaque tick, comme Minecraft.",
            "1 : chaque tick, comme Minecraft.")
            .defineInRange("troncons_tranches", 20, 1, 200);
      APPARITIONS_SANS_RELEVE = b.comment("Apparitions naturelles (20/11, audit du tick : 0,7 ms par tick à 100 joueurs) : à chaque tick, Minecraft compte toutes",
            "les créatures du monde et cherche les joueurs proches de chaque monstre, pour ses apparitions naturelles. true = sauté dans",
            "un monde où la règle doMobSpawning est à faux (rien n'apparaît : le compte ne sert à rien ; les zombies viennent du",
            "peuplement). false : à chaque tick, comme Minecraft.")
            .define("apparitions_sans_releve", true);
      TICKETS_A_ECHEANCE = b.comment("Tickets de chargement (20/11, audit du tick : 0,5 ms par tick à 100 joueurs) : à chaque tick, Minecraft passe en revue",
            "tous les tickets du monde (un par tronçon vu par un joueur) pour retirer ceux qui ont fini leur temps, alors que presque",
            "aucun n'a de durée. true = revue faite seulement au tick où un ticket peut avoir fini (mêmes tickets retirés, au même",
            "tick). false : à chaque tick, comme Minecraft.")
            .define("tickets_a_echeance", true);
      PERMISSIONS_SANS_PILE = b.comment("Permissions refusées (20/11, audit du tick) : Mohist 916 relève toute la pile d'appels à chaque permission refusée",
            "à un joueur (35 à 60 ms par mort, /spawn, extraction ou changement de monde : liste des commandes renvoyée), pour un",
            "journal de débogage coupé ici (permissions.debug.console de mohist.yml). true = pile pas relevée tant que ce journal est",
            "coupé (les builds de Mohist d'après le 20/07/2025 font pareil). false : comme Mohist 916.")
            .define("permissions_sans_pile", true);
      LISTE_COMMANDES_UNE_FOIS = b.comment("Liste des commandes (23/12, audit avant l'ouverture) : Minecraft la refait et la renvoie au joueur à chaque",
            "réapparition et à chaque changement de monde (un tiers environ d'une connexion, une bonne part des 50 à 63 ms d'un /spawn sur",
            "le serveur en ligne), alors que son jeu la garde. true = envoyée une fois par connexion (et à chaque changement de",
            "grade ou de Purge) ; les opérateurs la reçoivent toujours. false : comme Minecraft.")
            .define("liste_commandes_une_fois", true);
      POI_SANS_RELECTURE = b.comment("Points d'intérêt (20/11, audit du tick ; mesurés depuis le 19/11) : à la lecture de chaque tronçon, Minecraft relit sur",
            "le disque, EN ATTENDANT sur le fil du serveur, les « points d'intérêt » de chaque étage (lits et postes des villageois,",
            "ruches, portails, paratonnerres) pour les comparer aux blocs (Ptero : jusqu'à 26 ms pour un tronçon ; banc : 84 ms).",
            "Aucun de nos mods ne s'en sert, et la carte n'a ni villageois, ni abeilles, ni portails. Mondes de cette liste : pas",
            "de relecture (les points d'intérêt gardés ne changent pas). Liste vide : comme Minecraft partout.")
            .defineListAllowEmpty(List.of("poi_sans_relecture"), () -> POI_SANS_RELECTURE_DEFAUT, o -> o instanceof String);
      b.pop();
      b.push("monde");
      TICS_ALEATOIRES = b.comment("Tics aléatoires (01/11, choix du propriétaire : carte figée) : gamerule randomTickSpeed de CHAQUE monde, réglée",
            "au chargement du monde (mondes créés plus tard compris) et après le démarrage, par l'API du jeu",
            "comme /gamerule. 0 : plus aucun tic aléatoire (herbe, feuilles, neige, glace, cultures, lave… ne changent plus seuls) ;",
            "3 : valeur de Minecraft ; -1 : ne pas toucher (la valeur déjà enregistrée dans le monde reste).")
            .defineInRange("tics_aleatoires", 0, -1, 4096);
      RETIRER_TRONCONS_FORCES = b.comment("Tronçons forcés (02/11) : true = au démarrage, une fois, tous les tronçons forcés de chaque monde sont",
            "retirés par l'API du jeu, comme « /forceload remove all » (commande retirée, voir [commandes] retirees), et le journal",
            "dit combien et où. Les 13 laissés sur la carte par les scripts de pose des décors du 24/10 y gardaient chargés à vie",
            "environ 2 000 tronçons, même serveur vide. Aucun de nos mods n'en pose ; les tickets des autres mods (Forge) et des",
            "plugins ne sont pas touchés. false : on n'y touche pas.")
            .define("retirer_troncons_forces", true);
      GEL_EAU = b.comment("Eau qui gèle (19/11, retour du propriétaire : « dans l'arctique l'eau gèle ») : dans un biome froid, Minecraft change",
            "en glace l'eau au bord d'un plan d'eau, puis la glace gagne de proche en proche, près des joueurs, même avec",
            "tics_aleatoires = 0 (ce n'est pas un tic aléatoire). false : l'eau ne gèle jamais (la carte est construite à la main) ;",
            "true : comme Minecraft. La glace déjà formée reste : la remettre en eau à la main (WorldEdit).")
            .define("gel_eau", false);
      NEIGE_AU_SOL = b.comment("Neige qui s'entasse (19/11) : quand il neige dans un biome froid, Minecraft pose des couches de neige sur le sol",
            "et les blocs. false : la neige tombe mais ne s'entasse plus ; true : comme Minecraft.")
            .define("neige_au_sol", false);
      b.pop();
      b.push("affichage");
      MEUBLES_LEGERS = b.comment("Meubles, conteneurs et véhicules vus de loin (24/12), chez tous les joueurs : true = version légère (même allure, dix fois moins",
            "de dessin) au-delà de 24 blocs ou derrière un mur ; false = en entier à toute distance, comme avant le 24/12 : à mettre si un",
            "meuble disparaît, clignote ou se voit changer. Arbres, herbes et petits décors ne changent pas. Compte au redémarrage du",
            "serveur ; chaque joueur le reçoit à sa connexion. Chez un seul joueur : /legers non (tout en entier).")
            .define("meubles_legers", true);
      b.pop();
      b.push("redemarrage");
      REDEMARRAGE_CODE = b.comment("/redemarrage : code de sortie de Java à la fin (0 : arrêt normal ; une valeur autre que 0 fait",
            "redémarrer le serveur par le panel si son redémarrage après plantage est activé). Sinon : tâche « restart » du panel.")
            .defineInRange("code_sortie", 0, 0, 255);
      b.pop();
      SPEC = b.build();
   }

   static void enregistrer(IEventBus modBus) {
      ModLoadingContext.get().registerConfig(ModConfig.Type.SERVER, SPEC, "heraliz_noyau-server.toml");
      modBus.addListener((ModConfigEvent.Loading e) -> appliquer(e.getConfig()));
      modBus.addListener((ModConfigEvent.Reloading e) -> appliquer(e.getConfig()));
   }

   private static void appliquer(ModConfig c) {
      if (c.getSpec() != SPEC) return;
      CombatTag.dureeMs(TAG_COMBAT_S.get() * 1000L);
      faimFacteur = (float) (double) FAIM_FACTEUR.get();
      regenMode = REGEN_MODE.get();
      regenPv = (float) (double) REGEN_PV.get();
      regenIntervalleS = REGEN_INTERVALLE_S.get();
      regenFaimMin = REGEN_FAIM_MIN.get();
      regenApresDegatsS = REGEN_APRES_DEGATS_S.get();
      regenFatigueParPv = (float) (double) REGEN_FATIGUE_PAR_PV.get();
      pasActif = PAS_ACTIF.get();
      pasPortee = PAS_PORTEE.get();
      pasVolumeJoueurs = (float) (double) PAS_VOLUME_JOUEURS.get();
      pasVolumeMonstres = (float) (double) PAS_VOLUME_MONSTRES.get();
      pasDouceur = (float) (double) PAS_DOUCEUR.get();
      succesActifs = SUCCES_ACTIFS.get();
      levelDatEnFond = LEVEL_DAT_FOND.get();
      spawnJamaisPrepare = SPAWN_JAMAIS_PREPARE.get();
      joueursProchesGrille = JOUEURS_PROCHES_GRILLE.get();
      porteeSuiviRapide = PORTEE_SUIVI_RAPIDE.get();
      entitesParTroncon = ENTITES_PAR_TRONCON.get();
      paquetsTronconsPartages = PAQUETS_TRONCONS_PARTAGES.get();
      envoisGroupes = ENVOIS_GROUPES.get();
      suiviParTroncon = SUIVI_PAR_TRONCON.get();
      suiviVoirRapide = SUIVI_VOIR_RAPIDE.get();
      tronconsSansTicket = TRONCONS_SANS_TICKET.get();
      tronconsActifsListe = TRONCONS_ACTIFS_LISTE.get();
      menusUneComparaison = MENUS_UNE_COMPARAISON.get();
      hauteursSansBalayage = HAUTEURS_SANS_BALAYAGE.get();
      sauvegardesEtalees = SAUVEGARDES_ETALEES.get();
      melangeSiApparitions = MELANGE_SI_APPARITIONS.get();
      arriveesPrechargees = ARRIVEES_PRECHARGEES.get();
      tpPrecharge = TP_PRECHARGE.get();
      mouvementsTronconsPrets = MOUVEMENTS_TRONCONS_PRETS.get();
      dechargementsForces = DECHARGEMENTS_FORCES.get();
      registresEnMemoire = REGISTRES_EN_MEMOIRE.get();
      tronconsIntacts = TRONCONS_INTACTS.get();
      donneesEnFond = DONNEES_EN_FOND.get();
      joueursEtales = JOUEURS_ETALES.get();
      entitesEtalees = ENTITES_ETALEES.get();
      classesPrechargees = CLASSES_PRECHARGEES.get();
      tronconsTranches = TRONCONS_TRANCHES.get();
      apparitionsSansReleve = APPARITIONS_SANS_RELEVE.get();
      ticketsAEcheance = TICKETS_A_ECHEANCE.get();
      permissionsSansPile = PERMISSIONS_SANS_PILE.get();
      listeCommandesUneFois = LISTE_COMMANDES_UNE_FOIS.get();
      poiSansRelecture = java.util.Set.copyOf(POI_SANS_RELECTURE.get());
      diagRelevesDesMs = DIAG_RELEVES_DES_MS.get();
      diagCalmeDemarrageS = DIAG_CALME_DEMARRAGE_S.get();
      ticsAleatoires = TICS_ALEATOIRES.get();
      gelEau = GEL_EAU.get();
      neigeAuSol = NEIGE_AU_SOL.get();
      meublesLegers = MEUBLES_LEGERS.get();
      if (APPLIQUES.branche()) APPLIQUES.accept(null);
   }

   /** Valeur d'un réglage, ou la valeur par défaut si les réglages ne sont pas encore chargés. */
   public static boolean vrai(ForgeConfigSpec.BooleanValue v, boolean defaut) {
      try {
         return v.get();
      } catch (IllegalStateException e) {
         return defaut;
      }
   }

   /** Valeur d'une liste de réglages, ou {@code defaut} si les réglages ne sont pas encore chargés. */
   public static List<? extends String> liste(ForgeConfigSpec.ConfigValue<List<? extends String>> v, List<String> defaut) {
      try {
         return v.get();
      } catch (IllegalStateException e) {
         return defaut;
      }
   }
}
