package fr.heralisz.utils.mixin;

import com.mojang.blaze3d.platform.NativeImage;
import net.minecraft.client.renderer.LightTexture;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** La carte de lumière de l'image en cours (16 niveaux de bloc x 16 niveaux de ciel) : la rame du train la lit une fois par véhicule, au lieu d'une fois par sommet. */
@Mixin(LightTexture.class)
public interface CarteLumiereAccessor {
    @Accessor("lightPixels")
    NativeImage heraliz$points();
}
