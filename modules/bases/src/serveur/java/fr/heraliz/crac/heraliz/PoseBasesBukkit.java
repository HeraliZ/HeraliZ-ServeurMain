package fr.heraliz.crac.heraliz;

import fr.heraliz.crac.Crac;
import fr.heraliz.crac.block.ClaimBlock;
import fr.heraliz.crac.block.ClaimBlockHaut;
import fr.heraliz.crac.block.EchelleBlock;
import fr.heraliz.crac.build.world.StructureBlock;
import fr.heraliz.crac.claim.ClaimManager;
import fr.heraliz.crac.item.C4Item;
import fr.heraliz.crac.item.ExplosiveChargeItem;
import fr.heraliz.crac.placable.PlacableSet;
import fr.heraliz.crac.registry.ModBlocks;
import java.lang.reflect.Method;
import java.lang.reflect.Proxy;
import java.util.UUID;
import javax.annotation.Nullable;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.item.BlockItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStartedEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod.EventBusSubscriber;
import net.minecraftforge.registries.ForgeRegistries;

/**
 * Objets de base posés malgré les régions de WorldGuard (25/11, retour du propriétaire : « dé-op, en survie, j'ai posé une
 * fondation, mais l'armoire se pose puis s'enlève tout de suite, avec des particules noires et grises, comme un bloc de
 * terre sur la carte ; aucun message »).
 * <p><b>Cause</b> : sur le serveur hybride (Mohist), poser un bloc passe aussi par les événements Bukkit
 * {@code PlayerInteractEvent} et {@code BlockPlaceEvent}. Les régions de WorldGuard de la carte refusent de CONSTRUIRE à
 * qui n'est pas op (fumée de WorldGuard, {@code use-particle-effects}) : l'armoire, les coffres et tous les objets de base
 * étaient refusés à tous les joueurs (les fondations passaient : CRac les pose lui-même, sans ces événements). Le staff,
 * op, ne le voyait pas.</p>
 * <p><b>Correction</b> : pour les objets de base seulement (armoire, objets posables en base de {@link PlacableSet}, cœur de
 * clan, échelle de raid), le refus de WorldGuard est levé en dernier (priorité HIGHEST) ; CRac les juge ensuite avec ses
 * propres règles (événements de Forge : armoire seulement dans un clan, hors des zones interdites, objets seulement dans la
 * base de son clan, sur une fondation...). Tout autre bloc (terre, blocs de Minecraft) reste refusé par WorldGuard. Le bloc
 * visé, lui, reste jugé par WorldGuard (un coffre protégé ne s'ouvre pas plus qu'avant), sauf un bloc d'une base.</p>
 * <p><b>23/12 (audit avant l'ouverture, joueurs non op)</b> : lancer un C4 ou une charge, poser une vitre ou des barreaux,
 * une deuxième échelle sur la première, une caisse sur une caisse : refusés eux aussi par la région, sans un mot ; les
 * portes, coffres, fours et armoires d'une base ne dépendent plus des drapeaux de la région (interact, use, chest-access) :
 * CRac les protège. Et une pose refusée par une règle de nos mods (nombre de coffres, une table par base...) n'est plus
 * rendue possible par ce correctif ({@link #refusDeNosMods}).</p>
 * <p><b>23/12, casser l'armoire</b> : passé le délai du marteau ({@code claimMoveMinutes}), un clan qui déménage n'a que la
 * casse pour retirer son armoire ; la région la refusait aussi ({@link #casse}).</p>
 * <p><b>23/12, message en anglais</b> (vu dans le vrai jeu, joueur sans droits) : WorldGuard écrit « Hey! Sorry, but you
 * can't place that block here. » et montre sa fumée dès qu'il refuse, donc avant que ce refus soit levé : à chaque armoire,
 * coffre, cœur ou C4 posé, le joueur lisait que c'était impossible. Ces cas lui sont dits d'avance ({@link #avantWorldGuard}).</p>
 * <p>Écouteurs Bukkit créés par réflexion (aucune dépendance de compilation), rattachés à un plugin déjà chargé, comme
 * {@code fr.heraliz.noyau.serveur.interactions.ClicObjetBukkit}. Sans Bukkit (solo) : rien.</p>
 */
@EventBusSubscriber(modid = "crac")
public final class PoseBasesBukkit {
    private static final String[] PORTEURS = {"WorldGuard", "LuckPerms", "AuthMe"};
    private static boolean fini;
    /** Refus levés notés au journal (les premiers seulement, pour vérifier que le correctif sert). */
    private static int notes;
    private static MinecraftServer serveur;
    private static Method getPlayer, getUniqueId, getAction, getHand, useItemInHand, setUseItemInHand, setUseInteractedBlock,
            useInteractedBlock, getClickedBlock;
    private static Method getBlockPlaced, getX, getY, getZ, setCancelled, setBuild, isCancelled, canBuild, getPlayerPose, getHandPose;
    /** Erreurs notées au journal (les premières seulement). */
    private static int erreurs;
    private static Object resultatDefaut, resultatRefus, resultatPermis;
    /** AuthMe (29/11) : l'API et sa méthode « connecté », null si AuthMe n'est pas là ; getPlayer(UUID) de Bukkit. */
    private static Object authMe;
    private static Method estConnecte, bukkitJoueur;
    private static boolean authMePresent;
    /**
     * 23/12 (audit) : la pose en cours arrivée DÉJÀ refusée aux plugins (événement de Forge annulé par une règle de nos mods :
     * {@code CoffresLimites}, tutoriel, carrières, ClashWar...) : elle n'est jamais levée. Avant, ce refus passait pour
     * celui de WorldGuard et tombait avec lui : plus de limite de coffres ni de table par base pour personne.
     */
    private static Object refusDeNosMods;
    /** 23/12 : {@code BlockBreakEvent} (l'armoire que son clan retire), et la casse arrivée déjà refusée par nos mods. */
    private static Method getPlayerCasse, getBlockCasse, isCancelledCasse, setCancelledCasse;
    private static Object casseDeNosMods;
    /** 23/12 : les événements propres à WorldGuard (son avis demandé avant sa décision), voir {@link #avantWorldGuard}. */
    private static Method origineWg, permettreWg, taireWg;
    private static Class<?> clicBlocWg, evtClic, evtPose, evtCasse;

    private PoseBasesBukkit() {
    }

    @SubscribeEvent
    public static void demarrage(ServerStartedEvent e) {
        brancher(e.getServer());
    }

    /** Plugins pas encore prêts au démarrage : nouvel essai à la première connexion. */
    @SubscribeEvent
    public static void connexion(PlayerEvent.PlayerLoggedInEvent e) {
        if (!fini && e.getEntity() instanceof ServerPlayer p) brancher(p.server);
    }

    private static synchronized void brancher(MinecraftServer srv) {
        if (fini) return;
        Class<?> bukkit;
        try {
            bukkit = Class.forName("org.bukkit.Bukkit", false, MinecraftServer.class.getClassLoader());
        } catch (ClassNotFoundException | LinkageError ex) {
            fini = true;   // pas de partie Bukkit : pas de WorldGuard
            return;
        }
        try {
            ClassLoader cl = bukkit.getClassLoader();
            Class<?> ecouteur = Class.forName("org.bukkit.event.Listener", false, cl);
            Class<?> executeur = Class.forName("org.bukkit.plugin.EventExecutor", false, cl);
            Class<?> priorite = Class.forName("org.bukkit.event.EventPriority", false, cl);
            Class<?> plugin = Class.forName("org.bukkit.plugin.Plugin", false, cl);
            Class<?> interaction = Class.forName("org.bukkit.event.player.PlayerInteractEvent", false, cl);
            Class<?> pose = Class.forName("org.bukkit.event.block.BlockPlaceEvent", false, cl);
            Class<?> resultat = Class.forName("org.bukkit.event.Event$Result", false, cl);
            Class<?> bloc = Class.forName("org.bukkit.block.Block", false, cl);
            Object pm = bukkit.getMethod("getPluginManager").invoke(null);
            Object proprio = porteur(pm);
            if (proprio == null) return;   // nouvel essai plus tard
            getUniqueId = Class.forName("org.bukkit.entity.Entity", false, cl).getMethod("getUniqueId");
            getPlayer = interaction.getMethod("getPlayer");
            getAction = interaction.getMethod("getAction");
            getHand = interaction.getMethod("getHand");
            useItemInHand = interaction.getMethod("useItemInHand");
            setUseItemInHand = interaction.getMethod("setUseItemInHand", resultat);
            setUseInteractedBlock = interaction.getMethod("setUseInteractedBlock", resultat);
            useInteractedBlock = interaction.getMethod("useInteractedBlock");
            getClickedBlock = interaction.getMethod("getClickedBlock");
            getBlockPlaced = pose.getMethod("getBlockPlaced");
            setCancelled = pose.getMethod("setCancelled", boolean.class);
            setBuild = pose.getMethod("setBuild", boolean.class);
            isCancelled = pose.getMethod("isCancelled");
            canBuild = pose.getMethod("canBuild");
            // 29/11 : la méthode du joueur propre à BlockPlaceEvent (celle de PlayerInteractEvent ne s'y applique pas :
            // « object is not an instance of declaring class », la pose n'était jamais levée)
            getPlayerPose = pose.getMethod("getPlayer");
            getHandPose = pose.getMethod("getHand");
            getX = bloc.getMethod("getX");
            getY = bloc.getMethod("getY");
            getZ = bloc.getMethod("getZ");
            @SuppressWarnings({"unchecked", "rawtypes"})
            Object defaut = Enum.valueOf((Class) resultat, "DEFAULT");
            @SuppressWarnings({"unchecked", "rawtypes"})
            Object refus = Enum.valueOf((Class) resultat, "DENY");
            @SuppressWarnings({"unchecked", "rawtypes"})
            Object permis = Enum.valueOf((Class) resultat, "ALLOW");
            resultatDefaut = defaut;
            resultatRefus = refus;
            resultatPermis = permis;
            serveur = srv;
            Object e = Proxy.newProxyInstance(cl, new Class<?>[]{ecouteur}, (px, m, a) -> objet(px, m, a));
            Object exec = Proxy.newProxyInstance(cl, new Class<?>[]{executeur}, (px, m, a) -> {
                if (m.getName().equals("execute") && a != null && a.length == 2) {
                    if (pose.isInstance(a[1])) pose(a[1]);
                    else if (interaction.isInstance(a[1])) interaction(a[1]);
                    return null;
                }
                return objet(px, m, a);
            });
            Object avant = Proxy.newProxyInstance(cl, new Class<?>[]{executeur}, (px, m, a) -> {
                if (m.getName().equals("execute") && a != null && a.length == 2) {
                    if (pose.isInstance(a[1])) avantPlugins(a[1]);
                    return null;
                }
                return objet(px, m, a);
            });
            Method enregistrer = pm.getClass().getMethod("registerEvent", Class.class, ecouteur, priorite, executeur, plugin, boolean.class);
            @SuppressWarnings({"unchecked", "rawtypes"})
            Object haute = Enum.valueOf((Class) priorite, "HIGHEST");
            @SuppressWarnings({"unchecked", "rawtypes"})
            Object basse = Enum.valueOf((Class) priorite, "LOWEST");
            // ignoreCancelled = false : c'est justement l'événement refusé par WorldGuard qu'on veut voir
            enregistrer.invoke(pm, interaction, e, haute, exec, proprio, false);
            enregistrer.invoke(pm, pose, e, haute, exec, proprio, false);
            // avant les plugins : la pose est-elle déjà refusée par nos mods ?
            enregistrer.invoke(pm, pose, e, basse, avant, proprio, false);
            brancherAuthMe(bukkit, pm);
            brancherCasse(cl, pm, enregistrer, executeur, e, proprio, haute, basse);
            evtClic = interaction;
            evtPose = pose;
            brancherWorldGuard(cl, pm, enregistrer, executeur, e, proprio, basse);
            fini = true;
            Crac.LOGGER.info("[CRac] objets de base : poses jugées par CRac, pas par les régions de WorldGuard (armoire, objets de base, C4, portes et coffres des bases)");
        } catch (Throwable ex) {
            fini = true;
            Crac.LOGGER.warn("[CRac] objets de base : correctif WorldGuard impossible à brancher ({})", ex.toString());
        }
    }

    /**
     * AuthMe (29/11, audit des bugs) : lever le refus d'une région levait aussi celui d'AuthMe pour un joueur pas encore
     * connecté (/login) : avec un pseudo pris, sans mot de passe, on posait des objets de base avec l'inventaire du compte.
     * Rien n'est levé, ni l'armoire posée par {@link PoseArmoire}, tant qu'AuthMe ne dit pas « connecté ». AuthMe présent
     * mais illisible : rien n'est levé (prudence).
     */
    private static void brancherAuthMe(Class<?> bukkit, Object pm) {
        try {
            bukkitJoueur = bukkit.getMethod("getPlayer", UUID.class);
            Object plugin = pm.getClass().getMethod("getPlugin", String.class).invoke(pm, "AuthMe");
            if (plugin == null) return;
            authMePresent = true;
            Class<?> api = Class.forName("fr.xephi.authme.api.v3.AuthMeApi", true, plugin.getClass().getClassLoader());
            Object instance = api.getMethod("getInstance").invoke(null);
            for (Method m : api.getMethods()) {
                if (m.getName().equals("isAuthenticated") && m.getParameterCount() == 1) {
                    authMe = instance;
                    estConnecte = m;
                }
            }
        } catch (Throwable ex) {
            Crac.LOGGER.warn("[CRac] objets de base : AuthMe illisible, aucun refus levé ({})", ex.toString());
        }
    }

    /** Le joueur Bukkit {@code bp} s'est connecté à AuthMe (vrai sans AuthMe). */
    private static boolean authentifie(Object bp) {
        if (!authMePresent) return true;
        if (estConnecte == null || bp == null) return false;
        try {
            return Boolean.TRUE.equals(estConnecte.invoke(authMe, bp));
        } catch (Throwable ex) {
            erreur("AuthMe", ex);
            return false;
        }
    }

    /** Pour {@link PoseArmoire} : le joueur s'est connecté à AuthMe (vrai sans Bukkit ni AuthMe). */
    static boolean authentifie(ServerPlayer sp) {
        if (!fini) brancher(sp.server);
        if (!authMePresent) return true;
        try {
            return bukkitJoueur != null && authentifie(bukkitJoueur.invoke(null, sp.getUUID()));
        } catch (Throwable ex) {
            erreur("AuthMe", ex);
            return false;
        }
    }

    /** Objet de base : l'armoire, un objet posable en base, le cœur de clan, l'échelle de raid. */
    static boolean objetDeBase(ServerLevel sl, Block b) {
        return b instanceof ClaimBlock || b == ModBlocks.CLAIM_BLOCK.get() || b instanceof fr.heraliz.crac.block.CoeurClanBlock
                || b instanceof fr.heraliz.crac.block.EchelleBlock || PlacableSet.contains(sl, b);
    }

    /**
     * Bloc d'une base, que CRac protège lui-même : pièce de construction, échelle de raid, armoire ou objet posé dans la zone
     * d'une base (jamais un coffre, une porte de la carte...).
     */
    private static boolean blocDeBase(ServerLevel sl, BlockPos pos, Block b) {
        if (fr.heraliz.crac.terrains.TerrainsAcces.terrain(sl, pos) != null) {
            return true;   // terrain de clan (01/01) : portes, portails et meubles, jugés par ProtectionTerrains
        }
        return b instanceof StructureBlock || b instanceof EchelleBlock
                || (b instanceof ClaimBlockHaut || objetDeBase(sl, b)) && ClaimManager.getAt(sl, pos) != null;
    }

    /**
     * HIGHEST : clic droit refusé par une région alors que c'est à CRac de juger (événements de Forge, règles des bases).
     * <ul>
     * <li>Objet de CRac en main (armoire, coffre, échelle, vitre, clous...) sur un bloc d'une base ({@link #blocDeBase}) : le
     * clic passe. 25/11, 2e essai : lever seulement le refus de l'objet ne suffisait pas : tant que le bloc VISÉ est refusé
     * (useInteractedBlock DENY), le serveur ne pose rien, quel que soit l'objet.</li>
     * <li>C4 ou charge en main (23/12) : le lancer passe, quel que soit le bloc visé. Le jeu refuse le lancer qui suit un clic
     * dont l'objet est refusé : sans être op, aucun explosif ne partait dès qu'un bloc était à moins de 4,5 blocs. Pareil pour
     * la vitre et les barreaux : visés par l'ouverture, le bloc touché derrière est souvent le sol de la carte.</li>
     * <li>Autre objet ou main vide sur un bloc d'une base (23/12) : la porte, le coffre, le four, l'armoire répondent, sauf
     * si la région refuse l'objet tenu lui-même.</li>
     * </ul>
     */
    private static void interaction(Object ev) {
        try {
            if (!clicDroitBloc(ev)) return;
            boolean refusObjet = useItemInHand.invoke(ev) == resultatRefus;
            boolean refusBloc = useInteractedBlock.invoke(ev) == resultatRefus;
            if (!refusObjet && !refusBloc) return;
            Clic c = clic(ev);
            if (c == null) return;
            boolean leve = false;
            if (refusBloc && c.base && (c.deCrac || !refusObjet)) {
                setUseInteractedBlock.invoke(ev, resultatDefaut);
                leve = true;
            }
            if (refusObjet && (c.sansBloc || c.base && c.deCrac)) {
                setUseItemInHand.invoke(ev, resultatPermis);
                leve = true;
            }
            if (leve) {
                noter("clic", ForgeRegistries.ITEMS.getKey(c.tenu) + " sur " + ForgeRegistries.BLOCKS.getKey(c.vise));
            } else if (c.aPoser instanceof ClaimBlock) {
                // visé ailleurs que sur une base : la région refusait sans un mot, on ne savait pas où poser l'armoire
                c.sp.displayClientMessage(Txt.red("crac.claim.on_floor"), true);
            } else if (c.aPoser != null && PlacableSet.contains(c.sp.serverLevel(), c.aPoser)) {
                c.sp.displayClientMessage(Txt.red(fr.heraliz.crac.placable.PlacableSupport.BASE_SEULEMENT), true);
            }
        } catch (Throwable ex) {
            erreur("clic", ex);
        }
    }

    /**
     * Un clic droit sur un bloc, lu une fois : {@code aPoser} = l'objet de base tenu (sinon null) ; {@code sansBloc} = objet qui
     * ne fait jamais rien au bloc visé (C4, charge, vitre, barreaux).
     */
    private record Clic(ServerPlayer sp, Item tenu, Block vise, @Nullable Block aPoser, boolean sansBloc, boolean deCrac, boolean base) {
    }

    private static boolean clicDroitBloc(Object ev) throws ReflectiveOperationException {
        return getAction.invoke(ev) instanceof Enum<?> action && "RIGHT_CLICK_BLOCK".equals(action.name());
    }

    /** Null : joueur pas encore connecté à AuthMe, spectateur, ou bloc inconnu (rien n'est levé). */
    @Nullable
    private static Clic clic(Object ev) throws ReflectiveOperationException {
        Object bp = getPlayer.invoke(ev);
        if (!authentifie(bp)) return null;
        ServerPlayer sp = joueur(bp);
        Object bloc = getClickedBlock.invoke(ev);
        if (sp == null || sp.isSpectator() || bloc == null) return null;
        InteractionHand main = getHand.invoke(ev) instanceof Enum<?> h && "OFF_HAND".equals(h.name())
                ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND;
        Item tenu = sp.getItemInHand(main).getItem();
        ServerLevel sl = sp.serverLevel();
        BlockPos pos = new BlockPos((int) getX.invoke(bloc), (int) getY.invoke(bloc), (int) getZ.invoke(bloc));
        Block vise = sl.getBlockState(pos).getBlock();
        ResourceLocation id = ForgeRegistries.ITEMS.getKey(tenu);
        Block aPoser = tenu instanceof BlockItem bi && objetDeBase(sl, bi.getBlock()) ? bi.getBlock() : null;
        boolean sansBloc = tenu instanceof C4Item || tenu instanceof ExplosiveChargeItem || tenu instanceof fr.heraliz.crac.item.GlassWindowItem;
        boolean deCrac = aPoser != null || id != null && "crac".equals(id.getNamespace());
        return new Clic(sp, tenu, vise, aPoser, sansBloc, deCrac, blocDeBase(sl, pos, vise));
    }

    /** LOWEST (23/12) : avant tous les plugins : une pose déjà refusée vient de nos mods, {@link #pose} ne la lèvera pas. */
    private static void avantPlugins(Object ev) {
        try {
            boolean refusee = Boolean.TRUE.equals(isCancelled.invoke(ev)) || !Boolean.TRUE.equals(canBuild.invoke(ev));
            refusDeNosMods = refusee ? ev : null;
        } catch (Throwable ex) {
            refusDeNosMods = ev;   // illisible : rien n'est levé (prudence)
            erreur("pose (avant)", ex);
        }
    }

    /**
     * HIGHEST : pose d'un objet de base refusée par une région (annulée, ou « construction interdite ») : levée, CRac la juge
     * ensuite (événements de Forge). L'objet est reconnu par l'objet tenu en main, sinon par le bloc posé.
     * 27/11 (3e essai, journal du 27/11 : « clic » levé 10 fois, « pose » jamais) : pendant cet événement, Mohist (comme
     * CraftBukkit) n'a pas encore écrit le bloc dans le monde (états capturés, écrits seulement si l'événement passe) : le
     * bloc lu à cet endroit était de l'air, la pose restait refusée. Le bloc posé se lit maintenant sur l'objet tenu dans
     * la main de l'événement (le bloc du monde reste lu en premier, si un jour il y est déjà).
     */
    private static void pose(Object ev) {
        if (ev == refusDeNosMods) {
            refusDeNosMods = null;
            return;
        }
        try {
            boolean annulee = Boolean.TRUE.equals(isCancelled.invoke(ev));
            boolean permise = Boolean.TRUE.equals(canBuild.invoke(ev));
            if (!annulee && permise) return;
            Block bloc = objetPose(ev);
            if (bloc == null) return;
            setCancelled.invoke(ev, false);
            setBuild.invoke(ev, true);
            noter("pose", ForgeRegistries.BLOCKS.getKey(bloc));
        } catch (Throwable ex) {
            erreur("pose", ex);
        }
    }

    /** L'objet de base posé par cet événement, null si ce n'en est pas un (ou joueur pas connecté à AuthMe, spectateur). */
    @Nullable
    private static Block objetPose(Object ev) throws ReflectiveOperationException {
        Object bp = getPlayerPose.invoke(ev);
        if (!authentifie(bp)) return null;
        ServerPlayer sp = joueur(bp);
        if (sp == null || sp.isSpectator()) return null;
        ServerLevel sl = sp.serverLevel();
        InteractionHand main = getHandPose.invoke(ev) instanceof Enum<?> h && "OFF_HAND".equals(h.name())
                ? InteractionHand.OFF_HAND : InteractionHand.MAIN_HAND;
        if (sp.getItemInHand(main).getItem() instanceof BlockItem bi && objetDeBase(sl, bi.getBlock())) return bi.getBlock();
        Object b = getBlockPlaced.invoke(ev);
        Block pose = sl.getBlockState(new BlockPos((int) getX.invoke(b), (int) getY.invoke(b), (int) getZ.invoke(b))).getBlock();
        return objetDeBase(sl, pose) ? pose : null;
    }

    /**
     * 23/12 : écouteurs sur les événements propres à WorldGuard. À part : une erreur ici laisse le reste marcher (les refus
     * restent levés après coup, avec le message en trop).
     */
    private static void brancherWorldGuard(ClassLoader cl, Object pm, Method enregistrer, Class<?> executeur, Object ecouteur,
            Object proprio, Object basse) {
        try {
            Object wg = pm.getClass().getMethod("getPlugin", String.class).invoke(pm, "WorldGuard");
            if (wg == null) return;
            ClassLoader cw = wg.getClass().getClassLoader();
            String paquet = "com.sk89q.worldguard.bukkit.event.";
            Class<?> evt = Class.forName(paquet + "DelegateEvent", false, cw);
            origineWg = evt.getMethod("getOriginalEvent");
            permettreWg = evt.getMethod("setAllowed", boolean.class);
            taireWg = evt.getMethod("setSilent", boolean.class);
            clicBlocWg = Class.forName(paquet + "block.UseBlockEvent", false, cw);
            Object avant = Proxy.newProxyInstance(cl, new Class<?>[]{executeur}, (px, m, a) -> {
                if (m.getName().equals("execute") && a != null && a.length == 2) {
                    if (evt.isInstance(a[1])) avantWorldGuard(a[1]);
                    return null;
                }
                return objet(px, m, a);
            });
            for (String nom : new String[]{"block.UseBlockEvent", "block.PlaceBlockEvent", "block.BreakBlockEvent", "inventory.UseItemEvent"}) {
                enregistrer.invoke(pm, Class.forName(paquet + nom, true, cw), ecouteur, basse, avant, proprio, true);
            }
        } catch (Throwable ex) {
            Crac.LOGGER.warn("[CRac] objets de base : message de WorldGuard impossible à taire ({})", ex.toString());
        }
    }

    /**
     * LOWEST, juste avant que WorldGuard décide (23/12). Il interroge chaque clic, pose ou casse par un événement à lui :
     * <ul>
     * <li>ce que CRac juge de toute façon (objet de CRac sur un bloc d'une base, pose d'un objet de base, armoire cassée) est
     * permis d'avance : ni refus, ni message, ni fumée, comme pour un op ;</li>
     * <li>ce dont le refus n'est levé qu'en partie ensuite (C4 ou barreaux vers un bloc de la carte, porte ou coffre d'une base
     * avec un autre objet en main), ou que CRac explique lui-même en français (armoire ou coffre visé hors d'une base) reste
     * refusé ici, mais sans message ; {@link #interaction} juge comme avant.</li>
     * </ul>
     * Mêmes conditions que {@link #interaction}, {@link #pose} et {@link #casse}, qui restent en place derrière.
     */
    private static void avantWorldGuard(Object d) {
        try {
            Object ev = origineWg.invoke(d);
            if (evtPose.isInstance(ev)) {
                if (objetPose(ev) != null) permettreWg.invoke(d, true);
            } else if (evtClic.isInstance(ev)) {
                if (!clicDroitBloc(ev)) return;
                Clic c = clic(ev);
                if (c == null) return;
                if (c.base && c.deCrac) permettreWg.invoke(d, true);
                else if (c.sansBloc || c.aPoser != null || c.base && clicBlocWg.isInstance(d)) taireWg.invoke(d, true);
            } else if (evtCasse != null && evtCasse.isInstance(ev)) {
                if (armoireCassee(ev)) permettreWg.invoke(d, true);
            }
        } catch (Throwable ex) {
            erreur("avant WorldGuard", ex);
        }
    }

    /** 23/12 : écouteurs de la casse d'un bloc. Séparés des poses : une erreur ici ne les débranche pas. */
    private static void brancherCasse(ClassLoader cl, Object pm, Method enregistrer, Class<?> executeur, Object ecouteur,
            Object proprio, Object haute, Object basse) {
        try {
            Class<?> casse = Class.forName("org.bukkit.event.block.BlockBreakEvent", false, cl);
            getPlayerCasse = casse.getMethod("getPlayer");
            getBlockCasse = casse.getMethod("getBlock");
            isCancelledCasse = casse.getMethod("isCancelled");
            setCancelledCasse = casse.getMethod("setCancelled", boolean.class);
            Object avant = Proxy.newProxyInstance(cl, new Class<?>[]{executeur}, (px, m, a) -> {
                if (m.getName().equals("execute") && a != null && a.length == 2) {
                    if (casse.isInstance(a[1])) casseDeNosMods = Boolean.TRUE.equals(isCancelledCasse.invoke(a[1])) ? a[1] : null;
                    return null;
                }
                return objet(px, m, a);
            });
            Object apres = Proxy.newProxyInstance(cl, new Class<?>[]{executeur}, (px, m, a) -> {
                if (m.getName().equals("execute") && a != null && a.length == 2) {
                    if (casse.isInstance(a[1])) casse(a[1]);
                    return null;
                }
                return objet(px, m, a);
            });
            enregistrer.invoke(pm, casse, ecouteur, basse, avant, proprio, false);
            enregistrer.invoke(pm, casse, ecouteur, haute, apres, proprio, false);
            evtCasse = casse;
        } catch (Throwable ex) {
            Crac.LOGGER.warn("[CRac] armoire cassée : correctif WorldGuard impossible à brancher ({})", ex.toString());
        }
    }

    /**
     * HIGHEST (23/12) : armoire cassée, refusée par une région : levée ; {@code ClaimBlockHandler.onBreak} juge ensuite (son
     * clan seulement, jamais pendant un raid). Tout autre bloc reste refusé. Avant : passé les 15 minutes du marteau, un clan
     * ne pouvait plus jamais retirer son armoire (refus muet), donc plus déménager : une seule armoire par clan.
     */
    private static void casse(Object ev) {
        if (ev == casseDeNosMods) {
            casseDeNosMods = null;
            return;
        }
        try {
            if (!Boolean.TRUE.equals(isCancelledCasse.invoke(ev)) || !armoireCassee(ev)) return;
            setCancelledCasse.invoke(ev, false);
            noter("casse", ForgeRegistries.BLOCKS.getKey(ModBlocks.CLAIM_BLOCK.get()));
        } catch (Throwable ex) {
            erreur("casse", ex);
        }
    }

    /** Le bloc cassé est une armoire (joueur connecté à AuthMe, pas spectateur). */
    private static boolean armoireCassee(Object ev) throws ReflectiveOperationException {
        Object bp = getPlayerCasse.invoke(ev);
        if (!authentifie(bp)) return false;
        ServerPlayer sp = joueur(bp);
        if (sp == null || sp.isSpectator()) return false;
        Object b = getBlockCasse.invoke(ev);
        BlockPos pos = new BlockPos((int) getX.invoke(b), (int) getY.invoke(b), (int) getZ.invoke(b));
        return sp.serverLevel().getBlockState(pos).getBlock() == ModBlocks.CLAIM_BLOCK.get();
    }

    private static void erreur(String quoi, Throwable ex) {
        if (erreurs < 10) {
            erreurs++;
            Crac.LOGGER.warn("[CRac] objets de base : {} Bukkit illisible ({})", quoi, ex.toString());
        }
    }

    private static void noter(String quoi, Object objet) {
        if (notes < 20) {
            notes++;
            Crac.LOGGER.info("[CRac] objets de base : refus de WorldGuard levé ({}, {})", quoi, objet);
        }
    }

    @Nullable
    private static ServerPlayer joueur(Object bp) throws ReflectiveOperationException {
        if (bp == null || serveur == null || !(getUniqueId.invoke(bp) instanceof UUID u)) return null;
        return serveur.getPlayerList().getPlayer(u);
    }

    @Nullable
    private static Object porteur(Object pm) throws ReflectiveOperationException {
        Method getPlugin = pm.getClass().getMethod("getPlugin", String.class);
        for (String nom : PORTEURS) {
            Object p = getPlugin.invoke(pm, nom);
            if (p != null && Boolean.TRUE.equals(p.getClass().getMethod("isEnabled").invoke(p))) return p;
        }
        return null;
    }

    private static Object objet(Object px, Method m, Object[] a) {
        return switch (m.getName()) {
            case "hashCode" -> System.identityHashCode(px);
            case "equals" -> a != null && a.length == 1 && px == a[0];
            case "toString" -> "HeraliZ CRac (objets de base et régions de WorldGuard)";
            default -> null;
        };
    }
}
