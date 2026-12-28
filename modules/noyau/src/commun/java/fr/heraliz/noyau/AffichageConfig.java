package fr.heraliz.noyau;

import net.minecraftforge.common.ForgeConfigSpec;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.fml.ModLoadingContext;
import net.minecraftforge.fml.config.ModConfig;
import net.minecraftforge.fml.event.config.ModConfigEvent;

/**
 * Réglages d'affichage que le serveur impose à tous les joueurs (24/12), pour revenir en arrière sans nouvelle version. Petit fichier à part,
 * {@code heraliz_affichage-server.toml}, ENVOYÉ à chaque joueur à sa connexion : {@code heraliz_noyau-server.toml} et
 * {@code heralisz_utils-server.toml} ne partent jamais chez eux ({@code serveur/ReglagesGardes}), un réglage d'affichage écrit là-bas n'aurait aucun
 * effet. Ne jamais ajouter ce fichier à la liste de {@code ReglagesGardes}, et n'y mettre que ce que le jeu du joueur doit savoir.
 */
public final class AffichageConfig {
   public static final String FICHIER = "heraliz_affichage-server.toml";
   private static final ForgeConfigSpec SPEC;
   private static final ForgeConfigSpec.BooleanValue MEUBLES_LEGERS;
   private static final ForgeConfigSpec.BooleanValue ARBRES_NOUVEAUX;
   private static final ForgeConfigSpec.BooleanValue FACES_SELON_HEURE, COULEURS_FRANCHES, VENT_FEUILLAGES, EAU_VIVANTE, CIEL_DU_SOIR, FACES_PLEINES, MORCEAUX_CACHES, ZOMBIES_FONDU, ZOMBIES_NOUVEAUX;
   private static final ForgeConfigSpec.DoubleValue CLARTE_JOUR;
   private static final ForgeConfigSpec.BooleanValue FOULE_GROUPEE;
   private static final ForgeConfigSpec.BooleanValue FUMEE_DEMI;
   private static final ForgeConfigSpec.BooleanValue TABLEAU_VEHICULES;
   private static final ForgeConfigSpec.EnumValue<Noms> NOMS_CARTE;
   private static final ForgeConfigSpec.BooleanValue JAUGES_A_BORD;
   private static final ForgeConfigSpec.BooleanValue MONTER_ARME_EN_MAIN;

   static {
      ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
      b.comment("Affichage chez tous les joueurs. Compte au redémarrage du serveur ; chaque joueur le reçoit à sa connexion.").push("affichage");
      MEUBLES_LEGERS = b.comment("Meubles, conteneurs et véhicules vus de loin (24/12) : true = version légère (même allure, dix fois moins de dessin)",
            "au-delà de 40 blocs ou derrière un mur ; false = en entier à toute distance, comme avant le 24/12 : à mettre si un meuble",
            "disparaît, clignote ou se voit changer. Arbres, herbes et petits décors ne changent pas. Chez un seul joueur : /legers non",
            "(tout en entier).")
            .define("meubles_legers", true);
      ARBRES_NOUVEAUX = b.comment("Arbres en blocs (spawn exclu) : true = vraies branches et feuilles ajourées (24/12) ; false = portillons et cubes de",
            "feuilles d'avant. Seul le dessin change, jamais les blocs. Chez un seul joueur : /arbres anciens.")
            .define("arbres_nouveaux", true);
      FACES_SELON_HEURE = b.comment("Lumière du terrain, des joueurs et des zombies (26/12), sans calque ni calcul par point : true = les murs tournés vers le soleil sont",
            "plus clairs et dorés, ceux d'en face un peu plus froids ; false = même ombre toute la journée, comme avant. La nuit et sous la pluie, rien ne",
            "change. Chez un seul joueur : /lumiere faces non.")
            .define("faces_selon_heure", true);
      COULEURS_FRANCHES = b.comment("Couleurs un peu plus franches le jour, les mêmes pour le terrain et pour les joueurs (26/12) ; false = comme avant. Chez un seul joueur :",
            "/lumiere couleurs non. Si faces, couleurs, vent et eau sont à false, le terrain reprend le programme de dessin d'origine : à faire si le sol ou les",
            "arbres disparaissent, clignotent ou changent de couleur chez quelqu'un.")
            .define("couleurs_franches", true);
      CLARTE_JOUR = b.comment("Clarté du plein jour dehors (28/12, demande du propriétaire : « trop éclairé ») : 1.0 = comme avant ; 0.85 = 15 % plus sombre au soleil, un peu",
            "moins à l'ombre. La nuit, les intérieurs et la lumière des lampes ne changent pas ; terrain, joueurs et zombies ensemble, donc sans avantage.")
            .defineInRange("clarte_jour", 0.85, 0.6, 1.0);
      VENT_FEUILLAGES = b.comment("Vent dans les feuillages, les fourrés et les herbes (26/12) ; false = immobiles, comme avant. Chez un seul joueur : /lumiere vent non.")
            .define("vent_feuillages", true);
      EAU_VIVANTE = b.comment("Eau vivante (26/12) : elle reflète le ciel, s'assombrit avec la profondeur, scintille au soleil et écume au bord ; false = l'eau bleue unie",
            "d'avant. Le dessin seulement : on y nage et on y coule pareil. Chez un seul joueur : /lumiere eau non.")
            .define("eau_vivante", true);
      CIEL_DU_SOIR = b.comment("Lever et coucher du soleil (26/12) : or, rose et violet, nuages éclairés par le soleil ; false = le ciel d'avant à ces heures. Le bas du",
            "ciel et la brume ne changent pas. Chez un seul joueur : /lumiere ciel non.")
            .define("ciel_du_soir", true);
      FACES_PLEINES = b.comment("Images par seconde (26/12) : les faces sans trou des arbres et des meubles (troncs, planches) sont dessinées avec le terrain plein, plus vite ;",
            "même image. false = comme avant : à essayer si un meuble ou un tronc s'affiche mal. Chez un seul joueur : /lumiere pleines non.")
            .define("faces_pleines", true);
      ZOMBIES_FONDU = b.comment("Zombies (26/12) : true = un zombie qui entre dans la distance d'affichage (48 blocs) apparaît en fondu sur une demi-seconde au lieu de",
            "surgir d'un coup, surtout dans une lunette ; false = comme avant.")
            .define("zombies_fondu", true);
      ZOMBIES_NOUVEAUX = b.comment("Zombies (28/12) : true = la famille du 28/12 (os et côtes visibles, 28 tenues, morceaux qui partent sous les balles) ; false = les zombies",
            "d'avant (corps de joueur), pour tout le monde : à mettre si un zombie s'affiche mal ou si les images par seconde baissent. Les règles du",
            "démembrement (heraliz_zombies-server.toml) ne changent pas. Chez un seul joueur : /zombiesvus anciens.")
            .define("zombies_nouveaux", true);
      MORCEAUX_CACHES = b.comment("Images par seconde en ville (26/12) : les morceaux de carte entièrement cachés derrière des murs pleins ne sont plus envoyés à la carte",
            "graphique ; même image (prouvé en jeu : ci_fps26_5.json, ci_fps26_6.json), et rien n'est caché à moins de 32 blocs. false = tout est envoyé, comme",
            "avant : à mettre si un bout de mur, de sol ou d'immeuble disparaît. Chez un seul joueur : /lumiere caches non.")
            .define("morceaux_caches", true);
      FOULE_GROUPEE = b.comment("Foule (24/12) : true = les tenues, les corps, les ombres et les noms de tous les joueurs partent ensemble à la carte graphique, les",
            "plus proches d'abord (même image) ; false = joueur par joueur, comme Minecraft : à mettre si une tenue disparaît, clignote ou se",
            "voit à travers ce qui devrait la cacher.")
            .define("foule_groupee", true);
      FUMEE_DEMI = b.comment("Images par seconde dans un écran de fumée ou un nuage de gaz (26/12) : quand ils couvrent beaucoup d'écran, ils sont peints dans une image",
            "deux fois plus petite puis reposés ; même image, ils cachent autant. false = peints en entier, comme avant : à mettre si la fumée clignote, manque",
            "ou bave autour des joueurs. Une carte graphique qui ne sait pas le faire revient seule au dessin normal.")
            .define("fumee_demi", true);
      TABLEAU_VEHICULES = b.comment("À bord d'un véhicule : true = notre tableau de bord (24/12) ; false = l'affichage vert d'origine du mod des véhicules.")
            .define("tableau_vehicules", true);
      NOMS_CARTE = b.comment("Ce qui flotte au-dessus des têtes sur la carte de loot (24/12). Au spawn, au casino, dans les arènes et le tutoriel, rien ne change jamais.",
            "Le nom d'un joueur à plus de 2 blocs est déjà caché partout par geckolib222 (contenu ArkaniaZ) : cette clé ne le remontre pas.",
            "\"TOUS\" = rien de plus ; \"CLAN\" = à moins de 2 blocs, seulement le nom des membres de son clan et de son groupe vocal ; \"AUCUN\" = aucun nom.",
            "Avec \"CLAN\" et \"AUCUN\", le losange du clan et l'icône de voix d'un joueur caché derrière un obstacle ne se voient plus, ni l'icône",
            "« voix coupée » d'un inconnu (sinon visible jusqu'à 48 blocs). Le staff en spectateur ou en créatif voit tout.")
            .defineEnum("noms_carte", Noms.TOUS);
      JAUGES_A_BORD = b.comment("Vie, faim, armure et air à bord d'un véhicule : true = visibles comme à pied (24/12) ; false = cachés, comme le mod des véhicules le fait.")
            .define("jauges_a_bord", false);
      MONTER_ARME_EN_MAIN = b.comment("Clic droit sur un véhicule avec une arme à feu ou de mêlée en main (24/12) : false = l'arme vise ou frappe, comme avant ; true = le",
            "joueur monte (ou ouvre la portière), sauf s'il vise déjà ou s'il est accroupi. Attention : à couvert derrière une voiture, un clic droit",
            "pour viser l'assoit au volant. Dans les deux cas, la touche « Interagir avec l'arme » (O) fait monter arme en main.")
            .define("monter_arme_en_main", false);
      b.pop();
      SPEC = b.build();
   }

   /** Qui voit le nom des autres sur la carte de loot. */
   public enum Noms { TOUS, CLAN, AUCUN }

   /** Clarté du plein jour dehors : lue à chaque calcul de la table de lumière (20 fois par seconde). */
   public static volatile float clarteJour = 0.85f;
   /** Choix en cours chez le joueur : lu pour chaque meuble quand un morceau de carte se construit, jamais à chaque image. */
   public static volatile boolean meublesLegers = true;
   /** Lu une fois par image chez le joueur ({@code EnvoisGroupes}). */
   public static volatile boolean fouleGroupee = true;
   /** Notre tableau de bord des véhicules, choisi par le serveur : lu à chaque image à bord. */
   public static volatile boolean tableauVehicules = true;
   /** Lu pour chaque nom dessiné ({@code NomsCarte}). */
   public static volatile Noms nomsCarte = Noms.TOUS;
   /** Vie, faim, armure et air laissés à l'écran à bord ({@code JaugesABord}). */
   public static volatile boolean jaugesABord;
   /** Clic droit arme en main sur un véhicule : monter au lieu de viser ({@code PortesEnMain}). */
   public static volatile boolean monterArmeEnMain;

   private AffichageConfig() {}

   static void enregistrer(IEventBus modBus) {
      ModLoadingContext.get().registerConfig(ModConfig.Type.SERVER, SPEC, FICHIER);
      modBus.addListener((ModConfigEvent.Loading e) -> appliquer(e.getConfig()));
      modBus.addListener((ModConfigEvent.Reloading e) -> appliquer(e.getConfig()));
   }

   private static void appliquer(ModConfig c) {
      if (c.getSpec() != SPEC) return;
      meublesLegers = MEUBLES_LEGERS.get();
      fouleGroupee = FOULE_GROUPEE.get();
      clarteJour = CLARTE_JOUR.get().floatValue();
      tableauVehicules = TABLEAU_VEHICULES.get();
      nomsCarte = NOMS_CARTE.get();
      jaugesABord = JAUGES_A_BORD.get();
      monterArmeEnMain = MONTER_ARME_EN_MAIN.get();
   }

   /** Meubles légers permis par le serveur (true tant que rien n'est reçu). */
   public static boolean meublesLegersPermis() {
      return !SPEC.isLoaded() || MEUBLES_LEGERS.get();
   }

   /** Nouveaux arbres permis par le serveur (true tant que rien n'est reçu). */
   public static boolean arbresNouveaux() {
      return !SPEC.isLoaded() || ARBRES_NOUVEAUX.get();
   }

   /** Murs éclairés selon l'heure permis par le serveur (true tant que rien n'est reçu). */
   public static boolean facesSelonHeure() {
      return !SPEC.isLoaded() || FACES_SELON_HEURE.get();
   }

   /** Couleurs plus franches permises par le serveur (true tant que rien n'est reçu). */
   public static boolean couleursFranches() {
      return !SPEC.isLoaded() || COULEURS_FRANCHES.get();
   }

   /** Vent dans les feuillages permis par le serveur (true tant que rien n'est reçu). */
   public static boolean ventFeuillages() {
      return !SPEC.isLoaded() || VENT_FEUILLAGES.get();
   }

   /** Eau vivante permise par le serveur (true tant que rien n'est reçu). */
   public static boolean eauVivante() {
      return !SPEC.isLoaded() || EAU_VIVANTE.get();
   }

   /** Lever et coucher aux couleurs franches permis par le serveur (true tant que rien n'est reçu). */
   public static boolean cielDuSoir() {
      return !SPEC.isLoaded() || CIEL_DU_SOIR.get();
   }

   /** Zombies en fondu à leur entrée dans la distance d'affichage (faux tant que rien n'est reçu). */
   public static boolean zombiesFondu() {
      return SPEC.isLoaded() && ZOMBIES_FONDU.get();
   }

   /** Zombies du 28/12 permis par le serveur (true tant que rien n'est reçu). */
   public static boolean zombiesNouveaux() {
      return !SPEC.isLoaded() || ZOMBIES_NOUVEAUX.get();
   }

   /** Faces sans trou rangées avec le terrain plein, permis par le serveur (true tant que rien n'est reçu). */
   public static boolean facesPleines() {
      return !SPEC.isLoaded() || FACES_PLEINES.get();
   }

   /** Écran de fumée et gaz peints en demi-taille, permis par le serveur (true tant que rien n'est reçu). */
   public static boolean fumeeDemi() {
      return !SPEC.isLoaded() || FUMEE_DEMI.get();
   }

   /** Morceaux de carte cachés derrière des murs laissés de côté, permis par le serveur (false tant que rien n'est reçu). */
   public static boolean morceauxCaches() {
      return SPEC.isLoaded() && MORCEAUX_CACHES.get();
   }
}
