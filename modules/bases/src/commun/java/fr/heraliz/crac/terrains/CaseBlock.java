package fr.heraliz.crac.terrains;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.HorizontalDirectionalBlock;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Case d'un bâtiment en modèle 3D (caravane, clôture) : un seul bloc pour tous, {@code crac:case_batiment}. Son état dit
 * seulement ce que la case FAIT (collision, côtés qui arrêtent la lumière, lampe), d'après les sortes de
 * {@value #FICHIER} ; ce qu'elle MONTRE, le joueur le sait par sa position ({@code ModelesBases}).
 * <p>
 * Le numéro de la sorte s'écrit en deux propriétés (WorldEdit garde une entrée par valeur de chacune). Fichier écrit par
 * {@code modules/bases/outils/terrains/modeles3d.py}.
 */
public class CaseBlock extends Block {
    private static final String FICHIER = "/crac_cases.json";
    public static final DirectionProperty FACING = HorizontalDirectionalBlock.FACING;
    public static final IntegerProperty SORTE = IntegerProperty.create("sorte", 0, 9), DIZAINE = IntegerProperty.create("dizaine", 0, 9);

    /** Ce que fait une case : formes tournées des quatre façons, plaques qui arrêtent la lumière, lampe, ombre. */
    private record Sorte(VoxelShape[] formes, VoxelShape[] plaques, int lampe, boolean ombre) {
    }

    private static final VoxelShape[] RIEN = {Shapes.empty(), Shapes.empty(), Shapes.empty(), Shapes.empty()};
    private static final Sorte VIDE = new Sorte(RIEN, RIEN, 0, false);
    private static final Sorte[] SORTES = lire();

    public CaseBlock() {
        // noOcclusion n'est pas mis : la lumière demande ses plaques ({@link #getOcclusionShape}) ; aucune n'est un cube, rien d'autre ne change
        super(Properties.of().mapColor(MapColor.METAL).sound(SoundType.METAL).strength(-1.0F, 3600000.0F).noLootTable()
            .pushReaction(PushReaction.BLOCK).isViewBlocking((s, l, p) -> false).isSuffocating((s, l, p) -> false)
            .isRedstoneConductor((s, l, p) -> false).isValidSpawn((s, l, p, t) -> false).lightLevel(s -> sorte(s).lampe));
        this.registerDefaultState(this.stateDefinition.any().setValue(FACING, Direction.SOUTH).setValue(SORTE, 0).setValue(DIZAINE, 0));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(FACING, SORTE, DIZAINE);
    }

    /** La case de cette sorte, tournée de tant de quarts dans le sens des aiguilles. */
    public BlockState etat(int sorte, int quarts) {
        if (sorte < 0 || sorte >= SORTES.length) {
            throw new IllegalArgumentException("sorte de case inconnue : " + sorte);
        }
        return this.defaultBlockState().setValue(FACING, Direction.from2DDataValue(quarts & 3)).setValue(SORTE, sorte % 10).setValue(DIZAINE, sorte / 10);
    }

    private static Sorte sorte(BlockState s) {
        int n = s.getValue(DIZAINE) * 10 + s.getValue(SORTE);
        return n < SORTES.length ? SORTES[n] : VIDE;
    }

    // ------------------------------------------------------------------------------------------ lecture

    private static Sorte[] lire() {
        try (InputStream in = CaseBlock.class.getResourceAsStream(FICHIER)) {
            List<Sorte> l = new ArrayList<>();
            for (JsonElement e : JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject().getAsJsonArray("sortes")) {
                JsonObject o = e.getAsJsonObject();
                List<double[]> boites = new ArrayList<>(), plaques = new ArrayList<>();
                for (JsonElement b : o.getAsJsonArray("boites")) {
                    double[] v = new double[6];
                    for (int i = 0; i < 6; i++) {
                        v[i] = b.getAsJsonArray().get(i).getAsDouble();
                    }
                    boites.add(v);
                }
                int cotes = o.get("cotes").getAsInt();
                for (Direction d : Direction.values()) {
                    if ((cotes >> d.get3DDataValue() & 1) != 0) {
                        plaques.add(new double[] {d == Direction.EAST ? 15 : 0, d == Direction.UP ? 15 : 0, d == Direction.SOUTH ? 15 : 0,
                            d == Direction.WEST ? 1 : 16, d == Direction.DOWN ? 1 : 16, d == Direction.NORTH ? 1 : 16});
                    }
                }
                l.add(new Sorte(quatre(boites), quatre(plaques), o.get("lampe").getAsInt(), o.get("ombre").getAsBoolean()));
            }
            return l.toArray(new Sorte[0]);
        } catch (IOException e) {
            throw new IllegalStateException(FICHIER + " illisible", e);
        }
    }

    private static VoxelShape[] quatre(List<double[]> boites) {
        if (boites.isEmpty()) {
            return RIEN;
        }
        VoxelShape[] v = new VoxelShape[4];
        for (int q = 0; q < 4; q++) {
            VoxelShape s = Shapes.empty();
            for (double[] b : boites) {
                double x0 = b[0], z0 = b[2], x1 = b[3], z1 = b[5];
                for (int i = 0; i < q; i++) {   // un quart dans le sens des aiguilles
                    double a = 16 - z1, c = 16 - z0;
                    z0 = x0;
                    z1 = x1;
                    x0 = a;
                    x1 = c;
                }
                s = Shapes.or(s, Block.box(x0, b[1], z0, x1, b[4], z1));
            }
            v[q] = s;
        }
        return v;
    }

    // ------------------------------------------------------------------------------------------ bloc

    @Override
    public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos pos, CollisionContext c) {
        return sorte(s).formes[s.getValue(FACING).get2DDataValue()];
    }

    @Override
    public boolean useShapeForLightOcclusion(BlockState s) {
        return true;
    }

    @Override
    public VoxelShape getOcclusionShape(BlockState s, BlockGetter l, BlockPos pos) {
        return sorte(s).plaques[s.getValue(FACING).get2DDataValue()];
    }

    @Override
    public boolean propagatesSkylightDown(BlockState s, BlockGetter l, BlockPos pos) {
        return !sorte(s).ombre;
    }

    @Override
    public int getLightBlock(BlockState s, BlockGetter l, BlockPos pos) {
        return sorte(s).ombre ? 5 : 0;
    }

    /** Aucune ombre de coin sur les blocs d'à côté : l'ombre du bâtiment est dans ses couleurs. */
    @Override
    public float getShadeBrightness(BlockState s, BlockGetter l, BlockPos pos) {
        return 1.0F;
    }

    @Override
    public boolean isPathfindable(BlockState s, BlockGetter l, BlockPos pos, PathComputationType t) {
        return sorte(s).formes == RIEN;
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
