package fr.heralisz.utils.ambiance.mixin;

import fr.heralisz.utils.ambiance.EauTerrain;
import me.jellysquid.mods.sodium.client.model.quad.ModelQuadView;
import me.jellysquid.mods.sodium.client.model.quad.properties.ModelQuadFacing;
import me.jellysquid.mods.sodium.client.render.chunk.compile.ChunkBuildBuffers;
import me.jellysquid.mods.sodium.client.render.chunk.compile.buffers.ChunkModelBuilder;
import me.jellysquid.mods.sodium.client.render.chunk.compile.pipeline.FluidRenderer;
import me.jellysquid.mods.sodium.client.render.chunk.terrain.material.Material;
import me.jellysquid.mods.sodium.client.render.chunk.vertex.builder.ChunkMeshBufferBuilder;
import me.jellysquid.mods.sodium.client.render.chunk.vertex.format.ChunkVertexEncoder;
import me.jellysquid.mods.sodium.client.world.WorldSlice;
import net.minecraft.core.BlockPos;
import net.minecraft.tags.FluidTags;
import net.minecraft.world.level.material.FluidState;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Le dessus de l'eau reçoit sa profondeur ({@link EauTerrain}) au moment où Embeddium l'écrit : une fois, à la construction du morceau de carte. */
@Mixin(value = FluidRenderer.class, remap = false)
public abstract class EauTerrainMixin {
    @Unique
    private final EauTerrain.Profondeurs heraliz$fonds = new EauTerrain.Profondeurs();
    @Unique
    private BlockPos heraliz$place;
    @Unique
    private boolean heraliz$eau;

    @Inject(method = "render", at = @At("HEAD"), remap = false)
    private void heraliz$retenir(WorldSlice monde, FluidState fluide, BlockPos place, BlockPos decalage, ChunkBuildBuffers tampons, CallbackInfo ci) {
        this.heraliz$place = place;
        this.heraliz$eau = fluide.is(FluidTags.WATER);
    }

    @Redirect(method = "writeQuad", remap = false, at = @At(value = "INVOKE", remap = false,
            target = "Lme/jellysquid/mods/sodium/client/render/chunk/vertex/builder/ChunkMeshBufferBuilder;push([Lme/jellysquid/mods/sodium/client/render/chunk/vertex/format/ChunkVertexEncoder$Vertex;Lme/jellysquid/mods/sodium/client/render/chunk/terrain/material/Material;)V"))
    private void heraliz$marquer(ChunkMeshBufferBuilder tampon, ChunkVertexEncoder.Vertex[] sommets, Material m, ChunkModelBuilder b, Material matiere, BlockPos decalage,
                                 ModelQuadView quad, ModelQuadFacing cote, boolean retourne) {
        boolean dessus = this.heraliz$eau && !retourne && (cote == ModelQuadFacing.POS_Y || cote == ModelQuadFacing.UNASSIGNED);
        tampon.push(sommets, dessus ? EauTerrain.marquer(m, sommets, this.heraliz$place, this.heraliz$fonds) : m);
    }
}
