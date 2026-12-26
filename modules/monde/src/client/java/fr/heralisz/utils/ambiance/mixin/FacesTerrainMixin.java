package fr.heralisz.utils.ambiance.mixin;

import fr.heralisz.utils.ambiance.FacesTerrain;
import me.jellysquid.mods.sodium.client.model.light.data.QuadLightData;
import me.jellysquid.mods.sodium.client.model.quad.BakedQuadView;
import me.jellysquid.mods.sodium.client.render.chunk.compile.buffers.ChunkModelBuilder;
import me.jellysquid.mods.sodium.client.render.chunk.compile.pipeline.BlockRenderContext;
import me.jellysquid.mods.sodium.client.render.chunk.compile.pipeline.BlockRenderer;
import me.jellysquid.mods.sodium.client.render.chunk.terrain.material.Material;
import me.jellysquid.mods.sodium.client.render.chunk.vertex.builder.ChunkMeshBufferBuilder;
import me.jellysquid.mods.sodium.client.render.chunk.vertex.format.ChunkVertexEncoder;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Chaque face du terrain reçoit son côté et sa souplesse au vent ({@link FacesTerrain}) au moment où Embeddium l'écrit : une fois, à la construction du morceau de carte. */
@Mixin(value = BlockRenderer.class, remap = false)
public abstract class FacesTerrainMixin {
    @Redirect(method = "writeGeometry", remap = false, at = @At(value = "INVOKE", remap = false,
            target = "Lme/jellysquid/mods/sodium/client/render/chunk/vertex/builder/ChunkMeshBufferBuilder;push([Lme/jellysquid/mods/sodium/client/render/chunk/vertex/format/ChunkVertexEncoder$Vertex;Lme/jellysquid/mods/sodium/client/render/chunk/terrain/material/Material;)V"))
    private void heraliz$marquer(ChunkMeshBufferBuilder tampon, ChunkVertexEncoder.Vertex[] sommets, Material m, BlockRenderContext ctx, ChunkModelBuilder b, Vec3 decalage,
                                 Material matiere, BakedQuadView quad, int[] couleurs, QuadLightData lumiere) {
        tampon.push(sommets, FacesTerrain.marquer(m, ctx.state(), quad, sommets, ctx.origin().y()));
    }
}
