package fr.heraliz.evenements.cargo;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.LiquidBlockContainer;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.material.Fluid;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Corps du cargo à l'ancre : un bloc invisible dont la forme dépend de sa place ({@link Coque}) ; le navire lui-même est dessiné par {@code CargoRendu}. N'existe que dans la mémoire du
 * serveur, le temps de l'escale : les tronçons qui en contiennent ne sont jamais enregistrés ({@code NavireMonde}). Aucun objet, incassable, aucun butin. Sans navire à l'ancre à cet
 * endroit, sa forme est vide. 32 états au plus (WorldEdit garde une entrée par état).
 */
public class CargoBlock extends Block implements LiquidBlockContainer {
    /** La mer l'entoure encore (la coque passe au milieu de la case) : on y nage, et sa surface se dessine jusqu'à la tôle. */
    public static final BooleanProperty EAU = BlockStateProperties.WATERLOGGED;
    /** On y grimpe (échelles de corde de la coque, échelles des cales). */
    public static final BooleanProperty ECHELLE = BooleanProperty.create("echelle");
    /** Arrête la lumière du ciel (ponts, coque pleine). */
    public static final BooleanProperty OPAQUE = BooleanProperty.create("opaque");
    /** Lampe du bord à cet endroit : 0 aucune, puis 9, 12 et 15. */
    public static final IntegerProperty LUEUR = IntegerProperty.create("lueur", 0, 3);

    public CargoBlock() {
        super(BlockBehaviour.Properties.of().mapColor(MapColor.METAL).strength(-1.0f, 3_600_000.0f).noLootTable().sound(SoundType.METAL).dynamicShape().noOcclusion()
                .lightLevel(s -> s.getValue(LUEUR) == 0 ? 0 : 6 + 3 * s.getValue(LUEUR)).pushReaction(PushReaction.BLOCK).isValidSpawn((s, l, p, t) -> false)
                .isSuffocating((s, l, p) -> false).isViewBlocking((s, l, p) -> false).isRedstoneConductor((s, l, p) -> false));
        registerDefaultState(defaultBlockState().setValue(EAU, false).setValue(ECHELLE, false).setValue(OPAQUE, false).setValue(LUEUR, 0));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(EAU, ECHELLE, OPAQUE, LUEUR);
    }

    /** L'état d'une case du navire d'après ses drapeaux ({@link Coque#etat}). */
    public BlockState etat(int drapeaux) {
        return defaultBlockState().setValue(EAU, (drapeaux & Coque.EAU) != 0).setValue(ECHELLE, (drapeaux & Coque.ECHELLE) != 0)
                .setValue(OPAQUE, (drapeaux & Coque.OPAQUE) != 0).setValue(LUEUR, drapeaux >> 4 & 3);
    }

    private static VoxelShape forme(BlockPos pos) {
        CargoAncre a = CargoAncre.actif;
        Coque c = a == null ? null : Coque.get();
        if (c == null) return Shapes.empty();
        return c.forme(Coque.localX(a, pos.getX(), pos.getZ()), pos.getY() - Coque.NIVEAU, Coque.localZ(a, pos.getX(), pos.getZ()), a.quart());
    }

    @Override
    public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos pos, CollisionContext c) {
        return forme(pos);
    }

    @Override
    public VoxelShape getCollisionShape(BlockState s, BlockGetter l, BlockPos pos, CollisionContext c) {
        return forme(pos);
    }

    @Override
    public VoxelShape getVisualShape(BlockState s, BlockGetter l, BlockPos pos, CollisionContext c) {
        return forme(pos);
    }

    @Override
    public VoxelShape getOcclusionShape(BlockState s, BlockGetter l, BlockPos pos) {
        return Shapes.empty();
    }

    @Override
    public RenderShape getRenderShape(BlockState s) {
        return RenderShape.INVISIBLE;
    }

    @Override
    public int getLightBlock(BlockState s, BlockGetter l, BlockPos pos) {
        return s.getValue(OPAQUE) ? 15 : s.getValue(EAU) ? 1 : 0;
    }

    @Override
    public boolean propagatesSkylightDown(BlockState s, BlockGetter l, BlockPos pos) {
        return !s.getValue(OPAQUE) && !s.getValue(EAU);
    }

    @Override
    public float getShadeBrightness(BlockState s, BlockGetter l, BlockPos pos) {
        return 1f;
    }

    @Override
    public boolean isLadder(BlockState s, LevelReader l, BlockPos pos, LivingEntity e) {
        return s.getValue(ECHELLE);
    }

    @Override
    public boolean isPathfindable(BlockState s, BlockGetter l, BlockPos pos, PathComputationType t) {
        return forme(pos).isEmpty();
    }

    @Override
    public boolean canBeReplaced(BlockState s, BlockPlaceContext c) {
        return false;
    }

    @Override
    public boolean canEntityDestroy(BlockState s, BlockGetter l, BlockPos pos, Entity e) {
        return false;
    }

    // ------------------------------------------------------------------ eau : la mer s'arrête à la coque, elle ne coule jamais dans les cales
    @Override
    public FluidState getFluidState(BlockState s) {
        return s.getValue(EAU) ? Fluids.WATER.getSource(false) : super.getFluidState(s);
    }

    @Override
    public boolean canPlaceLiquid(BlockGetter l, BlockPos pos, BlockState s, Fluid f) {
        return false;
    }

    @Override
    public boolean placeLiquid(LevelAccessor l, BlockPos pos, BlockState s, FluidState f) {
        return false;
    }

    /** Jamais de tick d'eau programmé : la case garde son état. */
    @Override
    public BlockState updateShape(BlockState s, Direction d, BlockState voisin, LevelAccessor l, BlockPos pos, BlockPos posVoisin) {
        return s;
    }
}
