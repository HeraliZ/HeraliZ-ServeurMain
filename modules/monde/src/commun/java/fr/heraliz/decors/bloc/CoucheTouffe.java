package fr.heraliz.decors.bloc;

import net.minecraft.core.BlockPos;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Couche de sol ({@link Couche}) avec une plante posée dessus : une herbe ne tient pas sur une couche fine, elle est donc dans la même case.
 * Mêmes hauteurs, même forme et même collision que la couche seule ; la plante n'est que dessinée (deux plans croisés, images déjà dans le jeu).
 */
public class CoucheTouffe extends Couche {
    public static final EnumProperty<Sol> SOL = EnumProperty.create("sol", Sol.class);
    public static final EnumProperty<Plante> PLANTE = EnumProperty.create("plante", Plante.class);

    /**
     * Niveau 8 : un cheveu sous le bloc plein. Un bloc plein et opaque n'a aucune lumière dans sa case, donc sa plante était toute noire
     * (photos du 24/12) ; ainsi la lumière entre par le dessus, et toujours pas par le dessous.
     */
    private static final VoxelShape PRESQUE_PLEIN = Block.box(0, 0, 0, 16, 15.98, 16);

    public CoucheTouffe(BlockBehaviour.Properties p) {
        super(p);
        registerDefaultState(stateDefinition.any().setValue(NIVEAU, 1).setValue(SOL, Sol.HERBE).setValue(PLANTE, Plante.HERBE));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        super.createBlockStateDefinition(b);
        b.add(SOL, PLANTE);
    }

    @Override
    public VoxelShape getOcclusionShape(BlockState s, BlockGetter l, BlockPos p) {
        return s.getValue(NIVEAU) == 8 ? PRESQUE_PLEIN : super.getOcclusionShape(s, l, p);
    }

    @Override
    public boolean useShapeForLightOcclusion(BlockState s) {
        return true;
    }

    /** Matière de la couche. */
    public enum Sol implements StringRepresentable {
        HERBE("herbe"), LITIERE("litiere");

        private final String nom;

        Sol(String nom) {
            this.nom = nom;
        }

        @Override
        public String getSerializedName() {
            return nom;
        }
    }

    /** Ce qui pousse dessus. */
    public enum Plante implements StringRepresentable {
        HERBE("herbe"), FOUGERE("fougere"), FLEUR_JAUNE("fleur_jaune"), FLEUR_BLANCHE("fleur_blanche");

        private final String nom;

        Plante(String nom) {
            this.nom = nom;
        }

        @Override
        public String getSerializedName() {
            return nom;
        }
    }
}
