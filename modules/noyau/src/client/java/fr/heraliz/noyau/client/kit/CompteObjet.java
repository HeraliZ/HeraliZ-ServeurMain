package fr.heraliz.noyau.client.kit;

import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.util.FormattedCharSequence;

/**
 * Nombre d'objets d'une case, dans notre police (23/12) : DM Sans gras 8 à sa vraie taille, ombre d'un demi-pixel, calé en
 * bas à droite de l'objet comme celui de Minecraft. Partout où le jeu l'écrit : inventaire, coffres, sacs, barre d'objets.
 * Les nombres de 0 à 99 et leur largeur sont gardés : rien n'est créé à chaque image.
 */
public final class CompteObjet {
    private CompteObjet() {
    }

    private static final FormattedCharSequence[] TEXTES = new FormattedCharSequence[100];

    /** Écrit {@code s} ; {@code droite} : bord droit, {@code y} : haut, comme Minecraft. Rend la fin du texte. */
    public static int ecrire(GuiGraphics g, Font font, String s, int droite, int y, int rgb) {
        int n = nombre(s);
        FormattedCharSequence t = n < 0 ? null : TEXTES[n];
        if (t == null) {
            t = Ui.lit(s, PoliceHud.TEXTE_GRAS.id).getVisualOrderText();
            if (n >= 0) TEXTES[n] = t;
        }
        float x = droite - font.width(t) + 0.5f, haut = y + 2f;
        g.drawString(font, t, x + 0.5f, haut + 0.5f, 0xD0000000, false);
        return g.drawString(font, t, x, haut, 0xFF000000 | rgb, false);
    }

    /** Le nombre de 0 à 99 qu'est ce texte, -1 sinon (couleur, lettres, plus long). */
    private static int nombre(String s) {
        int l = s.length();
        if (l == 0 || l > 2) return -1;
        int a = s.charAt(0) - '0', b = l == 2 ? s.charAt(1) - '0' : 0;
        if (a < 0 || a > 9 || b < 0 || b > 9 || l == 2 && a == 0) return -1;
        return l == 2 ? a * 10 + b : a;
    }
}
