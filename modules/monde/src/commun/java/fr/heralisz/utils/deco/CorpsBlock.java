package fr.heralisz.utils.deco;

import fr.heralisz.utils.HeraliszUtils;
import java.io.BufferedReader;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.SimpleWaterloggedBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.BlockStateProperties;
import net.minecraft.world.level.block.state.properties.BooleanProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.shapes.BooleanOp;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Corps d'un décor 3D (phare, moulin, radar, drapeaux, roue à aubes, mât d'antenne, château d'eau, grillage...) : bloc
 * invisible dont la collision est la forme exacte du modèle dans cette case (voxels de 2 pixels fusionnés en boîtes).
 * tools/gen_corps.py découpe les modèles et écrit la table data/heralisz_utils/corps_formes.txt (une forme par ligne :
 * son, puis boîtes) ; le générateur de la map pose le corps de forme N autour du bloc porteur du décor. Remplace les blocs
 * barrière : rien à viser au survol (pas de contour), on bute et les balles s'arrêtent sur le modèle lui-même (TaCZ
 * tire contre la forme de collision), pas sur des cubes invisibles. Incassable, sans objet, peut être dans l'eau.
 * <p>
 * Le numéro de forme s'écrit sur trois petites propriétés (24/12) : {@code forme_a × 196 + forme_b × 14 + forme_c}. Une seule
 * propriété de 2 821 valeurs occupait 1,9 Go de mémoire en permanence et allongeait le démarrage de 40 s : WorldEdit garde, pour
 * chaque état d'un bloc, une entrée par valeur de chaque propriété (états × valeurs : 15,9 millions, contre 0,24 million).
 * Seuls {@link #numero} et {@link #avecForme} connaissent cette écriture. Mondes d'avant (propriété « forme ») : CorpsAncien.
 */
public class CorpsBlock extends Block implements SimpleWaterloggedBlock {
    public static final BooleanProperty WATERLOGGED = BlockStateProperties.WATERLOGGED;
    private static final VoxelShape[] FORMES;
    private static final SoundType[] SONS;
    /**
     * Nombre de valeurs de forme_b et de forme_c. Ne change JAMAIS, pas plus que le nom des trois propriétés : les mondes
     * enregistrés en dépendent. Si la table grandit, seule forme_a prend des valeurs de plus : ce qui est posé ne bouge pas.
     */
    private static final int BASE = 14;
    private static final IntegerProperty FORME_A;
    private static final IntegerProperty FORME_B = IntegerProperty.create("forme_b", 0, BASE - 1);
    private static final IntegerProperty FORME_C = IntegerProperty.create("forme_c", 0, BASE - 1);

    static {
        List<VoxelShape> formes = new ArrayList<>();
        List<SoundType> sons = new ArrayList<>();
        try (InputStream in = CorpsBlock.class.getResourceAsStream("/data/heralisz_utils/corps_formes.txt")) {
            BufferedReader r = new BufferedReader(new InputStreamReader(in, StandardCharsets.UTF_8));
            double res = 8;
            String ligne;
            while ((ligne = r.readLine()) != null) {
                if (ligne.isBlank() || ligne.startsWith("#")) {
                    continue;
                }
                String[] t = ligne.trim().split(" ");
                if (t[0].equals("res")) {
                    res = Double.parseDouble(t[1]);
                    continue;
                }
                sons.add(switch (t[0]) {
                    case "bois" -> SoundType.WOOD;
                    case "pierre" -> SoundType.STONE;
                    default -> SoundType.METAL;
                });
                VoxelShape f = Shapes.empty();
                for (int i = 1; i < t.length; i++) {
                    String[] b = t[i].split(",");
                    f = Shapes.joinUnoptimized(f, Shapes.box(Integer.parseInt(b[0]) / res, Integer.parseInt(b[1]) / res,
                            Integer.parseInt(b[2]) / res, Integer.parseInt(b[3]) / res, Integer.parseInt(b[4]) / res,
                            Integer.parseInt(b[5]) / res), BooleanOp.OR);
                }
                formes.add(f.optimize());
            }
        } catch (Exception e) {
            HeraliszUtils.LOG.error("Table des corps de décor illisible (data/heralisz_utils/corps_formes.txt)", e);
        }
        while (formes.size() < 2) {                               // une propriété entière a au moins deux valeurs
            formes.add(Shapes.block());
            sons.add(SoundType.METAL);
        }
        FORMES = formes.toArray(new VoxelShape[0]);
        SONS = sons.toArray(new SoundType[0]);
        FORME_A = IntegerProperty.create("forme_a", 0, Math.max(1, (FORMES.length - 1) / (BASE * BASE)));
    }

    /** Forme de chaque état, toute prête (comme Deco) : demandée à chaque déplacement, balle ou recherche de chemin. */
    private final Map<BlockState, VoxelShape> formes = new IdentityHashMap<>();

    public CorpsBlock(BlockBehaviour.Properties props) {
        super(props);
        registerDefaultState(avecForme(stateDefinition.any(), 0).setValue(WATERLOGGED, false));
        for (BlockState s : stateDefinition.getPossibleStates()) {
            formes.put(s, FORMES[numero(s)]);
        }
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(FORME_A, FORME_B, FORME_C, WATERLOGGED);
    }

    /** Numéro de forme de cet état (sa ligne dans la table) ; place libre après la fin de la table : 0. */
    public static int numero(BlockState s) {
        int n = (s.getValue(FORME_A) * BASE + s.getValue(FORME_B)) * BASE + s.getValue(FORME_C);
        return n < FORMES.length ? n : 0;
    }

    /** Le même état avec cette forme ; numéro hors de la table : forme 0. */
    public static BlockState avecForme(BlockState s, int numero) {
        int n = numero >= 0 && numero < FORMES.length ? numero : 0;
        return s.setValue(FORME_A, n / (BASE * BASE)).setValue(FORME_B, n / BASE % BASE).setValue(FORME_C, n % BASE);
    }

    @Override
    public RenderShape getRenderShape(BlockState s) {
        return RenderShape.INVISIBLE;
    }

    /** Rien à viser : pas de contour au survol, le décor se regarde comme un objet. */
    @Override
    public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
        return Shapes.empty();
    }

    @Override
    public VoxelShape getCollisionShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
        return formes.get(s);
    }

    /** La caméra (troisième personne) bute aussi sur le modèle. */
    @Override
    public VoxelShape getVisualShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
        return formes.get(s);
    }

    @Override
    public SoundType getSoundType(BlockState s, LevelReader l, BlockPos p, Entity e) {
        return SONS[numero(s)];
    }

    @Override
    public FluidState getFluidState(BlockState s) {
        return s.getValue(WATERLOGGED) ? Fluids.WATER.getSource(false) : super.getFluidState(s);
    }

    @Override
    public BlockState updateShape(BlockState s, Direction d, BlockState voisin, LevelAccessor l, BlockPos p, BlockPos pv) {
        if (s.getValue(WATERLOGGED)) {
            l.scheduleTick(p, Fluids.WATER, Fluids.WATER.getTickDelay(l));
        }
        return s;
    }

    @Override
    public boolean propagatesSkylightDown(BlockState s, BlockGetter l, BlockPos p) {
        return !s.getValue(WATERLOGGED);
    }

    @Override
    public float getShadeBrightness(BlockState s, BlockGetter l, BlockPos p) {
        return 1.0f;
    }

    /** Pas de particules de pas ni de chute (le bloc est invisible : on marche sur le modèle). */
    @Override
    public boolean addLandingEffects(BlockState s, ServerLevel l, BlockPos p, BlockState s2, LivingEntity e, int n) {
        return true;
    }

    @Override
    public boolean addRunningEffects(BlockState s, Level l, BlockPos p, Entity e) {
        return true;
    }

    @Override
    public boolean isPathfindable(BlockState s, BlockGetter l, BlockPos p, PathComputationType t) {
        return false;
    }
}
