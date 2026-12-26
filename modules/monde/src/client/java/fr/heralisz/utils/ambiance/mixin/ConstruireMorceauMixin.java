package fr.heralisz.utils.ambiance.mixin;

import fr.heralisz.utils.ambiance.Caches;
import fr.heralisz.utils.ambiance.MasqueMorceau;
import me.jellysquid.mods.sodium.client.render.chunk.compile.ChunkBuildContext;
import me.jellysquid.mods.sodium.client.render.chunk.compile.ChunkBuildOutput;
import me.jellysquid.mods.sodium.client.render.chunk.compile.tasks.ChunkBuilderMeshingTask;
import me.jellysquid.mods.sodium.client.util.task.CancellationToken;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Construction d'un morceau de carte : ses cubes pleins sont relevés pendant qu'il est dessiné ({@link FacesTerrainMixin}), puis partent avec lui. */
@Mixin(value = ChunkBuilderMeshingTask.class, remap = false)
public abstract class ConstruireMorceauMixin {
    @Inject(method = "execute(Lme/jellysquid/mods/sodium/client/render/chunk/compile/ChunkBuildContext;Lme/jellysquid/mods/sodium/client/util/task/CancellationToken;)Lme/jellysquid/mods/sodium/client/render/chunk/compile/ChunkBuildOutput;",
            at = @At("HEAD"), remap = false)
    private void heraliz$commencer(ChunkBuildContext c, CancellationToken t, CallbackInfoReturnable<ChunkBuildOutput> cir) {
        Caches.commencer();
    }

    @Inject(method = "execute(Lme/jellysquid/mods/sodium/client/render/chunk/compile/ChunkBuildContext;Lme/jellysquid/mods/sodium/client/util/task/CancellationToken;)Lme/jellysquid/mods/sodium/client/render/chunk/compile/ChunkBuildOutput;",
            at = @At("RETURN"), remap = false)
    private void heraliz$finir(ChunkBuildContext c, CancellationToken t, CallbackInfoReturnable<ChunkBuildOutput> cir) {
        ChunkBuildOutput o = cir.getReturnValue();
        if (o != null && (Object) o.info instanceof MasqueMorceau m) m.heraliz$masque(Caches.finir());
    }
}
