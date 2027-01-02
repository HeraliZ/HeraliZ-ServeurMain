package fr.heraliz.crac.terrains;

import java.util.Locale;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Porte ou portail d'un bâtiment en modèle 3D. Un portail a deux poteaux, qui restent, et deux vantaux de
 * {@value #VANTAIL} blocs rangés vers l'intérieur une fois ouverts : ses cases comptent aussi celles-là, vides quand il est
 * fermé. Une porte d'un bloc s'efface, et arrête la lumière ouverte ou fermée (rien à recalculer).
 */
public class PorteModele extends PortailBlock {
    private static final int VANTAIL = 2;

    public enum Partie implements StringRepresentable {
        MILIEU, POTEAU, VANTAIL;

        @Override
        public String getSerializedName() {
            return this.name().toLowerCase(Locale.ROOT);
        }
    }

    public static final EnumProperty<Partie> PARTIE = EnumProperty.create("partie", Partie.class);
    private static final VoxelShape POTEAU = Block.box(7, 0, 7, 9, 16, 9), EST_OUEST = Block.box(0, 0, 7, 16, 16, 9), NORD_SUD = Block.box(7, 0, 0, 9, 16, 16);
    /** Plaques qui arrêtent la lumière d'une porte, au dos de la case. */
    private static final VoxelShape[] DOS = {Block.box(0, 0, 0, 16, 16, 1), Block.box(15, 0, 0, 16, 16, 16), Block.box(0, 0, 15, 16, 16, 16), Block.box(0, 0, 0, 1, 16, 16)};

    private final boolean portail;

    /** Portail entre deux poteaux, dans l'axe de sa case ; ou porte d'un bloc de large, contre le mur. */
    public PorteModele(Properties p, int largeur, int hauteur) {
        super(p.isViewBlocking((s, l, pos) -> false).isSuffocating((s, l, pos) -> false), largeur, hauteur, largeur > 1 ? 7 : 0, largeur > 1 ? 9 : 2);
        this.portail = largeur > 1;
        this.registerDefaultState(this.defaultBlockState().setValue(PARTIE, Partie.MILIEU));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        super.createBlockStateDefinition(b);
        b.add(PARTIE);
    }

    @Override
    public void cases(BlockPos pos, Direction face, java.util.function.BiConsumer<BlockPos, BlockState> c) {
        super.cases(pos, face, (q, s) -> {
            BlockPos d = q.subtract(pos);
            boolean bord = this.portail && (d.getX() + d.getZ() == 0 || Math.abs(d.getX() + d.getZ()) == this.largeur - 1);
            c.accept(q, bord ? s.setValue(PARTIE, Partie.POTEAU) : s);
            for (int k = 1; bord && k <= VANTAIL; k++) {
                c.accept(q.relative(face.getOpposite(), k), this.etat(face, false).setValue(PARTIE, Partie.VANTAIL));
            }
        });
    }

    /** Chaque case dessine son morceau. */
    @Override
    public RenderShape getRenderShape(BlockState s) {
        return RenderShape.MODEL;
    }

    @Override
    public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos pos, CollisionContext c) {
        boolean ouvert = s.getValue(OUVERT), ns = s.getValue(FACING).getAxis() == Direction.Axis.Z;
        return switch (s.getValue(PARTIE)) {
            case MILIEU -> super.getShape(s, l, pos, c);
            case POTEAU -> ouvert ? POTEAU : ns ? EST_OUEST : NORD_SUD;
            case VANTAIL -> !ouvert ? Shapes.empty() : ns ? NORD_SUD : EST_OUEST;
        };
    }

    @Override
    public VoxelShape getCollisionShape(BlockState s, BlockGetter l, BlockPos pos, CollisionContext c) {
        return s.getValue(PARTIE) == Partie.MILIEU ? super.getCollisionShape(s, l, pos, c) : this.getShape(s, l, pos, c);
    }

    @Override
    public VoxelShape getOcclusionShape(BlockState s, BlockGetter l, BlockPos pos) {
        return this.portail ? Shapes.empty() : DOS[s.getValue(FACING).get2DDataValue()];
    }

    @Override
    public boolean useShapeForLightOcclusion(BlockState s) {
        return !this.portail;
    }

    @Override
    public boolean propagatesSkylightDown(BlockState s, BlockGetter l, BlockPos pos) {
        return true;
    }

    @Override
    public boolean isPathfindable(BlockState s, BlockGetter l, BlockPos pos, PathComputationType t) {
        return s.getValue(PARTIE) == Partie.MILIEU ? s.getValue(OUVERT) : s.getValue(PARTIE) == Partie.VANTAIL && !s.getValue(OUVERT);
    }
}
