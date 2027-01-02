package fr.heraliz.crac.terrains;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Portail d'un contour ou porte du garage : toutes ses cases s'ouvrent ensemble ({@link #OUVERT}), on passe au travers. */
public class PortailBlock extends GrandBloc {
    public static final BooleanProperty OUVERT = BlockStateProperties.OPEN;

    public PortailBlock(Properties p, int largeur, int hauteur) {
        this(p, largeur, hauteur, 5, 11);
    }

    protected PortailBlock(Properties p, int largeur, int hauteur, double arriere, double avant) {
        super(p, largeur, hauteur, arriere, avant, 16);
        this.registerDefaultState(this.defaultBlockState().setValue(OUVERT, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        super.createBlockStateDefinition(b);
        b.add(OUVERT);
    }

    @Override
    public VoxelShape getCollisionShape(BlockState s, BlockGetter l, BlockPos pos, CollisionContext c) {
        return s.getValue(OUVERT) ? Shapes.empty() : super.getCollisionShape(s, l, pos, c);
    }

    @Override
    public boolean isPathfindable(BlockState s, BlockGetter l, BlockPos pos, PathComputationType t) {
        return s.getValue(OUVERT);
    }
}
