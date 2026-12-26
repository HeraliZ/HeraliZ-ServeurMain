package fr.heraliz.capture.client.mixin;

import com.mojang.blaze3d.platform.GlStateManager;
import fr.heraliz.capture.client.Envois;
import fr.heraliz.capture.client.SansPeinture;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Compte les envois à la carte graphique ({@link Envois}), ou les arrête ({@link SansPeinture}). */
@Mixin(value = GlStateManager.class, remap = false)
public abstract class EnvoiMixin {
    @Inject(method = "_drawElements", at = @At("HEAD"), cancellable = true)
    private static void heraliz$envoi(int mode, int sommets, int type, long place, CallbackInfo ci) {
        Envois.compter(sommets);
        if (SansPeinture.actif()) ci.cancel();
    }

    @Inject(method = "_clear", at = @At("HEAD"), cancellable = true)
    private static void heraliz$effacer(int quoi, boolean erreurs, CallbackInfo ci) {
        if (SansPeinture.actif()) ci.cancel();
    }
}
