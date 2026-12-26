package fr.heraliz.decors.bloc;

import java.util.BitSet;
import java.util.function.Function;
import javax.annotation.Nullable;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Meuble de la nouvelle île (24/12) : une ou plusieurs cases, posé d'un coup, cassé d'un coup. « facing » : le côté montré. « case » : le rang de la
 * case, compté par hauteur, puis profondeur, puis largeur ; la case 0 est en bas à gauche devant pour celui qui regarde le meuble, les autres vont à sa
 * droite, vers le haut et vers le fond. La case 0 porte tout le modèle, les autres seulement leur part des collisions. Rien d'animé, pas d'entité de
 * bloc, pas de butin, aucun effet au clic droit. Table des meubles : BlocsMeubles ; modèles : modules/monde/outils/meubles.
 * <p>Un très grand objet (véhicule, épave d'avion) est porté par plusieurs cases, les « porteuses » : le jeu ne dessine plus un modèle dès que le
 * cube de 16 de sa case sort de l'écran, à un bloc près ; chaque morceau reste donc à un bloc de la sienne.
 */
public class Meuble extends Deco {
    public static final DirectionProperty FACING = BlockStateProperties.HORIZONTAL_FACING;
    /** Une propriété « case » par nombre de cases ; plus grand objet : 96 cases. */
    private static final IntegerProperty[] CASES = new IntegerProperty[97];
    /** Propriété en cours de construction (createBlockStateDefinition est appelé avant la fin du constructeur). */
    private static IntegerProperty enCours;

    private final int largeur, hauteur, profondeur;
    /** Rang de la case, ou null pour un meuble d'une seule case. */
    @Nullable
    private final IntegerProperty rang;
    /** Cases qui portent un morceau du modèle, ou null : la case 0 porte tout. */
    @Nullable
    private final BitSet porteuses;

    /**
     * formes : boîtes de chaque case, dessinées avant au sud (points : x vers la droite, y vers le haut, z vers celui qui regarde). porteuses : rangs des
     * cases qui portent chacune un morceau du modèle ; rien : la case 0 porte tout.
     */
    public static Meuble creer(Properties p, int largeur, int hauteur, int profondeur, boolean traversable, VoxelShape[] formes, int... porteuses) {
        int n = largeur * hauteur * profondeur;
        IntegerProperty r = null;
        if (n > 1) {
            r = CASES[n] != null ? CASES[n] : (CASES[n] = IntegerProperty.create("case", 0, n - 1));
        }
        enCours = r;
        IntegerProperty rang = r;
        BitSet morceaux = null;
        for (int c : porteuses) {
            if (morceaux == null) morceaux = new BitSet(n);
            morceaux.set(c);
        }
        return new Meuble(p, s -> tourner(formes[rang == null ? 0 : s.getValue(rang)], s.getValue(FACING).getOpposite()), traversable, rang, morceaux,
                largeur, hauteur, profondeur);
    }

    private Meuble(Properties p, Function<BlockState, VoxelShape> forme, boolean traversable, @Nullable IntegerProperty rang, @Nullable BitSet porteuses,
                   int l, int h, int pr) {
        super(p, forme, traversable, Effet.AUCUN);
        this.rang = rang;
        this.porteuses = porteuses;
        this.largeur = l;
        this.hauteur = h;
        this.profondeur = pr;
        BlockState s = stateDefinition.any().setValue(FACING, Direction.NORTH);
        registerDefaultState(rang == null ? s : s.setValue(rang, 0));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(FACING);
        if (enCours != null) {
            b.add(enCours);
        }
    }

    /** Position de la case n, depuis la case 0 posée en p. */
    private BlockPos lieu(BlockPos p, Direction f, int n) {
        int i = n % largeur, k = n / largeur % profondeur, j = n / (largeur * profondeur);
        return p.relative(f.getCounterClockWise(), i).above(j).relative(f.getOpposite(), k);
    }

    /** Case 0 du meuble dont la case n est en p. */
    private BlockPos origine(BlockPos p, Direction f, int n) {
        int i = n % largeur, k = n / largeur % profondeur, j = n / (largeur * profondeur);
        return p.relative(f.getClockWise(), i).below(j).relative(f, k);
    }

    private int cases() {
        return largeur * hauteur * profondeur;
    }

    @Nullable
    @Override
    public BlockState getStateForPlacement(BlockPlaceContext c) {
        Direction f = c.getHorizontalDirection().getOpposite();
        Level l = c.getLevel();
        for (int n = 1; n < cases(); n++) {
            BlockPos q = lieu(c.getClickedPos(), f, n);
            if (l.isOutsideBuildHeight(q) || !l.getWorldBorder().isWithinBounds(q) || !l.getBlockState(q).canBeReplaced()) {
                return null;
            }
        }
        return defaultBlockState().setValue(FACING, f);
    }

    @Override
    public void setPlacedBy(Level l, BlockPos p, BlockState s, @Nullable LivingEntity qui, ItemStack objet) {
        if (rang != null && !l.isClientSide && s.getValue(rang) == 0) {
            for (int n = 1; n < cases(); n++) {
                l.setBlock(lieu(p, s.getValue(FACING), n), s.setValue(rang, n), Block.UPDATE_ALL);
            }
        }
    }

    @Override
    public void onRemove(BlockState s, Level l, BlockPos p, BlockState neuf, boolean deplace) {
        super.onRemove(s, l, p, neuf, deplace);
        if (rang == null || l.isClientSide || neuf.is(this)) return;
        Direction f = s.getValue(FACING);
        int ici = s.getValue(rang);
        BlockPos o = origine(p, f, ici);
        for (int n = 0; n < cases(); n++) {
            if (n == ici) continue;
            BlockPos q = lieu(o, f, n);
            BlockState sq = l.getBlockState(q);
            if (sq.is(this) && sq.getValue(FACING) == f && sq.getValue(rang) == n) {
                l.setBlock(q, Blocks.AIR.defaultBlockState(), Block.UPDATE_ALL | Block.UPDATE_SUPPRESS_DROPS);
            }
        }
    }

    /** Les cases sans modèle ne passent pas par le rendu du terrain. */
    @Override
    public RenderShape getRenderShape(BlockState s) {
        if (rang == null) return RenderShape.MODEL;
        int c = s.getValue(rang);
        return (porteuses == null ? c == 0 : porteuses.get(c)) ? RenderShape.MODEL : RenderShape.INVISIBLE;
    }

    @Override
    public boolean isPathfindable(BlockState s, BlockGetter l, BlockPos p, PathComputationType t) {
        return traversable || forme(s) == Shapes.empty();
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
