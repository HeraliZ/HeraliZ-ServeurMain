package fr.heraliz.capture.client.mixin;

import com.mojang.blaze3d.Blaze3D;
import fr.heraliz.capture.client.Comparer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** L'horloge des animations (GeckoLib...) s'arrête pendant une comparaison d'images ({@link Comparer}). */
@Mixin(Blaze3D.class)
public abstract class TempsMixin {
    @Inject(method = "getTime", at = @At("HEAD"), cancellable = true)
    private static void heraliz$figer(CallbackInfoReturnable<Double> cir) {
        if (Comparer.instant() >= 0) cir.setReturnValue(Comparer.instant());
    }
}
