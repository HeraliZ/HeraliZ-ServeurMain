package com.Spartan.config;

import com.electronwill.nightconfig.core.CommentedConfig;
import com.electronwill.nightconfig.core.UnmodifiableConfig;
import com.electronwill.nightconfig.core.file.FileNotFoundAction;
import com.electronwill.nightconfig.toml.TomlFormat;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Objects;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraftforge.common.ForgeConfigSpec;
import net.minecraftforge.fml.config.ConfigTracker;
import net.minecraftforge.fml.config.ModConfig;

/**
 * Configuration de Spartan (fichier config/spartan-common.toml du serveur).
 *
 * Type COMMON et non SERVER : Forge synchronise les configs SERVER vers chaque
 * client à la connexion. Or ce fichier contient l'URL du webhook Discord et les
 * seuils de détection, qui ne doivent jamais arriver chez un tricheur.
 * Les détections tournent côté serveur : seule la copie du serveur compte.
 */
public class SpartanConfig {
    public static final ForgeConfigSpec SPEC;
    /** Lien de téléchargement du launcher (page Launcher du site : fichier Windows, comme theme_config('launcher')). */
    public static final String LIEN_LAUNCHER_DEFAUT = "https://heraliz.fr/telecharger/HeraliZ-Launcher-Setup.exe";

    // --- général ---
    public static final ForgeConfigSpec.BooleanValue ENABLED;
    public static final ForgeConfigSpec.BooleanValue ALERT_ONLY;
    public static final ForgeConfigSpec.IntValue MIN_VL_ALERT;
    public static final ForgeConfigSpec.IntValue ACTION_VL;
    public static final ForgeConfigSpec.IntValue VL_DECAY_SECONDS;

    // --- alertes ---
    public static final ForgeConfigSpec.BooleanValue ALERT_INGAME;
    public static final ForgeConfigSpec.BooleanValue ALERT_LOGFILE;
    public static final ForgeConfigSpec.IntValue ALERT_COOLDOWN;
    public static final ForgeConfigSpec.BooleanValue DISCORD_ENABLED;
    public static final ForgeConfigSpec.ConfigValue<String> DISCORD_WEBHOOK;
    public static final ForgeConfigSpec.ConfigValue<String> DISCORD_SANCTIONS_WEBHOOK;

    // --- preuves (boîte noire) ---
    public static final ForgeConfigSpec.BooleanValue EVIDENCE_ENABLED;
    public static final ForgeConfigSpec.IntValue EVIDENCE_TICKS;
    public static final ForgeConfigSpec.IntValue EVIDENCE_MAX_FILES;

    // --- détections ---
    public static final ForgeConfigSpec.BooleanValue CHECK_FLY;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> FLY_HOVER_ITEMS;
    public static final ForgeConfigSpec.BooleanValue ANTIDUPE_ENABLED;
    public static final ForgeConfigSpec.IntValue ANTIDUPE_SECONDS;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> ANTIDUPE_ITEMS;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> FLY_EXEMPT_KEYWORDS;
    public static final ForgeConfigSpec.DoubleValue FLY_TOLERANCE;
    public static final ForgeConfigSpec.DoubleValue FLY_GEAR_MIN_FALL_PER_SECOND;
    public static final ForgeConfigSpec.BooleanValue CHECK_VERTICAL;
    public static final ForgeConfigSpec.BooleanValue CHECK_NOFALL;
    public static final ForgeConfigSpec.BooleanValue NOFALL_CORRECT;
    public static final ForgeConfigSpec.BooleanValue CHECK_NOSLOW;
    public static final ForgeConfigSpec.DoubleValue NOSLOW_TOLERANCE;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> NOSLOW_IGNORED_ITEMS;
    public static final ForgeConfigSpec.DoubleValue VERTICAL_TOLERANCE;
    public static final ForgeConfigSpec.BooleanValue CHECK_TIMER;
    public static final ForgeConfigSpec.BooleanValue TRANSACTIONS;
    public static final ForgeConfigSpec.BooleanValue CHECK_VELOCITY;
    public static final ForgeConfigSpec.BooleanValue CHECK_BADPACKETS;
    public static final ForgeConfigSpec.BooleanValue CHECK_SPEED;
    public static final ForgeConfigSpec.DoubleValue SPEED_TOLERANCE;
    public static final ForgeConfigSpec.DoubleValue SPEED_MARGIN_PER_TICK;
    public static final ForgeConfigSpec.BooleanValue CHECK_SPEED_SOUTENUE;
    public static final ForgeConfigSpec.DoubleValue SPEED_SOUTENUE_RATIO;
    public static final ForgeConfigSpec.IntValue SPEED_SOUTENUE_SECONDES;
    public static final ForgeConfigSpec.DoubleValue SPEED_SOUTENUE_DISTANCE_MIN;
    public static final ForgeConfigSpec.BooleanValue CHECK_FAKE_LAG;
    public static final ForgeConfigSpec.IntValue FAKE_LAG_MARGIN_MS;
    public static final ForgeConfigSpec.IntValue FAKE_LAG_MIN_MS;
    public static final ForgeConfigSpec.IntValue FAKE_LAG_SAMPLES;
    public static final ForgeConfigSpec.BooleanValue CHECK_REACH;
    public static final ForgeConfigSpec.DoubleValue REACH_DISTANCE;
    public static final ForgeConfigSpec.BooleanValue CHECK_KILLAURA;
    public static final ForgeConfigSpec.DoubleValue KILLAURA_MAX_ANGLE;
    public static final ForgeConfigSpec.BooleanValue CHECK_AUTOCLICKER;
    public static final ForgeConfigSpec.IntValue AUTOCLICKER_MAX_CPS;
    public static final ForgeConfigSpec.BooleanValue CHECK_NUKER;
    public static final ForgeConfigSpec.IntValue NUKER_MAX_PER_TICK;
    public static final ForgeConfigSpec.BooleanValue CHECK_FASTBREAK;
    public static final ForgeConfigSpec.DoubleValue FASTBREAK_RATIO;
    public static final ForgeConfigSpec.BooleanValue CHECK_EFFECTS;
    public static final ForgeConfigSpec.IntValue EFFECT_MAX_LEVEL;
    public static final ForgeConfigSpec.IntValue EFFECT_MAX_MINUTES;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> IGNORED_EFFECTS;

    // --- intégrité du client ---
    public static final ForgeConfigSpec.BooleanValue SILENT_CLIENT;
    public static final ForgeConfigSpec.BooleanValue CHECK_HANDSHAKE;
    public static final ForgeConfigSpec.IntValue HANDSHAKE_TIMEOUT;
    public static final ForgeConfigSpec.BooleanValue CHECK_CLIENT_INTEGRITY;
    public static final ForgeConfigSpec.BooleanValue REQUIRE_HARDENED_JVM;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> ALLOWED_JAVA_AGENTS;
    public static final ForgeConfigSpec.BooleanValue CHECK_BUILD;
    public static final ForgeConfigSpec.BooleanValue STRICT_OFFICIAL;
    public static final ForgeConfigSpec.BooleanValue CHECK_CHALLENGE;
    public static final ForgeConfigSpec.IntValue CHALLENGE_MIN_SECONDS;
    public static final ForgeConfigSpec.IntValue CHALLENGE_MAX_SECONDS;
    public static final ForgeConfigSpec.IntValue CHALLENGE_TIMEOUT_SECONDS;
    public static final ForgeConfigSpec.ConfigValue<List<? extends Integer>> TOUCHES_SURVEILLEES;
    public static final ForgeConfigSpec.IntValue STRICT_SANS_REPONSE;

    // --- launcher officiel ---
    public static final ForgeConfigSpec.BooleanValue LAUNCHER_TOKEN_REQUIRED;
    public static final ForgeConfigSpec.BooleanValue CAPTURE_REQUIRED;
    public static final ForgeConfigSpec.ConfigValue<String> LAUNCHER_SECRET;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> ALLOWED_MODS_HASHES;
    public static final ForgeConfigSpec.ConfigValue<String> LAUNCHER_LIEN;

    // --- correction instantanée ---
    public static final ForgeConfigSpec.BooleanValue MITIGATE_MOVEMENT;
    public static final ForgeConfigSpec.BooleanValue MITIGATE_COMBAT;
    public static final ForgeConfigSpec.IntValue COMBAT_LOCK_SECONDS;
    public static final ForgeConfigSpec.BooleanValue MITIGATE_BLOCKS;
    public static final ForgeConfigSpec.IntValue BLOCK_LOCK_SECONDS;
    public static final ForgeConfigSpec.BooleanValue MITIGATE_EFFECTS;

    // --- bans ---
    public static final ForgeConfigSpec.IntValue IP_BAN_HOURS;
    public static final ForgeConfigSpec.BooleanValue ALERT_SAME_IP;
    public static final ForgeConfigSpec.IntValue DATA_RETENTION_DAYS;

    // --- ressources (packs de texture / shaders) ---
    public static final ForgeConfigSpec.BooleanValue BLOCK_RESOURCE_PACKS;
    public static final ForgeConfigSpec.BooleanValue REFUSE_RESOURCE_PACKS;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> ALLOWED_RESOURCE_PACKS;
    public static final ForgeConfigSpec.BooleanValue BLOCK_SHADERS;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> ALLOWED_SHADERPACKS;

    // --- scan des mods ---
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> BLACKLISTED_MODS;

    // --- contrôle d'intégrité du client (jars, injection) ---
    public static final ForgeConfigSpec.BooleanValue SCAN_ENABLED;
    public static final ForgeConfigSpec.IntValue SCAN_FIRST_MIN;
    public static final ForgeConfigSpec.IntValue SCAN_FIRST_MAX;
    public static final ForgeConfigSpec.IntValue SCAN_INTERVAL_MIN;
    public static final ForgeConfigSpec.IntValue SCAN_IMMEDIAT_ECART;
    public static final ForgeConfigSpec.IntValue SCAN_INTERVAL_MAX;
    public static final ForgeConfigSpec.IntValue SCAN_TIMEOUT;
    public static final ForgeConfigSpec.IntValue SCAN_RENDER_SAMPLES;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> SCAN_MIXIN_WATCH;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> SCAN_CLASS_PROBES;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> SCAN_PROCESS_PATTERNS;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> SCAN_NATIVE_PATTERNS;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> SCAN_OVERLAYS;

    // --- Gardien du launcher ---
    public static final ForgeConfigSpec.BooleanValue GARDIEN_ENABLED;
    public static final ForgeConfigSpec.BooleanValue GARDIEN_REQUIRED;
    public static final ForgeConfigSpec.IntValue GARDIEN_SILENCE_SECONDS;
    public static final ForgeConfigSpec.BooleanValue GARDIEN_CAPTURE;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> GARDIEN_IGNORED_TOOLS;
    public static final ForgeConfigSpec.ConfigValue<String> GARDIEN_ANCIEN_LAUNCHER;
    public static final ForgeConfigSpec.IntValue GARDIEN_DEFI_SECONDS;
    public static final ForgeConfigSpec.ConfigValue<String> GARDIEN_PREUVE_EXIGEE;
    public static final ForgeConfigSpec.IntValue GARDIEN_PREUVE_SECONDES;

    // --- tirs TaCZ (audit du 02/11, point 14) ---
    public static final ForgeConfigSpec.BooleanValue TIRS_ENABLED;
    public static final ForgeConfigSpec.IntValue TIRS_HISTORIQUE;
    public static final ForgeConfigSpec.IntValue TIRS_TOUCHES_MIN;
    public static final ForgeConfigSpec.DoubleValue TIRS_RATIO_TETE;
    public static final ForgeConfigSpec.DoubleValue TIRS_DISTANCE_MIN;
    public static final ForgeConfigSpec.DoubleValue TIRS_COUP_SEC_DEGRES;
    public static final ForgeConfigSpec.IntValue TIRS_COUPS_SECS_MAX;
    public static final ForgeConfigSpec.IntValue TIRS_REFUS_CADENCE;
    public static final ForgeConfigSpec.DoubleValue TIRS_REFUS_PART;
    public static final ForgeConfigSpec.IntValue TIRS_REFUS_HORLOGE;
    public static final ForgeConfigSpec.IntValue TIRS_REFUS_SECONDES;
    public static final ForgeConfigSpec.BooleanValue TIRS_JOURNAL;
    // cadence réelle des tirs et recul des hitbox (19/11)
    public static final ForgeConfigSpec.BooleanValue TIRS_CADENCE;
    public static final ForgeConfigSpec.IntValue TIRS_RAFALE_TOLERANCE;
    public static final ForgeConfigSpec.IntValue TIRS_RAFALE_ATTENTE;
    public static final ForgeConfigSpec.IntValue TIRS_RAFALE_ALERTE;
    public static final ForgeConfigSpec.BooleanValue TIRS_RECUL_MESURE;
    public static final ForgeConfigSpec.BooleanValue TIRS_VISEE_FORCEE;
    public static final ForgeConfigSpec.DoubleValue TIRS_VISEE_COUP;
    public static final ForgeConfigSpec.DoubleValue TIRS_VISEE_RETOUR;
    public static final ForgeConfigSpec.IntValue TIRS_VISEE_ALERTE;

    // --- interactions impossibles (19/11) ---
    public static final ForgeConfigSpec.BooleanValue INTER_ENABLED;
    public static final ForgeConfigSpec.BooleanValue INTER_LIGNE;
    public static final ForgeConfigSpec.BooleanValue INTER_PORTEE;
    public static final ForgeConfigSpec.DoubleValue INTER_MARGE;
    public static final ForgeConfigSpec.BooleanValue INTER_ENTITES;
    public static final ForgeConfigSpec.BooleanValue INTER_CIBLE_CACHEE;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> INTER_BLOCS;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> INTER_MULTI;
    public static final ForgeConfigSpec.IntValue INTER_ALERTE;
    public static final ForgeConfigSpec.IntValue INTER_FENETRE;

    // --- validation du jeu à la connexion ---
    public static final ForgeConfigSpec.BooleanValue VALIDATION_ENABLED;
    public static final ForgeConfigSpec.IntValue VALIDATION_TIMEOUT;

    // --- anti-ESP / anti-wallhack ---
    public static final ForgeConfigSpec.BooleanValue ESP_ENABLED;
    public static final ForgeConfigSpec.IntValue ESP_THREADS;
    public static final ForgeConfigSpec.IntValue ESP_BUDGET_MICROS;
    public static final ForgeConfigSpec.IntValue ESP_HIDE_DELAY_TICKS;
    public static final ForgeConfigSpec.IntValue ESP_FAIL_OPEN_TICKS;
    public static final ForgeConfigSpec.DoubleValue ESP_MIN_DISTANCE;
    public static final ForgeConfigSpec.DoubleValue ESP_PEEK;
    public static final ForgeConfigSpec.DoubleValue ESP_JUMP;
    public static final ForgeConfigSpec.BooleanValue ESP_ALLIES;
    public static final ForgeConfigSpec.BooleanValue ESP_BYPASS_CREATIVE;
    public static final ForgeConfigSpec.BooleanValue ESP_STAFF_SEE_ALL;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> ESP_OPAQUE_BLOCKS;
    public static final ForgeConfigSpec.BooleanValue ESP_REVEAL_SHOTS;
    public static final ForgeConfigSpec.IntValue ESP_SHOT_REVEAL_TICKS;
    public static final ForgeConfigSpec.BooleanValue ESP_REVEAL_VOICE;
    public static final ForgeConfigSpec.IntValue ESP_VOICE_REVEAL_TICKS;
    public static final ForgeConfigSpec.BooleanValue ESP_FRESH_POSITIONS;

    // --- injection (03/11) ---
    public static final ForgeConfigSpec.BooleanValue INJECTION_EXPULSER;
    public static final ForgeConfigSpec.BooleanValue INJECTION_CAPTURE;
    public static final ForgeConfigSpec.BooleanValue INJECTION_DEFI;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> INJECTION_INDICES;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> INJECTION_OUTILS;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> INJECTION_A_CONFIRMER;
    public static final ForgeConfigSpec.ConfigValue<List<? extends String>> INJECTION_RODAGE;
    public static final ForgeConfigSpec.IntValue INJECTION_RODAGE_JOUEURS;
    public static final ForgeConfigSpec.IntValue INJECTION_RODAGE_MINUTES;
    public static final ForgeConfigSpec.IntValue INJECTION_RODAGE_REPRISE;

    // --- suivi à travers les murs (03/11) ---
    public static final ForgeConfigSpec.BooleanValue SUIVI_ENABLED;
    public static final ForgeConfigSpec.BooleanValue SUIVI_CAPTURE;
    public static final ForgeConfigSpec.IntValue SUIVI_PERIODE;
    public static final ForgeConfigSpec.DoubleValue SUIVI_DISTANCE_MIN;
    public static final ForgeConfigSpec.DoubleValue SUIVI_DISTANCE_MAX;
    public static final ForgeConfigSpec.DoubleValue SUIVI_VU_SECONDES;
    public static final ForgeConfigSpec.DoubleValue SUIVI_ENTENDU_SECONDES;
    public static final ForgeConfigSpec.DoubleValue SUIVI_DISTANCE_PAS;
    public static final ForgeConfigSpec.DoubleValue SUIVI_ALLIE_SECONDES;
    public static final ForgeConfigSpec.DoubleValue SUIVI_MARGE_DEGRES;
    public static final ForgeConfigSpec.DoubleValue SUIVI_DUREE_MIN;
    public static final ForgeConfigSpec.DoubleValue SUIVI_PART_SUR_CIBLE;
    public static final ForgeConfigSpec.DoubleValue SUIVI_BALAYAGE_MIN;
    public static final ForgeConfigSpec.DoubleValue SUIVI_CORRELATION_MIN;
    public static final ForgeConfigSpec.IntValue SUIVI_VIRAGES_MIN;
    public static final ForgeConfigSpec.IntValue SUIVI_EPISODES_MIN;
    public static final ForgeConfigSpec.DoubleValue SUIVI_DUREE_TOTALE_MIN;
    public static final ForgeConfigSpec.IntValue SUIVI_FENETRE_MINUTES;
    public static final ForgeConfigSpec.IntValue SUIVI_DELAI_ALERTE_MINUTES;

    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();

        b.comment("Spartan AntiCheat — configuration serveur").push("general");
        ENABLED = b.comment("Active l'anti-cheat.").define("enabled", true);
        ALERT_ONLY = b.comment(
                "Mode alerte seulement : aucune sanction automatique, seulement des alertes.",
                "FORTEMENT recommandé au début, le temps de régler les seuils sur votre modpack.")
                .define("alertOnly", true);
        MIN_VL_ALERT = b.comment("Niveau de violation à partir duquel une alerte est émise.")
                .defineInRange("minViolationLevelToAlert", 1, 1, 1000);
        ACTION_VL = b.comment("Niveau de violation à partir duquel une sanction tombe (si alertOnly=false).")
                .defineInRange("violationLevelForAction", 10, 1, 1000);
        VL_DECAY_SECONDS = b.comment(
                "Décroissance : le niveau de violation perd 1 point tous les N secondes sans nouvelle violation.",
                "Évite qu'un faux positif rare s'accumule sur une longue session. 0 = pas de décroissance.")
                .defineInRange("violationDecaySeconds", 30, 0, 86400);
        b.pop();

        b.push("alerts");
        ALERT_INGAME = b.comment("Envoie les alertes aux membres du staff connectés (op niveau 2+).")
                .define("inGameStaff", true);
        ALERT_LOGFILE = b.comment("Écrit les alertes dans config/spartan/alerts.log.")
                .define("logFile", true);
        ALERT_COOLDOWN = b.comment("Délai minimum (secondes) entre deux alertes pour un même joueur+détection.")
                .defineInRange("cooldownSeconds", 5, 0, 3600);
        DISCORD_ENABLED = b.comment("Envoie les alertes vers un webhook Discord (salon privé admins).")
                .define("discordEnabled", false);
        DISCORD_WEBHOOK = b.comment("URL du webhook Discord. Laisser vide si discordEnabled=false.")
                .define("discordWebhookUrl", "");
        DISCORD_SANCTIONS_WEBHOOK = b.comment("Salon PUBLIC des sanctions (facultatif) : chaque ban y est annoncé avec le",
                        "pseudo, la durée et la raison seulement (jamais d'IP, de PC ni de détail de détection). Vide = rien.")
                .define("discordSanctionsWebhookUrl", "");
        b.pop();

        b.push("evidence");
        EVIDENCE_ENABLED = b.comment("Enregistre une « boîte noire » des actions du joueur pour les alertes.")
                .define("enabled", true);
        EVIDENCE_TICKS = b.comment("Nombre de ticks conservés (20 ticks = 1 seconde).")
                .defineInRange("ticks", 200, 20, 2000);
        EVIDENCE_MAX_FILES = b.comment("Nombre max de fichiers de preuve conservés (les plus anciens sont supprimés).")
                .defineInRange("maxFiles", 500, 10, 100000);
        b.pop();

        b.push("checks");
        CHECK_FLY = b.comment("Détection de vol / hovering (côté serveur).").define("fly", true);
        FLY_HOVER_ITEMS = b.comment(
                "Identifiants exacts d'items qui permettent de VOLER sur place ou de monter (jetpacks…)",
                "de VOTRE modpack. Porté, tenu en main ou dans un slot Curios : Fly, Vertical et NoFall",
                "ignorent le joueur (Speed aussi tant qu'il est en l'air).")
                .defineList("flyHoverItems",
                        List.of("mekanism:jetpack", "mekanism:armored_jetpack"),
                        o -> o instanceof String);
        FLY_EXEMPT_KEYWORDS = b.comment(
                "Mots-clés d'items qui RALENTISSENT seulement la chute (parachute, planeur) : tout item dont",
                "l'identifiant contient un de ces mots. Porté, tenu ou en slot Curios : Fly tolère une descente",
                "très lente (flyGearMinFallPerSecond) mais jamais un vol stationnaire ni une montée. Un jetpack",
                "doit être mis dans flyHoverItems (identifiant exact), pas ici.")
                .defineList("flyExemptKeywords",
                        List.of("parachute", "glider"),
                        o -> o instanceof String);
        FLY_TOLERANCE = b.comment(
                "Fly : en l'air, un joueur suit la gravité de vanilla (trajectoire maximale recalculée depuis le",
                "dernier appui, reculs et explosions compris). Dépassement cumulé toléré sur ~1 s (blocs) avant",
                "signalement : planer, voler ou flotter le dépasse en moins d'une seconde ; un bloc fantôme",
                "corrigé avec le ping reste en dessous.")
                .defineInRange("flyToleranceBlocks", 1.0, 0.3, 5.0);
        FLY_GEAR_MIN_FALL_PER_SECOND = b.comment(
                "Descente minimale (blocs/s) avec un équipement de flyExemptKeywords (parachute, planeur).")
                .defineInRange("flyGearMinFallPerSecond", 0.05, 0.0, 5.0);
        CHECK_VERTICAL = b.comment(
                "Déplacements verticaux impossibles : Step (monter un bloc entier d'un coup), HighJump",
                "(sauter plus haut que possible), AirJump (re-sauter en plein air). Désactiver si un mod",
                "du modpack donne des doubles sauts ou du parkour (ex. ParCool).")
                .define("vertical", true);
        CHECK_NOFALL = b.comment("NoFall : se déclarer au sol en pleine chute pour éviter les dégâts.")
                .define("noFall", true);
        NOFALL_CORRECT = b.comment(
                "Le serveur refuse une déclaration « au sol » faite en plein air (aucun bloc ni entité sous le",
                "joueur) : les dégâts de chute s'appliquent normalement à l'atterrissage. NoFall ne sert plus à rien.")
                .define("noFallCorrection", true);
        VERTICAL_TOLERANCE = b.comment(
                "Montées impossibles (saut en l'air, saut trop haut, marche géante, escalade de mur) : dépassement",
                "cumulé toléré sur ~1 s (blocs). Une seule montée de plus de 0,35 bloc au-delà du maximum est",
                "signalée immédiatement.")
                .defineInRange("verticalToleranceBlocks", 0.4, 0.1, 5.0);
        CHECK_NOSLOW = b.comment(
                "NoSlow : courir à pleine vitesse en mangeant, buvant, se soignant, bandant un arc… (vanilla",
                "ralentit à 20 %). Vérifié seulement quand l'utilisation est certaine malgré le ping.")
                .define("noSlow", true);
        NOSLOW_TOLERANCE = b.comment("NoSlow : dépassement cumulé toléré sur ~1 s (blocs).")
                .defineInRange("noSlowToleranceBlocks", 0.5, 0.1, 5.0);
        NOSLOW_IGNORED_ITEMS = b.comment(
                "Objets qui ne ralentissent PAS dans votre modpack quand on les utilise (identifiants exacts).",
                "À compléter si un objet de mod déclenche NoSlow à tort.")
                .defineList("noSlowIgnoredItems", List.of(), o -> o instanceof String);
        CHECK_TIMER = b.comment(
                "Timer : jeu accéléré côté client (plus de 20 ticks par seconde). Avec les transactions, la",
                "cadence est bornée par l'horloge du serveur via les pings : ×2 vu en moins d'une seconde,",
                "×1,05 en une vingtaine de secondes, sans crédit à accumuler en restant immobile.")
                .define("timer", true);
        TRANSACTIONS = b.comment(
                "Transactions : un ping vanilla (ClientboundPingPacket) par tick et par joueur, auquel tout",
                "client répond. On sait alors EXACTEMENT quand le client a reçu un recul, une explosion ou un",
                "changement d'effet, quel que soit son lag : moins de faux positifs avec un mauvais réseau, et",
                "Timer / anti-recul précis. Identifiants 0x535xxxxx, ceux des autres mods/plugins sont ignorés.",
                "Quelques octets par joueur et par tick. À désactiver seulement si un autre plugin d'anticheat",
                "s'en plaint.")
                .define("transactions", true);
        CHECK_VELOCITY = b.comment(
                "Velocity (anti-recul / AntiKB) : le client a forcément appliqué un recul (il a répondu au ping",
                "qui le suivait) mais aucune de ses positions ne le montre, alors que rien ne le bloquait.",
                "Signalé quand au moins 4 des 8 derniers reculs jugés sont ignorés. Signalement seul (pas de",
                "renvoi). Nécessite les transactions.")
                .define("velocity", true);
        CHECK_BADPACKETS = b.comment(
                "Paquets impossibles : angle de vue hors limites, positions retenues (blink),",
                "téléportation jamais confirmée, inondation de paquets, pings ignorés 30 s alors que le",
                "client bouge (latence simulée), réponses à des pings jamais envoyés.")
                .define("badPackets", true);

        CHECK_SPEED = b.comment("Détection de vitesse horizontale anormale (côté serveur).")
                .define("speed", true);
        SPEED_MARGIN_PER_TICK = b.comment(
                "Speed : marge par tick (blocs) ajoutée au maximum physique avant de compter un dépassement",
                "(0,06 : un pas de 0,35 passe là où le maximum est 0,29).")
                .defineInRange("speedMarginPerTick", 0.06, 0.0, 0.5);
        CHECK_SPEED_SOUTENUE = b.comment(
                "Vitesse soutenue (02/11) : sur speedSustainedSeconds de déplacement à pied entièrement suivi (aucun véhicule,",
                "train, eau, échelle, téléportation, recul…), distance parcourue contre le maximum physique SANS la marge par",
                "tick. Un speed hack réglé sous speedMarginPerTick (+10 à +20 %) y dépasse ; un sprint parfait non. Alerte",
                "« Speed » (renvoi seulement si movementSetback).")
                .define("speedSustained", true);
        SPEED_SOUTENUE_RATIO = b.comment("Vitesse soutenue : dépassement toléré du maximum physique (0,12 = +12 %).")
                .defineInRange("speedSustainedRatio", 0.12, 0.03, 1.0);
        SPEED_SOUTENUE_SECONDES = b.comment("Vitesse soutenue : durée comparée (secondes de déplacement suivi sans interruption).")
                .defineInRange("speedSustainedSeconds", 5, 2, 30);
        SPEED_SOUTENUE_DISTANCE_MIN = b.comment("Vitesse soutenue : distance minimale parcourue sur cette durée pour juger (blocs).")
                .defineInRange("speedSustainedMinBlocks", 12.0, 2.0, 200.0);
        CHECK_FAKE_LAG = b.comment(
                "Latence trafiquée (02/11, « faux lag ») : la latence keepalive de Minecraft (dont TaCZ se sert pour remonter le",
                "temps des hitbox, jusqu'à 1 s) comparée aux réponses aux transactions. Chez un joueur honnête la première est",
                "toujours plus petite (lag et gels compris) ; un faux lag retient les réponses keepalive. Alerte « Latence »",
                "seulement. Quel que soit ce réglage, les marges de Spartan ne suivent plus une latence gonflée. Nécessite",
                "transactions.")
                .define("fakeLag", true);
        FAKE_LAG_MARGIN_MS = b.comment("Faux lag : écart toléré (ms) entre une mesure keepalive et la plus grande réponse aux",
                "transactions des 30 dernières secondes.")
                .defineInRange("fakeLagMarginMs", 300, 100, 5000);
        FAKE_LAG_MIN_MS = b.comment("Faux lag : mesure keepalive en dessous de laquelle rien n'est suspect (ms).")
                .defineInRange("fakeLagMinMs", 350, 100, 5000);
        FAKE_LAG_SAMPLES = b.comment("Faux lag : mesures keepalive suspectes de suite avant l'alerte (une toutes les 15 s).")
                .defineInRange("fakeLagSamples", 3, 2, 20);
        SPEED_TOLERANCE = b.comment(
                "La vitesse maximale est recalculée à chaque tick avec la physique de vanilla : vitesse du",
                "joueur (effets, objets et armures de mods compris), sprint, sauts, glace, plafond bas, reculs et",
                "explosions avec leur valeur exacte, poussée des mobs. On ne peut pas accumuler d'élan en trichant",
                "un peu à chaque tick. Dépassement cumulé toléré sur ~1 s (blocs) avant signalement.")
                .defineInRange("speedToleranceBlocks", 0.5, 0.1, 5.0);

        CHECK_REACH = b.comment("Détection de portée d'attaque anormale (reach).").define("reach", true);
        REACH_DISTANCE = b.comment(
                "Portée max (blocs) entre l'œil de l'attaquant et la hitbox de la cible.",
                "Vanilla ~3.0. Une marge liée au ping du joueur est ajoutée automatiquement.")
                .defineInRange("reachDistance", 3.3, 2.5, 10.0);

        CHECK_KILLAURA = b.comment("Détection d'attaques hors du champ de vision (killaura).")
                .define("killaura", true);
        KILLAURA_MAX_ANGLE = b.comment("Angle max (degrés) entre le regard et la hitbox de la cible frappée.")
                .defineInRange("killauraMaxAngle", 60.0, 20.0, 180.0);

        CHECK_AUTOCLICKER = b.comment("Détection de clics trop rapides ou trop réguliers (autoclicker).")
                .define("autoclicker", true);
        AUTOCLICKER_MAX_CPS = b.comment("Nombre max de coups par seconde.")
                .defineInRange("autoclickerMaxCps", 20, 5, 100);

        CHECK_NUKER = b.comment("Détection de blocs cassés en masse (nuker).").define("nuker", true);
        NUKER_MAX_PER_TICK = b.comment("Nombre max de blocs cassés dans un même tick (un humain : 1).")
                .defineInRange("nukerMaxPerTick", 3, 2, 100);

        CHECK_FASTBREAK = b.comment("Détection de speedmine / fast-break (temps de minage trop court).")
                .define("fastbreak", true);
        FASTBREAK_RATIO = b.comment(
                "Signale si un bloc casse en moins de cette fraction du temps attendu (outil, enchantements",
                "et effets pris en compte), plusieurs fois de suite. Vanilla refuse déjà en dessous de 0.7.")
                .defineInRange("fastbreakRatio", 0.85, 0.5, 1.0);

        CHECK_EFFECTS = b.comment(
                "Détection d'effets illégaux (niveau ou durée impossibles). Le staff (op 2+) est ignoré.")
                .define("illegalEffects", true);
        EFFECT_MAX_LEVEL = b.comment("Niveau d'effet maximum autorisé (vanilla : II via potions/balises).")
                .defineInRange("effectMaxLevel", 5, 1, 255);
        EFFECT_MAX_MINUTES = b.comment("Durée maximum autorisée d'un effet, en minutes (Mauvais présage vanilla : 100).")
                .defineInRange("effectMaxMinutes", 120, 1, 100000);
        IGNORED_EFFECTS = b.comment(
                "Effets jamais signalés (ex : effets permanents donnés par l'armure d'un mod).")
                .defineList("ignoredEffects", List.of("minecraft:bad_omen", "minecraft:hero_of_the_village"),
                        o -> o instanceof String);
        b.pop();

        b.push("integrity");
        SILENT_CLIENT = b.comment(
                "Détection silencieuse : tout ce qui vient du jeu du joueur (jars, injection, défis, handshake,",
                "launcher, packs, shaders…) donne une ALERTE au staff (Discord + en jeu) avec les preuves, mais",
                "JAMAIS d'expulsion ni de ban automatique, et rien n'est affiché au joueur. Le staff le surveille",
                "en spectateur puis décide. false = ancien comportement (expulsion si alertOnly=false).")
                .define("silentClientDetections", true);
        CHECK_HANDSHAKE = b.comment(
                "Un client honnête envoie toujours ses infos (mods, identifiant) juste après la connexion.",
                "S'il ne le fait pas dans le délai, son client a probablement été modifié.")
                .define("handshake", true);
        HANDSHAKE_TIMEOUT = b.comment(
                "Délai (secondes) pour recevoir les infos du client. Un client chargé de 100 mods peut",
                "rester figé longtemps juste après la connexion : ne pas descendre trop bas.")
                .defineInRange("handshakeTimeoutSeconds", 60, 10, 600);
        CHECK_CLIENT_INTEGRITY = b.comment(
                "Le client signale des traces d'injection (agents Java, threads anonymes).",
                "Best-effort : un client modifié peut ne rien signaler.")
                .define("clientIntegrity", true);
        ALLOWED_JAVA_AGENTS = b.comment(
                "Agents Java autorisés (fragment du nom du fichier). VIDE sur HeraliZ (audit du 02/11) : le launcher HeraliZ",
                "n'en charge aucun, donc tout agent Java est un écart (refus en mode strict, alerte sinon). Un nom ici",
                "laissait passer en silence tout agent qui le portait (un outil d'injection renommé, par exemple).")
                .defineList("allowedJavaAgents", List.of(), o -> o instanceof String);
        REQUIRE_HARDENED_JVM = b.comment(
                "Exige que le jeu soit lancé avec les protections anti-injection",
                "(-XX:+DisableAttachMechanism). Le launcher officiel les ajoute : n'activer qu'une",
                "fois le launcher distribué, sinon tous les joueurs seraient signalés. Voir docs/LAUNCHER.md.")
                .define("requireHardenedJvm", false);
        CHECK_BUILD = b.comment(
                "Vérifie que le mod du joueur est EXACTEMENT le même build que celui du serveur.",
                "Sinon : expulsion avec consigne de relancer le launcher (pas une alerte de triche).")
                .define("buildCheck", true);
        STRICT_OFFICIAL = b.comment(
                "Jeu IDENTIQUE au jeu officiel, sinon connexion REFUSÉE (règle d'accès, comme le jeton du launcher, même",
                "en détection silencieuse). Seuls les écarts CERTAINS refusent : jar en plus, modifié ou manquant, config",
                "Mixin inconnue, mod chargé hors du launcher, agent Java / débogueur / options d'injection, jeu sans les",
                "protections du launcher, Spartan d'une autre version ou modifié (défi faux), infos ou contrôles jamais",
                "envoyés, classe d'un cheat connu. Les indices devinés (overlays, threads, DLL, programmes ouverts) restent",
                "des ALERTES. Le joueur lit seulement « relance le jeu depuis le launcher » ; le staff reçoit la raison.",
                "false : tout redevient une alerte (refus à tort : à couper ici, puis /recharger anticheat, sans redémarrer).")
                .define("strictOfficial", true);
        CHECK_CHALLENGE = b.comment(
                "Défi d'intégrité tournant : à intervalle aléatoire, le client doit prouver que son mod",
                "n'a pas été modifié. Chaque défi est différent (nombre, variante et classes aléatoires).")
                .define("challenge", true);
        CHALLENGE_MIN_SECONDS = b.comment("Intervalle minimum entre deux défis (secondes).")
                .defineInRange("challengeMinSeconds", 60, 10, 3600);
        CHALLENGE_MAX_SECONDS = b.comment("Intervalle maximum entre deux défis (secondes).")
                .defineInRange("challengeMaxSeconds", 240, 10, 7200);
        CHALLENGE_TIMEOUT_SECONDS = b.comment("Délai de réponse à un défi (secondes).")
                .defineInRange("challengeTimeoutSeconds", 20, 5, 120);
        TOUCHES_SURVEILLEES = b.comment(
                "Touches des menus de triche surveillées (codes GLFW), envoyées au jeu à la connexion (la liste n'est plus",
                "dans le jar du joueur). Un appui en jeu sur l'une d'elles, sans action du jeu attachée : alerte TricheMenu",
                "et capture. 96 = ², 344 = Maj droite (aucune action ne peut les prendre) ; autres possibles : 345 = Ctrl",
                "droit, 346 = Alt droit, 260 = Inser, 261 = Suppr, 268 = Origine, 269 = Fin, 266/267 = Page préc./suiv.,",
                "290 à 301 = F1 à F12. Ajouter une touche qu'un joueur peut prendre pour une action ne gêne pas (appui",
                "ignoré si une action y est attachée), mais une touche libre pressée par erreur donne une alerte.")
                .defineList("touchesSurveillees", List.of(96, 344), o -> o instanceof Integer i && i > 0 && i < 400);
        STRICT_SANS_REPONSE = b.comment(
                "Mode strict : contrôles d'intégrité restés sans réponse, de suite, EN COURS DE PARTIE, avant de refuser le",
                "jeu (un jeu honnête répond toujours : le contrôle tourne à part du jeu). 0 = jamais (alerte seulement). Un jeu",
                "qui n'a jamais répondu depuis la connexion est refusé dès la 2e absence, comme avant.")
                .defineInRange("strictMissedScans", 3, 0, 20);
        b.pop();

        b.comment("Launcher officiel : jeton de lancement signé + empreinte du dossier mods.",
                "Voir docs/LAUNCHER.md pour l'intégration côté launcher.")
                .push("launcher");
        LAUNCHER_SECRET = b.comment(
                "Secret partagé avec le launcher (ou son serveur d'authentification) pour signer les jetons.",
                "Vide = vérification désactivée. Au moins 32 caractères aléatoires. NE JAMAIS LE PUBLIER.")
                .define("launcherSecret", "");
        LAUNCHER_TOKEN_REQUIRED = b.comment(
                "false : un jeton absent/invalide donne une ALERTE seulement.",
                "true  : connexion REFUSÉE sans jeton valide du launcher HeraliZ (CurseForge, autre launcher,",
                "jeton de plus de 6 h), même en détection silencieuse : c'est une règle d'accès. Activer une fois le",
                "launcher distribué à tous les joueurs. Des mods différents du modpack restent une simple alerte.")
                .define("tokenRequired", false);
        CAPTURE_REQUIRED = b.comment(
                "true : connexion REFUSÉE si le joueur n'a pas accepté les captures d'écran dans le launcher",
                "(fenêtre « Autorisation de l'anticheat », launcher 1.9.0 ou plus récent).")
                .define("captureRequired", true);
        ALLOWED_MODS_HASHES = b.comment(
                "Empreintes de dossier mods autorisées (vide = non vérifié). L'empreinte de chaque joueur",
                "est écrite dans la console à sa connexion : ajoutez ici celle(s) de votre modpack officiel.")
                .defineList("allowedModsHashes", List.of(), o -> o instanceof String);
        LAUNCHER_LIEN = b.comment(
                "Lien de téléchargement officiel du launcher, écrit en entier dans les messages de refus (launcher pas à",
                "jour, launcher qui ne répond pas, jeu lancé hors du launcher). Seul endroit de cette adresse côté serveur.",
                "Par défaut : le fichier Windows présenté par la page Launcher du site (Mac et Linux : page Launcher du site).",
                "Doit commencer par https://heraliz.fr/ (sinon le lien par défaut est utilisé).")
                .define("lienTelechargement", LIEN_LAUNCHER_DEFAUT);
        b.pop();

        b.comment("Gardien : l'anticheat du launcher HeraliZ. Pendant la partie, le launcher reste en arrière-plan et regarde",
                "depuis l'extérieur du jeu les programmes de triche connus (Cheat Engine, injecteurs, débogueurs,",
                "décompilateurs) et les jars du jeu. Seuls les noms de la liste du launcher trouvés arrivent, jamais la liste",
                "des programmes. Depuis Spartan 2.10.0 et le launcher 1.16.0 (audit du 02/11), le SERVEUR vérifie lui-même",
                "chaque rapport : signé par le launcher avec une clé liée au jeton du site, numéroté, avec le défi tiré par le",
                "serveur pour la connexion. Le jeu ne fait que le transmettre : il ne peut plus inventer un rapport « propre ».",
                "Toujours des ALERTES au staff (« Gardien », « Gardien muet »), jamais d'expulsion, sauf required,",
                "ancienLauncher = \"refuser\", preuveExigee = \"refuser\" (à la connexion) et les programmes d'injection",
                "(section [injection]).")
                .push("gardien");
        GARDIEN_ENABLED = b.comment("Active le Gardien.").define("enabled", true);
        GARDIEN_REQUIRED = b.comment(
                "true : connexion REFUSÉE si le jeu a été lancé sans le Gardien (launcher plus ancien que 1.14.0,",
                "autre lanceur), avec le message « ton launcher n'est pas à jour ». Vrai par défaut depuis le 03/11.")
                .define("required", true);
        GARDIEN_SILENCE_SECONDS = b.comment(
                "Sans rapport du Gardien depuis ce temps (launcher fermé de force) : alerte « Gardien muet ».")
                .defineInRange("silenceSeconds", 90, 30, 3600);
        GARDIEN_CAPTURE = b.comment("Capture d'écran demandée quand un programme de triche est vu (si le joueur l'a",
                "autorisée).").define("captureOnTool", true);
        GARDIEN_IGNORED_TOOLS = b.comment("Noms de la liste du launcher à ne plus signaler (fausses alertes), ex. \"injector\".")
                .defineList("ignoredTools", List.of(), o -> o instanceof String);
        GARDIEN_ANCIEN_LAUNCHER = b.comment(
                "Launcher 1.15.x ou plus ancien (jeton sans clé du Gardien) : ses rapports ne peuvent pas être prouvés, un jeu",
                "modifié peut les inventer. \"noter\" : écrit seulement dans « Jeu validé » ; \"alerte\" : une alerte",
                "« Gardien » par connexion ; \"refuser\" : connexion refusée (« lancez le jeu depuis le launcher à jour »).",
                "Dans tous les cas, un joueur déjà venu avec un Gardien prouvé (30 derniers jours) qui revient avec un ancien",
                "launcher donne une alerte. Message du refus : « ton launcher n'est pas à jour, ferme-le et rouvre-le » (03/11 :",
                "\"refuser\" par défaut, le launcher 1.16 étant publié ; un ancien launcher officiel est invité à se mettre à jour).")
                .defineInList("ancienLauncher", "refuser", List.of("noter", "alerte", "refuser"));
        GARDIEN_DEFI_SECONDS = b.comment(
                "Défi du Gardien renouvelé toutes les N secondes : un rapport n'est « frais » que s'il porte le dernier ou",
                "l'avant-dernier défi. Plus bas = rejeu plus court, mais garder au moins 3 fois l'écart entre deux rapports",
                "du launcher (10 à 20 s).")
                .defineInRange("defiSeconds", 60, 45, 600);
        GARDIEN_PREUVE_EXIGEE = b.comment(
                "Launcher 1.16 ou plus récent (clé du Gardien liée au jeton) : il doit PROUVER qu'il veille dans les",
                "preuveSecondes qui suivent le /login (un rapport signé avec le défi de la connexion). Un programme qui imite le",
                "launcher sans son Gardien, ou un jeu qui transmet un rapport qu'il n'a pas reçu du launcher (signature fausse),",
                "n'y arrive pas. \"refuser\" : connexion refusée avec un message clair (relancer depuis le launcher et le laisser",
                "ouvert) ; \"alerte\" : alerte « Gardien » seulement. Après cette première preuve, un launcher qui se tait reste",
                "une alerte « Gardien muet » (jamais d'expulsion en pleine partie : une déconnexion en combat tue).")
                .defineInList("preuveExigee", "refuser", List.of("alerte", "refuser"));
        GARDIEN_PREUVE_SECONDES = b.comment("Délai pour la première preuve du Gardien après le /login (secondes). Un launcher",
                "honnête la donne en 15 à 40 s (un rapport toutes les 10 à 20 s, défi envoyé dès le /login).")
                .defineInRange("preuveSecondes", 180, 45, 600);
        b.pop();

        b.comment("Injection (03/11, demande du propriétaire) : alerte Discord + EXPULSION directe, même en détection",
                "silencieuse et même si strictOfficial est coupé. Seulement les traces CERTAINES d'un code étranger dans le",
                "jeu (aucun logiciel honnête n'en laisse). Restent des ALERTES : DLL au nom ou à l'emplacement douteux, overlay",
                "inconnu (Discord, Steam, OBS, NVIDIA… connus sont ignorés), threads sans nom, DLL chargée en cours de partie,",
                "débogueurs, décompilateurs et gestionnaires de processus ouverts, Gardien muet, jar changé pendant la partie.",
                "Une capture d'écran est demandée d'abord (si autorisée), l'expulsion suit 5 s plus tard.")
                .push("injection");
        INJECTION_EXPULSER = b.comment("Expulse le joueur (false : alertes seulement, comme avant).")
                .define("expulser", true);
        INJECTION_CAPTURE = b.comment("Capture d'écran avant l'expulsion (si le joueur l'a autorisée).")
                .define("capture", true);
        INJECTION_DEFI = b.comment("Réponse fausse au défi d'intégrité (Spartan du jeu modifié, fichier ou mémoire) : expulsion.")
                .define("defiFaux", true);
        INJECTION_INDICES = b.comment(
                "Indices FORTS du contrôle d'intégrité qui expulsent (début de leur clé) : attach = programme attaché au jeu en",
                "cours de partie ; tamper: = anticheat modifié en mémoire ; class: = paquet d'un client de triche connu ;",
                "jvm:-javaagent / -agentlib / -agentpath / -xbootclasspath / -djava.system.class.loader /",
                "-djdk.attach.allowattachself = code injecté au lancement (agent, débogueur…) ; inject:thread: = thread",
                "démarré hors de tout module (DLL cachée) ; inject:hook: = affichage détourné vers du code sans module.",
                "19/11 : jvm:-dcom.sun.management / jvm:-xx:+managementserver = contrôle à distance de Java (JMX) ouvert au",
                "lancement ; natif:agent: = bibliothèque d'agent Java ou de débogueur (instrument, jdwp) chargée dans le jeu sans",
                "option de lancement ; inject:redef: = classe du jeu ou de l'anticheat modifiée en mémoire après son chargement.")
                .defineList("indices", List.of("attach", "tamper:", "class:", "jvm:-javaagent", "jvm:-agentlib",
                        "jvm:-agentpath", "jvm:-xbootclasspath", "jvm:-djava.system.class.loader",
                        "jvm:-djdk.attach.allowattachself", "inject:thread:", "inject:hook:", "jvm:-dcom.sun.management",
                        "jvm:-xx:+managementserver", "natif:agent:", "inject:redef:"), o -> o instanceof String);
        INJECTION_A_CONFIRMER = b.comment(
                "Indices de la liste ci-dessus qui doivent être revus au contrôle suivant (demandé aussitôt) avant l'expulsion :",
                "code natif caché, dont une trace passagère d'un seul relevé est concevable.")
                .defineList("aConfirmer", List.of("inject:thread:", "inject:hook:"), o -> o instanceof String);
        INJECTION_OUTILS = b.comment(
                "Programmes vus par le Gardien du launcher qui expulsent (noms de la liste du launcher) : injecteurs et",
                "éditeurs de mémoire. Les autres (débogueurs, Process Hacker, décompilateurs…) restent des alertes.")
                .defineList("outils", List.of("cheatengine", "cheat engine", "extremeinjector", "extreme injector", "xenos",
                        "ghinjector", "gh injector", "dllinjector", "kdmapper", "artmoney", "squalr"), o -> o instanceof String);
        INJECTION_RODAGE = b.comment(
                "Règles « en rodage » (19/11) : jamais essayées sur de vrais PC de joueurs. Disjoncteur : si rodageJoueurs PC",
                "DIFFÉRENTS les déclenchent en moins de rodageMinutes, la règle est suspendue (alerte seulement, plus",
                "d'expulsion) pendant rodageRepriseMinutes, puis remise en service toute seule ; le staff est prévenu les deux",
                "fois (« Règle suspendue », « Règle remise en service »). Un PC = son compte, son bloc d'adresses IP, ses",
                "identifiants matériels et la clé du Gardien de son lancement : plusieurs comptes sur un PC, ou plusieurs PC",
                "derrière la même connexion, comptent pour",
                "un ; un PC qui a déjà coupé une règle ne la coupe plus seul (jusqu'au redémarrage) : il faut au moins un PC",
                "nouveau parmi les rodageJoueurs ; seuls, les mêmes PC restent expulsés. Une règle qui se trompe n'expulse",
                "jamais plus de rodageJoueurs - 1 PC nouveaux d'affilée. gardien:dll: = bibliothèque d'agent Java ou",
                "de débogueur vue DANS le jeu par le launcher ; gardien:cle: = clé du Gardien réutilisée (launcher imité) ;",
                "packs: = refus d'un joueur qui a un pack de textures ajouté par lui ([resources] refuseCustomResourcePacks).",
                "Vider la liste une fois les règles éprouvées (une semaine sans « Règle suspendue »).")
                .defineList("rodage", List.of("natif:agent:", "inject:redef:", "gardien:dll:", "gardien:cle:", "packs:"),
                        o -> o instanceof String);
        INJECTION_RODAGE_JOUEURS = b.comment(
                "PC différents qui suspendent une règle en rodage (0 = disjoncteur coupé : la règle expulse toujours).")
                .defineInRange("rodageJoueurs", 3, 0, 1000);
        INJECTION_RODAGE_MINUTES = b.comment("Durée pendant laquelle ces PC sont comptés (minutes).")
                .defineInRange("rodageMinutes", 60, 1, 10080);
        INJECTION_RODAGE_REPRISE = b.comment(
                "Minutes avant qu'une règle suspendue se remette en service toute seule (0 = suspendue jusqu'au redémarrage).")
                .defineInRange("rodageRepriseMinutes", 60, 0, 10080);
        b.pop();

        b.comment("Tirs TaCZ analysés par le serveur (audit du 02/11, point 14) : seuls les tirs qui touchent un JOUEUR comptent",
                "(ni zombies, ni PNJ, ni bots). Toujours des ALERTES « Tirs » au staff avec les chiffres, jamais de coup annulé ni",
                "de sanction. Un résumé de chaque session (tirs, touches, têtes, refus) est écrit dans config/spartan/tirs.log",
                "pour régler les seuils : commencer haut, baisser en regardant le journal.")
                .push("tirs");
        TIRS_ENABLED = b.comment("Active l'analyse des tirs TaCZ.").define("enabled", true);
        TIRS_HISTORIQUE = b.comment("Touches de joueurs gardées par tireur (les plus récentes).")
                .defineInRange("historyHits", 40, 10, 500);
        TIRS_TOUCHES_MIN = b.comment("Tirs à la tête : touches à distance (distanceMin) nécessaires avant de juger.")
                .defineInRange("headshotMinHits", 25, 5, 500);
        TIRS_RATIO_TETE = b.comment("Tirs à la tête : part des touches à distance qui touchent la tête, au-delà = alerte.")
                .defineInRange("headshotRatio", 0.75, 0.3, 1.0);
        TIRS_DISTANCE_MIN = b.comment("Tirs à la tête : seules les touches à au moins cette distance comptent (blocs).")
                .defineInRange("distanceMin", 10.0, 0.0, 200.0);
        TIRS_COUP_SEC_DEGRES = b.comment("« Coup sec » : mouvement de visée (degrés) en moins de 100 ms juste avant le tir.")
                .defineInRange("snapDegrees", 35.0, 10.0, 180.0);
        TIRS_COUPS_SECS_MAX = b.comment("« Coups secs » suivis d'un tir à la tête, sur les touches gardées, avant l'alerte.")
                .defineInRange("snapHeadshots", 8, 2, 500);
        TIRS_REFUS_CADENCE = b.comment("Tirs refusés par TaCZ pour cadence trop rapide (COOL_DOWN) dans la fenêtre : alerte.")
                .defineInRange("cooldownRefusals", 15, 3, 1000);
        TIRS_REFUS_PART = b.comment("Tirs refusés pour cadence : part minimale des tirs de la fenêtre (refusés / refusés + acceptés)",
                        "pour l'alerte. Un « rapid fire » se fait refuser un tir sur deux ou plus ; un joueur honnête presque jamais.")
                .defineInRange("cooldownRatio", 0.2, 0.0, 1.0);
        TIRS_REFUS_HORLOGE = b.comment("Tirs refusés par TaCZ pour horloge des tirs incohérente (NETWORK_FAIL, aussi en cas",
                        "de gros lag) dans la fenêtre : alerte.")
                .defineInRange("networkRefusals", 40, 5, 1000);
        TIRS_REFUS_SECONDES = b.comment("Fenêtre de comptage des tirs refusés (secondes).")
                .defineInRange("refusalSeconds", 10, 2, 600);
        TIRS_JOURNAL = b.comment("Résumé de chaque session de tir dans config/spartan/tirs.log.").define("journal", true);
        TIRS_CADENCE = b.comment("Cadence réelle (19/11) : TaCZ juge la cadence sur l'heure écrite par le jeu du joueur ; un jeu modifié",
                        "envoyait d'un coup une rafale datée à la cadence de l'arme (jusqu'à 700 ms de tirs dans le même tick, 8 balles",
                        "d'un fusil à 600 coups/min). Chaque tir est aussi daté par son arrivée sur le réseau : une rafale arrivée d'un",
                        "coup est ÉTALÉE à la cadence de l'arme (tirs joués un peu plus tard, aucun perdu). Les à-coups du réseau",
                        "(rafaleToleranceMs) et les tirs groupés par une coupure du réseau passent sans rien. false = TaCZ seul.")
                .define("cadenceReelle", true);
        TIRS_RAFALE_TOLERANCE = b.comment("Cadence réelle : avance (ms) que les heures des tirs peuvent prendre sur leur arrivée sans",
                        "rien faire (à-coups du réseau). 150 = au plus 2 ou 3 tirs d'un coup au lieu de 8.")
                .defineInRange("rafaleToleranceMs", 150, 50, 1000);
        TIRS_RAFALE_ATTENTE = b.comment("Cadence réelle : un tir qui devrait attendre plus que ça (ms) pour suivre la cadence de l'arme",
                        "est refusé (cadence soutenue plus rapide que l'arme). Un joueur honnête n'attend jamais plus de 200 ms.")
                .defineInRange("rafaleAttenteMaxMs", 1000, 200, 5000);
        TIRS_RAFALE_ALERTE = b.comment("Cadence réelle : tirs étalés de plus de 450 ms moins rafaleToleranceMs (300 ms par défaut : aucun",
                        "jeu honnête n'y arrive, TaCZ refuse lui-même un tir en retard de plus de ~400 ms) ou refusés, en 60 s,",
                        "avant l'alerte « Tirs » au staff.")
                .defineInRange("rafaleAlerte", 8, 2, 1000);
        TIRS_RECUL_MESURE = b.comment("Recul des hitbox (19/11) : une balle est jugée là où la cible était il y a « ping du tireur »",
                        "(jusqu'à ServerHitboxLatencyMaxSaveMs de tacz-common.toml). Ce ping est celui mesuré à chaque tick par les",
                        "transactions (23/12), pas la moyenne lente de Minecraft, qu'un seul gel fausse pendant une minute ; un faux",
                        "lag ne fait plus toucher un joueur déjà à couvert. false : le ping de Minecraft. Nécessite transactions.")
                .define("reculPingMesure", true);
        TIRS_VISEE_FORCEE = b.comment("Visée forcée (19/11, « silent aim ») : un aimbot discret ne bouge pas l'écran du tricheur ; il envoie",
                        "une visée tournée vers un joueur juste avant le tir, puis la vraie visée au paquet suivant. Le serveur voit",
                        "les paquets dans l'ordre : visée d'avant, visée du tir (sur un joueur), visée d'après (revenue à celle",
                        "d'avant). Compté seulement si la visée du tir est sur un joueur que les deux autres ne visent pas. ALERTE",
                        "seulement, jamais de tir annulé ; chaque cas est noté dans config/spartan/tirs.log.")
                .define("viseeForcee", true);
        TIRS_VISEE_COUP = b.comment("Visée forcée : saut minimal de la visée (degrés) vers le joueur, puis en revenant.")
                .defineInRange("viseeForceeDegres", 15.0, 8.0, 90.0);
        TIRS_VISEE_RETOUR = b.comment("Visée forcée : la visée d'après revient à moins de ces degrés de celle d'avant.")
                .defineInRange("viseeRetourDegres", 4.0, 1.0, 15.0);
        TIRS_VISEE_ALERTE = b.comment("Visée forcée : cas en 10 minutes avant l'alerte « Tirs » au staff.")
                .defineInRange("viseeForceeAlerte", 4, 1, 100);
        b.pop();

        b.comment("Interactions impossibles pour un jeu honnête (19/11) : Minecraft ne vérifie que la distance d'un clic droit",
                "(6 blocs), jamais ce qu'il y a entre le joueur et l'objet. Un jeu modifié ouvrait à travers un mur les",
                "conteneurs du loot (salles à carte comprises, sans carte), les coffres T7, les caisses des largages, fouillait",
                "un joueur à terre derrière un mur. Le serveur refait le rayon du jeu : le clic à travers un mur (seuls les blocs",
                "avec une collision arrêtent le rayon) ou hors de portée ne fait rien (« Tu ne vois pas ça d'ici. »). Chaque",
                "refus est noté dans config/spartan/interactions.log ; ALERTE « Interaction » au staff à partir de alerteApres",
                "refus, jamais de sanction. Pas jugés : créatif, spectateur, passager d'un véhicule, juste après une",
                "téléportation. Les bases de CRac gardent leur propre refus.")
                .push("interactions");
        INTER_ENABLED = b.comment("Active le contrôle des interactions.").define("enabled", true);
        INTER_LIGNE = b.comment("Refuse l'ouverture quand aucune ligne de vue n'existe entre les yeux et l'objet.")
                .define("ligneDeVue", true);
        INTER_PORTEE = b.comment("Refuse l'ouverture au-delà de la portée du joueur (4,5 blocs pour un bloc, 3 pour une entité)",
                        "+ margePortee.")
                .define("portee", true);
        INTER_MARGE = b.comment("Marge ajoutée à la portée (blocs) : les yeux du joueur vus par le serveur ont un tick de retard.")
                .defineInRange("margePortee", 1.0, 0.3, 3.0);
        INTER_ENTITES = b.comment("Contrôle aussi le clic droit sur une entité (joueur à terre, caisse d'un largage, véhicule…).")
                .define("entites", true);
        INTER_CIBLE_CACHEE = b.comment("Coup ou clic droit sur un joueur que l'anti-ESP cache à ce joueur depuis plus que son ping",
                        "+ 300 ms (son jeu n'a pas ce joueur : paquet fabriqué) : refusé.")
                .define("cibleCachee", true);
        INTER_BLOCS = b.comment("Blocs contrôlés en plus de ceux qui ouvrent un écran (conteneurs, coffres) : « mod:* » ou",
                        "identifiants exacts. Les conteneurs du loot T2-T6 n'ont pas d'écran à eux : ils sont dans cette liste.")
                .defineList("blocs", List.of("heraliz_loot:*", "airstrike:*"), o -> o instanceof String);
        INTER_MULTI = b.comment("Mods dont les objets occupent plusieurs blocs : les blocs d'un même objet ne se cachent pas l'un",
                        "l'autre (conteneur de deux mètres, caisse longue).")
                .defineList("multiBlocs", List.of("heraliz_loot"), o -> o instanceof String);
        INTER_ALERTE = b.comment("Refus avant l'alerte au staff (dans fenetreMinutes). Un refus isolé (décalage du réseau) ne",
                        "donne pas d'alerte.")
                .defineInRange("alerteApres", 3, 1, 100);
        INTER_FENETRE = b.comment("Fenêtre (minutes) dans laquelle les refus s'additionnent.")
                .defineInRange("fenetreMinutes", 10, 1, 240);
        b.pop();

        b.comment("Validation du jeu à chaque connexion (demande du propriétaire, 27/10). Une fois le joueur vérifié (jeton",
                "du launcher + /login), quand le jeton est accepté, le défi d'intégrité réussi et le premier contrôle",
                "d'intégrité terminé sans rien de suspect (jeu identique au jeu officiel) : « ✅ Jeu validé » dans le fil",
                "Discord du joueur et une ligne dans la console, une fois par connexion. Sinon, au bout du délai :",
                "« ⚠️ Validation jamais reçue » au staff (fil du joueur, « Informations du staff », staff en jeu) avec ce qui",
                "manque. Un joueur sans message de validation n'a donc jamais été validé. Bots ignorés.")
                .push("validation");
        VALIDATION_ENABLED = b.comment("Active les messages de validation du jeu.").define("enabled", true);
        VALIDATION_TIMEOUT = b.comment(
                "Délai (secondes) après le /login pour que le jeu soit validé, sinon alerte au staff. Un jeu honnête",
                "est validé en 10 à 20 s (premier contrôle 3 à 8 s après la connexion, premier défi 2 à 6 s).")
                .defineInRange("timeoutSeconds", 60, 20, 600);
        b.pop();

        b.comment("Correction instantanée : le tricheur détecté ne profite pas de sa triche.",
                "Indépendant de alertOnly : ne bannit personne, annule seulement l'avantage.")
                .push("mitigation");
        MITIGATE_MOVEMENT = b.comment("Fly / Speed : renvoie le joueur à sa dernière position au sol.")
                .define("movementSetback", true);
        MITIGATE_COMBAT = b.comment("Reach / KillAura / AutoClicker : annule le coup.")
                .define("cancelCombat", true);
        COMBAT_LOCK_SECONDS = b.comment("Après une détection de combat, coups bloqués pendant N secondes (0 = non).")
                .defineInRange("combatLockSeconds", 3, 0, 300);
        MITIGATE_BLOCKS = b.comment("Nuker / FastBreak : le bloc n'est pas cassé.")
                .define("cancelBlocks", true);
        BLOCK_LOCK_SECONDS = b.comment("Après une détection de minage, casse bloquée pendant N secondes (0 = non).")
                .defineInRange("blockLockSeconds", 3, 0, 300);
        MITIGATE_EFFECTS = b.comment("IllegalEffect : retire l'effet illégal immédiatement.")
                .define("removeIllegalEffects", true);
        b.pop();

        b.push("bans");
        IP_BAN_HOURS = b.comment(
                "Durée max (heures) du ban d'IP qui accompagne un /banpc. 0 = ne jamais bannir l'IP.",
                "Une IP est souvent partagée (4G, box familiale, lycée) : un ban d'IP long bannit des innocents.",
                "Le ban de compte et le ban matériel, eux, gardent la durée demandée.")
                .defineInRange("ipBanHours", 72, 0, 87600);
        ALERT_SAME_IP = b.comment(
                "Alerte le staff quand un joueur se connecte avec l'IP d'un joueur banni (sans l'expulser).")
                .define("alertSameIp", true);
        DATA_RETENTION_DAYS = b.comment(
                "RGPD : les IP et identifiants matériels des joueurs NON bannis sont supprimés",
                "après N jours sans connexion. Les joueurs bannis sont conservés tant que le ban est actif.")
                .defineInRange("playerDataRetentionDays", 180, 7, 3650);
        b.pop();

        b.push("resources");
        BLOCK_RESOURCE_PACKS = b.comment(
                "Interdit les packs de ressources (textures) ajoutés par le joueur.",
                "Le pack du serveur reste autorisé. Pour IMPOSER le pack du serveur, mettez aussi",
                "require-resource-pack=true dans server.properties.")
                .define("blockCustomResourcePacks", true);
        REFUSE_RESOURCE_PACKS = b.comment(
                "19/11 (décision du propriétaire) : true = un joueur qui a encore un pack de textures AJOUTÉ PAR LUI actif",
                "(dossiers resourcepacks / kiwipacks du jeu, « file/… ») est REFUSÉ à la connexion, avec un message clair qui",
                "lui dit lequel retirer (jamais de ban) ; false = alerte seulement. Jamais compté : le pack de base de",
                "Minecraft, les ressources des mods, nos packs rangés dans nos jars, celui du serveur. Le launcher 1.18.0 met",
                "ces packs de côté avant la partie. Mise en place prudente : règle « packs: » de [injection] rodage.")
                .define("refuseCustomResourcePacks", true);
        ALLOWED_RESOURCE_PACKS = b.comment("Packs de ressources autorisés en plus de ceux du serveur et du jeu.")
                .defineList("allowedResourcePacks", List.of(), o -> o instanceof String);
        BLOCK_SHADERS = b.comment(
                "Interdit les shaders (Iris / Oculus / OptiFine). Détection best-effort côté client.",
                "Le plus sûr : ne pas inclure de mod de shaders dans le modpack officiel — le launcher",
                "empêche alors d'en ajouter un.")
                .define("blockShaders", true);
        ALLOWED_SHADERPACKS = b.comment("Shaderpacks autorisés (identifiant en minuscules). Vide = aucun.")
                .defineList("allowedShaderpacks", List.of(), o -> o instanceof String);
        b.pop();

        b.push("modscan");
        BLACKLISTED_MODS = b.comment(
                "Mods interdits détectés à la connexion (identifiants en minuscules).",
                "ATTENTION : best-effort. Un client modifié peut cacher ses mods. À compléter.")
                .defineList("blacklistedMods",
                        List.of("wurst", "meteor", "meteorclient", "impact", "aristois", "future",
                                "inertia", "liquidbounce", "sigma", "rise", "novoline", "doomsday",
                                "vape", "autoaim", "cheatutils", "xray", "xraymod"),
                        o -> o instanceof String);
        b.pop();

        b.comment("Contrôle d'intégrité du client : à la connexion puis à intervalle aléatoire, le jeu du",
                "joueur envoie ce qu'il a VRAIMENT chargé (jars, modules, configs Mixin, agents Java, code",
                "d'origine inconnue, DLL injectées…). Comparé au client de référence (/spartan reference learn).",
                "Alerte silencieuse au staff, jamais d'expulsion (voir integrity.silentClientDetections).")
                .push("scan");
        SCAN_ENABLED = b.comment("Active le contrôle d'intégrité du client.").define("enabled", true);
        SCAN_FIRST_MIN = b.comment("Premier contrôle après la connexion : délai minimum (secondes).")
                .defineInRange("firstScanMinSeconds", 10, 3, 600);
        SCAN_FIRST_MAX = b.comment("Premier contrôle après la connexion : délai maximum (secondes).")
                .defineInRange("firstScanMaxSeconds", 30, 3, 600);
        SCAN_INTERVAL_MIN = b.comment("Contrôles suivants : intervalle aléatoire minimum (secondes).")
                .defineInRange("intervalMinSeconds", 180, 30, 86400);
        SCAN_INTERVAL_MAX = b.comment("Contrôles suivants : intervalle aléatoire maximum (secondes).")
                .defineInRange("intervalMaxSeconds", 480, 30, 86400);
        SCAN_IMMEDIAT_ECART = b.comment("Contrôle immédiat (08/11) : une touche des menus de triche ou la veille du jeu (code",
                        "natif ou Java apparu en cours de partie) lance tout de suite un contrôle complet. Écart minimum entre deux",
                        "contrôles immédiats d'un même joueur (secondes) ; 0 = coupé (on attend le contrôle au hasard suivant).")
                .defineInRange("immediateScanGapSeconds", 60, 0, 3600);
        SCAN_TIMEOUT = b.comment("Délai de réponse d'un contrôle (secondes). Deux absences de suite = alerte.")
                .defineInRange("responseTimeoutSeconds", 90, 15, 600);
        SCAN_RENDER_SAMPLES = b.comment(
                "Échantillons de la pile du thread de rendu par contrôle (~50 ms chacun) : un ESP injecté",
                "s'exécute à chaque image et finit par y apparaître. 0 = désactivé.")
                .defineInRange("renderSamples", 40, 0, 200);
        SCAN_MIXIN_WATCH = b.comment(
                "Classes sensibles du jeu : le contrôle relève chaque Mixin qui les modifie (rendu = ESP / X-ray,",
                "mouvement = fly / speed / NoSlow, réseau, souris = aimbot…). Une config Mixin inconnue qui en",
                "touche une est un indice fort. Ajoutez les classes de TaCZ ou d'autres mods à protéger.")
                .defineList("mixinWatchClasses", List.of(
                        "net.minecraft.client.renderer.LevelRenderer",
                        "net.minecraft.client.renderer.GameRenderer",
                        "net.minecraft.client.renderer.LightTexture",
                        "net.minecraft.client.renderer.FogRenderer",
                        "net.minecraft.client.renderer.ItemBlockRenderTypes",
                        "net.minecraft.client.renderer.ScreenEffectRenderer",
                        "net.minecraft.client.renderer.entity.EntityRenderer",
                        "net.minecraft.client.renderer.entity.LivingEntityRenderer",
                        "net.minecraft.client.renderer.entity.EntityRenderDispatcher",
                        "net.minecraft.client.renderer.entity.player.PlayerRenderer",
                        "net.minecraft.client.renderer.culling.Frustum",
                        "net.minecraft.client.renderer.block.BlockRenderDispatcher",
                        "net.minecraft.client.renderer.block.ModelBlockRenderer",
                        "net.minecraft.client.renderer.block.LiquidBlockRenderer",
                        "net.minecraft.client.player.LocalPlayer",
                        "net.minecraft.client.player.KeyboardInput",
                        "net.minecraft.client.multiplayer.MultiPlayerGameMode",
                        "net.minecraft.client.multiplayer.ClientPacketListener",
                        "net.minecraft.client.multiplayer.ClientLevel",
                        "net.minecraft.client.Minecraft",
                        "net.minecraft.client.MouseHandler",
                        "net.minecraft.client.KeyboardHandler",
                        "net.minecraft.client.Timer",
                        "net.minecraft.client.gui.Gui",
                        "net.minecraft.network.Connection",
                        "net.minecraft.world.entity.Entity",
                        "net.minecraft.world.entity.LivingEntity",
                        "net.minecraft.world.entity.player.Player",
                        "net.minecraft.world.level.block.Block",
                        "net.minecraft.world.level.block.state.BlockBehaviour$BlockStateBase"), o -> o instanceof String);
        SCAN_CLASS_PROBES = b.comment(
                "Classes de clients de triche connus, cherchées dans le jeu du joueur. Cette liste n'est",
                "jamais dans le jar : les développeurs de cheats ne la voient pas. À compléter avec les",
                "classes trouvées dans les preuves des tricheurs attrapés.",
                "Depuis le 02/11 : seule l'empreinte salée de leur PAQUET part au jeu (cherché dans les modules et les",
                "chargeurs de classes) ; les paquets de Minecraft, Forge, Java et Spartan ne sont jamais cherchés.")
                .defineList("classProbes", List.of(
                        "baritone.api.BaritoneAPI",
                        "net.wurstclient.WurstClient",
                        "meteordevelopment.meteorclient.MeteorClient",
                        "meteordevelopment.orbit.EventBus",
                        "net.ccbluex.liquidbounce.LiquidBounce",
                        "pro.mikey.xray.XRay"), o -> o instanceof String);
        SCAN_PROCESS_PATTERNS = b.comment(
                "Programmes de triche / d'injection : signalés s'ils tournent sur le PC du joueur (morceau du",
                "nom de l'exécutable, minuscules). Seuls les programmes correspondants sont envoyés au serveur.",
                "Depuis le 02/11 : envoyés au jeu en empreintes salées (seules les longueurs se voient).")
                .defineList("processPatterns", List.of(
                        "cheatengine", "processhacker", "systeminformer", "x64dbg", "x32dbg", "ollydbg",
                        "injector", "xenos", "recaf", "jd-gui", "bytecode-viewer"), o -> o instanceof String);
        SCAN_NATIVE_PATTERNS = b.comment(
                "Morceaux de noms de DLL suspectes chargées dans le jeu (une DLL chargée depuis le dossier",
                "temporaire, Téléchargements ou le Bureau est signalée dans tous les cas).",
                "Depuis le 02/11 : jugés sur le serveur, jamais envoyés au jeu.")
                .defineList("nativePatterns", List.of("inject", "cheat", "hack", "aimbot", "xray", "vape"),
                        o -> o instanceof String);
        SCAN_OVERLAYS = b.comment(
                "Overlays connus qui se branchent sur l'affichage ou se chargent dans le jeu (morceaux de noms de DLL) :",
                "ignorés, sauf s'ils viennent du dossier temporaire, des Téléchargements, du Bureau ou du dossier du jeu",
                "(où un vrai overlay n'est jamais). Jugé sur le serveur : la liste n'est plus dans le jar du joueur (02/11).")
                .defineList("overlays", List.of("discord", "gameoverlayrenderer", "graphics-hook", "obs-", "nvspcap",
                        "nvinject", "nvd3dum", "nvoglv", "rtsshooks", "rtss", "medal", "overwolf", "owclient", "rivatuner",
                        "action_x64", "bdcam", "fraps", "xsplit", "amdhook", "atidxx", "steam", "epicgames", "uplay",
                        "galaxy", "radeon", "igdumd", "igo64", "eosovh"), o -> o instanceof String);
        b.pop();

        b.comment("Anti-ESP / anti-wallhack : le serveur n'envoie plus un joueur à un autre tant qu'aucune ligne",
                "de vue n'existe entre eux (murs, bâtiments, sous-sols). Un ESP ou un wallhack, même injecté et",
                "indétectable, n'a alors rien à afficher. Les cas où le jeu a besoin du joueur sont gérés : tirs TaCZ",
                "et voix (Simple Voice Chat) le montrent aux joueurs à portée d'oreille, coéquipiers toujours visibles.",
                "Coût mesurable avec /spartan esp.")
                .push("antiEsp");
        ESP_ENABLED = b.comment("Active l'anti-ESP.").define("enabled", true);
        ESP_THREADS = b.comment(
                "Threads de calcul des lignes de vue, en parallèle du tick du serveur (le thread principal ne",
                "fait que préparer et appliquer : quasi aucun lag). -1 = automatique (1 thread par 4 cœurs, max 4),",
                "0 = calcul sur le thread principal avec budgetMicrosPerTick (petites machines).")
                .defineInRange("threads", -1, -1, 16);
        ESP_BUDGET_MICROS = b.comment(
                "Uniquement si threads = 0 : temps de calcul maximal par tick (microsecondes ; un tick dure 50 000).",
                "Au-delà, les vérifications restantes attendent le tick suivant ; une paire cachée non revérifiée",
                "à temps est montrée (jamais d'invisibilité injuste).")
                .defineInRange("budgetMicrosPerTick", 3000, 200, 40000);
        ESP_HIDE_DELAY_TICKS = b.comment(
                "Un joueur aperçu reste envoyé autant de ticks après avoir disparu derrière un obstacle",
                "(20 = 1 s) : évite les clignotements en courant le long des fenêtres ou des poteaux.")
                .defineInRange("hideDelayTicks", 20, 2, 200);
        ESP_FAIL_OPEN_TICKS = b.comment(
                "Paire cachée non revérifiée depuis autant de ticks (serveur saturé) : montrée.")
                .defineInRange("failOpenTicks", 10, 2, 100);
        ESP_MIN_DISTANCE = b.comment("En dessous de cette distance (blocs), toujours envoyé.")
                .defineInRange("minDistance", 2.5, 0.0, 16.0);
        ESP_PEEK = b.comment(
                "Anticipation des « peek » : un joueur est envoyé dès qu'un pas de côté de cette longueur (blocs)",
                "le rendrait visible, pour qu'il apparaisse à temps à l'angle d'un mur malgré le ping.")
                .defineInRange("peekBlocks", 0.6, 0.0, 2.0);
        ESP_JUMP = b.comment("Idem pour un saut (hauteur d'œil supplémentaire testée, blocs).")
                .defineInRange("jumpBlocks", 0.6, 0.0, 1.5);
        ESP_ALLIES = b.comment(
                "Coéquipiers toujours visibles : équipes vanilla, et mod de clan via IMC (voir README).")
                .define("revealAllies", true);
        ESP_BYPASS_CREATIVE = b.comment("Les joueurs en créatif voient tout le monde (les spectateurs aussi, toujours).")
                .define("creativeSeesAll", true);
        ESP_STAFF_SEE_ALL = b.comment(
                "Le staff (op 2+) voit tout le monde même en survie. Laisser false : le staff observe en spectateur.")
                .define("staffSeesAll", false);
        ESP_OPAQUE_BLOCKS = b.comment(
                "Blocs non pleins qui cachent aussi (forme de collision : une porte fermée cache, ouverte non).",
                "Tags (#minecraft:doors) ou identifiants (mod:bloc). Le verre, les feuilles, les vitres et les",
                "clôtures ne cachent jamais ; les blocs pleins et opaques (y compris de mods) cachent toujours.")
                .defineList("opaqueBlocks", List.of("#minecraft:doors"), o -> o instanceof String);
        ESP_REVEAL_SHOTS = b.comment(
                "TaCZ : un joueur qui tire (recharge, arme la culasse…) est envoyé aux joueurs à portée du son,",
                "sinon ils n'entendraient pas son tir. Ne désactiver qu'en connaissance de cause.")
                .define("revealOnShot", true);
        ESP_SHOT_REVEAL_TICKS = b.comment("Durée (ticks) pendant laquelle un tireur reste envoyé après un son.")
                .defineInRange("shotRevealTicks", 40, 5, 400);
        ESP_REVEAL_VOICE = b.comment(
                "Voix de CaraCrea : un joueur qui parle est envoyé aux joueurs à portée de sa voix (portée normale",
                "ou chuchotement de la config de CaraCrea), sinon ils l'entendraient sans le voir.")
                .define("revealOnVoice", true);
        ESP_VOICE_REVEAL_TICKS = b.comment("Durée (ticks) pendant laquelle un joueur reste envoyé après avoir parlé.")
                .defineInRange("voiceRevealTicks", 20, 5, 400);
        ESP_FRESH_POSITIONS = b.comment(
                "Arrivées (26/12) : un joueur téléporté ou qui change de monde est jugé à sa nouvelle place, pas à celle",
                "du tick d'avant (rayons de plus de mille blocs entre deux mondes : le serveur se figeait quand 50 joueurs",
                "revenaient au camp ensemble). false = comme avant. Pris en compte tout de suite.")
                .define("freshPositions", true);
        b.pop();

        b.comment("Suivi à travers les murs (03/11) : un joueur dont la visée SUIT un autre joueur qu'il ne peut pas voir (aucune",
                "ligne de vue), plusieurs secondes et plusieurs fois. Seulement les paires proches déjà calculées par l'anti-ESP,",
                "échantillonnées. Comptent comme VISIBLES (jamais suspect) : vitres, fenêtres, barreaux, feuillages et tout bloc",
                "qui ne cache pas la vue, portes et trappes (souvent vitrées), blocs invisibles et barrières, porte ouverte, joueur",
                "vu récemment, joueur entendu (tir, voix, pas : il marche sans être accroupi à portée des pas), en véhicule,",
                "pseudo visible à travers le mur (joueur envoyé et pas accroupi), vu récemment par un allié de l'observateur",
                "(annonces, ping), très proche. ALERTE au staff avec les chiffres et une capture d'écran : JAMAIS de sanction",
                "automatique, le staff juge. Chaque épisode suspect est noté dans config/spartan/suivi.log (pour régler les",
                "seuils). Nécessite l'anti-ESP actif et revealOnShot / revealOnVoice (sinon : coupé).")
                .push("suiviMurs");
        SUIVI_ENABLED = b.comment("Active la détection.").define("enabled", true);
        SUIVI_CAPTURE = b.comment("Capture d'écran du joueur avec l'alerte (s'il l'a autorisée dans le launcher).")
                .define("capture", true);
        SUIVI_PERIODE = b.comment("Un échantillon toutes les N ticks (2 = 10 par seconde).")
                .defineInRange("periodeTicks", 2, 1, 10);
        SUIVI_DISTANCE_MIN = b.comment("Distance minimale (blocs) : plus près, on s'entend et on se devine.")
                .defineInRange("distanceMin", 4.0, 2.5, 32.0);
        SUIVI_DISTANCE_MAX = b.comment("Distance maximale (blocs).")
                .defineInRange("distanceMax", 64.0, 8.0, 256.0);
        SUIVI_VU_SECONDES = b.comment("Cible vue (ligne de vue) il y a moins de N secondes : visible (on suit où elle est partie).")
                .defineInRange("vuRecemmentSecondes", 4.0, 1.0, 30.0);
        SUIVI_ENTENDU_SECONDES = b.comment("Cible entendue (tir, voix) il y a moins de N secondes : visible.")
                .defineInRange("entenduSecondes", 4.0, 1.0, 30.0);
        SUIVI_DISTANCE_PAS = b.comment("Bruit de pas : une cible qui marche sans être accroupie à moins de N blocs est entendue.")
                .defineInRange("distancePas", 16.0, 0.0, 64.0);
        SUIVI_ALLIE_SECONDES = b.comment("Cible vue par un allié de l'observateur (clan, équipe) il y a moins de N secondes :",
                "visible (annonces en vocal, ping).").defineInRange("allieSecondes", 15.0, 0.0, 120.0);
        SUIVI_MARGE_DEGRES = b.comment("Visée « sur la cible » : taille apparente de la cible plus cette marge (degrés).")
                .defineInRange("margeDegres", 3.0, 0.5, 10.0);
        SUIVI_DUREE_MIN = b.comment("Durée minimale d'un épisode suspect (secondes de suivi, cible cachée).")
                .defineInRange("dureeMinSecondes", 3.0, 1.0, 30.0);
        SUIVI_PART_SUR_CIBLE = b.comment("Part minimale du temps de l'épisode avec la visée sur la cible.")
                .defineInRange("partSurCible", 0.85, 0.5, 1.0);
        SUIVI_BALAYAGE_MIN = b.comment("Déplacement minimal de la cible vu de l'observateur pendant l'épisode (degrés cumulés,",
                "observateur supposé immobile) : tenir un angle sur un ennemi immobile ne compte pas.")
                .defineInRange("balayageMinDegres", 20.0, 5.0, 360.0);
        SUIVI_CORRELATION_MIN = b.comment("Corrélation minimale entre les mouvements de la visée et ceux de la cible (1 = identiques).")
                .defineInRange("correlationMin", 0.85, 0.5, 1.0);
        SUIVI_VIRAGES_MIN = b.comment("Changements de sens de la cible suivis par la visée, au minimum, dans un épisode",
                "(prolonger une course en ligne droite se devine ; suivre ses virages, non).")
                .defineInRange("viragesMin", 1, 0, 10);
        SUIVI_EPISODES_MIN = b.comment("Épisodes suspects avant l'alerte (dans fenetreMinutes).")
                .defineInRange("episodesMin", 3, 1, 50);
        SUIVI_DUREE_TOTALE_MIN = b.comment("Durée cumulée minimale de ces épisodes avant l'alerte (secondes).")
                .defineInRange("dureeTotaleMinSecondes", 12.0, 1.0, 600.0);
        SUIVI_FENETRE_MINUTES = b.comment("Fenêtre (minutes) dans laquelle les épisodes s'additionnent.")
                .defineInRange("fenetreMinutes", 15, 1, 240);
        SUIVI_DELAI_ALERTE_MINUTES = b.comment("Délai minimal entre deux alertes pour le même joueur (minutes).")
                .defineInRange("delaiAlerteMinutes", 30, 1, 1440);
        b.pop();

        b.comment("Anti-duplication : chaque objet de valeur non empilable reçoit un numéro unique invisible ; si le même",
                "numéro se trouve à deux endroits AU MÊME INSTANT (inventaires des joueurs connectés, coffre de l'Ender,",
                "slots Curios, contenu des sacs), c'est une copie : alerte au staff avec la preuve. Rien n'est supprimé.")
                .push("antidupe");
        ANTIDUPE_ENABLED = b.comment("Active l'anti-duplication.").define("enabled", true);
        ANTIDUPE_SECONDS = b.comment("Intervalle entre deux relevés (secondes). Un relevé lit tout en une fois (~1 ms).")
                .defineInRange("scanSeconds", 20, 5, 300);
        ANTIDUPE_ITEMS = b.comment("Objets suivis (identifiants exacts, ou « mod:* » pour tout un mod). Seuls les objets",
                        "NON empilables reçoivent un numéro (un numéro empêcherait d'empiler).")
                .defineList("trackedItems", List.of("tacz:*", "backpacked:*", "heraliz_armory:*"), o -> o instanceof String);
        b.pop();

        SPEC = b.build();
    }

    /**
     * Un signal venant du jeu du joueur peut-il l'expulser ? Jamais en détection silencieuse
     * (par défaut), sinon seulement hors mode alerte.
     */
    /** Lien de téléchargement du launcher pour les messages de refus : le réglage s'il est sur heraliz.fr, sinon le défaut. */
    public static String lienLauncher() {
        String v = LAUNCHER_LIEN.get();
        String t = v == null ? "" : v.trim();
        return t.startsWith("https://heraliz.fr/") && t.length() <= 200 && !t.matches(".*\\s.*") ? t : LIEN_LAUNCHER_DEFAUT;
    }

    public static boolean mayKickForClientSignal() {
        return !SILENT_CLIENT.get() && !ALERT_ONLY.get();
    }

    public static List<String> getScanClassProbes() {
        List<String> out = new ArrayList<>();
        for (Object o : SCAN_CLASS_PROBES.get()) {
            out.add(String.valueOf(o).trim()); // noms de classes : la casse compte
        }
        return out;
    }

    public static List<String> getScanMixinWatch() {
        List<String> out = new ArrayList<>();
        for (Object o : SCAN_MIXIN_WATCH.get()) {
            out.add(String.valueOf(o).trim());
        }
        return out;
    }

    public static List<String> getScanProcessPatterns() {
        return lowerList(SCAN_PROCESS_PATTERNS);
    }

    public static List<String> getScanNativePatterns() {
        return lowerList(SCAN_NATIVE_PATTERNS);
    }

    public static List<String> getScanOverlays() {
        return lowerList(SCAN_OVERLAYS);
    }

    /** Touches surveillées (codes GLFW valides seulement). */
    public static int[] getTouchesSurveillees() {
        return TOUCHES_SURVEILLEES.get().stream().filter(o -> o != null && o > 0 && o < 400).mapToInt(Integer::intValue)
                .distinct().limit(32).toArray();
    }

    public static List<String> getBlacklistedMods() {
        return lowerList(BLACKLISTED_MODS);
    }

    public static List<String> getAllowedResourcePacks() {
        return lowerList(ALLOWED_RESOURCE_PACKS);
    }

    public static List<String> getAllowedShaderpacks() {
        return lowerList(ALLOWED_SHADERPACKS);
    }

    public static List<String> getNoSlowIgnoredItems() {
        return lowerList(NOSLOW_IGNORED_ITEMS);
    }

    public static List<String> getAntidupeItems() {
        return lowerList(ANTIDUPE_ITEMS);
    }

    public static List<String> getFlyHoverItems() {
        return lowerList(FLY_HOVER_ITEMS);
    }

    public static List<String> getFlyExemptKeywords() {
        return lowerList(FLY_EXEMPT_KEYWORDS);
    }

    public static List<String> getIgnoredEffects() {
        return lowerList(IGNORED_EFFECTS);
    }

    public static List<String> getAllowedModsHashes() {
        return lowerList(ALLOWED_MODS_HASHES);
    }

    public static List<String> getGardienIgnoredTools() {
        return lowerList(GARDIEN_IGNORED_TOOLS);
    }

    public static List<String> getAllowedJavaAgents() {
        return lowerList(ALLOWED_JAVA_AGENTS);
    }

    public static List<String> getInteractionBlocs() {
        return lowerList(INTER_BLOCS);
    }

    public static List<String> getInteractionMultiBlocs() {
        return lowerList(INTER_MULTI);
    }

    /**
     * Liste du réglage en minuscules. 2.9.5 (perf) : refaite seulement quand le réglage change. Avant, une liste neuve était
     * construite à chaque appel, dont deux fois par paquet de mouvement de chaque joueur (équipement de vol, FlightGear) :
     * environ 6 000 listes par seconde à 150 joueurs. Liste rendue en lecture seule (aucun appelant ne la modifie).
     */
    private static List<String> lowerList(ForgeConfigSpec.ConfigValue<List<? extends String>> reglage) {
        List<? extends String> in = reglage.get();
        Minuscules m = MINUSCULES.get(reglage);
        if (m != null && m.pour(in)) {
            return m.liste;
        }
        List<String> out = new ArrayList<>(in.size());
        for (Object o : in) {
            out.add(String.valueOf(o).toLowerCase(Locale.ROOT));
        }
        m = new Minuscules(in.toArray(), Collections.unmodifiableList(out));
        MINUSCULES.put(reglage, m);
        return m.liste;
    }

    private static final Map<ForgeConfigSpec.ConfigValue<?>, Minuscules> MINUSCULES = new ConcurrentHashMap<>();

    /** Une liste lue (ses éléments tels quels) et sa version en minuscules ; immuable, lisible de tout fil. */
    private static final class Minuscules {
        private final Object[] lus;
        final List<String> liste;

        Minuscules(Object[] lus, List<String> liste) {
            this.lus = lus;
            this.liste = liste;
        }

        /** Mêmes éléments (les mêmes objets, dans le même ordre) que la liste du réglage : rien n'a changé. */
        boolean pour(List<?> in) {
            if (in.size() != lus.length) {
                return false;
            }
            for (int i = 0; i < lus.length; i++) {
                if (in.get(i) != lus[i]) {
                    return false;
                }
            }
            return true;
        }
    }

    /**
     * Valeur secrète (webhook, secret du launcher) : vide si absente ou si c'est encore la marque « __SPARTAN_…__ » du
     * fichier du dépôt (remplacée par les secrets GitHub à la mise en ligne).
     */
    public static String secret(ForgeConfigSpec.ConfigValue<String> v) {
        String s = v.get();
        return s == null || s.isBlank() || s.startsWith("__SPARTAN_") ? "" : s.trim();
    }

    // ------------------------------------------------------------------ relecture sans redémarrer
    /** Nom que Forge donne au fichier de ces réglages (identifiant du mod, type COMMON). */
    private static final String FICHIER = "spartan-common.toml";

    /**
     * Relit config/spartan-common.toml sans redémarrer : {@code /recharger anticheat} (audit du 23/12). Un fichier changé
     * n'est pas relu tout seul sur le serveur : ModernFix retient les relectures de Forge ({@code
     * mixin.bugfix.fix_config_crashes}), avec raison (sans lui, un fichier enregistré depuis le panneau est parfois lu à
     * moitié, puis remis aux valeurs par défaut). Ici, le fichier est lu à part et contrôlé en entier, puis les réglages
     * changent d'un seul coup ; à la moindre valeur fausse, manquante ou inconnue, rien ne change. Le fichier n'est jamais
     * écrit. Fil du serveur.
     *
     * @return les réglages qui ont changé, avec leur nouvelle valeur (jamais celle d'un webhook ou d'un secret)
     * @throws IllegalStateException fichier refusé, avec la raison à montrer au staff
     */
    public static List<String> relire() {
        ModConfig config = ConfigTracker.INSTANCE.fileMap().get(FICHIER);
        if (config == null || config.getConfigData() == null) {
            throw new IllegalStateException("réglages pas encore chargés");
        }
        CommentedConfig lus;
        try {
            lus = TomlFormat.instance().createParser().parse(config.getFullPath(), FileNotFoundAction.THROW_ERROR);
        } catch (RuntimeException e) {
            throw new IllegalStateException(FICHIER + " illisible (" + e.getMessage() + ")", e);
        }
        List<String> faux = new ArrayList<>();
        SPEC.correct(lus, (action, chemin, lue, defaut) -> faux.add(String.join(".", chemin)));
        // le second contrôle : setConfig écrirait tout le fichier, secrets compris, dans le journal s'il restait un défaut
        if (!faux.isEmpty() || !SPEC.isCorrect(lus)) {
            throw new IllegalStateException(FICHIER + " : " + faux.size() + " réglage(s) faux, manquant(s) ou inconnu(s) : "
                    + String.join(", ", faux.subList(0, Math.min(5, faux.size()))) + (faux.size() > 5 ? "…" : ""));
        }
        Map<ForgeConfigSpec.ConfigValue<?>, Object> avant = new LinkedHashMap<>();
        noter(SPEC.getValues(), avant);
        SPEC.setConfig(lus);
        List<String> changes = new ArrayList<>();
        avant.forEach((reglage, ancienne) -> {
            Object valeur = reglage.get();
            if (!Objects.equals(ancienne, valeur)) {
                changes.add(String.join(".", reglage.getPath()) + (montrable(valeur) ? " = " + valeur : " (changé)"));
            }
        });
        return changes;
    }

    /** Note la valeur en cours de chaque réglage de la table et de ses sous-tables. */
    private static void noter(UnmodifiableConfig table, Map<ForgeConfigSpec.ConfigValue<?>, Object> valeurs) {
        for (Object o : table.valueMap().values()) {
            if (o instanceof ForgeConfigSpec.ConfigValue<?> reglage) {
                valeurs.put(reglage, reglage.get());
            } else if (o instanceof UnmodifiableConfig sousTable) {
                noter(sousTable, valeurs);
            }
        }
    }

    /** Oui/non, nombre ou mot court (« alerte », « refuser ») : ni un secret, ni une longue liste. */
    private static boolean montrable(Object valeur) {
        return valeur instanceof Boolean || valeur instanceof Number || valeur instanceof String s && s.matches("[a-z]{1,12}");
    }
}
