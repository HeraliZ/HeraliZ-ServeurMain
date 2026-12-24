package fr.heraliz.decors.bloc;

import net.minecraft.util.StringRepresentable;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;

/**
 * Couche de sol ({@link Couche}) avec une plante posée dessus : une herbe ne tient pas sur une couche fine, elle est donc dans la même case.
 * Mêmes hauteurs, même forme et même collision que la couche seule ; la plante n'est que dessinée (deux plans croisés, images déjà dans le jeu).
 */
public class CoucheTouffe extends Couche {
    public static final EnumProperty<Sol> SOL = EnumProperty.create("sol", Sol.class);
    public static final EnumProperty<Plante> PLANTE = EnumProperty.create("plante", Plante.class);

    public CoucheTouffe(BlockBehaviour.Properties p) {
        super(p);
        registerDefaultState(stateDefinition.any().setValue(NIVEAU, 1).setValue(SOL, Sol.HERBE).setValue(PLANTE, Plante.HERBE));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        super.createBlockStateDefinition(b);
        b.add(SOL, PLANTE);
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
