package fr.heraliz.noyau.client.mixin;

import fr.heraliz.noyau.client.kit.CompteObjet;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Nombre d'objets des cases dans notre police ({@link CompteObjet}, 23/12). Un autre mod qui le change déjà garde la main. */
@Mixin(GuiGraphics.class)
public abstract class CompteObjetMixin {
    @Redirect(method = "renderItemDecorations(Lnet/minecraft/client/gui/Font;Lnet/minecraft/world/item/ItemStack;IILjava/lang/String;)V",
            require = 0, at = @At(value = "INVOKE",
            target = "Lnet/minecraft/client/gui/GuiGraphics;drawString(Lnet/minecraft/client/gui/Font;Ljava/lang/String;IIIZ)I"))
    private int heraliz$compte(GuiGraphics g, Font font, String s, int x, int y, int rgb, boolean ombre) {
        return CompteObjet.ecrire(g, font, s, x + font.width(s), y, rgb);
    }
}
