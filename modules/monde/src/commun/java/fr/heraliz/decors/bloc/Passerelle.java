package fr.heraliz.decors.bloc;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Passerelle de corde et de planches de la nouvelle île (24/12) : planches, cordes et poteaux suivent la même courbe, au huitième de bloc près, et se tiennent
 * (avant : des dalles et des chaînes, coupées à chaque marche). « facing » : le côté vers lequel la pièce monte ; « niveau » : hauteur de son départ, en huitièmes
 * de bloc ; « pente » : huitièmes gagnés sur ce bloc. Rien d'animé. Images, modèles et états : modules/monde/outils/passerelles.py ; pose : outils/ile/passerelle.py.
 */
public abstract class Passerelle extends Block {
    public static final DirectionProperty FACING = BlockStateProperties.HORIZONTAL_FACING;
    public static final IntegerProperty NIVEAU = IntegerProperty.create("niveau", 1, 8);
    public static final IntegerProperty PENTE = IntegerProperty.create("pente", 0, 4);

    /** Bord de la passerelle, en regardant vers « facing ». */
    public enum Cote implements StringRepresentable {
        GAUCHE("gauche"), DROITE("droite");

        private final String nom;

        Cote(String nom) {
            this.nom = nom;
        }

        Cote autre() {
            return this == GAUCHE ? DROITE : GAUCHE;
        }

        @Override
        public String getSerializedName() {
            return nom;
        }
    }

    public static final EnumProperty<Cote> COTE = EnumProperty.create("cote", Cote.class);

    protected Passerelle(Properties p) {
        super(p);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext c) {
        return defaultBlockState().setValue(FACING, c.getHorizontalDirection());
    }

    @Override
    public BlockState rotate(BlockState s, Rotation r) {
        return s.setValue(FACING, r.rotate(s.getValue(FACING)));
    }

    @Override
    public BlockState mirror(BlockState s, Mirror m) {
        BlockState t = s.setValue(FACING, m.mirror(s.getValue(FACING)));
        return m != Mirror.NONE && t.hasProperty(COTE) ? t.setValue(COTE, t.getValue(COTE).autre()) : t;
    }

    @Override
    public float getShadeBrightness(BlockState s, BlockGetter l, BlockPos p) {
        return 1.0f;
    }

    @Override
    public boolean propagatesSkylightDown(BlockState s, BlockGetter l, BlockPos p) {
        return true;
    }

    /** Planches : on marche dessus, en pente douce (deux paliers par bloc). */
    public static final class Tablier extends Passerelle {
        public static final BooleanProperty TRAVERSE = BooleanProperty.create("traverse"), TROUEE = BooleanProperty.create("trouee");
        private static final VoxelShape[][][] FORMES = new VoxelShape[4][9][5];

        static {
            for (Direction d : Direction.Plane.HORIZONTAL)
                for (int n = 1; n <= 8; n++)
                    for (int p = 0; p < 5; p++) {
                        double bas = 2 * n + p * 0.5, haut = 2 * n + p * 1.5;
                        FORMES[d.get2DDataValue()][n][p] = p == 0 ? Block.box(0, bas - 2, 0, 16, bas, 16) : Shapes.or(moitie(d, false, bas), moitie(d, true, haut));
                    }
        }

        private static VoxelShape moitie(Direction d, boolean loin, double h) {
            boolean plus = (d == Direction.EAST || d == Direction.SOUTH) == loin;
            double a = plus ? 8 : 0, b = plus ? 16 : 8, y = Math.max(0, h - 2);
            return d.getAxis() == Direction.Axis.X ? Block.box(a, y, 0, b, h, 16) : Block.box(0, y, a, 16, h, b);
        }

        public Tablier(Properties p) {
            super(p);
            registerDefaultState(stateDefinition.any().setValue(FACING, Direction.EAST).setValue(NIVEAU, 8).setValue(PENTE, 0).setValue(TRAVERSE, true).setValue(TROUEE, false));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
            b.add(FACING, NIVEAU, PENTE, TRAVERSE, TROUEE);
        }

        @Override
        public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
            return FORMES[s.getValue(FACING).get2DDataValue()][s.getValue(NIVEAU)][s.getValue(PENTE)];
        }
    }

    /** Cordes d'un bord, dans la case au-dessus des planches ; on passe au travers, rien n'accroche une balle ni un joueur. */
    public static final class Corde extends Passerelle {
        public static final BooleanProperty MONTANT = BooleanProperty.create("montant");

        public Corde(Properties p) {
            super(p);
            registerDefaultState(stateDefinition.any().setValue(FACING, Direction.EAST).setValue(NIVEAU, 8).setValue(PENTE, 0).setValue(COTE, Cote.DROITE).setValue(MONTANT, true));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
            b.add(FACING, NIVEAU, PENTE, COTE, MONTANT);
        }

        @Override
        public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
            double h = Math.min(16, 2 * s.getValue(NIVEAU) + s.getValue(PENTE));
            return bord(s.getValue(FACING), s.getValue(COTE), 0, h, 16);
        }

        @Override
        public VoxelShape getCollisionShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
            return Shapes.empty();
        }

        @Override
        public boolean isPathfindable(BlockState s, BlockGetter l, BlockPos p, PathComputationType t) {
            return true;
        }
    }

    /** Poteau planté à une tête de la passerelle ; « facing » : vers la passerelle. */
    public static final class Poteau extends Passerelle {
        public Poteau(Properties p) {
            super(p);
            registerDefaultState(stateDefinition.any().setValue(FACING, Direction.EAST).setValue(COTE, Cote.DROITE));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
            b.add(FACING, COTE);
        }

        @Override
        public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
            return bord(s.getValue(FACING), s.getValue(COTE), 5.8, 16, 10.2);
        }
    }

    /** Boîte le long d'un bord de la case (4,4 points), de x0 à x1 le long de la passerelle. */
    private static VoxelShape bord(Direction d, Cote c, double x0, double h, double x1) {
        Direction v = c == Cote.DROITE ? d.getClockWise() : d.getCounterClockWise();
        double a = d == Direction.EAST || d == Direction.SOUTH ? x0 : 16 - x1, b = a + x1 - x0;
        boolean loin = v == Direction.EAST || v == Direction.SOUTH;
        double e = loin ? 11.6 : 0, f = loin ? 16 : 4.4;
        return d.getAxis() == Direction.Axis.X ? Block.box(a, 0, e, b, h, f) : Block.box(e, 0, a, f, h, b);
    }
}
