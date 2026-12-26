package fr.heralisz.utils.spawn;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.mojang.brigadier.CommandDispatcher;
import com.mojang.brigadier.arguments.IntegerArgumentType;
import com.mojang.brigadier.arguments.StringArgumentType;
import com.mojang.brigadier.context.CommandContext;
import com.mojang.brigadier.exceptions.CommandSyntaxException;
import fr.heralisz.utils.HeraliszUtils;
import fr.heralisz.utils.api.SpawnApi;
import fr.heralisz.utils.cine.CineReseauServeur;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.HashSet;
import java.util.Iterator;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.commands.SharedSuggestionProvider;
import net.minecraft.commands.arguments.EntityArgument;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.DustParticleOptions;
import net.minecraft.core.particles.ParticleOptions;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.core.registries.Registries;
import net.minecraft.network.chat.Component;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundBundlePacket;
import net.minecraft.network.protocol.game.ClientboundInitializeBorderPacket;
import net.minecraft.network.protocol.game.ClientboundLevelParticlesPacket;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.tags.TagKey;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.border.WorldBorder;
import net.minecraft.world.level.dimension.DimensionType;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.storage.LevelResource;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.event.entity.living.LivingAttackEvent;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.fml.loading.FMLPaths;
import net.minecraftforge.registries.ForgeRegistries;
import org.joml.Vector3f;

/**
 * Borne de départ et monde du spawn, côté serveur.
 * <ul>
 * <li>Départ : clic sur la borne (au spawn), délai réglable (le joueur doit rester là : s'il s'éloigne, est blessé ou
 * change de monde, c'est annulé) pendant lequel un point d'arrivée sûr est cherché : un point tiré à la fois, contrôlé
 * une fois son tronçon chargé par Minecraft en tâche de fond (01/11 ; avant, ce tronçon était lu sur le disque par le fil
 * du serveur, un par tick : une saccade à chaque essai) ; pas prêt en 2 s : abandonné, un autre est tiré (21/11) ; puis
 * vraie téléportation (teleportTo : suivie par Spartan), fondu au noir et protection de quelques secondes à l'arrivée.</li>
 * <li>Points d'arrivée : points exacts et zones (disques) posés par le staff (/depart point, /depart zone), tirés au
 * hasard ; dans une zone (ou dans toute la bordure de la carte si rien n'est posé), un sol de la liste « sols » avec le
 * ciel au-dessus (jamais un toit, l'eau, l'intérieur d'un bâtiment ni sous un arbre), hors des zones dangereuses de
 * HeraliZ Décors et à « distance_villes » au moins du bord de chaque ville (territoires des clans).
 * Partout : place libre, aucun autre joueur à moins de « distance_joueurs », dans la bordure, et seulement dans une
 * partie de la carte déjà construite (fichier de régions présent : jamais de terrain généré). 18/11 : jamais à moins de
 * « distance_bases » d'une base de clan (claims de CRac, points posés à la main compris) ni, hors points posés à la main,
 * à moins de « distance_loot » d'un conteneur de loot (HeraliZ Loot).</li>
 * <li>Monde du spawn : pas de monstres, pas de combat entre joueurs (réglables), sa propre bordure centrée sur le
 * réveil, envoyée aux joueurs qui y entrent (le jeu leur enverrait celle de la carte).</li>
 * <li>{@link SpawnApi#allerAuSpawn} branché sur le point de réveil de la cinématique (CineReseauServeur).</li>
 * </ul>
 * Fil serveur seulement.
 */
public final class DepartServeur {
    private DepartServeur() {}

    /** Un départ en cours. */
    private static final class EnCours {
        final ResourceKey<Level> monde;
        /** Point de référence : déplacé avec le joueur quand c'est un autre joueur qui le pousse (2.22.0). */
        Vec3 depart;
        /** Position au tick d'avant. */
        Vec3 avant;
        final int debut, fin;
        int essais;
        Arrivee trouvee;
        /** Première place sûre mais en pente (26/12) : prise si rien de plus plat n'est trouvé à la fin du compte à rebours, ou au dernier essai. */
        Arrivee secours;
        /** Points contrôlés pour ce départ. */
        int controles;
        /** Point tiré dont le tronçon se charge en tâche de fond, et le tick où il est abandonné s'il n'est toujours pas
         *  prêt (21/11 ; dernier recours : contrôlé quand même, voir ATTENTE_TIRAGE). */
        Tirage tirage;
        int tirageLimite;
        /** Tick où le point d'arrivée a été trouvé (attente de ses tronçons comptée à partir de là ou de la fin). */
        int trouveeA;
        /**
         * Départ imposé par le staff ({@code /depart joueur}, 21/11) : ni un pas ni une blessure ne l'annulent (le joueur ne
         * l'a pas demandé, il peut bouger) ; la mort et un changement de monde, si.
         */
        final boolean force;
        /** Le dernier recours de {@link #RECHERCHE_MAX} a déjà servi (une seule fois par départ, 21/11). */
        boolean recours;

        EnCours(ResourceKey<Level> monde, Vec3 depart, int debut, int fin, int essais, boolean force) {
            this.monde = monde;
            this.depart = depart;
            this.avant = depart;
            this.debut = debut;
            this.fin = fin;
            this.essais = essais;
            this.force = force;
        }
    }

    /** Point d'arrivée retenu : pieds du joueur et regard. */
    public record Arrivee(double x, double y, double z, float lacet, String origine) {}

    /**
     * Point tiré, pas encore contrôlé (01/11) : un point exact posé par le staff ({@code point}, avec sa hauteur et son
     * regard) ou une colonne d'une zone ou de la carte ; (cx, cz) : son tronçon.
     */
    private record Tirage(boolean point, double x, double y, double z, float lacet, String origine, int cx, int cz) {}

    /**
     * Au plus tant de ticks d'attente du tronçon d'un point tiré. 21/11 (validation de l'audit, choix du propriétaire) :
     * passé ce délai, le point est abandonné et un autre est tiré (avant : contrôlé quand même, et le fil du serveur lisait
     * alors ce tronçon lui-même, de 50 à 300 ms de gel, justement quand le serveur était déjà très chargé). Dernier recours
     * ({@link #RECHERCHE_MAX}, dernier essai) : contrôlé comme avant, pour que le joueur parte toujours.
     */
    private static final int ATTENTE_TIRAGE = 40;
    /**
     * Dernier recours (ticks) : tant de temps après la fin du compte à rebours sans point d'arrivée, le prochain point tiré
     * est contrôlé même si son tronçon n'est pas encore prêt (comme avant le 21/11), une seule fois par départ ; le dernier
     * essai aussi : au plus deux tronçons lus par le fil du serveur pour un départ (avant : un par essai, 60 au plus).
     */
    private static final int RECHERCHE_MAX = 15 * 20;
    /**
     * Points contrôlés au plus par tick, tous départs confondus (21/11 : {@code /depart joueur} de tout un groupe), dont un
     * seul en dernier recours (tronçon lu par le fil du serveur).
     */
    private static final int CONTROLES_PAR_TICK = 8;
    /** Points abandonnés faute de tronçon prêt, et contrôlés en dernier recours, depuis le démarrage ({@code /depart info}). */
    private static int abandons, derniersRecours;
    /**
     * Après le compte à rebours, au plus tant de ticks d'attente des tronçons d'arrivée (3 s, comme {@code Prechargement}) ;
     * le joueur reste surveillé pendant ce temps (02/11, audit mods-2 §15).
     */
    private static final int ATTENTE_ARRIVEE = 60;

    private static final Map<UUID, EnCours> EN_COURS = new HashMap<>();
    private static final Map<UUID, Integer> DERNIER = new HashMap<>();
    private static final Map<UUID, Integer> PROTEGES = new HashMap<>();

    public static void init() {
        MinecraftForge.EVENT_BUS.addListener(DepartServeur::tick);
        MinecraftForge.EVENT_BUS.addListener(DepartServeur::commandes);
        MinecraftForge.EVENT_BUS.addListener(DepartServeur::deconnexion);
        MinecraftForge.EVENT_BUS.addListener(DepartServeur::blesse);
        MinecraftForge.EVENT_BUS.addListener((net.minecraftforge.event.server.ServerStoppedEvent e) -> {
            REGIONS.clear();
            DERNIER.clear();
        });
        MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGH, DepartServeur::attaque);
        MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGH, DepartServeur::arrivee);
        MinecraftForge.EVENT_BUS.addListener(DepartServeur::changementMonde);
        MinecraftForge.EVENT_BUS.addListener(DepartServeur::connexion);
        MinecraftForge.EVENT_BUS.addListener(DepartServeur::reapparition);
        SpawnApi.brancher(CineReseauServeur::auSpawn);
        ProtectionSpawn.init();                                     // aucun dégât, aucune créature, explosions sans effet
    }

    // ---------------------------------------------------------------------------------------------- outils
    private static Component t(String cle, String francais, Object... args) {
        return Component.translatableWithFallback("heralisz_utils.depart." + cle, francais, args);
    }

    private static String pos(double x, double y, double z) {
        return String.format(Locale.ROOT, "%.0f %.0f %.0f", x, y, z);
    }

    /** Le monde de la carte (réglage « monde »), ou null s'il n'existe pas sur ce serveur. */
    public static ServerLevel carte(MinecraftServer server) {
        ResourceLocation id = ResourceLocation.tryParse(DepartConfig.lire(DepartConfig.MONDE));
        return id == null ? null : server.getLevel(ResourceKey.create(Registries.DIMENSION, id));
    }

    /**
     * Le fichier de régions qui contient (x, z) existe-t-il dans ce monde ? Avant de charger un tronçon : jamais de
     * terrain généré (carte construite à la main, monde du spawn déposé tel quel). 01/11 : une région présente est gardée
     * en mémoire (un fichier de régions ne disparaît pas en jeu) : plus de coup d'œil au disque pour elle par le fil du
     * serveur ; une région absente est revue à chaque fois, comme avant.
     */
    public static boolean regionPresente(ServerLevel l, int x, int z) {
        long cle = net.minecraft.world.level.ChunkPos.asLong(x >> 9, z >> 9);
        it.unimi.dsi.fastutil.longs.LongOpenHashSet connues = REGIONS.computeIfAbsent(l.dimension(),
                k -> new it.unimi.dsi.fastutil.longs.LongOpenHashSet());
        if (connues.contains(cle)) {
            return true;
        }
        Path dossier = DimensionType.getStorageFolder(l.dimension(), l.getServer().getWorldPath(LevelResource.ROOT));
        boolean la = Files.isRegularFile(dossier.resolve("region").resolve("r." + (x >> 9) + "." + (z >> 9) + ".mca"));
        if (la) {
            connues.add(cle);
        }
        return la;
    }

    /** Régions vues présentes, par monde (fil serveur). */
    private static final Map<ResourceKey<Level>, it.unimi.dsi.fastutil.longs.LongOpenHashSet> REGIONS = new HashMap<>();

    // ---------------------------------------------------------------------------------------------- départ
    /** Clic sur la borne (BorneDepartServeur). */
    public static void demander(ServerPlayer sp, BlockPos borne) {
        MinecraftServer server = sp.server;
        ServerLevel ici = sp.serverLevel();
        if (DepartConfig.lire(DepartConfig.SEULEMENT_AU_SPAWN) && !SpawnApi.estAuSpawn(ici)) {
            sp.displayClientMessage(t("seulement_spawn", "Cette borne ne fonctionne qu'au spawn."), true);
            return;
        }
        if (EN_COURS.containsKey(sp.getUUID())) {
            sp.displayClientMessage(t("deja", "Départ déjà en cours : ne bouge pas."), true);
            return;
        }
        int maintenant = server.getTickCount();
        Integer dernier = DERNIER.get(sp.getUUID());
        int attente = DepartConfig.lire(DepartConfig.ATTENTE) * 20;
        if (dernier != null && maintenant - dernier < attente && !sp.hasPermissions(2)) {
            sp.displayClientMessage(t("attente", "Attends encore %s s avant un nouveau départ.",
                    String.valueOf((attente - (maintenant - dernier) + 19) / 20)), true);
            return;
        }
        ServerLevel carte = carte(server);
        if (carte == null) {
            sp.displayClientMessage(t("pas_de_carte", "La carte (%s) n'existe pas sur ce serveur : préviens le staff.",
                    DepartConfig.lire(DepartConfig.MONDE)), false);
            return;
        }
        DERNIER.put(sp.getUUID(), maintenant);
        int delai = DepartConfig.lire(DepartConfig.DELAI) * 20;
        int essais = DepartConfig.lire(DepartConfig.ESSAIS);
        ici.playSound(null, borne, SoundEvents.BEACON_ACTIVATE, SoundSource.BLOCKS, 0.7f, 1.2f);
        // 21/11 : sans délai réglé, même recherche que pendant un délai (un point tiré à la fois, tronçon lu en tâche de
        // fond) ; avant, jusqu'à « essais » tronçons lus d'un coup par le fil du serveur
        EN_COURS.put(sp.getUUID(), new EnCours(ici.dimension(), sp.position(), maintenant, maintenant + Math.max(0, delai), essais, false));
        if (delai > 0) {
            sp.displayClientMessage(t("compte", "Départ dans %s s : ne bouge pas.", String.valueOf(delai / 20)), true);
        }
    }

    private static void tick(TickEvent.ServerTickEvent e) {
        if (e.phase != TickEvent.Phase.END || e.getServer() == null) {
            return;
        }
        MinecraftServer server = e.getServer();
        int maintenant = server.getTickCount();
        if (maintenant % 20 == 0) {
            bordure(server, false);
            PROTEGES.values().removeIf(fin -> fin < maintenant);
        }
        if (EN_COURS.isEmpty()) {
            return;
        }
        double bouger = DepartConfig.lire(DepartConfig.BOUGER);
        ServerLevel carte = carte(server);
        List<Runnable> apres = new ArrayList<>();                 // téléportations après le parcours de la liste
        int controles = 0;
        boolean recoursCeTick = false;
        int pas = 2 * (1 + (EN_COURS.size() - 1) / DEPARTS_PLEIN_EFFET);
        for (Iterator<Map.Entry<UUID, EnCours>> it = EN_COURS.entrySet().iterator(); it.hasNext(); ) {
            Map.Entry<UUID, EnCours> en = it.next();
            EnCours d = en.getValue();
            ServerPlayer sp = server.getPlayerList().getPlayer(en.getKey());
            if (sp == null || carte == null) {
                it.remove();
                continue;
            }
            // poussé par un autre joueur collé à lui : ce déplacement-là ne compte pas (2.22.0, demande du propriétaire)
            Vec3 ici0 = sp.position();
            if (!d.force && pousse(sp)) {
                d.depart = d.depart.add(ici0.x - d.avant.x, 0, ici0.z - d.avant.z);
            }
            d.avant = ici0;
            double dx = sp.getX() - d.depart.x, dz = sp.getZ() - d.depart.z;
            boolean bouge = !d.force && (dx * dx + dz * dz > bouger * bouger || Math.abs(sp.getY() - d.depart.y) > bouger + 1);
            if (sp.isDeadOrDying() || sp.level().dimension() != d.monde || bouge) {
                it.remove();
                sp.displayClientMessage(t("annule", "Départ annulé : tu as bougé."), true);
                continue;
            }
            if (d.trouvee == null && d.essais > 0 && d.tirage == null) {   // un point tiré à la fois
                d.essais--;
                d.tirage = tirer(carte, sp.getRandom());
                d.tirageLimite = maintenant + ATTENTE_TIRAGE;
                // son tronçon chargé par Minecraft en tâche de fond (01/11 : avant, lu sur le disque par le fil du serveur) ;
                // hors de la carte construite (pas de fichier de régions) : refusé tout de suite, jamais de terrain généré
                if (d.tirage != null && !charge(carte, d.tirage)) {
                    if (regionPresente(carte, Mth.floor(d.tirage.x()), Mth.floor(d.tirage.z()))) {
                        Prechargement.demanderTroncon(carte, d.tirage.cx(), d.tirage.cz());
                    } else {
                        d.tirage = null;
                    }
                }
            }
            if (d.tirage != null) {
                boolean pret = charge(carte, d.tirage), delaiPasse = maintenant >= d.tirageLimite;
                // 21/11 (validation de l'audit, choix du propriétaire) : tronçon pas prêt au bout de l'attente : le point est
                // abandonné et un autre sera tiré au tick suivant, sans rien lire sur le fil du serveur. Dernier recours, pour
                // que le joueur parte toujours : dernier essai, ou plus de RECHERCHE_MAX ticks après la fin du compte à
                // rebours (une fois) : contrôlé comme avant (le fil du serveur lit alors ce seul tronçon). Au plus
                // CONTROLES_PAR_TICK points contrôlés par tick, dont un seul en dernier recours, tous départs confondus (les
                // autres attendent le tick suivant : jamais plusieurs tronçons lus d'un coup par le fil du serveur)
                boolean dernierRecours = !pret && delaiPasse && (d.essais <= 0 || !d.recours && maintenant - d.fin >= RECHERCHE_MAX);
                if (controles < CONTROLES_PAR_TICK && (pret || (dernierRecours && !recoursCeTick))) {
                    Tirage t = d.tirage;
                    d.tirage = null;
                    controles++;
                    if (dernierRecours) {
                        derniersRecours++;
                        d.recours = true;
                        recoursCeTick = true;
                    }
                    d.trouvee = controler(carte, sp, t, sp.getRandom());
                    if (d.trouvee != null && !t.point() && d.controles++ < ESSAIS_PLATS && pente(carte, d.trouvee)) {
                        if (d.secours == null) {
                            d.secours = d.trouvee;                 // on cherche plus plat pendant le compte à rebours
                        }
                        d.trouvee = null;
                    }
                    d.trouveeA = maintenant;
                    if (d.trouvee != null) {
                        // pendant le compte à rebours, Minecraft charge les tronçons d'arrivée en tâche de fond (01/11)
                        Prechargement.precharger(carte, d.trouvee.x(), d.trouvee.z());
                    }
                } else if (!pret && !dernierRecours && delaiPasse) {
                    d.tirage = null;
                    abandons++;
                }
            }
            // rien de plus plat à temps : la place en pente, jamais une attente ni un refus de plus à cause d'elle (quel que soit le réglage « essais »)
            if (d.trouvee == null && d.secours != null && (maintenant >= d.fin || d.essais <= 0 && d.tirage == null)) {
                d.trouvee = d.secours;
                d.tirage = null;
                d.trouveeA = maintenant;
                Prechargement.precharger(carte, d.trouvee.x(), d.trouvee.z());
            }
            int reste = d.fin - maintenant;
            ServerLevel ici = sp.serverLevel();
            anneau(ici, sp, maintenant, d, pas);
            if (reste > 0) {
                if (reste % 20 == 0) {
                    sp.displayClientMessage(t("compte", "Départ dans %s s : ne bouge pas.", String.valueOf(reste / 20)), true);
                    ici.playSound(null, sp.blockPosition(), SoundEvents.STONE_BUTTON_CLICK_ON, SoundSource.PLAYERS, 0.5f, 1.6f);
                }
                continue;
            }
            if (d.trouvee != null) {
                // 02/11 (audit mods-2 §15) : tronçons d'arrivée pas encore prêts : le joueur attend (3 s au plus) TOUJOURS
                // dans la liste surveillée (bouger, mourir, changer de monde annule) ; avant, il sortait de la liste et
                // pouvait marcher ou prendre un autre téléporteur, puis partait quand même
                Arrivee a = d.trouvee;
                int attendu = maintenant - Math.max(d.fin, d.trouveeA);
                // 23/12 : un seul départ par tick (un changement de monde prend quelques millisecondes) ; les autres partent
                // aux ticks suivants, toujours surveillés
                if (apres.isEmpty() && (Prechargement.pret(carte, a.x(), a.z()) || attendu >= ATTENTE_ARRIVEE)) {
                    it.remove();
                    apres.add(() -> partir(sp, carte, a));
                } else if (attendu % 20 == 0) {
                    sp.displayClientMessage(t("imminent", "Départ imminent : ne bouge pas."), true);
                }
            } else if (d.essais <= 0 && d.tirage == null) {
                it.remove();
                echec(sp);
            } else if (maintenant % 20 == 0) {
                sp.displayClientMessage(t("recherche", "Recherche d'un point d'arrivée sûr…"), true);
            }
        }
        apres.forEach(Runnable::run);
    }

    private static void echec(ServerPlayer sp) {
        sp.displayClientMessage(t("echec", "Aucun point d'arrivée sûr pour l'instant : réessaie dans un moment (ou préviens le staff)."), false);
        HeraliszUtils.LOG.warn("[spawn] départ de {} : aucun point d'arrivée sûr trouvé (/depart info)", sp.getGameProfile().getName());
    }

    /** Vraie téléportation vers la carte (suivie par Spartan), effets d'arrivée. */
    public static void partir(ServerPlayer sp, ServerLevel carte, Arrivee a) {
        // 02/11 (audit mods-2 §15) : aucun écran du spawn (planque, coffre VIP, marchand...) ne reste ouvert sur la carte
        if (sp.containerMenu != sp.inventoryMenu) sp.closeContainer();
        ServerLevel ici = sp.serverLevel();
        envol(ici, sp.getX(), sp.getY(), sp.getZ());
        ici.playSound(null, sp.getX(), sp.getY(), sp.getZ(), SoundEvents.ENDERMAN_TELEPORT, SoundSource.PLAYERS, 0.6f, 0.8f);
        sp.stopRiding();
        sp.teleportTo(carte, a.x(), a.y(), a.z(), a.lacet(), 0f);
        sp.resetFallDistance();
        if (DepartConfig.lire(DepartConfig.AVEUGLEMENT)) {
            sp.addEffect(new MobEffectInstance(MobEffects.BLINDNESS, 30, 0, false, false));
        }
        int protection = DepartConfig.lire(DepartConfig.PROTECTION) * 20;
        if (protection > 0) {
            PROTEGES.put(sp.getUUID(), sp.server.getTickCount() + protection);
        }
        carte.playSound(null, a.x(), a.y(), a.z(), SoundEvents.CHORUS_FRUIT_TELEPORT, SoundSource.PLAYERS, 0.5f, 0.9f);
        atterrissage(carte, a);
        sp.displayClientMessage(t("arrive", "Te voilà sur la carte. Bonne chance."), true);
        HeraliszUtils.LOG.info("[spawn] {} part sur la carte : {} ({})", sp.getGameProfile().getName(), pos(a.x(), a.y(), a.z()), a.origine());
    }

    // ---------------------------------------------------------------------------------------------- particules
    /** Bleu de l'hologramme de la borne (BorneHologramme côté joueur). */
    private static final DustParticleOptions BLEU = new DustParticleOptions(new Vector3f(0.30f, 0.85f, 1.0f), 1.1f);
    private static final DustParticleOptions BLEU_PALE = new DustParticleOptions(new Vector3f(0.70f, 0.95f, 1.0f), 0.8f);

    /**
     * Jusqu'à tant de départs en même temps, l'anneau de chacun est redessiné tous les 2 ticks ; au-delà (jour d'ouverture,
     * groupe envoyé par le staff), moins souvent. 23/12 : chaque joueur à 32 blocs reçoit 4 paquets par tick et par départ ;
     * 20 départs devant 100 joueurs en faisaient 8 000 par tick. Le total reste maintenant celui de {@value} départs.
     */
    private static final int DEPARTS_PLEIN_EFFET = 4;

    /**
     * Pendant le délai : un anneau de lumière bleue tourne autour du joueur et monte des pieds à la tête. 01/11 : un tick
     * sur deux : 4 paquets par tick en moyenne au lieu de 8, pour chaque joueur à 32 blocs ; la poussière bleue reste à
     * l'écran 8 à 40 ticks, l'anneau a le même air. {@code pas} : ticks entre deux dessins ({@link #DEPARTS_PLEIN_EFFET}).
     */
    private static void anneau(ServerLevel ici, ServerPlayer sp, int maintenant, EnCours d, int pas) {
        double duree = Math.max(1, d.fin - d.debut);
        double p = Mth.clamp((maintenant - d.debut) / duree, 0.0, 1.0);
        double h = 0.1 + p * 1.9, rayon = 0.95 - 0.25 * p, tour = maintenant * 0.32;
        if (maintenant % pas != 0) {
            return;
        }
        List<Packet<ClientGamePacketListener>> grains = new ArrayList<>(9);
        for (int i = 0; i < 8; i++) {
            double a = tour + i * (Math.PI * 2 / 8);
            grains.add(grain(BLEU, sp.getX() + Math.cos(a) * rayon, sp.getY() + h, sp.getZ() + Math.sin(a) * rayon, 1, 0, 0, 0, 0));
        }
        if (maintenant % (2 * pas) == 0) {                         // étincelles qui montent vers l'anneau
            grains.add(grain(BLEU_PALE, sp.getX(), sp.getY() + 0.1, sp.getZ(), 3, 0.5, 0.05, 0.5, 0));
        }
        envoyer(ici, sp.getX(), sp.getY() + h, sp.getZ(), grains);
    }

    /** Une particule, écrite comme le fait {@code ServerLevel.sendParticles}. */
    private static Packet<ClientGamePacketListener> grain(ParticleOptions type, double x, double y, double z, int nombre,
                                                          double dx, double dy, double dz, double vitesse) {
        return new ClientboundLevelParticlesPacket(type, false, x, y, z, (float) dx, (float) dy, (float) dz, (float) vitesse, nombre);
    }

    /**
     * Les particules d'un même dessin partent en un seul envoi pour chaque joueur à 32 blocs (portée de
     * {@code ServerLevel.sendParticles}). 23/12 : un envoi par grain avant, jusqu'à 340 par seconde pour chaque joueur du
     * camp quand plusieurs joueurs partent ensemble. Même image à l'écran.
     */
    private static void envoyer(ServerLevel ici, double x, double y, double z, List<Packet<ClientGamePacketListener>> grains) {
        ClientboundBundlePacket lot = new ClientboundBundlePacket(grains);
        Vec3 centre = new Vec3(x, y, z);
        for (ServerPlayer p : ici.players()) {
            if (p.blockPosition().closerToCenterThan(centre, 32.0)) {
                p.connection.send(lot);
            }
        }
    }

    /** Au départ : éclair, colonne de lumière et anneau qui s'ouvre. */
    private static void envol(ServerLevel ici, double x, double y, double z) {
        List<Packet<ClientGamePacketListener>> grains = new ArrayList<>(41);
        grains.add(grain(ParticleTypes.FLASH, x, y + 1.0, z, 1, 0, 0, 0, 0));
        for (int k = 0; k < 16; k++) {
            grains.add(grain(ParticleTypes.END_ROD, x, y + 0.2 + k * 0.22, z, 2, 0.12, 0.05, 0.12, 0.01));
        }
        for (int i = 0; i < 24; i++) {
            double a = i * (Math.PI * 2 / 24);
            grains.add(grain(BLEU, x + Math.cos(a) * 0.6, y + 0.15, z + Math.sin(a) * 0.6, 0, Math.cos(a), 0.0, Math.sin(a), 0.25));
        }
        envoyer(ici, x, y + 1.0, z, grains);
    }

    /** À l'arrivée : nuage de poussière du sol et souffle qui part en anneau. */
    private static void atterrissage(ServerLevel carte, Arrivee a) {
        BlockState sol = carte.getBlockState(BlockPos.containing(a.x(), a.y() - 0.5, a.z()));
        if (!sol.isAir()) {
            carte.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, sol), a.x(), a.y() + 0.1, a.z(), 40, 0.8, 0.05, 0.8, 0.15);
        }
        for (int i = 0; i < 16; i++) {
            double an = i * (Math.PI * 2 / 16);
            carte.sendParticles(ParticleTypes.POOF, a.x() + Math.cos(an) * 0.5, a.y() + 0.1, a.z() + Math.sin(an) * 0.5,
                    0, Math.cos(an), 0.02, Math.sin(an), 0.12);
        }
    }

    // ---------------------------------------------------------------------------------------------- points d'arrivée
    /**
     * Jusqu'à n essais d'un coup, tronçons lus sur le fil du serveur : seulement {@code /depart essai} (staff, un seul
     * point, pour un essai). La borne et {@code /depart joueur} cherchent un point par tick, en tâche de fond (21/11).
     */
    public static Arrivee chercher(ServerLevel carte, ServerPlayer pour, int n) {
        RandomSource r = carte.getRandom();
        Arrivee secours = null;
        for (int i = 0; i < n; i++) {
            Arrivee a = essai(carte, pour, r);
            if (a != null && (i >= ESSAIS_PLATS || !pente(carte, a))) {
                return a;
            }
            if (secours == null) {
                secours = a;
            }
        }
        return secours;
    }

    /** Un essai : un point ou une zone tirés au hasard, contrôlés ; null si refusé (on réessaiera). */
    static Arrivee essai(ServerLevel carte, ServerPlayer pour, RandomSource r) {
        Tirage t = tirer(carte, r);
        return t == null ? null : controler(carte, pour, t, r);
    }

    /** Le tronçon du point tiré est-il chargé (sans rien charger) ? */
    private static boolean charge(ServerLevel carte, Tirage t) {
        return carte.getChunkSource().getChunkNow(t.cx(), t.cz()) != null;
    }

    /** Contrôle d'un point tiré (charge son tronçon s'il ne l'est pas encore) ; null si refusé. */
    private static Arrivee controler(ServerLevel carte, ServerPlayer pour, Tirage t, RandomSource r) {
        if (t.point()) {
            return pointLibre(carte, pour, t.x(), t.y(), t.z()) && !basePres(carte, Mth.floor(t.x()), Mth.floor(t.z()))
                    ? new Arrivee(t.x(), t.y(), t.z(), t.lacet(), t.origine()) : null;
        }
        return sol(carte, pour, Mth.floor(t.x()), Mth.floor(t.z()), r, t.origine());
    }

    /** Un point exact ou une colonne tirés au hasard, sans rien charger ni contrôler ; null si aucun tirage possible. */
    private static Tirage tirer(ServerLevel carte, RandomSource r) {
        PointsDepart pd = PointsDepart.get(carte);
        int np = pd.points.size(), nz = pd.zones.size();
        WorldBorder b = carte.getWorldBorder();
        int marge = DepartConfig.lire(DepartConfig.MARGE_BORDURE);
        if (np + nz > 0) {
            int k = r.nextInt(np + nz);
            if (k < np) {
                String nom = new ArrayList<>(pd.points.keySet()).get(k);
                PointsDepart.Point p = pd.points.get(nom);
                return new Tirage(true, p.x(), p.y(), p.z(), p.lacet(), "point " + nom, Mth.floor(p.x()) >> 4, Mth.floor(p.z()) >> 4);
            }
            String nom = new ArrayList<>(pd.zones.keySet()).get(k - np);
            PointsDepart.Zone z = pd.zones.get(nom);
            Tirage mieux = null;
            int note = -1;
            for (int i = 0; i < TIRAGES_VILLES; i++) {             // tirages sans rien charger, tant qu'on est près d'une ville ou sans place pour une base
                double a = r.nextDouble() * Math.PI * 2, d = Math.sqrt(r.nextDouble()) * z.rayon();
                int x = Mth.floor(z.x() + 0.5 + Math.cos(a) * d), zz = Mth.floor(z.z() + 0.5 + Math.sin(a) * d);
                int n = loinDesVilles(carte, x + 0.5, zz + 0.5) ? constructible(carte, x, zz) : -1;
                if (n > note) {
                    note = n;
                    mieux = new Tirage(false, x, 0, zz, 0f, "zone " + nom, x >> 4, zz >> 4);
                }
                if (n >= 2) {
                    break;
                }
            }
            return mieux;                                          // aucune place idéale : la meilleure, jamais un départ refusé pour ça
        }
        if (!DepartConfig.lire(DepartConfig.CARTE_ENTIERE)) {
            return null;
        }
        double x0 = b.getMinX() + marge, x1 = b.getMaxX() - marge, z0 = b.getMinZ() + marge, z1 = b.getMaxZ() - marge;
        if (x1 <= x0 || z1 <= z0) {
            return null;
        }
        Tirage mieux = null;
        int note = -1;
        for (int i = 0; i < TIRAGES_VILLES; i++) {
            int x = Mth.floor(Mth.lerp(r.nextDouble(), x0, x1)), z = Mth.floor(Mth.lerp(r.nextDouble(), z0, z1));
            int n = loinDesVilles(carte, x + 0.5, z + 0.5) ? constructible(carte, x, z) : -1;
            if (n > note) {
                note = n;
                mieux = new Tirage(false, x, 0, z, 0f, "carte", x >> 4, z >> 4);
            }
            if (n >= 2) {
                break;
            }
        }
        return mieux;
    }

    /** Tirages de colonnes par essai pour trouver une colonne loin des villes et constructible (aucun tronçon chargé pour ces tirages). */
    private static final int TIRAGES_VILLES = 64;

    // villes : cercles des territoires des clans (config/heralisz_clans/zones.json), relus quand le fichier change
    private static long villesDate = -1;
    private static List<double[]> villes = List.of();

    /** Vrai si (x, z) est à « distance_villes » au moins du bord de chaque ville (carte principale seulement). */
    static boolean loinDesVilles(ServerLevel carte, double x, double z) {
        int marge = DepartConfig.lire(DepartConfig.DISTANCE_VILLES);
        if (marge <= 0 || carte != carte.getServer().overworld()) {
            return true;
        }
        Path f = FMLPaths.CONFIGDIR.get().resolve("heralisz_clans").resolve("zones.json");
        try {
            long date = fr.heralisz.utils.serveur.DatesFichiers.date(f);   // relevée à part (01/11) : plus de disque ici
            if (date != villesDate) {
                villesDate = date;
                List<double[]> l = new ArrayList<>();
                if (date != 0) {
                    try (Reader in = Files.newBufferedReader(f, StandardCharsets.UTF_8)) {
                        for (JsonElement e : JsonParser.parseReader(in).getAsJsonArray()) {
                            JsonObject v = e.getAsJsonObject();
                            if (v.has("id") && "test".equals(v.get("id").getAsString())) {
                                continue;                          // zone d'essai du staff, pas une ville
                            }
                            l.add(new double[]{v.get("x").getAsDouble(), v.get("z").getAsDouble(),
                                    v.has("rayon") ? v.get("rayon").getAsDouble() : 0.0});
                        }
                    }
                }
                villes = l;
                HeraliszUtils.LOG.info("[spawn] {} villes évitées par la borne de départ ({})", l.size(), f);
            }
        } catch (Exception ex) {
            HeraliszUtils.LOG.warn("[spawn] villes illisibles ({}) : ignorées", f, ex);
            villes = List.of();
        }
        for (double[] v : villes) {
            double dx = x - v[0], dz = z - v[1], loin = v[2] + marge;
            if (dx * dx + dz * dz < loin * loin) {
                return false;
            }
        }
        return true;
    }

    /** Premières places sûres d'un départ : une pente est mise de côté le temps d'en chercher une presque plate (26/12) ; ensuite, elle est prise telle quelle. */
    private static final int ESSAIS_PLATS = 6;

    /**
     * Plus de deux blocs de dénivelé (ou un tronc) à trois blocs autour : on n'y pose pas une fondation devant soi (26/12 : 4 arrivées sur 72 en pente raide ou
     * au bord d'une falaise). Relevé de hauteur du tronçon déjà chargé, sans jamais toucher à un voisin.
     */
    private static boolean pente(ServerLevel carte, Arrivee ici) {
        int x = Mth.floor(ici.x()), y = Mth.ceil(ici.y()), z = Mth.floor(ici.z());
        int x0 = x & ~15, z0 = z & ~15;
        for (int i = 0; i < 8; i++) {
            double a = Math.PI / 4 * i;
            int h = carte.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Mth.clamp(x + (int) Math.round(Math.cos(a) * 3), x0, x0 + 15),
                    Mth.clamp(z + (int) Math.round(Math.sin(a) * 3), z0, z0 + 15));
            if (Math.abs(h - y) > 2) {
                return true;
            }
        }
        return false;
    }

    /** Un sol sûr dans la colonne (x, z) : sol de la liste, ciel au-dessus, place libre, pas d'eau, loin des autres. */
    private static Arrivee sol(ServerLevel carte, ServerPlayer pour, int x, int z, RandomSource r, String origine) {
        int marge = DepartConfig.lire(DepartConfig.MARGE_BORDURE);
        WorldBorder b = carte.getWorldBorder();
        if (x < b.getMinX() + marge || x > b.getMaxX() - marge || z < b.getMinZ() + marge || z > b.getMaxZ() - marge
                || !regionPresente(carte, x, z) || dangereux(carte, x + 0.5, z + 0.5) || basePres(carte, x, z) || lootPres(carte, x, z)) {
            return null;
        }
        carte.getChunk(x >> 4, z >> 4);                            // chargé depuis le disque (jamais généré : région présente)
        int y = carte.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z);
        if (y <= carte.getMinBuildHeight() + 1 || y >= carte.getMaxBuildHeight() - 2) {
            return null;
        }
        if (carte.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z) > y) {
            return null;                                           // feuillage au-dessus : sous un arbre
        }
        BlockPos pieds = new BlockPos(x, y, z);
        BlockState dessous = carte.getBlockState(pieds.below());
        if (!dessous.getFluidState().isEmpty() || !solPermis(dessous)) {
            return null;
        }
        // 24/12 (nouvelle île) : pieds sur le vrai sol, au huitième de bloc près sur une pente (avant : jusqu'à 7/8 de bloc trop
        // haut, et les couches les plus basses étaient refusées, « rien dessous »)
        double py = fr.heraliz.noyau.api.Sols.dessus(carte, x, y, z);
        if (!pointLibre(carte, pour, x + 0.5, py, z + 0.5)) {
            return null;
        }
        return new Arrivee(x + 0.5, py, z + 0.5, r.nextFloat() * 360f - 180f, origine);
    }

    /** Place pour un joueur (corps libre, pas de liquide, un sol dessous), loin des autres joueurs, dans la bordure. */
    private static boolean pointLibre(ServerLevel carte, ServerPlayer pour, double x, double y, double z) {
        int bx = Mth.floor(x), bz = Mth.floor(z);
        if (!carte.getWorldBorder().isWithinBounds(x, z) || !regionPresente(carte, bx, bz)) {
            return false;
        }
        carte.getChunk(bx >> 4, bz >> 4);
        BlockPos p = BlockPos.containing(x, y, z);
        if (!carte.getFluidState(p).isEmpty() || !carte.getFluidState(p.above()).isEmpty()) {
            return false;
        }
        AABB corps = EntityType.PLAYER.getDimensions().makeBoundingBox(new Vec3(x, y, z));
        if (!carte.noCollision(corps) || carte.noCollision(new AABB(x - 0.3, y - 0.6, z - 0.3, x + 0.3, y - 0.01, z + 0.3))) {
            return false;
        }
        double d = DepartConfig.lire(DepartConfig.DISTANCE_JOUEURS);
        for (ServerPlayer o : carte.players()) {
            if (o != pour && !o.isSpectator() && o.distanceToSqr(x, y, z) < d * d) {
                return false;
            }
        }
        return true;
    }

    // sols permis (réglage « sols ») : blocs et tags, relus quand le réglage change
    private static List<? extends String> solsSource;
    private static final Set<Block> SOLS_BLOCS = new HashSet<>();
    private static final List<TagKey<Block>> SOLS_TAGS = new ArrayList<>();

    private static boolean solPermis(BlockState s) {
        List<? extends String> l = DepartConfig.lire(DepartConfig.SOLS);
        if (l != solsSource) {
            solsSource = l;
            SOLS_BLOCS.clear();
            SOLS_TAGS.clear();
            for (String e : l) {
                boolean tag = e.startsWith("#");
                ResourceLocation id = ResourceLocation.tryParse(tag ? e.substring(1) : e);
                if (id == null) {
                    continue;
                }
                if (tag) {
                    SOLS_TAGS.add(TagKey.create(Registries.BLOCK, id));
                } else if (ForgeRegistries.BLOCKS.containsKey(id)) {
                    SOLS_BLOCS.add(ForgeRegistries.BLOCKS.getValue(id));
                }
            }
        }
        if (SOLS_BLOCS.contains(s.getBlock())) {
            return true;
        }
        for (TagKey<Block> t : SOLS_TAGS) {
            if (s.is(t)) {
                return true;
            }
        }
        return false;
    }

    // zones dangereuses de HeraliZ Décors (data/heraliz_zones.json du monde principal) : polygones et leur bordure
    private static long zonesDate = -1;
    private static List<double[][]> zones = List.of();

    // 18/11 : bases de clan (CRac) et conteneurs de loot (HeraliZ Loot), lus par réflexion (mod absent : rien d'évité)
    private static java.lang.reflect.Method basePres, lootPres, placeDArrivee;
    private static boolean basesCherchees, lootCherche, masqueCherche;

    /**
     * Peut-on construire là où ce point fait arriver (24/12 : une arrivée sur vingt-quatre tombait dans une zone rouge) ? 2 : oui, avec la place d'une première
     * base tout près ; 1 : oui ; 0 : non. Masque des zones de construction de CRac, gardé en mémoire : rien n'est chargé. Sans CRac ou réglage coupé : 2.
     */
    private static int constructible(ServerLevel carte, int x, int z) {
        if (!DepartConfig.lire(DepartConfig.CONSTRUCTIBLE)) {
            return 2;
        }
        if (!masqueCherche) {
            masqueCherche = true;
            try {
                placeDArrivee = Class.forName("fr.heraliz.crac.heraliz.ZonesConstruction").getMethod("placeDArrivee", ServerLevel.class, int.class, int.class);
            } catch (ReflectiveOperationException | LinkageError ex) {
                HeraliszUtils.LOG.warn("[spawn] zones de construction de CRac introuvables : la borne de départ ne les regarde pas ({})", ex.toString());
            }
        }
        try {
            return placeDArrivee == null ? 2 : (Integer) placeDArrivee.invoke(null, carte, x, z);
        } catch (ReflectiveOperationException | RuntimeException ex) {
            return 2;
        }
    }

    /** Une base de clan à « distance_bases » au plus (claims de CRac). */
    static boolean basePres(ServerLevel carte, int x, int z) {
        int d = DepartConfig.lire(DepartConfig.DISTANCE_BASES);
        if (d <= 0) {
            return false;
        }
        if (!basesCherchees) {
            basesCherchees = true;
            try {
                basePres = Class.forName("fr.heraliz.crac.claim.ClaimManager").getMethod("basePres", ServerLevel.class, int.class, int.class, int.class);
            } catch (ReflectiveOperationException | LinkageError ex) {
                HeraliszUtils.LOG.warn("[spawn] bases de CRac introuvables : la borne de départ ne les évite pas ({})", ex.toString());
            }
        }
        try {
            return basePres != null && Boolean.TRUE.equals(basePres.invoke(null, carte, x, z, d));
        } catch (ReflectiveOperationException | RuntimeException ex) {
            return false;
        }
    }

    /** Un conteneur de loot à « distance_loot » au plus (zones de HeraliZ Loot). */
    static boolean lootPres(ServerLevel carte, int x, int z) {
        int d = DepartConfig.lire(DepartConfig.DISTANCE_LOOT);
        if (d <= 0) {
            return false;
        }
        if (!lootCherche) {
            lootCherche = true;
            try {
                lootPres = Class.forName("fr.heraliz.loot.ZonesLoot").getMethod("conteneurPres", ServerLevel.class, int.class, int.class, int.class);
            } catch (ReflectiveOperationException | LinkageError ex) {
                HeraliszUtils.LOG.warn("[spawn] conteneurs de HeraliZ Loot introuvables : la borne de départ ne les évite pas ({})", ex.toString());
            }
        }
        try {
            return lootPres != null && Boolean.TRUE.equals(lootPres.invoke(null, carte, x, z, d));
        } catch (ReflectiveOperationException | RuntimeException ex) {
            return false;
        }
    }

    private static boolean dangereux(ServerLevel carte, double x, double z) {
        if (!DepartConfig.lire(DepartConfig.EVITER_ZONES) || carte != carte.getServer().overworld()) {
            return false;
        }
        Path f = carte.getServer().getWorldPath(LevelResource.ROOT).resolve("data").resolve("heraliz_zones.json");
        try {
            long date = fr.heralisz.utils.serveur.DatesFichiers.date(f);   // relevée à part (01/11)
            if (date != zonesDate) {
                zonesDate = date;
                List<double[][]> l = new ArrayList<>();
                if (date != 0) {
                    try (Reader in = Files.newBufferedReader(f, StandardCharsets.UTF_8)) {
                        JsonObject o = JsonParser.parseReader(in).getAsJsonObject();
                        for (JsonElement e : o.getAsJsonArray("zones")) {
                            JsonObject zo = e.getAsJsonObject();
                            var pts = zo.getAsJsonArray("points");
                            double[][] p = new double[pts.size() + 1][];
                            for (int i = 0; i < pts.size(); i++) {
                                var a = pts.get(i).getAsJsonArray();
                                p[i] = new double[]{a.get(0).getAsDouble(), a.get(1).getAsDouble()};
                            }
                            p[pts.size()] = new double[]{zo.has("bord") ? zo.get("bord").getAsDouble() : 0.0, 0};
                            l.add(p);
                        }
                    }
                }
                zones = l;
            }
        } catch (Exception ex) {
            HeraliszUtils.LOG.warn("[spawn] zones dangereuses illisibles ({}) : ignorées", f, ex);
            zones = List.of();
        }
        for (double[][] p : zones) {
            int n = p.length - 1;
            if (n < 3) {
                continue;
            }
            boolean dedans = false;
            double best = Double.MAX_VALUE;
            for (int i = 0, j = n - 1; i < n; j = i++) {
                double xi = p[i][0], zi = p[i][1], xj = p[j][0], zj = p[j][1];
                if ((zi > z) != (zj > z) && x < (xj - xi) * (z - zi) / (zj - zi) + xi) {
                    dedans = !dedans;
                }
                double dx = xi - xj, dz = zi - zj, l2 = dx * dx + dz * dz;
                double t = l2 > 0 ? Mth.clamp(((x - xj) * dx + (z - zj) * dz) / l2, 0, 1) : 0;
                double qx = xj + t * dx - x, qz = zj + t * dz - z;
                best = Math.min(best, qx * qx + qz * qz);
            }
            if (dedans || Math.sqrt(best) < p[n][0] + 8) {
                return true;
            }
        }
        return false;
    }

    // ---------------------------------------------------------------------------------------------- gardes
    private static void deconnexion(PlayerEvent.PlayerLoggedOutEvent e) {
        EN_COURS.remove(e.getEntity().getUUID());
        PROTEGES.remove(e.getEntity().getUUID());
        // 15/11 (audit perf n° 6) : l'attente entre deux départs n'est gardée que tant qu'elle court (une reconnexion ne
        // permet pas de repartir plus tôt) ; finie, elle est oubliée (avant : une entrée par joueur venu, jamais retirée)
        MinecraftServer server = e.getEntity().getServer();
        if (server != null && !DERNIER.isEmpty()) {
            int maintenant = server.getTickCount(), attente = DepartConfig.lire(DepartConfig.ATTENTE) * 20;
            DERNIER.values().removeIf(t -> maintenant - t >= attente);
        }
    }

    /** Blessé pendant le délai : départ annulé (sauf départ imposé par le staff, 21/11). */
    private static void blesse(LivingHurtEvent e) {
        if (!(e.getEntity() instanceof ServerPlayer sp)) {
            return;
        }
        EnCours d = EN_COURS.get(sp.getUUID());
        if (d != null && !d.force) {
            EN_COURS.remove(sp.getUUID());
            sp.displayClientMessage(t("annule_blesse", "Départ annulé : tu as été blessé."), true);
        }
    }

    /** Protection à l'arrivée ; pas de combat entre joueurs au spawn (réglable). */
    private static void attaque(LivingAttackEvent e) {
        if (e.getEntity().level().isClientSide()) {
            return;
        }
        if (e.getSource().getEntity() instanceof ServerPlayer att) {
            PROTEGES.remove(att.getUUID());                         // il attaque : il n'est plus protégé
        }
        if (!(e.getEntity() instanceof ServerPlayer cible)) {
            return;
        }
        Integer fin = PROTEGES.get(cible.getUUID());
        if (fin != null && fin >= cible.server.getTickCount() && !e.getSource().is(net.minecraft.tags.DamageTypeTags.BYPASSES_INVULNERABILITY)) {
            e.setCanceled(true);
            return;
        }
        if (SpawnApi.estAuSpawn(cible.level()) && e.getSource().getEntity() instanceof Player && !DepartConfig.lire(DepartConfig.PVP)) {
            e.setCanceled(true);
        }
    }

    /** Pas de monstres dans le monde du spawn (réglable). */
    private static void arrivee(EntityJoinLevelEvent e) {
        if (!e.getLevel().isClientSide() && e.getEntity() instanceof Enemy && SpawnApi.estAuSpawn(e.getLevel())
                && !DepartConfig.lire(DepartConfig.MONSTRES)) {
            e.setCanceled(true);
        }
    }

    private static void changementMonde(PlayerEvent.PlayerChangedDimensionEvent e) {
        if (e.getEntity() instanceof ServerPlayer sp && e.getTo().location().equals(SpawnApi.SPAWN.location())) {
            envoyerBordure(sp);
        }
    }

    private static void connexion(PlayerEvent.PlayerLoggedInEvent e) {
        if (e.getEntity() instanceof ServerPlayer sp && SpawnApi.estAuSpawn(sp.level())) {
            envoyerBordure(sp);
        }
    }

    private static void reapparition(PlayerEvent.PlayerRespawnEvent e) {
        if (e.getEntity() instanceof ServerPlayer sp && SpawnApi.estAuSpawn(sp.level())) {
            envoyerBordure(sp);
        }
    }

    // ---------------------------------------------------------------------------------------------- bordure du spawn
    /**
     * Bordure propre au monde du spawn (réglage « bordure »), centrée sur le point de réveil : imposée chaque seconde (le
     * jeu recopie celle de la carte dans les autres mondes) et renvoyée à ceux qui y sont si elle a changé.
     */
    private static void bordure(MinecraftServer server, boolean forcer) {
        ServerLevel l = server.getLevel(SpawnApi.SPAWN);
        int taille = DepartConfig.lire(DepartConfig.BORDURE);
        if (l == null || taille <= 0) {
            return;
        }
        Vec3 c = fr.heralisz.utils.cine.CineDecorServeur.get(server).etat().reveil();
        WorldBorder b = l.getWorldBorder();
        if (!forcer && b.getCenterX() == c.x && b.getCenterZ() == c.z && Math.abs(b.getSize() - taille) < 0.5) {
            return;
        }
        b.setCenter(c.x, c.z);
        b.setSize(taille);
        ClientboundInitializeBorderPacket p = new ClientboundInitializeBorderPacket(b);
        for (ServerPlayer sp : l.players()) {
            sp.connection.send(p);
        }
    }

    private static void envoyerBordure(ServerPlayer sp) {
        if (DepartConfig.lire(DepartConfig.BORDURE) <= 0) {
            return;
        }
        bordure(sp.server, false);
        sp.connection.send(new ClientboundInitializeBorderPacket(sp.serverLevel().getWorldBorder()));
    }

    // ---------------------------------------------------------------------------------------------- commandes (staff)
    private static ServerLevel carteOuErreur(CommandSourceStack src) {
        ServerLevel c = carte(src.getServer());
        if (c == null) {
            src.sendFailure(t("pas_de_carte", "La carte (%s) n'existe pas sur ce serveur : préviens le staff.", DepartConfig.lire(DepartConfig.MONDE)));
        }
        return c;
    }

    private static int poserBorne(CommandSourceStack src) throws CommandSyntaxException {
        ServerPlayer sp = src.getPlayerOrException();
        Direction d = sp.getDirection();
        BlockPos p = sp.blockPosition().relative(d);
        ServerLevel l = sp.serverLevel();
        if (!l.getBlockState(p).canBeReplaced()) {
            src.sendFailure(t("borne_place", "Pas de place devant toi pour la borne (%s).", pos(p.getX(), p.getY(), p.getZ())));
            return 0;
        }
        l.setBlock(p, Depart.BORNE.get().defaultBlockState().setValue(HorizontalDirectionalBlock.FACING, d.getOpposite()), 3);
        Component quoi = t("borne_posee", "Borne de départ posée en %s, tournée vers toi.", pos(p.getX(), p.getY(), p.getZ()));
        src.sendSuccess(() -> quoi, true);
        if (!SpawnApi.estAuSpawn(l) && DepartConfig.lire(DepartConfig.SEULEMENT_AU_SPAWN)) {
            src.sendSuccess(() -> t("borne_hors_spawn", "Attention : tu n'es pas au spawn, elle ne fonctionnera pas ici (réglage seulement_au_spawn)."), false);
        }
        return 1;
    }

    /**
     * Point d'arrivée là où est la commande : le joueur qui la tape, ou, depuis la console et les lots de commandes (24/12),
     * {@code execute in <monde> positioned <x y z> rotated <lacet> 0 run depart point ajouter <nom>}.
     */
    private static int ajouterPoint(CommandSourceStack src, String nom) {
        ServerLevel c = carteOuErreur(src);
        if (c == null) {
            return 0;
        }
        if (src.getLevel() != c) {
            src.sendFailure(t("pas_sur_carte", "Place-toi sur la carte (%s) pour poser un point d'arrivée.", c.dimension().location().toString()));
            return 0;
        }
        PointsDepart pd = PointsDepart.get(c);
        Vec3 ici = src.getPosition();
        pd.points.put(nom, new PointsDepart.Point(ici.x, ici.y, ici.z, src.getRotation().y));
        pd.setDirty();
        src.sendSuccess(() -> t("point_pose", "Point d'arrivée « %s » posé en %s (%s points, %s zones).", nom, pos(ici.x, ici.y, ici.z),
                String.valueOf(pd.points.size()), String.valueOf(pd.zones.size())), true);
        return 1;
    }

    /** Zone d'arrivée centrée là où est la commande (joueur, ou {@code execute positioned} depuis la console, comme un point). */
    private static int ajouterZone(CommandSourceStack src, String nom, int rayon) {
        ServerLevel c = carteOuErreur(src);
        if (c == null) {
            return 0;
        }
        if (src.getLevel() != c) {
            src.sendFailure(t("pas_sur_carte", "Place-toi sur la carte (%s) pour poser un point d'arrivée.", c.dimension().location().toString()));
            return 0;
        }
        PointsDepart pd = PointsDepart.get(c);
        Vec3 ici = src.getPosition();
        pd.zones.put(nom, new PointsDepart.Zone(Mth.floor(ici.x), Mth.floor(ici.z), rayon));
        pd.setDirty();
        src.sendSuccess(() -> t("zone_posee", "Zone d'arrivée « %s » posée : %s blocs autour de %s (%s points, %s zones).", nom, String.valueOf(rayon),
                pos(ici.x, ici.y, ici.z), String.valueOf(pd.points.size()), String.valueOf(pd.zones.size())), true);
        return 1;
    }

    private static int retirer(CommandSourceStack src, String nom, boolean zone) {
        ServerLevel c = carteOuErreur(src);
        if (c == null) {
            return 0;
        }
        PointsDepart pd = PointsDepart.get(c);
        boolean ok = (zone ? pd.zones.remove(nom) : pd.points.remove(nom)) != null;
        if (!ok) {
            src.sendFailure(t("inconnu", "Rien de ce nom : « %s » (/depart liste).", nom));
            return 0;
        }
        pd.setDirty();
        src.sendSuccess(() -> t("retire", "« %s » retiré.", nom), true);
        return 1;
    }

    private static int liste(CommandSourceStack src) {
        ServerLevel c = carteOuErreur(src);
        if (c == null) {
            return 0;
        }
        PointsDepart pd = PointsDepart.get(c);
        var s = t("liste", "Points d'arrivée : %s, zones : %s (monde %s).", String.valueOf(pd.points.size()),
                String.valueOf(pd.zones.size()), c.dimension().location().toString()).copy();
        pd.points.forEach((n, p) -> s.append("\n").append(t("liste_point", " • point %s : %s", n, pos(p.x(), p.y(), p.z()))));
        pd.zones.forEach((n, z) -> s.append("\n").append(t("liste_zone", " • zone %s : %s blocs autour de %s", n, String.valueOf(z.rayon()),
                z.x() + " " + z.z())));
        if (pd.points.isEmpty() && pd.zones.isEmpty()) {
            s.append("\n").append(DepartConfig.lire(DepartConfig.CARTE_ENTIERE)
                    ? t("liste_vide_carte", "Rien de posé : un sol sûr est cherché n'importe où dans la bordure de la carte.")
                    : t("liste_vide", "Rien de posé : la borne ne peut envoyer personne (réglage carte_entiere_si_vide)."));
        }
        src.sendSuccess(() -> s, false);
        return 1;
    }

    private static int allerPoint(CommandSourceStack src, String nom) throws CommandSyntaxException {
        ServerPlayer sp = src.getPlayerOrException();
        ServerLevel c = carteOuErreur(src);
        if (c == null) {
            return 0;
        }
        PointsDepart pd = PointsDepart.get(c);
        PointsDepart.Point p = pd.points.get(nom);
        PointsDepart.Zone z = pd.zones.get(nom);
        if (p != null) {
            sp.teleportTo(c, p.x(), p.y(), p.z(), p.lacet(), 0f);
        } else if (z != null) {
            int y = c.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, z.x(), z.z());
            sp.teleportTo(c, z.x() + 0.5, fr.heraliz.noyau.api.Sols.dessus(c, z.x(), y, z.z()), z.z() + 0.5, sp.getYRot(), 0f);
        } else {
            src.sendFailure(t("inconnu", "Rien de ce nom : « %s » (/depart liste).", nom));
            return 0;
        }
        return 1;
    }

    private static int essaiCommande(CommandSourceStack src, boolean aller) throws CommandSyntaxException {
        ServerLevel c = carteOuErreur(src);
        if (c == null) {
            return 0;
        }
        ServerPlayer sp = src.getPlayer();
        Arrivee a = chercher(c, sp, DepartConfig.lire(DepartConfig.ESSAIS));
        if (a == null) {
            src.sendFailure(t("essai_rien", "Aucun point d'arrivée sûr trouvé en %s essais (/depart liste, réglages heraliz_spawn-server.toml).",
                    String.valueOf(DepartConfig.lire(DepartConfig.ESSAIS))));
            return 0;
        }
        src.sendSuccess(() -> t("essai", "Point d'arrivée trouvé : %s (%s).", pos(a.x(), a.y(), a.z()), a.origine()), false);
        if (aller) {
            src.getPlayerOrException().teleportTo(c, a.x(), a.y(), a.z(), a.lacet(), 0f);
        }
        return 1;
    }

    private static int envoyer(CommandContext<CommandSourceStack> ctx) throws CommandSyntaxException {
        ServerLevel c = carteOuErreur(ctx.getSource());
        if (c == null) {
            return 0;
        }
        // 21/11 (validation de l'audit) : chaque joueur part par la même recherche que la borne (un point tiré à la fois,
        // tronçon lu en tâche de fond), sans compte à rebours ni condition de ne pas bouger ; avant, la recherche de tous
        // les joueurs visés se faisait d'un coup, en lisant leurs tronçons sur le fil du serveur (des secondes de gel pour
        // tout un groupe)
        int n = 0, maintenant = ctx.getSource().getServer().getTickCount(), essais = DepartConfig.lire(DepartConfig.ESSAIS);
        for (ServerPlayer sp : EntityArgument.getPlayers(ctx, "cibles")) {
            EN_COURS.put(sp.getUUID(), new EnCours(sp.level().dimension(), sp.position(), maintenant, maintenant, essais, true));
            n++;
        }
        int total = n;
        ctx.getSource().sendSuccess(() -> t("en_route", "%s joueur(s) en route vers la carte : chacun part dès que son point d'arrivée est prêt.",
                String.valueOf(total)), true);
        return n;
    }

    private static int info(CommandSourceStack src) {
        MinecraftServer server = src.getServer();
        ServerLevel spawn = server.getLevel(SpawnApi.SPAWN);
        ServerLevel c = carte(server);
        var s = (spawn == null ? t("info_spawn_absent", "Monde du spawn : absent (jar serveur de HeraliZ Utils sans ses données ?).")
                : CineReseauServeur.reveilPraticable(server) ? t("info_spawn_pret", "Monde du spawn : prêt (point de réveil praticable).")
                : t("info_spawn_vide", "Monde du spawn : déclaré, mais rien au point de réveil (monde pas encore déposé ?).")).copy();
        s.append("\n").append(c == null ? t("info_carte_absente", "Carte : absente (réglage monde).")
                : t("info_carte", "Carte : %s.", c.dimension().location().toString()));
        if (c != null) {
            PointsDepart pd = PointsDepart.get(c);
            s.append("\n").append(t("info_points", "Points d'arrivée : %s, zones : %s.", String.valueOf(pd.points.size()), String.valueOf(pd.zones.size())));
        }
        s.append("\n").append(ProtectionSpawn.active()
                ? t("info_protection", "Protection du spawn : active (aucun dégât, aucune créature, explosions sans effet).")
                : t("info_protection_coupee", "Protection du spawn : coupée (réglage [protection] actif)."));
        s.append("\n").append(t("info_regles", "Délai %s s, aucun joueur à moins de %s blocs, protection %s s à l'arrivée.",
                String.valueOf(DepartConfig.lire(DepartConfig.DELAI)), String.valueOf(DepartConfig.lire(DepartConfig.DISTANCE_JOUEURS)),
                String.valueOf(DepartConfig.lire(DepartConfig.PROTECTION))));
        s.append("\n").append(t("info_recherche", "Depuis le démarrage : %s point(s) abandonné(s) (terrain pas encore chargé), %s contrôlé(s) en dernier recours.",
                String.valueOf(abandons), String.valueOf(derniersRecours)));
        src.sendSuccess(() -> s, false);
        return 1;
    }

    private static java.util.concurrent.CompletableFuture<com.mojang.brigadier.suggestion.Suggestions> noms(
            CommandContext<CommandSourceStack> ctx, com.mojang.brigadier.suggestion.SuggestionsBuilder b, boolean zone) {
        ServerLevel c = carte(ctx.getSource().getServer());
        if (c == null) {
            return b.buildFuture();
        }
        PointsDepart pd = PointsDepart.get(c);
        List<String> l = new ArrayList<>(zone ? pd.zones.keySet() : pd.points.keySet());
        if (!zone) {
            l.addAll(pd.zones.keySet());
        }
        return SharedSuggestionProvider.suggest(l, b);
    }

    private static void commandes(RegisterCommandsEvent e) {
        CommandDispatcher<CommandSourceStack> d = e.getDispatcher();
        d.register(Commands.literal("depart").requires(s -> s.hasPermission(2))
                .executes(c -> info(c.getSource()))
                .then(Commands.literal("info").executes(c -> info(c.getSource())))
                .then(Commands.literal("borne").executes(c -> poserBorne(c.getSource())))
                .then(Commands.literal("liste").executes(c -> liste(c.getSource())))
                .then(Commands.literal("point")
                        .then(Commands.literal("ajouter").then(Commands.argument("nom", StringArgumentType.word())
                                .executes(c -> ajouterPoint(c.getSource(), StringArgumentType.getString(c, "nom")))))
                        .then(Commands.literal("retirer").then(Commands.argument("nom", StringArgumentType.word())
                                .suggests((c, b) -> noms(c, b, false)).executes(c -> retirer(c.getSource(), StringArgumentType.getString(c, "nom"), false))))
                        .then(Commands.literal("tp").then(Commands.argument("nom", StringArgumentType.word())
                                .suggests((c, b) -> noms(c, b, false)).executes(c -> allerPoint(c.getSource(), StringArgumentType.getString(c, "nom")))))
                        .then(Commands.literal("liste").executes(c -> liste(c.getSource()))))
                .then(Commands.literal("zone")
                        .then(Commands.literal("ajouter").then(Commands.argument("nom", StringArgumentType.word())
                                .then(Commands.argument("rayon", IntegerArgumentType.integer(4, 2048))
                                        .executes(c -> ajouterZone(c.getSource(), StringArgumentType.getString(c, "nom"),
                                                IntegerArgumentType.getInteger(c, "rayon"))))))
                        .then(Commands.literal("retirer").then(Commands.argument("nom", StringArgumentType.word())
                                .suggests((c, b) -> noms(c, b, true)).executes(c -> retirer(c.getSource(), StringArgumentType.getString(c, "nom"), true))))
                        .then(Commands.literal("liste").executes(c -> liste(c.getSource()))))
                .then(Commands.literal("essai").executes(c -> essaiCommande(c.getSource(), false))
                        .then(Commands.literal("tp").executes(c -> essaiCommande(c.getSource(), true))))
                .then(Commands.literal("joueur").then(Commands.argument("cibles", EntityArgument.players()).executes(DepartServeur::envoyer))));
    }

    /** Un autre joueur (pas spectateur) est-il collé à lui (moins de 1,2 bloc) : il peut le pousser. */
    private static boolean pousse(ServerPlayer sp) {
        for (ServerPlayer o : sp.serverLevel().players()) {
            if (o != sp && !o.isSpectator() && o.distanceToSqr(sp) < 1.44) {
                return true;
            }
        }
        return false;
    }
}
