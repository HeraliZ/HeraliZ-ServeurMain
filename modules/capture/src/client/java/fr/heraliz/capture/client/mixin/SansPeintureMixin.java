package fr.heraliz.capture.client.mixin;

import fr.heraliz.capture.client.SansPeinture;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Le terrain d'Embeddium n'est plus peint ({@link SansPeinture}). */
@Pseudo
@Mixin(targets = "me.jellysquid.mods.sodium.client.gl.device.GLRenderDevice$ImmediateDrawCommandList", remap = false)
public abstract class SansPeintureMixin {
    @Inject(method = "multiDrawElementsBaseVertex", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private void heraliz$rien(CallbackInfo ci) {
        if (SansPeinture.actif()) ci.cancel();
    }
}
