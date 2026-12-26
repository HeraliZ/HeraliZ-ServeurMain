package fr.heraliz.crac.client.ui;

import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.crac.client.kit.Onglets;
import fr.heraliz.crac.client.kit.SonsUi;
import fr.heraliz.crac.client.kit.Textes;
import fr.heraliz.crac.client.kit.Ui;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.Palette;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import org.joml.Matrix4f;

/**
 * La fenêtre de l'armoire de la base, la même pour ses trois onglets (23/12, charte des interfaces) : même taille, même place,
 * même en-tête, mêmes onglets, qu'il s'agisse de l'écran du stock ({@link ClaimUpkeepScreen}, un conteneur) ou de la liste des
 * accès et de l'état de la base ({@link EcranAccesBase}). Avant : deux tailles, deux titres, deux styles, et la fenêtre sautait
 * à chaque onglet. Le trait sous l'onglet glisse de l'un à l'autre, même d'un écran à l'autre (temps réel).
 */
final class CadreArmoire {
    private CadreArmoire() {
    }

    /** Taille du panneau, marge intérieure, haut du contenu (sous les onglets), depuis le coin du panneau. */
    static final int L = 220, H = 240, MARGE = 12, CONTENU = 47;
    static final int ENTRETIEN = 0, ACCES = 1, BASE = 2;

    private static final int TITRE_Y = 9, CROIX_Y = 8, LIGNE_1 = 28, ONGLETS_Y = 29, ONGLETS_H = 16, LIGNE_2 = 45;
    private static final float ONGLET_CY = 36.5F;

    /** Gardés d'un écran à l'autre : le trait sous l'onglet continue son chemin. */
    private static final Onglets ONGLETS = new Onglets();
    private static String titre = "";
    /** Souris au moment du dernier changement d'onglet (repère de l'écran, -1 : aucun). */
    private static double sourisX = -1, sourisY;
    private static long sourisA;

    static int x(int largeur) {
        return (largeur - L) / 2;
    }

    static int y(int hauteur) {
        return (hauteur - H) / 2;
    }

    /** À l'ouverture d'un des trois onglets : textes dans la langue du joueur. */
    static void ouvrir() {
        Textes.oublier();
        titre = Component.translatable("crac.acces.titre").getString();
        ONGLETS.noms(Component.translatable("crac.acces.onglet.entretien").getString(), Component.translatable("crac.acces.onglet.acces").getString(),
            Component.translatable("crac.acces.onglet.base").getString());
    }

    /** Panneau de verre, titre, croix et onglets ; {@code (x, y)} : coin du panneau. */
    static void dessiner(GuiGraphics g, Font font, int x, int y, int actif, double mx, double my) {
        Ui.glass(g, x, y, L, H, 214);
        Ui.titre(g, font, titre, x + MARGE, y + TITRE_Y);
        Ui.croix(g, font, x + L - 8 - Ui.CROIX, y + CROIX_Y, surCroix(x, y, mx, my));
        VertexConsumer vc = Formes.tampon(g);
        Matrix4f m = g.pose().last().pose();
        Formes.rect(vc, m, x + MARGE, y + LIGNE_1, x + L - MARGE, y + LIGNE_1 + Formes.pixel(), Palette.argb(0xFFFFFF, 26));
        ONGLETS.dessiner(g, x + MARGE, y + ONGLET_CY, y + LIGNE_2, x + L - MARGE, actif, onglet(x, y, mx, my));
    }

    /** Onglet sous la souris, -1 sinon. */
    static int onglet(int x, int y, double mx, double my) {
        double ry = my - y;
        return ry >= ONGLETS_Y && ry < ONGLETS_Y + ONGLETS_H ? ONGLETS.sous(mx - x - MARGE) : -1;
    }

    static boolean surCroix(int x, int y, double mx, double my) {
        return Ui.surCroix(mx, my, x + L - 8 - Ui.CROIX, y + CROIX_Y);
    }

    /** Onglet cliqué : son, et la place de la souris gardée pour l'écran suivant. */
    static void clic() {
        SonsUi.clic(0.6F);
        Minecraft mc = Minecraft.getInstance();
        sourisX = mc.mouseHandler.xpos();
        sourisY = mc.mouseHandler.ypos();
        sourisA = Util.getMillis();
    }

    /**
     * L'onglet suivant vient de s'ouvrir : le serveur a fermé le stock entre les deux, et Minecraft a remis la souris au milieu
     * de l'écran. Elle revient où le joueur a cliqué.
     */
    static void rendreSouris() {
        if (sourisX >= 0 && Util.getMillis() - sourisA < 3000L) {
            InputConstants.grabOrReleaseMouse(Minecraft.getInstance().getWindow().getWindow(), InputConstants.CURSOR_NORMAL, sourisX, sourisY);
        }
        sourisX = -1;
    }
}
