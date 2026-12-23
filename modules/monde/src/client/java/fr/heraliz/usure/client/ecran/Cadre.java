package fr.heraliz.usure.client.ecran;

import fr.heraliz.usure.client.kit.Ui;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;

/** Pieces communes des ecrans du mod (style des ecrans de clan) : panneau de verre, titre, filets, croix de fermeture. */
final class Cadre {
    private Cadre() {
    }

    static boolean dedans(double mx, double my, int x, int y, int w, int h) {
        return mx >= x && my >= y && mx < x + w && my < y + h;
    }

    /** Fond, panneau de verre, titre commun a nos ecrans, sous-titre, filet sous l'en-tete ({@link #FILET}, 28 sans sous-titre). */
    static void panneau(GuiGraphics g, Font font, int ecranL, int ecranH, int x, int y, int w, int h, String titre, String sousTitre) {
        Ui.fond(g, ecranL, ecranH);
        Ui.glass(g, x, y, w, h, 214);
        Ui.titre(g, font, titre, x + Ui.MARGE, y + 9);
        boolean sous = sousTitre != null && !sousTitre.isEmpty();
        if (sous) {
            g.drawString(font, Ui.lit(Ui.ellipsis(font, sousTitre, Ui.SMALL, w - 2 * Ui.MARGE - 20), Ui.SMALL), x + Ui.MARGE, y + 27,
                    Ui.argb(Ui.MUTED, 255), false);
        }
        int yf = y + (sous ? FILET : 28);
        g.fill(x + Ui.MARGE, yf, x + w - Ui.MARGE, yf + 1, Ui.argb(0xFFFFFF, 26));
    }

    /** Filet sous un en-tete avec sous-titre. */
    static final int FILET = 39;

    /** La souris est-elle sur la croix de ce panneau (coin haut gauche (x, y), largeur w) ? */
    static boolean surCroix(double mx, double my, int x, int y, int w) {
        return Ui.surCroix(mx, my, x + w - 8 - Ui.CROIX, y + 8);
    }

    /** Croix de fermeture commune, en haut a droite du panneau. */
    static void croix(GuiGraphics g, Font font, int x, int y, int w, int mouseX, int mouseY) {
        Ui.croix(g, font, x + w - 8 - Ui.CROIX, y + 8, surCroix(mouseX, mouseY, x, y, w));
    }

    /** Fond d'une ligne de reglage (plus clair au survol). */
    static void ligne(GuiGraphics g, int x, int y, int w, int h, boolean survol) {
        Ui.soft(g, x, y, w, h, Ui.argb(0xFFFFFF, survol ? 20 : 10));
    }
}
