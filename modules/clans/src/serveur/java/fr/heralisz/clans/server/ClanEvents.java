package fr.heralisz.clans.server;

import fr.heralisz.clans.ClansConfig;
import fr.heralisz.clans.HeraliszClans;
import fr.heralisz.clans.api.ClansApi;
import fr.heralisz.clans.model.Clan;
import fr.heralisz.clans.model.Evenement;
import fr.heralisz.clans.model.LienJoueur;
import fr.heralisz.clans.model.Membre;
import fr.heralisz.clans.model.QueteEtat;
import fr.heralisz.clans.model.SourceXp;
import fr.heralisz.clans.network.ClansNet;
import fr.heralisz.clans.network.Packets;
import fr.heralisz.clans.territory.api.TerritoireEvents;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.player.Player;
import net.minecraftforge.event.ServerChatEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.LivingDamageEvent;
import net.minecraftforge.event.entity.living.LivingDeathEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerAboutToStartEvent;
import net.minecraftforge.event.server.ServerStoppingEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.registries.ForgeRegistries;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;

/**
 * Evenements serveur des clans :
 * <ul>
 * <li>connexion/deconnexion : dernier nom, vuLe, snapshot + invitations + tags ;</li>
 * <li>stats : kills (joueurs avec anti-boost : pas de camarade, pas de victime fraichement reapparue, pas le meme
 * couple avant 10 min, pas la meme adresse IP / rodeurs MONSTER hors boss / boss des 8 mods de boss, liste BOSS), morts,
 * degats reels ({@link LivingDamageEvent}, apres armure, bornes aux PV restants), temps de jeu (+20 ticks/s), loot ouvert
 * (premiere fouille d'un conteneur rempli de HeraliZ Loot, {@link #fouille}), distance parcourue (quete) ; les quetes de
 * temps et de distance ne comptent que le jeu actif sur la carte (25/10, voir {@link #seconde}) ;</li>
 * <li>liste Tab : prefixe « [TAG] » colore ; chat : mode /cc ;</li>
 * <li>tick : synchronisation groupee, horaires des quetes, purge des invitations ;</li>
 * <li>territoires : XP, stats, quetes, journal et annonces pour Capture / Perdu / Ravitaillement / TenueMinute.</li>
 * </ul>
 * Un joueur en match (drapeau {@link ClansApi#EN_MATCH} dans persistentData, pose par HeraliZ Matchs) est ignore par
 * les stats et les quetes : morts, kills (tueur ou victime en match), degats, loot, temps de jeu, distance.
 * Tout est sur le fil serveur. Rien n'est alloue par tick hors des changements reels.
 */
public final class ClanEvents {
    private ClanEvents() {
    }

    /** Les boss des 8 mods de boss (les sbires, projectiles et parties de ces mods ne comptent pas). */
    private static final Set<String> BOSS = Set.of(
            "heralisz_knight:burned_king", "heralisz_kraken:kraken", "heralisz_mammoth:mammoth", "heralisz_mere:ruin_mother",
            "heralisz_n07:sujet_n07", "heralisz_plague:plague_bearer", "heralisz_sylvorn:sylvorn", "heralisz_vulkhar:vulkhar");
    /** Au-dela (m/s), le deplacement est ignore : teleportation, vehicule (a pied, on ne depasse pas ~8 m/s ; avant : 25). */
    private static final double DISTANCE_MAX_PAR_S = 12;
    /** Metres a pied a faire dans une minute de jeu pour qu'elle compte dans les quetes « Jouer N minutes » (sans action). */
    private static final double METRES_MINUTE_ACTIVE = 10;

    /**
     * Minute de jeu en cours d'un joueur pour les quetes TEMPS_JEU_MIN (25/10, anti-AFK : avant, chaque membre connecte
     * faisait avancer la quete, meme immobile au spawn) : secondes passees sur la carte en survie, metres faits a pied,
     * action faite (degats infliges, cache fouillee). La minute compte si le joueur a marche ou agi.
     */
    private static final class MinuteJeu {
        int secondes;
        double metres;
        boolean action;
    }

    private static final Map<UUID, MinuteJeu> MINUTES = new HashMap<>();

    /** Derniere position connue (x, z, dimension) pour la distance. */
    private static final Map<UUID, double[]> POS = new HashMap<>();
    /** Metres accumules par clan, pas encore comptes dans la quete. */
    private static final Map<UUID, Double> DISTANCE_RESTE = new HashMap<>();
    /** Anti-boost : tueur -> (victime -> ms du dernier kill compte). */
    private static final Map<UUID, Map<UUID, Long>> KILLS_RECENTS = new HashMap<>();
    /** Anti-boost : joueur -> ms de sa derniere reapparition (ou connexion). */
    private static final Map<UUID, Long> REAPPARU = new HashMap<>();
    private static int ticks;
    /** Vrai pendant l'arret : les deconnexions qui suivent ne font plus de synchronisation (le store note juste « vu le »). */
    private static boolean arret;
    /** L'ecouteur des fouilles de HeraliZ Loot est branche (une seule fois : sa liste vit autant que le jeu). */
    private static boolean fouillesBranchees;

    // ------------------------------------------------------------------ cycle de vie
    @SubscribeEvent
    public static void onServerStart(ServerAboutToStartEvent e) {
        brancherFouilles();
        Quetes.charger();
        viderTables();
        ticks = 0;
        arret = false;
    }

    /** Arret : le store a deja note les « vu le » et sauvegarde (ClanStore est enregistre avant sur le bus). */
    @SubscribeEvent
    public static void onServerStop(ServerStoppingEvent e) {
        arret = true;
        Sync.vider();
        ClanService.vider();
        viderTables();
    }

    private static void viderTables() {
        POS.clear();
        DISTANCE_RESTE.clear();
        KILLS_RECENTS.clear();
        REAPPARU.clear();
        MINUTES.clear();
    }

    // ------------------------------------------------------------------ connexion
    @SubscribeEvent
    public static void onLogin(PlayerEvent.PlayerLoggedInEvent e) {
        if (!(e.getEntity() instanceof ServerPlayer p)) return;
        ClanStore store = ClanStore.get();
        if (store == null) return;
        String nom = p.getGameProfile().getName();
        long now = System.currentTimeMillis();
        REAPPARU.put(p.getUUID(), now); // un joueur tue juste apres sa connexion ne compte pas
        LienJoueur l = store.lien(p.getUUID());
        if (!nom.equals(l.dernierNom)) {
            l.dernierNom = nom;
            store.marquerDirtyJoueurs();
        }
        Clan c = store.clanDe(p.getUUID());
        boolean avisCourbe = false;
        if (c != null) {
            Membre m = c.membre(p.getUUID());
            if (m != null) {
                // 31/10 : premiere connexion depuis le passage du clan sur la nouvelle courbe des niveaux : il le sait
                avisCourbe = c.niveauAvantCourbe > 1 && c.courbeLe > 0 && m.vuLe < c.courbeLe;
                m.dernierNom = nom;
                // 21/11 (staff caché) : « vu le » et temps de jeu d'avant cette partie, montrés à son clan s'il est caché
                Sync.debutSession(p.getUUID(), m.vuLe, m.stats.tempsJeuTicks, now);
                m.vuLe = now;
                store.marquerDirty(c);
            }
            Sync.marquer(c); // les autres voient le point vert
        }
        Sync.envoyerEtat(p);
        // 21/11 : table des tags complete pour lui seul et son tag aux autres en difference, a la fin du tick (avant : la
        // table complete a tous, et la liste Tab de tous ses membres en ligne rafraichie alors qu'elle ne change pas)
        Sync.arriveeTags(p);
        // 03/11 : bareme de /clan don pour l'infobulle des objets de valeur (avec ou sans clan)
        ClansNet.toPlayer(p, XpClan.paquetDons());
        if (avisCourbe) {
            p.sendSystemMessage(ClanService.prefixe(c).append(Component.translatableWithFallback("msg.courbe_niveaux",
                    "Les niveaux de clan sont devenus plus durs : votre clan garde toute son XP, recomptée sur la nouvelle échelle (niveau %s → niveau %s). Les améliorations déjà achetées sont toutes gardées ; la capture des zones s'ouvre au niveau %s.",
                    c.niveauAvantCourbe, c.niveau, fr.heralisz.clans.model.Arbre.NIVEAU_CAPTURE)));
        }
        // 25/10 : exclu ou clan dissous pendant son absence, il le sait des son arrivee
        if (!l.absence.isEmpty()) {
            int i = l.absence.indexOf(':');
            String genre = i < 0 ? l.absence : l.absence.substring(0, i), tag = i < 0 ? "?" : l.absence.substring(i + 1);
            l.absence = "";
            store.marquerDirtyJoueurs();
            if (c == null) {
                if (genre.equals("exclu")) {
                    p.sendSystemMessage(Component.translatableWithFallback("msg.absence.exclu",
                            "Pendant ton absence, tu as été exclu du clan [%s].", tag).withStyle(s -> s.withColor(0xFFB347)));
                    long delai = ClanService.delaiRejoindre(store, p.getUUID());
                    if (delai > 0) ServerHandlers.info(p, "msg.delai_apres_depart", ClanService.duree(delai));
                } else {
                    p.sendSystemMessage(Component.translatableWithFallback("msg.absence.dissous",
                            "Pendant ton absence, le clan [%s] a été dissous.", tag)
                            .withStyle(s -> s.withColor(0xFFB347)));
                }
            }
        }
        // fichier des clans lu en partie au demarrage : l'operateur qui arrive le sait (copie gardee a cote)
        if (store.lectureIncomplete() && p.hasPermissions(2)) {
            p.sendSystemMessage(Component.translatableWithFallback("msg.admin.lecture_incomplete",
                    "Attention : heralisz_clans/clans.json ou joueurs.json n'a pas pu être lu en entier au démarrage. L'original est gardé à côté (.illisible-…) : arrêtez le serveur, corrigez cette copie et remettez-la à la place avant de redémarrer.")
                    .withStyle(net.minecraft.ChatFormatting.RED));
        }
    }

    @SubscribeEvent
    public static void onLogout(PlayerEvent.PlayerLoggedOutEvent e) {
        if (!(e.getEntity() instanceof ServerPlayer p)) return;
        UUID u = p.getUUID();
        ServerHandlers.oublier(u);
        ClanService.oublier(u);
        Sync.ecranFerme(u);
        Sync.finSession(u);
        POS.remove(u);
        // KILLS_RECENTS reste (23/12, audit d'ouverture) : se reconnecter remettait à zéro les 10 min entre deux kills de la même
        // victime (classement des tueurs, XP et quêtes du clan) ; vidé par vingtSecondes
        REAPPARU.remove(u);
        MINUTES.remove(u);
        ClanStore store = ClanStore.get();
        if (store == null) return;
        Clan c = store.clanDe(u);
        // 21/11 : son tag retire chez les autres en difference, a la fin du tick (il n'est alors plus dans la liste des
        // joueurs) ; rien pendant l'arret (tout le monde part)
        Sync.departTags(u, c != null && !arret);
        if (c == null) return;
        Membre m = c.membre(u);
        if (m != null) {
            m.vuLe = System.currentTimeMillis();
            store.marquerDirty(c);
        }
        if (arret) return;
        Sync.marquer(c);
    }

    // ------------------------------------------------------------------ liste Tab et chat
    @SubscribeEvent
    public static void onTabName(PlayerEvent.TabListNameFormat e) {
        ClanStore store = ClanStore.get();
        if (store == null) return;
        Clan c = store.clanDe(e.getEntity().getUUID());
        if (c == null) return;
        e.setDisplayName(ClanService.prefixe(c).append(e.getEntity().getDisplayName()));
    }

    /**
     * Mode bascule : priorite LOWEST pour laisser les autres ecouteurs (mute, filtres) annuler avant nous ; un
     * evenement deja annule ne nous parvient pas. Le message passe par {@link ClanService#chat} (cadence, mute).
     */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onChat(ServerChatEvent e) {
        ServerPlayer p = e.getPlayer();
        if (!ClanService.enModeChat(p)) return;
        e.setCanceled(true);
        ClanService.chat(p, e.getRawText());
    }

    // ------------------------------------------------------------------ stats
    @SubscribeEvent
    public static void onRespawn(PlayerEvent.PlayerRespawnEvent e) {
        if (e.getEntity() instanceof ServerPlayer p) REAPPARU.put(p.getUUID(), System.currentTimeMillis());
    }

    /**
     * Anti-boost d'un kill joueur : pas de camarade de clan, pas la meme adresse IP que le tueur (02/11 : comptes
     * secondaires, comme la quete du jour de Varga), pas de victime reapparue (ou connectee) il y a moins de
     * {@code anti_boost_reapparition_s}, pas le meme couple tueur/victime avant {@code anti_boost_couple_min}. Un kill
     * accepte est memorise. S'applique aux stats, a l'XP et aux quetes KILL_JOUEURS.
     */
    private static boolean killJoueurValide(@javax.annotation.Nullable Clan c, ServerPlayer tueur, Player victime, long now) {
        if (c != null && c.estMembre(victime.getUUID())) return false;
        if (victime instanceof ServerPlayer v && memeAdresse(tueur, v)) return false;
        Long reapparu = REAPPARU.get(victime.getUUID());
        if (reapparu != null && now - reapparu < ClansConfig.BOOST_REAPPARITION_S.get() * 1000L) return false;
        long delai = ClansConfig.BOOST_COUPLE_MIN.get() * 60_000L;
        Map<UUID, Long> table = KILLS_RECENTS.computeIfAbsent(tueur.getUUID(), k -> new HashMap<>());
        Long dernier = table.get(victime.getUUID());
        if (dernier != null && now - dernier < delai) return false;
        if (table.size() > 256) table.values().removeIf(t -> now - t >= delai);
        table.put(victime.getUUID(), now);
        return true;
    }

    /** Les deux joueurs jouent depuis la meme adresse IP (adresse inconnue : non). */
    static boolean memeAdresse(ServerPlayer a, ServerPlayer b) {
        String ia = adresse(a), ib = adresse(b);
        return !ia.isEmpty() && ia.equals(ib);
    }

    private static String adresse(ServerPlayer p) {
        try {
            String s = p.connection == null ? null : p.getIpAddress();
            return s == null ? "" : s;
        } catch (RuntimeException e) {
            return "";
        }
    }

    /**
     * Morts sans auteur qui suivent une mise a terre ou une fuite : le kill revient au joueur credite par le jeu
     * ({@code getKillCredit}). Reanimation (mod de l'utilisateur) : saignement, abandon, deconnexion a terre ; il pose
     * lui-meme le credit ({@code setLastHurtByPlayer}) sur celui qui a mis a terre juste avant de tuer. HeraliZ Matchs :
     * deconnexion en combat (le message de mort nomme deja ce joueur). L'execution ({@code reanimation:execution}) a un
     * auteur : le bourreau.
     */
    static final Set<String> MORTS_SANS_AUTEUR_CREDITEES = Set.of("reanimation:bleed_out", "reanimation:give_up",
            "reanimation:disconnect", "heraliz_noyau:deconnexion_combat");

    /** Tueur a compter : l'auteur de la source, sinon le joueur credite pour les morts de {@link #MORTS_SANS_AUTEUR_CREDITEES}. */
    static Entity tueur(LivingDeathEvent e) {
        Entity src = e.getSource().getEntity();
        if (src != null) return src;
        String type = e.getSource().typeHolder().unwrapKey().map(k -> k.location().toString()).orElse("");
        if (!MORTS_SANS_AUTEUR_CREDITEES.contains(type)) return null;
        LivingEntity credit = e.getEntity().getKillCredit();
        return credit instanceof Player ? credit : null;
    }

    @SubscribeEvent
    public static void onDeath(LivingDeathEvent e) {
        ClanStore store = ClanStore.get();
        if (store == null) return;
        LivingEntity victime = e.getEntity();
        if (victime.level().isClientSide()) return;
        Entity src = tueur(e);
        // match (HeraliZ Matchs) : ni la mort ni le kill ne comptent
        if (ClansApi.enMatch(victime) || ClansApi.enMatch(src)) return;
        // profil des joueurs (19/11, /profil) : memes regles que les statistiques des clans, avec ou sans clan (bots, tutoriel
        // des bases et createur ecartes par Profils)
        if (victime instanceof ServerPlayer joueurMort) fr.heralisz.clans.profil.Profils.mort(joueurMort, src);
        else if (src instanceof ServerPlayer auteur && !estBoss(victime) && victime.getType().getCategory() == MobCategory.MONSTER) {
            fr.heralisz.clans.profil.Profils.zombie(auteur);
        }
        double[] pvp = saison(e, victime, src);
        if (victime instanceof ServerPlayer mort) {
            Clan c = store.clanDe(mort.getUUID());
            Membre m = c == null ? null : c.membre(mort.getUUID());
            if (m != null) {
                m.stats.morts++;
                store.marquerDirty(c);
                Sync.marquerLent(c);
                // historique du clan (11/11) : la mort du membre, sa cause et les points de saison perdus
                if (!mort.getTags().contains("heraliz_bot")) fr.heralisz.clans.historique.Historique.mort(c, mort, src, pvp[1]);
            }
        }
        if (!(src instanceof ServerPlayer tueur) || tueur == victime) return;
        Clan c = store.clanDe(tueur.getUUID());
        Membre m = c == null ? null : c.membre(tueur.getUUID());
        if (victime instanceof Player joueur) {
            // bots de charge (/bots) : ni XP ni quête, ni classement
            if (joueur.getTags().contains("heraliz_bot") || tueur.getTags().contains("heraliz_bot")) return;
            // historique du clan (11/11) : le kill du membre, avec les points de saison gagnés (0 : la saison ne le comptait pas)
            if (m != null) fr.heralisz.clans.historique.Historique.kill(c, tueur, joueur, pvp[0]);
            // une seule vérification (elle note le couple tueur / victime) : sert au classement des kills de tous les
            // joueurs, avec ou sans clan (hologramme du spawn, 03/11), puis aux statistiques du clan
            if (!killJoueurValide(c, tueur, joueur, System.currentTimeMillis())) return;
            fr.heralisz.clans.classement.KillsJoueurs.ajouter(tueur.getUUID(), tueur.getGameProfile().getName());
            fr.heralisz.clans.profil.Profils.kill(tueur);   // serie de kills du profil (19/11)
            if (m == null) return;
            m.stats.kills++;
            ClanService.ajouterXp(c, SourceXp.JOUEUR, ClansConfig.XP_KILL_JOUEUR.get(), tueur.getUUID());
            Quetes.progresser(c, QueteEtat.Type.KILL_JOUEURS, 1);
        } else if (m == null) {
            return;
        } else if (estBoss(victime)) {
            m.stats.boss++;
            ClanService.ajouterXp(c, SourceXp.BOSS, ClansConfig.XP_BOSS.get(), tueur.getUUID());
            Quetes.progresser(c, QueteEtat.Type.KILL_BOSS, 1);
        } else if (victime.getType().getCategory() == MobCategory.MONSTER) {
            m.stats.zombies++;
            ClanService.ajouterXp(c, SourceXp.ZOMBIE, ClansConfig.XP_KILL_ZOMBIE.get(), tueur.getUUID());
            Quetes.progresser(c, QueteEtat.Type.KILL_ZOMBIES, 1);
        } else {
            return;
        }
        store.marquerDirty(c);
        Sync.marquerLent(c);
    }

    // ------------------------------------------------------------------ saison des clans
    /** Monde du spawn et monde du tutoriel des bases : jamais de points de saison. */
    private static final Set<String> MONDES_SANS_POINTS = Set.of("heralisz:spawn", "crac:bases", "crac:tuto");
    /** Etiquette posee sur un boss invoque par le staff (/summon, oeuf) : pas de points. */
    public static final String SANS_POINTS = "heraliz_saison_sans_points";
    /** Degats des joueurs sur chaque boss vivant (boss -> joueur -> degats) : points du boss partages a sa mort. */
    private static final Map<UUID, Map<UUID, Double>> DEGATS_BOSS = new HashMap<>();

    /** Aucun point de kill (jamais modifie). */
    private static final double[] SANS_POINTS_KILL = new double[2];

    /**
     * Points de saison de la mort de {@code victime}. Rend, pour un joueur tue par un joueur, {points gagnes par le clan du
     * tueur, points perdus par celui de la victime} (historique du clan, 11/11), sinon {0, 0}.
     */
    private static double[] saison(LivingDeathEvent e, LivingEntity victime, @javax.annotation.Nullable Entity src) {
        if (!fr.heralisz.clans.saison.Saison.active()) return SANS_POINTS_KILL;
        String monde = victime.level().dimension().location().toString();
        if (MONDES_SANS_POINTS.contains(monde) || monde.startsWith("heraliz_clashwar:")) {
            DEGATS_BOSS.remove(victime.getUUID());
            return SANS_POINTS_KILL;
        }
        String type = idType(victime);
        var bareme = fr.heralisz.clans.saison.Saison.bareme();
        if (type != null && bareme.boss.contains(type)) {
            Map<UUID, Double> parts = DEGATS_BOSS.remove(victime.getUUID());
            if (parts == null || victime.getTags().contains(SANS_POINTS)) return SANS_POINTS_KILL;
            double total = 0;
            for (double v : parts.values()) total += v;
            if (total <= 0) return SANS_POINTS_KILL;
            ClanStore store = ClanStore.get();
            if (store == null) return SANS_POINTS_KILL;
            // part de chaque clan = ses degats / tous les degats des joueurs
            Map<UUID, Double> parClan = new HashMap<>();
            for (Map.Entry<UUID, Double> x : parts.entrySet()) {
                Clan c = store.clanDe(x.getKey());
                if (c != null) parClan.merge(c.id, x.getValue() / total, Double::sum);
            }
            for (Map.Entry<UUID, Double> x : parClan.entrySet()) {
                fr.heralisz.clans.saison.Saison.boss(store.get(x.getKey()), type, x.getValue());
            }
            return SANS_POINTS_KILL;
        }
        if (!(src instanceof ServerPlayer tueur) || tueur == victime) return SANS_POINTS_KILL;
        if (victime instanceof ServerPlayer mort) {
            Long reapparu = REAPPARU.get(mort.getUUID());
            if (reapparu != null && System.currentTimeMillis() - reapparu < ClansConfig.BOOST_REAPPARITION_S.get() * 1000L) return SANS_POINTS_KILL;
            return fr.heralisz.clans.saison.Saison.kill(tueur, mort);
        }
        if (type == null || victime.getTags().contains(fr.heralisz.clans.territory.Assauts.TAG)) return SANS_POINTS_KILL;
        String source = bareme.entites.get(type);
        if (source != null) fr.heralisz.clans.saison.Saison.pve(tueur, source, 1);
        return SANS_POINTS_KILL;
    }

    @javax.annotation.Nullable
    private static String idType(Entity e) {
        ResourceLocation id = ForgeRegistries.ENTITY_TYPES.getKey(e.getType());
        return id == null ? null : id.toString();
    }

    /** Degats d'un joueur sur un boss (avant armure : la part compte, pas le total). */
    @SubscribeEvent
    public static void onBossTouche(net.minecraftforge.event.entity.living.LivingHurtEvent e) {
        if (!(e.getSource().getEntity() instanceof ServerPlayer p) || e.getAmount() <= 0) return;
        if (!fr.heralisz.clans.saison.Saison.active()) return;
        String type = idType(e.getEntity());
        if (type == null || !fr.heralisz.clans.saison.Saison.bareme().boss.contains(type)) return;
        if (DEGATS_BOSS.size() > 64 && !DEGATS_BOSS.containsKey(e.getEntity().getUUID())) DEGATS_BOSS.clear();
        double reel = Math.min(e.getAmount(), e.getEntity().getHealth());
        DEGATS_BOSS.computeIfAbsent(e.getEntity().getUUID(), k -> new HashMap<>()).merge(p.getUUID(), reel, Double::sum);
    }

    /** Un boss invoque par le staff (/summon, oeuf) ne rapporte aucun point ; ceux des salles de boss, si. */
    @SubscribeEvent
    public static void onApparition(net.minecraftforge.event.entity.living.MobSpawnEvent.FinalizeSpawn e) {
        var t = e.getSpawnType();
        if (t != net.minecraft.world.entity.MobSpawnType.COMMAND && t != net.minecraft.world.entity.MobSpawnType.SPAWN_EGG
                && t != net.minecraft.world.entity.MobSpawnType.DISPENSER) return;
        String type = idType(e.getEntity());
        if (type != null && fr.heralisz.clans.saison.Saison.bareme().boss.contains(type)) e.getEntity().addTag(SANS_POINTS);
    }

    private static boolean estBoss(LivingEntity v) {
        ResourceLocation id = ForgeRegistries.ENTITY_TYPES.getKey(v.getType());
        return id != null && BOSS.contains(id.toString());
    }

    /** Degats reels : apres armure/enchantements, bornes aux PV + absorption de la victime ; pas sur un camarade. */
    @SubscribeEvent
    public static void onDamage(LivingDamageEvent e) {
        Entity src = e.getSource().getEntity();
        if (!(src instanceof ServerPlayer attaquant)) return;
        LivingEntity victime = e.getEntity();
        if (victime == attaquant || e.getAmount() <= 0) return;
        if (ClansApi.enMatch(attaquant) || ClansApi.enMatch(victime)) return;
        ClanStore store = ClanStore.get();
        if (store == null) return;
        Clan c = store.clanDe(attaquant.getUUID());
        Membre m = c == null ? null : c.membre(attaquant.getUUID());
        if (m == null) return;
        if (victime instanceof Player && c.estMembre(victime.getUUID())) return;
        double reel = Math.min(e.getAmount(), victime.getHealth() + victime.getAbsorptionAmount());
        if (reel <= 0) return;
        action(attaquant);
        m.stats.degats += reel;
        store.marquerDirty(c);
        Quetes.progresser(c, QueteEtat.Type.DEGATS, (long) Math.floor(reel));
        Sync.marquerLent(c);
    }

    /**
     * HeraliZ Loot appelle {@link #fouille} a la premiere ouverture d'un conteneur rempli (rotation, familles, salles a
     * carte, coffres T7), par reflexion comme les quetes du jour de HeraliZ Quetes. Sans Loot, les quetes « Fouiller N
     * caches » ne sont pas tirees (02/11 ; avant, elles comptaient un clic sur des blocs {@code cfm:loot_*} disparus et
     * ne pouvaient jamais avancer).
     */
    @SuppressWarnings("unchecked")
    private static void brancherFouilles() {
        if (!fouillesBranchees) {
            try {
                Class.forName("fr.heraliz.loot.EvenementsLoot").getMethod("ecouterFouille", java.util.function.BiConsumer.class)
                        .invoke(null, (java.util.function.BiConsumer<ServerPlayer, net.minecraft.nbt.CompoundTag>) ClanEvents::fouille);
                fouillesBranchees = true;
            } catch (ReflectiveOperationException | LinkageError ex) {
                HeraliszClans.LOG.warn("[clans] HeraliZ Loot absent : quetes « Fouiller N caches » ecartees ({})", ex.toString());
            }
        }
        Quetes.fouillesPossibles(fouillesBranchees);
    }

    /**
     * Cache fouillee : premiere ouverture d'un conteneur de loot rempli (HeraliZ Loot ne rappelle pas pour une
     * reouverture, ni pour un createur ou un spectateur). Compte pour les stats, la minute de jeu active et les quetes
     * LOOT_OUVERTS.
     */
    static void fouille(ServerPlayer p, net.minecraft.nbt.CompoundTag infos) {
        if (ClansApi.enMatch(p)) return;
        fr.heralisz.clans.profil.Profils.conteneur(p);   // profil des joueurs (19/11), avec ou sans clan
        ClanStore store = ClanStore.get();
        if (store == null) return;
        Clan c = store.clanDe(p.getUUID());
        Membre m = c == null ? null : c.membre(p.getUUID());
        if (m == null) return;
        action(p);
        m.stats.lootOuverts++;
        store.marquerDirty(c);
        Quetes.progresser(c, QueteEtat.Type.LOOT_OUVERTS, 1);
        Sync.marquerLent(c);
    }

    // ------------------------------------------------------------------ tick
    @SubscribeEvent
    public static void onTick(TickEvent.ServerTickEvent e) {
        if (e.phase != TickEvent.Phase.END) return;
        ClanStore store = ClanStore.get();
        if (store == null) return;
        ticks++;
        Sync.tick();
        if (ticks % 20 == 0) seconde(store, e.getServer());
        if (ticks % 400 == 0) vingtSecondes(store, e.getServer());
    }

    /**
     * Chaque seconde : temps de jeu (+20 ticks, statistique), quetes « Jouer N minutes » et distance des membres en
     * ligne ; chaque minute, « vu le » des membres connectes (sans marquer sale : une mort brutale du serveur perd au plus
     * une minute). 25/10 (anti-AFK) : les quetes de temps et de distance ne comptent que sur la carte, en survie ou en
     * aventure ; la distance seulement a pied (ni vehicule, ni train, ni nage, ni vol) ; une minute de temps seulement si
     * le joueur a marche au moins {@link #METRES_MINUTE_ACTIVE} metres ou agi (degats, cache fouillee) pendant cette minute.
     */
    private static void seconde(ClanStore store, MinecraftServer server) {
        if (ticks % 1200 == 0) store.noterVus(server, System.currentTimeMillis());
        for (ServerPlayer p : server.getPlayerList().getPlayers()) {
            if (ClansApi.enMatch(p)) continue; // en match : ni temps de jeu ni distance (le saut au retour est ignore)
            Clan c = store.clanDe(p.getUUID());
            Membre m = c == null ? null : c.membre(p.getUUID());
            if (m == null) continue;
            // statistique affichee : tout le temps en ligne
            long avant = m.stats.tempsJeuTicks;
            m.stats.tempsJeuTicks += 20;
            if (avant / 1200 != m.stats.tempsJeuTicks / 1200) {
                Sync.marquerLent(c);
                store.marquerDirty(c);
            }
            boolean enJeu = EtatJoueur.surCarte(p) && p.isAlive() && !p.isCreative() && !p.isSpectator();
            boolean aPied = enJeu && !p.isPassenger() && !p.isInWater() && !p.isFallFlying() && !p.getAbilities().flying;
            // distance horizontale (meme dimension, bornee : teleportation et vehicule ignores)
            double dim = p.level().dimension().location().hashCode();
            double[] prev = POS.get(p.getUUID());
            double x = p.getX(), z = p.getZ();
            double d = 0;
            if (prev != null && prev[2] == dim && aPied) {
                double brut = Math.hypot(x - prev[0], z - prev[1]);
                if (brut > 0.05 && brut <= DISTANCE_MAX_PAR_S) d = brut;
            }
            if (d > 0) {
                double reste = DISTANCE_RESTE.getOrDefault(c.id, 0.0) + d;
                long entier = (long) Math.floor(reste);
                if (entier > 0) {
                    Quetes.progresser(c, QueteEtat.Type.DISTANCE_M, entier);
                    reste -= entier;
                }
                DISTANCE_RESTE.put(c.id, reste);
            }
            if (enJeu) {
                MinuteJeu mn = MINUTES.computeIfAbsent(p.getUUID(), k -> new MinuteJeu());
                mn.metres += d;
                if (++mn.secondes >= 60) {
                    if (mn.action || mn.metres >= METRES_MINUTE_ACTIVE) Quetes.progresser(c, QueteEtat.Type.TEMPS_JEU_MIN, 1);
                    mn.secondes = 0;
                    mn.metres = 0;
                    mn.action = false;
                }
            }
            if (prev == null) {
                prev = new double[3];
                POS.put(p.getUUID(), prev);
            }
            prev[0] = x;
            prev[1] = z;
            prev[2] = dim;
        }
    }

    /** Action de jeu (degats infliges, cache fouillee) : la minute en cours compte pour les quetes « Jouer N minutes ». */
    private static void action(ServerPlayer p) {
        MINUTES.computeIfAbsent(p.getUUID(), k -> new MinuteJeu()).action = true;
    }

    /** Toutes les 20 s : horaires des quetes, purge des invitations expirees. */
    private static void vingtSecondes(ClanStore store, MinecraftServer server) {
        long now = System.currentTimeMillis();
        Set<UUID> invitesTouches = null;
        for (Clan c : store.tous()) {
            if (Quetes.verifier(c, now)) {
                store.marquerDirty(c);
                Sync.marquer(c);
            }
            if (!c.invitations.isEmpty()) {
                List<UUID> expires = new ArrayList<>(2);
                c.invitations.removeIf(i -> {
                    if (!i.expiree(now)) return false;
                    expires.add(i.invite());
                    return true;
                });
                if (!expires.isEmpty()) {
                    store.marquerDirty(c);
                    if (invitesTouches == null) invitesTouches = new HashSet<>();
                    invitesTouches.addAll(expires);
                }
            }
        }
        if (invitesTouches != null) {
            for (UUID u : invitesTouches) {
                ServerPlayer p = server.getPlayerList().getPlayer(u);
                if (p != null) Sync.envoyerInvitations(p);
            }
        }
        DISTANCE_RESTE.keySet().removeIf(id -> store.get(id) == null);
        if (!KILLS_RECENTS.isEmpty()) {
            long delai = ClansConfig.BOOST_COUPLE_MIN.get() * 60_000L;
            KILLS_RECENTS.values().removeIf(table -> {
                table.values().removeIf(quand -> now - quand >= delai);
                return table.isEmpty();
            });
        }
        ClanService.purger(now);
    }

    // ------------------------------------------------------------------ territoires
    @SubscribeEvent
    public static void onCapture(TerritoireEvents.Capture e) {
        ClanStore store = ClanStore.get();
        Clan c = store == null ? null : store.get(e.clanId);
        if (c == null) return;
        long now = System.currentTimeMillis();
        int n = 0;
        for (UUID u : e.capteurs) {
            Membre m = c.membre(u);
            if (m != null) {
                m.stats.captures++;
                n++;
            }
        }
        // l'XP va au clan une fois (plafond du jour des captures compris) ; la part de chaque capteur est comptee dans ses stats
        long xp = ClanService.ajouterXp(c, SourceXp.CAPTURE, ClansConfig.XP_CAPTURE.get(), null);
        if (n > 0 && xp > 0) {
            long part = xp / n;
            for (UUID u : e.capteurs) {
                Membre m = c.membre(u);
                if (m != null) m.stats.xpApporte += part;
            }
        }
        Quetes.progresser(c, QueteEtat.Type.CAPTURES, 1);
        c.statZone(e.zoneId).captures++;
        c.ajouterEvenement(new Evenement(now, Evenement.Genre.CAPTURE, e.nomZone));
        store.marquerDirty(c);
        Sync.marquer(c);
        // annonce a tout le serveur : chat + toast + son
        annoncerATous(ClanService.prefixe(c).append(Component.translatable("msg.capture", e.nomZone, c.tag)),
                new Packets.NoticeS2C(Packets.NoticeS2C.Genre.CAPTURE, List.of(e.nomZone, c.tag), "capture_reussie", c.banniere));
        // 27/10 (regle du proprietaire) : la zone n'est tenue que tenue_min, protegee, puis redevient libre : le clan le sait
        long tenue = fr.heralisz.clans.territory.Territoires.tenueMs();
        if (tenue > 0) {
            ClanService.diffuserChat(c, ClanService.prefixe(c).append(Component.translatableWithFallback("msg.capture_tenue",
                    "%s est à vous pendant %s : personne ne peut la prendre, ensuite elle redevient libre (à recapturer).",
                    e.nomZone, fr.heralisz.clans.territory.Territoires.duree(tenue))));
        }
    }

    @SubscribeEvent
    public static void onPerdu(TerritoireEvents.Perdu e) {
        ClanStore store = ClanStore.get();
        Clan c = store == null ? null : store.get(e.clanId);
        if (c == null) return;
        c.ajouterEvenement(new Evenement(System.currentTimeMillis(), Evenement.Genre.ZONE_PERDUE, e.nomZone));
        store.marquerDirty(c);
        Sync.marquer(c);
        if (e.finTenue) {
            // 27/10 : fin de la tenue (tenue_min) : la zone redevient libre, personne ne l'a prise
            ClanService.diffuserChat(c, ClanService.prefixe(c).append(Component.translatableWithFallback("msg.zone_fin_tenue",
                    "Fin de la tenue : %s redevient libre. Recapturez-la au drapeau.", e.nomZone)));
            ClanService.diffuser(c, new Packets.NoticeS2C(Packets.NoticeS2C.Genre.INFO, List.of("notice.zone_fin_tenue", e.nomZone),
                    "zone_perdue", null));
            return;
        }
        ClanService.diffuserChat(c, "msg.zone_perdue", e.nomZone);
        ClanService.diffuser(c, new Packets.NoticeS2C(Packets.NoticeS2C.Genre.ZONE_PERDUE, List.of(e.nomZone), "zone_perdue", null));
    }

    /** Signal de ravitaillement lance : annonce a tout le serveur (ce qu'il rapporte suit au largage, {@link #ravitaillementLargue}). */
    @SubscribeEvent
    public static void onRavitaillement(TerritoireEvents.Ravitaillement e) {
        ClanStore store = ClanStore.get();
        Clan c = store == null ? null : store.get(e.clanId);
        if (c == null) return;
        annoncerATous(ClanService.prefixe(c).append(Component.translatable("msg.ravitaillement", e.nomZone, c.tag)),
                new Packets.NoticeS2C(Packets.NoticeS2C.Genre.RAVITAILLEMENT, List.of(e.nomZone, c.tag), "signal_fusee", c.banniere));
    }

    /**
     * La caisse d'un signal de ravitaillement est larguee (15/11, audit B4) : statistique du joueur, XP du clan, quete
     * « ravitaillements » et journal du clan. Avant, au signal : un redemarrage pendant le vol rendait le delai de la zone
     * (la caisse n'etait jamais larguee) en gardant tout ca, et le signal suivant le comptait une deuxieme fois.
     */
    public static void ravitaillementLargue(UUID clanId, String nomZone, UUID joueur) {
        ClanStore store = ClanStore.get();
        Clan c = store == null ? null : store.get(clanId);
        if (c == null) return;
        Membre m = c.membre(joueur);
        if (m != null) m.stats.ravitaillements++;
        ClanService.ajouterXp(c, SourceXp.RAVITAILLEMENT, ClansConfig.XP_RAVITAILLEMENT.get(), joueur);
        Quetes.progresser(c, QueteEtat.Type.RAVITAILLEMENTS, 1);
        c.ajouterEvenement(new Evenement(System.currentTimeMillis(), Evenement.Genre.RAVITAILLEMENT, nomZone));
        store.marquerDirty(c);
        Sync.marquer(c);
    }

    /** Chat + toast (+ son) a tous les joueurs du serveur. */
    private static void annoncerATous(Component chat, Packets.NoticeS2C notice) {
        MinecraftServer server = Sync.serveur();
        if (server == null) return;
        for (ServerPlayer p : server.getPlayerList().getPlayers()) p.sendSystemMessage(chat);
        ClansNet.toAll(notice);
    }

    /**
     * Chaque minute, pour un clan qui tient des zones : quete TENIR_ZONE_MIN, minutes tenues par zone, points de
     * territoire, revenu (ClansConfig.REVENU_HEURE herals par heure et par zone, verses a la banque a chaque heure-zone
     * complete) et XP (ClansConfig.XP_HEURE_VALEUR par heure et par point de valeur : une ville riche en loot rapporte
     * plus). Les restes sont gardes dans le clan : rien n'est perdu a un redemarrage.
     */
    @SubscribeEvent
    public static void onTenueMinute(TerritoireEvents.TenueMinute e) {
        ClanStore store = ClanStore.get();
        Clan c = store == null ? null : store.get(e.clanId);
        if (c == null || e.zonesTenues <= 0) return;
        Quetes.progresser(c, QueteEtat.Type.TENIR_ZONE_MIN, 1);
        for (String zoneId : e.zones) c.statZone(zoneId).minutes++;
        c.pointsTerritoire += e.valeurTenue;
        c.minutesZonesAPayer += e.zonesTenues;
        c.minutesValeurAConvertir += e.valeurTenue;
        store.marquerDirty(c);
        long heures = c.minutesZonesAPayer / 60;
        if (heures > 0) {
            c.minutesZonesAPayer -= heures * 60;
            long montant = heures * ClansConfig.REVENU_HEURE.get() * (100 + fr.heralisz.clans.model.Arbre.revenuPct(c.palier(fr.heralisz.clans.model.Arbre.Branche.REVENU))) / 100;
            if (montant > 0) ClansApi.crediterBanque(c.id, montant, "territoires");
        }
        long heuresValeur = c.minutesValeurAConvertir / 60;
        if (heuresValeur > 0) {
            c.minutesValeurAConvertir -= heuresValeur * 60;
            long xp = heuresValeur * ClansConfig.XP_HEURE_VALEUR.get();
            if (xp > 0) ClanService.ajouterXp(c, SourceXp.TENUE, xp, null);
        }
    }
}
