package fr.heraliz.crac.terrains;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Bloc d'un terrain de clan qui prend {@code largeur} × {@code hauteur} cases (meuble, portail, pancarte) : la case
 * {@link #PRINCIPAL} (en bas, à gauche pour qui le regarde de face) porte tout le modèle, les autres ne font que la forme.
 * Ni objet ni butin, incassable : c'est le serveur qui le pose et le retire ({@code Travaux}), d'après la sauvegarde.
 */
public class GrandBloc extends Block {
    public static final DirectionProperty FACING = HorizontalDirectionalBlock.FACING;
    public static final BooleanProperty PRINCIPAL = BooleanProperty.create("principal");

    public final int largeur, hauteur;
    private final VoxelShape[] formes = new VoxelShape[4];

    /** {@code avant} et {@code arriere} : épaisseur prise dans la case, en 16es depuis le dos ; {@code haut} : case du haut. */
    public GrandBloc(Properties p, int largeur, int hauteur, double arriere, double avant, double haut) {
        super(p.strength(-1.0F, 3600000.0F).noLootTable().pushReaction(net.minecraft.world.level.material.PushReaction.BLOCK));
        this.largeur = largeur;
        this.hauteur = hauteur;
        double h = hauteur == 1 ? haut : 16;
        this.formes[Direction.SOUTH.get2DDataValue()] = Block.box(0, 0, arriere, 16, h, avant);
        this.formes[Direction.NORTH.get2DDataValue()] = Block.box(0, 0, 16 - avant, 16, h, 16 - arriere);
        this.formes[Direction.EAST.get2DDataValue()] = Block.box(arriere, 0, 0, avant, h, 16);
        this.formes[Direction.WEST.get2DDataValue()] = Block.box(16 - avant, 0, 0, 16 - arriere, h, 16);
        this.registerDefaultState(this.stateDefinition.any().setValue(FACING, Direction.SOUTH).setValue(PRINCIPAL, true));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(FACING, PRINCIPAL);
    }

    public BlockState etat(Direction face, boolean principal) {
        return this.defaultBlockState().setValue(FACING, face).setValue(PRINCIPAL, principal);
    }

    /** La case {@code i} vers la droite (pour qui regarde la face), {@code j} vers le haut. */
    public static BlockPos cellule(BlockPos principale, Direction face, int i, int j) {
        return principale.relative(face.getCounterClockWise(), i).above(j);
    }

    /** Toutes ses cases, principale en {@code pos}, et l'état de chacune. */
    public final void cases(BlockPos pos, Direction face, java.util.function.BiConsumer<BlockPos, BlockState> c) {
        this.cases(pos, face, this.largeur, this.hauteur, c);
    }

    /** Pareil à une autre taille : celle de la fiche du bâtiment, pour les portes et les fenêtres des modèles 3D. */
    public final void cases(BlockPos pos, Direction face, int largeur, int hauteur, java.util.function.BiConsumer<BlockPos, BlockState> c) {
        for (int i = 0; i < largeur; i++) {
            for (int j = 0; j < hauteur; j++) {
                c.accept(cellule(pos, face, i, j), this.etat(face, i == 0 && j == 0));
            }
        }
    }

    @Override
    public InteractionResult use(BlockState s, Level l, BlockPos pos, Player p, InteractionHand main, BlockHitResult hit) {
        if (main != InteractionHand.MAIN_HAND) {
            return InteractionResult.PASS;
        }
        if (p instanceof ServerPlayer sp) {
            UtiliserTerrain.MOTEUR.utiliser(sp, pos);
        }
        return InteractionResult.sidedSuccess(l.isClientSide);
    }

    @Override
    public RenderShape getRenderShape(BlockState s) {
        return s.getValue(PRINCIPAL) ? RenderShape.MODEL : RenderShape.INVISIBLE;
    }

    @Override
    public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos pos, CollisionContext c) {
        return this.formes[s.getValue(FACING).get2DDataValue()];
    }

    @Override
    public VoxelShape getOcclusionShape(BlockState s, BlockGetter l, BlockPos pos) {
        return Shapes.empty();
    }

    @Override
    public boolean isPathfindable(BlockState s, BlockGetter l, BlockPos pos, PathComputationType t) {
        return false;
    }

    @Override
    public BlockState rotate(BlockState s, Rotation r) {
        return s.setValue(FACING, r.rotate(s.getValue(FACING)));
    }

    @Override
    public BlockState mirror(BlockState s, Mirror m) {
        return s.rotate(m.getRotation(s.getValue(FACING)));
    }
}
