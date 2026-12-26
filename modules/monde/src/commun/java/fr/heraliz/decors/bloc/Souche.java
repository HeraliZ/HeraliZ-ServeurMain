package fr.heraliz.decors.bloc;

import java.util.HashMap;
import java.util.Map;
import javax.annotation.Nullable;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Explosion;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.material.Fluid;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Souche d'un arbre abattu (24/12) : une par forme d'arbre (« arbre_souche_epicea_1 »), posée par HeraliZ Récolte à la place du pied, même tronc coupé à un
 * demi-bloc, même sens. À elle seule, elle dit quel arbre était là : après un arrêt brutal du serveur, l'arbre est retrouvé grâce à elle et repousse.
 * Remplaçable : une pièce de base ou un objet se pose dessus comme dans l'herbe. « decor » : souche de la carte, qui ne redevient jamais un arbre.
 */
public class Souche extends Block {
    public static final DirectionProperty FACING = MultiBloc.FACING;
    public static final BooleanProperty DECOR = BooleanProperty.create("decor");
    /** Hauteur de coupe (pixels). */
    public static final int COUPE = 8;
    /** Nom de la forme -> sa souche. */
    private static final Map<String, Souche> TOUTES = new HashMap<>();

    private final String nom;
    private final VoxelShape[] formes = new VoxelShape[4];
    @Nullable
    private Arbre arbre;

    /** p doit être « replaceable » ; f : la forme de l'arbre (sa première case donne la largeur du tronc). */
    public Souche(Properties p, Arbre.Forme f) {
        super(p);
        this.nom = f.nom();
        String[] v = f.cases().split(";", 2)[0].replace("!", "").split(",");
        VoxelShape t = v.length > 6 ? box(Double.parseDouble(v[3]), 0, Double.parseDouble(v[4]), Double.parseDouble(v[5]), COUPE, Double.parseDouble(v[6]))
                : box(4, 0, 4, 12, COUPE, 12);
        for (Direction d : Direction.Plane.HORIZONTAL) formes[d.get2DDataValue()] = Deco.tourner(t, d);
        registerDefaultState(stateDefinition.any().setValue(FACING, Direction.NORTH).setValue(DECOR, false));
        TOUTES.put(nom, this);
    }

    @Nullable
    static Souche de(Arbre a) {
        return TOUTES.get(a.forme().nom());
    }

    /** L'arbre qui laisse cette souche. */
    @Nullable
    public Arbre arbre() {
        Arbre a = arbre;
        if (a == null) {
            for (Arbre b : Arbre.tous()) {
                if (b.forme().nom().equals(nom)) arbre = a = b;
            }
        }
        return a;
    }

    /** Un seul nom pour toutes les souches. */
    @Override
    public String getDescriptionId() {
        return "block.heraliz_decors.arbre_souche";
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(FACING, DECOR);
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext c) {
        return defaultBlockState().setValue(FACING, c.getHorizontalDirection().getOpposite()).setValue(DECOR, true);
    }

    @Override
    public BlockState rotate(BlockState s, Rotation r) {
        return s.setValue(FACING, r.rotate(s.getValue(FACING)));
    }

    /** Retirée à la main (créatif, commande) : l'arbre ne revient pas. Recouverte par un vrai bloc, ou remplacée par la repousse : il revient. */
    @Override
    public void onRemove(BlockState s, Level l, BlockPos p, BlockState neuf, boolean deplace) {
        super.onRemove(s, l, p, neuf, deplace);
        if (!l.isClientSide && !deplace && neuf.isAir() && !s.getValue(DECOR)) Arbre.disparu(l, p, s, neuf);
    }

    @Override
    public boolean canBeReplaced(BlockState s, Fluid f) {
        return false;
    }

    @Override
    public void onBlockExploded(BlockState s, Level l, BlockPos p, Explosion e) {}

    @Override
    public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
        return formes[s.getValue(FACING).get2DDataValue()];
    }

    @Override
    public VoxelShape getVisualShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
        return Shapes.empty();
    }

    @Override
    public boolean propagatesSkylightDown(BlockState s, BlockGetter l, BlockPos p) {
        return true;
    }

    @Override
    public float getShadeBrightness(BlockState s, BlockGetter l, BlockPos p) {
        return 1.0f;
    }
}
