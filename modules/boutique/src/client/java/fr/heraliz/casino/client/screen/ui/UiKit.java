package fr.heraliz.casino.client.screen.ui;

import fr.heraliz.casino.HeralizCasino;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;

import java.util.List;

/**
 * Dessin des ecrans d'administration du casino (tablette du directeur) : charte des clans, verre, DM Sans, sans ombre. Les
 * machines ont le leur ({@link Pinceau}, 24/12 : l'ancien atlas d'images et la police pixel ne servent plus a rien).
 */
public final class UiKit {
    private UiKit() {
    }

    public static final int GOLD = 0xFFD36A;

    /** Vrai pendant le rendu de la tablette du directeur : ses boutons ({@link UiButton}) prennent ce style, pas celui des machines. */
    public static boolean clan;

    // ------------------------------------------------------------------ texte du style clan (23/12)
    /**
     * Tailles du style clan : une police par taille. Avant, le texte de 11 etait reduit a 60 ou 70 % : lettres grises et
     * baveuses. L'echelle demandee choisit la taille (1 : 11 ; 0,8 et plus : 9 ; en dessous : 8) ; trop long, le texte prend
     * la taille d'en dessous, puis finit par « ... ».
     */
    private static final float[] TAILLES = {11, 9, 8};
    private static final int[] INTERLIGNES = {12, 10, 9};
    private static final ResourceLocation[] NORMALES = {fr.heraliz.casino.client.screen.kit.Ui.FONT, fr.heraliz.casino.client.screen.kit.Ui.SMALL,
            HeralizCasino.id("ui_petit")},
            GRASSES = {fr.heraliz.casino.client.screen.kit.Ui.BOLD, new ResourceLocation("heralizcrates", "ui_small_bold"),
                    new ResourceLocation("heralizcrates", "ui_compte_bold")};

    /** Taille (rang dans {@link #TAILLES}) voulue pour une echelle. */
    private static int rang(float echelle) {
        return echelle >= 0.95f ? 0 : echelle >= 0.8f ? 1 : 2;
    }

    private static Component habiller(Component c, boolean gras, int rang) {
        ResourceLocation f = (gras ? GRASSES : NORMALES)[rang];
        return c.copy().withStyle(s -> s.withBold(false).withFont(f));
    }

    /** Milieu des capitales sous le point de dessin (DM Sans, decalage 1). */
    private static float milieu(float taille) {
        return taille * 0.49309f - 1f;
    }

    /** Largeur d'un libelle du style clan a cette echelle. */
    public static int largeur(Component c, boolean gras, float echelle) {
        return font().width(habiller(c, gras, rang(echelle)));
    }

    /**
     * Texte du style clan, a sa vraie taille et sur un point entier de l'ecran. {@code milieuY} : milieu des capitales ;
     * align : -1 gauche, 0 centre, 1 droite ; {@code maxW} 0 : pas de limite. Rend la largeur dessinee.
     */
    public static float net(GuiGraphics g, Component c, boolean gras, float x, float milieuY, float maxW, int color, float echelle, int align) {
        int rang = rang(echelle);
        Component t = habiller(c, gras, rang);
        float w = font().width(t);
        while (maxW > 0 && w > maxW && rang < TAILLES.length - 1) {
            t = habiller(c, gras, ++rang);
            w = font().width(t);
        }
        if (maxW > 0 && w > maxW) {
            ResourceLocation f = (gras ? GRASSES : NORMALES)[rang];
            t = fr.heraliz.casino.client.screen.kit.Ui.lit(fr.heraliz.casino.client.screen.kit.Ui.ellipsis(font(), c.getString(), f, (int) maxW), f);
            w = font().width(t);
        }
        poser(g, t.getVisualOrderText(), align < 0 ? x : align == 0 ? x - w / 2 : x - w, milieuY - milieu(TAILLES[rang]), color);
        return w;
    }

    private static void poser(GuiGraphics g, FormattedCharSequence t, float x, float y, int color) {
        double s = Minecraft.getInstance().getWindow().getGuiScale();
        g.pose().pushPose();
        g.pose().translate((float) (Math.round(x * s) / s), (float) (Math.round(y * s) / s), 0);
        g.drawString(font(), t, 0, 0, 0xFF000000 | color, false);
        g.pose().popPose();
    }

    /** Panneau de verre fume. */
    public static void panel(GuiGraphics g, float x, float y, float w, float h) {
        fr.heraliz.casino.client.screen.kit.Ui.glass(g, Math.round(x), Math.round(y), Math.round(w), Math.round(h));
    }

    public static void pill(GuiGraphics g, float x, float y, float w, float h) {
        fr.heraliz.casino.client.screen.kit.Ui.soft(g, Math.round(x), Math.round(y), Math.round(w), Math.round(h), 0x14FFFFFF);
    }

    public static void field(GuiGraphics g, float x, float y, float w, float h) {
        int ix = Math.round(x), iy = Math.round(y), iw = Math.round(w), ih = Math.round(h);
        g.fill(ix, iy, ix + iw, iy + ih, 0x60000000);
        g.fill(ix, iy + ih - 1, ix + iw, iy + ih, 0x30FFFFFF);
    }

    // =================================================================== texte
    public static Font font() {
        return Minecraft.getInstance().font;
    }

    /** Texte a l'echelle donnee ; align : -1 gauche, 0 centre, 1 droite ; (x, y) = point d'ancrage haut. */
    public static void text(GuiGraphics g, Component c, float x, float y, int color, float scale, int align, boolean shadow) {
        net(g, c, c.getStyle().isBold(), x, y + scale * milieu(11), 0, color, scale, align);
    }

    /** Texte reduit si besoin pour tenir dans maxW. */
    public static void fitted(GuiGraphics g, Component c, float x, float y, float maxW, int color, float scale, int align, boolean shadow) {
        net(g, c, c.getStyle().isBold(), x, y + scale * milieu(11), Math.max(1, maxW), color, scale, align);
    }

    /** Paragraphe coupe a la largeur ; renvoie la hauteur utilisee. */
    public static int wrapped(GuiGraphics g, Component c, float x, float y, int maxW, int color, float scale) {
        int rang = rang(scale), pas = INTERLIGNES[rang];
        List<FormattedCharSequence> l = font().split(habiller(c, c.getStyle().isBold(), rang), Math.max(10, maxW));
        for (int i = 0; i < l.size(); i++) poser(g, l.get(i), x, y + scale * milieu(11) - milieu(TAILLES[rang]) + i * pas, color);
        return l.size() * pas;
    }

    public static int wrappedHeight(Component c, int maxW, float scale) {
        return font().split(habiller(c, c.getStyle().isBold(), rang(scale)), Math.max(10, maxW)).size() * INTERLIGNES[rang(scale)];
    }

    /** Montant : 12500 -> "12 500". */
    public static String fmt(long n) {
        return fr.heraliz.casino.economy.Chips.format(n);
    }
}
