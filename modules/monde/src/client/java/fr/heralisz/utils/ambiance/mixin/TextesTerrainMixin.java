package fr.heralisz.utils.ambiance.mixin;

import fr.heralisz.utils.ambiance.Terrain;
import me.jellysquid.mods.sodium.client.gl.shader.ShaderLoader;
import net.minecraft.resources.ResourceLocation;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Embeddium lit le texte de ses programmes dans son propre jar : pendant qu'il fabrique les nôtres, il reçoit le nôtre ({@link Terrain#texte}). */
@Mixin(value = ShaderLoader.class, remap = false)
public abstract class TextesTerrainMixin {
    @Inject(method = "getShaderSource", at = @At("HEAD"), cancellable = true, remap = false)
    private static void heraliz$notreTexte(ResourceLocation nom, CallbackInfoReturnable<String> cir) {
        String t = Terrain.texte(nom.getPath());
        if (t != null) cir.setReturnValue(t);
    }
}
