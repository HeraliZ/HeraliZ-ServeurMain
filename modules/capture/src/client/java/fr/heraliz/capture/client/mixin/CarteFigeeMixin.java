package fr.heraliz.capture.client.mixin;

import fr.heraliz.capture.client.Verifier;
import me.jellysquid.mods.sodium.client.render.chunk.RenderSectionManager;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Étape « verifier » : la carte ne reçoit aucun morceau redessiné entre deux dessins d'une même image, sinon ils ne se comparent pas ({@link Verifier}). */
@Mixin(value = RenderSectionManager.class, remap = false)
public abstract class CarteFigeeMixin {
    @Inject(method = "updateChunks", at = @At("HEAD"), cancellable = true, remap = false)
    private void heraliz$sansDemander(boolean toutDeSuite, CallbackInfo ci) {
        if (Verifier.figee()) ci.cancel();
    }

    @Inject(method = "uploadChunks", at = @At("HEAD"), cancellable = true, remap = false)
    private void heraliz$sansRecevoir(CallbackInfo ci) {
        if (Verifier.figee()) ci.cancel();
    }
}
