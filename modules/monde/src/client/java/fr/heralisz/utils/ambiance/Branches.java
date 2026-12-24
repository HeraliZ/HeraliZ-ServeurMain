package fr.heralisz.utils.ambiance;

import fr.heralisz.utils.HeraliszUtils;
import it.unimi.dsi.fastutil.objects.Reference2ByteOpenHashMap;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.BiomeColors;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.BlockModelShaper;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.texture.MissingTextureAtlasSprite;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.FoliageColor;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.CrossCollisionBlock;
import net.minecraft.world.level.block.FenceGateBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.TrapDoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Half;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.ChunkRenderTypeSet;
import net.minecraftforge.client.event.ModelEvent;
import net.minecraftforge.client.event.RegisterColorHandlersEvent;
import net.minecraftforge.client.model.BakedModelWrapper;
import net.minecraftforge.client.model.data.ModelData;
import net.minecraftforge.client.model.data.ModelProperty;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import org.jetbrains.annotations.NotNull;
import org.jetbrains.annotations.Nullable;

/**
 * Vraies branches (24/12) : dans les arbres de la carte, 611 000 portillons (40 faces chacun), des barrières et des trappes de sapin
 * servent de branches et y dessinent des « H » de bois. Ici, le jeu du joueur les dessine en rameaux d'écorce avec des aiguilles ou des
 * feuilles (6 à 12 faces) : plus beau, et bien moins de faces en forêt. L'andésite, les escaliers et les dalles pris dans un tronc
 * reçoivent son écorce. Les blocs, leurs collisions et le serveur ne changent pas.
 * <p>
 * Le choix se fait bloc par bloc quand un morceau de carte se construit, jamais à chaque image, avec la règle de {@link RegleBranche} :
 * un vrai portillon de clôture (posé sur le sol, ou contre une construction) garde toujours son dessin. Seulement sur la carte de loot
 * (monde principal, règle essayée sur tous ses blocs) : spawn, casino, arènes et tutoriel ne changent pas. Modèles et image :
 * heraliz_terrain, models/block/branches et textures/block/branches ; s'ils manquent, tout reste comme avant.
 */
@Mod.EventBusSubscriber(modid = HeraliszUtils.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class Branches {
    /** Tout couper d'un coup (portillons, barrières, trappes et pierres des troncs dessinés comme avant) : false. */
    private static final boolean ACTIF = true;
    private static final Block[] PORTILLONS = {Blocks.SPRUCE_FENCE_GATE, Blocks.DARK_OAK_FENCE_GATE, Blocks.JUNGLE_FENCE_GATE, Blocks.BIRCH_FENCE_GATE};
    private static final Block[] BARRIERES = {Blocks.SPRUCE_FENCE, Blocks.DARK_OAK_FENCE, Blocks.JUNGLE_FENCE, Blocks.BIRCH_FENCE, Blocks.OAK_FENCE};
    private static final Block[] TRAPPES = {Blocks.SPRUCE_TRAPDOOR};
    /** Blocs qui prennent l'écorce d'un tronc : la foncée (celle du bois d'acacia) et la claire (celle du bois de bouleau écorcé). */
    private static final Block[] FONCEE = {Blocks.ANDESITE, Blocks.ANDESITE_STAIRS, Blocks.ANDESITE_SLAB, Blocks.DIORITE_SLAB};
    private static final Block[] CLAIRE = {Blocks.SPRUCE_STAIRS, Blocks.SPRUCE_SLAB};
    /** Murets qui servent de tronc ; blocs dont les arbres sont aussi faits (tolérés à côté d'une branche) ; plantes et neige fine. */
    private static final Set<String> MURS = Set.of("andesite_wall", "mud_brick_wall", "diorite_wall", "mossy_cobblestone_wall");
    private static final Set<String> TOLERES = Set.of("andesite", "andesite_slab", "andesite_stairs", "spruce_slab", "spruce_stairs", "diorite_slab", "snow_block");
    private static final Set<String> SOLS = Set.of("grass_block", "dirt", "coarse_dirt", "podzol", "rooted_dirt", "mud", "sand", "gravel", "stone",
            "moss_block", "moss_carpet", "farmland", "dirt_path");
    private static final Set<String> MOUS = Set.of("snow", "grass", "fern", "tall_grass", "large_fern", "vine", "water", "light", "dead_bush", "cobweb");
    private static final String[] SORTES = {"nue", "aiguilles", "feuilles", "feuilles"};              // selon l'essence de la feuille voisine

    /** Sorte de chaque bloc du jeu, plus 16 fois son essence de feuille. Par bloc, jamais par numéro : ils changent en rejoignant le serveur. */
    private static volatile Reference2ByteOpenHashMap<Block> sortes = new Reference2ByteOpenHashMap<>();
    private static final Map<String, BakedModel> DESSINS = new HashMap<>();
    /** Dernière branche choisie par ce fil de construction : son endroit et la couleur de son feuillage. */
    private static final ThreadLocal<long[]> DERNIERE = ThreadLocal.withInitial(() -> new long[]{Long.MIN_VALUE, -1});

    private Branches() {}

    private static String[] noms() {
        String[] o = new String[42];
        int k = 0;
        for (String s : new String[]{"nue", "aiguilles", "feuilles"}) {
            for (String h : new String[]{"milieu", "haut", "bas"}) {
                for (String n : new String[]{"x_%s_0", "x_%s_1", "z_%s_0", "z_%s_1"}) {
                    o[k++] = s + "_" + n.replace("%s", h);
                }
            }
            o[k++] = s + "_croix_milieu_0";
            o[k++] = s + "_debout_milieu_0";
        }
        return o;
    }

    private static ResourceLocation modele(String nom) {
        return new ResourceLocation(HeraliszUtils.MODID, "block/branches/" + nom);
    }

    @SubscribeEvent
    public static void modeles(ModelEvent.RegisterAdditional e) {
        if (!ACTIF) return;
        for (String n : noms()) {
            e.register(modele(n));
        }
    }

    @SubscribeEvent
    public static void remplacer(ModelEvent.ModifyBakingResult e) {
        DESSINS.clear();
        if (!ACTIF) return;
        try {
            Map<ResourceLocation, BakedModel> m = e.getModels();
            for (String n : noms()) {
                BakedModel b = m.get(modele(n));
                if (b == null || MissingTextureAtlasSprite.getLocation().equals(b.getParticleIcon(ModelData.EMPTY).contents().name())) {
                    DESSINS.clear();
                    HeraliszUtils.LOG.warn("Vraies branches : modèle {} absent, les arbres gardent leurs portillons", n);
                    return;
                }
                DESSINS.put(n, b);
            }
            preparer();
            envelopper(m, PORTILLONS, RegleBranche.PORTILLON);
            envelopper(m, BARRIERES, RegleBranche.BARRIERE);
            envelopper(m, TRAPPES, RegleBranche.TRAPPE);
            enEcorce(m, FONCEE, Blocks.ACACIA_WOOD);
            enEcorce(m, CLAIRE, Blocks.STRIPPED_BIRCH_WOOD);
        } catch (RuntimeException ex) {
            HeraliszUtils.LOG.error("Vraies branches indisponibles, les arbres gardent leurs portillons", ex);
        }
    }

    private static void envelopper(Map<ResourceLocation, BakedModel> m, Block[] blocs, int genre) {
        for (Block b : blocs) {
            for (BlockState s : b.getStateDefinition().getPossibleStates()) {
                if (genre == RegleBranche.TRAPPE && s.getValue(TrapDoorBlock.OPEN)) continue;
                BakedModel[] d = dessins(s, genre);
                m.computeIfPresent(BlockModelShaper.stateToModelLocation(s), (k, avant) -> new Modele(avant, genre, d));
            }
        }
    }

    private static void enEcorce(Map<ResourceLocation, BakedModel> m, Block[] blocs, Block tronc) {
        BakedModel t = m.get(BlockModelShaper.stateToModelLocation(tronc.defaultBlockState()));
        if (t == null) return;
        TextureAtlasSprite ecorce = t.getParticleIcon(ModelData.EMPTY);
        for (Block b : blocs) {
            int genre = b instanceof StairBlock ? RegleBranche.ESCALIER : b instanceof SlabBlock ? RegleBranche.DALLE : RegleBranche.ANDESITE;
            for (BlockState s : b.getStateDefinition().getPossibleStates()) {
                m.computeIfPresent(BlockModelShaper.stateToModelLocation(s), (k, avant) -> new Ecorce(avant, genre, s, ecorce));
            }
        }
    }

    /** Dessins possibles de cet état : [essence de la feuille voisine 0 à 3, dessin 0 ou 1]. */
    private static BakedModel[] dessins(BlockState s, int genre) {
        String sens, hauteur = "milieu";
        if (genre == RegleBranche.PORTILLON) {
            sens = s.getValue(FenceGateBlock.FACING).getAxis() == Direction.Axis.Z ? "x" : "z";      // en travers du passage
        } else if (genre == RegleBranche.TRAPPE) {
            sens = s.getValue(TrapDoorBlock.FACING).getAxis() == Direction.Axis.Z ? "z" : "x";       // part du bloc qui porte la trappe
            hauteur = s.getValue(TrapDoorBlock.HALF) == Half.TOP ? "haut" : "bas";
        } else {
            boolean ns = s.getValue(CrossCollisionBlock.NORTH) || s.getValue(CrossCollisionBlock.SOUTH);
            boolean eo = s.getValue(CrossCollisionBlock.EAST) || s.getValue(CrossCollisionBlock.WEST);
            sens = ns && eo ? "croix" : eo ? "x" : ns ? "z" : "debout";
        }
        BakedModel[] o = new BakedModel[8];
        for (int f = 0; f < 4; f++) {
            for (int n = 0; n < 2; n++) {
                o[f * 2 + n] = DESSINS.get(SORTES[f] + "_" + sens + "_" + hauteur + "_" + (sens.length() == 1 ? n : 0));
            }
        }
        return o;
    }

    /** Couleur du feuillage des rameaux : celle de la feuille la plus proche, nuancée comme elle ({@link Verdure}). */
    @SubscribeEvent
    public static void couleurs(RegisterColorHandlersEvent.Block e) {
        if (!ACTIF) return;
        for (Block[] t : new Block[][]{PORTILLONS, BARRIERES, TRAPPES}) {
            e.register((s, l, p, i) -> i != 0 || p == null || l == null || l instanceof Level ? -1 : couleur(l, p), t);   // Level : éclats d'un bloc cassé, sans teinte
        }
    }

    /** La carte de loot (monde principal). */
    static boolean surLaCarte() {
        ClientLevel l = Minecraft.getInstance().level;
        return l != null && l.dimension() == Level.OVERWORLD;
    }

    private static int couleur(BlockAndTintGetter l, BlockPos p) {
        long[] d = DERNIERE.get();
        if (d[0] != p.asLong()) {
            noter(l, p, RegleBranche.feuille(new Autour(l, p)));
        }
        return (int) d[1];
    }

    private static void noter(BlockAndTintGetter l, BlockPos p, int feuille) {
        long[] d = DERNIERE.get();
        d[0] = p.asLong();
        d[1] = switch (feuille) {
            case 1 -> Verdure.teinter(FoliageColor.getEvergreenColor(), p.getX(), p.getZ(), Verdure.EPICEA);
            case 2 -> Verdure.teinter(FoliageColor.getBirchColor(), p.getX(), p.getZ(), Verdure.BOULEAU);
            case 3 -> Verdure.teinter(BiomeColors.getAverageFoliageColor(l, p), p.getX(), p.getZ(), Verdure.FEUILLES);
            default -> -1;
        };
    }

    // ------------------------------------------------------------------------------------------------ sortes de blocs
    private static void preparer() {
        Reference2ByteOpenHashMap<Block> t = new Reference2ByteOpenHashMap<>(BuiltInRegistries.BLOCK.size());
        t.defaultReturnValue((byte) RegleBranche.CONSTRUCTION);
        for (Block b : BuiltInRegistries.BLOCK) {
            int s = sorte(b, BuiltInRegistries.BLOCK.getKey(b));
            int essence = s != RegleBranche.FEUILLE ? 0 : b == Blocks.SPRUCE_LEAVES ? 1 : b == Blocks.BIRCH_LEAVES ? 2 : 3;
            if (s != RegleBranche.CONSTRUCTION) t.put(b, (byte) (s + 16 * essence));
        }
        sortes = t;
    }

    private static int sorte(Block b, ResourceLocation id) {
        String n = id.getPath();
        if (b.defaultBlockState().isAir()) return RegleBranche.AIR;
        if (n.endsWith("_leaves")) return RegleBranche.FEUILLE;
        if (id.getNamespace().equals("minecraft")) {
            if (n.endsWith("_wood")) return RegleBranche.TRONC_BOIS;
            if (n.endsWith("_log") || MURS.contains(n)) return RegleBranche.TRONC;
            for (Block[] t : new Block[][]{PORTILLONS, BARRIERES, TRAPPES}) {
                for (Block q : t) {
                    if (q == b) return RegleBranche.BRANCHE;
                }
            }
            if (TOLERES.contains(n)) return RegleBranche.BOIS;
            if (MOUS.contains(n)) return RegleBranche.MOU;
            if (SOLS.contains(n)) return RegleBranche.SOL;
        }
        return RegleBranche.CONSTRUCTION;
    }

    /** Les blocs autour d'un endroit du morceau de carte en construction. */
    private static final class Autour implements RegleBranche.Voisins {
        private final Reference2ByteOpenHashMap<Block> table = sortes;
        private final BlockAndTintGetter monde;
        private final int x, y, z;
        private final BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();

        Autour(BlockAndTintGetter monde, BlockPos ici) {
            this.monde = monde;
            this.x = ici.getX();
            this.y = ici.getY();
            this.z = ici.getZ();
        }

        private int bloc(int dx, int dy, int dz) {
            return table.getByte(monde.getBlockState(p.set(x + dx, y + dy, z + dz)).getBlock());
        }

        @Override
        public int sorte(int dx, int dy, int dz) {
            return bloc(dx, dy, dz) & 15;
        }

        @Override
        public int feuille(int dx, int dy, int dz) {
            return bloc(dx, dy, dz) >> 4;
        }
    }

    // ------------------------------------------------------------------------------------------------ modèle
    /** Le modèle d'origine, sauf là où la règle voit une branche. */
    private static final class Modele extends BakedModelWrapper<BakedModel> {
        private static final ModelProperty<BakedModel> DESSIN = new ModelProperty<>();
        private final int genre;
        private final BakedModel[] dessins;
        /** Pied d'un buisson : une tige d'écorce au lieu d'une barrière (40 faces) qu'on verrait à travers les feuilles. */
        private final BakedModel tige = DESSINS.get("nue_debout_milieu_0");

        Modele(BakedModel avant, int genre, BakedModel[] dessins) {
            super(avant);
            this.genre = genre;
            this.dessins = dessins;
        }

        @Override
        public @NotNull ModelData getModelData(@NotNull BlockAndTintGetter l, @NotNull BlockPos p, @NotNull BlockState s, @NotNull ModelData d) {
            if (surLaCarte()) {
                Autour autour = new Autour(l, p);
                if (RegleBranche.estBranche(autour, genre)) {
                    int f = RegleBranche.feuille(autour);
                    noter(l, p, f);
                    BakedModel m = dessins[f * 2 + RegleBranche.dessin(p.getX(), p.getY(), p.getZ())];
                    if (m != null) return ModelData.builder().with(DESSIN, m).build();
                } else if (genre == RegleBranche.BARRIERE && RegleBranche.coeurDeBuisson(autour)) {
                    noter(l, p, 0);
                    return ModelData.builder().with(DESSIN, tige).build();
                }
            }
            return super.getModelData(l, p, s, d);
        }

        @Override
        public @NotNull List<BakedQuad> getQuads(@Nullable BlockState s, @Nullable Direction cote, @NotNull RandomSource r, @NotNull ModelData d, @Nullable RenderType t) {
            BakedModel m = d.get(DESSIN);
            return m == null ? super.getQuads(s, cote, r, d, t) : m.getQuads(s, cote, r, ModelData.EMPTY, t);
        }

        @Override
        public @NotNull ChunkRenderTypeSet getRenderTypes(@NotNull BlockState s, @NotNull RandomSource r, @NotNull ModelData d) {
            BakedModel m = d.get(DESSIN);
            return m == null ? super.getRenderTypes(s, r, d) : m.getRenderTypes(s, r, ModelData.EMPTY);
        }

        /** Rameaux (seuls dessins de ces blocs en « cutout_mipped ») : lumière du bloc, sans ombrage des coins. */
        @Override
        public boolean useAmbientOcclusion(@NotNull BlockState s, @NotNull RenderType t) {
            return t != RenderType.cutoutMipped() && super.useAmbientOcclusion(s, t);
        }
    }

    /** Andésite, escalier ou dalle : les mêmes faces, avec l'écorce du tronc, là où la règle le voit dans un arbre. */
    private static final class Ecorce extends BakedModelWrapper<BakedModel> {
        private static final ModelProperty<Boolean> TRONC = new ModelProperty<>();
        private static final ModelData OUI = ModelData.builder().with(TRONC, true).build();
        private final int genre;
        /** Les faces des six côtés, puis celles de l'intérieur. */
        private final List<List<BakedQuad>> faces = new ArrayList<>(7);

        Ecorce(BakedModel avant, int genre, BlockState s, TextureAtlasSprite ecorce) {
            super(avant);
            this.genre = genre;
            for (int i = 0; i < 7; i++) {
                List<BakedQuad> o = new ArrayList<>();
                for (BakedQuad q : avant.getQuads(s, i < 6 ? Direction.values()[i] : null, RandomSource.create(1L), ModelData.EMPTY, null)) {
                    o.add(habiller(q, ecorce));
                }
                faces.add(List.copyOf(o));
            }
        }

        /** La même face, au même endroit de l'image d'écorce. */
        private static BakedQuad habiller(BakedQuad q, TextureAtlasSprite ecorce) {
            int[] v = q.getVertices().clone();
            int pas = v.length / 4;                                      // position (3), couleur, u, v, lumière, normale
            for (int i = 0; i < 4; i++) {
                float u = q.getSprite().getUOffset(Float.intBitsToFloat(v[i * pas + 4])), w = q.getSprite().getVOffset(Float.intBitsToFloat(v[i * pas + 5]));
                v[i * pas + 4] = Float.floatToRawIntBits(ecorce.getU(u));
                v[i * pas + 5] = Float.floatToRawIntBits(ecorce.getV(w));
            }
            return new BakedQuad(v, q.getTintIndex(), q.getDirection(), ecorce, q.isShade(), q.hasAmbientOcclusion());
        }

        @Override
        public @NotNull ModelData getModelData(@NotNull BlockAndTintGetter l, @NotNull BlockPos p, @NotNull BlockState s, @NotNull ModelData d) {
            return surLaCarte() && RegleBranche.estEcorce(new Autour(l, p), genre) ? OUI : super.getModelData(l, p, s, d);
        }

        @Override
        public @NotNull List<BakedQuad> getQuads(@Nullable BlockState s, @Nullable Direction cote, @NotNull RandomSource r, @NotNull ModelData d, @Nullable RenderType t) {
            return d.has(TRONC) ? faces.get(cote == null ? 6 : cote.ordinal()) : super.getQuads(s, cote, r, d, t);
        }
    }
}
