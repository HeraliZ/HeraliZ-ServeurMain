package fr.heraliz.noyau.client.mixin;

import net.minecraft.client.gui.screens.inventory.tooltip.ClientTextTooltip;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/**
 * Texte des infobulles sans ombre portée (23/12) : elles sont maintenant dans notre police ({@code InfobulleVerre.police}),
 * sur un fond presque noir ; l'ombre d'un pixel de Minecraft y faisait un double flou.
 */
@Mixin(ClientTextTooltip.class)
public abstract class InfobulleTexteMixin {
    @ModifyArg(method = "renderText", index = 4, require = 0, at = @At(value = "INVOKE",
            target = "Lnet/minecraft/client/gui/Font;drawInBatch(Lnet/minecraft/util/FormattedCharSequence;FFIZLorg/joml/Matrix4f;Lnet/minecraft/client/renderer/MultiBufferSource;Lnet/minecraft/client/gui/Font$DisplayMode;II)I"))
    private boolean heraliz$sansOmbre(boolean ombre) {
        return false;
    }
}
