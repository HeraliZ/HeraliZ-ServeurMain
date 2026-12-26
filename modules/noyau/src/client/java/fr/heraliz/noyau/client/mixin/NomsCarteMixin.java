package fr.heraliz.noyau.client.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import fr.heraliz.noyau.client.NomsCarte;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Noms des autres joueurs sur la carte de loot ({@link NomsCarte}) : au dessin même, par où passe aussi EntityCulling. */
@Mixin(EntityRenderer.class)
public abstract class NomsCarteMixin {
    @Inject(method = "renderNameTag", at = @At("HEAD"), cancellable = true)
    private void heraliz$cacher(Entity e, Component nom, PoseStack pose, MultiBufferSource tampons, int lumiere, CallbackInfo ci) {
        if (NomsCarte.nomCache(e)) ci.cancel();
    }
}
