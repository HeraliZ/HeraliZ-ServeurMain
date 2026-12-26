package fr.heraliz.decors.bloc;

import java.util.function.Function;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Objet de rue ou de campagne d'une ou plusieurs cases (24/12). « facing » : le côté qu'il montre. « case » (absente s'il n'y en a qu'une) :
 * 0 en bas à gauche devant pour celui qui le regarde, puis vers sa droite, puis vers le fond, puis vers le haut. La case 0 porte tout le modèle,
 * les autres n'ont que leur part de collision. Aucune entité, aucun effet au clic droit ; à la main, il se pose et part en entier.
 */
public class MeubleRue extends Deco {
    public static final DirectionProperty FACING = MultiBloc.FACING;
    /** Propriété « case » du bloc en cours de création : le constructeur de Block la demande avant que nos champs existent. */
    private static final ThreadLocal<IntegerProperty> EN_COURS = new ThreadLocal<>();

    private final int largeur, hauteur, profondeur;
    private final IntegerProperty caseN;

    private MeubleRue(Properties p, Function<BlockState, VoxelShape> forme, boolean traversable, int l, int h, int pr, IntegerProperty c) {
        super(p, forme, traversable, Effet.AUCUN);
        this.largeur = l;
        this.hauteur = h;
        this.profondeur = pr;
        this.caseN = c;
        BlockState s = stateDefinition.any().setValue(FACING, Direction.NORTH);
        registerDefaultState(c == null ? s : s.setValue(c, 0));
    }

    /** boites : collision en pixels, objet vu de face (x de gauche à droite, y vers le haut, z = 16 devant, vers les négatifs au fond). */
    public static MeubleRue creer(Properties p, int l, int h, int pr, double[][] boites, boolean traversable) {
        int n = l * h * pr;
        IntegerProperty c = n > 1 ? IntegerProperty.create("case", 0, n - 1) : null;
        EN_COURS.set(c);
        try {
            return new MeubleRue(p, s -> part(boites, l, pr, c == null ? 0 : s.getValue(c), s.getValue(FACING)), traversable, l, h, pr, c);
        } finally {
            EN_COURS.remove();
        }
    }

    /** La part de la collision qui tombe dans une case, tournée vers f. */
    private static VoxelShape part(double[][] boites, int l, int pr, int n, Direction f) {
        int i = n % l, k = n / l % pr, j = n / (l * pr);
        VoxelShape v = Shapes.empty();
        for (double[] b : boites) {
            double x0 = Math.max(0, b[0] - 16 * i), x1 = Math.min(16, b[3] - 16 * i), y0 = Math.max(0, b[1] - 16 * j),
                    y1 = Math.min(j == 0 ? 24 : 16, b[4] - 16 * j), z0 = Math.max(0, b[2] + 16 * k), z1 = Math.min(16, b[5] + 16 * k);
            if (x1 - x0 > 0.01 && y1 - y0 > 0.01 && z1 - z0 > 0.01) v = Shapes.or(v, tournerSud(new AABB(x0 / 16, y0 / 16, z0 / 16, x1 / 16, y1 / 16, z1 / 16), f));
        }
        return v.isEmpty() ? boite(5, 5, 5, 11, 11, 11) : v.optimize();
    }

    /** Tourne une boîte dessinée face au sud vers la direction f. */
    private static VoxelShape tournerSud(AABB b, Direction f) {
        return Shapes.create(switch (f) {
            case NORTH -> new AABB(1 - b.maxX, b.minY, 1 - b.maxZ, 1 - b.minX, b.maxY, 1 - b.minZ);
            case EAST -> new AABB(b.minZ, b.minY, 1 - b.maxX, b.maxZ, b.maxY, 1 - b.minX);
            case WEST -> new AABB(1 - b.maxZ, b.minY, b.minX, 1 - b.minZ, b.maxY, b.maxX);
            default -> b;
        });
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(FACING);
        if (EN_COURS.get() != null) b.add(EN_COURS.get());
    }

    private int nombre() {
        return largeur * hauteur * profondeur;
    }

    private int numero(BlockState s) {
        return caseN == null ? 0 : s.getValue(caseN);
    }

    /** Place de la case n quand la case 0 est en p. */
    private BlockPos place(BlockPos p, Direction f, int n) {
        return p.relative(f.getCounterClockWise(), n % largeur).relative(f.getOpposite(), n / largeur % profondeur).above(n / (largeur * profondeur));
    }

    @Override
    public BlockState getStateForPlacement(BlockPlaceContext c) {
        Direction f = c.getHorizontalDirection().getOpposite();
        for (int n = 1; n < nombre(); n++) {
            if (!c.getLevel().getBlockState(place(c.getClickedPos(), f, n)).canBeReplaced()) return null;
        }
        return defaultBlockState().setValue(FACING, f);
    }

    @Override
    public void setPlacedBy(Level l, BlockPos p, BlockState s, LivingEntity e, ItemStack st) {
        if (l.isClientSide || numero(s) != 0) return;
        for (int n = 1; n < nombre(); n++) l.setBlock(place(p, s.getValue(FACING), n), s.setValue(caseN, n), 3);
    }

    @Override
    public void onRemove(BlockState s, Level l, BlockPos p, BlockState neuf, boolean deplace) {
        super.onRemove(s, l, p, neuf, deplace);
        if (l.isClientSide || caseN == null || neuf.is(this)) return;
        Direction f = s.getValue(FACING);
        int ici = numero(s);
        BlockPos zero = p.relative(f.getCounterClockWise(), -(ici % largeur)).relative(f.getOpposite(), -(ici / largeur % profondeur)).below(ici / (largeur * profondeur));
        for (int n = 0; n < nombre(); n++) {
            BlockPos o = place(zero, f, n);
            if (n != ici && l.getBlockState(o) == s.setValue(caseN, n)) l.setBlock(o, Blocks.AIR.defaultBlockState(), 35);
        }
    }

    @Override
    public BlockState rotate(BlockState s, Rotation r) {
        return s.setValue(FACING, r.rotate(s.getValue(FACING)));
    }

    @Override
    public BlockState mirror(BlockState s, Mirror m) {
        return nombre() > 1 ? s : s.rotate(m.getRotation(s.getValue(FACING)));
    }
}
