package fr.heraliz.crac.bases;

import com.mojang.brigadier.CommandDispatcher;
import java.lang.reflect.Method;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.Iterator;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import java.util.function.BooleanSupplier;
import fr.heraliz.crac.Crac;
import fr.heraliz.crac.claim.Claim;
import fr.heraliz.crac.claim.ClaimManager;
import fr.heraliz.crac.terrains.PontClans;
import fr.heraliz.crac.terrains.Systeme;
import fr.heraliz.crac.terrains.Terrain;
import fr.heraliz.crac.terrains.TerrainsDonnees;
import fr.heraliz.crac.group.Group;
import fr.heraliz.crac.group.GroupData;
import fr.heraliz.crac.heraliz.ClanAccess;
import fr.heraliz.crac.heraliz.Heraliz;
import fr.heraliz.crac.heraliz.Reply;
import net.minecraft.ChatFormatting;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod.EventBusSubscriber;
import org.jetbrains.annotations.Nullable;

/**
 * Les commandes de déplacement des joueurs (le staff, permission 2, n'a ni délai ni règle de lieu) :
 * <ul>
 *   <li>{@code /home} ({@link Homes}) : du spawn vers le home de la base de son clan, posé par un membre avec
 *   {@code /sethome} (03/11 ; devant l'armoire pour une base d'avant), délai partagé avec la réapparition à la base
 *   ({@link TeleportBase}).</li>
 *   <li>{@code /rtp} (alias {@code /rtp}) : seulement depuis le spawn, vers un point plat tiré au hasard dans le
 *   monde des bases, loin des bases des autres (même tirage que le tutoriel) ; une fois toutes les
 *   {@code [home] zone_delai_s} secondes (5 min, gardé au redémarrage).</li>
 *   <li>{@code /spawn} : seulement depuis SA base (dans la zone de son claim, monde des bases), hors combat, vers le point
 *   « spawn » posé par le staff ({@code /spawn definir}, {@link PointSpawn}) ; sans point, vers le point de réveil du
 *   spawn (HeraliZ Utils, {@code fr.heralisz.utils.api.SpawnApi.allerAuSpawn}, par réflexion). Staff :
 *   {@code /spawn definir | effacer | voir}.</li>
 * </ul>
 * « Au spawn » = dans le monde du spawn ({@code heralisz:spawn}) ou à moins de {@code [home] spawn_rayon} blocs du point
 * /spawn défini. Pour aller sur la carte : la borne de départ du spawn. Départ après {@code [home] immobile_s} secondes
 * sans bouger ni être blessé ; toujours une vraie téléportation ({@code teleportTo}, suivie par Spartan). Tous les
 * messages vont dans le chat (ceux d'après une téléportation une demi-seconde après l'arrivée, écran de chargement
 * passé).
 */
@EventBusSubscriber(modid = "crac")
public final class Deplacements {
    /**
     * Un départ en attente : {@code ticks} du compte à rebours ; {@code pret} (null : toujours) dit si l'arrivée est chargée,
     * {@code enPlus} compte les ticks attendus pour elle après le compte à rebours (01/11) ; {@code immobile} : le joueur ne
     * doit ni bouger ni être blessé (faux pour le staff, qui n'a pas de compte à rebours).
     */
    private record Attente(String genre, Vec3 depart, int ticks, Runnable action, @Nullable BooleanSupplier pret, int enPlus,
                           boolean immobile) {
    }

    /** Attente de l'arrivée après le compte à rebours, au plus (ticks) : 3 s. */
    private static final int ATTENTE_ARRIVEE = 60;

    /** {@code titre} présent : un bandeau ; sinon une ligne de chat. */
    private record Message(UUID joueur, int ticks, Component texte, @Nullable Component titre) {
    }

    private static final Map<UUID, Attente> ATTENTES = new HashMap<>();
    private static final List<Message> MESSAGES = new ArrayList<>();
    /** Ticks entre l'arrivée d'une téléportation et les messages qui la suivent. */
    private static final int APRES_ARRIVEE = 10;
    @Nullable
    private static Method allerAuSpawn;
    private static boolean spawnCherche;
    @Nullable
    private static Method reapparitionBase;
    private static boolean baseCherche;

    private Deplacements() {
    }

    static void commandes(CommandDispatcher<CommandSourceStack> d) {
        d.register(Commands.literal("spawn").executes(c -> spawn(c.getSource().getPlayerOrException()))
            .then(Commands.literal("definir").requires(s -> s.hasPermission(2)).executes(c -> definirSpawn(c.getSource())))
            .then(Commands.literal("effacer").requires(s -> s.hasPermission(2)).executes(c -> effacerSpawn(c.getSource())))
            .then(Commands.literal("voir").requires(s -> s.hasPermission(2)).executes(c -> voirSpawn(c.getSource()))));
        // 25/10 (tri des commandes) : /zone base retirée, doublon de /rtp
        d.register(Commands.literal("rtp").executes(c -> zoneBase(c.getSource().getPlayerOrException())));
    }

    static boolean staff(ServerPlayer p) {
        return p.hasPermissions(2);
    }

    /**
     * Refus commun des commandes de CRac (23/10, demande du propriétaire : aucune commande en combat) : tag de combat de
     * HeraliZ Matchs, joueur à terre (Réanimation), joueur en match. Le staff (permission 2) n'est jamais arrêté. Rend
     * vrai (et prévient le joueur) quand la commande est refusée.
     */
    public static boolean refuse(ServerPlayer p) {
        if (staff(p)) {
            return false;
        }
        int combat = Heraliz.combatSecondsLeft(p);
        if (combat > 0) {
            T.chat(p, T.t("crac.cmd.combat", "Tu es en combat : commande impossible encore %s s.", String.valueOf(combat)),
                ChatFormatting.RED);
            return true;
        }
        if (fr.heraliz.crac.heraliz.SaisonPont.aTerre(p)) {
            T.chat(p, T.t("crac.cmd.a_terre", "Impossible à terre."), ChatFormatting.RED);
            return true;
        }
        if (p.getPersistentData().getBoolean(EN_MATCH)) {
            T.chat(p, T.t("crac.cmd.match", "Impossible pendant un match."), ChatFormatting.RED);
            return true;
        }
        return false;
    }

    /**
     * HeraliZ (21/11, fin de la validation : a3 n° 4, v9 n° 4) : revu au moment même du départ de /home et /rtp, donc après
     * le compte à rebours ET l'attente du chargement de l'arrivée (« Préparation de l'arrivée… ») : en combat ou à terre, le
     * départ est refusé. Avant, seul un coup reçu l'annulait : qui tirait sans bouger partait encore en combat. Même règle et
     * même message que le noyau pour une commande tapée en combat ou à terre ({@code CombatTag}, {@code ATerre} ; textes
     * {@code noyau.combat.commande_refusee} dans la barre, {@code noyau.combat.commande_refusee_a_terre} dans le chat). Le
     * staff (permission 2) part, comme pour /spawn. Vrai : départ refusé (rien n'est compté : ni délai, ni recharge).
     */
    static boolean refusAuDepart(ServerPlayer p) {
        if (staff(p)) {
            return false;
        }
        long reste = fr.heraliz.noyau.api.CombatTag.restantMs(p);
        if (reste > 0) {
            p.displayClientMessage(Component.translatableWithFallback("noyau.combat.commande_refusee", "Impossible en combat · %s s",
                (reste + 999) / 1000).withStyle(s -> s.withColor(0xFF8A8A)), true);
            return true;
        }
        if (fr.heraliz.noyau.api.ATerre.aTerreReanimation(p)) {
            p.sendSystemMessage(Component.translatableWithFallback("noyau.combat.commande_refusee_a_terre", "Impossible à terre.")
                .withStyle(s -> s.withColor(0xFF8A8A)));
            return true;
        }
        return false;
    }

    /** Drapeau de HeraliZ Matchs posé pendant un match ({@code MatchApi.DRAPEAU_EN_MATCH}). */
    static final String EN_MATCH = "heralisz:en_match";

    /** Le joueur est-il « au spawn » : monde du spawn, ou près du point /spawn défini par le staff ? */
    static boolean auSpawn(ServerPlayer p) {
        if (MondeBases.estSpawn(p.level())) {
            return true;
        }
        PointSpawn.Point pt = PointSpawn.get(p.server);
        if (pt == null || !pt.monde().equals(p.level().dimension().location())) {
            return false;
        }
        double r = BasesReglages.i(BasesReglages.SPAWN_RAYON, 48);
        return p.distanceToSqr(pt.x(), pt.y(), pt.z()) <= r * r;
    }

    // ---------------------------------------------------------------------------------------------- /rtp

    static int zoneBase(ServerPlayer p) {
        if (refuse(p)) {
            return 0;
        }
        boolean staff = staff(p);
        if (!staff && !auSpawn(p)) {
            T.chat(p, T.t("crac.zone.depuis_spawn", "/rtp ne marche que depuis le spawn. De la carte, on y revient par une extraction (/extractions)."),
                ChatFormatting.RED);
            return 0;
        }
        if (p.server.getLevel(MondeBases.BASES) == null) {
            T.chat(p, T.t("crac.bases.absent", "La carte n'est pas chargée sur ce serveur : préviens le staff."), ChatFormatting.RED);
            return 0;
        }
        BasesDonnees.Joueur j = BasesDonnees.get(p.server).joueur(p.getUUID());
        int permDelai = Homes.permGrade(p.getUUID(), "rtp_recharge");
        long delai = (permDelai >= 0 ? permDelai : BasesReglages.i(BasesReglages.ZONE_DELAI_S, 300)) * 1000L;
        long reste = j.dernierZone + delai - System.currentTimeMillis();
        if (!staff && reste > 0) {
            T.chat(p, T.t("crac.zone.attendre", "Prochain /rtp dans %s.", T.duree(reste + 999)), ChatFormatting.RED);
            return 0;
        }
        // 01/11 : points d'arrivée tirés dès maintenant, leurs tronçons lus en tâche de fond pendant le compte à rebours ;
        // départ quand l'un d'eux convient (ou qu'ils sont tous lus), 3 s de plus au plus
        ServerLevel niveau = p.server.getLevel(MondeBases.BASES);
        if (Systeme.terrains()) {
            // 02/01 : terrains de clan : devant un terrain libre au hasard ; aucun : rien n'est lancé ni compté
            List<Terrain> tires = VersTerrain.tirer(niveau);
            if (tires.isEmpty()) {
                T.chat(p, T.t("crac.zone.aucun_terrain", "Tous les terrains sont pris pour l'instant."), ChatFormatting.RED);
                return 0;
            }
            attendre(p, "zone", () -> partirTerrain(p, tires), () -> VersTerrain.prets(niveau, tires));
            return 1;
        }
        long[] points = Points.preparer(niveau);
        attendre(p, "zone", () -> partirZone(p, points), () -> Points.parmi(niveau, p, points) != null || Points.tousCharges(niveau, points));
        return 1;
    }

    private static void partirTerrain(ServerPlayer p, List<Terrain> tires) {
        ServerLevel bases = refusAuDepart(p) ? null : p.server.getLevel(MondeBases.BASES);
        if (bases == null) {
            return;
        }
        VersTerrain.Arrivee a = VersTerrain.arrivee(bases, p, tires);
        if (a == null) {
            T.chat(p, T.t("crac.home.pas_de_place", "Aucune place sûre trouvée : réessaie dans un instant."), ChatFormatting.RED);
            return;
        }
        p.stopRiding();
        p.teleportTo(bases, a.pos().x, a.pos().y, a.pos().z, a.lacet(), 0f);
        p.resetFallDistance();
        BasesDonnees d = BasesDonnees.get(p.server);
        d.joueur(p.getUUID()).dernierZone = System.currentTimeMillis();
        d.marquer();
        UUID clan = PontClans.get().clanDe(p.getUUID());
        MESSAGES.add(new Message(p.getUUID(), APRES_ARRIVEE, clan == null
            ? T.t("crac.zone.terrain.sans_clan", "Crée d'abord ton clan (/clan).")
            : TerrainsDonnees.get(p.server).terrain(clan) != null
            ? T.t("crac.zone.terrain.demenager", "Le prendre déménage ta base ici.")
            : T.t("crac.zone.terrain.prendre", "Clique sur la pancarte pour le prendre."),
            T.t("crac.zone.terrain", "Terrain libre")));
    }

    private static void partirZone(ServerPlayer p, long[] points) {
        // 21/11 (fin de la validation) : combat et « à terre » revus au départ, après l'attente de l'arrivée (refusAuDepart)
        if (refusAuDepart(p)) {
            return;
        }
        ServerLevel bases = p.server.getLevel(MondeBases.BASES);
        if (bases == null) {
            return;
        }
        Vec3 dest = Points.parmi(bases, p, points);
        if (dest == null) {
            // aucun ne convient : le tirage d'avant, mais seulement dans des tronçons déjà chargés (01/11 : jamais d'arrivée
            // dans un endroit pas chargé, jamais de chargement sur le fil du serveur) ; rien : « réessaie », délai pas compté
            dest = Points.auHasardCharge(bases, p);
        }
        if (dest == null) {
            T.chat(p, T.t("crac.home.pas_de_place", "Aucune place sûre trouvée : réessaie dans un instant."),
                ChatFormatting.RED);
            return;
        }
        p.stopRiding();
        p.teleportTo(bases, dest.x, dest.y, dest.z, p.getYRot(), 0f);
        p.resetFallDistance();
        BasesDonnees d = BasesDonnees.get(p.server);
        d.joueur(p.getUUID()).dernierZone = System.currentTimeMillis();
        d.marquer();
        apres(p, T.t("crac.zone.arrive", "Te voici sur la carte, en PvP : trouve un coin où ton clan peut bâtir sa base.")
            .withStyle(ChatFormatting.GREEN));
        apres(p, T.t("crac.zone.astuce", "Pose l'armoire à outils de ton clan, puis le home de ta base avec %s <nom> : du spawn, /home t'y ramène.",
            Homes.commande()).withStyle(ChatFormatting.GRAY));
    }

    /** Le claim de la base du joueur dans le monde des bases (son groupe), ou null. */
    @Nullable
    static Claim baseDe(ServerPlayer p) {
        ServerLevel bases = p.server.getLevel(MondeBases.BASES);
        if (bases == null) {
            return null;
        }
        Group g = GroupData.get(p.server).getByMember(p.getUUID());
        return g == null ? null : ClaimManager.getByGroup(bases, g.id());
    }

    // ---------------------------------------------------------------------------------------------- /spawn

    static int spawn(ServerPlayer p) {
        if (refuse(p)) {
            return 0;
        }
        if (!staff(p)) {
            // 23/10 (choix du propriétaire) : sur la carte, on ne la quitte que par une extraction ; les bases y sont
            if (MondeBases.estBases(p.level()) && !p.isCreative() && !p.isSpectator()) {
                T.chat(p, T.t("crac.spawn.carte", "Sur la carte, on ne revient au spawn que par une extraction (/extractions)."),
                    ChatFormatting.RED);
                return 0;
            }
            if (!MondeBases.estBases(p.level()) || !dansSaBase(p)) {
                T.chat(p, T.t("crac.spawn.depuis_base", "/spawn ne sert pas ici. De la carte, on revient au spawn par une extraction (/extractions)."),
                    ChatFormatting.RED);
                return 0;
            }
            int combat = Heraliz.combatSecondsLeft(p);
            if (combat > 0) {
                T.chat(p, T.t("crac.spawn.combat", "Tu es en combat : /spawn dans %s s.", String.valueOf(combat)), ChatFormatting.RED);
                return 0;
            }
        }
        attendre(p, "spawn", () -> {
            // 19/11 (audit) : revu au départ ; seul un coup reçu annulait le compte à rebours, celui qui tirait pendant ce
            // temps arrivait au spawn encore en combat
            int combat = staff(p) ? 0 : Heraliz.combatSecondsLeft(p);
            if (combat > 0) {
                T.chat(p, T.t("crac.spawn.combat", "Tu es en combat : /spawn dans %s s.", String.valueOf(combat)), ChatFormatting.RED);
                return;
            }
            if (allerAuPointSpawn(p)) {
                // au-dessus de la barre d'objets, pas dans le chat : il passait par-dessus la radio de Varga (20/10)
                p.displayClientMessage(T.t("crac.spawn.arrive", "Te voici au spawn.").withStyle(ChatFormatting.GREEN), true);
            } else {
                T.chat(p, T.t("crac.spawn.indisponible", "Le spawn n'est pas disponible pour l'instant : préviens le staff."),
                    ChatFormatting.RED);
            }
        });
        return 1;
    }

    /**
     * Seulement vers le point /spawn défini par le staff (vraie téléportation) ; rend false sans rien faire s'il n'y en a
     * pas ou si son monde est absent. Lu par {@code SpawnCracApi} (retour d'une extraction).
     */
    public static boolean allerAuPointDefini(ServerPlayer p) {
        PointSpawn.Point pt = PointSpawn.get(p.server);
        ServerLevel l = pt == null ? null : PointSpawn.niveau(p.server, pt);
        if (l == null) {
            return false;
        }
        p.stopRiding();
        p.teleportTo(l, pt.x(), pt.y(), pt.z(), pt.lacet(), pt.tangage());
        p.resetFallDistance();
        return true;
    }

    /** Vers le point /spawn défini par le staff (si son monde existe), sinon vers le point de réveil (SpawnApi). */
    static boolean allerAuPointSpawn(ServerPlayer p) {
        PointSpawn.Point pt = PointSpawn.get(p.server);
        ServerLevel l = pt == null ? null : PointSpawn.niveau(p.server, pt);
        if (pt != null && l != null) {
            p.stopRiding();
            p.teleportTo(l, pt.x(), pt.y(), pt.z(), pt.lacet(), pt.tangage());
            p.resetFallDistance();
            return true;
        }
        if (pt != null) {
            Crac.LOGGER.warn("[CRac] point /spawn dans un monde absent ({}) : point de réveil à la place", pt.monde());
        }
        return allerAuSpawn(p);
    }

    private static int definirSpawn(CommandSourceStack src) throws com.mojang.brigadier.exceptions.CommandSyntaxException {
        ServerPlayer p = src.getPlayerOrException();
        PointSpawn.Point pt = new PointSpawn.Point(p.level().dimension().location(), p.getX(), p.getY(), p.getZ(), p.getYRot(), p.getXRot());
        if (!PointSpawn.definir(src.getServer(), pt)) {
            Reply.fail(src, T.t("crac.spawn.ecriture", "Impossible d'enregistrer le point /spawn (voir le journal du serveur)."));
            return 0;
        }
        Crac.LOGGER.info("[CRac] point /spawn défini par {} : {} {}", p.getGameProfile().getName(), pt.monde(), position(pt));
        Reply.ok(src, T.t("crac.spawn.defini",
            "Point /spawn défini ici : %s, %s (regard compris). La première arrivée (cinématique) ne change pas.",
            pt.monde().toString(), position(pt)).withStyle(ChatFormatting.GREEN));
        return 1;
    }

    private static int effacerSpawn(CommandSourceStack src) {
        if (!PointSpawn.definir(src.getServer(), null)) {
            Reply.fail(src, T.t("crac.spawn.ecriture", "Impossible d'enregistrer le point /spawn (voir le journal du serveur)."));
            return 0;
        }
        Reply.ok(src, T.t("crac.spawn.efface", "Point /spawn effacé : /spawn mène de nouveau au point de réveil de la cinématique.")
            .withStyle(ChatFormatting.YELLOW));
        return 1;
    }

    private static int voirSpawn(CommandSourceStack src) {
        PointSpawn.Point pt = PointSpawn.get(src.getServer());
        if (pt == null) {
            Reply.ok(src, T.t("crac.spawn.voir_aucun", "Aucun point /spawn défini : /spawn mène au point de réveil de la cinématique.")
                .withStyle(ChatFormatting.YELLOW));
        } else if (PointSpawn.niveau(src.getServer(), pt) != null) {
            Reply.ok(src, T.t("crac.spawn.voir", "Point /spawn : %s, %s.", pt.monde().toString(), position(pt)).withStyle(ChatFormatting.GREEN));
        } else {
            Reply.ok(src, T.t("crac.spawn.voir_absent", "Point /spawn : %s, %s, mais ce monde n'existe pas ici : /spawn mène au point de réveil.",
                pt.monde().toString(), position(pt)).withStyle(ChatFormatting.YELLOW));
        }
        return 1;
    }

    private static String position(PointSpawn.Point pt) {
        return String.format(Locale.ROOT, "%.1f %.1f %.1f", pt.x(), pt.y(), pt.z());
    }

    /** Le joueur est-il dans la zone d'un claim de son groupe (ou de son clan, droit d'entrer) ? */
    static boolean dansSaBase(ServerPlayer p) {
        return p.level() instanceof ServerLevel sl && baseEn(sl, p.blockPosition(), p.getUUID());
    }

    /** Ce point est-il dans la zone d'un claim du groupe du joueur (ou de son clan, droit d'entrer) ? */
    static boolean baseEn(ServerLevel sl, BlockPos pos, UUID joueur) {
        Claim c = ClaimManager.getAt(sl, pos);
        if (c == null) {
            return false;
        }
        Group g = GroupData.get(sl.getServer()).getById(c.groupId());
        return g != null && (g.isMember(joueur) || ClanAccess.allows(g, joueur, ClanAccess.Action.ENTER));
    }

    /** {@code SpawnApi.allerAuSpawn(ServerPlayer)} de HeraliZ Utils, lu par son nom (pas de dépendance). */
    static boolean allerAuSpawn(ServerPlayer p) {
        if (!spawnCherche) {
            spawnCherche = true;
            try {
                allerAuSpawn = Class.forName("fr.heralisz.utils.api.SpawnApi").getMethod("allerAuSpawn", ServerPlayer.class);
            } catch (ReflectiveOperationException | LinkageError e) {
                Crac.LOGGER.warn("[CRac] SpawnApi de HeraliZ Utils introuvable : /spawn ne peut pas marcher ({})", e.toString());
            }
        }
        if (allerAuSpawn == null) {
            return false;
        }
        try {
            return Boolean.TRUE.equals(allerAuSpawn.invoke(null, p));
        } catch (ReflectiveOperationException | RuntimeException e) {
            Crac.LOGGER.warn("[CRac] SpawnApi.allerAuSpawn en erreur", e);
            return false;
        }
    }

    /**
     * {@code SpawnApi.reapparitionALaBase(ServerPlayer)} de HeraliZ Utils (15/11, audit perf n° 2), lu par son nom (pas de
     * dépendance) : le joueur mort qui a choisi « À la base » réapparaît sur la carte, sans passer par le point de réveil
     * du spawn. Absente (ancienne version d'Utils) : rien, il passe par le camp comme avant.
     */
    static void reapparitionALaBase(ServerPlayer p) {
        if (!baseCherche) {
            baseCherche = true;
            try {
                reapparitionBase = Class.forName("fr.heralisz.utils.api.SpawnApi").getMethod("reapparitionALaBase", ServerPlayer.class);
            } catch (ReflectiveOperationException | LinkageError e) {
                Crac.LOGGER.warn("[CRac] SpawnApi.reapparitionALaBase de HeraliZ Utils introuvable : réapparition à la base par le camp ({})",
                    e.toString());
            }
        }
        if (reapparitionBase == null) {
            return;
        }
        try {
            reapparitionBase.invoke(null, p);
        } catch (ReflectiveOperationException | RuntimeException e) {
            Crac.LOGGER.warn("[CRac] SpawnApi.reapparitionALaBase en erreur", e);
        }
    }

    // ---------------------------------------------------------------------------------------------- messages

    /** Message dans le chat un peu après l'arrivée d'une téléportation (l'écran de chargement d'un monde passé). */
    static void apres(ServerPlayer p, Component texte) {
        MESSAGES.add(new Message(p.getUUID(), APRES_ARRIVEE, texte, null));
    }

    // ---------------------------------------------------------------------------------------------- départ immobile

    static void attendre(ServerPlayer p, String genre, Runnable action) {
        attendre(p, genre, action, null);
    }

    /**
     * Départ après {@code [home] immobile_s} secondes sans bouger ni être blessé ; avec {@code pret} (01/11), le départ
     * attend en plus que l'arrivée soit chargée en tâche de fond, {@value #ATTENTE_ARRIVEE} ticks au plus (« Préparation de
     * l'arrivée… ») : plus de chargement de la carte sur le fil du serveur au départ. Le staff part dès qu'elle est prête.
     */
    static void attendre(ServerPlayer p, String genre, Runnable action, @Nullable BooleanSupplier pret) {
        int s = staff(p) ? 0 : BasesReglages.i(BasesReglages.IMMOBILE_S, 3);
        if (s <= 0) {
            ATTENTES.remove(p.getUUID());
            if (pret == null || pret.getAsBoolean()) {
                action.run();
            } else {
                ATTENTES.put(p.getUUID(), new Attente(genre, p.position(), 0, action, pret, 0, false));
            }
            return;
        }
        ATTENTES.put(p.getUUID(), new Attente(genre, p.position(), s * 20, action, pret, 0, true));
        T.chat(p, T.t("crac.depart.ne_bouge_pas", "Ne bouge pas : départ dans %s s.", String.valueOf(s)), ChatFormatting.YELLOW);
        T.barre(p, T.t("crac.depart.ne_bouge_pas", "Ne bouge pas : départ dans %s s.", String.valueOf(s)), ChatFormatting.YELLOW);
    }

    /** Point /spawn gardé chargé dès le démarrage (01/11, {@link PointSpawn#garderCharge}). */
    @SubscribeEvent
    public static void demarrage(net.minecraftforge.event.server.ServerStartedEvent e) {
        PointSpawn.garderCharge(e.getServer());
    }

    @SubscribeEvent
    public static void arret(net.minecraftforge.event.server.ServerStoppedEvent e) {
        PointSpawn.oublier();
        Prechargement.vider();
        PlotsTuto.vider();
    }

    /** Chaque tick (MondeBasesServeur). */
    static void tick(MinecraftServer server) {
        Prechargement.tick();
        if (!MESSAGES.isEmpty()) {
            List<Message> encore = new ArrayList<>();
            List<Message> prets = new ArrayList<>();
            for (Message m : MESSAGES) {
                if (m.ticks() > 1) {
                    encore.add(new Message(m.joueur(), m.ticks() - 1, m.texte(), m.titre()));
                } else {
                    prets.add(m);
                }
            }
            MESSAGES.clear();
            MESSAGES.addAll(encore);
            for (Message m : prets) {
                ServerPlayer p = server.getPlayerList().getPlayer(m.joueur());
                if (p != null && m.titre() != null) {
                    fr.heraliz.noyau.api.Notifs.envoyer(p, m.titre(), m.texte(), fr.heraliz.noyau.api.Notifs.OK);
                } else if (p != null) {
                    p.sendSystemMessage(m.texte());
                }
            }
        }
        if (ATTENTES.isEmpty()) {
            return;
        }
        Iterator<Map.Entry<UUID, Attente>> it = ATTENTES.entrySet().iterator();
        Map<UUID, Attente> suite = new HashMap<>();
        List<Runnable> departs = new ArrayList<>();
        while (it.hasNext()) {
            Map.Entry<UUID, Attente> e = it.next();
            it.remove();
            ServerPlayer p = server.getPlayerList().getPlayer(e.getKey());
            Attente a = e.getValue();
            if (p == null || !p.isAlive()) {
                continue;
            }
            if (a.immobile() && p.position().distanceToSqr(a.depart()) > 0.36) {
                // poussé par un autre corps ou repoussé par un coup (1.21.1) : le départ suit le joueur
                if (!pousse(p)) {
                    T.chat(p, T.t("crac.depart.annule", "Départ annulé : tu as bougé."), ChatFormatting.RED);
                    continue;
                }
                a = new Attente(a.genre(), p.position(), a.ticks(), a.action(), a.pret(), a.enPlus(), a.immobile());
            }
            int t = a.ticks() - 1;
            if (t <= 0) {
                if (a.pret() == null || a.enPlus() >= ATTENTE_ARRIVEE || a.pret().getAsBoolean()) {
                    departs.add(a.action());
                    continue;
                }
                // 01/11 : compte à rebours fini, arrivée pas encore chargée : on attend (toujours immobile), sans geler le serveur
                if (a.enPlus() == 0) {
                    T.barre(p, T.t("crac.depart.preparation", "Préparation de l'arrivée…"), ChatFormatting.YELLOW);
                }
                suite.put(e.getKey(), new Attente(a.genre(), a.depart(), 0, a.action(), a.pret(), a.enPlus() + 1, a.immobile()));
                continue;
            }
            if (t % 20 == 0) {
                T.barre(p, T.t("crac.depart.ne_bouge_pas", "Ne bouge pas : départ dans %s s.", String.valueOf(t / 20)), ChatFormatting.YELLOW);
            }
            suite.put(e.getKey(), new Attente(a.genre(), a.depart(), t, a.action(), a.pret(), a.enPlus(), a.immobile()));
        }
        ATTENTES.putAll(suite);
        // les téléportations après le parcours (une action peut relancer une attente)
        for (Runnable r : departs) {
            try {
                r.run();
            } catch (RuntimeException ex) {
                Crac.LOGGER.error("[CRac] départ (/home, /rtp, /spawn) en erreur", ex);
            }
        }
    }

    /** Un autre corps touche le joueur, ou il vient d'être repoussé : ce déplacement n'est pas le sien. */
    private static boolean pousse(ServerPlayer p) {
        if (p.hurtTime > 0) {
            return true;
        }
        for (net.minecraft.world.entity.Entity e : p.level().getEntities(p, p.getBoundingBox().inflate(0.35))) {
            if (e.isPushable() && !e.isSpectator()) {
                return true;
            }
        }
        return false;
    }

    /** Blessé pendant l'attente : départ annulé. */
    @SubscribeEvent
    public static void blesse(LivingHurtEvent e) {
        // le staff (sans compte à rebours) qui attend son arrivée n'est pas arrêté par un coup (01/11)
        Attente a = e.getEntity() instanceof ServerPlayer sp ? ATTENTES.get(sp.getUUID()) : null;
        if (a != null && a.immobile() && e.getEntity() instanceof ServerPlayer p && ATTENTES.remove(p.getUUID()) != null) {
            T.chat(p, T.t("crac.depart.blesse", "Départ annulé : tu as été blessé."), ChatFormatting.RED);
        }
    }

    static void oublier(UUID joueur) {
        ATTENTES.remove(joueur);
        MESSAGES.removeIf(m -> m.joueur().equals(joueur));
    }
}
