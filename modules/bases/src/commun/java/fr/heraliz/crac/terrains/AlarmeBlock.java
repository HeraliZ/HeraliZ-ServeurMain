package fr.heraliz.crac.terrains;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;

/** Alarme d'un bâtiment : allumée tant que son boîtier est attaqué ou forcé. */
public class AlarmeBlock extends GrandBloc {
    public static final BooleanProperty ALLUMEE = BlockStateProperties.LIT;

    public AlarmeBlock(Properties p) {
        super(p.noCollission().lightLevel(s -> s.getValue(ALLUMEE) ? 12 : 0), 1, 1, 0, 9, 14);
        this.registerDefaultState(this.defaultBlockState().setValue(ALLUMEE, false));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        super.createBlockStateDefinition(b);
        b.add(ALLUMEE);
    }
}
