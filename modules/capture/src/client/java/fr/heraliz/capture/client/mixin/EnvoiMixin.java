package fr.heraliz.capture.client.mixin;

import com.mojang.blaze3d.platform.GlStateManager;
import fr.heraliz.capture.client.Envois;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Compte les envois à la carte graphique ({@link Envois}). */
@Mixin(value = GlStateManager.class, remap = false)
public abstract class EnvoiMixin {
    @Inject(method = "_drawElements", at = @At("HEAD"))
    private static void heraliz$envoi(int mode, int sommets, int type, long place, CallbackInfo ci) {
        Envois.compter(sommets);
    }
}
