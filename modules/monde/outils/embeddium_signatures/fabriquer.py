"""Écrit libs/embeddium-0.3.31-signatures.jar : les noms et les signatures d'Embeddium 0.3.31 dont nos mixins ont besoin pour être compilés (module monde, « Terrain »).

    python modules/monde/outils/embeddium_signatures/fabriquer.py <chemin de compilation : Minecraft et Forge en noms officiels, joml>

Aucun code d'Embeddium ici : seulement les noms des classes, champs et méthodes visés, écrits à la main, avec des corps vides. Ce jar sert à compiler, il n'est jamais
livré : chez les joueurs, c'est le vrai Embeddium (LGPL-3.0, embeddedt et ses contributeurs) qui répond. À refaire si le pack change de version d'Embeddium."""
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

R = "me.jellysquid.mods.sodium.client."
MC = "import net.minecraft.core.*; import net.minecraft.world.level.block.state.*; import net.minecraft.world.phys.*; import net.minecraft.resources.*; import net.minecraft.client.renderer.texture.*;"
C = {
    "gl.device.CommandList": "public interface CommandList {}",
    "gl.GlObject": "public class GlObject { public final int handle() { return 0; } }",
    "gl.shader.GlProgram": "public class GlProgram<T> extends GlObject { public T getInterface() { return null; } public void delete() {} }",
    "gl.shader.ShaderLoader": "public class ShaderLoader { public static String getShaderSource(ResourceLocation name) { return null; } }",
    "render.chunk.shader.ChunkShaderInterface": "public class ChunkShaderInterface {}",
    "render.chunk.shader.ChunkShaderOptions": "public final class ChunkShaderOptions { public TerrainRenderPass pass() { return null; } }",
    "render.chunk.terrain.TerrainRenderPass": "public class TerrainRenderPass {}",
    "render.chunk.terrain.DefaultTerrainRenderPasses": "public class DefaultTerrainRenderPasses { public static final TerrainRenderPass SOLID = null, CUTOUT = null, TRANSLUCENT = null; }",
    "render.chunk.terrain.material.parameters.AlphaCutoffParameter": "public enum AlphaCutoffParameter { ZERO, ONE_TENTH, HALF, ONE }",
    "render.chunk.terrain.material.Material": "public class Material { public final TerrainRenderPass pass; public final int packed; public final AlphaCutoffParameter alphaCutoff; public final boolean mipped; "
        "public Material(TerrainRenderPass p, AlphaCutoffParameter a, boolean m) { pass = p; packed = 0; alphaCutoff = a; mipped = m; } public int bits() { return packed; } }",
    "render.chunk.terrain.material.DefaultMaterials": "public class DefaultMaterials { public static final Material SOLID = null, CUTOUT = null, CUTOUT_MIPPED = null, TRANSLUCENT = null; }",
    "render.chunk.ShaderChunkRenderer": "public abstract class ShaderChunkRenderer { private final java.util.Map<ChunkShaderOptions, GlProgram<ChunkShaderInterface>> programs = null; "
        "protected GlProgram<ChunkShaderInterface> activeProgram; protected GlProgram<ChunkShaderInterface> compileProgram(ChunkShaderOptions options) { return null; } "
        "protected void begin(TerrainRenderPass pass) {} public void delete(CommandList commandList) {} }",
    "render.chunk.vertex.format.ChunkVertexEncoder": "public interface ChunkVertexEncoder { public static class Vertex { public float x, y, z, u, v; public int color, light; } }",
    "render.chunk.vertex.builder.ChunkMeshBufferBuilder": "public class ChunkMeshBufferBuilder { public void push(ChunkVertexEncoder.Vertex[] vertices, Material material) {} }",
    "render.chunk.compile.buffers.ChunkModelBuilder": "public interface ChunkModelBuilder { ChunkMeshBufferBuilder getVertexBuffer(ModelQuadFacing facing); }",
    "render.chunk.compile.pipeline.BlockRenderContext": "public class BlockRenderContext { public BlockState state() { return null; } public BlockPos pos() { return null; } public net.minecraft.client.resources.model.BakedModel model() { return null; } public org.joml.Vector3fc origin() { return null; } }",
    "render.chunk.compile.pipeline.BlockRenderer": "public class BlockRenderer { public void renderModel(BlockRenderContext ctx, ChunkBuildBuffers buffers) {} private void writeGeometry(BlockRenderContext ctx, ChunkModelBuilder builder, Vec3 offset, Material material, BakedQuadView quad, "
        "int[] colors, QuadLightData light) { new ChunkMeshBufferBuilder().push(null, material); } }",
    "world.WorldSlice": "public class WorldSlice {}",
    "render.chunk.compile.ChunkBuildBuffers": "public class ChunkBuildBuffers { public ChunkModelBuilder get(Material material) { return null; } }",
    "render.chunk.compile.pipeline.FluidRenderer": "public class FluidRenderer { public void render(WorldSlice world, net.minecraft.world.level.material.FluidState fluidState, BlockPos blockPos, BlockPos offset, "
        "ChunkBuildBuffers buffers) {} private void writeQuad(ChunkModelBuilder builder, Material material, BlockPos offset, ModelQuadView quad, ModelQuadFacing facing, boolean flip) { "
        "new ChunkMeshBufferBuilder().push(null, material); } }",
    "model.light.data.QuadLightData": "public class QuadLightData { public final int[] lm = null; public final float[] br = null; }",
    "model.quad.properties.ModelQuadFacing": "public enum ModelQuadFacing { POS_X, POS_Y, POS_Z, NEG_X, NEG_Y, NEG_Z, UNASSIGNED }",
    "model.quad.ModelQuadView": "public interface ModelQuadView { float getX(int i); float getY(int i); float getZ(int i); float getTexU(int i); float getTexV(int i); int getLight(int i); TextureAtlasSprite getSprite(); Direction getLightFace(); "
        "int getComputedFaceNormal(); int getModFaceNormal(); boolean hasColor(); }",
    "util.task.CancellationToken": "public interface CancellationToken {}",
    "render.viewport.Viewport": "public final class Viewport {}",
    "render.chunk.RenderSection": "public class RenderSection { public int getChunkX() { return 0; } public int getChunkY() { return 0; } public int getChunkZ() { return 0; } public int getFlags() { return 0; } }",
    "render.chunk.data.BuiltSectionInfo": "public class BuiltSectionInfo {}",
    "render.chunk.compile.ChunkBuildContext": "public class ChunkBuildContext {}",
    "render.chunk.compile.ChunkBuildOutput": "public class ChunkBuildOutput { public final BuiltSectionInfo info = null; }",
    "render.chunk.compile.tasks.ChunkBuilderMeshingTask": "public class ChunkBuilderMeshingTask { public ChunkBuildOutput execute(ChunkBuildContext c, CancellationToken t) { return null; } }",
    "render.chunk.RenderSectionManager": "public class RenderSectionManager { public RenderSectionManager(net.minecraft.client.multiplayer.ClientLevel world, int renderDistance, CommandList commandList) {} "
        "private void updateSectionInfo(RenderSection render, BuiltSectionInfo info) {} public void updateChunks(boolean updateImmediately) {} public void uploadChunks() {} }",
    "render.chunk.lists.VisibleChunkCollector": "public class VisibleChunkCollector { public VisibleChunkCollector(int frame) {} public void visit(RenderSection section, boolean visible) { section.getFlags(); } }",
    "render.SodiumWorldRenderer": "public class SodiumWorldRenderer { public void scheduleTerrainUpdate() {} public void setupTerrain(net.minecraft.client.Camera camera, Viewport viewport, int frame, "
        "boolean spectator, boolean updateChunksImmediately) {} }",
    "model.quad.BakedQuadView": "public interface BakedQuadView extends ModelQuadView { ModelQuadFacing getNormalFace(); boolean hasShade(); }",
}


# hors du paquet de Sodium
AUTRES = {
    "org.embeddedt.embeddium.model.UnwrappableBakedModel": "public interface UnwrappableBakedModel { net.minecraft.client.resources.model.BakedModel embeddium$getInnerModel(net.minecraft.util.RandomSource rand); "
        "static net.minecraft.client.resources.model.BakedModel unwrapIfPossible(net.minecraft.client.resources.model.BakedModel model, net.minecraft.util.RandomSource rand) { return model; } }",
}


def main(cp):
    sortie = Path(__file__).resolve().parents[4] / "libs/embeddium-0.3.31-signatures.jar"
    tous = " ".join("import %s%s;" % (R, k) for k in C)
    with tempfile.TemporaryDirectory() as d:
        fichiers = []
        for k, t in C.items():
            f = Path(d, "src", *(R + k).split(".")).with_suffix(".java")
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text("package %s; %s %s\n%s\n" % ((R + k).rsplit(".", 1)[0], MC, tous, t), encoding="utf8")
            fichiers.append(str(f))
        for k, t in AUTRES.items():
            f = Path(d, "src", *k.split(".")).with_suffix(".java")
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text("package %s; %s\n" % (k.rsplit(".", 1)[0], t), encoding="utf8")
            fichiers.append(str(f))
        subprocess.run(["javac", "-proc:none", "-nowarn", "--release", "17", "-d", d + "/cls", "-cp", cp, *fichiers], check=True)
        with zipfile.ZipFile(sortie, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr(zipfile.ZipInfo("LISEZMOI.txt", (2026, 12, 26, 0, 0, 0)), "Noms et signatures d'Embeddium 0.3.31 (LGPL-3.0, embeddedt et ses contributeurs), corps vides, pour la compilation seulement.\n"
                       "Écrit par modules/monde/outils/embeddium_signatures/fabriquer.py. Jamais livré.\n")
            for c in sorted(Path(d, "cls").rglob("*.class")):
                z.writestr(zipfile.ZipInfo(c.relative_to(Path(d, "cls")).as_posix(), (2026, 12, 26, 0, 0, 0)), c.read_bytes())
    print("écrit", sortie, os.path.getsize(sortie), "octets")


if __name__ == "__main__":
    main(sys.argv[1])
