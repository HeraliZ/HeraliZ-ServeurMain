package fr.heraliz.crac.build.world;

import fr.heraliz.crac.build.logic.Assises;
import fr.heraliz.crac.placable.PlacableChutes;
import fr.heraliz.crac.heraliz.Txt;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import it.unimi.dsi.fastutil.longs.LongSet;
import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import fr.heraliz.crac.Config;
import fr.heraliz.crac.build.BuildConfig;
import fr.heraliz.crac.build.geom.Footprints;
import fr.heraliz.crac.build.geom.PieceShapes;
import fr.heraliz.crac.build.geom.PieceSolids;
import fr.heraliz.crac.build.geom.Poly;
import fr.heraliz.crac.build.logic.PieceIndex;
import fr.heraliz.crac.build.logic.PlacementRules;
import fr.heraliz.crac.build.logic.Stability;
import fr.heraliz.crac.build.logic.StructureView;
import fr.heraliz.crac.build.logic.Supports;
import fr.heraliz.crac.build.logic.Topology;
import fr.heraliz.crac.build.logic.Variants;
import fr.heraliz.crac.build.model.Building;
import fr.heraliz.crac.build.model.EdgeKey;
import fr.heraliz.crac.build.model.Piece;
import fr.heraliz.crac.build.model.PieceKey;
import fr.heraliz.crac.build.model.PieceKind;
import fr.heraliz.crac.build.model.Tier;
import fr.heraliz.crac.claim.Claim;
import fr.heraliz.crac.claim.ClaimManager;
import fr.heraliz.crac.group.Group;
import fr.heraliz.crac.group.GroupData;
import fr.heraliz.crac.heraliz.ClanAccess;
import fr.heraliz.crac.heraliz.Heraliz;
import fr.heraliz.crac.placable.PlacableSet;
import fr.heraliz.crac.placable.PlacableSupport;
import fr.heraliz.crac.raid.RaidBlockManager;
import fr.heraliz.crac.registry.ModBlocks;
import fr.heraliz.crac.registry.ModItems;
import fr.heraliz.crac.registry.ModParticles;
import fr.heraliz.crac.registry.ModSounds;
import fr.heraliz.noyau.api.Sols;
import net.minecraft.core.BlockPos;
import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

/**
 * Server-side entry point of the building system: placement, damage, upgrades, doors, collapse and the bookkeeping
 * that keeps the world blocks in line with {@link StructureStore}.
 */
public final class StructureService {
    public enum Cause { DEMOLISH, DESTROYED, COLLAPSE, DECAY, ADMIN, EXTERNAL }

    public record Outcome(boolean ok, Component message, @Nullable Piece piece) {
        static Outcome ok(Piece p) {
            return new Outcome(true, Component.empty(), p);
        }

        /** {@code msg}: a translation key or an encoded message ({@link Txt#k}). */
        static Outcome fail(String msg) {
            return new Outcome(false, Txt.c(msg), null);
        }

        static Outcome fail(Component msg) {
            return new Outcome(false, msg, null);
        }
    }

    /** Depth of our own block edits, so that {@link #onBlockGone} ignores them. */
    private static int internalEdits;

    private StructureService() {
    }

    public static StructureStore store(ServerLevel level) {
        return StructureStore.get(level);
    }

    // ------------------------------------------------------------------ lookups

    /**
     * Any piece occupying the block (the first one when several share it). Only for callers that do not care which:
     * pieces of unrelated parts of a building can share a block, use {@link #pieceAt(ServerLevel, BlockPos, Vec3)} or
     * {@link #seatUnder} instead.
     */
    @Nullable
    public static Piece pieceAt(ServerLevel level, BlockPos pos) {
        List<Piece> occ = store(level).index.occupants(pos);
        return occ.isEmpty() ? null : occ.get(0);
    }

    /** The piece whose shape is closest to {@code hit} inside the block (doors vs walls vs floors sharing a block). */
    @Nullable
    public static Piece pieceAt(ServerLevel level, BlockPos pos, Vec3 hit) {
        List<Piece> occ = store(level).index.occupants(pos);
        if (occ.size() <= 1) {
            return occ.isEmpty() ? null : occ.get(0);
        }
        Piece best = null;
        double bestDist = Double.MAX_VALUE;
        Vec3 local = hit.subtract(pos.getX(), pos.getY(), pos.getZ());
        for (Piece p : occ) {
            for (AABB box : PieceShapes.shape(p.key(), Piece.etatVisible(p.kind(), p.state), p.variant, pos).toAabbs()) {
                double d = box.inflate(1e-3).contains(local) ? 0 : box.distanceToSqr(local);
                if (d < bestDist) {
                    bestDist = d;
                    best = p;
                }
            }
        }
        return best != null ? best : occ.get(0);
    }

    /**
     * Sight sample points of a piece in one of its blocks (world coordinates): the centres of its own collision boxes
     * in that block, nearest the block centre first. Blasts and the packet sight checks aim at these rather than at
     * block centres, so a piece sharing a block with another (a floor behind a rotated wall) is only seen through its
     * own geometry.
     */
    public static List<Vec3> sightPoints(Piece p, BlockPos pos) {
        List<Vec3> out = new ArrayList<>();
        for (AABB b : PieceShapes.shape(p.key(), p.state, p.variant, pos).toAabbs()) {
            out.add(b.getCenter().add(pos.getX(), pos.getY(), pos.getZ()));
        }
        Vec3 c = Vec3.atCenterOf(pos);
        out.sort(java.util.Comparator.comparingDouble(v -> v.distanceToSqr(c)));
        return out;
    }

    /** Pieces with at least one block inside the box. */
    public static List<Piece> piecesIn(ServerLevel level, AABB box) {
        StructureStore store = store(level);
        Set<Piece> out = new LinkedHashSet<>();
        BlockPos min = BlockPos.containing(box.minX, box.minY, box.minZ);
        BlockPos max = BlockPos.containing(box.maxX, box.maxY, box.maxZ);
        for (BlockPos p : BlockPos.betweenClosed(min, max)) {
            out.addAll(store.index.occupants(p));
        }
        return new ArrayList<>(out);
    }

    /**
     * Whether every block of the piece is in a loaded chunk (background systems skip the others). HeraliZ (19/11, audit des
     * lenteurs, C4) : tronçon complet seulement ({@code Troncons}), jamais un tronçon encore en lecture que le fil du serveur
     * attendrait.
     */
    public static boolean isLoaded(ServerLevel level, Piece p) {
        for (BlockPos pos : PieceIndex.blocksOf(p)) {
            if (!fr.heraliz.noyau.api.Troncons.charge(level, pos)) {
                return false;
            }
        }
        return true;
    }

    /** World-space bounding box of the piece's collision shape (closed state) in the blocks it fills. */
    public static AABB bounds(Piece p) {
        AABB box = null;
        for (AABB b : PlacementRules.worldBoxes(p.key(), PieceIndex.blocksOf(p))) {
            box = box == null ? b : box.minmax(b);
        }
        return box == null ? new AABB(p.centreBlock()) : box;
    }

    @Nullable
    public static Building buildingOf(ServerLevel level, Piece p) {
        return store(level).index.building(p.buildingId);
    }

    @Nullable
    public static Claim claimOf(ServerLevel level, @Nullable Building b) {
        if (b == null || b.claimAnchor == null) {
            return null;
        }
        return ClaimManager.getByAnchor(level, b.claimAnchor);
    }

    // ------------------------------------------------------------------ permissions

    public static boolean isMember(ServerLevel level, Player player, @Nullable Claim claim, ClanAccess.Action action) {
        return claim != null && isMember(level, player, claim.groupId(), action);
    }

    /**
     * Whether the player may do {@code action} for the group: one of its members or, with HeraliZ Clans, a member of
     * its owner's clan holding the matching BASE_* permission ({@link ClanAccess}).
     */
    public static boolean isMember(ServerLevel level, Player player, @Nullable UUID groupId, ClanAccess.Action action) {
        if (groupId == null) {
            return false;
        }
        Group g = GroupData.get(level.getServer()).getById(groupId);
        return ClanAccess.allows(g, player.getUUID(), action);
    }

    /**
     * Group whose members control a building's doors and may demolish it: the claim's group, else the group that
     * claimed it last (the claim was destroyed), else null (never claimed).
     */
    @Nullable
    public static UUID controllingGroup(ServerLevel level, @Nullable Building b) {
        Claim c = claimOf(level, b);
        if (c != null) {
            return c.groupId();
        }
        // HeraliZ (1.16.0) : le groupe qui l'a tenue a disparu (clan dissous) : la base est à tout le monde
        if (b == null || b.ownerGroup == null || GroupData.get(level.getServer()).getById(b.ownerGroup) == null) {
            return null;
        }
        return b.ownerGroup;
    }

    /**
     * Building privilege over an existing piece: claim members, or anyone when the building has no claim. HeraliZ (15/11) :
     * except a base whose Claim Block was destroyed in a raid, kept 24 h for its clan ({@code ArmoiresPerdues}) : its
     * members only (no more windows and bars taken out with the hammer by anyone).
     */
    public static boolean hasPrivilege(ServerLevel level, Player player, Piece p) {
        if (player.getAbilities().instabuild) {
            return true;
        }
        Building b = buildingOf(level, p);
        Claim c = claimOf(level, b);
        if (c == null) {
            c = ClaimManager.getAt(level, p.centreBlock());
            if (c == null) {
                UUID reserve = fr.heraliz.crac.heraliz.ArmoiresPerdues.groupeReserve(level, b);
                return reserve == null || isMember(level, player, reserve, ClanAccess.Action.BUILD);
            }
            return isMember(level, player, c, ClanAccess.Action.BUILD);
        }
        return isMember(level, player, c, ClanAccess.Action.BUILD);
    }

    /**
     * HeraliZ (23/12, audit) : une pièce que personne n'a jamais revendiquée (la première fondation d'un autre) restée dans
     * la zone d'une armoire dont le joueur peut construire la base : il la démolit quand il veut, sans délai. Rien d'autre
     * ne la casserait (seul le C4 abîme une pièce) et elle empêche de bâtir à sa place jusqu'à ce qu'elle s'use.
     */
    public static boolean intruse(ServerLevel level, Player player, Piece p) {
        Building b = buildingOf(level, p);
        return b != null && b.ownerGroup == null && claimOf(level, b) == null
            && isMember(level, player, ClaimManager.getAt(level, p.centreBlock()), ClanAccess.Action.BUILD);
    }

    /** Whether one of the piece's collision boxes in {@code blocks} is within reach of the player's eyes. */
    private static boolean inReach(Player player, PieceKey key, List<BlockPos> blocks) {
        if (player.getAbilities().instabuild) {
            return true;
        }
        double reach = BuildConfig.reach.get() + 1.0;
        Vec3 eye = player.getEyePosition();
        for (AABB box : PlacementRules.worldBoxes(key, blocks)) {
            if (box.inflate(0.5).distanceToSqr(eye) <= reach * reach) {
                return true;
            }
        }
        return false;
    }

    public static boolean inReach(Player player, Piece p) {
        return inReach(player, p.key(), PieceIndex.blocksOf(p));
    }

    /**
     * Amélioration au marteau (HeraliZ, 27/10) : yeux à {@code upgradeReach} blocs au plus du point le plus proche de la
     * pièce (avant : la portée de pose, 8 blocs, plus 1,5 bloc de marge). Petite marge pour le retard du réseau.
     */
    public static boolean inUpgradeReach(Player player, Piece p) {
        return player.getAbilities().instabuild
            || PlacementRules.distanceYeux(player.getEyePosition(), p.key(), PieceIndex.blocksOf(p)) <= BuildConfig.upgradeReach.get() + 0.3;
    }

    /** {@code upgradeReach} lisible (« 4 », « 4.5 ») pour les messages. */
    public static String upgradeReachText() {
        double r = BuildConfig.upgradeReach.get();
        return r == Math.rint(r) ? String.valueOf((long) r) : String.valueOf(r);
    }

    /**
     * Vanilla protections that the placement packet skips (it is not a vanilla block use): build height, spawn
     * protection and the world border, for every block of the piece. Null when allowed.
     */
    @Nullable
    private static String worldProblem(ServerLevel level, ServerPlayer player, PieceKey key, PlacementRules.Plan plan) {
        for (BlockPos pos : plan.blocks()) {
            if (level.isOutsideBuildHeight(pos)) {
                return "crac.build.height";
            }
            if (!level.mayInteract(player, pos)) {
                return "crac.build.cannot_here";
            }
        }
        return null;
    }

    /** Claim rules on top of the grid rules; null when allowed. */
    @Nullable
    private static String privilegeProblem(ServerLevel level, ServerPlayer player, PieceKey key, PlacementRules.Plan plan) {
        StructureStore store = store(level);
        Map<BlockPos, Claim> claims = new HashMap<>();
        List<BlockPos> blocks = plan.blocks();
        for (BlockPos pos : blocks) {
            Claim c = ClaimManager.getAt(level, pos);
            if (c != null) {
                claims.put(c.anchor(), c);
            }
        }
        boolean creative = player.getAbilities().instabuild;
        // HeraliZ (15/11) : zone d'une base dont l'armoire a sauté pendant un raid : 24 h, seul son clan y construit (un
        // bâtiment d'un autre posé dedans l'empêcherait de reposer son armoire)
        if (claims.isEmpty() && !creative) {
            String reservee = fr.heraliz.crac.heraliz.ArmoiresPerdues.refusConstruction(level, player, blocks);
            if (reservee != null) {
                return reservee;
            }
        }
        if (plan.buildingId() == PlacementRules.NEW_BUILDING) {
            return claims.isEmpty() || creative ? null : "crac.build.no_new_in_claim";
        }
        Building b = store.index.building(plan.buildingId());
        Claim own = claimOf(level, b);
        if (own != null) {
            if (!creative && !isMember(level, player, own, ClanAccess.Action.BUILD)) {
                return "crac.build.not_yours";
            }
            // HeraliZ (11/11) : jusqu'au bord dessiné de la zone ; un mur posé sur ce bord est dedans (Claim.tientPiece)
            if (!own.tientPiece(key, blocks)) {
                return "crac.build.outside_zone";
            }
            if (claims.size() > 1 || (claims.size() == 1 && !claims.containsKey(own.anchor()))) {
                return "crac.build.too_close";
            }
            if (!creative && Config.raidBlockBuilding.get() && RaidBlockManager.isRaidBlocked(level, own.groupId())) {
                return "crac.build.raid_blocked";
            }
            return null;
        }
        if (!claims.isEmpty() && !creative) {
            // HeraliZ (03/11, demande du propriétaire) : un bâtiment sans claim dans les claims de son propre clan est une
            // partie de sa base coupée de l'armoire (C4, fondation détruite), pas « le claim d'un autre groupe »
            for (Claim c : claims.values()) {
                if (!isMember(level, player, c, ClanAccess.Action.BUILD)) {
                    return "crac.build.foreign_claim";
                }
            }
            return "crac.build.partie_coupee";
        }
        // protectOutsideClaims: outside a claim only the first foundation (the Claim Block's seat) may be placed
        boolean limited = Config.protectOutsideClaims.get() || b != null && b.pieces.size() >= BuildConfig.maxPiecesWithoutClaim.get();
        // HeraliZ : la cabane du tutoriel des bases se bâtit avant son Claim Block
        if (b != null && limited && !creative && !fr.heraliz.crac.bases.Tutoriel.sansClaimPermis(player, b)) {
            return "crac.build.claim_first";
        }
        return null;
    }

    // ------------------------------------------------------------------ placement

    /** Refusal while the store stands in for building data of an older version (§7.6). */
    private static final String OLD_DATA = "crac.build.old_data";

    public static Outcome place(ServerLevel level, ServerPlayer player, PieceKey key) {
        StructureStore store = store(level);
        if (store.holdsOldData()) {
            return Outcome.fail(OLD_DATA);
        }
        if (key.kind().isRetired()) {
            // toits retirés de la construction (26/10) : ceux déjà posés restent, plus aucun nouveau
            return Outcome.fail("crac.build.retired");
        }
        Component heraliz = Heraliz.buildProblem(player);
        if (heraliz != null) {
            return Outcome.fail(heraliz);
        }
        // HeraliZ (03/11, demande du propriétaire) : plus de règle « carré toujours droit » (31/10) : comme dans Rust, un
        // carré se pose contre chacun des 3 côtés d'une fondation triangle, tourné comme ce côté
        PlacementRules.Plan plan = PlacementRules.check(store.index, new LevelEnv(level, player), key, BuildConfig.stability(), BuildConfig.foundationMaxHeight.get());
        if (!plan.ok()) {
            return Outcome.fail(plan.result().message);
        }
        if (!inReach(player, key, plan.blocks())) {
            return Outcome.fail("crac.build.too_far");
        }
        String deny = worldProblem(level, player, key, plan);
        if (deny == null) {
            deny = privilegeProblem(level, player, key, plan);
        }
        if (deny != null) {
            return Outcome.fail(deny);
        }
        Component zone = zoneInterdite(level, player, key, plan);
        if (zone != null) {
            return Outcome.fail(zone);
        }
        // HeraliZ : pendant le tutoriel des bases, seulement les pièces de l'étape, contre la cabane
        Component tuto = fr.heraliz.crac.bases.Tutoriel.refusPiece(player, key, plan.buildingId());
        if (tuto != null) {
            return Outcome.fail(tuto);
        }
        List<BuildCost> cost = Costs.place(key.kind());
        if (!Costs.has(player, cost)) {
            return Outcome.fail(Component.translatable("crac.build.need", Costs.describe(cost)));
        }
        Costs.take(player, cost);
        monter(player, key, plan);
        Piece p = commit(level, store, key, plan, Tier.TWIG, player.getUUID());
        playPlace(level, p);
        fr.heraliz.crac.bases.Tutoriel.piecePosee(player, p);
        return Outcome.ok(p);
    }

    /**
     * Le joueur se tient à la place de la fondation qu'il pose : il monte dessus (24/12, demande du propriétaire : « construire simplement »). Avant que les blocs
     * n'arrivent chez lui, sinon il serait un instant dans la dalle ; seule sa hauteur change, il garde son regard et son élan. La place au-dessus de lui est
     * déjà vérifiée ({@code LevelEnv.monte}).
     */
    private static void monter(ServerPlayer player, PieceKey key, PlacementRules.Plan plan) {
        if (!key.kind().isFoundation()) {
            return;
        }
        double haut = PlacementRules.plancher(key);
        for (net.minecraft.world.phys.AABB box : PlacementRules.worldBoxes(key, plan.blocks())) {
            if (player.getY() < haut && player.getBoundingBox().intersects(box)) {
                player.connection.teleport(player.getX(), haut, player.getZ(), player.getYRot(), player.getXRot(), java.util.EnumSet.of(
                    net.minecraft.world.entity.RelativeMovement.X, net.minecraft.world.entity.RelativeMovement.Z,
                    net.minecraft.world.entity.RelativeMovement.X_ROT, net.minecraft.world.entity.RelativeMovement.Y_ROT));
                player.resetFallDistance();
                return;
            }
        }
    }

    /** HeraliZ (1.16.0) : zones où l'on ne construit pas sur la carte (villes, loot, rails, neige…) ; null quand c'est permis. */
    @Nullable
    private static Component zoneInterdite(ServerLevel level, ServerPlayer player, PieceKey key, PlacementRules.Plan plan) {
        Component zone = fr.heraliz.crac.heraliz.ZonesConstruction.refus(level, BlockPos.containing(key.centreWorld()), player);
        for (int i = 0; zone == null && i < plan.blocks().size(); i++) {
            zone = fr.heraliz.crac.heraliz.ZonesConstruction.refus(level, plan.blocks().get(i), player);
        }
        return zone;
    }

    /**
     * Place without claim, reach or cost checks (admin tools, tests). Grid rules still apply, and nothing is built while
     * the store stands in for older building data (it would never be saved).
     */
    public static Outcome placeAdmin(ServerLevel level, PieceKey key, Tier tier, UUID owner) {
        StructureStore store = store(level);
        if (store.holdsOldData()) {
            return Outcome.fail(OLD_DATA);
        }
        PlacementRules.Plan plan = PlacementRules.check(store.index, new LevelEnv(level), key, BuildConfig.stability(), BuildConfig.foundationMaxHeight.get());
        if (!plan.ok()) {
            return Outcome.fail(plan.result().message);
        }
        return Outcome.ok(commit(level, store, key, plan, tier, owner));
    }

    private static Piece commit(ServerLevel level, StructureStore store, PieceKey key, PlacementRules.Plan plan, Tier tier, UUID owner) {
        Building b = plan.buildingId() == PlacementRules.NEW_BUILDING ? store.newBuilding(key.origin()) : store.index.building(plan.buildingId());
        long now = level.getGameTime();
        Piece p = new Piece(store.newPieceId(), key, b.id, tier, BuildConfig.maxHp(tier, key.kind()), owner, now, plan.skirt());
        p.blocks = plan.blocks();
        p.stability = plan.stability();
        p.solidite = plan.solidite();
        store.index.addWithBlocks(p);
        p.variant = Variants.of(store.index, p);
        if (plan.buildingId() != PlacementRules.NEW_BUILDING) {
            // a new support can raise pieces already standing (a wall put under a cantilevered floor)
            Stability.recompute(store.index, store.piecesOf(b), BuildConfig.stability());
        }
        store.setDirty();
        writeBlocks(level, store, p);
        updateVariantsAround(level, store, p);
        return p;
    }

    /** Admin: change a piece's tier without cost. */
    public static void setTier(ServerLevel level, Piece p, Tier tier) {
        p.tier = tier;
        p.maxHp = BuildConfig.maxHp(tier, p.kind());
        p.hp = p.maxHp;
        p.modifiedAt = level.getGameTime();
        tierChanged(level, store(level), p);
    }

    /**
     * Pushes a piece whose tier changed: its own variant first (corner posts go to the highest tier, §6.5), then its
     * neighbours'.
     */
    private static void tierChanged(ServerLevel level, StructureStore store, Piece p) {
        p.variant = Variants.of(store.index, p);
        refresh(level, p);
        updateVariantsAround(level, store, p);
    }

    // ------------------------------------------------------------------ block sync

    // Updates of existing pieces skip positions in unloaded chunks instead of loading them: the block entity of such a
    // position checks itself against the store when its chunk loads again (see StructureIntegrity). A new piece is
    // written everywhere (loading the chunk if needed): a block that is never written would count as vanished.

    private static void writeBlocks(ServerLevel level, StructureStore store, Piece p) {
        StructureBlock block = ModBlocks.STRUCTURE.get();
        for (BlockPos pos : PieceIndex.blocksOf(p)) {
            BlockState cur = level.getBlockState(pos);
            boolean entaille = p.kind().isFoundation() && !Sols.libre(cur) && Sols.naturel(cur);
            boolean couche = Sols.couche(cur) || entaille;
            BlockState dessus = entaille && pos.getY() == PlacementRules.hautDalle(p.key()) ? oterDessus(level, pos.above()) : null;
            if (!(cur.getBlock() instanceof StructureBlock)) {
                internalEdits++;
                try {
                    level.setBlock(pos, block.defaultBlockState(), Block.UPDATE_ALL);
                } finally {
                    internalEdits--;
                }
            }
            if (level.getBlockEntity(pos) instanceof StructureBlockEntity be) {
                if (couche) {
                    be.garderSol(cur);   // HeraliZ (24/12) : la couche de sol, ou le terrain entaillé, revient quand la case se vide
                    be.garderDessus(dessus);
                }
                be.setOccupants(withOccupant(be.occupants(), Occupant.of(p)));
                syncFaces(level, pos, be);
            }
        }
        if (p.kind().isFoundation()) {
            oterSouchesAutour(level, p);
            oterFourres(level, p);
        }
    }

    /** Hauteur dégagée au-dessus d'une fondation : celle d'un mur, et du plus grand des fourrés. */
    private static final int HAUT_FOURRE = 3;

    /**
     * Un fourré enraciné à côté passe ses branches au-dessus de la fondation, et quelques-uns sont plantés l'un sur l'autre (26/12) : il en restait dans la
     * base. Toute case de fourré au-dessus de la fondation s'en va, et le reste de la plante tombe avec elle.
     */
    private static void oterFourres(ServerLevel level, Piece p) {
        int haut = PlacementRules.hautDalle(p.key());
        for (BlockPos pos : PieceIndex.blocksOf(p)) {
            if (pos.getY() != haut) {
                continue;
            }
            for (int k = 1; k <= HAUT_FOURRE; k++) {
                BlockPos n = pos.above(k);
                if (Sols.buisson(level.getBlockState(n))) {
                    setBlockInternal(level, n, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
                }
            }
        }
    }

    /**
     * Une souche est plus large que sa case (jusqu'à trois blocs pour un géant) : celle d'un arbre abattu juste à côté d'une fondation entrerait dans la pièce.
     * Elle s'en va ; l'arbre repousse ailleurs (HeraliZ Récolte garde sa fiche).
     */
    private static void oterSouchesAutour(ServerLevel level, Piece p) {
        int haut = PlacementRules.hautDalle(p.key());
        for (BlockPos pos : PieceIndex.blocksOf(p)) {
            if (pos.getY() != haut) {
                continue;
            }
            for (BlockPos n : BlockPos.betweenClosed(pos.offset(-1, -1, -1), pos.offset(1, 2, 1))) {
                if (fr.heraliz.noyau.api.Troncons.charge(level, n) && Sols.soucheAbattue(level.getBlockState(n))) {
                    setBlockInternal(level, n.immutable(), Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL | Block.UPDATE_MOVE_BY_PISTON);
                }
            }
        }
    }

    /**
     * Ce qui est posé sur le terrain qu'une fondation entaille : une couche s'en va (gardée, elle revient) ; une plante tombe toute seule ; une souche ou un
     * buisson s'en va pour de bon, sans que HeraliZ Récolte y voie un arbre retiré par le staff (drapeau « déplacé ») : il repousse ailleurs.
     */
    @Nullable
    private static BlockState oterDessus(ServerLevel level, BlockPos pos) {
        BlockState s = level.getBlockState(pos);
        if (Sols.souche(s) || Sols.buisson(s)) {
            setBlockInternal(level, pos, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL | (Sols.souche(s) ? Block.UPDATE_MOVE_BY_PISTON : 0));
            return null;
        }
        if (!Sols.couche(s)) {
            return null;
        }
        setBlockInternal(level, pos, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
        return s;
    }

    /** La case d'une base se vide : sa couche de sol ou son terrain revient (24/12), avec ce qui était posé dessus, sinon de l'air. */
    static void rendre(ServerLevel level, BlockPos pos, StructureBlockEntity be) {
        BlockState dessus = be.solDessus();
        setBlockInternal(level, pos, be.reste(), Block.UPDATE_ALL);
        if (dessus != null) {
            rendreDessus(level, pos.above(), dessus);
        }
    }

    /** Faux : un objet posé sur le plancher est encore là (il s'en va juste après sa fondation), à refaire ({@link StructureIntegrity#queueDessus}). */
    static boolean rendreDessus(ServerLevel level, BlockPos haut, BlockState dessus) {
        if (!fr.heraliz.noyau.api.Troncons.charge(level, haut)) {
            return true;
        }
        if (level.getBlockEntity(haut) instanceof StructureBlockEntity mur) {
            if (mur.sol() == null) {
                mur.garderSol(dessus);   // le pied d'un mur est encore là : elle revient avec lui
            }
        } else if (Sols.libre(level.getBlockState(haut))) {
            setBlockInternal(level, haut, dessus, Block.UPDATE_ALL);
        } else {
            StructureIntegrity.queueDessus(level, haut, dessus);
            return false;
        }
        return true;
    }

    /** The list with {@code o} replacing the entry of the same piece in place (stable order), or appended. */
    static List<Occupant> withOccupant(List<Occupant> list, Occupant o) {
        List<Occupant> out = new ArrayList<>(list.size() + 1);
        boolean done = false;
        for (Occupant cur : list) {
            if (cur.pieceId() == o.pieceId()) {
                if (!done) {
                    out.add(o);
                    done = true;
                }
            } else {
                out.add(cur);
            }
        }
        if (!done) {
            out.add(o);
        }
        return out;
    }

    private static void eraseBlocks(ServerLevel level, Piece p) {
        for (BlockPos pos : PieceIndex.blocksOf(p)) {
            if (!fr.heraliz.noyau.api.Troncons.charge(level, pos)) continue;
            // a structure block being replaced (onBlockGone) already holds the new block: leave it alone
            if (!(level.getBlockState(pos).getBlock() instanceof StructureBlock)) continue;
            if (level.getBlockEntity(pos) instanceof StructureBlockEntity be) {
                List<Occupant> list = new ArrayList<>(be.occupants());
                list.removeIf(o -> o.pieceId() == p.id);
                if (list.isEmpty()) {
                    rendre(level, pos, be);
                } else {
                    be.setOccupants(list);
                    syncFaces(level, pos, be);
                }
            }
        }
    }

    /**
     * Un objet adossé (armoire, caisse en métal) a quitté {@code pos} (HeraliZ, 26/10) : chaque mur qui lui avait laissé
     * la moitié intérieure de cette case (règle d'enfouissement de {@link PlacementRules#check}) la reprend, si la case est
     * libre et que personne n'y est. Sinon la moitié extérieure du mur continue de fermer le bord, comme avant.
     */
    public static void reboucher(ServerLevel level, BlockPos pos) {
        if (!fr.heraliz.noyau.api.Troncons.charge(level, pos) || !new LevelEnv(level).isFree(pos)) {
            return;
        }
        StructureStore store = store(level);
        for (Piece p : new ArrayList<>(store.index.near(null, new AABB(pos)))) {
            if (!p.kind().isWall() || p.blocks.contains(pos) || !PieceSolids.collisionBlocks(p.key()).contains(pos)) {
                continue;
            }
            boolean occupe = false;
            for (AABB box : PlacementRules.worldBoxes(p.key(), List.of(pos))) {
                occupe |= new LevelEnv(level).entityIn(box);
            }
            if (occupe || !new LevelEnv(level).isFree(pos) && !(level.getBlockState(pos).getBlock() instanceof StructureBlock)) {
                continue;
            }
            store.index.removeWithBlocks(p);
            List<BlockPos> blocks = new ArrayList<>(p.blocks);
            blocks.add(pos.immutable());
            blocks.sort(PieceSolids.ORDER);
            p.blocks = List.copyOf(blocks);
            store.index.addWithBlocks(p);
            store.setDirty();
            writeBlocks(level, store, p);
        }
    }

    /**
     * Une caisse se pose dans la case de mur {@code pos} (HeraliZ, 31/10, {@code Adosse.dansMur}) : l'inverse de
     * {@link #reboucher}. La case ne doit tenir que des murs droits sans porte qui l'ont écrite ; chacun la laisse si la règle
     * d'enfouissement de {@link PlacementRules#check} le permet (sa moitié de l'autre côté du bord est écrite et ferme le
     * mur) : c'est l'état exact d'un mur posé après la caisse. La case est retirée de leurs blocs (gardé avec la pièce),
     * puis vidée sans compter comme une pièce perdue ({@link #onBlockGone}) ni comme une pose du joueur (pas de cliché de
     * bloc de Forge : la pose de la caisse, elle, en est un). Le mur la reprend au tick suivant si rien ne s'y est posé
     * ({@link StructureIntegrity#queueRefill}). Faux si rien n'a changé.
     */
    public static boolean ceder(ServerLevel level, BlockPos pos) {
        if (!fr.heraliz.noyau.api.Troncons.charge(level, pos) || !(level.getBlockState(pos).getBlock() instanceof StructureBlock)
            || level.getBlockEntity(pos) instanceof StructureBlockEntity avecSol && avecSol.sol() != null) {
            return false;   // 24/12 : au pied d'un mur contre une pente, la case garde aussi la couche de sol : jamais cédée
        }
        StructureStore store = store(level);
        List<Piece> occ = new ArrayList<>(store.index.occupants(pos));
        if (occ.isEmpty()) {
            return false;
        }
        for (Piece p : occ) {
            if (!p.kind().isWall() || p.kind().isPassage() || p.key().orient() % 3 != 0 || !p.blocks.contains(pos)) {
                return false;
            }
            LongSet ecrits = new LongOpenHashSet();
            for (BlockPos b : p.blocks) {
                if (!b.equals(pos)) {
                    ecrits.add(b.asLong());
                }
            }
            if (!PlacementRules.mayBury(p.key(), pos, b -> ecrits.contains(b.asLong()))) {
                return false;
            }
        }
        for (Piece p : occ) {
            store.index.removeWithBlocks(p);
            List<BlockPos> blocks = new ArrayList<>(p.blocks);
            blocks.remove(pos);
            p.blocks = List.copyOf(blocks);
            store.index.addWithBlocks(p);
        }
        store.setDirty();
        boolean cliches = level.captureBlockSnapshots;
        level.captureBlockSnapshots = false;
        try {
            setBlockInternal(level, pos, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL);
        } finally {
            level.captureBlockSnapshots = cliches;
        }
        StructureIntegrity.queueRefill(level, pos);
        return true;
    }

    /** Push a piece's new tier / state / variant / damage to the blocks it occupies. */
    public static void refresh(ServerLevel level, Piece p) {
        StructureStore store = store(level);
        Occupant occ = Occupant.of(p);
        for (BlockPos pos : PieceIndex.blocksOf(p)) {
            if (!fr.heraliz.noyau.api.Troncons.charge(level, pos)) continue;
            if (level.getBlockEntity(pos) instanceof StructureBlockEntity be) {
                be.setOccupants(withOccupant(be.occupants(), occ));
                syncFaces(level, pos, be);
            }
        }
        store.setDirty();
    }

    static void syncFaces(ServerLevel level, BlockPos pos, StructureBlockEntity be) {
        if (!fr.heraliz.noyau.api.Troncons.charge(level, pos)) {
            return;
        }
        BlockState cur = level.getBlockState(pos);
        if (cur.getBlock() instanceof StructureBlock block) {
            BlockState want = block.withFaces(be.facesPleines());
            if (want != cur) {
                internalEdits++;
                try {
                    level.setBlock(pos, want, Block.UPDATE_CLIENTS);
                } finally {
                    internalEdits--;
                }
            }
        }
    }

    /**
     * Refreshes the neighbours whose variant depends on {@code changed} (added, removed, upgraded): walls sharing a
     * vertex with a wall (corner posts), roofs of the building at the same h sharing a vertex with a roof (§6.5).
     * {@code changed} itself is skipped: its caller has just computed its variant.
     */
    private static void updateVariantsAround(ServerLevel level, StructureStore store, Piece changed) {
        PieceKey key = changed.key();
        List<Piece> affected;
        if (key.kind().isRoof()) {
            affected = Variants.roofsAround(store.index, key, changed.buildingId);
        } else if (key.kind().isWall()) {
            // corner posts of the walls around, and the ramps whose join this wall cuts (HeraliZ, 26/10)
            affected = new ArrayList<>(Variants.wallsAround(store.index, key));
            affected.addAll(Variants.rampsAround(store.index, key));
        } else if (key.kind().isRamp()) {
            affected = new ArrayList<>(Variants.rampsAround(store.index, key));
        } else {
            affected = new ArrayList<>();
        }
        // half walls this piece rests on: their height follows (HeraliZ, 26/10)
        for (Piece w : Variants.halfWallsUnder(store.index, key)) {
            if (!affected.contains(w)) affected.add(w);
        }
        for (Piece a : affected) {
            if (a.id == changed.id) continue;
            long v = Variants.of(store.index, a);
            if (v != a.variant) {
                a.variant = v;
                refresh(level, a);
            }
        }
    }

    // ------------------------------------------------------------------ removal, collapse, split

    public static void remove(ServerLevel level, Piece piece, Cause cause) {
        StructureStore store = store(level);
        if (store.index.piece(piece.id) == null) {
            return;
        }
        removeBatch(level, store, List.of(piece), cause, 0);
    }

    /**
     * HeraliZ (23/12, audit des lenteurs) : retire plusieurs pièces ensemble (usure d'une base abandonnée, base effacée) : un
     * seul calcul de stabilité et un seul découpage par bâtiment au lieu d'un par pièce (base de 800 pièces : 20 à 30 fois
     * moins long). Celles qui ne tiennent plus tombent comme avant. Rend le nombre de pièces retirées, sans celles-là.
     */
    public static int removeAll(ServerLevel level, java.util.Collection<Piece> pieces, Cause cause) {
        StructureStore store = store(level);
        List<Piece> lot = new ArrayList<>(pieces.size());
        for (Piece p : pieces) {
            if (store.index.piece(p.id) == p) {
                lot.add(p);
            }
        }
        if (!lot.isEmpty()) {
            removeBatch(level, store, lot, cause, 0);
        }
        return lot.size();
    }

    /**
     * HeraliZ (18/11) : pièces retirées par la démolition en cours, elle et celles qui tombent avec elle (null : pas de
     * relevé). Fil du serveur seulement.
     */
    @Nullable
    private static List<Piece> retirees;

    private static void removeBatch(ServerLevel level, StructureStore store, List<Piece> batch, Cause cause, int depth) {
        LongSet touchedBuildings = new LongOpenHashSet();
        for (Piece p : batch) {
            if (store.index.piece(p.id) == null) continue;
            if (retirees != null) retirees.add(p);
            touchedBuildings.add(p.buildingId);
            playDestroy(level, p, cause);
            store.index.removeWithBlocks(p);
            eraseBlocks(level, p);
            if (p.kind().isSurface()) {
                dropResting(level, p);
            }
        }
        for (Piece p : batch) {
            updateVariantsAround(level, store, p);
        }
        store.setDirty();
        Stability.Params params = BuildConfig.stability();
        for (long bid : touchedBuildings) {
            Building b = store.index.building(bid);
            if (b == null) continue;
            List<Piece> rest = store.piecesOf(b);
            if (rest.isEmpty()) {
                store.index.removeBuilding(bid);
                continue;
            }
            // with entries kept unread, only what this removal cut off falls (see StructureIntegrity.collapseUnsupported)
            List<Piece> fallen = Stability.recomputeFallen(store.index, rest, params, !store.isComplete());
            if (!fallen.isEmpty() && depth < 64) {
                removeBatch(level, store, fallen, Cause.COLLAPSE, depth + 1);
            } else {
                split(level, store, b);
            }
        }
    }

    /**
     * Things standing on a surface that just disappeared fall with it (loot spills, like Rust deployables): every
     * placable or Claim Block resting on the top of one of its blocks that no longer holds blocks by the placable rule
     * (rule 14: a structure block only while foundations or floors flush with its top cover it,
     * {@link PlacableSupport#holdsWhatStandsOn}). Roofs included: a merged roof's plateau can be flush with a block top,
     * and what stood there (placed before that rule, or with {@code placablesNeedSupport} off) falls with it.
     */
    private static void dropResting(ServerLevel level, Piece surface) {
        for (BlockPos below : PieceIndex.blocksOf(surface)) {
            BlockPos pos = below.above();
            if (!fr.heraliz.noyau.api.Troncons.charge(level, pos)) continue;
            BlockState s = level.getBlockState(pos);
            // (28/10) un coffre descendu sur un plancher à mi-bloc (Adosse.BAS) reste tant que ce plancher le porte
            // HeraliZ (03/11) : le sol doit rester sous toute la forme de l'objet (PlacableSupport)
            if (!PlacableSet.canPlace(level, s.getBlock()) || PlacableSupport.holdsWhatStandsOn(level, below, pos, s)
                && !fr.heraliz.crac.block.Adosse.bas(s) || fr.heraliz.crac.block.Adosse.bas(s) && PlacableSupport.isSupported(level, pos, s)) continue;
            // a damaged placable keeps its HP in the item it drops, the Claim Block drops nothing
            PlacableChutes.fall(level, pos, s);
            PlacableChutes.dropUnsupportedAbove(level, pos);
        }
    }

    /**
     * After a removal, pieces cut off from the part holding the claim become a separate, unclaimed building. HeraliZ (23/12,
     * audit) : sauf dans une base tenue par un clan (son armoire est posée, ou a sauté en raid depuis moins de 24 h) : elle
     * garde toutes ses pièces, même un bout dont la fondation du milieu a sauté. Avant, ce bout devenait pour toujours un
     * autre bâtiment : la fondation manquante était refusée (« Relierait deux bâtiments différents »), on ne pouvait ni
     * construire dessus ni le démolir. Comme dans Rust, reposer la fondation recolle la base.
     */
    private static void split(ServerLevel level, StructureStore store, Building b) {
        if (claimOf(level, b) != null || fr.heraliz.crac.heraliz.ArmoiresPerdues.groupeReserve(level, b) != null) return;
        List<Piece> pieces = store.piecesOf(b);
        if (pieces.size() <= 1) return;
        Long2ObjectOpenHashMap<List<Piece>> adj = new Long2ObjectOpenHashMap<>();
        for (Piece p : pieces) {
            for (Supports.Support s : Supports.of(store.index, p.key())) {
                if (s.piece().buildingId != b.id) continue;
                adj.computeIfAbsent(p.id, k -> new ArrayList<>()).add(s.piece());
                adj.computeIfAbsent(s.piece().id, k -> new ArrayList<>()).add(p);
            }
            if (p.kind().isFoundation()) {
                for (Piece n : Topology.foundationsSharingEdge(store.index, p.key())) {
                    if (n.buildingId != b.id) continue;
                    adj.computeIfAbsent(p.id, k -> new ArrayList<>()).add(n);
                }
            }
        }
        // the part holding the Claim Block's seat keeps the building (and its claim)
        Piece root = b.claimSeat != Building.NO_SEAT ? store.index.piece(b.claimSeat) : null;
        if (root == null || root.buildingId != b.id) {
            root = pieces.get(0);
        }
        LongSet reached = new LongOpenHashSet();
        ArrayDeque<Piece> queue = new ArrayDeque<>();
        queue.add(root);
        reached.add(root.id);
        while (!queue.isEmpty()) {
            Piece cur = queue.poll();
            for (Piece n : adj.getOrDefault(cur.id, List.of())) {
                if (reached.add(n.id)) {
                    queue.add(n);
                }
            }
        }
        if (reached.size() == pieces.size()) return;
        // every other component becomes its own building on the same grid
        LongSet assigned = new LongOpenHashSet(reached);
        for (Piece start : pieces) {
            if (assigned.contains(start.id)) continue;
            Building nb = store.newBuilding(b.origin);
            nb.ownerGroup = b.ownerGroup;
            ArrayDeque<Piece> q = new ArrayDeque<>();
            q.add(start);
            assigned.add(start.id);
            List<Piece> comp = new ArrayList<>();
            while (!q.isEmpty()) {
                Piece cur = q.poll();
                comp.add(cur);
                for (Piece n : adj.getOrDefault(cur.id, List.of())) {
                    if (assigned.add(n.id)) q.add(n);
                }
            }
            for (Piece p : comp) {
                store.index.removePiece(p);
                p.buildingId = nb.id;
                store.index.addPiece(p);
                refresh(level, p);
            }
        }
    }

    // ------------------------------------------------------------------ health

    /** Damage the piece at a block; returns false when there is none. */
    public static boolean damageAt(ServerLevel level, BlockPos pos, int amount) {
        Piece p = pieceAt(level, pos);
        if (p == null) {
            return false;
        }
        damage(level, p, amount, true);
        return true;
    }

    /**
     * Take health off a piece; at 0 it is destroyed and whatever it carried collapses. {@code raid} is for player
     * attacks (explosives): it starts the raid block of the claim. Mobs and decay pass false.
     */
    public static void damage(ServerLevel level, Piece p, int amount, boolean raid) {
        damage(level, p, amount, raid, Cause.DESTROYED);
    }

    /** Saison des clans : la base de la pièce n'est pas raidable en ce moment (hors Purge, ou base trop récente). */
    private static boolean purgeProtege(ServerLevel level, Piece p) {
        Claim c = claimOf(level, buildingOf(level, p));
        return c != null && fr.heraliz.crac.heraliz.Purge.raidInterdit(level.getServer(), c.groupId());
    }

    public static void damage(ServerLevel level, Piece p, int amount, boolean raid, Cause cause) {
        if (amount <= 0 || store(level).index.piece(p.id) == null) {
            return;
        }
        // base d'un nouveau joueur encore protégée (monde des bases, 1.5.0) : ni raid ni usure
        if (fr.heraliz.crac.bases.Protections.pieceProtegee(level, p, cause)) {
            return;
        }
        // saison des clans : hors Purge (ou base trop récente), une attaque ne fait rien aux pièces d'une base
        if (raid && fr.heraliz.crac.heraliz.Purge.systeme() && purgeProtege(level, p)) {
            return;
        }
        int stage = p.crackStage();
        p.hp -= amount;
        store(level).setDirty();
        if (raid) {
            Building b = buildingOf(level, p);
            RaidBlockManager.trigger(level, b != null && b.claimAnchor != null ? b.claimAnchor : p.centreBlock());
        }
        if (p.hp <= 0) {
            remove(level, p, cause);
        } else if (p.crackStage() != stage) {
            refresh(level, p);
        }
    }

    public static void heal(ServerLevel level, Piece p, int amount) {
        if (amount <= 0 || p.hp >= p.maxHp) {
            return;
        }
        int stage = p.crackStage();
        p.hp = Math.min(p.maxHp, p.hp + amount);
        store(level).setDirty();
        if (p.crackStage() != stage) {
            refresh(level, p);
        }
    }

    // ------------------------------------------------------------------ hammer

    public static Outcome upgrade(ServerLevel level, ServerPlayer player, Piece p, Tier target) {
        Component combat = Heraliz.combatProblem(player);
        if (combat != null) return Outcome.fail(combat);
        if (!inUpgradeReach(player, p)) {
            return Outcome.fail(Component.translatable("crac.hammer.trop_loin", upgradeReachText()));
        }
        if (!hasPrivilege(level, player, p)) return Outcome.fail("crac.build.not_yours");
        // also once the claim is gone: destroying the Claim Block or disbanding must not lift the raid block
        Claim c = claimOf(level, buildingOf(level, p));
        if (Config.raidBlockUpgrading.get() && RaidBlockManager.isRaidBlocked(level, c, p.centreBlock()) && !player.getAbilities().instabuild) {
            return Outcome.fail("crac.build.upgrade_raid");
        }
        if (target.ordinal() <= p.tier.ordinal()) {
            return Outcome.fail(Component.translatable("crac.build.already", Component.translatable("tier.crac." + p.tier.id)));
        }
        List<BuildCost> cost = Costs.upgrade(p.kind(), target);
        if (!Costs.has(player, cost)) {
            return Outcome.fail(Component.translatable("crac.build.need", Costs.describe(cost)));
        }
        Costs.take(player, cost);
        int oldMax = Math.max(1, p.maxHp);
        p.tier = target;
        p.maxHp = BuildConfig.maxHp(target, p.kind());
        p.hp = BuildConfig.upgradeHeals.get() ? p.maxHp : Math.max(1, (int) Math.round((double) p.hp / oldMax * p.maxHp));
        p.modifiedAt = level.getGameTime();
        tierChanged(level, store(level), p);
        playUpgrade(level, p);
        return Outcome.ok(p);
    }

    public static Outcome repair(ServerLevel level, ServerPlayer player, Piece p) {
        if (p.hp >= p.maxHp) return Outcome.ok(p);
        Component combat = Heraliz.combatProblem(player);
        if (combat != null) return Outcome.fail(combat);
        if (!inReach(player, p)) return Outcome.fail("crac.build.too_far");
        if (!hasPrivilege(level, player, p)) return Outcome.fail("crac.build.not_yours");
        Claim c = claimOf(level, buildingOf(level, p));
        if (BuildConfig.repairBlockedDuringRaid.get() && RaidBlockManager.isRaidBlocked(level, c, p.centreBlock()) && !player.getAbilities().instabuild) {
            return Outcome.fail("crac.build.repair_raid");
        }
        List<BuildCost> cost = Costs.repair(p.tier);
        if (!Costs.has(player, cost)) {
            return Outcome.fail(Component.translatable("crac.build.need", Costs.describe(cost)));
        }
        Costs.take(player, cost);
        heal(level, p, Math.max(1, (int) Math.round(p.maxHp * BuildConfig.repairPercent.get() / 100.0)));
        level.playSound(null, BlockPos.containing(centre(p)), SoundEvents.ANVIL_USE, SoundSource.BLOCKS, 0.5F, 1.4F);
        return Outcome.ok(p);
    }

    public static Outcome demolish(ServerLevel level, ServerPlayer player, Piece p) {
        boolean creative = player.getAbilities().instabuild;
        // HeraliZ : pendant le tutoriel des bases, une pièce démolie rend ce qu'elle a coûté (le kit est compté)
        boolean tuto = !creative && fr.heraliz.crac.bases.Tutoriel.enCours(player);
        if (!creative) {
            Component combat = Heraliz.combatProblem(player);
            if (combat != null) return Outcome.fail(combat);
            if (!inReach(player, p)) return Outcome.fail("crac.build.too_far");
            UUID group = controllingGroup(level, buildingOf(level, p));
            boolean intruse = intruse(level, player, p);
            boolean allowed = intruse || (group != null ? isMember(level, player, group, ClanAccess.Action.BUILD) : p.owner.equals(player.getUUID()));
            if (!allowed) return Outcome.fail("crac.build.not_yours");
            int window = BuildConfig.demolishWindowSeconds.get();
            if (window >= 0 && !tuto && !intruse && level.getGameTime() - p.modifiedAt > window * 20L) {
                return Outcome.fail(Txt.k("crac.build.demolish_late", window / 60));
            }
            String coupe = coupure(store(level), buildingOf(level, p), p);
            if (coupe != null) {
                return Outcome.fail(coupe);
            }
        }
        List<Piece> tombees = tuto ? new ArrayList<>() : null;
        retirees = tombees;
        try {
            remove(level, p, Cause.DEMOLISH);
        } finally {
            retirees = null;
        }
        if (tuto) {
            // 18/11 (retour du propriétaire : « j'ai démoli une fondation avec 3 murs dessus : les murs sont tombés mais seule
            // la fondation m'a été rendue, je suis bloqué dans le tuto ») : tout ce qui tombe avec elle est rendu aussi
            for (Piece q : tombees) {
                fr.heraliz.crac.bases.Tutoriel.rembourser(player, q);
            }
        }
        return Outcome.ok(p);
    }

    /**
     * HeraliZ (23/12, audit) : la pièce entrerait dans un objet adossé (malle, armoire...) dont une partie dépasse dans les
     * cases {@code blocks}. Un coffre glissé sous une marche dépasse dans les cases de l'escalier : tourné, une autre marche
     * lui passait au travers.
     */
    private static boolean dansUnObjet(ServerLevel level, PieceKey key, List<BlockPos> blocks) {
        for (BlockPos pos : blocks) {
            List<fr.heraliz.crac.block.Adosse.Voisin> objets = fr.heraliz.crac.block.Adosse.voisins(level, pos, 1);
            if (objets.isEmpty()) {
                continue;
            }
            for (AABB box : PlacementRules.worldBoxes(key, List.of(pos))) {
                for (fr.heraliz.crac.block.Adosse.Voisin o : objets) {
                    if (o.boite().intersects(box)) {
                        return true;
                    }
                }
            }
        }
        return false;
    }

    /**
     * HeraliZ (23/12, demande du propriétaire : « au plus proche de Rust ») : tourner une pièce posée, au marteau, avec les
     * droits et le délai de {@link #demolish}. Elle prend le sens suivant qui passe (ordre de la touche R, mêmes contrôles
     * qu'à la pose) et garde matière, PV, propriétaire et dates. Gratuit. Refusé avec un explosif collé dessus : elle
     * l'esquiverait.
     */
    public static Outcome tourner(ServerLevel level, ServerPlayer player, Piece p) {
        StructureStore store = store(level);
        if (store.holdsOldData()) {
            return Outcome.fail(OLD_DATA);
        }
        if (!p.kind().seTourne()) {
            return Outcome.fail("crac.build.tourner_rien");
        }
        if (!player.getAbilities().instabuild) {
            Component combat = Heraliz.combatProblem(player);
            if (combat != null) return Outcome.fail(combat);
            if (!inReach(player, p)) return Outcome.fail("crac.build.too_far");
            UUID group = controllingGroup(level, buildingOf(level, p));
            if (!(group != null ? isMember(level, player, group, ClanAccess.Action.BUILD) : p.owner.equals(player.getUUID()))) {
                return Outcome.fail("crac.build.not_yours");
            }
            int window = BuildConfig.demolishWindowSeconds.get();
            if (window >= 0 && level.getGameTime() - p.modifiedAt > window * 20L && !fr.heraliz.crac.bases.Tutoriel.enCours(player)) {
                return Outcome.fail(Txt.k("crac.build.tourner_tard", window / 60));
            }
        }
        if (explosifColle(level, p)) {
            return Outcome.fail("crac.build.tourner_explosif");
        }
        LevelEnv env = new LevelEnv(level);
        Component refus = null;
        PieceKey sens = null;
        PlacementRules.Plan place = null;
        // la pièce sort de l'index le temps de chercher (sinon elle se gênerait elle-même), et y revient quoi qu'il arrive
        store.index.removeWithBlocks(p);
        try {
            for (int i = 1; i < p.key().sens() && sens == null; i++) {
                PieceKey key = p.key().tournee(i);
                PlacementRules.Plan plan = PlacementRules.check(store.index, env, key, BuildConfig.stability(), BuildConfig.foundationMaxHeight.get());
                String deny = !plan.ok() ? plan.result().message
                    : plan.buildingId() != p.buildingId ? PlacementRules.Result.TWO_BUILDINGS.message : worldProblem(level, player, key, plan);
                if (deny == null) {
                    deny = privilegeProblem(level, player, key, plan);
                }
                if (deny == null && dansUnObjet(level, key, plan.blocks())) {
                    deny = PlacementRules.Result.OBSTRUCTED.message;
                }
                Component non = deny != null ? Txt.c(deny) : zoneInterdite(level, player, key, plan);
                if (non == null) {
                    sens = key;
                    place = plan;
                } else if (refus == null) {
                    refus = non;
                }
            }
        } finally {
            store.index.addWithBlocks(p);
        }
        if (sens == null) {
            return Outcome.fail(Component.translatable("crac.build.tourner_place", refus));
        }
        Piece tournee = remplacer(level, store, p, sens, place);
        playPlace(level, tournee);
        return Outcome.ok(tournee);
    }

    /**
     * Met {@code key} à la place de {@code p} (même place dans le bâtiment, autre sens). Un nouveau numéro est obligatoire :
     * le jeu des joueurs garde la forme d'un numéro qu'il connaît (ClientMirror). Les blocs de la nouvelle sont écrits avant
     * d'effacer ceux de l'ancienne : pas de clignotement, et rien de posé autour ne se croit sans appui.
     */
    private static Piece remplacer(ServerLevel level, StructureStore store, Piece p, PieceKey key, PlacementRules.Plan plan) {
        Piece q = new Piece(store.newPieceId(), key, p.buildingId, p.tier, p.maxHp, p.owner, p.placedAt, plan.skirt());
        q.hp = p.hp;
        q.modifiedAt = p.modifiedAt;
        q.blocks = plan.blocks();
        q.stability = plan.stability();
        q.solidite = plan.solidite();
        store.index.removeWithBlocks(p);
        store.index.addWithBlocks(q);
        q.variant = Variants.of(store.index, q);
        Building b = store.index.building(q.buildingId);
        if (b != null) {
            if (b.claimSeat == p.id) {
                b.claimSeat = q.id;   // l'armoire est posée sur une trappe
            }
            Stability.recompute(store.index, store.piecesOf(b), BuildConfig.stability());
        }
        store.setDirty();
        writeBlocks(level, store, q);
        eraseBlocks(level, p);
        updateVariantsAround(level, store, p);
        updateVariantsAround(level, store, q);
        return q;
    }

    /** Un C4 ou une charge dont la mèche brûle est collé à la pièce (celui de CRac, ou celui des armes). */
    private static boolean explosifColle(ServerLevel level, Piece p) {
        return !level.getEntities((net.minecraft.world.entity.Entity) null, bounds(p).inflate(0.5), e ->
            e instanceof fr.heraliz.crac.entity.StickyExplosiveEntity s ? !s.isDud() : fr.heraliz.crac.heraliz.HeralizC4.stuckBlock(e) != null).isEmpty();
    }

    /**
     * HeraliZ (03/11, demande du propriétaire) : pourquoi démolir {@code p} couperait une partie de la base du bâtiment qui
     * porte l'armoire (clé du message), ou null. On démolit une base depuis ses bouts : sur une ligne de fondations, la
     * dernière part, pas celle du milieu. Même découpage que {@link #split} (supports et fondations bord à bord), fait
     * sans {@code p} et seulement au moment d'une démolition : la partie qui garde le siège de l'armoire reste, et toute
     * autre partie qui garde une fondation tiendrait debout, coupée de l'armoire (sans fondation, une partie tombe avec la
     * pièce démolie : permis). La pièce sous l'armoire (son siège) ne part que s'il ne reste aucune autre fondation. Rien
     * pour un bâtiment sans armoire (un bout déjà coupé se démolit librement). Le staff en créatif n'est pas concerné.
     * <p>23/12 (audit) : un bout déjà coupé par un raid reste à la base ({@link #split}) : il ne compte pas ici (sinon plus
     * rien ne se démolirait dans cette base).
     */
    @Nullable
    static String coupure(StructureStore store, @Nullable Building b, Piece p) {
        if (b == null || b.claimAnchor == null) {
            return null;
        }
        Piece siege = b.claimSeat != Building.NO_SEAT ? store.index.piece(b.claimSeat) : null;
        if (siege == null || siege.buildingId != b.id) {
            return null;   // siège inconnu (bâtiment d'avant le siège) : on ne sait pas où est la base principale
        }
        List<Piece> pieces = store.piecesOf(b);
        if (siege.id == p.id) {
            for (Piece q : pieces) {
                if (q.id != p.id && q.kind().isFoundation()) {
                    return "crac.build.coupe_armoire";
                }
            }
            return null;
        }
        Long2ObjectOpenHashMap<List<Piece>> adj = new Long2ObjectOpenHashMap<>();
        for (Piece q : pieces) {
            for (Supports.Support s : Supports.of(store.index, q.key())) {
                Piece n = s.piece();
                if (n.buildingId != b.id) continue;
                adj.computeIfAbsent(q.id, k -> new ArrayList<>()).add(n);
                adj.computeIfAbsent(n.id, k -> new ArrayList<>()).add(q);
            }
            if (q.kind().isFoundation()) {
                for (Piece n : Topology.foundationsSharingEdge(store.index, q.key())) {
                    if (n.buildingId != b.id) continue;
                    adj.computeIfAbsent(q.id, k -> new ArrayList<>()).add(n);
                }
            }
        }
        LongSet avant = atteintes(adj, siege, Long.MIN_VALUE);
        LongSet apres = atteintes(adj, siege, p.id);
        for (Piece q : pieces) {
            if (q.id != p.id && q.kind().isFoundation() && avant.contains(q.id) && !apres.contains(q.id)) {
                return "crac.build.coupe_base";
            }
        }
        return null;
    }

    /** Les pièces reliées à {@code depart} par {@code adj} sans passer par la pièce {@code sans}. */
    private static LongSet atteintes(Long2ObjectOpenHashMap<List<Piece>> adj, Piece depart, long sans) {
        LongSet vues = new LongOpenHashSet();
        ArrayDeque<Piece> file = new ArrayDeque<>();
        file.add(depart);
        vues.add(depart.id);
        while (!file.isEmpty()) {
            for (Piece n : adj.getOrDefault(file.poll().id, List.of())) {
                if (n.id != sans && vues.add(n.id)) {
                    file.add(n);
                }
            }
        }
        return vues;
    }

    /**
     * HeraliZ (28/10, demande du propriétaire) : le marteau retire la vitre ou les barreaux posés dans une fenêtre et les
     * rend au joueur ; mêmes droits que pour les poser.
     */
    public static Outcome retirerInsert(ServerLevel level, ServerPlayer player, Piece p) {
        int insert = p.insert();
        if (p.kind() != PieceKind.WINDOW || insert == Piece.INSERT_NONE) {
            return Outcome.fail("crac.hammer.sans_vitre");
        }
        boolean creative = player.getAbilities().instabuild;
        if (!creative) {
            Component combat = Heraliz.combatProblem(player);
            if (combat != null) return Outcome.fail(combat);
            if (!inReach(player, p)) return Outcome.fail("crac.build.too_far");
        }
        if (!hasPrivilege(level, player, p)) return Outcome.fail("crac.build.not_yours");
        p.setInsert(Piece.INSERT_NONE);
        store(level).setDirty();
        refresh(level, p);
        if (!creative) {
            ItemStack rendu = new ItemStack(insert == Piece.INSERT_BARS ? ModItems.METAL_WINDOW.get() : ModItems.GLASS_WINDOW.get());
            if (!player.getInventory().add(rendu)) {
                player.drop(rendu, false);
            }
        }
        level.playSound(null, BlockPos.containing(centre(p)), insert == Piece.INSERT_BARS ? SoundEvents.IRON_DOOR_OPEN : SoundEvents.GLASS_BREAK,
            SoundSource.BLOCKS, 0.7F, 1.2F);
        return Outcome.ok(p);
    }

    /** Melee hit on a twig piece (Rust: twigs break by hand). */
    public static void meleeHit(ServerLevel level, ServerPlayer player, BlockPos pos, Vec3 hit, float strength) {
        // HeraliZ: only C4 damage pieces, twigs do not break by hand either (but, if set so, those of a building that never
        // had a tool cupboard : 23/12, comme dans Rust, éteint par défaut)
        if (!BuildConfig.twigMeleeDamage.get() || Heraliz.onlyC4() && !BuildConfig.twigSansArmoire.get()) return;
        Piece p = pieceAt(level, pos, hit);
        if (p == null || p.tier != Tier.TWIG) return;
        if (Heraliz.onlyC4()) {
            Building b = buildingOf(level, p);
            if (b == null || b.ownerGroup != null || claimOf(level, b) != null) return;
        }
        int dmg = Math.max(1, Math.round(BuildConfig.twigMeleeHit.get() * Math.max(0.1F, strength)));
        level.playSound(null, pos, SoundEvents.WOOD_HIT, SoundSource.BLOCKS, 1.0F, 1.0F);
        damage(level, p, dmg, false);
    }

    // ------------------------------------------------------------------ doors and windows

    public static InteractionResult onUse(Level level, BlockPos pos, Player player, InteractionHand hand, net.minecraft.world.phys.BlockHitResult hit) {
        if (level.isClientSide()) {
            for (Piece p : ClientMirror.view().occupants(pos)) {
                if (p.kind().hasDoor() || p.kind() == PieceKind.WINDOW) {
                    return InteractionResult.SUCCESS;
                }
            }
            return InteractionResult.PASS;
        }
        if (!(level instanceof ServerLevel sl) || hand != InteractionHand.MAIN_HAND) {
            return InteractionResult.PASS;
        }
        if (player instanceof ServerPlayer lanceur && explosifContre(sl, lanceur, pos, hit.getLocation())) {
            return lanceur.gameMode.useItem(lanceur, sl, lanceur.getItemInHand(hand), hand);
        }
        Piece p = pieceAt(sl, pos, hit.getLocation());
        if (p == null) {
            return InteractionResult.PASS;
        }
        if (p.kind().hasDoor()) {
            // HeraliZ : une porte s'ouvre ou se ferme en visant la porte elle-même, pas son encadrement
            if (!fr.heraliz.crac.build.geom.PieceSolids.viseBattant(p.key(), p.isOpen(), hit.getLocation())) {
                return InteractionResult.PASS;
            }
            if (!canUseDoor(sl, player, p)) {
                player.displayClientMessage(Txt.red("crac.door.locked"), true);
                level.playSound(null, pos, SoundEvents.CHEST_LOCKED, SoundSource.BLOCKS, 1.0F, 1.0F);
                return InteractionResult.CONSUME;
            }
            boolean open = !p.isOpen();
            if (!open && closingBlocked(sl, p)) {
                player.displayClientMessage(Txt.yellow("crac.door.someone"), true);
                return InteractionResult.CONSUME;
            }
            p.setOpen(open);
            refresh(sl, p);
            playDoor(sl, p, open);
            majSas(sl, p);
            return InteractionResult.CONSUME;
        }
        if (p.kind() == PieceKind.WINDOW && p.insert() == Piece.INSERT_NONE) {
            ItemStack stack = player.getItemInHand(hand);
            int insert = stack.is(ModItems.METAL_WINDOW.get()) ? Piece.INSERT_BARS : stack.is(ModItems.GLASS_WINDOW.get()) ? Piece.INSERT_GLASS : Piece.INSERT_NONE;
            if (insert == Piece.INSERT_NONE) {
                return InteractionResult.PASS;
            }
            if (!hasPrivilege(sl, player, p)) {
                player.displayClientMessage(Txt.red("crac.build.not_yours"), true);
                return InteractionResult.CONSUME;
            }
            // HeraliZ (23/12, audit) : comme poser une pièce, ni en combat ni en raid block (avant : une fenêtre se fermait d'un
            // clic en plein raid, alors que la construction est annoncée bloquée au défenseur)
            if (player instanceof ServerPlayer poseur && !player.getAbilities().instabuild) {
                Component combat = Heraliz.combatProblem(poseur);
                boolean raid = Config.raidBlockBuilding.get() && RaidBlockManager.isRaidBlocked(sl, claimOf(sl, buildingOf(sl, p)), p.centreBlock());
                if (combat != null || raid) {
                    player.displayClientMessage(combat != null ? combat.copy().withStyle(net.minecraft.ChatFormatting.RED) : Txt.red("crac.build.raid_blocked"), true);
                    return InteractionResult.CONSUME;
                }
            }
            p.setInsert(insert);
            if (!player.getAbilities().instabuild) {
                stack.shrink(1);
            }
            refresh(sl, p);
            level.playSound(null, pos, insert == Piece.INSERT_BARS ? SoundEvents.IRON_DOOR_CLOSE : SoundEvents.GLASS_PLACE, SoundSource.BLOCKS, 1.0F, 1.0F);
            return InteractionResult.CONSUME;
        }
        return InteractionResult.PASS;
    }

    /**
     * HeraliZ (23/12, audit) : un C4 ou une charge en main sur la porte d'une base qui n'est pas la sienne : il doit partir.
     * Le jeu du joueur croit que la porte a répondu au clic (SUCCESS dans {@code StructureBlock.use}) et n'envoie jamais le
     * lancer : sans s'accroupir ni reculer, un raid contre une porte ne donnait que « verrouillée ». Le lancer part donc de ce
     * clic (une seule fois : rien d'autre n'arrive du joueur). Ses propres portes s'ouvrent comme avant. Même test que
     * {@code StructureBlock.use} (le battant visé) : sur une fenêtre ou un encadrement, le jeu du joueur envoie le lancer
     * lui-même, il partirait deux fois.
     */
    private static boolean explosifContre(ServerLevel level, ServerPlayer player, BlockPos pos, Vec3 vise) {
        if (!explosif(player.getMainHandItem())) {
            return false;
        }
        for (Piece p : store(level).index.occupants(pos)) {
            if (p.kind().hasDoor() && PieceSolids.viseBattant(p.key(), p.isOpen(), vise) && !canUseDoor(level, player, p)) {
                return true;
            }
        }
        return false;
    }

    /** Un C4 ou une charge explosive. */
    public static boolean explosif(ItemStack s) {
        return s.getItem() instanceof fr.heraliz.crac.item.C4Item || s.getItem() instanceof fr.heraliz.crac.item.ExplosiveChargeItem;
    }

    /** Doors of a claimed (or once claimed) building only open for its group; never-claimed doors are free. */
    public static boolean canUseDoor(ServerLevel level, Player player, Piece p) {
        if (player.getAbilities().instabuild) {
            return true;
        }
        UUID group = controllingGroup(level, buildingOf(level, p));
        return group == null || isMember(level, player, group, ClanAccess.Action.DOORS);
    }

    /**
     * Airlock (HeraliZ, CRac 1.14.0, 20/10): the doors on the edges of a same triangle foundation or floor. Opening one
     * closes the others of the airlock, as a real airlock does (unless someone stands in that opening): what you see is
     * what collides. Before, two open doors both collided as closed while looking open (Piece.STATE_SAS): players saw
     * open doors they could not pass, or passed doors they thought closed. The old bit is cleared here.
     */
    private static void majSas(ServerLevel level, Piece door) {
        if (!door.kind().isWall()) {
            return;   // trappe (23/12) : pas une porte de sas
        }
        Building b = buildingOf(level, door);
        List<Piece> portes = b == null ? List.of(door) : portesDuSas(store(level).piecesOf(b), door);
        for (Piece d : portes) {
            boolean change = false;
            if (d.isSasBloque()) {
                d.setSasBloque(false);
                change = true;
            }
            if (d != door && door.isOpen() && d.isOpen() && !closingBlocked(level, d)) {
                d.setOpen(false);
                playDoor(level, d, false);
                change = true;
            }
            if (change) {
                refresh(level, d);
            }
        }
    }

    /** {@code door} and the doors that share a triangle foundation or floor with it (an airlock). */
    private static List<Piece> portesDuSas(List<Piece> pieces, Piece door) {
        List<Piece> out = new ArrayList<>();
        out.add(door);
        EdgeKey edge = bord(door);
        for (Piece t : pieces) {
            if (t.kind().shape != PieceKind.Shape.TRIANGLE || t.kind().family != PieceKind.Family.SURFACE) {
                continue;
            }
            List<EdgeKey> bords = t.key().edges();
            if (!bords.contains(edge)) {
                continue;
            }
            for (Piece o : pieces) {
                if (o != door && o.kind().isWall() && o.kind().hasDoor() && !out.contains(o) && bords.contains(bord(o))) {
                    out.add(o);
                }
            }
        }
        return out;
    }

    /** A wall's edge in the canonical form of footprint edges (either direction). */
    private static EdgeKey bord(Piece wall) {
        return EdgeKey.of(wall.key().originKey(), wall.key().anchor(), wall.key().orient());
    }

    /** A closing door must not shut on a player standing in the opening. */
    private static boolean closingBlocked(ServerLevel level, Piece p) {
        LevelEnv env = new LevelEnv(level);
        for (AABB box : PlacementRules.worldBoxes(p.key(), PieceIndex.blocksOf(p))) {
            if (env.entityIn(box)) {
                return true;
            }
        }
        return false;
    }

    // ------------------------------------------------------------------ claims

    /** Why a Claim Block may not go there, or null. The Claim Block must stand on a surface of an unclaimed building. */
    @Nullable
    public static String claimProblem(ServerLevel level, BlockPos claimPos, int tier) {
        StructureStore store = store(level);
        Piece under = seatUnder(level, claimPos);
        // HeraliZ (28/10) : un plancher posé sur des demi-murs porte bien l'armoire (seatUnder), mais son dessus est à
        // mi-bloc : posée, elle flottait d'un demi-bloc
        if (under != null && StructureBlock.standIssue(level, claimPos.below()) == StructureBlock.StandIssue.HALF_LEVEL) {
            return "crac.claim.half_level";
        }
        if (under == null) {
            StructureBlock.StandIssue issue = StructureBlock.standIssue(level, claimPos.below());
            if (issue == StructureBlock.StandIssue.HALF_LEVEL) {
                return "crac.claim.half_level";
            }
            if (issue == StructureBlock.StandIssue.PARTLY_COVERED) {
                return "crac.claim.cut";
            }
            return "crac.claim.on_floor";
        }
        Building b = store.index.building(under.buildingId);
        if (b == null) {
            return "crac.claim.on_floor";
        }
        if (claimOf(level, b) != null) {
            return "crac.claim.already";
        }
        Claim probe = new Claim(new UUID(0, 0), claimPos, tier);
        for (Piece p : store.piecesOf(b)) {
            // HeraliZ (11/11) : même règle que la pose des pièces (un mur sur le bord de la zone est dedans)
            if (!probe.tientPiece(p.key(), PieceIndex.blocksOf(p))) {
                return "crac.claim.too_big";
            }
        }
        return null;
    }

    /**
     * The smallest claim tier whose zone around a Claim Block at {@code claimPos} holds every block of the building it
     * stands on: a building grown under a bigger claim needs that tier again. 1 when it stands on no building, 3 when no
     * zone is big enough ({@link #claimProblem} then refuses it).
     */
    public static int claimTierFor(ServerLevel level, BlockPos claimPos) {
        return claimTierFor(level, claimPos, 3);
    }

    /**
     * Same, up to tier {@code max}: HeraliZ (15/11, audit H2) : 4 for a clan whose tree paid the last size (radius 29),
     * {@code max} when no smaller zone is big enough.
     */
    public static int claimTierFor(ServerLevel level, BlockPos claimPos, int max) {
        Building b = ClaimManager.buildingUnder(level, claimPos);
        if (b == null) {
            return 1;
        }
        List<Piece> pieces = store(level).piecesOf(b);
        for (int tier = 1; tier < max; tier++) {
            if (zoneTient(claimPos, tier, pieces)) {
                return tier;
            }
        }
        return max;
    }

    /**
     * HeraliZ (11/11) : la zone du palier {@code tier} autour de {@code claimPos} tient toutes ces pièces, avec la règle de la
     * pose ({@link Claim#tientPiece}) : un mur posé sur le bord d'une zone n'oblige pas à payer le palier suivant.
     */
    private static boolean zoneTient(BlockPos claimPos, int tier, List<Piece> pieces) {
        int r = Config.claimRadius(tier);
        int yr = Config.claimYRadius(tier);
        for (Piece p : pieces) {
            if (!Claim.tientPiece(claimPos, r, yr, p.key(), PieceIndex.blocksOf(p))) {
                return false;
            }
        }
        return true;
    }

    /** Links the building under a new Claim Block to its claim; the claim's group becomes the building's owner. */
    public static void onClaimCreated(ServerLevel level, BlockPos claimPos) {
        StructureStore store = store(level);
        Claim claim = ClaimManager.getByAnchor(level, claimPos);
        Piece seat = seatUnder(level, claimPos);
        if (seat == null) {
            return;
        }
        Building b = store.index.building(seat.buildingId);
        if (b != null) {
            b.claimAnchor = claimPos.immutable();
            b.claimSeat = seat.id;
            if (claim != null) {
                b.ownerGroup = claim.groupId();
            }
            store.setDirty();
        }
    }

    /**
     * The seat of a Claim Block (or any block that needs a full flush surface) at {@code pos}: the top face of the
     * block below must be fully covered by walkable surfaces of one building whose top is flush with that face (24 h
     * on a block boundary, so h even). Returns the surface covering most of the face (lowest id on ties), or null.
     * A floor on a half wall (odd h) or a sliver block at a rotated edge holds no Claim Block (§7.5).
     */
    @Nullable
    public static Piece seatUnder(ServerLevel level, BlockPos pos) {
        return seatUnder(store(level).index, pos);
    }

    /** {@link #seatUnder(ServerLevel, BlockPos)} over any view : build/logic/Assises (commun, lu aussi par l'aperçu client). */
    @Nullable
    public static Piece seatUnder(StructureView view, BlockPos pos) {
        return Assises.seatUnder(view, pos);
    }

    /** The building a Claim Block is attached to, or null. */
    @Nullable
    public static Building buildingOfClaim(ServerLevel level, BlockPos claimPos) {
        for (Building b : store(level).index.allBuildings()) {
            if (claimPos.equals(b.claimAnchor)) {
                return b;
            }
        }
        return null;
    }

    /** Unlinks the claim; the building keeps its {@link Building#ownerGroup}. */
    public static void onClaimRemoved(ServerLevel level, BlockPos claimPos) {
        StructureStore store = store(level);
        for (Building b : store.index.allBuildings()) {
            if (claimPos.equals(b.claimAnchor)) {
                b.claimAnchor = null;
                b.claimSeat = Building.NO_SEAT;
                store.setDirty();
            }
        }
    }

    // ------------------------------------------------------------------ integrity (see StructureIntegrity)

    public static void queueVerify(Level level, BlockPos pos) {
        StructureIntegrity.queueVerify(level, pos);
    }

    /** Called every server tick per level: keeps the blocks and the store in agreement. */
    public static void tick(ServerLevel level) {
        StructureIntegrity.tick(level);
    }

    /** A block write of the building system itself: {@link #onBlockGone} ignores it. */
    static void setBlockInternal(ServerLevel level, BlockPos pos, BlockState state, int flags) {
        internalEdits++;
        try {
            level.setBlock(pos, state, flags);
        } finally {
            internalEdits--;
        }
    }

    /** A structure block was removed by something else (creative player, /setblock, world editor): drop its pieces. */
    public static void onBlockGone(Level level, BlockPos pos) {
        if (internalEdits > 0 || !(level instanceof ServerLevel sl)) {
            return;
        }
        List<Piece> hit = new ArrayList<>(store(sl).index.occupants(pos));
        for (Piece p : hit) {
            remove(sl, p, Cause.EXTERNAL);
        }
    }

    // ------------------------------------------------------------------ effects

    public static BlockState particleState(Tier tier) {
        return switch (tier) {
            case TWIG -> Blocks.OAK_LEAVES.defaultBlockState();
            case WOOD -> Blocks.OAK_PLANKS.defaultBlockState();
            case STONE -> Blocks.STONE_BRICKS.defaultBlockState();
            case METAL -> Blocks.IRON_BLOCK.defaultBlockState();
            case ARMORED -> Blocks.GRAY_CONCRETE.defaultBlockState();
        };
    }

    private static Vec3 centre(Piece p) {
        return bounds(p).getCenter();
    }

    private static void playPlace(ServerLevel level, Piece p) {
        level.playSound(null, BlockPos.containing(centre(p)), SoundEvents.WOOD_PLACE, SoundSource.BLOCKS, 1.0F, 0.9F + level.random.nextFloat() * 0.2F);
    }

    private static void playDestroy(ServerLevel level, Piece p, Cause cause) {
        Vec3 c = centre(p);
        SoundEvent snd = switch (p.tier) {
            case TWIG, WOOD -> SoundEvents.WOOD_BREAK;
            case STONE -> SoundEvents.STONE_BREAK;
            default -> SoundEvents.NETHERITE_BLOCK_BREAK;
        };
        level.playSound(null, BlockPos.containing(c), snd, SoundSource.BLOCKS, cause == Cause.COLLAPSE ? 1.3F : 1.0F, 0.85F);
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, particleState(p.tier)), c.x, c.y, c.z, 40, 1.0, 0.8, 1.0, 0.15);
    }

    private static void playUpgrade(ServerLevel level, Piece p) {
        Vec3 c = centre(p);
        BlockPos at = BlockPos.containing(c);
        switch (p.tier) {
            case WOOD -> level.playSound(null, at, SoundEvents.WOOD_PLACE, SoundSource.BLOCKS, 1.0F, 0.8F);
            case STONE -> level.playSound(null, at, SoundEvents.STONE_PLACE, SoundSource.BLOCKS, 1.0F, 0.8F);
            case METAL, ARMORED -> {
                level.playSound(null, at, ModSounds.SHEET_METAL_UPGRADE.get(), SoundSource.BLOCKS, 1.0F, p.tier == Tier.ARMORED ? 0.85F : 1.0F);
                level.sendParticles(ModParticles.SHEET_METAL_SPARK.get(), c.x, c.y, c.z, 60, 1.0, 0.8, 1.0, 0.0);
            }
            default -> {
            }
        }
        level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, particleState(p.tier)), c.x, c.y, c.z, 30, 1.0, 0.8, 1.0, 0.1);
    }

    private static void playDoor(ServerLevel level, Piece p, boolean open) {
        boolean wood = p.tier == Tier.TWIG || p.tier == Tier.WOOD;
        if (p.kind() == PieceKind.GARAGE || p.kind() == PieceKind.HATCH) {
            // rideau et battant de métal, quel que soit le mur (23/12) ; le rideau, plus lourd, sonne plus grave
            float ton = p.kind() == PieceKind.GARAGE ? 0.62F : 0.85F;
            level.playSound(null, BlockPos.containing(centre(p)), open ? SoundEvents.IRON_TRAPDOOR_OPEN : SoundEvents.IRON_TRAPDOOR_CLOSE,
                SoundSource.BLOCKS, 1.0F, ton + level.random.nextFloat() * 0.08F);
            return;
        }
        SoundEvent snd = wood
            ? (open ? SoundEvents.WOODEN_DOOR_OPEN : SoundEvents.WOODEN_DOOR_CLOSE)
            : (open ? SoundEvents.IRON_DOOR_OPEN : SoundEvents.IRON_DOOR_CLOSE);
        level.playSound(null, BlockPos.containing(centre(p)), snd, SoundSource.BLOCKS, 1.0F, 0.9F + level.random.nextFloat() * 0.1F);
    }
}
