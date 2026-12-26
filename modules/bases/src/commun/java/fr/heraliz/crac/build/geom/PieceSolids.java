package fr.heraliz.crac.build.geom;

import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import it.unimi.dsi.fastutil.longs.LongSet;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import fr.heraliz.crac.build.model.Dirs;
import fr.heraliz.crac.build.model.Piece;
import fr.heraliz.crac.build.model.PieceKey;
import fr.heraliz.crac.build.model.PieceKind;
import net.minecraft.core.BlockPos;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

/**
 * Collision geometry of every piece kind. Solids are defined in the piece's local frame ({@link Placement}: squares
 * are the v2 cell, walls the v2 north-edge wall in the {@link EdgeFrame}) and returned in building px. The numbers
 * here are the gameplay contract: wall thickness, door sizes, step heights...
 */
public final class PieceSolids {
    public static final double CELL = 48.0;
    /** Half thickness of walls (walls are centred on their edge). */
    public static final double WALL_HALF = 2.0;
    public static final double LEAF_HALF = 1.0;
    public static final double FLOOR_T = 3.0;
    public static final double FOUNDATION_T = 16.0;
    /** Stairs and ramps keep clear of the walls on their edges. */
    public static final double INSET = 2.0;
    public static final double ROOF_PEAK = 24.0;
    public static final double DOOR_W = 16.0;
    public static final double DOOR_H = 32.0;
    /** Largeur de l'ouverture de la fenêtre (HeraliZ, 26/10 : 28 px au lieu de 16, rectangle couché de 28 x 16). */
    public static final double WINDOW_W = 28.0;
    public static final double WINDOW_SILL = 16.0;
    /**
     * Hauteur d'un demi-mur sur lequel rien n'est posé (HeraliZ, 26/10) : 20 px (1,25 bloc) au lieu de 24. Sous un
     * plancher du niveau du dessus (dessous à 45 px), il reste 25 px (1,56 bloc) : un joueur accroupi (1,5 bloc) saute
     * dessus et passe, comme dans Rust. Un plancher, une rampe ou un mur posé sur le demi-mur le remonte à 24 px (bit
     * {@code Variants.HALF_LOADED}) : ils reposent dessus sans jour.
     */
    public static final double HALF_WALL_LOW = 20.0;
    public static final double WINDOW_HEAD = 32.0;
    /** Open leaves fold beside the opening on the swing side, n in [LEAF_OPEN_N0, LEAF_OPEN_N1]. */
    public static final double LEAF_OPEN_N0 = 2.0;
    public static final double LEAF_OPEN_N1 = 16.0;
    public static final double LEAF_OPEN_T = 2.0;
    /** L stairs: tread depth of the four steps of each flight (px) and rise per step. */
    public static final double STEP_RUN = 5.5;
    public static final double STEP_RISE = 6.0;
    /**
     * Escalier en L ouvert (HeraliZ, 26/10) : chaque marche et le palier sont des planches de cette épaisseur, vides
     * dessous ; un poteau tient le coin intérieur du palier. On passe sous la seconde volée.
     */
    public static final double TREAD_T = 3.0;
    /**
     * Cadre de mur et porte de garage (HeraliZ, 23/12) : ouverture de 38 px (2,4 blocs) sur 39,5 px. Porte de garage : le
     * caisson du rideau est toujours sous le linteau (de {@link #RIDEAU_BAS} en haut) ; ouverte, le bas du rideau dépasse
     * un peu et on passe dessous (33 px : 2,06 blocs).
     */
    public static final double CADRE_W = 38.0;
    public static final double CADRE_H = 39.5;
    public static final double RIDEAU_BAS = 34.5;
    public static final double RIDEAU_OUVERT = 33.0;
    public static final double CAISSON_HALF = 1.75;
    /** Hauteur du muret (HeraliZ, 23/12) : un bloc, un tiers de mur. */
    public static final double MURET = 16.0;
    /** Demi-côté du poteau de l'escalier en colimaçon (HeraliZ, 23/12). */
    public static final double COLIMACON_POTEAU = 2.0;
    /**
     * Trappe à échelle (HeraliZ, 23/12) : passage de 16 px au milieu du plancher, échelle d'un étage dessous contre un côté du
     * passage ; ouvert, le battant se tient debout du côté opposé : en montant, on arrive droit sur le plancher.
     */
    private static final double PASSAGE_DROIT = 16.0;
    private static final double PASSAGE_BIAIS = 14.0;
    public static final double ECHELLE_BAS = -48.0;
    public static final double ECHELLE_T = 1.5;
    /**
     * Première marche des escaliers, px de la case (HeraliZ, 23/12) : l'entrée est au bord 48, le mur finit à 46. À 46, la tête
     * cognait le linteau en montant : un escalier posé juste derrière une porte ne se montait pas. Il faut que le corps du
     * joueur (9,6 px) ait fini de passer dessous.
     */
    public static final double DEPART = 36.0;
    /**
     * La même pour l'escalier en U, dont la première volée tient toute la moitié de l'entrée : dans une case tournée de 30 ou
     * 60°, le mur est plus épais et le corps plus long (ils ne tournent pas) ; à 36, on restait coincé sous le linteau.
     */
    public static final double DEPART_U = 30.0;
    /** Côté du poteau sous le coin intérieur du palier, px. */
    public static final double LANDING_POST = 2.0;
    /**
     * Escalier en U (HeraliZ, 23/12) : bord intérieur de chaque volée (20,5 px de large, 3 px de jour entre les deux),
     * profondeur du palier du fond et d'une marche de la seconde volée ; ouvert comme celui en L.
     */
    public static final double U_BORD = 22.5;
    public static final double U_PALIER = 16.0;
    public static final double U_RUN = 7.0;
    /**
     * One threshold everywhere (reservation, raster, render): a solid touches a block when its plan area inside the
     * block exceeds TOUCH px² and its y overlap exceeds TOUCH px. Geometry below it is dropped on both sides.
     */
    public static final double TOUCH = 0.05;
    /** Half thickness of the render envelope of a wall body (relief, straw, trim stay inside it). */
    public static final double RENDER_WALL_HALF = 3.5;
    /** Inradius of the render envelope of a corner post (every post contains the disc of radius 3.0 * sqrt2). */
    public static final double RENDER_POST = 4.3;
    /** How far the render envelope of an open leaf extends beyond its collision (handles, hinges). */
    public static final double RENDER_LEAF_SLACK = 1.5;
    /** Lowest render y of walls and leaves (door leaves reach into the slab below, §10.5). */
    public static final double RENDER_FOOT = -1.5;

    private PieceSolids() {
    }

    // ---------------------------------------------------------------- public entry points (building px)

    /**
     * Collision solids of a piece in a given state (door open bit, window insert) and variant (roofs), in building px.
     * Foundations add one skirt prism per column of {@code skirt} (aligned with {@link Footprints#columns}).
     */
    public static List<Prism> solids(PieceKey key, int state, long variant, @Nullable byte[] skirt) {
        List<Prism> out = transform(key, local(key, state, variant));
        if (key.kind().isFoundation() && skirt != null) {
            addSkirt(out, key, skirt);
        }
        return out;
    }

    /**
     * Everything the piece can ever occupy, in building px: closed, open and window-insert solids of walls (doors
     * open and closed), the full {@code [-FLOOR_T, ROOF_PEAK]} envelope of roofs whatever the variant, the solids of
     * other kinds. Collision blocks and world bounds derive from it.
     */
    public static List<Prism> envelope(PieceKey key) {
        PieceKind kind = key.kind();
        List<Prism> local = new ArrayList<>();
        if (kind.isWall()) {
            wall(local, kind, key.rot(), true, true, true, 24);
        } else if (kind == PieceKind.HATCH) {
            trappe(local, key, true, true, true);
        } else if (kind.isRoof()) {
            local.add(new Prism(Footprints.local(kind.shape), -FLOOR_T, ROOF_PEAK));
        } else if (kind.isRamp()) {
            // ramps reach their edges where they join a neighbour and are inset where they do not: both; the volume of
            // the old posts stays reserved (27/10: posts removed) so the blocks of ramps already built do not change
            local.addAll(Rampes.collision(key, 0L));
            local.addAll(Rampes.collision(key, kind.shape == PieceKind.Shape.TRIANGLE ? Rampes.MASQUE_TRIANGLE : Rampes.MASQUE_CARRE));
            local.addAll(Rampes.reservePoteaux(key));
        } else {
            local = local(key, 0, 0);
        }
        return transform(key, local);
    }

    /** The wall's closed body with its window insert (every solid within |n| <= WALL_HALF), in building px. */
    public static List<Prism> body(PieceKey key) {
        if (!key.kind().isWall()) {
            return transform(key, local(key, 0, 0));
        }
        List<Prism> local = new ArrayList<>();
        wall(local, key.kind(), key.rot(), true, false, true, 24);
        return transform(key, local);
    }

    /** The thick wall slab over the whole edge and height (u 0..48, |n| <= WALL_HALF), in building px. */
    public static Prism wallSlab(PieceKey key) {
        double top = PieceKey.UNIT_H * key.topUnits();
        return new Prism(EdgeFrame.of(0).rect(0, CELL, -WALL_HALF, WALL_HALF), 0, top).transform(Placement.of(key));
    }

    /**
     * Render envelope in building px: every mesh vertex of the piece lies in its collision or in these prisms. Walls:
     * the body slab widened to |n| <= {@link #RENDER_WALL_HALF}, a 12-sided post of inradius {@link #RENDER_POST} at
     * each end and the open leaves widened by {@link #RENDER_LEAF_SLACK}, from {@link #RENDER_FOOT} up. Other kinds:
     * their {@link #envelope}.
     */
    public static List<Prism> renderEnvelope(PieceKey key) {
        if (!key.kind().isWall()) {
            return envelope(key);
        }
        List<Prism> local = new ArrayList<>();
        double top = PieceKey.UNIT_H * key.topUnits();
        EdgeFrame f = EdgeFrame.of(0);
        local.add(new Prism(f.rect(0, CELL, -RENDER_WALL_HALF, RENDER_WALL_HALF), RENDER_FOOT, top));
        // regular 12-gon with vertices on the lattice directions: inradius = R cos 15°
        double r = RENDER_POST / 0.9659;
        for (double u : new double[]{0, CELL}) {
            double[][] post = new double[12][];
            for (int k = 0; k < 12; k++) {
                post[k] = new double[]{u + r * Dirs.ex(k), r * Dirs.ez(k)};
            }
            local.add(new Prism(post, RENDER_FOOT, top));
        }
        if (key.kind().hasDoor() && !key.kind().isFrame()) {
            List<Prism> leaves = new ArrayList<>();
            openLeaves(leaves, key.kind(), EdgeFrame.of(key.rot()));
            for (Prism p : leaves) {
                double[] b = Poly.bounds(p.poly());
                local.add(Prism.box(b[0] - RENDER_LEAF_SLACK, b[1] - RENDER_LEAF_SLACK, b[2] + RENDER_LEAF_SLACK, b[3] + RENDER_LEAF_SLACK,
                    RENDER_FOOT, DOOR_H + RENDER_LEAF_SLACK));
            }
        }
        return transform(key, local);
    }

    /**
     * A door's swing region: its open leaves on the swing side, y 0..DOOR_H, in building px; the raised leaf of a ladder
     * hatch; empty for other kinds (a garage door rolls up inside its own wall).
     */
    public static List<Prism> swing(PieceKey key) {
        List<Prism> local = new ArrayList<>();
        if (key.kind() == PieceKind.HATCH) {
            turnInto(local, List.of(battantLeve(passage0(key))), key.rot() & 3);
        } else if (key.kind().hasDoor() && !key.kind().isFrame()) {
            openLeaves(local, key.kind(), EdgeFrame.of(key.rot()));
        }
        return transform(key, local);
    }

    /**
     * Les battants d'une porte, ouverts ou fermés, en px du bâtiment (HeraliZ) : là où il faut viser pour l'ouvrir ou la
     * fermer. Vide pour une autre pièce.
     */
    public static List<Prism> battants(PieceKey key, boolean ouvert) {
        List<Prism> local = new ArrayList<>();
        if (key.kind() == PieceKind.HATCH) {
            // ouverte : le battant levé, ou le bord du passage (d'en bas comme d'en haut)
            double a = passage0(key), m = ouvert ? 1.0 : 0;
            Prism bord = Prism.box(a - m, a - m, CELL - a + m, CELL - a + m, -FLOOR_T, 0);
            turnInto(local, ouvert ? List.of(battantLeve(a), bord) : List.of(bord), key.rot() & 3);
        } else if (key.kind() == PieceKind.GARAGE) {
            double c = CELL / 2.0;
            local.add(new Prism(EdgeFrame.of(key.rot()).rect(c - CADRE_W / 2, c + CADRE_W / 2, -CAISSON_HALF, CAISSON_HALF),
                ouvert ? RIDEAU_OUVERT : 0, CADRE_H));
        } else if (key.kind().hasDoor()) {
            EdgeFrame f = EdgeFrame.of(key.rot());
            if (ouvert) {
                openLeaves(local, key.kind(), f);
            } else {
                double c = CELL / 2.0;
                double h = key.kind() == PieceKind.DOORWAY ? DOOR_W / 2 : DOOR_W;
                local.add(new Prism(f.rect(c - h, c + h, -LEAF_HALF, LEAF_HALF), 0, DOOR_H));
            }
        }
        return transform(key, local);
    }

    /**
     * Le point visé (coordonnées du monde) est sur un battant de la porte {@code key}, ouverte ou fermée, à 2 px près
     * (HeraliZ) : une porte s'ouvre ou se ferme en visant la porte elle-même, pas son encadrement. Partagé par le serveur
     * (StructureService) et le jeu du joueur (portes visées avec une arme en main).
     */
    public static boolean viseBattant(PieceKey key, boolean ouvert, net.minecraft.world.phys.Vec3 hit) {
        net.minecraft.core.BlockPos o = key.origin();
        double x = (hit.x - o.getX()) * 16.0, y = (hit.y - o.getY()) * 16.0, z = (hit.z - o.getZ()) * 16.0;
        double marge = 2.0;
        for (Prism pr : battants(key, ouvert)) {
            double[] b = Poly.bounds(pr.poly());
            if (x >= b[0] - marge && x <= b[2] + marge && z >= b[1] - marge && z <= b[3] + marge
                && y >= pr.y0() - marge && y <= pr.y1() + marge) {
                return true;
            }
        }
        return false;
    }

    // ---------------------------------------------------------------- local definitions

    /** Solids in the local frame (u, y, v), without skirt. */
    public static List<Prism> local(PieceKey key, int state, long variant) {
        List<Prism> out = new ArrayList<>();
        PieceKind kind = key.kind();
        switch (kind) {
            case FOUNDATION, TRI_FOUNDATION -> out.add(new Prism(Footprints.local(kind.shape), -FOUNDATION_T, 0));
            case FLOOR, TRI_FLOOR -> out.add(new Prism(Footprints.local(kind.shape), -FLOOR_T, 0));
            case ROOF, TRI_ROOF -> out.addAll(RoofField.of(kind.shape, variant).collision());
            case HATCH -> trappe(out, key, (state & Piece.STATE_OPEN) == 0, (state & Piece.STATE_OPEN) != 0, false);
            case WALL, HALF_WALL, DOORWAY, DOUBLE_DOORWAY, WINDOW, WALL_FRAME, GARAGE, LOW_WALL -> {
                boolean open = (state & Piece.STATE_OPEN) != 0;
                boolean insert = (state & Piece.INSERT_MASK) != 0;
                if (kind.hasDoor()) {
                    // HeraliZ : Piece.STATE_SAS no longer changes anything (20/10, CRac 1.14.0): an open door is open
                    insert = false;
                }
                wall(out, kind, key.rot(), !open, open, insert, halfTop(kind, variant));
            }
            case STAIRS_L -> stairsL(out, key.rot());
            case STAIRS_U -> stairsU(out, key.rot());
            case STAIRS_SPIRAL -> colimacon(out, key.rot());
            case RAMP, TRI_RAMP -> out.addAll(Rampes.collision(key, variant));
        }
        return out;
    }

    private static List<Prism> transform(PieceKey key, List<Prism> local) {
        Placement p = Placement.of(key);
        List<Prism> out = new ArrayList<>(local.size());
        for (Prism prism : local) {
            out.add(prism.transform(p));
        }
        return out;
    }

    private static void addSkirt(List<Prism> out, PieceKey key, byte[] skirt) {
        List<int[]> cols = Footprints.columns(key);
        double[][] poly = Footprints.solidPolygon(key);
        double bottom = key.baseY() - FOUNDATION_T;
        // bas de la jupe sur la grille des blocs : une fondation à mi-hauteur (h impair, marches du 06/11) a sa dalle
        // décalée d'un demi-bloc ; sa jupe descend jusqu'au sol, même sans rang entier (d = 0). h pair : comme avant
        double rangDalle = (slabRow(key) - key.origin().getY()) * 16.0;
        for (int i = 0; i < cols.size() && i < skirt.length; i++) {
            int d = skirt[i];
            double low = rangDalle - 16.0 * d;
            if (low >= bottom - 1e-9) continue;
            double x0 = (cols.get(i)[0] - key.origin().getX()) * 16.0;
            double z0 = (cols.get(i)[1] - key.origin().getZ()) * 16.0;
            double[][] col = Poly.clipRect(poly, x0, z0, x0 + 16, z0 + 16);
            if (col != null) {
                out.add(new Prism(col, low, bottom));
            }
        }
    }

    // ---------------------------------------------------------------- walls

    /** Physical top of a half wall (px): 24 when something rests on it, else {@link #HALF_WALL_LOW}. */
    public static double halfTop(PieceKind kind, long variant) {
        return kind == PieceKind.HALF_WALL && (variant & fr.heraliz.crac.build.logic.Variants.HALF_LOADED) == 0 ? HALF_WALL_LOW : 24;
    }

    /** Wall parts in the edge-local frame: the frame, plus the closed leaf, the open leaves and the window insert. */
    private static void wall(List<Prism> out, PieceKind kind, int rot, boolean closedLeaf, boolean openLeaves, boolean insert,
                             double halfTop) {
        EdgeFrame f = EdgeFrame.of(rot);
        double l = CELL;
        double c = l / 2.0;
        double t = WALL_HALF;
        switch (kind) {
            case WALL -> out.add(new Prism(f.rect(0, l, -t, t), 0, 48));
            case HALF_WALL -> out.add(new Prism(f.rect(0, l, -t, t), 0, halfTop));
            case LOW_WALL -> out.add(new Prism(f.rect(0, l, -t, t), 0, MURET));
            case WALL_FRAME, GARAGE -> {
                double h = CADRE_W / 2;
                out.add(new Prism(f.rect(0, c - h, -t, t), 0, 48));
                out.add(new Prism(f.rect(c + h, l, -t, t), 0, 48));
                out.add(new Prism(f.rect(c - h, c + h, -t, t), CADRE_H, 48));
                if (kind == PieceKind.GARAGE) {
                    out.add(new Prism(f.rect(c - h, c + h, -CAISSON_HALF, CAISSON_HALF), RIDEAU_BAS, CADRE_H));
                    if (closedLeaf || openLeaves) {
                        out.add(new Prism(f.rect(c - h, c + h, -LEAF_HALF, LEAF_HALF), closedLeaf ? 0 : RIDEAU_OUVERT, RIDEAU_BAS));
                    }
                }
            }
            case DOORWAY, DOUBLE_DOORWAY -> {
                double h = kind == PieceKind.DOORWAY ? DOOR_W / 2 : DOOR_W;
                out.add(new Prism(f.rect(0, c - h, -t, t), 0, 48));
                out.add(new Prism(f.rect(c + h, l, -t, t), 0, 48));
                out.add(new Prism(f.rect(c - h, c + h, -t, t), DOOR_H, 48));
                if (closedLeaf) {
                    out.add(new Prism(f.rect(c - h, c + h, -LEAF_HALF, LEAF_HALF), 0, DOOR_H));
                }
                if (openLeaves) {
                    openLeaves(out, kind, f);
                }
            }
            case WINDOW -> {
                double h = WINDOW_W / 2;
                out.add(new Prism(f.rect(0, c - h, -t, t), 0, 48));
                out.add(new Prism(f.rect(c + h, l, -t, t), 0, 48));
                out.add(new Prism(f.rect(c - h, c + h, -t, t), 0, WINDOW_SILL));
                out.add(new Prism(f.rect(c - h, c + h, -t, t), WINDOW_HEAD, 48));
                if (insert) {
                    out.add(new Prism(f.rect(c - h, c + h, -LEAF_HALF, LEAF_HALF), WINDOW_SILL, WINDOW_HEAD));
                }
            }
            default -> {
            }
        }
    }

    /** Open leaves folded beside the opening on the swing side (+n of the frame), not into it. */
    private static void openLeaves(List<Prism> out, PieceKind kind, EdgeFrame f) {
        double c = CELL / 2.0;
        double h = kind == PieceKind.DOORWAY ? DOOR_W / 2 : DOOR_W;
        out.add(new Prism(f.rect(c - h - LEAF_OPEN_T, c - h, LEAF_OPEN_N0, LEAF_OPEN_N1), 0, DOOR_H));
        if (kind == PieceKind.DOUBLE_DOORWAY) {
            out.add(new Prism(f.rect(c + h, c + h + LEAF_OPEN_T, LEAF_OPEN_N0, LEAF_OPEN_N1), 0, DOOR_H));
        }
    }

    // ---------------------------------------------------------------- stairs / ramps

    /**
     * L stairs (rot 0, before the mirror u -> 48 - u of bit 2 and the quarter turns of bits 0-1 about (24, 24)): flight
     * 1 along the west side climbing towards -v, a landing in the north-west quarter, flight 2 along the north side
     * climbing towards +u to the next level (exit on the east side). Open stairs (HeraliZ, 26/10): every step and the
     * landing are {@link #TREAD_T} px boards with nothing under them but a post at the landing's inner corner, so the
     * space under the second flight is free; the south-east quarter is empty.
     */
    private static void stairsL(List<Prism> out, int rot) {
        List<Prism> parts = new ArrayList<>();
        double in = INSET;
        double mid = CELL / 2;
        double run = (DEPART - mid) / 3;
        for (int s = 0; s < 3; s++) {   // la 4e montée est celle du palier
            double top = STEP_RISE * (s + 1);
            parts.add(Prism.box(in, DEPART - run * (s + 1), mid, DEPART - run * s, Math.max(0, top - TREAD_T), top));
        }
        double landing = 4 * STEP_RISE;
        parts.add(Prism.box(in, in, mid, mid, landing - TREAD_T, landing));
        parts.add(Prism.box(mid - LANDING_POST, mid - LANDING_POST, mid, mid, 0, landing - TREAD_T));
        for (int s = 0; s < 4; s++) {
            double top = landing + STEP_RISE * (s + 1);
            parts.add(Prism.box(mid + STEP_RUN * s, in, mid + STEP_RUN * (s + 1), mid, top - TREAD_T, top));
        }
        turnInto(out, parts, rot);
    }

    /**
     * U stairs (HeraliZ, 23/12; rot 0, before the mirror and the quarter turns): flight 1 along the west side climbing
     * towards -v, a landing across the whole north side, flight 2 along the east side climbing back towards +v to the next
     * level, above the entry. Open like the L stairs: boards of {@link #TREAD_T} px, a post under the landing's front edge.
     */
    private static void stairsU(List<Prism> out, int rot) {
        List<Prism> parts = new ArrayList<>();
        double in = INSET;
        double far = CELL - in;
        double fond = in + U_PALIER;
        double landing = 4 * STEP_RISE;
        double run = (DEPART_U - fond) / 3;
        for (int s = 0; s < 3; s++) {   // la 4e montée est celle du palier
            double top = STEP_RISE * (s + 1);
            parts.add(Prism.box(in, DEPART_U - run * (s + 1), U_BORD, DEPART_U - run * s, Math.max(0, top - TREAD_T), top));
        }
        parts.add(Prism.box(in, in, far, fond, landing - TREAD_T, landing));
        parts.add(Prism.box(CELL / 2 - LANDING_POST / 2, fond - LANDING_POST, CELL / 2 + LANDING_POST / 2, fond, 0, landing - TREAD_T));
        for (int s = 0; s < 4; s++) {
            double v0 = fond + U_RUN * s;
            double top = landing + STEP_RISE * (s + 1);
            parts.add(Prism.box(CELL - U_BORD, v0, far, v0 + U_RUN, top - TREAD_T, top));
        }
        turnInto(out, parts, rot);
    }

    /**
     * Escalier en colimaçon (HeraliZ, 23/12 ; rot 0, avant le miroir et les quarts de tour) : huit marches en éventail autour du
     * poteau, la première à gauche de l'entrée (côté +v), la dernière à droite, au-dessus de l'entrée. Ouvert comme les
     * autres : des planches de {@link #TREAD_T} px.
     */
    private static void colimacon(List<Prism> out, int rot) {
        List<Prism> parts = new ArrayList<>();
        for (int s = 0; s < 8; s++) {
            double top = STEP_RISE * (s + 1);
            parts.add(new Prism(marcheColimacon(s), Math.max(0, top - TREAD_T), top));
        }
        double m = CELL / 2, p = COLIMACON_POTEAU;
        parts.add(Prism.box(m - p, m - p, m + p, m + p, 0, CELL));
        turnInto(out, parts, rot);
    }

    /**
     * Contour de la marche {@code s} (0..7) du colimaçon, repère local : du milieu au bord de la case, dans le sens de la montée.
     * La première tient toute la largeur de l'entrée, à {@link #DEPART} (hors du linteau) : on y arrive de face comme par le
     * bord. Le reste du tour, du coin de l'entrée (45°) à la sortie (360°), est coupé en huit parts égales.
     */
    public static double[][] marcheColimacon(int s) {
        double m = CELL / 2, part = 315.0 / 8, a = 45 + part * s, b = a + part;
        List<double[]> out = new ArrayList<>(5);
        out.add(new double[]{m, m});
        if (s == 0) {
            out.add(new double[]{m, DEPART});
            out.add(new double[]{INSET, DEPART});
        } else {
            out.add(bordColimacon(a));
            for (double coin = 135; coin < 360; coin += 90) {
                if (coin > a && coin < b) {
                    out.add(bordColimacon(coin));
                }
            }
        }
        out.add(bordColimacon(b));
        return out.toArray(new double[0][]);
    }

    /** Point du bord des marches du colimaçon à {@code angle} degrés de l'entrée (+v), en tournant vers -u. */
    private static double[] bordColimacon(double angle) {
        double m = CELL / 2, x = -Math.sin(Math.toRadians(angle)), z = Math.cos(Math.toRadians(angle));
        double r = (m - INSET) / Math.max(Math.abs(x), Math.abs(z));
        return new double[]{m + r * x, m + r * z};
    }

    // ---------------------------------------------------------------- ladder hatch (HeraliZ, 23/12)

    /** Battant levé d'une trappe ouverte, au côté opposé à l'échelle (rot 0). */
    private static Prism battantLeve(double a) {
        double b = CELL - a;
        return Prism.box(a, b - ECHELLE_T, b, b, 0, b - a);
    }

    /**
     * Bord du passage d'une trappe, px de la case (l'autre bord est à {@code CELL} moins lui) : 16, le bloc du milieu, dans une
     * case droite ; 14 dans une case tournée de 30 ou 60° : le corps du joueur ne tourne pas avec elle et ne passait plus
     * entre l'échelle et le battant levé (essai en vrai jeu du 23/12).
     */
    public static double passage0(PieceKey key) {
        return key.orient() % 3 == 0 ? PASSAGE_DROIT : PASSAGE_BIAIS;
    }

    /**
     * Trappe à échelle : le plancher autour du passage, l'échelle, puis le battant fermé ou levé. {@code reserve} : en plus,
     * tout le passage sous le plancher (là où l'on grimpe) : ses cases appartiennent à la pièce, sans rien de solide.
     */
    private static void trappe(List<Prism> out, PieceKey key, boolean fermee, boolean ouverte, boolean reserve) {
        List<Prism> p = new ArrayList<>();
        double a = passage0(key), b = CELL - a;
        p.add(Prism.box(0, 0, CELL, a, -FLOOR_T, 0));
        p.add(Prism.box(0, b, CELL, CELL, -FLOOR_T, 0));
        p.add(Prism.box(0, a, a, b, -FLOOR_T, 0));
        p.add(Prism.box(b, a, CELL, b, -FLOOR_T, 0));
        p.add(Prism.box(a + 1.5, a, b - 1.5, a + ECHELLE_T, ECHELLE_BAS, -FLOOR_T));
        if (fermee) {
            p.add(Prism.box(a, a, b, b, -FLOOR_T, 0));
        }
        if (ouverte) {
            p.add(battantLeve(a));
        }
        if (reserve) {
            p.add(Prism.box(a, a, b, b, ECHELLE_BAS, -FLOOR_T));
        }
        turnInto(out, p, key.rot() & 3);
    }

    /** Contour du passage d'une trappe, px du bâtiment. */
    public static double[][] passage(PieceKey key) {
        double a = passage0(key), b = CELL - a;
        return Placement.of(key).apply(new double[][]{{a, a}, {b, a}, {b, b}, {a, b}});
    }

    /** Le point du monde (pieds d'un joueur) est dans le passage de l'échelle d'une trappe, sous son plancher : on y grimpe. */
    public static boolean dansEchelle(PieceKey key, double x, double y, double z) {
        double dy = (y - key.origin().getY()) * 16.0 - key.baseY();
        if (dy < ECHELLE_BAS - 1 || dy > -0.25) {
            return false;
        }
        Placement p = Placement.of(key);
        double bx = (x - key.origin().getX()) * 16.0, bz = (z - key.origin().getZ()) * 16.0;
        double u = p.u(bx, bz), v = p.v(bx, bz);
        double a = passage0(key) - 2, b = CELL - a;
        return u > a && u < b && v > a && v < b;
    }

    /** Glissement de côté rattrapé par tick en haut d'une échelle de trappe, blocs ({@link #tenirEchelle}). */
    private static final double RATTRAPAGE = 0.05;

    /**
     * HeraliZ (24/12) : sur l'échelle d'une trappe, un joueur qui pousse vers elle sans la viser bien en face glissait de côté et
     * retombait (une montée sur deux à 20° près) : Minecraft le laisse filer le long d'une échelle, et celle-ci n'a ni mur ni
     * bloc à côté. Il est maintenant ramené au milieu. Qui pousse franchement de côté s'en va comme avant. Décidé par le jeu du
     * joueur seulement : lui seul sait de quel côté il pousse, et le pas qu'il annonce est ordinaire pour le serveur.
     *
     * @param ix direction poussée par le joueur (x, z), de n'importe quelle longueur : l'élan gardé du sol, lui, ne compte pas
     * @return le pas (x, z) corrigé, ou null si rien ne change
     */
    @Nullable
    public static double[] tenirEchelle(PieceKey key, double x, double z, double dx, double dz, double ix, double iz) {
        Placement p = Placement.of(key);
        double m = CELL / 2;
        double[] l = Poly.rotateCell(new double[][]{{m, 0}}, key.rot() & 3)[0];
        double ex = (p.x(l[0], l[1]) - p.x(m, m)) / m, ez = (p.z(l[0], l[1]) - p.z(m, m)) / m;   // vers l'échelle
        double pousse = ix * ex + iz * ez, cote = ix * -ez + iz * ex;
        if (pousse <= 0 || Math.abs(cote) > 1.2 * pousse) {
            return null;   // à plus de 50° de l'échelle
        }
        double vers = dx * ex + dz * ez;
        double ici = (x - key.origin().getX() - p.x(m, m) / 16.0) * -ez + (z - key.origin().getZ() - p.z(m, m) / 16.0) * ex;
        double c = Math.max(-RATTRAPAGE, Math.min(RATTRAPAGE, -ici));
        return new double[]{vers * ex - c * ez, vers * ez + c * ex};
    }

    /** Mirror (stairs bit 2) then turn by {@code rot & 3} quarter turns about the square centre. */
    private static void turnInto(List<Prism> out, List<Prism> parts, int rot) {
        boolean mirror = (rot & 4) != 0;
        for (Prism p : parts) {
            double[][] poly = mirror ? Poly.mirrorCell(p.poly()) : p.poly();
            out.add(new Prism(Poly.rotateCell(poly, rot & 3), p.y0(), p.y1()));
        }
    }

    // ---------------------------------------------------------------- blocks

    /** Whether the building-px prism touches block (bx, by, bz) of the building (offsets from the origin, blocks). */
    public static boolean touches(Prism p, int bx, int by, int bz) {
        double y0 = by * 16.0;
        double ya = Math.max(p.y0(), y0);
        double yb = Math.min(p.y1(), y0 + 16.0);
        if (yb - ya <= TOUCH) {
            return false;
        }
        double x0 = bx * 16.0;
        double z0 = bz * 16.0;
        if (p.maxX() <= x0 || p.minX() >= x0 + 16 || p.maxZ() <= z0 || p.minZ() >= z0 + 16) {
            return false;
        }
        double[][] c = Poly.clipRect(p.poly(), x0, z0, x0 + 16, z0 + 16);
        return c != null && Poly.area(c) > TOUCH;
    }

    /** Blocks (offsets from the building origin) touched by a set of building-px prisms, added to {@code out}. */
    public static void touchedBlocks(List<Prism> prisms, LongSet out) {
        for (Prism p : prisms) {
            int x0 = (int) Math.floor(p.minX() / 16.0);
            int x1 = (int) Math.floor(p.maxX() / 16.0);
            int z0 = (int) Math.floor(p.minZ() / 16.0);
            int z1 = (int) Math.floor(p.maxZ() / 16.0);
            int y0 = (int) Math.floor(p.y0() / 16.0);
            int y1 = (int) Math.floor(p.y1() / 16.0);
            for (int by = y0; by <= y1; by++) {
                for (int bz = z0; bz <= z1; bz++) {
                    for (int bx = x0; bx <= x1; bx++) {
                        if (touches(p, bx, by, bz)) {
                            out.add(BlockPos.asLong(bx, by, bz));
                        }
                    }
                }
            }
        }
    }

    /**
     * Collision blocks of a piece: the blocks touched by its {@link #envelope}, absolute. Derived from the key alone,
     * so both sides agree without knowing skirts or skipped blocks.
     */
    public static List<BlockPos> collisionBlocks(PieceKey key) {
        return reservedBlocks(key, null);
    }

    /**
     * Blocks a piece reserves, absolute and sorted by (y, z, x): its collision blocks plus, for foundations, the skirt
     * blocks of each column below the slab. Placement keeps the ones it may write and the piece persists that list.
     */
    public static List<BlockPos> reservedBlocks(PieceKey key, @Nullable byte[] skirt) {
        LongSet rel = new LongOpenHashSet();
        touchedBlocks(envelope(key), rel);
        BlockPos o = key.origin();
        if (key.kind().isFoundation() && skirt != null) {
            List<int[]> cols = Footprints.columns(key);
            int slab = slabRow(key) - o.getY();
            for (int i = 0; i < cols.size() && i < skirt.length; i++) {
                for (int d = 1; d <= skirt[i]; d++) {
                    rel.add(BlockPos.asLong(cols.get(i)[0] - o.getX(), slab - d, cols.get(i)[1] - o.getZ()));
                }
            }
        }
        List<BlockPos> out = new ArrayList<>(rel.size());
        rel.forEach((long l) -> out.add(o.offset(BlockPos.getX(l), BlockPos.getY(l), BlockPos.getZ(l))));
        out.sort(ORDER);
        return out;
    }

    /** Absolute y of a foundation's slab blocks (the skirt starts one block below). */
    public static int slabRow(PieceKey key) {
        return key.origin().getY() + Math.floorDiv(24 * key.h() - (int) FOUNDATION_T, 16);
    }

    /** Reserved block order: by y, then z, then x. */
    public static final Comparator<BlockPos> ORDER = Comparator.comparingInt((BlockPos p) -> p.getY())
        .thenComparingInt(p -> p.getZ()).thenComparingInt(p -> p.getX());

    /** World box (blocks) of the piece's {@link #envelope}. */
    public static AABB worldBounds(PieceKey key) {
        double[] b = boundsPx(envelope(key));
        BlockPos o = key.origin();
        return new AABB(o.getX() + b[0] / 16.0, o.getY() + b[1] / 16.0, o.getZ() + b[2] / 16.0,
            o.getX() + b[3] / 16.0, o.getY() + b[4] / 16.0, o.getZ() + b[5] / 16.0);
    }

    /** {minX, minY, minZ, maxX, maxY, maxZ} of building-px prisms. */
    public static double[] boundsPx(List<Prism> prisms) {
        double[] b = {Double.MAX_VALUE, Double.MAX_VALUE, Double.MAX_VALUE, -Double.MAX_VALUE, -Double.MAX_VALUE, -Double.MAX_VALUE};
        for (Prism p : prisms) {
            b[0] = Math.min(b[0], p.minX());
            b[1] = Math.min(b[1], p.y0());
            b[2] = Math.min(b[2], p.minZ());
            b[3] = Math.max(b[3], p.maxX());
            b[4] = Math.max(b[4], p.y1());
            b[5] = Math.max(b[5], p.maxZ());
        }
        return b;
    }

    /** The collision block closest to the piece's centre (first in reserved order on ties). */
    public static BlockPos centreBlock(PieceKey key) {
        Vec3 c = key.centreWorld();
        BlockPos best = null;
        double bestD = Double.MAX_VALUE;
        for (BlockPos p : collisionBlocks(key)) {
            double dx = p.getX() + 0.5 - c.x;
            double dy = p.getY() + 0.5 - c.y;
            double dz = p.getZ() + 0.5 - c.z;
            double d = dx * dx + dy * dy + dz * dz;
            if (d < bestD) {
                bestD = d;
                best = p;
            }
        }
        return best != null ? best : key.anchorBlock();
    }
}
