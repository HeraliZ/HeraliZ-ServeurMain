package fr.heraliz.crac.terrains;

import net.minecraft.util.StringRepresentable;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;

/** Boîtier à fusibles d'un bâtiment : il montre s'il est vide, un peu rempli, plein, forcé ou attaqué (lot 2). */
public class BoitierBlock extends GrandBloc {
    public enum Etat implements StringRepresentable {
        VIDE, PEU, PLEIN, FORCE, ATTAQUE;

        @Override
        public String getSerializedName() {
            return this.name().toLowerCase(java.util.Locale.ROOT);
        }
    }

    public static final EnumProperty<Etat> ETAT = EnumProperty.create("etat", Etat.class);

    public BoitierBlock(Properties p) {
        super(p, 1, 1, 0, 6, 16);
        this.registerDefaultState(this.defaultBlockState().setValue(ETAT, Etat.VIDE));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        super.createBlockStateDefinition(b);
        b.add(ETAT);
    }
}
