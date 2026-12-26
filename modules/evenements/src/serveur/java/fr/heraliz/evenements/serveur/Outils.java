package fr.heraliz.evenements.serveur;

import fr.heraliz.evenements.HeralizEvenements;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.border.WorldBorder;

import javax.annotation.Nullable;
import java.io.IOException;
import java.lang.reflect.Method;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import java.time.ZoneId;
import java.time.ZonedDateTime;
import java.time.format.DateTimeFormatter;

/**
 * Ce que tous les événements partagent : annonces (notification en haut à gauche chez les joueurs, comme les vagues
 * d'extraction), secteur de la carte M (jamais la position exacte), journal, points de saison et état des autres mods
 * (par réflexion : sans eux, rien ne casse).
 */
public final class Outils {
    private Outils() {
    }

    public static final ZoneId PARIS = ZoneId.of("Europe/Paris");
    private static final DateTimeFormatter HEURE = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss").withZone(PARIS);
    /** Côté d'un secteur de la carte M (grille de 500 m depuis le coin nord-ouest de la bordure du monde). */
    private static final int SECTEUR = 500;
    /** Côté de l'île (sa bordure, centrée sur 0 0). */
    private static final int ILE = 4500;
    @Nullable
    static Path dossier;

    // ------------------------------------------------------------------ annonces
    /**
     * Annonce à tous les joueurs : préfixe {@code heraliz_evenements.chat.prefixe} (le jeu des joueurs la montre en
     * notification en haut à gauche, pas dans le chat) et un petit son. {@code chat} : aussi une ligne dans le chat
     * général, « [Événement] … » comme une annonce du serveur (gardée dans le chat : coordonnées à relire).
     */
    public static void annoncer(MinecraftServer server, Component texte, boolean chat) {
        MutableComponent m = Component.translatableWithFallback("heraliz_evenements.chat.prefixe", "[Événement] ").append(texte);
        MutableComponent ligne = chat ? Component.translatable("chat.type.announcement",
                t("heraliz_evenements.chat.nom", "Événement").withStyle(ChatFormatting.GOLD), texte) : null;
        for (ServerPlayer p : server.getPlayerList().getPlayers()) {
            p.sendSystemMessage(m);
            if (ligne != null) p.sendSystemMessage(ligne);
            p.playNotifySound(SoundEvents.NOTE_BLOCK_BELL.value(), SoundSource.MASTER, 0.5f, 0.8f);
        }
        HeralizEvenements.LOG.info("[evenements] annonce : {}", texte.getString());
    }

    public static MutableComponent t(String cle, String fr, Object... args) {
        return Component.translatableWithFallback(cle, fr, args);
    }

    /** Durée lisible d'un nombre de ticks, arrondie à la seconde au-dessus (« 2 min 05 s », « 40 s »), dans la langue du joueur. */
    public static MutableComponent duree(long ticks) {
        long s = Math.max(1, (ticks + 19) / 20);
        return s >= 60 ? t("heraliz_evenements.duree.min_s", "%s min %s s", String.valueOf(s / 60), String.format(java.util.Locale.ROOT, "%02d", s % 60))
                : t("heraliz_evenements.duree.s", "%s s", String.valueOf(s));
    }

    /** Secteur de la carte M (« C4 ») d'un point : colonnes A, B… d'ouest en est, lignes 1, 2… du nord au sud. */
    public static String secteur(ServerLevel level, double x, double z) {
        WorldBorder b = level.getWorldBorder();
        // bordure jamais réglée (serveur d'essai : 60 millions de blocs) : le cadre de l'île (serveur/commandes/ile_24dec.txt), sinon « secteur Z5999660001 »
        boolean reglee = b.getSize() <= 20_000;
        double ouest = reglee ? b.getMinX() : -ILE / 2.0, nord = reglee ? b.getMinZ() : -ILE / 2.0;
        int col = (int) Math.max(0, Math.floor((x - ouest) / SECTEUR));
        int lig = (int) Math.max(0, Math.floor((z - nord) / SECTEUR)) + 1;
        return (col < 26 ? String.valueOf((char) ('A' + col)) : "Z" + col) + lig;
    }

    /** Joueurs en survie ou en aventure sur la carte (overworld), sans les bots de charge. */
    public static int joueursCarte(MinecraftServer server) {
        int n = 0;
        for (ServerPlayer p : server.getPlayerList().getPlayers()) {
            if (p.level().dimension() == Level.OVERWORLD && !p.isSpectator() && !p.isCreative() && !p.getTags().contains("heraliz_bot")) n++;
        }
        return n;
    }

    // ------------------------------------------------------------------ journal
    /**
     * Une ligne dans {@code <serveur>/heraliz_evenements/journal.log} : heure prise ici, ajout au fichier sur le fil
     * d'écriture des événements, dans l'ordre (27/10, perf : le planning en écrit à chaque passage).
     */
    public static void journal(String ligne) {
        HeralizEvenements.LOG.info("[evenements] {}", ligne);
        Path dir = dossier;
        if (dir == null) return;
        String texte = HEURE.format(ZonedDateTime.now(PARIS)) + " | " + ligne + "\n";
        Path f = dir.resolve("journal.log");
        EcrituresFond.ajouter(f, () -> {
            try {
                Files.createDirectories(dir);
                Files.writeString(f, texte, StandardCharsets.UTF_8, StandardOpenOption.CREATE, StandardOpenOption.APPEND);
            } catch (IOException e) {
                HeralizEvenements.LOG.warn("[evenements] journal impossible a ecrire : {}", e.toString());
            }
        });
    }

    // ------------------------------------------------------------------ autres mods (réflexion)
    @Nullable
    private static Method saisonEvenement, saisonBareme, saisonActive, saisonClanDe, saisonCoeur;
    private static boolean saisonCherche, saisonVueCherche;

    private static void chercherSaisonVue() {
        if (saisonVueCherche) return;
        saisonVueCherche = true;
        try {
            Class<?> c = Class.forName("fr.heralisz.clans.saison.SaisonApi");
            saisonBareme = c.getMethod("pointsEvenement", String.class);
            saisonActive = c.getMethod("active");
            saisonClanDe = c.getMethod("clanDe", java.util.UUID.class);
            saisonCoeur = c.getMethod("aUnCoeur", java.util.UUID.class);
        } catch (ReflectiveOperationException | LinkageError e) {
            saisonBareme = null;
        }
    }

    /** Points du barème de la saison pour cette source ({@code events.points.<source>}), 0 si inconnue ou sans saison. */
    public static double pointsBareme(String source) {
        chercherSaisonVue();
        try {
            return saisonBareme == null ? 0 : (double) saisonBareme.invoke(null, source);
        } catch (ReflectiveOperationException | RuntimeException e) {
            return 0;
        }
    }

    /**
     * Pourquoi le clan du joueur ne gagnerait aucun point : 0 il en gagne, 1 pas de saison en cours, 2 sans clan, 3 clan sans
     * cœur, 4 joueur en créatif ou en spectateur (11/11 : la saison des clans refuse ces modes pour toutes les sources).
     */
    public static int raisonSansPoints(ServerPlayer p) {
        chercherSaisonVue();
        if (saisonBareme == null) return 1;
        if (p.isCreative() || p.isSpectator()) return 4;
        try {
            if (!(boolean) saisonActive.invoke(null)) return 1;
            Object clan = saisonClanDe.invoke(null, p.getUUID());
            if (clan == null) return 2;
            return (boolean) saisonCoeur.invoke(null, clan) ? 0 : 3;
        } catch (ReflectiveOperationException | RuntimeException e) {
            return 1;
        }
    }

    /**
     * Pourquoi ce joueur n'a eu aucun point de saison (11/11 : il le lit au lieu de croire les points cassés) : pas de saison,
     * sans clan, clan sans cœur, créatif ou spectateur ; sinon le plafond du jour de son clan pour cet événement.
     */
    public static MutableComponent sansPoints(ServerPlayer p) {
        return switch (raisonSansPoints(p)) {
            case 1 -> t("heraliz_evenements.sans_points.saison", "Pas de saison en cours : aucun point de saison.");
            case 2 -> t("heraliz_evenements.sans_points.clan", "Sans clan : aucun point de saison.");
            case 3 -> t("heraliz_evenements.sans_points.coeur", "Ton clan n'a pas posé son cœur dans sa base : aucun point de saison.");
            case 4 -> t("heraliz_evenements.sans_points.creatif", "Mode créatif ou spectateur : aucun point de saison.");
            default -> t("heraliz_evenements.sans_points.plafond", "Plafond du jour atteint pour ton clan : plus de points pour cet événement aujourd'hui.");
        };
    }

    /**
     * Points de saison d'un événement pour le clan du joueur ({@code SaisonApi.evenement} de HeraliZ Clans : barème
     * {@code events.points.<source>}, plafond par clan et par jour). Rend les points donnés (0 : aucun).
     */
    public static double pointsSaison(ServerPlayer p, String source) {
        return pointsSaison(p, source, 1.0);
    }

    /** Même chose, points multipliés (taille d'un convoi) : compté une seule fois dans le plafond du jour. */
    public static double pointsSaison(ServerPlayer p, String source, double quantite) {
        if (!saisonCherche) {
            saisonCherche = true;
            try {
                saisonEvenement = Class.forName("fr.heralisz.clans.saison.SaisonApi").getMethod("evenement", ServerPlayer.class, String.class, double.class);
            } catch (ReflectiveOperationException | LinkageError e) {
                HeralizEvenements.LOG.warn("[evenements] saison des clans absente : aucun point de saison ({})", e.toString());
            }
        }
        if (saisonEvenement == null) return 0;
        try {
            return (double) saisonEvenement.invoke(null, p, source, quantite);
        } catch (ReflectiveOperationException | RuntimeException e) {
            HeralizEvenements.LOG.warn("[evenements] points de saison non donnes a {} ({}) : {}", p.getGameProfile().getName(), source, e.toString());
            return 0;
        }
    }

    /** Clan de ce joueur maintenant (null : sans clan, ou clans absents) : même lecture que pour les tireurs de l'hélicoptère. */
    @Nullable
    public static java.util.UUID clanDe(java.util.UUID joueur) {
        return Helico.clanDe(joueur);
    }

    @Nullable
    private static Method clashwar, clashwarActif, clashwarEnCours;
    @Nullable
    private static java.lang.reflect.Field clashwarSimulation;
    private static boolean clashwarCherche;

    /**
     * Un vrai tournoi ClashWar est ouvert (inscriptions ou matchs) : aucun événement ne part. Lu par réflexion dans le
     * module ClashWar, d'abord {@code Tournois.enCours()} (ClashWar 1.1.0, 02/11 : vrai seulement pendant un vrai tournoi,
     * ni fini, ni annulé, ni simulation du banc). Ancien ClashWar sans elle : {@code Tournois.courant()} garde l'édition
     * finie jusqu'au redémarrage (audit du 02/11, n° 3 : après le premier ClashWar, plus aucun largage ni hélicoptère),
     * donc on demande aussi {@code actif()} (ni terminée ni annulée) ; une simulation du banc (champ {@code simulation})
     * ne bloque rien, comme pour ClashWar lui-même.
     */
    public static boolean clashwarEnCours() {
        if (!clashwarCherche) {
            clashwarCherche = true;
            try {
                Method m = Class.forName("fr.heraliz.clashwar.tournoi.Tournois").getMethod("enCours");
                clashwarEnCours = m.getReturnType() == boolean.class && java.lang.reflect.Modifier.isStatic(m.getModifiers()) ? m : null;
            } catch (ReflectiveOperationException | LinkageError e) {
                clashwarEnCours = null;   // ancien ClashWar : ancien chemin ci-dessous
            }
            try {
                clashwar = Class.forName("fr.heraliz.clashwar.tournoi.Tournois").getMethod("courant");
                Class<?> tournoi = Class.forName("fr.heraliz.clashwar.tournoi.Tournoi");
                clashwarActif = tournoi.getMethod("actif");
                try {
                    java.lang.reflect.Field f = tournoi.getDeclaredField("simulation");
                    f.setAccessible(true);
                    clashwarSimulation = f;
                } catch (ReflectiveOperationException | RuntimeException | LinkageError e) {
                    // sans ce champ, toute édition active compte comme un vrai tournoi (on ne lance rien pendant)
                    clashwarSimulation = null;
                }
            } catch (ReflectiveOperationException | LinkageError e) {
                clashwar = null;
                clashwarActif = null;
            }
        }
        if (clashwarEnCours != null) {
            try {
                return Boolean.TRUE.equals(clashwarEnCours.invoke(null));
            } catch (ReflectiveOperationException | RuntimeException e) {
                // erreur inattendue : ancien chemin
            }
        }
        if (clashwar == null || clashwarActif == null) return false;
        try {
            Object t = clashwar.invoke(null);
            if (t == null || !Boolean.TRUE.equals(clashwarActif.invoke(t))) return false;
            return clashwarSimulation == null || !clashwarSimulation.getBoolean(t);
        } catch (ReflectiveOperationException | RuntimeException e) {
            return false;
        }
    }

    private static Method authentifie;
    private static boolean authentifieCherche;

    /**
     * Joueur connecté sur AuthMe (/login fait), d'après HeraliZ Grades ({@code fr.heraliz.grades.serveur.GradesApi.authentifie},
     * par réflexion) : 21/11 (validation de l'audit), {@code /event objet} crée des hérals (Mila le rachète), donc la même règle
     * que {@code /eco donner} et {@code /bourse donner} : op 4 connecté sur AuthMe. Faux si Grades manque ou ne répond pas : un
     * pseudo d'op ne vaut rien avant le /login.
     */
    public static boolean authentifie(ServerPlayer p) {
        if (!authentifieCherche) {
            authentifieCherche = true;
            try {
                authentifie = Class.forName("fr.heraliz.grades.serveur.GradesApi").getMethod("authentifie", ServerPlayer.class);
            } catch (ReflectiveOperationException | LinkageError e) {
                authentifie = null;
                HeralizEvenements.LOG.warn("[evenements] HeraliZ Grades absent ({}) : /event objet refusé (il demande le /login d'AuthMe)", e.toString());
            }
        }
        if (authentifie == null) return false;
        try {
            return Boolean.TRUE.equals(authentifie.invoke(null, p));
        } catch (ReflectiveOperationException | RuntimeException e) {
            return false;
        }
    }
}
