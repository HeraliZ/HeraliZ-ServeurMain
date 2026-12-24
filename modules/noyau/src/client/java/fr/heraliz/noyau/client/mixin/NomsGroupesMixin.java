package fr.heraliz.noyau.client.mixin;

import fr.heraliz.noyau.client.EnvoisGroupes;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

/** Étiquettes des noms de toute la foule en un envoi par police ({@link EnvoisGroupes}). */
@Mixin(EntityRenderer.class)
public abstract class NomsGroupesMixin {
    @ModifyVariable(method = "renderNameTag", at = @At("HEAD"), argsOnly = true, require = 0)
    private MultiBufferSource heraliz$grouper(MultiBufferSource s) {
        return EnvoisGroupes.pourUnNom(s);
    }
}
