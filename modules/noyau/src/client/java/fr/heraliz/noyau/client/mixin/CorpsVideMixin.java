package fr.heraliz.noyau.client.mixin;

import fr.heraliz.noyau.client.EnvoisGroupes;
import net.minecraft.client.model.EntityModel;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.LivingEntityRenderer;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Voir {@link EnvoisGroupes#vide} et {@link EnvoisGroupes#corps}. Facultatif. */
@Mixin(LivingEntityRenderer.class)
public abstract class CorpsVideMixin {
    @Shadow
    protected EntityModel<?> model;

    @Inject(method = "getRenderType", at = @At("HEAD"), cancellable = true, require = 0)
    private void heraliz$rien(LivingEntity entite, boolean visible, boolean transparent, boolean lueur, CallbackInfoReturnable<RenderType> cir) {
        if (model instanceof PlayerModel<?> m && EnvoisGroupes.vide(m)) cir.setReturnValue(null);
    }

    @Inject(method = "getRenderType", at = @At("RETURN"), require = 0)
    private void heraliz$corps(LivingEntity entite, boolean visible, boolean transparent, boolean lueur, CallbackInfoReturnable<RenderType> cir) {
        if (model instanceof HumanoidModel<?>) EnvoisGroupes.corps(cir.getReturnValue());
    }
}
