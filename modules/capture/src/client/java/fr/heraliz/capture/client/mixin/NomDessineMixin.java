package fr.heraliz.capture.client.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import fr.heraliz.capture.client.NomsVus;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Note les noms vraiment écrits au-dessus des têtes ({@link NomsVus}) : juste avant l'écriture, donc après ce que nos mods ont refusé. */
@Mixin(EntityRenderer.class)
public abstract class NomDessineMixin {
    @Inject(method = "renderNameTag", at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/vertex/PoseStack;pushPose()V"))
    private void heraliz$note(Entity e, Component nom, PoseStack pose, MultiBufferSource tampons, int lumiere, CallbackInfo ci) {
        NomsVus.dessine(e, !e.isDiscrete());
    }
}
