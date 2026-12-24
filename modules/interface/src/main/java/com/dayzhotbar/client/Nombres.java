package com.dayzhotbar.client;

import com.dayzhotbar.DayzHotbar;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;

/**
 * Nombres de la vie, de la nourriture et des quantités : chiffres de Minecraft, lus dans le jeu du joueur (assets/dayzhotbar/font/nombres.json), avec un
 * contour noir d'un pixel tout autour : lisibles sur la neige comme la nuit. Textes gardés, rien de créé à chaque image.
 */
final class Nombres {
    private static final int NOIR = 0xFF000000, GARDES = 1000;
    private static final Style POLICE = Style.EMPTY.withFont(new ResourceLocation(DayzHotbar.MOD_ID, "nombres"));
    private static final FormattedCharSequence[] TEXTES = new FormattedCharSequence[GARDES];

    private Nombres() {
    }

    static FormattedCharSequence texte(int n) {
        if (n < 0 || n >= GARDES) return faire(n);
        FormattedCharSequence t = TEXTES[n];
        return t != null ? t : (TEXTES[n] = faire(n));
    }

    private static FormattedCharSequence faire(int n) {
        return Component.literal(Integer.toString(Math.max(0, n))).withStyle(POLICE).getVisualOrderText();
    }

    static void ecrire(GuiGraphics g, Font font, FormattedCharSequence t, int x, int y, int argb) {
        font.drawInBatch8xOutline(t, x, y, argb, NOIR, g.pose().last().pose(), g.bufferSource(), LightTexture.FULL_BRIGHT);
    }
}
