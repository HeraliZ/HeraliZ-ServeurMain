package fr.heraliz.decors.bloc;

import java.util.function.Function;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Palmiers de la nouvelle carte (24/12) : un tronc rond, droit ({@link Stipe}) ou en courbe ({@link Penche}), et une couronne de palmes
 * dessinée d'un seul tenant puis coupée en cases ({@link Couronne}). À la main : un tronc penché ou une couronne se posent en entier, et
 * partent en entier. Modèles, cases et formes : modules/monde/outils/rue (palmiers.py, {@link FormesRue}). Rien ne tourne, aucune entité.
 */
public final class Palmier {
    private Palmier() {}

    private static boolean tronc(BlockState s) {
        return s.getBlock() instanceof Stipe || s.getBlock() instanceof Penche;
    }

    /** Décalage (x, z) tourné de l'orientation nord vers la direction f. */
    private static BlockPos tourne(BlockPos p, int dx, int dy, int dz, Direction f) {
        return switch (f) {
            case EAST -> p.offset(-dz, dy, dx);
            case SOUTH -> p.offset(-dx, dy, -dz);
            case WEST -> p.offset(dz, dy, -dx);
            default -> p.offset(dx, dy, dz);
        };
    }

    // ------------------------------------------------------------------ tronc droit
    public enum Partie implements StringRepresentable {
        MILIEU, PIED, HAUT;

        @Override
        public String getSerializedName() {
            return name().toLowerCase(java.util.Locale.ROOT);
        }
    }

    /** Un bloc de tronc : milieu, pied (racines) ou haut (moignons des vieilles palmes, sous la couronne). */
    public static class Stipe extends Deco {
        public static final EnumProperty<Partie> PARTIE = EnumProperty.create("partie", Partie.class);
        private static final VoxelShape FUT = boite(4.5, 0, 4.5, 11.5, 16, 11.5);
        private static final VoxelShape PIED = Shapes.or(boite(3, 0, 3, 13, 4, 13), FUT);

        public Stipe(Properties p) {
            super(p, s -> s.getValue(PARTIE) == Partie.PIED ? PIED : FUT, false, Effet.AUCUN);
            registerDefaultState(stateDefinition.any().setValue(PARTIE, Partie.MILIEU));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
            b.add(PARTIE);
        }

        @Override
        public BlockState getStateForPlacement(BlockPlaceContext c) {
            return defaultBlockState().setValue(PARTIE, tronc(c.getLevel().getBlockState(c.getClickedPos().below())) ? Partie.MILIEU : Partie.PIED);
        }
    }

    // ------------------------------------------------------------------ tronc penché
    /**
     * Tronc en courbe, qui penche vers « facing » et finit droit au milieu de sa case. Morceaux 0 à 4 : courbe légère (le haut avance d'un
     * bloc) ; 5 à 11 : courbe forte (deux blocs). À la main : toute la courbe d'un coup, la forte en étant accroupi.
     */
    public static class Penche extends Deco {
        public static final net.minecraft.world.level.block.state.properties.DirectionProperty FACING = MultiBloc.FACING;
        private static final int NOMBRE = FormesRue.COURBES[0].length + FormesRue.COURBES[1].length;
        public static final IntegerProperty MORCEAU = IntegerProperty.create("morceau", 0, NOMBRE - 1);

        public Penche(Properties p) {
            super(p, s -> tourner(FormesRue.forme(FormesRue.TRONC_PENCHE[s.getValue(MORCEAU)]), s.getValue(FACING)), false, Effet.AUCUN);
            registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(MORCEAU, 0));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
            b.add(FACING, MORCEAU);
        }

        /** Case du morceau k d'une courbe dont le pied est en « pied ». */
        private static BlockPos place(BlockPos pied, Direction f, int courbe, int k) {
            int[] a = FormesRue.COURBES[courbe][k];
            return pied.relative(f, a[0]).above(a[1]);
        }

        @Override
        public BlockState getStateForPlacement(BlockPlaceContext c) {
            int courbe = c.getPlayer() != null && c.getPlayer().isSecondaryUseActive() ? 1 : 0;
            Direction f = c.getHorizontalDirection();
            for (int k = 1; k < FormesRue.COURBES[courbe].length; k++) {
                if (!c.getLevel().getBlockState(place(c.getClickedPos(), f, courbe, k)).canBeReplaced()) return null;
            }
            return defaultBlockState().setValue(FACING, f).setValue(MORCEAU, courbe == 0 ? 0 : FormesRue.COURBES[0].length);
        }

        @Override
        public void setPlacedBy(Level l, BlockPos p, BlockState s, LivingEntity e, ItemStack st) {
            int m = s.getValue(MORCEAU), courbe = m < FormesRue.COURBES[0].length ? 0 : 1;
            if (l.isClientSide || m != 0 && m != FormesRue.COURBES[0].length) return;
            for (int k = 1; k < FormesRue.COURBES[courbe].length; k++) {
                l.setBlock(place(p, s.getValue(FACING), courbe, k), s.setValue(MORCEAU, m + k), 3);
            }
        }

        @Override
        public void onRemove(BlockState s, Level l, BlockPos p, BlockState n, boolean deplace) {
            super.onRemove(s, l, p, n, deplace);
            if (l.isClientSide || n.is(this)) return;
            Direction f = s.getValue(FACING);
            int m = s.getValue(MORCEAU), courbe = m < FormesRue.COURBES[0].length ? 0 : 1, debut = courbe == 0 ? 0 : FormesRue.COURBES[0].length;
            int[] ici = FormesRue.COURBES[courbe][m - debut];
            BlockPos pied = p.below(ici[1]).relative(f, -ici[0]);
            for (int k = 0; k < FormesRue.COURBES[courbe].length; k++) {
                BlockPos o = place(pied, f, courbe, k);
                BlockState so = l.getBlockState(o);
                if (k != m - debut && so.is(this) && so.getValue(FACING) == f && so.getValue(MORCEAU) == debut + k) {
                    l.setBlock(o, Blocks.AIR.defaultBlockState(), 35);
                }
            }
        }

        @Override
        public BlockState rotate(BlockState s, Rotation r) {
            return s.setValue(FACING, r.rotate(s.getValue(FACING)));
        }
    }

    // ------------------------------------------------------------------ couronne
    /**
     * Couronne entière : la case 0 est le cœur, au-dessus du tronc ; les autres portent les palmes autour et ne gênent ni les joueurs ni les
     * balles. « couronne » : grande avec dattes, ronde avec dattes, clairsemée. « facing » : les quatre façons de la tourner.
     */
    public static class Couronne extends Deco {
        public static final net.minecraft.world.level.block.state.properties.DirectionProperty FACING = MultiBloc.FACING;
        public static final IntegerProperty COURONNE = IntegerProperty.create("couronne", 0, FormesRue.COURONNES.length - 1);
        public static final IntegerProperty CASE = IntegerProperty.create("case", 0, plus() - 1);
        private static final VoxelShape COEUR = boite(4.5, 0, 4.5, 11.5, 9, 11.5), PALME = boite(5, 5, 5, 11, 11, 11);

        private static int plus() {
            int n = 0;
            for (int[][] c : FormesRue.COURONNES) n = Math.max(n, c.length);
            return n;
        }

        public Couronne(Properties p) {
            super(p, s -> s.getValue(CASE) == 0 ? COEUR : PALME, true, Effet.AUCUN);
            registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(COURONNE, 0).setValue(CASE, 0));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
            b.add(FACING, COURONNE, CASE);
        }

        private static BlockPos place(BlockPos coeur, BlockState s, int k) {
            int[] d = FormesRue.COURONNES[s.getValue(COURONNE)][k];
            return tourne(coeur, d[0], d[1], d[2], s.getValue(FACING));
        }

        @Override
        public BlockState getStateForPlacement(BlockPlaceContext c) {
            BlockPos p = c.getClickedPos();
            return defaultBlockState().setValue(FACING, c.getHorizontalDirection().getOpposite())
                    .setValue(COURONNE, (int) Math.floorMod(Mth.getSeed(p), (long) FormesRue.COURONNES.length));
        }

        @Override
        public void setPlacedBy(Level l, BlockPos p, BlockState s, LivingEntity e, ItemStack st) {
            if (l.isClientSide || s.getValue(CASE) != 0) return;
            BlockState bas = l.getBlockState(p.below());
            if (bas.getBlock() instanceof Stipe && bas.getValue(Stipe.PARTIE) == Partie.MILIEU) {
                l.setBlock(p.below(), bas.setValue(Stipe.PARTIE, Partie.HAUT), 3);
            }
            for (int k = 1; k < FormesRue.COURONNES[s.getValue(COURONNE)].length; k++) {
                BlockPos o = place(p, s, k);
                if (l.getBlockState(o).canBeReplaced()) l.setBlock(o, s.setValue(CASE, k), 3);
            }
        }

        @Override
        public void onRemove(BlockState s, Level l, BlockPos p, BlockState n, boolean deplace) {
            super.onRemove(s, l, p, n, deplace);
            int[][] c = FormesRue.COURONNES[s.getValue(COURONNE)];
            int ici = s.getValue(CASE);
            if (l.isClientSide || n.is(this) || ici >= c.length) return;
            BlockPos coeur = tourne(p, -c[ici][0], -c[ici][1], -c[ici][2], s.getValue(FACING));
            for (int k = 0; k < c.length; k++) {
                BlockPos o = place(coeur, s, k);
                if (k != ici && l.getBlockState(o) == s.setValue(CASE, k)) l.setBlock(o, Blocks.AIR.defaultBlockState(), 35);
            }
        }

        @Override
        public BlockState rotate(BlockState s, Rotation r) {
            return s.setValue(FACING, r.rotate(s.getValue(FACING)));
        }
    }

    // ------------------------------------------------------------------ palmes seules
    /** Palme accrochée au bloc de derrière ; posée contre un tronc, elle s'en éloigne. */
    public static class Palme extends Deco.Oriente {
        public Palme(Properties p, Function<BlockState, VoxelShape> forme) {
            super(p, forme, true, Effet.AUCUN);
        }

        @Override
        public BlockState getStateForPlacement(BlockPlaceContext c) {
            Direction f = c.getClickedFace();
            return defaultBlockState().setValue(FACING, f.getAxis().isHorizontal() ? f : c.getHorizontalDirection());
        }
    }

    /** Palme sèche : pendue contre un tronc, ou tombée au sol (posée sur le dessus d'un bloc). */
    public static class PalmeSeche extends Palme {
        public static final BooleanProperty AU_SOL = BooleanProperty.create("au_sol");

        public PalmeSeche(Properties p) {
            super(p, s -> s.getValue(AU_SOL) ? boite(1, 0, 1, 15, 1, 15) : tourner(boite(3, 1, 10, 13, 15, 16), s.getValue(FACING)));
            registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(AU_SOL, false));
        }

        @Override
        protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
            b.add(FACING, AU_SOL);
        }

        @Override
        public BlockState getStateForPlacement(BlockPlaceContext c) {
            BlockState s = super.getStateForPlacement(c);
            return s == null ? null : s.setValue(AU_SOL, c.getClickedFace() == Direction.UP);
        }
    }
}
