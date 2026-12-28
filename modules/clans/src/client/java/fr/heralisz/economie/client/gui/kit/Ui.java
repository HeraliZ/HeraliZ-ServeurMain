package fr.heralisz.economie.client.gui.kit;

import fr.heralisz.economie.HeraliszEconomie;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.MutableComponent;
import net.minecraft.resources.ResourceLocation;

import java.util.Locale;

/**
 * Charte des interfaces du mod (kit minimal repris des clans) : police DM Sans (assets/heralisz_economie/font,
 * licence OFL, + glyphe « héral » U+E000), couleurs sobres, capitales espacees, panneaux « verre ». Pas de cadres
 * ni de boutons vanilla.
 */
public final class Ui {
    private Ui() {
    }

    /** DM Sans Medium (texte courant), Bold (titres, chiffres), Medium petit corps (legendes). */
    public static final ResourceLocation FONT = HeraliszEconomie.id("ui"), BOLD = HeraliszEconomie.id("ui_bold"), SMALL = HeraliszEconomie.id("ui_small");

    public static final int TEXT = 0xECEEF2, MUTED = 0xA3A9B5, FAINT = 0x7E8591, DANGER = 0xFF6B6B, OK = 0x5FD08A;
    public static final int ACCENT_NEUTRE = 0x6FA8FF, OR = 0xE8C36A, AMBRE = 0xE8B34A, LAITON = 0xD6B05C;
    /** Fond des panneaux verre et son opacite. */
    public static final int VERRE = 0x0D0F14, VERRE_ALPHA = 200;
    public static final int MARGE = 16, ESPACE = 8, ESPACE_L = 12;

    public static MutableComponent lit(String s, ResourceLocation font) {
        return Component.literal(s).withStyle(st -> st.withFont(font));
    }

    public static MutableComponent tr(ResourceLocation font, String key, Object... args) {
        return Component.translatable(key, args).withStyle(st -> st.withFont(font));
    }

    public static int argb(int rgb, int alpha) {
        return (Math.max(0, Math.min(255, alpha)) << 24) | (rgb & 0xFFFFFF);
    }

    public static int mix(int a, int b, float t) {
        int r = (int) (((a >> 16) & 255) * (1 - t) + ((b >> 16) & 255) * t);
        int g = (int) (((a >> 8) & 255) * (1 - t) + ((b >> 8) & 255) * t);
        int bl = (int) ((a & 255) * (1 - t) + (b & 255) * t);
        return (r << 16) | (g << 8) | bl;
    }

    /**
     * Texte avec alpha : la police ignore un alpha < 4 (le rend opaque), donc en dessous de 8 on ne dessine rien.
     */
    public static void texte(GuiGraphics g, Font font, Component c, float x, float y, int rgb, int alpha) {
        if (alpha < 8) return;
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.drawString(font, c, 0, 0, argb(rgb, alpha), false);
        g.pose().popPose();
    }

    // ------------------------------------------------------------------ capitales espacees
    public static float spacedWidth(Font font, String s, ResourceLocation f, float spacing) {
        float w = 0;
        for (int i = 0; i < s.length(); i = s.offsetByCodePoints(i, 1)) {
            String ch = new String(Character.toChars(s.codePointAt(i)));
            w += font.width(lit(ch, f)) + spacing;
        }
        return Math.max(0, w - spacing);
    }

    /** Texte en capitales espacees ; x = bord gauche. */
    public static void spaced(GuiGraphics g, Font font, String s, ResourceLocation f, float x, float y, int argb, float spacing) {
        if ((argb >>> 24) < 8) return;
        String up = s.toUpperCase(Locale.ROOT);
        float cx = x;
        for (int i = 0; i < up.length(); i = up.offsetByCodePoints(i, 1)) {
            String ch = new String(Character.toChars(up.codePointAt(i)));
            MutableComponent c = lit(ch, f);
            g.pose().pushPose();
            g.pose().translate(cx, y, 0);
            // lettres envoyées au tampon, dessinées en une fois après la boucle (g.drawString vidait le tampon a
            // chaque lettre : un appel de dessin par lettre, a chaque image pour les HUD)
            font.drawInBatch(c, 0, 0, argb, false, g.pose().last().pose(), g.bufferSource(), Font.DisplayMode.NORMAL, 0, 15728880);
            g.pose().popPose();
            cx += font.width(c) + spacing;
        }
        g.flush();
    }

    /** Capitales espacees alignees a droite (x = bord droit). */
    public static void spacedRight(GuiGraphics g, Font font, String s, ResourceLocation f, float xRight, float y, int argb, float spacing) {
        float w = spacedWidth(font, s.toUpperCase(Locale.ROOT), f, spacing);
        spaced(g, font, s, f, xRight - w, y, argb, spacing);
    }

    public static void right(GuiGraphics g, Font font, Component c, float xRight, float y, int rgb, int alpha) {
        texte(g, font, c, xRight - font.width(c), y, rgb, alpha);
    }

    // ------------------------------------------------------------------ formes
    // <cadres> (bloc identique dans toutes les copies du kit : outils/copier_kit_ui.py --cadres ; ne pas le modifier ailleurs)
    /**
     * Cadres nets (28/12, « encadres pas propres ») : avant, le fond perdait une unite a chaque coin et le contour s'arretait
     * deux unites avant, donc en 1080p des traits de 3 points d'ecran separes par des trous de 3 a 6 points. Maintenant un
     * seul trait d'un point d'ecran (deux a partir de l'echelle 4,5), coins fermes, et le fond s'arrete exactement au
     * trait : les deux sont poses sur les memes points de l'ecran.
     * <p>Points d'ecran par unite ; 0 hors de l'ecran (texture d'un mur, monde, dessin tourne) : trait d'une unite.
     */
    private static float pointsParUnite(org.joml.Matrix4f m) {
        if (m.m01() != 0f || m.m10() != 0f || m.m00() <= 0f || m.m11() <= 0f) return 0f;
        float s = (float) net.minecraft.client.Minecraft.getInstance().getWindow().getGuiScale();
        org.joml.Matrix4f p = com.mojang.blaze3d.systems.RenderSystem.getProjectionMatrix();
        float reel = p.m00() * 0.5f * com.mojang.blaze3d.platform.GlStateManager.Viewport.width();
        return p.m33() == 1f && Math.abs(reel - s) <= 0.02f * s ? s : 0f;
    }

    /** Coordonnee posee sur un point entier de l'ecran ({@code k}, {@code t} : echelle et decalage de la pose). */
    private static float caler(float v, float k, float t, float s) {
        return s <= 0f ? v : (Math.round((k * v + t) * s) / s - t) / k;
    }

    /** Epaisseur d'un trait, en unites. */
    private static float epaisseur(float k, float s) {
        return s <= 0f ? 1f : Math.max(1, Math.round(s / 3f)) / (s * k);
    }

    /** Un trait fin se voit moins qu'un trait d'une unite : opacite relevee (10 % devient 19 %, 100 % reste 100 %). */
    private static int traitFin(int argb, float s) {
        if (s <= 0f) return argb;
        int a = argb >>> 24;
        return (a + a * (255 - a) / 255) << 24 | argb & 0xFFFFFF;
    }

    private static void plein(com.mojang.blaze3d.vertex.VertexConsumer vc, org.joml.Matrix4f m, float x0, float y0, float x1, float y1, int c) {
        int a = c >>> 24, r = c >> 16 & 255, v = c >> 8 & 255, b = c & 255;
        vc.vertex(m, x0, y0, 0f).color(r, v, b, a).endVertex();
        vc.vertex(m, x0, y1, 0f).color(r, v, b, a).endVertex();
        vc.vertex(m, x1, y1, 0f).color(r, v, b, a).endVertex();
        vc.vertex(m, x1, y0, 0f).color(r, v, b, a).endVertex();
    }

    /** Fond d'un cadre : rectangle plein, bords poses sur les points de l'ecran (les memes que {@link #softOutline}). */
    public static void soft(GuiGraphics g, int x, int y, int w, int h, int argb) {
        if (w <= 0 || h <= 0 || argb >>> 24 == 0) return;
        org.joml.Matrix4f m = g.pose().last().pose();
        float s = pointsParUnite(m);
        plein(g.bufferSource().getBuffer(net.minecraft.client.renderer.RenderType.gui()), m, caler(x, m.m00(), m.m30(), s), caler(y, m.m11(), m.m31(), s),
                caler(x + w, m.m00(), m.m30(), s), caler(y + h, m.m11(), m.m31(), s), argb);
        g.flush();
    }

    /**
     * Contour ferme, un seul trait fin, au bord exterieur du rectangle (x - 1, y - 1, w + 2, h + 2) : pour un fond
     * {@code soft(x, y, w, h)}, appeler {@code softOutline(x + 1, y + 1, w - 2, h - 2)}.
     */
    public static void softOutline(GuiGraphics g, int x, int y, int w, int h, int argb) {
        if (w <= 0 || h <= 0 || argb >>> 24 == 0) return;
        org.joml.Matrix4f m = g.pose().last().pose();
        float s = pointsParUnite(m), ex = epaisseur(m.m00(), s), ey = epaisseur(m.m11(), s);
        float x0 = caler(x - 1, m.m00(), m.m30(), s), y0 = caler(y - 1, m.m11(), m.m31(), s);
        float x1 = caler(x + w + 1, m.m00(), m.m30(), s), y1 = caler(y + h + 1, m.m11(), m.m31(), s);
        int c = traitFin(argb, s);
        com.mojang.blaze3d.vertex.VertexConsumer vc = g.bufferSource().getBuffer(net.minecraft.client.renderer.RenderType.gui());
        plein(vc, m, x0, y0, x1, y0 + ey, c);
        plein(vc, m, x0, y1 - ey, x1, y1, c);
        plein(vc, m, x0, y0 + ey, x0 + ex, y1 - ey, c);
        plein(vc, m, x1 - ex, y0 + ey, x1, y1 - ey, c);
        g.flush();
    }

    /** Eclat du bord haut d'un cadre (x, y, w) : pose sur son trait du haut, jamais un deuxieme trait en dessous. */
    public static void lisere(GuiGraphics g, int x, int y, int w, int argb) {
        org.joml.Matrix4f m = g.pose().last().pose();
        float s = pointsParUnite(m), y0 = caler(y, m.m11(), m.m31(), s);
        plein(g.bufferSource().getBuffer(net.minecraft.client.renderer.RenderType.gui()), m, caler(x, m.m00(), m.m30(), s), y0,
                caler(x + w, m.m00(), m.m30(), s), y0 + epaisseur(m.m11(), s), argb);
        g.flush();
    }

    /** Filet horizontal, aussi fin que les cadres, qui s'efface vers les deux bouts (ou vers un seul) ; un seul dessin. */
    public static void hairline(GuiGraphics g, int x0, int x1, int y, int rgb, int alpha, boolean fadeLeft, boolean fadeRight) {
        if (x1 <= x0 || alpha <= 0) return;
        org.joml.Matrix4f m = g.pose().last().pose();
        float s = pointsParUnite(m), y0 = caler(y, m.m11(), m.m31(), s), y1 = y0 + epaisseur(m.m11(), s);
        int plein = traitFin(argb(rgb, alpha), s), a = plein >>> 24, r = rgb >> 16 & 255, v = rgb >> 8 & 255, b = rgb & 255;
        com.mojang.blaze3d.vertex.VertexConsumer vc = g.bufferSource().getBuffer(net.minecraft.client.renderer.RenderType.gui());
        int n = fadeLeft || fadeRight ? 16 : 1, aa = fadeLeft ? 0 : a;
        float xa = x0;
        for (int i = 1; i <= n; i++) {
            float t = i / (float) n, k = fadeLeft && fadeRight ? 1 - Math.abs(t * 2 - 1) : fadeLeft ? t : fadeRight ? 1 - t : 1;
            int ab = Math.round(a * k * k * (3 - 2 * k));
            float xb = x0 + (x1 - x0) * t;
            vc.vertex(m, xa, y0, 0f).color(r, v, b, aa).endVertex();
            vc.vertex(m, xa, y1, 0f).color(r, v, b, aa).endVertex();
            vc.vertex(m, xb, y1, 0f).color(r, v, b, ab).endVertex();
            vc.vertex(m, xb, y0, 0f).color(r, v, b, ab).endVertex();
            xa = xb;
            aa = ab;
        }
        g.flush();
    }
    // </cadres>

    /** Panneau « verre » : fond 0x0D0F14 a ~78 %, contour 1 px blanc a 10 %, lisere haut blanc a 16 %. */
    public static void glass(GuiGraphics g, int x, int y, int w, int h) {
        glass(g, x, y, w, h, 1f);
    }

    /** Verre attenue par un facteur d'opacite 0..1 (fondu). */
    public static void glass(GuiGraphics g, int x, int y, int w, int h, float opacite) {
        soft(g, x, y, w, h, argb(VERRE, Math.round(VERRE_ALPHA * opacite)));
        softOutline(g, x + 1, y + 1, w - 2, h - 2, argb(0xFFFFFF, Math.round(26 * opacite)));
        lisere(g, x, y, w, argb(0xFFFFFF, Math.round(41 * opacite)));
    }

    /** Fond plein ecran : degrade diagonal 0x8C000000 -> 0xB4000000 (le monde reste lisible). */
    public static void fond(GuiGraphics g, int w, int h) {
        int bands = 24;
        for (int i = 0; i < bands; i++) {
            int x0 = w * i / bands, x1 = w * (i + 1) / bands;
            float t = (i + 0.5f) / bands;
            int top = argb(0, (int) (0x8C + (0xB4 - 0x8C) * t * 0.5f)), bottom = argb(0, (int) (0x8C + (0xB4 - 0x8C) * (0.5f + t * 0.5f)));
            g.fillGradient(x0, 0, x1, h, top, bottom);
        }
    }

    /** Filet horizontal d'un pixel qui s'efface vers les deux bouts. */
    public static void hairline(GuiGraphics g, int x0, int x1, int y, int rgb, int alpha) {
        hairline(g, x0, x1, y, rgb, alpha, true, true);
    }

    // ------------------------------------------------------------------ en-tete commun (charte du 23/12)
    /** Titre d'ecran : DM Sans gras 14, une seule police (celle du noyau) pour tous nos mods. */
    public static final ResourceLocation TITRE = new ResourceLocation("heraliz_noyau", "ui_titre");
    /** Cote de la croix de fermeture, en unites d'interface. */
    public static final int CROIX = 14;

    /** Titre d'un ecran : meme police, meme taille, meme couleur partout. */
    public static void titre(GuiGraphics g, Font font, String texte, int x, int y) {
        g.drawString(font, lit(texte, TITRE), x, y, argb(TEXT, 255), false);
    }

    /** Croix de fermeture ({@link #CROIX} de cote), la meme partout ; s'eclaire au survol. */
    public static void croix(GuiGraphics g, Font font, int x, int y, boolean survol) {
        soft(g, x, y, CROIX, CROIX, argb(0xFFFFFF, survol ? 30 : 10));
        softOutline(g, x + 1, y + 1, CROIX - 2, CROIX - 2, argb(0xFFFFFF, survol ? 130 : 40));
        Component c = lit("\u00D7", TITRE);
        g.pose().pushPose();
        g.pose().translate(x + CROIX / 2f - 3.11f, y + CROIX / 2f - 6.55f, 0); // milieu exact du dessin de « × » (mesuré)
        g.drawString(font, c, 0, 0, argb(survol ? 0xFFFFFF : MUTED, 255), false);
        g.pose().popPose();
    }

    /** La souris est-elle sur la croix posee en (x, y) ? Un pixel de marge : facile a viser. */
    public static boolean surCroix(double mx, double my, int x, int y) {
        return mx >= x - 1 && mx < x + CROIX + 1 && my >= y - 1 && my < y + CROIX + 1;
    }
}
