package fr.heraliz.decors.bloc;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Couche de sol de la nouvelle carte (route, trottoir, herbe, sable...) : de 1 à 8 huitièmes de bloc de haut, comme la neige.
 * C'est ce qui donne des routes et des pentes douces (marches de 12 cm au lieu d'un bloc entier).
 * <p>
 * Affichage : la forme sert aussi à cacher les faces ({@code getOcclusionShape}), donc le côté d'une couche n'est pas
 * dessiné contre une voisine aussi haute ou plus haute, ni le dessus du bloc du dessous. Pas d'ombre de coin autour d'elle
 * (sinon chaque petite marche ferait une tache sombre).
 * Jeu : on marche à sa hauteur ; le dessus compte comme un sol solide partout (fondations des bases, conteneurs, apparition
 * des zombies), quelle que soit la hauteur de la couche.
 */
public class Couche extends Block {
    public static final IntegerProperty NIVEAU = IntegerProperty.create("niveau", 1, 8);
    private static final VoxelShape[] FORMES = new VoxelShape[9];

    static {
        FORMES[0] = Shapes.empty();
        for (int n = 1; n <= 8; n++) FORMES[n] = n == 8 ? Shapes.block() : Block.box(0, 0, 0, 16, 2 * n, 16);
    }

    public Couche(BlockBehaviour.Properties p) {
        super(p);
        registerDefaultState(stateDefinition.any().setValue(NIVEAU, 1));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(NIVEAU);
    }

    @Override
    public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
        return FORMES[s.getValue(NIVEAU)];
    }

    /** Pour ce qui se pose dessus (« le dessus est-il solide ? ») : un bloc entier. */
    @Override
    public VoxelShape getBlockSupportShape(BlockState s, BlockGetter l, BlockPos p) {
        return Shapes.block();
    }

    @Override
    public boolean useShapeForLightOcclusion(BlockState s) {
        return s.getValue(NIVEAU) < 8;
    }

    @Override
    public float getShadeBrightness(BlockState s, BlockGetter l, BlockPos p) {
        return 1.0f;
    }

    /** Chemin des zombies : on passe dans la case d'une couche basse, au-dessus d'une couche haute (même règle que la neige). */
    @Override
    public boolean isPathfindable(BlockState s, BlockGetter l, BlockPos p, PathComputationType t) {
        return t == PathComputationType.LAND && s.getValue(NIVEAU) < 5;
    }
}
