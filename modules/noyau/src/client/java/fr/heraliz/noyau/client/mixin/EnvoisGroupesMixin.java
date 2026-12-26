package fr.heraliz.noyau.client.mixin;

import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.noyau.client.EnvoisGroupes;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Ce qui se peint sans profondeur passe après les tenues qui attendaient ({@link EnvoisGroupes}). */
@Mixin(MultiBufferSource.BufferSource.class)
public abstract class EnvoisGroupesMixin {
    @Inject(method = "getBuffer", at = @At("HEAD"), require = 0)
    private void heraliz$avant(RenderType type, CallbackInfoReturnable<VertexConsumer> cir) {
        EnvoisGroupes.avant(this, type);
    }
}
