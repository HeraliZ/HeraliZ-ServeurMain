package fr.heraliz.noyau.client.leger;

import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.block.model.ItemOverrides;
import net.minecraft.client.renderer.block.model.ItemTransforms;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.client.ChunkRenderTypeSet;
import net.minecraftforge.client.model.IDynamicBakedModel;
import net.minecraftforge.client.model.data.ModelData;
import org.joml.Matrix4f;
import org.joml.Vector3f;

/** Faces toutes prêtes, rangées par passe de dessin et par côté : rien n'est calculé quand la carte se construit. Sans passe : rien à dessiner. */
final class ModeleFige implements IDynamicBakedModel {
    private static final Direction[] COTES = Direction.values();
    private final BakedModel reference;
    private final RenderType[] passes;
    private final ChunkRenderTypeSet ensemble;
    /** Par passe : les six côtés cachables par le bloc voisin, puis les autres faces. */
    private final List<List<BakedQuad>[]> faces;

    @SuppressWarnings("unchecked")
    ModeleFige(BakedModel reference, List<RenderType> passes, List<List<BakedQuad>[]> faces) {
        this.reference = reference;
        this.passes = passes.toArray(new RenderType[0]);
        this.ensemble = this.passes.length == 0 ? ChunkRenderTypeSet.none() : ChunkRenderTypeSet.of(this.passes);
        List<List<BakedQuad>[]> l = new ArrayList<>();
        for (List<BakedQuad>[] f : faces) {
            List<BakedQuad>[] c = new List[7];
            for (int i = 0; i < 7; i++) c[i] = f[i] == null ? List.of() : List.copyOf(f[i]);
            l.add(c);
        }
        this.faces = l;
    }

    /** Rien à dessiner. */
    static ModeleFige vide(BakedModel reference) {
        return new ModeleFige(reference, List.of(), List.of());
    }

    /** Copie d'un modèle, tournée autour du centre de son bloc ({@code tour} null : telle quelle). */
    @SuppressWarnings("unchecked")
    static ModeleFige copie(BakedModel m, BlockState s, Matrix4f tour) {
        RandomSource r = RandomSource.create(42);
        List<RenderType> passes = new ArrayList<>();
        List<List<BakedQuad>[]> faces = new ArrayList<>();
        for (RenderType t : m.getRenderTypes(s, r, ModelData.EMPTY)) {
            List<BakedQuad>[] f = new List[7];
            int n = 0;
            for (int i = 0; i < 7; i++) f[i] = new ArrayList<>();
            for (int i = 0; i < 7; i++) {
                Direction c = i < 6 ? COTES[i] : null;
                int ou = c == null ? 6 : tour == null ? i : Direction.rotate(tour, c).get3DDataValue();
                for (BakedQuad q : m.getQuads(s, c, r, ModelData.EMPTY, t)) {
                    f[ou].add(tour == null ? q : tourner(q, tour));
                    n++;
                }
            }
            if (n == 0) continue;
            passes.add(t);
            faces.add(f);
        }
        return new ModeleFige(m, passes, faces);
    }

    /** Face tournée autour du centre du bloc (tour : rotation autour de l'origine). */
    static BakedQuad tourner(BakedQuad q, Matrix4f tour) {
        int[] v = q.getVertices().clone();
        int pas = v.length / 4;
        Vector3f p = new Vector3f();
        for (int k = 0; k < 4; k++) {
            int o = k * pas;
            p.set(Float.intBitsToFloat(v[o]) - 0.5f, Float.intBitsToFloat(v[o + 1]) - 0.5f, Float.intBitsToFloat(v[o + 2]) - 0.5f);
            tour.transformPosition(p);
            v[o] = Float.floatToRawIntBits(p.x + 0.5f);
            v[o + 1] = Float.floatToRawIntBits(p.y + 0.5f);
            v[o + 2] = Float.floatToRawIntBits(p.z + 0.5f);
            int n = v[o + 7];
            if ((n & 0xFFFFFF) != 0) {
                p.set((byte) n, (byte) (n >> 8), (byte) (n >> 16));
                tour.transformDirection(p);
                v[o + 7] = n & 0xFF000000 | normale(p.x / 127f, p.y / 127f, p.z / 127f);
            }
        }
        return new BakedQuad(v, q.getTintIndex(), Direction.rotate(tour, q.getDirection()), q.getSprite(), q.isShade(), q.hasAmbientOcclusion());
    }

    static int normale(float x, float y, float z) {
        return Math.round(x * 127) & 255 | (Math.round(y * 127) & 255) << 8 | (Math.round(z * 127) & 255) << 16;
    }

    int compte() {
        int n = 0;
        for (List<BakedQuad>[] f : faces) for (List<BakedQuad> l : f) n += l.size();
        return n;
    }

    @Override
    public List<BakedQuad> getQuads(BlockState s, Direction cote, RandomSource r, ModelData d, RenderType passe) {
        int c = cote == null ? 6 : cote.get3DDataValue();
        if (passe != null) {
            for (int i = 0; i < passes.length; i++) if (passes[i] == passe) return faces.get(i)[c];
            return List.of();
        }
        List<BakedQuad> l = new ArrayList<>();
        for (List<BakedQuad>[] f : faces) l.addAll(f[c]);
        return l;
    }

    @Override
    public ChunkRenderTypeSet getRenderTypes(BlockState s, RandomSource r, ModelData d) {
        return ensemble;
    }

    @Override
    public boolean useAmbientOcclusion() {
        return reference.useAmbientOcclusion();
    }

    @Override
    public boolean isGui3d() {
        return true;
    }

    @Override
    public boolean usesBlockLight() {
        return true;
    }

    @Override
    public boolean isCustomRenderer() {
        return false;
    }

    @Override
    public TextureAtlasSprite getParticleIcon() {
        return reference.getParticleIcon(ModelData.EMPTY);
    }

    @Override
    public ItemTransforms getTransforms() {
        return reference.getTransforms();
    }

    @Override
    public ItemOverrides getOverrides() {
        return ItemOverrides.EMPTY;
    }
}
