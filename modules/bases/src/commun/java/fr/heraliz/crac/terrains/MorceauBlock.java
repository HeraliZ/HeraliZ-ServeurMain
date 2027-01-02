package fr.heraliz.crac.terrains;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.LinkedHashMap;
import java.util.Map;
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
 * Bâtiment dessiné d'un tenant en 3D puis coupé en cases (comme les arbres de l'île) : UN bloc par bâtiment
 * ({@code crac:batiment_<nom>}), un état par case. Chaque case porte sa collision (donc l'arrêt des joueurs et des balles), sa
 * lumière, et le morceau du modèle qui tombe chez elle : rien d'animé, aucune entité, dessiné une fois avec le morceau de carte.
 * <p>
 * Les cases viennent de {@value #FICHIER} (dans le jar, lu des deux côtés à l'enregistrement des blocs) :
 * <pre>{"maison_1": {"cases": [{"boites": [[0,0,0,16,16,4]], "opaque": true, "lumiere": 0}, …]}}</pre>
 * Boîtes en 16es de bloc, bâtiment tel que dessiné ({@code facing=south}). Le numéro de la case k s'écrit en trois propriétés,
 * {@code centaine}, {@code dizaine}, {@code case} (WorldEdit garde une entrée par valeur de chaque propriété) ; c'est l'état à
 * mettre dans la palette du {@code .nbt}. Les numéros peuvent changer à chaque dessin : un terrain est remis à l'image de sa
 * sauvegarde à son premier chargement.
 */
public class MorceauBlock extends Block {
    public static final String FICHIER = "/crac_batiments.json";
    public static final DirectionProperty FACING = HorizontalDirectionalBlock.FACING;
    public static final IntegerProperty CASE = IntegerProperty.create("case", 0, 9), DIZAINE = IntegerProperty.create("dizaine", 0, 9);

    /** Une case : ses boîtes tournées des quatre façons, ce qu'elle fait de la lumière. */
    private record Cellule(VoxelShape[] formes, boolean opaque, int lumiere) {
    }

    private static final Cellule VIDE = new Cellule(new VoxelShape[] {Shapes.empty(), Shapes.empty(), Shapes.empty(), Shapes.empty()}, false, 0);
    /** Le constructeur de Block demande états et lumière avant que nos champs existent. */
    private static final ThreadLocal<Cellule[]> EN_COURS = new ThreadLocal<>();

    private final Cellule[] cellules;
    private IntegerProperty centaine;

    private MorceauBlock(Cellule[] c) {
        super(Properties.of().mapColor(MapColor.METAL).sound(SoundType.METAL).strength(-1.0F, 3600000.0F).noLootTable().noOcclusion()
            .pushReaction(PushReaction.BLOCK).isViewBlocking((s, l, p) -> false).isSuffocating((s, l, p) -> false)
            .isValidSpawn((s, l, p, t) -> false).lightLevel(s -> cellule(c, s).lumiere));
        this.cellules = c;
        this.registerDefaultState(this.stateDefinition.any().setValue(FACING, Direction.SOUTH).setValue(CASE, 0).setValue(DIZAINE, 0).setValue(this.centaine, 0));
    }

    private static MorceauBlock creer(Cellule[] c) {
        EN_COURS.set(c);
        try {
            return new MorceauBlock(c);
        } finally {
            EN_COURS.remove();
        }
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        this.centaine = centaine(EN_COURS.get().length);
        b.add(FACING, CASE, DIZAINE, this.centaine);
    }

    private static IntegerProperty centaine(int cases) {
        return IntegerProperty.create("centaine", 0, Math.max(1, (cases - 1) / 100));
    }

    // ------------------------------------------------------------------------------------------ lecture

    /** Les bâtiments en 3D du fichier (et ceux des essais automatiques) : nom -> bloc à créer. Aucun fichier : aucun bloc. */
    static Map<String, java.util.function.Supplier<MorceauBlock>> lire(String... fichiers) {
        Map<String, java.util.function.Supplier<MorceauBlock>> m = new LinkedHashMap<>();
        for (String f : fichiers) {
            try (InputStream in = MorceauBlock.class.getResourceAsStream(f)) {
                if (in == null) {
                    continue;
                }
                JsonObject o = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
                o.entrySet().forEach(e -> {
                    JsonArray l = e.getValue().getAsJsonObject().getAsJsonArray("cases");
                    Cellule[] c = new Cellule[l.size()];
                    for (int i = 0; i < c.length; i++) {
                        c[i] = cellule(l.get(i).getAsJsonObject());
                    }
                    m.put(e.getKey(), () -> creer(c));
                });
            } catch (IOException | RuntimeException e) {
                throw new IllegalStateException(f + " illisible", e);   // un jar mal fait se voit tout de suite, pas en jeu
            }
        }
        return m;
    }

    private static Cellule cellule(JsonObject o) {
        VoxelShape[] f = {Shapes.empty(), Shapes.empty(), Shapes.empty(), Shapes.empty()};
        if (o.has("boites")) {
            for (JsonElement e : o.getAsJsonArray("boites")) {
                double[] b = new double[6];
                for (int i = 0; i < 6; i++) {
                    b[i] = e.getAsJsonArray().get(i).getAsDouble();
                }
                double x0 = b[0], z0 = b[2], x1 = b[3], z1 = b[5];
                Direction d = Direction.SOUTH;
                for (int q = 0; q < 4; q++) {
                    f[d.get2DDataValue()] = Shapes.or(f[d.get2DDataValue()], Block.box(x0, b[1], z0, x1, b[4], z1));
                    double x = x0, xx = x1;   // un quart de tour dans le sens des aiguilles, vu de dessus
                    x0 = 16 - z1;
                    x1 = 16 - z0;
                    z0 = x;
                    z1 = xx;
                    d = d.getClockWise();
                }
            }
        }
        return new Cellule(f, o.has("opaque") && o.get("opaque").getAsBoolean(), o.has("lumiere") ? Math.max(0, Math.min(15, o.get("lumiere").getAsInt())) : 0);
    }

    // ------------------------------------------------------------------------------------------ états

    public int cases() {
        return this.cellules.length;
    }

    /** L'état de la case k, bâtiment tel que dessiné. */
    public BlockState etat(int k) {
        return this.defaultBlockState().setValue(CASE, k % 10).setValue(DIZAINE, k / 10 % 10).setValue(this.centaine, k / 100);
    }

    private static int numero(BlockState s) {
        int c = 0;
        for (var p : s.getProperties()) {
            if (p instanceof IntegerProperty i) {
                c += s.getValue(i) * (i == CASE ? 1 : i == DIZAINE ? 10 : 100);
            }
        }
        return c;
    }

    private static Cellule cellule(Cellule[] c, BlockState s) {
        int k = numero(s);
        return k < c.length ? c[k] : VIDE;
    }

    @Override
    public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos pos, CollisionContext c) {
        return cellule(this.cellules, s).formes[s.getValue(FACING).get2DDataValue()];
    }

    @Override
    public VoxelShape getOcclusionShape(BlockState s, BlockGetter l, BlockPos pos) {
        return Shapes.empty();
    }

    @Override
    public boolean propagatesSkylightDown(BlockState s, BlockGetter l, BlockPos pos) {
        return !cellule(this.cellules, s).opaque;
    }

    @Override
    public int getLightBlock(BlockState s, BlockGetter l, BlockPos pos) {
        return cellule(this.cellules, s).opaque ? 15 : 0;
    }

    @Override
    public boolean isPathfindable(BlockState s, BlockGetter l, BlockPos pos, PathComputationType t) {
        return this.getShape(s, l, pos, CollisionContext.empty()).isEmpty();
    }

    @Override
    public BlockState rotate(BlockState s, Rotation r) {
        return s.setValue(FACING, r.rotate(s.getValue(FACING)));
    }

    @Override
    public BlockState mirror(BlockState s, Mirror m) {
        return s;   // jamais retourné : un modèle 3D n'a pas de miroir
    }
}
