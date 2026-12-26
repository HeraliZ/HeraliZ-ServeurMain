package fr.heralisz.utils.ambiance.mixin;

import fr.heralisz.utils.ambiance.Caches;
import me.jellysquid.mods.sodium.client.render.SodiumWorldRenderer;
import me.jellysquid.mods.sodium.client.render.viewport.Viewport;
import net.minecraft.client.Camera;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Avant le tri des morceaux de carte de l'image : ce qui est caché a-t-il changé ? ({@link Caches#image}) */
@Mixin(value = SodiumWorldRenderer.class, remap = false)
public abstract class ImageCachesMixin {
    @Shadow
    public abstract void scheduleTerrainUpdate();

    @Inject(method = "setupTerrain", at = @At("HEAD"), remap = false)
    private void heraliz$image(Camera camera, Viewport vue, int image, boolean spectateur, boolean toutDeSuite, CallbackInfo ci) {
        if (Caches.image(camera, spectateur || toutDeSuite)) this.scheduleTerrainUpdate();
    }
}
