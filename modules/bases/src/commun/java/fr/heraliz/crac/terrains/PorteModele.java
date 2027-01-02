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
 * Porte ou portail d'un bâtiment en modèle 3D, à la taille que dit la fiche du bâtiment. Un portail a deux poteaux, qui
 * restent, et deux vantaux rangés vers l'intérieur une fois ouverts : ses cases comptent aussi celles-là, vides quand il est
 * fermé. Une porte s'efface ; une porte de garage se range à plat sous le plafond, dans des cases où rien n'arrête personne. Ces deux-là arrêtent la lumière ouvertes ou fermées (rien à recalculer).
 */
public class PorteModele extends PortailBlock {
    public enum Genre { PORTE, PORTAIL, GARAGE }

    public enum Partie implements StringRepresentable {
        MILIEU, POTEAU, VANTAIL, RANGEE;

        @Override
        public String getSerializedName() {
            return this.name().toLowerCase(Locale.ROOT);
        }
    }

    public static final EnumProperty<Partie> PARTIE = EnumProperty.create("partie", Partie.class);
    private static final VoxelShape POTEAU = Block.box(7, 0, 7, 9, 16, 9), EST_OUEST = Block.box(0, 0, 7, 16, 16, 9), NORD_SUD = Block.box(7, 0, 0, 9, 16, 16);
    /** Plaques qui arrêtent la lumière d'une porte, au dos de la case. */
    private static final VoxelShape[] DOS = {Block.box(0, 0, 0, 16, 16, 1), Block.box(15, 0, 0, 16, 16, 16), Block.box(0, 0, 15, 16, 16, 16), Block.box(0, 0, 0, 1, 16, 16)};

    private final Genre genre;

    /** Portail entre deux poteaux, dans l'axe de sa case ; porte et porte de garage, contre le mur. */
    public PorteModele(Properties p, Genre genre) {
        super(p.isViewBlocking((s, l, pos) -> false).isSuffocating((s, l, pos) -> false), 1, 1, genre == Genre.PORTAIL ? 7 : 0, genre == Genre.PORTAIL ? 9 : 2);
        this.genre = genre;
        this.registerDefaultState(this.defaultBlockState().setValue(PARTIE, Partie.MILIEU));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        super.createBlockStateDefinition(b);
        b.add(PARTIE);
    }

    @Override
    public void cases(BlockPos pos, Direction face, int largeur, int hauteur, int de, int a, java.util.function.BiConsumer<BlockPos, BlockState> c) {
        this.cases(pos, face, largeur, hauteur, (q, s) -> {
            BlockPos d = q.subtract(pos);
            boolean bord = this.genre == Genre.PORTAIL && (d.getX() + d.getZ() == 0 || Math.abs(d.getX() + d.getZ()) == largeur - 1);
            c.accept(q, bord ? s.setValue(PARTIE, Partie.POTEAU) : s);
            if (bord || this.genre == Genre.GARAGE && d.getY() == hauteur - 1) {
                BlockState range = this.etat(face, false).setValue(PARTIE, bord ? Partie.VANTAIL : Partie.RANGEE);
                for (int k = Math.max(1, de); k <= a; k++) {
                    c.accept(q.relative(face.getOpposite(), k), range);
                }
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
            case RANGEE -> Shapes.empty();
        };
    }

    @Override
    public VoxelShape getCollisionShape(BlockState s, BlockGetter l, BlockPos pos, CollisionContext c) {
        return s.getValue(PARTIE) == Partie.MILIEU ? super.getCollisionShape(s, l, pos, c) : this.getShape(s, l, pos, c);
    }

    @Override
    public VoxelShape getOcclusionShape(BlockState s, BlockGetter l, BlockPos pos) {
        return this.genre == Genre.PORTAIL || s.getValue(PARTIE) == Partie.RANGEE ? Shapes.empty() : DOS[s.getValue(FACING).get2DDataValue()];
    }

    @Override
    public boolean useShapeForLightOcclusion(BlockState s) {
        return this.genre != Genre.PORTAIL && s.getValue(PARTIE) != Partie.RANGEE;
    }

    @Override
    public boolean propagatesSkylightDown(BlockState s, BlockGetter l, BlockPos pos) {
        return true;
    }

    @Override
    public boolean isPathfindable(BlockState s, BlockGetter l, BlockPos pos, PathComputationType t) {
        return switch (s.getValue(PARTIE)) {
            case MILIEU -> s.getValue(OUVERT);
            case POTEAU -> false;
            case VANTAIL -> !s.getValue(OUVERT);
            case RANGEE -> true;
        };
    }

    /** Changée chez le joueur : ce qu'on voit par là a peut-être à être dessiné (Forge). */
    @Override
    public void onBlockStateChange(net.minecraft.world.level.LevelReader l, BlockPos pos, BlockState avant, BlockState apres) {
        if (l.isClientSide() && ouverte(apres) != ouverte(avant)) {
            OuvrantChange.ICI.accept(pos);
        }
    }

    private static boolean ouverte(BlockState s) {
        return s.hasProperty(OUVERT) && s.getValue(OUVERT);
    }
}
