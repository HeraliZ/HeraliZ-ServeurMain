package fr.heraliz.noyau.client.leger;

import fr.heraliz.noyau.HeralizNoyau;
import it.unimi.dsi.fastutil.objects.Reference2IntMap;
import it.unimi.dsi.fastutil.objects.Reference2IntOpenHashMap;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.List;
import java.util.Map;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.BlockModelShaper;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.SectionPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Property;
import net.minecraftforge.client.ChunkRenderTypeSet;
import net.minecraftforge.client.model.BakedModelWrapper;
import net.minecraftforge.client.model.data.ModelData;
import net.minecraftforge.client.model.data.ModelProperty;

/**
 * Terrain naturel vu de loin (24/12) : l'herbe, le sable, la neige ou la roche de l'île sont posés en couches d'un huitième de bloc ; de loin, quatre
 * ou seize colonnes voisines deviennent une seule face en pente ({@link Pentes}) : huit fois moins de faces dans une plaine enneigée, pour la même
 * image. Routes, trottoirs, ballast et tout ce qui est bâti gardent leur forme, et le terrain qui les touche aussi : la chaussée et les rails lisses
 * (module monde) sont posés dessus au huitième de bloc près.
 * <p>
 * Choix fait une fois par morceau de carte qui se construit ({@link Morceaux}), jamais à chaque image ; le sol du morceau est lu au premier bloc
 * de sol rencontré et sert à tous les autres, sur le même fil.
 */
final class SolLointain extends BakedModelWrapper<BakedModel> {
    private static final String MOD = "heraliz_decors", COUCHE = "couche_";
    private static final List<String> SOLS = List.of("herbe", "touffe", "litiere", "mousse", "sable", "sable_tasse", "terre", "roche", "neige");
    private static final ModelProperty<List<BakedQuad>> FACES = new ModelProperty<>();
    /** Colonne remplacée par la pente d'une voisine. */
    private static final ModelData COUVERTE = ModelData.builder().with(FACES, List.of()).build();
    private static final ChunkRenderTypeSet PLEIN = ChunkRenderTypeSet.of(RenderType.solid());
    /** Un carré de seize colonnes suit ses marches à un quart de bloc près (en huitièmes) : quatre points à l'écran là où il commence. */
    private static final float PLAN = 2;
    /** Une construction de morceau dure bien moins (ticks). */
    private static final int VIEUX = 40;
    /** Couche qui n'est pas du terrain (route, trottoir, ballast). */
    private static final int ROUTE = -1;
    /** État de sol naturel -> {@code matière << 4 | niveau} (1 à 8) ; {@link #ROUTE} : autre couche ; 0 : pas un sol. */
    private static volatile Reference2IntMap<BlockState> codes = new Reference2IntOpenHashMap<>();
    private static final ThreadLocal<Chantier> CHANTIER = ThreadLocal.withInitial(Chantier::new);

    /** Modèle et état du sol nu (couche qui porte une touffe : la couche de même niveau), pour son image et sa teinte. */
    private final BakedModel nu;
    private final BlockState sol;

    private SolLointain(BakedModel entier, BakedModel nu, BlockState sol) {
        super(entier);
        this.nu = nu;
        this.sol = sol;
    }

    /** Après {@link Plantes} : une couche qui porte une touffe compte comme son sol. */
    static void remplacer(Map<ResourceLocation, BakedModel> m) {
        Reference2IntOpenHashMap<BlockState> c = new Reference2IntOpenHashMap<>();
        List<Block> matieres = new ArrayList<>();
        for (String nom : SOLS) {
            Block b = BuiltInRegistries.BLOCK.getOptional(new ResourceLocation(MOD, COUCHE + nom)).orElse(null);
            Property<?> niveau = b == null ? null : b.getStateDefinition().getProperty("niveau");
            if (niveau == null) continue;
            for (BlockState s : b.getStateDefinition().getPossibleStates()) {
                BlockState sol = nom.equals("touffe") ? Plantes.sol(s) : s;
                if (sol == null || !(s.getValue(niveau) instanceof Integer n) || n < 1 || n > 8) continue;
                BakedModel nu = m.get(BlockModelShaper.stateToModelLocation(sol));
                if (nu == null || dessus(nu, sol, RandomSource.create(42)) == null) continue;
                if (!matieres.contains(sol.getBlock())) matieres.add(sol.getBlock());
                int code = matieres.indexOf(sol.getBlock()) + 1 << 4 | n;
                m.computeIfPresent(BlockModelShaper.stateToModelLocation(s), (k, entier) -> {
                    c.put(s, code);
                    return new SolLointain(entier, nu, sol);
                });
            }
        }
        for (Block b : BuiltInRegistries.BLOCK) {
            ResourceLocation id = BuiltInRegistries.BLOCK.getKey(b);
            if (!id.getNamespace().equals(MOD) || !id.getPath().startsWith(COUCHE) || SOLS.contains(id.getPath().substring(COUCHE.length()))) continue;
            for (BlockState s : b.getStateDefinition().getPossibleStates()) c.put(s, ROUTE);
        }
        codes = c;
        HeralizNoyau.LOG.info("Sol lointain : {} matières, {} états", matieres.size(), c.size());
    }

    /** Une face du dessus de ce sol : son image et sa teinte. */
    private static BakedQuad dessus(BakedModel m, BlockState s, RandomSource r) {
        for (Direction d : new Direction[] {null, Direction.UP}) {
            for (BakedQuad q : m.getQuads(s, d, r, ModelData.EMPTY, null)) if (q.getDirection() == Direction.UP) return q;
        }
        return null;
    }

    /** Le morceau que ce fil construit. */
    private static final class Chantier {
        final Pentes pentes = new Pentes();
        final long[] vus = new long[64];
        final float[][] points = new float[5][12];
        final int[] sens = new int[5];
        final boolean[] routes = new boolean[256];
        final BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        long cle;
        int debut = Integer.MIN_VALUE, niveau;

        /** Premier bloc de sol d'une construction ? Chaque bloc n'est demandé qu'une fois par construction. */
        void suivre(BlockAndTintGetter monde, BlockPos pos) {
            long c = SectionPos.asLong(pos);
            int i = (pos.getY() & 15) << 8 | (pos.getZ() & 15) << 4 | pos.getX() & 15, t = Morceaux.tickActuel();
            if (c != cle || (vus[i >> 6] >>> i & 1) != 0 || t - debut > VIEUX || t < debut) {
                cle = c;
                debut = t;
                Arrays.fill(vus, 0);
                niveau = Morceaux.niveau(pos, pos, Famille.SOL, false);
                if (niveau == Morceaux.LOIN) lire(monde, pos);
            }
            vus[i >> 6] |= 1L << i;
        }

        /** Le sol de chaque colonne du morceau : la plus haute couche naturelle, si rien n'est posé dessus. */
        private void lire(BlockAndTintGetter monde, BlockPos pos) {
            Reference2IntMap<BlockState> c = codes;
            int x0 = pos.getX() & ~15, y0 = pos.getY() & ~15, z0 = pos.getZ() & ~15;
            boolean route = false;
            for (int k = 0; k < 256; k++) {
                pentes.haut[k] = 0;
                routes[k] = false;
                BlockState dessus = monde.getBlockState(p.set(x0 + (k & 15), y0 + 16, z0 + (k >> 4)));
                for (int y = 15; y >= 0; y--) {
                    BlockState s = monde.getBlockState(p.setY(y0 + y));
                    int v = s.isAir() ? 0 : c.getInt(s);
                    if (v == ROUTE) {
                        route = routes[k] = true;
                        break;
                    }
                    if (v != 0) {
                        if (!dessus.canOcclude()) {
                            pentes.haut[k] = (short) ((y << 3) + (v & 15));
                            pentes.matiere[k] = v >> 4;
                        }
                        break;
                    }
                    dessus = s;
                }
            }
            if (route) {
                for (int k = 0; k < 256; k++) if (routes[k]) border(k & 15, k >> 4);
            }
            pentes.calculer(4, PLAN);
        }

        /** Le terrain autour de cette colonne de route garde ses marches. */
        private void border(int x, int z) {
            for (int b = Math.max(0, z - 1); b <= Math.min(15, z + 1); b++) {
                for (int a = Math.max(0, x - 1); a <= Math.min(15, x + 1); a++) pentes.haut[b << 4 | a] = 0;
            }
        }
    }

    @Override
    public ModelData getModelData(BlockAndTintGetter monde, BlockPos pos, BlockState s, ModelData d) {
        Chantier c = CHANTIER.get();
        c.suivre(monde, pos);
        if (c.niveau == Morceaux.LOIN) {
            int x = pos.getX() & 15, z = pos.getZ() & 15;
            if (c.pentes.carre(x, z) != 0 && c.pentes.haut[z << 4 | x] - 1 >> 3 == (pos.getY() & 15)) {
                return c.pentes.premier(x, z) ? ModelData.builder().with(FACES, faces(c, s, pos)).build() : COUVERTE;
            }
        }
        return originalModel.getModelData(monde, pos, s, d);
    }

    /** La pente de ce carré et ses jupes, avec l'image et la teinte de sa première colonne. */
    private List<BakedQuad> faces(Chantier c, BlockState s, BlockPos pos) {
        RandomSource r = RandomSource.create(s.getSeed(pos));
        BakedQuad q = dessus(nu, sol, r);
        if (q == null) q = dessus(nu, sol, RandomSource.create(42));
        int x = pos.getX() & 15, z = pos.getZ() & 15, y = pos.getY() & 15, n = c.pentes.faces(x, z, c.points, c.sens), cote = c.pentes.carre(x, z);
        BakedQuad[] l = new BakedQuad[n];
        for (int i = 0; i < n; i++) l[i] = face(c.points[i], c.sens[i], y, cote, q, i == 0 ? r.nextInt(4) : 0);
        return List.of(l);
    }

    private static BakedQuad face(float[] p, int sens, int y, int cote, BakedQuad modele, int tour) {
        TextureAtlasSprite image = modele.getSprite();
        // un rien en retrait du bord de l'image : pas de trait de l'image voisine, vu de loin
        float u0 = image.getU(0.25), u1 = image.getU(15.75), v0 = image.getV(0.25), v1 = image.getV(sens == 1 ? 15.75 : Math.min(15.75, Math.max(1, 16 * (p[1] - p[4]) / cote)));
        // normale : produit des deux diagonales
        float ax = p[6] - p[0], ay = p[7] - p[1], az = p[8] - p[2], bx = p[9] - p[3], by = p[10] - p[4], bz = p[11] - p[5];
        float nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx, l = (float) Math.sqrt(nx * nx + ny * ny + nz * nz);
        int normale = l < 1e-6f ? 0 : ModeleFige.normale(nx / l, ny / l, nz / l);
        int[] v = new int[32];
        for (int k = 0; k < 4; k++) {
            int o = k * 8, t = k + tour & 3;
            v[o] = Float.floatToRawIntBits(p[k * 3]);
            v[o + 1] = Float.floatToRawIntBits(p[k * 3 + 1] - y);
            v[o + 2] = Float.floatToRawIntBits(p[k * 3 + 2]);
            v[o + 3] = -1;
            v[o + 4] = Float.floatToRawIntBits(t < 2 ? u0 : u1);
            v[o + 5] = Float.floatToRawIntBits(t == 1 || t == 2 ? v1 : v0);
            v[o + 7] = normale;
        }
        // sans ombre selon le côté, comme les couches : une pente a la même clarté que les marches qu'elle remplace
        return new BakedQuad(v, modele.getTintIndex(), Direction.from3DDataValue(sens), image, modele.isShade(), false);
    }

    @Override
    public List<BakedQuad> getQuads(BlockState s, Direction cote, RandomSource r, ModelData d, RenderType passe) {
        List<BakedQuad> l = d.get(FACES);
        // du côté du dessus : la lumière se lit au-dessus du bloc, comme pour la vraie forme
        return l == null ? originalModel.getQuads(s, cote, r, d, passe) : cote == Direction.UP ? l : List.of();
    }

    @Override
    public ChunkRenderTypeSet getRenderTypes(BlockState s, RandomSource r, ModelData d) {
        List<BakedQuad> l = d.get(FACES);
        return l == null ? originalModel.getRenderTypes(s, r, d) : l.isEmpty() ? ChunkRenderTypeSet.none() : PLEIN;
    }
}
