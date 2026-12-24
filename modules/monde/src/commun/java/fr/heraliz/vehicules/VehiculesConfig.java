package fr.heraliz.vehicules;

import net.minecraftforge.common.ForgeConfigSpec;

import java.util.List;

/**
 * Réglages serveur ({@code serverconfig/heraliz_vehicules-server.toml} du monde). {@code coffre_retire},
 * {@code pv_pourcent}, {@code passagers_proteges}, {@code balles_traversent}, {@code sortie_sure},
 * {@code sortie_vitesse_max_kmh} et {@code arret_sans_conducteur} sont appliqués par la partie serveur
 * ({@code CoffreRetire}, {@code PointsDeVie}, {@code Passagers}, {@code SortieSure}, {@code SortieVitesse},
 * {@code ArretSansConducteur}) ; la section {@code physique} par {@code Stabilite} (mixins serveur sur le moteur de
 * Limitless Vehicle).
 */
public final class VehiculesConfig {
    public static final ForgeConfigSpec SPEC;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> DIMENSIONS_INTERDITES;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> DIMENSIONS_SANS_POSE;
    public static final ForgeConfigSpec.BooleanValue REFUS_EN_COMBAT;
    public static final ForgeConfigSpec.BooleanValue PROTEGER_BLOCS;
    public static final ForgeConfigSpec.BooleanValue COFFRE_RETIRE;
    public static final ForgeConfigSpec.IntValue PV_POURCENT;
    public static final ForgeConfigSpec.BooleanValue PASSAGERS_PROTEGES;
    public static final ForgeConfigSpec.BooleanValue BALLES_TRAVERSENT;
    public static final ForgeConfigSpec.BooleanValue SORTIE_SURE;
    public static final ForgeConfigSpec.IntValue SORTIE_VITESSE_MAX_KMH;
    public static final ForgeConfigSpec.BooleanValue ARRET_SANS_CONDUCTEUR;
    public static final ForgeConfigSpec.BooleanValue PHYSIQUE_STABLE;
    public static final ForgeConfigSpec.BooleanValue ROUES_AU_SOL;
    public static final ForgeConfigSpec.DoubleValue INERTIE;
    public static final ForgeConfigSpec.DoubleValue BASCULE_MAX;
    public static final ForgeConfigSpec.DoubleValue ROTATION_MAX;
    public static final ForgeConfigSpec.DoubleValue MONTEE_MAX;
    public static final ForgeConfigSpec.DoubleValue PETITE_MARCHE;
    public static final ForgeConfigSpec.DoubleValue ADHERENCE;
    public static final ForgeConfigSpec.DoubleValue BRAQUAGE_MIN;
    public static final ForgeConfigSpec.BooleanValue APPARITION_ACTIVE;
    public static final ForgeConfigSpec.IntValue APPARITION_MAX;
    public static final ForgeConfigSpec.IntValue APPARITION_INTERVALLE;
    public static final ForgeConfigSpec.DoubleValue APPARITION_ESSENCE;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> APPARITION_VEHICULES;
    public static final ForgeConfigSpec.ConfigValue<String> APPARITION_DIMENSION;
    public static final ForgeConfigSpec.IntValue APPARITION_DISTANCE_MIN;
    public static final ForgeConfigSpec.IntValue APPARITION_DISTANCE_MAX;
    public static final ForgeConfigSpec.IntValue APPARITION_ECART;
    public static final ForgeConfigSpec.IntValue APPARITION_LOIN_DU_SPAWN;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> APPARITION_SOLS;
    public static final ForgeConfigSpec.IntValue APPARITION_OUBLI_JOURS;
    public static final ForgeConfigSpec.BooleanValue COFFRE_ACTIF;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> COFFRE_TAILLES;
    public static final ForgeConfigSpec.DoubleValue COFFRE_DISTANCE;
    public static final ForgeConfigSpec.DoubleValue COFFRE_VITESSE_MAX_KMH;

    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        b.push("regles");
        DIMENSIONS_INTERDITES = b.comment("Dimensions sans aucun vehicule (arenes du ClashWar, ancien monde des bases) :",
                        "on ne peut pas y poser de vehicule et un vehicule qui y arrive est retire (rendu en objet).")
                .defineListAllowEmpty("dimensions_interdites",
                        List.of("heraliz_clashwar:arenes", "crac:bases"), o -> o instanceof String);
        DIMENSIONS_SANS_POSE = b.comment("Dimensions ou l'on ne pose pas de vehicule et ou aucun vehicule ne voyage (spawn, tutoriel des",
                        "bases) ; les vehicules deja poses par le staff (decor) y restent.")
                .defineListAllowEmpty("dimensions_sans_pose",
                        List.of("heralisz:spawn", "crac:tuto"), o -> o instanceof String);
        REFUS_EN_COMBAT = b.comment("Refuser de sortir (poser) un vehicule pendant le tag de combat (cle heralisz:combat_jusqua du noyau).")
                .define("refus_en_combat", true);
        PROTEGER_BLOCS = b.comment("Les explosions de vehicules ne cassent aucun bloc (bases, bunkers) : force canDestroyBlock et",
                        "explosionDropBlock a false dans la config de Limitless Vehicle.")
                .define("proteger_blocs", true);
        COFFRE_RETIRE = b.comment("Les vehicules n'ont plus de coffre : impossible de l'ouvrir (a bord ou sur une epave). Les objets deja",
                        "ranges dans un vehicule pose sont poses au sol a cote de lui (sans limite de temps) quand il se charge.")
                .define("coffre_retire", true);
        PV_POURCENT = b.comment("Points de vie max des vehicules, en pour cent de ceux de Limitless Vehicle (20 = divises par 5 :",
                        "moto 20, buggy et fourgon 60, camion 100). Les vehicules deja poses passent au nouveau maximum en gardant",
                        "leur pourcentage de vie.")
                .defineInRange("pv_pourcent", 20, 1, 1000);
        PASSAGERS_PROTEGES = b.comment("Passagers des vehicules proteges de tous les degats (regle d'origine de Limitless Vehicle : moto, camion",
                        "et fourgon ; pas le buggy). false (11/11) : un joueur dans ou sur un vehicule prend les degats comme a pied",
                        "(balles, coups, explosions, zombies, feu) ; le vehicule garde ses propres PV.")
                .define("passagers_proteges", false);
        BALLES_TRAVERSENT = b.comment("Une balle de TaCZ dont le trajet passe par le corps d'un passager le touche lui, meme a travers la",
                        "carrosserie (fourgon, cabine du camion, motard) ; ailleurs, c'est le vehicule qui prend la balle. false : la",
                        "carrosserie arrete toutes les balles (le passager cache dedans n'est jamais touche).")
                .define("balles_traversent", true);
        SORTIE_SURE = b.comment("Sortie d'un vehicule verifiee par le serveur : si l'endroit choisi par Limitless Vehicle est dans un bloc",
                        "ou derriere un mur (vehicule colle a un mur, dans un garage), le joueur sort de l'autre cote, a l'arriere ou a",
                        "l'avant ; sans aucune place libre, sur le vehicule. Jamais de l'autre cote d'un mur. false : endroit du moteur",
                        "tel quel.")
                .define("sortie_sure", true);
        SORTIE_VITESSE_MAX_KMH = b.comment("Sortie volontaire d'un vehicule (touche S'accroupir, touche du moteur) refusee au-dessus de cette vitesse au",
                        "sol, en km/h (conducteur et passagers ; message au joueur). Jamais pour une sortie forcee par le serveur (mise a",
                        "terre, mort, teleportation, vehicule detruit, deconnexion). 0 : pas de limite. Vitesse max des vehicules : 58 km/h.")
                .defineInRange("sortie_vitesse_max_kmh", 15, 0, 1000);
        ARRET_SANS_CONDUCTEUR = b.comment("Sans conducteur (sortie, mort, mise a terre, deconnexion, teleportation), un vehicule freine tout seul",
                        "jusqu'a l'arret (frein du vehicule, roues au sol) et coupe son moteur (plus d'essence une fois le moteur arrete) ;",
                        "le conducteur qui remonte le redemarre comme d'habitude. false : le vehicule continue sur sa lancee, moteur allume.")
                .define("arret_sans_conducteur", true);
        b.pop();
        b.push("physique");
        PHYSIQUE_STABLE = b.comment("Vehicules a roues plus stables et plus maniables (moteur de Limitless Vehicle corrige par HeraliZ Utils).",
                        "A false : physique d'origine du moteur (bonds et retournements au moindre obstacle).")
                .define("stable", true);
        ROUES_AU_SOL = b.comment("Chaque roue suit la vraie hauteur du sol sous elle (couches de 1/8 de bloc des routes et des collines de l'ile,",
                        "dalles, escaliers) et le vehicule prend la pente de la route (24/12). A false : moteur d'origine, qui compte toute",
                        "couche pour un bloc entier (vehicule en l'air dans les pentes, sauts d'un bloc).")
                .define("roues_au_sol", true);
        INERTIE = b.comment("Effet d'un choc ou d'un freinage sur l'equilibre du vehicule (1 = moteur d'origine : le centre de gravite",
                        "part de plusieurs blocs vers l'avant au moindre choc, d'ou les retournements).")
                .defineInRange("inertie", 0.25, 0.0, 1.0);
        BASCULE_MAX = b.comment("Deplacement maximal du centre de gravite du a un choc, en part de la plus petite dimension du vehicule",
                        "(0.2 : un choc seul ne retourne jamais un vehicule pose a plat ; une pente trop forte le peut toujours).")
                .defineInRange("bascule_max", 0.2, 0.0, 10.0);
        ROTATION_MAX = b.comment("Vitesse maximale de bascule, en radians par tick (moteur d'origine : 0.3, soit 17 degres par tick).")
                .defineInRange("rotation_max", 0.12, 0.01, 1.0);
        MONTEE_MAX = b.comment("Vitesse verticale maximale (blocs par tick) que les contacts avec le sol peuvent donner au vehicule :",
                        "plus de bonds sur les bosses (moteur d'origine : jusqu'a 0.1 par tick et plus).")
                .defineInRange("montee_max", 0.06, 0.0, 1.0);
        PETITE_MARCHE = b.comment("Hauteur (blocs) d'un obstacle franchi sans freiner : dalle, couche de neige, chemin (0 : le vehicule",
                        "s'arrete net contre tout ce qui depasse sa garde au sol, comme a l'origine).")
                .defineInRange("petite_marche", 0.55, 0.0, 1.0);
        ADHERENCE = b.comment("Adherence minimale des pneus a pleine vitesse : part de la glissade corrigee a chaque tick (moteur",
                        "d'origine : 0.01, le vehicule glisse comme sur de la glace dans les virages rapides).")
                .defineInRange("adherence", 0.2, 0.0, 1.0);
        BRAQUAGE_MIN = b.comment("Vitesse minimale de braquage du volant (degres par tick ; moteur d'origine : 0.1 pour le camion).")
                .defineInRange("braquage_min", 0.25, 0.0, 2.0);
        b.pop();
        b.push("apparition");
        APPARITION_ACTIVE = b.comment("Vehicules qui apparaissent tout seuls un peu partout sur la carte (25/11, demande du proprietaire :",
                        "« des vehicules en plus grande quantite un peu partout, avec une limite sur la carte, chacun avec 3 % d'essence »).",
                        "Un vehicule apparait hors de la vue des joueurs, pres de l'un d'eux (le coin de carte doit deja etre charge : le",
                        "serveur ne charge jamais rien pour ca), sur un sol naturel plat (liste « sols »), pas dans l'eau ni sous un toit.")
                .define("active", true);
        APPARITION_MAX = b.comment("Vehicules apparus tout seuls sur la carte au plus en meme temps (ceux poses par les joueurs ne comptent",
                        "pas). Un vehicule detruit, ramasse ou retire libere sa place ; un vehicule jamais revu depuis « oubli_jours » aussi.")
                .defineInRange("max", 40, 0, 500);
        APPARITION_INTERVALLE = b.comment("Un essai d'apparition toutes les ... secondes (tant que la carte n'a pas son maximum, et seulement",
                        "avec un joueur sur la carte).")
                .defineInRange("intervalle_secondes", 90, 10, 3600);
        APPARITION_ESSENCE = b.comment("Essence a l'apparition, en pour cent du reservoir du vehicule.")
                .defineInRange("essence_pourcent", 3.0, 0.0, 100.0);
        APPARITION_VEHICULES = b.comment("Vehicules qui apparaissent et leur poids (plus le poids est grand, plus il est frequent) :",
                        "« identifiant=poids ». Seulement les vehicules du serveur (moto, buggy, fourgon, camion).")
                .defineListAllowEmpty("vehicules", List.of("ywzj_vehicle:motorcycle=4", "ywzj_vehicle:atv_mrzr4=3",
                        "ywzj_vehicle:hiace=2", "ywzj_vehicle:dump_truck=1"), o -> o instanceof String);
        APPARITION_DIMENSION = b.comment("Monde ou les vehicules apparaissent (la carte).")
                .define("dimension", "minecraft:overworld");
        APPARITION_DISTANCE_MIN = b.comment("Blocs au moins entre le vehicule qui apparait et tout joueur (personne ne le voit surgir).")
                .defineInRange("distance_min", 80, 16, 512);
        APPARITION_DISTANCE_MAX = b.comment("Blocs au plus entre le vehicule et le joueur pres de qui il apparait (le coin doit etre charge).")
                .defineInRange("distance_max", 180, 32, 1024);
        APPARITION_ECART = b.comment("Blocs au moins entre deux vehicules apparus tout seuls (endroit d'apparition).")
                .defineInRange("ecart", 150, 0, 2000);
        APPARITION_LOIN_DU_SPAWN = b.comment("Blocs au moins autour du point d'apparition du monde (le spawn) sans vehicule qui apparait.")
                .defineInRange("loin_du_spawn", 150, 0, 5000);
        APPARITION_SOLS = b.comment("Blocs sur lesquels un vehicule peut apparaitre (« #... » : une etiquette de blocs). Sous un toit ou",
                        "sur un toit : jamais (le dessus de la colonne doit etre un de ces sols, a l'air libre).")
                .defineListAllowEmpty("sols", List.of("minecraft:grass_block", "minecraft:dirt", "minecraft:coarse_dirt",
                        "minecraft:podzol", "minecraft:dirt_path", "minecraft:gravel", "minecraft:sand", "minecraft:red_sand",
                        "minecraft:stone", "minecraft:andesite", "minecraft:snow_block", "minecraft:snow", "minecraft:mud",
                        "minecraft:packed_mud", "minecraft:rooted_dirt", "#heraliz_decors:sols_naturels"), o -> o instanceof String);
        APPARITION_OUBLI_JOURS = b.comment("Un vehicule apparu qui n'a plus ete vu charge depuis ce nombre de jours ne compte plus dans le",
                        "maximum (il est peut-etre parti dans un coin ou personne ne va).")
                .defineInRange("oubli_jours", 3, 1, 60);
        b.pop();
        b.push("coffre");
        COFFRE_ACTIF = b.comment("Coffre des vehicules HeraliZ (27/11, demande du proprietaire) : Maj + clic droit sur un vehicule ouvre son",
                        "coffre, meme en combat (pour emporter le butin d'un raid). Refuse : a terre, en match, a bord, sur une epave,",
                        "vehicule qui roule. Vehicule detruit (ou /kill) : tout le contenu tombe au sol a cote de lui. Ce coffre n'est",
                        "pas celui de Limitless Vehicle (toujours retire, coffre_retire) et aucun entonnoir n'y a acces.",
                        "false : plus d'ouverture (le contenu reste garde dans le vehicule).")
                .define("actif", true);
        COFFRE_TAILLES = b.comment("Taille du coffre de chaque vehicule : « identifiant=colonnesxlignes » (24 colonnes et 9 lignes au plus,",
                        "216 cases au plus). Un vehicule absent de la liste n'a pas de coffre. Taille baissee : les objets des cases en",
                        "trop sont ranges dans les cases libres a l'ouverture, sinon gardes (caches) et poses au sol a la destruction.")
                .defineListAllowEmpty("tailles", List.of("ywzj_vehicle:motorcycle=9x3", "ywzj_vehicle:atv_mrzr4=12x6",
                        "ywzj_vehicle:hiace=15x6", "ywzj_vehicle:dump_truck=24x6"), o -> o instanceof String);
        COFFRE_DISTANCE = b.comment("Distance (blocs) des yeux du joueur au bord du vehicule pour ouvrir le coffre ; il reste ouvert jusqu'a",
                        "un bloc de plus.")
                .defineInRange("distance", 5.0, 1.0, 16.0);
        COFFRE_VITESSE_MAX_KMH = b.comment("Vitesse au sol (km/h) au-dessus de laquelle le coffre ne s'ouvre pas et se ferme (vehicule qui roule).")
                .defineInRange("vitesse_max_kmh", 4.0, 0.5, 100.0);
        b.pop();
        SPEC = b.build();
    }

    private VehiculesConfig() {
    }
}
