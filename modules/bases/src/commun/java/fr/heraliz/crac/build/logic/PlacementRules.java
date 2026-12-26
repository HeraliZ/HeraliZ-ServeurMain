package fr.heraliz.crac.build.logic;

import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import it.unimi.dsi.fastutil.longs.LongSet;
import java.util.ArrayList;
import java.util.List;
import fr.heraliz.crac.build.geom.Footprints;
import fr.heraliz.crac.build.geom.PieceShapes;
import fr.heraliz.crac.build.geom.PieceSolids;
import fr.heraliz.crac.build.geom.Poly;
import fr.heraliz.crac.build.geom.Prism;
import fr.heraliz.crac.build.model.Building;
import fr.heraliz.crac.build.model.Dirs;
import fr.heraliz.crac.build.model.LPoint;
import fr.heraliz.crac.build.model.Piece;
import fr.heraliz.crac.build.model.PieceKey;
import fr.heraliz.crac.build.model.PieceKind;
import net.minecraft.core.BlockPos;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Lattice rules of the building system: key, height, building and support, space, stability, world blocks and
 * entities. Claims, materials and reach are checked by the server on top of this. Runs on both sides so the ghost
 * preview matches the server.
 */
public final class PlacementRules {
    public static final long NEW_BUILDING = -1L;
    private static final int[] SQUARE_FREE_ORIENTS = freeOrients(PieceKind.FOUNDATION.shape);
    private static final int[] TRIANGLE_FREE_ORIENTS = freeOrients(PieceKind.TRI_FOUNDATION.shape);

    public enum Result {
        OK("crac.rule.ok"),
        BAD_SLOT("crac.rule.bad_slot"),
        BAD_LEVEL("crac.rule.bad_level"),
        OFF_GRID("crac.rule.off_grid"),
        OCCUPIED("crac.rule.occupied"),
        STAIRWELL("crac.rule.stairwell"),
        BLOCKED_ABOVE("crac.rule.blocked_above"),
        MISALIGNED("crac.rule.misaligned"),
        SHARP_ANGLE("crac.rule.sharp_angle"),
        DOOR_BLOCKED("crac.rule.door_blocked"),
        NO_SUPPORT("crac.rule.no_support"),
        UNSTABLE("crac.rule.unstable"),
        TWO_BUILDINGS("crac.rule.two_buildings"),
        OBSTRUCTED("crac.rule.obstructed"),
        TREE("crac.rule.tree"),
        ROCK("crac.rule.rock"),
        NO_GROUND("crac.rule.no_ground"),
        ENTITY("crac.rule.entity"),
        SELF("crac.rule.self"),
        OTHER_BUILDING("crac.rule.other_building");

        /** Translation key of the verdict (assets/crac/lang), shown through {@link fr.heraliz.crac.heraliz.Txt#c}. */
        public final String message;

        Result(String message) {
            this.message = message;
        }
    }

    /**
     * Orientations a new building's first foundation of {@code kind} may take, in R order: those whose footprint,
     * anchored at the building origin (a block corner), fully covers at least one block column, so that it can seat the
     * Claim Block (player rules 2-3), turned by quarter turns only so that every building stays square with the world
     * grid (HeraliZ, 18/10). Squares: 0° (90° is the same square); triangles: 0°, 90°, 180°, 270° when they qualify.
     */
    public static int[] newBuildingOrients(PieceKind kind) {
        return (kind.shape == PieceKind.Shape.TRIANGLE ? TRIANGLE_FREE_ORIENTS : SQUARE_FREE_ORIENTS).clone();
    }

    /** Whether a new building may start with a foundation of {@code kind} turned to {@code orient}. */
    public static boolean isFreeOrient(PieceKind kind, int orient) {
        for (int o : kind.shape == PieceKind.Shape.TRIANGLE ? TRIANGLE_FREE_ORIENTS : SQUARE_FREE_ORIENTS) {
            if (o == orient) {
                return true;
            }
        }
        return false;
    }

    private static int[] freeOrients(PieceKind.Shape shape) {
        PieceKind kind = shape == PieceKind.Shape.TRIANGLE ? PieceKind.TRI_FOUNDATION : PieceKind.FOUNDATION;
        List<Integer> out = new ArrayList<>();
        // bâtiments toujours droits, comme dans Rust (choix du propriétaire, 18/10) : seulement des quarts de tour
        for (int orient = 0; orient < shape.orients; orient += 3) {
            PieceKey key = new PieceKey(kind, BlockPos.ZERO, LPoint.ORIGIN, 0, orient, 0);
            double[][] poly = Footprints.solidPolygon(key);
            for (int[] c : Footprints.columns(key)) {
                double[][] clip = Poly.clipRect(poly, c[0] * 16.0, c[1] * 16.0, c[0] * 16.0 + 16, c[1] * 16.0 + 16);
                if (clip != null && Poly.area(clip) >= 256.0 - 1e-6) {
                    out.add(orient);
                    break;
                }
            }
        }
        return out.stream().mapToInt(Integer::intValue).toArray();
    }

    /**
     * Outcome of a check. On success {@code blocks} lists the absolute blocks to write (terrain-covered wall halves are
     * left out; the piece persists this list) and {@code skirt} the foundation skirt depths per column. {@code solidite} :
     * centièmes de pour cent ({@link Piece#solidite}).
     */
    public record Plan(Result result, long buildingId, int solidite, byte[] skirt, List<BlockPos> blocks) {
        public boolean ok() {
            return this.result == Result.OK;
        }

        /** Stability the player reads, 0 to 100. */
        public int stability() {
            return Stability.affichee(this.solidite);
        }

        static Plan fail(Result r) {
            return new Plan(r, 0, 0, null, List.of());
        }
    }

    private PlacementRules() {
    }

    public static Plan check(StructureView view, PlacementEnv env, PieceKey key, Stability.Params params, int maxSkirt) {
        PieceKind kind = key.kind();

        // 0. well-formed key at a height the kind allows
        if (!key.isWellFormed()) {
            return Plan.fail(Result.BAD_SLOT);
        }
        if (key.h() < kind.minH() || key.h() > kind.maxH()) {
            return Plan.fail(Result.BAD_LEVEL);
        }

        // 1. which building
        long buildingId;
        int stability;
        if (kind.isFoundation()) {
            LongSet attached = new LongOpenHashSet();
            for (Piece f : Topology.foundationsSharingEdge(view, key)) {
                attached.add(f.buildingId);
            }
            if (attached.size() > 1) {
                return Plan.fail(Result.TWO_BUILDINGS);
            }
            buildingId = attached.isEmpty() ? NEW_BUILDING : attached.iterator().nextLong();
            if (buildingId == NEW_BUILDING && (!key.anchor().equals(LPoint.ORIGIN) || !isFreeOrient(kind, key.orient()))) {
                // a new building starts at its own origin (anything else would be an arbitrary lattice point), turned so
                // that it can take the Claim Block
                return Plan.fail(Result.OFF_GRID);
            }
            stability = Stability.PLEINE;
        } else {
            List<Supports.Support> supports = Supports.of(view, key);
            if (supports.isEmpty()) {
                return Plan.fail(Result.NO_SUPPORT);
            }
            LongSet buildings = new LongOpenHashSet();
            for (Supports.Support s : supports) {
                buildings.add(s.piece().buildingId);
            }
            if (buildings.size() > 1) {
                return Plan.fail(Result.TWO_BUILDINGS);
            }
            buildingId = buildings.iterator().nextLong();
            stability = Stability.estimate(view, key, params);
        }
        if (buildingId != NEW_BUILDING) {
            Building b = view.building(buildingId);
            if (b == null) {
                return Plan.fail(Result.NO_SUPPORT);
            }
            if (!b.origin.equals(key.origin())) {
                return Plan.fail(Result.OFF_GRID);
            }
        }

        // 2. space among the pieces of the building ; une fondation jamais au-dessus ou au-dessous d'une autre sur la même
        // empreinte (marches, 06/11 : sa jupe traverserait l'autre)
        if (kind.isFoundation()) {
            for (Piece s : view.withFootprint(key.footprint())) {
                if (s.kind().isFoundation() && s.key().h() != key.h()) {
                    return Plan.fail(Result.OCCUPIED);
                }
            }
        }
        Result space = Conflicts.check(view, key, buildingId);
        if (space != Result.OK) {
            return Plan.fail(space);
        }

        // 3. stability
        if (!kind.isFoundation() && !params.tient(stability)) {
            return Plan.fail(Result.UNSTABLE);
        }

        // 4. space in the world
        byte[] skirt = null;
        if (kind.isFoundation()) {
            List<int[]> cols = Footprints.columns(key);
            skirt = new byte[cols.size()];
            int slabY = PieceSolids.slabRow(key);
            for (int i = 0; i < cols.size(); i++) {
                BlockPos slab = new BlockPos(cols.get(i)[0], slabY, cols.get(i)[1]);
                if (env.isStructure(slab)) {
                    if (!compatibleStructure(view, env, slab, buildingId)) {
                        return Plan.fail(Result.OTHER_BUILDING);
                    }
                } else if (!env.isFree(slab) && !entaille(env, key, slab)) {
                    return Plan.fail(cause(env, key, slab, Result.OBSTRUCTED));
                }
                int depth = 0;
                BlockPos p = slab.below();
                while (depth <= maxSkirt && (env.isFree(p) || (buildingId != NEW_BUILDING && compatibleStructure(view, env, p, buildingId)))) {
                    depth++;
                    p = p.below();
                }
                if (depth > maxSkirt || !env.isGround(p)) {
                    return Plan.fail(depth > maxSkirt ? Result.NO_GROUND : env.isTree(p) ? Result.TREE : env.isRock(p) ? Result.ROCK : Result.NO_GROUND);
                }
                skirt[i] = (byte) depth;
            }
        }
        List<BlockPos> reserved = PieceSolids.reservedBlocks(key, skirt);
        LongSet placed = new LongOpenHashSet();
        List<BlockPos> terrain = new ArrayList<>();
        for (BlockPos pos : reserved) {
            if (env.isStructure(pos)) {
                if (!compatibleStructure(view, env, pos, buildingId)) {
                    return Plan.fail(Result.OTHER_BUILDING);
                }
                placed.add(pos.asLong());
            } else if (env.isFree(pos) || entaille(env, key, pos)) {
                placed.add(pos.asLong());
            } else if (env.isTree(pos)) {
                return Plan.fail(Result.TREE);
            } else if (env.isRock(pos)) {
                return Plan.fail(Result.ROCK);
            } else if (kind.isWall() && (env.isTerrain(pos) || env.isAdossable(pos))) {
                terrain.add(pos);
            } else {
                return Plan.fail(Result.OBSTRUCTED);
            }
        }
        // a wall block buried in terrain may be left out when the wall's solids in it lie on one side of the centre
        // plane and the blocks holding their mirror image are written: that half still seals the edge. The same goes
        // for a Claim Block or a metal crate standing in the edge row (HeraliZ, 26/10): it fills that half itself, and
        // the wall gets its block back when the object goes (StructureService.reboucher). A chest or any other block
        // in the way refuses the wall instead, or it would have a hole where it stands
        for (BlockPos pos : terrain) {
            if (!mayBury(key, pos, placed)) {
                return Plan.fail(Result.OBSTRUCTED);
            }
        }
        List<BlockPos> blocks = new ArrayList<>(placed.size());
        for (BlockPos pos : reserved) {
            if (placed.contains(pos.asLong())) {
                blocks.add(pos);
            }
        }

        // 5. nobody inside the new collision volume ; le joueur qui pose une fondation sous ses propres pieds monte dessus (HeraliZ, 24/12)
        for (AABB box : worldBoxes(key, reserved)) {
            if (env.entityIn(box) && !(kind.isFoundation() && env.monte(box, plancher(key)))) {
                return Plan.fail(env.placeurSeul(box) ? Result.SELF : Result.ENTITY);
            }
        }
        return new Plan(Result.OK, buildingId, stability, skirt, List.copyOf(blocks));
    }

    /** Hauteur du dessus d'une fondation dans le monde. */
    public static double plancher(PieceKey key) {
        return key.origin().getY() + key.baseY() / 16.0;
    }

    /** Ce qui empêche la dalle de prendre cette case : un tronc ou un rocher, dans la case ou juste au-dessus du sol à entailler, sinon {@code autre}. */
    private static Result cause(PlacementEnv env, PieceKey key, BlockPos slab, Result autre) {
        for (int y = slab.getY(); y <= hautDalle(key) + 1; y++) {
            BlockPos p = new BlockPos(slab.getX(), y, slab.getZ());
            if (env.isTree(p) || env.isRock(p)) {
                return env.isTree(p) ? Result.TREE : Result.ROCK;
            }
        }
        return autre;
    }

    /**
     * HeraliZ (24/12, « construire simplement ») : la fondation visée, à la hauteur où elle peut se poser. Le terrain naturel qui dépasse dans sa dalle est
     * entaillé ({@link #entaille}) : sur une pente douce, elle va où on la vise, au même niveau que sa voisine. Trop de terrain, ou trop de vide dessous :
     * un peu plus haut ou plus bas, d'un bloc pour un nouveau bâtiment, d'un cran (demi-mur) contre une fondation. Si rien ne va, la place visée est rendue
     * telle quelle, avec son refus. Le jeu du joueur choisit la place ; toutes les règles ({@link #check}) s'appliquent ensuite, chez lui et au serveur.
     */
    public static PieceKey ajuster(StructureView view, PlacementEnv env, PieceKey key, Stability.Params params, int maxSkirt) {
        if (!key.kind().isFoundation() || !key.isWellFormed()) {
            return key;
        }
        Result vise = check(view, env, key, params, maxSkirt).result();
        if (vise != Result.OBSTRUCTED && vise != Result.NO_GROUND && vise != Result.ROCK) {
            return key;
        }
        boolean seule = Topology.foundationsSharingEdge(view, key).isEmpty();
        for (int d : seule ? new int[] {1, -1, 2} : new int[] {1, -1, 2, -2}) {
            PieceKey k = seule ? new PieceKey(key.kind(), key.origin().above(d), key.anchor(), key.h(), key.orient(), key.rot()) : key.withH(key.h() + d);
            if (!seule && (!k.isWellFormed() || k.h() < k.kind().minH() || k.h() > k.kind().maxH() || Topology.foundationsSharingEdge(view, k).isEmpty())) {
                continue;
            }
            if (check(view, env, k, params, maxSkirt).ok()) {
                return k;
            }
        }
        return key;
    }

    /** Rang (y) le plus haut des cases que prend la dalle de cette fondation (h impair : elle en touche deux). */
    public static int hautDalle(PieceKey key) {
        return PieceSolids.slabRow(key) + (key.h() & 1);
    }

    /**
     * HeraliZ (24/12) : ce bloc de terrain, dans la dalle d'une fondation, peut lui céder la place : terrain naturel, et moins d'un bloc de sol au-dessus du
     * plancher (une couche, une plante ou de l'air, qui s'en vont avec lui). Il revient avec la fin de la fondation (StructureBlockEntity#sol). Avant, un sol
     * qui montait d'un huitième de bloc de trop refusait la fondation : une base de quatre fondations au même niveau ne tenait que sur 38 % des pentes moyennes.
     */
    static boolean entaille(PlacementEnv env, PieceKey key, BlockPos pos) {
        int haut = hautDalle(key);
        if (!key.kind().isFoundation() || pos.getY() > haut || pos.getY() < PieceSolids.slabRow(key) || !env.isDiggable(pos)) {
            return false;
        }
        BlockPos dessus = new BlockPos(pos.getX(), haut + 1, pos.getZ());
        return env.isFree(dessus) || env.isStructure(dessus);
    }

    /** Wall burial rule for one terrain block, see {@link #check}. */
    static boolean mayBury(PieceKey key, BlockPos pos, LongSet placed) {
        return mayBury(key, pos, b -> placed.contains(b.asLong()));
    }

    /**
     * The same burial rule with the wall's written blocks given by {@code written} (HeraliZ, 31/10) : a metal crate set in
     * a wall's block after the wall (Adosse.dansMur, StructureService.ceder) takes it only when the wall would have left
     * it to the crate set there first; both sides read the blocks of the world (the client has no store).
     */
    public static boolean mayBury(PieceKey key, BlockPos pos, java.util.function.Predicate<BlockPos> written) {
        BlockPos o = key.origin();
        int bx = pos.getX() - o.getX();
        int by = pos.getY() - o.getY();
        int bz = pos.getZ() - o.getZ();
        double ax = key.anchor().toX();
        double az = key.anchor().toZ();
        double nx = Dirs.ex(key.orient() + 3);
        double nz = Dirs.ez(key.orient() + 3);
        int side = 0;
        List<Prism> mirrored = new ArrayList<>();
        for (Prism p : PieceSolids.body(key)) {
            if (!PieceSolids.touches(p, bx, by, bz)) continue;
            double[][] part = Poly.clipRect(p.poly(), bx * 16.0, bz * 16.0, bx * 16.0 + 16.0, bz * 16.0 + 16.0);
            if (part == null) continue;
            double[][] mirror = new double[part.length][];
            for (int i = 0; i < part.length; i++) {
                double n = (part[i][0] - ax) * nx + (part[i][1] - az) * nz;
                int s = n > 1e-6 ? 1 : n < -1e-6 ? -1 : 0;
                if (s != 0) {
                    if (side != 0 && s != side) {
                        return false;
                    }
                    side = s;
                }
                mirror[i] = new double[]{part[i][0] - 2 * n * nx, part[i][1] - 2 * n * nz};
            }
            double y0 = Math.max(p.y0(), by * 16.0);
            double y1 = Math.min(p.y1(), by * 16.0 + 16.0);
            mirrored.add(new Prism(Poly.reverse(mirror), y0, y1));
        }
        LongSet need = new LongOpenHashSet();
        PieceSolids.touchedBlocks(mirrored, need);
        for (long rel : need) {
            BlockPos m = o.offset(BlockPos.getX(rel), BlockPos.getY(rel), BlockPos.getZ(rel));
            if (m.equals(pos) || !written.test(m)) {
                return false;
            }
        }
        return true;
    }

    private static boolean compatibleStructure(StructureView view, PlacementEnv env, BlockPos pos, long buildingId) {
        if (!env.isStructure(pos) || env.holdsOldData(pos)) {
            return false;
        }
        List<Piece> occ = view.occupants(pos);
        if (buildingId == NEW_BUILDING) {
            return occ.isEmpty();
        }
        for (Piece p : occ) {
            if (p.buildingId != buildingId) {
                return false;
            }
        }
        return true;
    }

    /** World-space boxes of the piece's collision shape (closed state) in the given blocks. */
    public static List<AABB> worldBoxes(PieceKey key, List<BlockPos> blocks) {
        List<AABB> out = new ArrayList<>();
        for (BlockPos pos : blocks) {
            VoxelShape shape = PieceShapes.shape(key, 0, 0L, pos);
            if (shape.isEmpty()) continue;
            for (AABB box : shape.toAabbs()) {
                out.add(box.move(pos).deflate(1.0 / 64));
            }
        }
        return out;
    }

    /**
     * Distance (blocs) des yeux au point le plus proche de la pièce (sa collision fermée dans {@code blocks}) : portée de
     * l'amélioration au marteau (HeraliZ, 27/10), même calcul chez le joueur et au serveur.
     */
    public static double distanceYeux(net.minecraft.world.phys.Vec3 eye, PieceKey key, List<BlockPos> blocks) {
        double best = Double.MAX_VALUE;
        for (AABB box : worldBoxes(key, blocks)) {
            best = Math.min(best, box.distanceToSqr(eye));
        }
        return best == Double.MAX_VALUE ? best : Math.sqrt(best);
    }

    /** World-space boxes of the piece's collision shape (closed state), block by block over its reserved blocks. */
    public static List<AABB> worldBoxes(PieceKey key, byte[] skirt) {
        return worldBoxes(key, PieceSolids.reservedBlocks(key, skirt));
    }
}
