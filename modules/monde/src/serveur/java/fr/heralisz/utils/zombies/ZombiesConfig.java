package fr.heralisz.utils.zombies;

import net.minecraftforge.common.ForgeConfigSpec;

import java.util.List;

/** Reglages des zombies de la survie : heraliz_zombies-server.toml (voir {@link SpawnZombiesServeur}). */
public final class ZombiesConfig {
    private ZombiesConfig() {
    }

    public static final ForgeConfigSpec SPEC;
    public static final ForgeConfigSpec.BooleanValue ACTIF;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> ARCTIQUE, PRISON, MILITAIRE, CONTAMINEES, REMPLACES, MUTANTS, INTERDITS;
    public static final ForgeConfigSpec.DoubleValue PART_HAZMAT;
    public static final ForgeConfigSpec.IntValue PLAFOND_CARTE, PLAFOND_LOCAL;
    public static final ForgeConfigSpec.BooleanValue PLAFOND_PAR_ARRIVEES;
    // IA allégée (voir IaZombies)
    public static final ForgeConfigSpec.BooleanValue IA_ALLEGEE;
    public static final ForgeConfigSpec.DoubleValue IA_CHEMINS;
    // budget et partage des chemins (voir CheminsZombies), niveaux d'IA selon la distance (IaZombies)
    public static final ForgeConfigSpec.IntValue CHEMINS_BUDGET, LOD_PROCHE, LOD_MOYEN, LOD_SOMMEIL;
    public static final ForgeConfigSpec.BooleanValue CHEMINS_PARTAGE, CHEMINS_PRECIS, TERRAIN_PRECIS, CHEMINS_LEGERS, CEDER, ATTENDRE;
    public static final ForgeConfigSpec.DoubleValue RECHERCHE_LARGE, NAGE, CALCUL_MAX_MS;
    public static final ForgeConfigSpec.IntValue EAU_REFUGE;
    public static final ForgeConfigSpec.DoubleValue CHEMINS_BUDGET_MS;
    // chemin gardé vers une cible loin ou hors d'atteinte (voir NavigationZombie), Zombie Awareness (SensAwareness)
    public static final ForgeConfigSpec.IntValue CHEMIN_PRES, ATTENTE_MOYEN, ATTENTE_LOIN, ATTENTE_BLOQUE;
    public static final ForgeConfigSpec.BooleanValue AWARENESS_RAPIDE;
    // ramassage des objets au sol par les monstres (voir IaZombies.ramassage)
    public static final ForgeConfigSpec.BooleanValue RAMASSAGE;
    /** 20/11 (audit du tick) : orbes d'expérience à la mort d'un zombie HeraliZ ; relu à chaque mort. */
    public static final ForgeConfigSpec.BooleanValue XP;
    // variétés (voir VarietesZombies)
    public static final ForgeConfigSpec.BooleanValue VARIETES;
    public static final ForgeConfigSpec.DoubleValue PART_COUREURS, PART_COSTAUDS, VIE_MARCHEUR, VIE_COUREUR, VIE_COSTAUD,
            VITESSE_MARCHEUR, VITESSE_COUREUR, VITESSE_COSTAUD, DEGATS_COSTAUD;
    // peuplement (voir Peuplement et ReservesZombies)
    public static final ForgeConfigSpec.BooleanValue PEUPLEMENT, PEUPLEMENT_REGLE, PEUPLEMENT_BOTS, TEST_VUE;
    public static final ForgeConfigSpec.IntValue PEUPLEMENT_INTERVALLE, PEUPLEMENT_RETRAIT, PEUPLEMENT_MAX, SECTEUR, CAP_NATURE, CAP_VILLE,
            ESSAIS, APPARITION_MIN, APPARITION_MAX, DEVANT_MIN, AFFICHAGE, ECART_JOUEUR, ECART_INTERIEUR, VUE_PORTEE, VUE_TOUR, MAX_AUTOUR, MAX_AUTOUR_RAYON, EXTRACTION_RAYON,
            EXTRACTION_VIDE;
    public static final ForgeConfigSpec.DoubleValue PEUPLEMENT_NUIT, PEUPLEMENT_HORS_VUE, PEUPLEMENT_DEVANT, PEUPLEMENT_TICK_MAX, CHANCE_ESSAI, CAP_PAR_VALEUR,
            REGEN_NATURE, REGEN_VILLE, EXTRACTION_FACTEUR;
    // rôdeur (voir RodeurZombies)
    public static final ForgeConfigSpec.BooleanValue RODEUR;
    public static final ForgeConfigSpec.IntValue RODEUR_DELAI, RODEUR_SEJOUR, RODEUR_MIN, RODEUR_MAX, RODEUR_TRAJET, RODEUR_ENSEMBLE;
    // bruit et sang (voir StimuliZombies)
    public static final ForgeConfigSpec.BooleanValue STIMULI;
    public static final ForgeConfigSpec.IntValue STIMULUS_TIR, STIMULUS_TIR_SILENCIEUX, STIMULUS_EXPLOSION, STIMULUS_SANG, STIMULUS_MAX,
            STIMULUS_PAR_TICK;
    public static final ForgeConfigSpec.DoubleValue STIMULUS_RECHERCHE;
    // combat juste (voir JetonsAttaque et AttaquesZombiesServeur)
    public static final ForgeConfigSpec.IntValue JETONS, JETONS_FENETRE;
    public static final ForgeConfigSpec.BooleanValue ESQUIVE_SURVIE;
    // démembrement (voir DemembrementServeur)
    public static final ForgeConfigSpec.BooleanValue DEMEMBREMENT, PRECISION_CASQUE;
    public static final ForgeConfigSpec.DoubleValue SEUIL_CREUSE, SEUIL_OS, SEUIL_PARTI, USURE_FUSIL, USURE_PISTOLET, USURE_PRECISION, USURE_POMPE_PRES,
            USURE_POMPE_LOIN, POMPE_PRES, COSTAUD_BALLES, DEGATS_MEMBRE, CASQUE_BALLES, GILET_BALLES, GILET_DEGATS, SANS_TETE_CHANCE, VITESSE_BOITE,
            VITESSE_RAMPE, DEGATS_UN_BRAS, DEGATS_SANS_BRAS, DEGATS_RAMPE, VUE_DEMI_TETE;
    public static final ForgeConfigSpec.IntValue SANS_TETE_MIN, SANS_TETE_MAX;

    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        b.push("zombies");
        ACTIF = b.comment("Remplacer les zombies qui apparaissent sur la carte par les zombies HeraliZ (tenue selon l'endroit).",
                "false : zombies de Minecraft comme avant.").define("actif", true);
        REMPLACES = b.comment("Zombies de Minecraft remplaces partout sur la carte.")
                .defineListAllowEmpty("remplaces", List.of("minecraft:zombie", "minecraft:husk", "minecraft:zombie_villager"), o -> o instanceof String);
        INTERDITS = b.comment("Jamais sur la carte, d'ou qu'ils viennent (apparition, commande, oeuf, deja dans le monde) :",
                        "retires des leur arrivee. Les zombies remplaces par les zombies HeraliZ ne passent pas par la.")
                .defineListAllowEmpty("interdits", List.of("minecraft:zombie", "minecraft:husk", "minecraft:zombie_villager",
                        "minecraft:drowned"), o -> o instanceof String);
        MUTANTS = b.comment("Remplaces en plus dans l'arctique, la prison et les zones militaires (\"que des zombies arctiques\").",
                        "Un nom qui finit par :* vaut pour tout le mod.")
                .defineListAllowEmpty("remplaces_zones_fermees", List.of("mutantszombies:*"), o -> o instanceof String);
        b.comment("Villes (identifiants de config/heralisz_clans/zones.json : centre et rayon de la ville).");
        ARCTIQUE = b.comment("Seulement des zombies arctiques (aussi dans les zones « froid » de HeraliZ Decors).")
                .defineListAllowEmpty("villes_arctique", List.of("arctique"), o -> o instanceof String);
        PRISON = b.comment("Seulement des prisonniers.").defineListAllowEmpty("villes_prison", List.of("prison"), o -> o instanceof String);
        MILITAIRE = b.comment("Seulement des militaires.")
                .defineListAllowEmpty("villes_militaire", List.of("aerodrome", "silo"), o -> o instanceof String);
        CONTAMINEES = b.comment("Surtout des hazmat (aussi dans les zones « gaz » et « radiation » de HeraliZ Decors).")
                .defineListAllowEmpty("villes_contaminees", List.of("gaz", "radio"), o -> o instanceof String);
        PART_HAZMAT = b.comment("Part de hazmat dans une zone contaminee (le reste : zombies de ville).")
                .defineInRange("part_hazmat", 0.75, 0.0, 1.0);
        PLAFOND_CARTE = b.comment("Monstres au plus sur toute la carte (24/10, pour 50 joueurs : le serveur ralentit au-dela) ;",
                        "au-dela, plus aucune apparition naturelle de monstre sur la carte. 0 : pas de plafond.",
                        "Vagues des drapeaux, /summon et oeufs : jamais concernes.")
                .defineInRange("plafond_carte", 1500, 0, 100000);
        PLAFOND_LOCAL = b.comment("Monstres au plus dans un carre de 5 x 5 troncons (80 blocs) autour du point d'apparition ;",
                        "au-dela, pas d'apparition naturelle ici (plusieurs joueurs au meme endroit n'empilent plus les hordes). 0 : pas de plafond.")
                .defineInRange("plafond_local", 0, 0, 10000);
        PLAFOND_PAR_ARRIVEES = b.comment("Comptage des monstres de la carte pour ces plafonds (19/11, audit des lenteurs) : true = seulement les",
                        "monstres suivis a leur arrivee et a leur depart, et un recensement complet de la carte une fois par minute en controle ;",
                        "false = toutes les entites de la carte parcourues chaque seconde, comme avant (plus lent avec beaucoup d'entites).")
                .define("plafond_par_arrivees", true);
        IA_ALLEGEE = b.comment("IA allegee des zombies HeraliZ (24/10) : ils ne cherchent plus de village la nuit, ne cherchent plus",
                        "d'oeufs de tortue a casser, ne visent plus villageois, golems ni tortues (seulement les joueurs, et ce qui les frappe).",
                        "false : IA du zombie de Minecraft complete.").define("ia_allegee", true);
        IA_CHEMINS = b.comment("Taille maximale d'une recherche de chemin, par rapport a Minecraft (1.0). Plus petit : chemins",
                        "longs et compliques abandonnes plus tot, beaucoup moins de calcul quand un joueur est loin ou cache.")
                .defineInRange("ia_chemins", 0.5, 0.1, 1.0);
        CHEMINS_BUDGET = b.comment("Recherches de chemin des zombies HeraliZ par tick, sur tout le serveur (24/10). Au-delà, le zombie",
                        "garde son ancien chemin et réessaie un peu plus tard (Minecraft attend alors 0,75 s). 0 : pas de budget.")
                .defineInRange("chemins_budget", 40, 0, 10000);
        CHEMINS_PARTAGE = b.comment("Un zombie qui vise la même case qu'un autre, à 4 blocs de lui, dans la seconde, reprend son chemin au lieu",
                "d'en recalculer un (une horde qui suit un joueur ne calcule qu'un chemin).").define("chemins_partage", true);
        CHEMINS_PRECIS = b.comment("26/12 : un chemin repris d'un voisin est rejoint a son point le plus avance que le zombie atteint vraiment (plus",
                        "de demi-tour vers le debut du chemin, ni a travers une cloture ou un plancher), et la poursuite en ligne droite",
                        "tient compte de la largeur du corps (plus de zombie qui pousse contre un coin). false : comme avant.")
                .define("chemins_precis", true);
        TERRAIN_PRECIS = b.comment("26/12 : le chemin fait le tour des objets que Minecraft prend pour du vide (bancs, tables, barricades, conteneurs, epaves),",
                        "et le zombie saute les marches de couches de 0,625 a 0,875 bloc au lieu de rester contre la pente. false : comme avant.")
                .define("terrain_precis", true);
        CHEMINS_LEGERS = b.comment("26/12 : une recherche de chemin ne relit plus les 26 cases autour de chaque case (feu, cactus, bord de l'eau), la moitie",
                        "de son temps. Un zombie n'entre toujours ni dans le feu ni dans un cactus, mais peut passer a cote. false : comme avant.")
                .define("chemins_legers", true);
        CEDER = b.comment("26/12 : deux zombies coinces de front dans une porte se cedent le passage. false : comme avant.").define("ceder_passage", true);
        ATTENDRE = b.comment("26/12 : devant une cible hors d'atteinte (base fermee, toit), un zombie rendu au plus pres attend sur place, tourne vers elle, au lieu",
                        "de pietiner. false : comme avant.").define("attendre_au_plus_pres", true);
        RECHERCHE_LARGE = b.comment("26/12 : quand un chemin n'atteint pas sa cible, une recherche tant de fois plus large (Minecraft : 1.0), au plus une tous",
                        "les 5 ticks sur tout le serveur, dans le meme budget de temps ; son chemin sert a toute la horde. 0 : jamais (comme avant).")
                .defineInRange("recherche_large", 3.0, 0.0, 8.0);
        NAGE = b.comment("26/12 : vitesse dans l'eau (Minecraft : 1.0 ; mesure : 0,35 bloc par seconde pour un marcheur, contre 1,9 sur le sable).",
                        "Lu a l'arrivee de chaque zombie.").defineInRange("nage", 1.0, 0.1, 5.0);
        EAU_REFUGE = b.comment("26/12 : zombies arretes au bord (eteint : le proprietaire garde l'eau comme avant). Joueur dans l'eau, avec au moins tant de blocs d'eau entre le bord et lui :",
                        "les zombies l'attendent au bord. Moins loin du bord : ils y vont comme avant, tres lentement. 0 : ils entrent toujours dans l'eau.")
                .defineInRange("eau_refuge", 0, 0, 32);
        CALCUL_MAX_MS = b.comment("26/12 : une recherche de chemin s'arrete a ce temps de vrai travail (ms) et rend le meilleur bout de chemin trouve ; le zombie",
                        "le suit et cherche la suite plus tard. 0 : sans borne (comme avant).").defineInRange("calcul_max_ms", 4.0, 0.0, 50.0);
        LOD_PROCHE = b.comment("Niveaux d'IA selon le joueur le plus proche : jusqu'à lod_proche blocs, IA complète (objectifs revus tous les",
                        "3 ticks comme Minecraft, chemins complets) ; jusqu'à lod_moyen, ia_chemins ; jusqu'à lod_sommeil,",
                        "objectifs tous les 20 ticks et chemins quatre fois plus courts ; au-delà, endormi (objectifs toutes les 2 s, plus de",
                        "chemin sans cible). Sous Mohist, Spigot ne fait presque plus bouger les monstres au-delà de 24 blocs",
                        "(entity-activation-range de spigot.yml).").defineInRange("lod_proche", 16, 4, 128);
        LOD_MOYEN = b.defineInRange("lod_moyen", 40, 8, 256);
        LOD_SOMMEIL = b.defineInRange("lod_sommeil", 64, 16, 512);
        CHEMINS_BUDGET_MS = b.comment("01/11 : temps de calcul des chemins des zombies HeraliZ au plus par tick (millisecondes, tout le serveur).",
                        "Au-dela, un zombie qui en demande un garde son chemin en cours (il ne s'arrete plus) et reessaie au tick suivant.",
                        "0 : pas de limite de temps (seulement chemins_budget).")
                .defineInRange("chemins_budget_ms", 4.0, 0.0, 50.0);
        CHEMIN_PRES = b.comment("01/11 : chemin vers sa cible garde un moment au lieu d'etre recalcule (Minecraft le refait toutes les 4 a 10",
                        "ticks des que la cible a bouge d'un bloc, meme de loin, et meme quand elle est hors d'atteinte : sur un toit,",
                        "derriere un mur ou une cloture, chaque calcul parcourait toutes les cases permises pour rien).",
                        "Sous chemin_pres blocs de sa cible : comme Minecraft.").defineInRange("chemin_pres", 16, 0, 128);
        ATTENTE_MOYEN = b.comment("De chemin_pres a 24 blocs : ticks au moins entre deux calculs vers la meme cible (Minecraft : 9 a 15).")
                .defineInRange("attente_moyen", 12, 0, 200);
        ATTENTE_LOIN = b.comment("Au-dela de 24 blocs : ticks au moins entre deux calculs vers la meme cible (Minecraft : 9 a 20).")
                .defineInRange("attente_loin", 20, 0, 400);
        ATTENTE_BLOQUE = b.comment("Cible hors d'atteinte (le dernier chemin n'y arrivait pas) et toujours au meme endroit (1,5 bloc) :",
                        "ticks au moins entre deux calculs, a toute distance (Minecraft : 4 a 10).").defineInRange("attente_bloque", 20, 0, 400);
        AWARENESS_RAPIDE = b.comment("01/11 : Zombie Awareness (jar intact) cherche les sons et les odeurs seulement quand son tirage le demande",
                        "(une fois sur 10) et parmi ses seules entites de sens, au lieu de lister toutes les entites a 64 blocs a chaque fois.",
                        "Meme resultat. false : recherche du mod.").define("awareness_rapide", true);
        RAMASSAGE = b.comment("01/11 (choix du proprietaire) : false = aucun monstre ne ramasse plus les objets au sol (arme ou armure",
                        "d'un joueur mort ; une recherche d'objets en moins a chaque tick pour chacun). true : comme Minecraft (une partie",
                        "des zombies ramasse).").define("ramassage", false);
        XP = b.comment("20/11 (audit du tick) : orbes d'experience lachees par un zombie HeraliZ tue par un joueur (5 points, en 2 ou 3",
                        "orbes qui vivent jusqu'a 5 min ; au banc a 150 joueurs : ~100 orbes en meme temps, 0,8 ms par tick). L'experience",
                        "ne sert a rien d'autre qu'a la barre d'experience. true : comme Minecraft. false : aucune orbe (a decider).")
                .define("xp", true);
        b.pop();
        b.comment("Variétés des zombies HeraliZ (24/10, « des coureurs, des costauds, une belle variété, assez résistants ») :",
                "tirées à leur première arrivée, gardées ensuite. Le reste des zombies est marcheur. Les rampants restent ceux de",
                "Mutants & Zombies (un zombie rampant maison demande d'abord des rendus validés).").push("varietes");
        VARIETES = b.define("actif", true);
        PART_COUREURS = b.comment("Part de coureurs : plus rapides, moins de vie.").defineInRange("part_coureurs", 0.22, 0.0, 1.0);
        PART_COSTAUDS = b.comment("Part de costauds : beaucoup de vie, lents, frappent plus fort, peu de recul.").defineInRange("part_costauds", 0.08, 0.0, 1.0);
        VIE_MARCHEUR = b.comment("Points de vie (Minecraft : 20).").defineInRange("vie_marcheur", 30.0, 1.0, 1000.0);
        VIE_COUREUR = b.defineInRange("vie_coureur", 24.0, 1.0, 1000.0);
        VIE_COSTAUD = b.defineInRange("vie_costaud", 60.0, 1.0, 1000.0);
        VITESSE_MARCHEUR = b.comment("Vitesse (Minecraft : 0,23).").defineInRange("vitesse_marcheur", 0.23, 0.05, 1.0);
        VITESSE_COUREUR = b.defineInRange("vitesse_coureur", 0.33, 0.05, 1.0);
        VITESSE_COSTAUD = b.defineInRange("vitesse_costaud", 0.20, 0.05, 1.0);
        DEGATS_COSTAUD = b.comment("Dégâts en plus d'un costaud (Minecraft : 3 par coup).").defineInRange("degats_costaud", 1.5, 0.0, 20.0);
        b.pop();
        b.comment("Peuplement de la carte (25/10, refait : « pas obligatoirement N zombies autour de chaque joueur, une regle plus",
                "aleatoire, moins de lag, jamais un zombie qui apparait sur un joueur de nulle part »). La carte est decoupee en secteurs",
                "(carres de « secteur » blocs). Chaque secteur a une capacite (nature, ville selon sa valeur, zones de /zombies zone) et",
                "une reserve : un zombie pose prend une place de la reserve ; un zombie tue ne revient qu'apres « regen » minutes ; un",
                "zombie retire (plus personne pres de lui) rend sa place. Un groupe qui reste au meme endroit vide donc les reserves",
                "autour de lui au lieu d'etre « rempli » sans fin. A chaque passage, chaque joueur en survie ou en aventure sur la carte",
                "(ni vehicule, ni train) n'a qu'une CHANCE de faire apparaitre un zombie, loin de tout joueur, jamais a la vue d'un",
                "joueur, et en interieur seulement si personne n'est proche.").push("peuplement");
        PEUPLEMENT = b.comment("false : plus de peuplement (les zombies deja poses partent quand plus personne n'est pres d'eux).")
                .define("actif", true);
        PEUPLEMENT_INTERVALLE = b.comment("Secondes entre deux passages.").defineInRange("intervalle_secondes", 3, 1, 60);
        CHANCE_ESSAI = b.comment("Chance, a chaque passage, qu'un joueur fasse apparaitre un zombie (s'il y a de la place autour).")
                .defineInRange("chance_essai", 0.35, 0.0, 1.0);
        PEUPLEMENT_NUIT = b.comment("Multiplicateur de cette chance la nuit.").defineInRange("nuit", 1.25, 0.0, 5.0);
        SECTEUR = b.comment("Taille d'un secteur (blocs).").defineInRange("secteur", 64, 16, 512);
        CAP_NATURE = b.comment("Zombies au plus dans un secteur hors des villes.").defineInRange("capacite_nature", 2, 0, 100);
        CAP_VILLE = b.comment("Zombies au plus dans un secteur de ville (cercles de config/heralisz_clans/zones.json), plus",
                "capacite_par_valeur par point de valeur de la ville (niveau de loot, 1 a 7).").defineInRange("capacite_ville", 4, 0, 100);
        CAP_PAR_VALEUR = b.defineInRange("capacite_par_valeur", 1.0, 0.0, 20.0);
        REGEN_NATURE = b.comment("Minutes pour qu'une place de la reserve d'un secteur revienne (un zombie tue), hors des villes...")
                .defineInRange("regen_nature_minutes", 8.0, 0.1, 1440.0);
        REGEN_VILLE = b.comment("... et en ville.").defineInRange("regen_ville_minutes", 5.0, 0.1, 1440.0);
        ESSAIS = b.comment("Endroits essayes au plus a chaque fois (26/12 : etait fixe a 3). Un endroit a la vue d'un joueur ou dans un lieu plein est refuse :",
                        "plus d'essais, moins de fois sans zombie ; jamais plus d'un zombie a la fois, ni plus de places dans un lieu.").defineInRange("essais", 5, 1, 12);
        APPARITION_MIN = b.comment("Distance d'apparition au joueur qui la provoque, au moins (blocs)...").defineInRange("apparition_min", 32, 8, 128);
        APPARITION_MAX = b.comment("... et au plus (rester sous la distance de simulation).").defineInRange("apparition_max", 72, 8, 160);
        ECART_JOUEUR = b.comment("Jamais a moins de tant de blocs d'un joueur, quel qu'il soit.").defineInRange("ecart_joueur", 28, 0, 128);
        ECART_INTERIEUR = b.comment("Apparition dans un batiment (etage a l'abri) seulement si aucun joueur n'est a moins de tant de blocs.")
                .defineInRange("ecart_interieur", 40, 0, 256);
        TEST_VUE = b.comment("Jamais d'apparition a un endroit qu'un joueur voit (rayon tire depuis ses yeux vers la tete et les pieds).")
                .define("test_vue", true);
        VUE_PORTEE = b.comment("Portee du test de vue (blocs).").defineInRange("vue_portee", 54, 16, 256);
        VUE_TOUR = b.comment("26/12 : en deca de tant de blocs, jamais d'apparition a un endroit qu'un joueur verrait en tournant la tete (son jeu affiche",
                        "les zombies jusqu'a affichage : mettre deux blocs de plus). 0 : comme avant, seulement ce qu'il a devant lui.")
                .defineInRange("vue_tour", 50, 0, 96);
        PEUPLEMENT_HORS_VUE = b.comment("Part des essais faits derriere ou sur les cotes du joueur.").defineInRange("part_hors_vue", 0.8, 0.0, 1.0);
        PEUPLEMENT_DEVANT = b.comment("26/12 : part des essais faits DEVANT un joueur qui marche, la ou il va (40 degres de chaque cote), a devant_min",
                        "blocs au moins : son jeu n'affiche un zombie qu'a affichage blocs,",
                        "il ne peut donc pas le voir apparaitre. Le reste des essais : comme avant. 0 : comme avant (il les laissait derriere lui).")
                .defineInRange("part_devant", 0.6, 0.0, 1.0);
        DEVANT_MIN = b.defineInRange("devant_min", 54, 16, 160);
        AFFICHAGE = b.comment("26/12 : jusqu'a combien de blocs le jeu d'un joueur affiche les zombies du peuplement (eux seuls). 0 : comme les autres monstres,",
                        "38 blocs (spigot.yml 48, entity-broadcast-range-percentage 80 %). Plus loin : plus de paquets ; mettre aussi devant_min et vue_portee",
                        "six blocs au-dela, vue_tour deux. Au-dela de 50, le profil Performance des joueurs ne les dessine plus.")
                .defineInRange("affichage", 48, 0, 96);
        MAX_AUTOUR = b.comment("Rien de neuf si deja tant de zombies HeraliZ a moins de max_autour_rayon blocs du joueur.")
                .defineInRange("max_autour", 14, 0, 200);
        MAX_AUTOUR_RAYON = b.defineInRange("max_autour_rayon", 48, 16, 160);
        EXTRACTION_RAYON = b.comment("Pres d'une zone d'extraction ouverte (a moins de tant de blocs de son centre), la chance est",
                "multipliee par extraction_facteur, et rien de neuf a moins de extraction_vide blocs du centre. Les zombies deja la",
                "et le bruit restent le danger.").defineInRange("extraction_rayon", 64, 0, 512);
        EXTRACTION_FACTEUR = b.defineInRange("extraction_facteur", 0.3, 0.0, 1.0);
        EXTRACTION_VIDE = b.defineInRange("extraction_vide", 24, 0, 256);
        PEUPLEMENT_RETRAIT = b.comment("Un zombie du peuplement a plus de tant de blocs de tout joueur disparait (sans butin) et rend",
                "sa place a la reserve de son secteur.").defineInRange("distance_retrait", 96, 32, 512);
        PEUPLEMENT_MAX = b.comment("Zombies du peuplement au plus sur toute la carte.").defineInRange("max_total", 1000, 0, 100000);
        PEUPLEMENT_TICK_MAX = b.comment("Aucune nouvelle apparition tant que le serveur met plus de tant de millisecondes par tick",
                "(moyenne ; 50 = 20 TPS tout juste). 0 : jamais coupe.").defineInRange("tick_max_ms", 45.0, 0.0, 1000.0);
        PEUPLEMENT_REGLE = b.comment("true : rien tant que la regle doMobSpawning du monde est a false. false : peuplement quand meme",
                "(la carte de construction l'avait a false).").define("suivre_doMobSpawning", false);
        PEUPLEMENT_BOTS = b.comment("true : les bots de charge (/bots) attirent aussi des zombies.").define("bots", false);
        b.pop();
        b.comment("Rodeur (26/12, choix du proprietaire) : quand un joueur reste au meme endroit sans croiser aucun zombie, un seul de ceux deja la vient",
                "flaner pres de lui, sans le viser. Jamais un zombie de plus, ni plus fort, ni plus rapide ; jamais pour un joueur en vehicule, dans",
                "une base, une zone VIP ou pres d'une extraction ouverte.").push("rodeur");
        RODEUR = b.define("actif", true);
        RODEUR_DELAI = b.comment("Secondes sans zombie a moins de 24 blocs en vue libre avant qu'il parte.").defineInRange("sans_zombie_secondes", 150, 20, 3600);
        RODEUR_SEJOUR = b.comment("Le joueur est « reste au meme endroit » tant qu'il ne sort pas d'un cercle de tant de blocs.").defineInRange("rayon_sejour", 24, 4, 128);
        RODEUR_MIN = b.comment("Il vient a cette distance du joueur, au moins (blocs)...").defineInRange("distance_min", 12, 4, 64);
        RODEUR_MAX = b.comment("... et au plus.").defineInRange("distance_max", 16, 4, 64);
        RODEUR_TRAJET = b.comment("Secondes au plus pour venir ; apres, il redevient un zombie ordinaire.").defineInRange("trajet_max_secondes", 60, 5, 600);
        RODEUR_ENSEMBLE = b.comment("Rodeurs en route au plus en meme temps, sur toute la carte.").defineInRange("ensemble_max", 20, 0, 200);
        b.pop();
        b.comment("Bruit et sang (25/10) : tirs, explosions et joueurs blesses attirent les zombies HeraliZ proches qui n'ont pas de",
                "cible (ils vont voir). Un seul calcul au moment du bruit, jamais a chaque tick ; tirs d'un meme tireur une fois par",
                "seconde au plus.").push("stimuli");
        STIMULI = b.define("actif", true);
        STIMULUS_TIR = b.comment("Rayon (blocs) d'un tir sans silencieux.").defineInRange("tir", 80, 0, 256);
        STIMULUS_TIR_SILENCIEUX = b.comment("Rayon d'un tir avec silencieux.").defineInRange("tir_silencieux", 16, 0, 256);
        STIMULUS_EXPLOSION = b.comment("Rayon d'une explosion.").defineInRange("explosion", 96, 0, 256);
        STIMULUS_SANG = b.comment("Rayon de l'odeur du sang d'un joueur blesse (toutes les 3 s au plus par joueur). 0 : aucune (choix du proprietaire, 26/12).")
                .defineInRange("sang", 0, 0, 64);
        STIMULUS_MAX = b.comment("Zombies au plus attires par un meme bruit.").defineInRange("max_zombies", 16, 1, 200);
        STIMULUS_PAR_TICK = b.comment("01/11 : zombies lances vers un bruit au plus par tick (les autres partent aux ticks suivants, 2 s au plus ;",
                        "avant : jusqu'a max_zombies calculs de chemin dans le meme tick, plus de 10 ms par tir vu dans le journal).")
                .defineInRange("par_tick", 4, 1, 200);
        STIMULUS_RECHERCHE = b.comment("Taille de la recherche de chemin vers un bruit, par rapport a Minecraft (1.0) ; un bruit plus loin que la",
                        "portee de suivi du zombie est vise a cette portee, dans sa direction (Minecraft n'allait de toute facon pas plus loin).")
                .defineInRange("recherche", 0.25, 0.05, 1.0);
        b.pop();
        b.comment("Combat juste (25/10) : jamais une mort en une seconde sous dix coups a la fois.").push("attaques");
        JETONS = b.comment("Zombies differents au plus qui peuvent toucher un meme joueur dans la fenetre ci-dessous ; les autres",
                "attendent leur tour. 0 : pas de limite.").defineInRange("attaquants_max", 3, 0, 50);
        JETONS_FENETRE = b.comment("Fenetre (ticks ; 20 = 1 s).").defineInRange("fenetre_ticks", 30, 1, 200);
        ESQUIVE_SURVIE = b.comment("Les zombies HeraliZ frappent a la fin de leur geste, seulement si la cible est encore a portee et en vue",
                "(on peut esquiver en reculant), comme ceux de Mutants & Zombies. false : coup au contact de Minecraft.")
                .define("esquive", true);
        b.pop();
        b.comment("Démembrement (28/12) : le corps d'un zombie HeraliZ est coupé en 31 morceaux ; une balle abîme le morceau qu'elle touche, et lui seul",
                "(intact, creusé, os à nu, parti). Tout se règle ici, sans nouvelle version.").push("demembrement");
        DEMEMBREMENT = b.comment("false : les balles ne font plus que des dégâts, comme avant le 28/12 (les zombies gardent leurs blessures déjà reçues).")
                .define("actif", true);
        SEUIL_CREUSE = b.comment("Balles de fusil reçues par un morceau pour qu'il soit creusé, puis à l'os, puis parti (un marcheur ou un coureur).",
                "Le torse ne part jamais : il s'arrête à l'os.").defineInRange("balles_creuse", 1.0, 0.1, 100.0);
        SEUIL_OS = b.defineInRange("balles_os", 2.0, 0.1, 100.0);
        SEUIL_PARTI = b.defineInRange("balles_parti", 4.0, 0.1, 100.0);
        USURE_FUSIL = b.comment("Ce que vaut une balle selon l'arme (type de l'arme dans TaCZ) : fusil d'assaut, mitrailleuse et le reste.")
                .defineInRange("balle_fusil", 1.0, 0.0, 100.0);
        USURE_PISTOLET = b.comment("Pistolet et pistolet-mitrailleur : deux fois plus de balles à chaque étape.").defineInRange("balle_pistolet", 0.5, 0.0, 100.0);
        USURE_PRECISION = b.comment("Fusil de précision : un coup emporte le morceau.").defineInRange("balle_precision", 4.0, 0.0, 100.0);
        USURE_POMPE_PRES = b.comment("Fusil à pompe, chaque plomb, de près (deux plombs au même endroit l'emportent) puis de loin (il creuse seulement).")
                .defineInRange("plomb_pres", 2.0, 0.0, 100.0);
        USURE_POMPE_LOIN = b.defineInRange("plomb_loin", 0.25, 0.0, 100.0);
        POMPE_PRES = b.comment("« De près » pour un fusil à pompe : à moins de tant de blocs.").defineInRange("pompe_pres_blocs", 6.0, 0.0, 64.0);
        COSTAUD_BALLES = b.comment("Un zombie qui a plus de vie qu'un marcheur demande plus de balles à chaque étape, dans la même proportion, au plus tant de fois",
                "(le costaud, 60 points de vie : deux fois plus).").defineInRange("costaud_balles", 2.0, 1.0, 10.0);
        DEGATS_MEMBRE = b.comment("Part des dégâts d'une balle dans un bras ou une jambe (elle abîme le membre mais tue moins vite).")
                .defineInRange("degats_membre", 0.34, 0.0, 1.0);
        CASQUE_BALLES = b.comment("Casque : il prend les balles du haut de la tête ; à la tantième, il saute (cabossé dès la première).")
                .defineInRange("casque_balles", 3.0, 1.0, 100.0);
        PRECISION_CASQUE = b.comment("Un fusil de précision fait sauter le casque et touche la tête du même coup. false : le casque l'arrête aussi.")
                .define("precision_perce_casque", true);
        GILET_BALLES = b.comment("Gilet : il prend les balles de la poitrine et des côtes ; percé à cet endroit après tant de balles.")
                .defineInRange("gilet_balles", 4.0, 1.0, 100.0);
        GILET_DEGATS = b.comment("Part des dégâts d'une balle arrêtée par le gilet.").defineInRange("gilet_degats", 0.5, 0.0, 1.0);
        SANS_TETE_CHANCE = b.comment("Tête partie : chance qu'il marche encore un moment avant de tomber (jamais après un fusil de précision). 0 : jamais.")
                .defineInRange("sans_tete_chance", 0.3334, 0.0, 1.0);
        SANS_TETE_MIN = b.comment("... pendant tant de ticks au moins, et au plus (20 ticks = 1 seconde). La moindre balle le finit.")
                .defineInRange("sans_tete_ticks_min", 80, 1, 1200);
        SANS_TETE_MAX = b.defineInRange("sans_tete_ticks_max", 160, 1, 1200);
        VITESSE_BOITE = b.comment("Vitesse d'un zombie qui boite (une jambe à l'os ou un pied parti), puis d'un zombie qui rampe (une jambe partie).")
                .defineInRange("vitesse_boite", 0.5, 0.05, 1.0);
        VITESSE_RAMPE = b.defineInRange("vitesse_rampe", 0.3, 0.05, 1.0);
        DEGATS_UN_BRAS = b.comment("Dégâts de ses coups : un bras parti, les deux, et quand il rampe (se multiplient).").defineInRange("degats_un_bras", 0.5, 0.0, 1.0);
        DEGATS_SANS_BRAS = b.defineInRange("degats_sans_bras", 0.25, 0.0, 1.0);
        DEGATS_RAMPE = b.defineInRange("degats_rampe", 0.5, 0.0, 1.0);
        VUE_DEMI_TETE = b.comment("Distance à laquelle il suit sa cible quand la moitié de la tête est partie (1.0 : comme avant).")
                .defineInRange("vue_demi_tete", 0.5, 0.1, 1.0);
        b.pop();
        SPEC = b.build();
    }
}
