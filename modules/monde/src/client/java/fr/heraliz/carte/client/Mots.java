package fr.heraliz.carte.client;

import fr.heraliz.carte.HeralizCarte;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.util.FormattedCharSequence;

import java.util.HashMap;
import java.util.Map;

/**
 * Textes de la carte dans la police de Minecraft (24/12), lue dans le jeu du joueur (assets/heraliz_carte/font/minecraft.json) : avec l'ombre d'un pixel dans
 * les panneaux, avec un contour tout autour sur le terrain. Textes mis en forme gardés : rien n'est refait à chaque image.
 */
final class Mots {
    private Mots() {
    }

    private static final int GARDES_MAX = 800;
    private static final Style POLICE = Style.EMPTY.withFont(HeralizCarte.id("minecraft"));
    private static final Map<String, FormattedCharSequence> GARDES = new HashMap<>();

    static FormattedCharSequence suite(String s) {
        FormattedCharSequence f = GARDES.get(s);
        if (f != null) return f;
        if (GARDES.size() >= GARDES_MAX) GARDES.clear();
        // espaces insécables des nombres : absentes de cette police
        f = Component.literal(s.replace('\u202F', ' ').replace('\u00A0', ' ')).withStyle(POLICE).getVisualOrderText();
        GARDES.put(s, f);
        return f;
    }

    /** Largeur visible (sans l'espace d'un pixel après la dernière lettre). */
    static int largeur(Font f, String s) {
        return s.isEmpty() ? 0 : f.width(suite(s)) - 1;
    }

    /** Coupé à max pixels, avec deux points au bout. */
    static String couper(Font f, String s, int max) {
        if (largeur(f, s) <= max) return s;
        int n = s.length();
        while (n > 1 && largeur(f, s.substring(0, n).stripTrailing() + "..") > max) n--;
        return s.substring(0, n).stripTrailing() + "..";
    }

    static void ombre(GuiGraphics g, Font f, String s, int x, int y, int argb) {
        g.drawString(f, suite(s), x, y, argb, true);
    }

    /** Contour d'un pixel tout autour : lisible sur la neige, le sable et la forêt. */
    static void contour(GuiGraphics g, Font f, String s, int x, int y, int argb, int bord) {
        f.drawInBatch8xOutline(suite(s), x, y, argb, bord, g.pose().last().pose(), g.bufferSource(), LightTexture.FULL_BRIGHT);
    }

    static void vider() {
        GARDES.clear();
    }
}
