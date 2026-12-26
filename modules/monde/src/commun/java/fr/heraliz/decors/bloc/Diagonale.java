package fr.heraliz.decors.bloc;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.SimpleWaterloggedBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Pièce en pente, lisse, qui se suit de bloc en bloc (contreventement, flèche de grue, câble de pont). « facing » : le côté vers lequel elle monte ;
 * elle passe au milieu du bloc et ses bouts tombent sur les coins : une suite de pièces ne fait qu'une seule barre. Rien d'animé ; la collision est
 * faite de petites boîtes le long de la barre (aucune pour le câble). Modèles, images et états : modules/monde/outils/pieces_pente.py.
 */
public abstract class Diagonale extends Block implements SimpleWaterloggedBlock {
    public static final DirectionProperty FACING = BlockStateProperties.HORIZONTAL_FACING;
    public static final BooleanProperty WATERLOGGED = BlockStateProperties.WATERLOGGED;

    /**
     * Pente : « 1x2 » monte de 1 pour 2 d'avance, « 2x1 » de 2 pour 1. Départ et arrivée en points, pour une pièce qui monte vers l'est.
     * « plate_bas » et « droite_bord » : posées sur le bord de la case, à la suite d'une pente (« plate » et « droite » passent au milieu) ; « plate_haut » : contre le tablier ou le plafond, poutre seulement.
     */
    public enum Pente implements StringRepresentable {
        UN("1x1", 0, 0, 16, 16), DOUCE_BAS("1x2_bas", 0, 0, 16, 8), DOUCE_HAUT("1x2_haut", 0, 8, 16, 16), RAIDE_BAS("2x1_bas", 0, 0, 8, 16),
        RAIDE_HAUT("2x1_haut", 8, 0, 16, 16), PLATE("plate", 0, 8, 16, 8), DROITE("droite", 8, 0, 8, 16), CROISEE("croisee", 0, 0, 16, 16),
        PLATE_BAS("plate_bas", 0, 0, 16, 0), DROITE_BORD("droite_bord", 0, 0, 0, 16), PLATE_HAUT("plate_haut", 0, 12, 16, 12),
        QUART_1("1x4_1", 0, 0, 16, 4), QUART_2("1x4_2", 0, 4, 16, 8), QUART_3("1x4_3", 0, 8, 16, 12), QUART_4("1x4_4", 0, 12, 16, 16);

        private final String nom;
        final double x0, y0, x1, y1;

        Pente(String nom, double x0, double y0, double x1, double y1) {
            this.nom = nom;
            this.x0 = x0;
            this.y0 = y0;
            this.x1 = x1;
            this.y1 = y1;
        }

        boolean quart() {
            return ordinal() >= QUART_1.ordinal();
        }

        boolean bord() {
            return this == PLATE_BAS || this == DROITE_BORD || this == PLATE_HAUT;
        }

        @Override
        public String getSerializedName() {
            return nom;
        }
    }

    /** Bouts fermés de la poutre : là où aucune autre pièce ne la continue. */
    public enum Bout implements StringRepresentable {
        NON("non"), BAS("bas"), HAUT("haut"), DEUX("deux");

        private final String nom;

        Bout(String nom) {
            this.nom = nom;
        }

        @Override
        public String getSerializedName() {
            return nom;
        }
    }

    protected Diagonale(Properties p) {
        super(p);
    }

    /** Barre de (x0, y0) à (x1, y1), demi-épaisseur e, au milieu du bloc : quatre boîtes le long de la pente, coupées à la case, tournées vers « vers ». */
    static VoxelShape barre(double x0, double y0, double x1, double y1, double e, Direction vers) {
        double l = Math.hypot(x1 - x0, y1 - y0), mx = e * Math.abs(y1 - y0) / l, my = e * Math.abs(x1 - x0) / l;
        VoxelShape s = Shapes.empty();
        int n = x0 == x1 || y0 == y1 ? 1 : 4;
        for (int i = 0; i < n; i++) {
            double xa = x0 + (x1 - x0) * i / n, xb = x0 + (x1 - x0) * (i + 1) / n, ya = y0 + (y1 - y0) * i / n, yb = y0 + (y1 - y0) * (i + 1) / n;
            double a = borne(Math.min(xa, xb) - mx), b = borne(Math.max(xa, xb) + mx), c = borne(Math.min(ya, yb) - my), d = borne(Math.max(ya, yb) + my);
            if (b - a > 0.01 && d - c > 0.01) s = Shapes.or(s, switch (vers) {
                case SOUTH -> Block.box(8 - e, c, a, 8 + e, d, b);
                case WEST -> Block.box(16 - b, c, 8 - e, 16 - a, d, 8 + e);
                case NORTH -> Block.box(8 - e, c, 16 - b, 8 + e, d, 16 - a);
                default -> Block.box(a, c, 8 - e, b, d, 8 + e);
            });
        }
        return s;
    }

    private static double borne(double v) {
        return Math.max(0, Math.min(16, v));
    }

    /** Formes de toutes les pentes, dans les quatre sens. */
    static VoxelShape[][] formes(double e) {
        VoxelShape[][] f = new VoxelShape[4][Pente.values().length];
        for (Direction d : Direction.Plane.HORIZONTAL)
            for (Pente p : Pente.values()) {
                VoxelShape s = barre(p.x0, p.y0, p.x1, p.y1, e, d);
                f[d.get2DDataValue()][p.ordinal()] = p == Pente.CROISEE ? Shapes.or(s, barre(0, 16, 16, 0, e, d)) : s;
            }
        return f;
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(FACING, WATERLOGGED);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext c) {
        return defaultBlockState().setValue(FACING, c.getHorizontalDirection()).setValue(WATERLOGGED, c.getLevel().getFluidState(c.getClickedPos()).getType() == Fluids.WATER);
    }

    @Override
    public BlockState updateShape(BlockState s, Direction d, BlockState voisin, LevelAccessor l, BlockPos p, BlockPos q) {
        if (s.getValue(WATERLOGGED)) l.scheduleTick(p, Fluids.WATER, Fluids.WATER.getTickDelay(l));
        return s;
    }

    @Override
    public FluidState getFluidState(BlockState s) {
        return s.getValue(WATERLOGGED) ? Fluids.WATER.getSource(false) : Fluids.EMPTY.defaultFluidState();
    }

    @Override
    public BlockState rotate(BlockState s, Rotation r) {
        return s.setValue(FACING, r.rotate(s.getValue(FACING)));
    }

    @Override
    public BlockState mirror(BlockState s, Mirror m) {
        return s.rotate(m.getRotation(s.getValue(FACING)));
    }

    /** Pas d'ombre de coin sur les blocs voisins : une barre fine n'assombrit pas un mur. */
    @Override
    public float getShadeBrightness(BlockState s, BlockGetter l, BlockPos p) {
        return 1.0f;
    }

    @Override
    public boolean propagatesSkylightDown(BlockState s, BlockGetter l, BlockPos p) {
        return !s.getValue(WATERLOGGED);
    }

    @Override
    public boolean isPathfindable(BlockState s, BlockGetter l, BlockPos p, PathComputationType t) {
        return false;
    }

    /** Poutre pleine. */
    public static final class Poutre extends Diagonale {
        public static final EnumProperty<Pente> PENTE = EnumProperty.create("pente", Pente.class, p -> !p.quart());
        public static final EnumProperty<Bout> BOUT = EnumProperty.create("bout", Bout.class);
        private final VoxelShape[][] formes;

        public Poutre(Properties p, double demiEpaisseur) {
            super(p);
            formes = formes(demiEpaisseur);
            registerDefaultState(stateDefinition.any().setValue(FACING, Direction.EAST).setValue(WATERLOGGED, false).setValue(PENTE, Pente.UN).setValue(BOUT, Bout.DEUX));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
            super.createBlockStateDefinition(b);
            b.add(PENTE, BOUT);
        }

        @Override
        public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
            return formes[s.getValue(FACING).get2DDataValue()][s.getValue(PENTE).ordinal()];
        }
    }

    /** Treillis d'un bloc de côté. */
    public static final class Treillis extends Diagonale {
        public static final EnumProperty<Pente> PENTE = EnumProperty.create("pente", Pente.class, p -> !p.quart() && p != Pente.CROISEE && p != Pente.PLATE_HAUT);
        private static final VoxelShape[][] FORMES = formes(7);

        public Treillis(Properties p) {
            super(p);
            registerDefaultState(stateDefinition.any().setValue(FACING, Direction.EAST).setValue(WATERLOGGED, false).setValue(PENTE, Pente.UN));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
            super.createBlockStateDefinition(b);
            b.add(PENTE);
        }

        @Override
        public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
            return FORMES[s.getValue(FACING).get2DDataValue()][s.getValue(PENTE).ordinal()];
        }
    }

    /** Câble de pont : on passe au travers ; « suspente » : un brin descend du câble au bas du bloc ; « droite » : la suspente seule. */
    public static final class Cable extends Diagonale {
        public static final EnumProperty<Pente> PENTE = EnumProperty.create("pente", Pente.class, p -> p != Pente.CROISEE && !p.bord());
        public static final BooleanProperty SUSPENTE = BooleanProperty.create("suspente");
        private static final VoxelShape[][] FORMES = formes(1.5);

        public Cable(Properties p) {
            super(p);
            registerDefaultState(stateDefinition.any().setValue(FACING, Direction.EAST).setValue(WATERLOGGED, false).setValue(PENTE, Pente.UN).setValue(SUSPENTE, false));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
            super.createBlockStateDefinition(b);
            b.add(PENTE, SUSPENTE);
        }

        @Override
        public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
            return FORMES[s.getValue(FACING).get2DDataValue()][s.getValue(PENTE).ordinal()];
        }

        @Override
        public VoxelShape getCollisionShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
            return Shapes.empty();
        }
    }

    /** Grande croix de 3 x 3 ou 4 x 4 blocs. La partie 0, près du milieu, porte tout le modèle ; les autres, le long des deux barres, seulement leur part des collisions. */
    public static final class Croix extends Diagonale {
        public static final IntegerProperty PARTIE = IntegerProperty.create("partie", 0, 7);
        /** Case de chaque partie (avance, hauteur), dans l'ordre de outils/ile/diagonales.py. */
        private static final int[][] TROIS = {{1, 1}, {0, 0}, {2, 2}, {0, 2}, {2, 0}}, QUATRE = {{1, 1}, {0, 0}, {2, 2}, {3, 3}, {0, 3}, {1, 2}, {2, 1}, {3, 0}};
        private final VoxelShape[][] formes = new VoxelShape[4][8];

        public Croix(Properties p, int taille) {
            super(p);
            int[][] cases = taille == 3 ? TROIS : QUATRE;
            for (Direction d : Direction.Plane.HORIZONTAL)
                for (int i = 0; i < 8; i++) {
                    VoxelShape s = Shapes.empty();
                    int a = cases[Math.min(i, cases.length - 1)][0], h = cases[Math.min(i, cases.length - 1)][1];
                    if (a == h) s = Shapes.or(s, barre(0, 0, 16, 16, 3, d));
                    if (a + h == taille - 1) s = Shapes.or(s, barre(0, 16, 16, 0, 3, d));
                    formes[d.get2DDataValue()][i] = s;
                }
            registerDefaultState(stateDefinition.any().setValue(FACING, Direction.EAST).setValue(WATERLOGGED, false).setValue(PARTIE, 0));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
            super.createBlockStateDefinition(b);
            b.add(PARTIE);
        }

        @Override
        public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
            return formes[s.getValue(FACING).get2DDataValue()][s.getValue(PARTIE)];
        }
    }
}
