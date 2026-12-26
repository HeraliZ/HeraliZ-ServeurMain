package fr.heraliz.noyau.client.mixin;

import fr.heraliz.noyau.client.EnvoisGroupes;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderDispatcher;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

/** Ombres au sol de toutes les entités en un seul envoi ({@link EnvoisGroupes}). */
@Mixin(EntityRenderDispatcher.class)
public abstract class OmbresGroupeesMixin {
    @ModifyVariable(method = "renderShadow", at = @At("HEAD"), argsOnly = true, require = 0)
    private static MultiBufferSource heraliz$grouper(MultiBufferSource s) {
        return EnvoisGroupes.pourUneOmbre(s);
    }
}
