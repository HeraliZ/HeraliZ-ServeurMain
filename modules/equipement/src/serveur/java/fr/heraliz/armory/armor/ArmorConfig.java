package fr.heraliz.armory.armor;

import net.minecraftforge.common.ForgeConfigSpec;

import java.util.List;

/**
 * Configuration serveur (config/heraliz_armory-common.toml). Audit du 02/11 (point 11) : réglage du serveur seulement,
 * déclaré par la partie serveur (ReglagesArmurerieServeur) avec le même nom de fichier ; plus jamais écrit sur le PC des
 * joueurs. Ce que lit le code commun est recopié dans {@link ReglagesArmurerie} (et en partie envoyé aux joueurs).
 */
public final class ArmorConfig {
    private ArmorConfig() {}

    public static final ForgeConfigSpec SPEC;
    public static final ForgeConfigSpec.DoubleValue PROTECTION_MULTIPLIER;
    /** Plafond commun des protections (%), audit du 02/11 (mineur 20) : avant, ecrit dans le code (Protection.CAP). */
    public static final ForgeConfigSpec.DoubleValue PLAFOND;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> BULLET_DAMAGE_TYPES;
    public static final ForgeConfigSpec.DoubleValue EXPLOSION_MULTIPLIER;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> GAS_EFFECTS;
    /** 0.9.0 : slots Curios de vetements bloques par une combinaison (le sac a dos « back » reste libre). */
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> SUIT_BLOCKED_SLOTS;
    /** 0.9.0 : tenue de plongee (reprise du mod heraliz_plongee du proprietaire). */
    public static final ForgeConfigSpec.IntValue TANK_SECONDS;
    public static final ForgeConfigSpec.IntValue REFILL_SECONDS;
    public static final ForgeConfigSpec.DoubleValue SWIM_BOOST;
    /** 17/11 : eaux du labo sous-marin (suit/LaboSousMarin) : il y faut la tenue de plongee. */
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> LABO_ZONES;
    public static final ForgeConfigSpec.DoubleValue LABO_APNEE;
    public static final ForgeConfigSpec.DoubleValue LABO_DEGATS;
    public static final ForgeConfigSpec.IntValue LABO_NOIR_Y;
    public static final ForgeConfigSpec.BooleanValue LABO_VISION;
    /** 08/11 : petits chiffres des dégâts infligés à un autre joueur, montrés au tireur (cible.ChiffresJoueurs). */
    public static final ForgeConfigSpec.BooleanValue CHIFFRES_JOUEURS;
    /** 20/11 (audit réseau) : contenu des sacs et équipements Curios envoyé seulement au porteur (curios.ContenuReserve). */
    public static final ForgeConfigSpec.BooleanValue CONTENU_PORTEUR_SEUL;
    /** 26/12 (retours au camp à cinquante) : équipement mis en forme une fois pour tous les spectateurs (curios.ArriveesPartagees). */
    public static final ForgeConfigSpec.BooleanValue ARRIVEES_PARTAGEES;
    /** 26/12 : affichage des ghillies, envoyé aux joueurs (retour en arrière sans nouvelle version). */
    public static final ForgeConfigSpec.BooleanValue GHILLIE_DESSUS, GHILLIE_BALANCE;

    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        b.push("protection");
        PROTECTION_MULTIPLIER = b.comment("Multiplicateur des protections des pieces (balles, corps a corps, morsure, radiation) :",
                        "1.0 = valeurs du catalogue (plafond commun : plafond ci-dessous, radiation 100 %), 0 = desactive")
                .defineInRange("multiplier", 1.0, 0.0, 2.0);
        PLAFOND = b.comment("Plafond commun des protections (en %) : la somme des pieces portees ne le depasse jamais (radiation : 100 %,",
                        "Hazmat seulement). 60 : une tenue Unique complete (60 % au corps, 50 % a la tete) ne peut pas etre depassee.")
                .defineInRange("plafond", 60.0, 0.0, 100.0);
        BULLET_DAMAGE_TYPES = b.comment("Types de degats traites comme des balles, en plus des projectiles et des balles TaCZ (tag tacz:bullets)")
                .defineListAllowEmpty("bullet_damage_types", List.of(), o -> o instanceof String);
        EXPLOSION_MULTIPLIER = b.comment("Multiplicateur de la protection contre les explosions (0 = desactive)")
                .defineInRange("explosion_multiplier", 1.0, 0.0, 2.0);
        GAS_EFFECTS = b.comment("Effets bloques par un masque filtrant ou une combinaison Hazmat, ex. \"minecraft:poison\"")
                .defineListAllowEmpty("gas_effects", List.of("minecraft:poison"), o -> o instanceof String);
        b.pop();
        b.push("combinaisons");
        SUIT_BLOCKED_SLOTS = b.comment("Slots Curios de vetements : une combinaison ne s'enfile que s'ils sont vides, et rien n'y entre tant",
                        "qu'elle est portee (avec les 4 slots d'armure). Le sac a dos (back) n'y est pas : il reste autorise.")
                .defineListAllowEmpty("slots_bloques", List.of("head", "mask", "face", "belt", "hands", "knees", "body", "bracelet",
                        "ear_protection"), o -> o instanceof String);
        b.pop();
        b.push("plongee");
        TANK_SECONDS = b.comment("Reserve d'air de la bouteille de la tenue de plongee, en secondes passees la tete sous l'eau")
                .defineInRange("tank_seconds", 250, 10, 3600);
        REFILL_SECONDS = b.comment("Temps de recharge complete de la bouteille quand la tete sort de l'eau (0 = immediat)")
                .defineInRange("refill_seconds", 5, 0, 600);
        SWIM_BOOST = b.comment("Bonus de vitesse de nage des palmes (0.8 = +80 %)")
                .defineInRange("swim_boost", 0.8, 0.0, 3.0);
        LABO_ZONES = b.comment("Eaux du labo sous-marin (17/11) : cercles « x z rayon » de la carte principale ou, la tete sous l'eau, il faut",
                        "la tenue de plongee (vide : aucune). 1980 2025 110 : tout le labo de la carte en ile (son verre est a 87 blocs",
                        "au plus de ce centre).")
                .defineListAllowEmpty("labo_zones", List.of("1980 2025 110"),
                        o -> o instanceof String s && s.trim().matches("-?\\d+\\s+-?\\d+\\s+\\d+"));
        // 18/11 (demande du proprietaire) : 5,5 s d'air (avant 2,5), puis 2 coeurs par coup, chaque seconde (avant 2,5)
        LABO_APNEE = b.comment("Sans la tenue, dans ces eaux : secondes d'air (les bulles se vident d'autant) avant de se noyer")
                .defineInRange("labo_apnee_secondes", 5.5, 0.0, 15.0);
        LABO_DEGATS = b.comment("Puis degats de noyade par seconde, sans la tenue (4 = 2 coeurs ; la noyade normale ne compte plus)")
                .defineInRange("labo_degats_par_seconde", 4.0, 0.0, 40.0);
        LABO_NOIR_Y = b.comment("Sans la tenue, dans ces eaux et sous cette hauteur : le noir (cecite). La mer est a 63, le labo de 14 a 35.")
                .defineInRange("labo_noir_sous_y", 52, -64, 320);
        LABO_VISION = b.comment("Avec la tenue, dans ces eaux : vision de nuit, pour voir correctement (retiree en sortant)")
                .define("labo_vision_tenue", true);
        b.pop();
        b.push("chiffres");
        CHIFFRES_JOUEURS = b.comment("Petits chiffres des degats : quand un joueur en touche un autre, il voit (lui seul) la vie que l'autre",
                        "a vraiment perdue, au-dessus de sa tete. false = coupe.")
                .define("joueurs", true);
        b.pop();
        b.push("reseau");
        CONTENU_PORTEUR_SEUL = b.comment("Contenu d'un sac porte (et de tout objet Curios qui en a un) : envoye seulement a son porteur.",
                        "Les autres joueurs ne recoivent que l'apparence du sac (son contenu leur etait envoye a chaque changement",
                        "et a chaque fois qu'ils voyaient le porteur arriver). false = comme avant.")
                .define("contenu_porteur_seul", true);
        ARRIVEES_PARTAGEES = b.comment("Equipement d'un joueur que plusieurs autres voient arriver au meme instant : mis en forme une seule fois,",
                        "puis le meme paquet part a tous (avant : refait pour chacun, le serveur se figeait quand 50 joueurs",
                        "revenaient au camp ensemble). false = comme avant. Pris en compte tout de suite.")
                .define("arrivees_partagees", true);
        b.pop();
        b.push("ghillies");
        GHILLIE_DESSUS = b.comment("Ghillie integrale portee par-dessus tout : le haut, le gilet, le casque, le masque et les genouilleres ne se",
                        "voient plus (ils protegent toujours, et les lunettes de nuit et le masque a gaz marchent toujours).",
                        "false : le casque, le masque et le gilet repassent par-dessus, comme avant le 26/12. Pris en compte tout de suite.")
                .define("integrale_par_dessus", true);
        GHILLIE_BALANCE = b.comment("Les meches des ghillies balancent quand on marche (a moins de 20 blocs). false : immobiles. Pris en compte tout de suite.")
                .define("meches_qui_balancent", true);
        b.pop();
        SPEC = b.build();
    }
}
