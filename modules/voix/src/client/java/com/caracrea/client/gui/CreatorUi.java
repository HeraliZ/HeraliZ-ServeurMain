package com.caracrea.client.gui;

import com.caracrea.client.gui.kit.Ui;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.blaze3d.vertex.VertexFormat;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;
import org.joml.Matrix4f;

import java.util.Locale;

/**
 * Drawing of the character creator and of the voice chat window: rectangles, gradients, discs and strokes at free coordinates
 * (the thin borders are one screen pixel), controls (options, sliders, switches), and text placed by the middle of its
 * capitals, on whole screen pixels. The look follows the clan screens' kit ({@link Ui}).
 * <p>23/12 (charte des interfaces) : bleu pour ce qui est choisi, or pour valider, rouge seulement pour un danger ; les textes
 * se posent par le milieu de leurs capitales (avant, tous deux unités trop haut dans leurs cases), jamais agrandis.
 */
final class CreatorUi {
    private CreatorUi() {
    }

    /** DM Sans at its true sizes: bold 11 (names), 9 (values, options), 7.5 (small labels). */
    static final ResourceLocation NAME = font("ui_bold"), BOLD_9 = font("ui_small_bold"), TEXT_9 = font("ui_small"), TEXT = font("ui_moyen"),
            TEXT_BOLD = font("ui_moyen_bold");
    /** Text alignments. */
    static final int LEFT = -1, CENTRE = 0, RIGHT = 1;

    /** Chosen (fill and edge), confirm, text colours, danger. */
    static final int SELECT = 0x3E7EE6, SELECT_EDGE = 0xA9C7FF, GOLD = 0xE8C36A, WHITE = 0xFFFFFF, LIGHT = 0xECEEF2, OPTION = 0xD3D7DE, MUTED = 0xA3A9B5,
            FAINT = 0x7E8591, DANGER = 0xFF6B6B, NIGHT = 0x050608, GLASS = 0x0D0F14, SCAR = 0xE07A7A;

    private static ResourceLocation font(String name) {
        return new ResourceLocation("caracrea", name);
    }

    /** An RGB colour with an opacity from 0 to 255. */
    static int a(int rgb, float alpha) {
        return (Math.max(0, Math.min(255, Math.round(alpha))) << 24) | (rgb & 0xFFFFFF);
    }

    static int mix(int a, int b, float t) {
        return Ui.mix(a, b, Math.max(0, Math.min(1, t)));
    }

    // ------------------------------------------------------------------ shapes

    private static void vertex(VertexConsumer vc, Matrix4f m, float x, float y, int argb) {
        vc.vertex(m, x, y, 0).color(argb >> 16 & 255, argb >> 8 & 255, argb & 255, argb >>> 24).endVertex();
    }

    /** One quad, corners top-left, bottom-left, bottom-right, top-right (the winding Minecraft keeps). */
    private static void quad(VertexConsumer vc, Matrix4f m, float x0, float y0, float x1, float y1, int tl, int bl, int br, int tr) {
        vertex(vc, m, x0, y0, tl);
        vertex(vc, m, x0, y1, bl);
        vertex(vc, m, x1, y1, br);
        vertex(vc, m, x1, y0, tr);
    }

    private static VertexConsumer buffer(GuiGraphics g) {
        return g.bufferSource().getBuffer(RenderType.gui());
    }

    /** Vrai pendant {@link #grouper}. */
    private static boolean groupe;

    /**
     * Dessine tout un écran en regroupant ses formes et ses textes : ceux qui se suivent partent ensemble à la carte graphique
     * (une centaine d'envois au lieu de plusieurs centaines pour le créateur).
     */
    static void grouper(GuiGraphics g, Runnable dessin) {
        groupe = true;
        try {
            g.drawManaged(dessin);
        } finally {
            groupe = false;
        }
    }

    private static void fin(GuiGraphics g) {
        if (!groupe) {
            g.flush();
        }
    }

    /** Commence une suite d'images d'une même texture : {@link #image} autant de fois que voulu, puis {@link #finImages}. */
    static BufferBuilder images(GuiGraphics g, ResourceLocation texture) {
        g.flush();
        RenderSystem.setShaderTexture(0, texture);
        RenderSystem.setShader(GameRenderer::getPositionTexColorShader);
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        BufferBuilder b = Tesselator.getInstance().getBuilder();
        b.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX_COLOR);
        return b;
    }

    static void image(BufferBuilder b, Matrix4f m, float x0, float y0, float x1, float y1, float u0, float v0, float u1, float v1, int argb) {
        int r = argb >> 16 & 255, v = argb >> 8 & 255, bl = argb & 255, a = argb >>> 24;
        b.vertex(m, x0, y0, 0).uv(u0, v0).color(r, v, bl, a).endVertex();
        b.vertex(m, x0, y1, 0).uv(u0, v1).color(r, v, bl, a).endVertex();
        b.vertex(m, x1, y1, 0).uv(u1, v1).color(r, v, bl, a).endVertex();
        b.vertex(m, x1, y0, 0).uv(u1, v0).color(r, v, bl, a).endVertex();
    }

    static void finImages() {
        BufferUploader.drawWithShader(Tesselator.getInstance().getBuilder().end());
        RenderSystem.disableBlend();
    }

    /** Une bande inclinée, transparente à ses bords et en bas (rayon de soleil) : du haut (x0, y0) au bas (x1, y1). */
    static void rayon(GuiGraphics g, float x0, float y0, float x1, float y1, float w0, float w1, int argb) {
        int bord = argb & 0xFFFFFF;
        VertexConsumer vc = buffer(g);
        Matrix4f m = g.pose().last().pose();
        vertex(vc, m, x0 - w0, y0, bord);
        vertex(vc, m, x1 - w1, y1, bord);
        vertex(vc, m, x1, y1, bord);
        vertex(vc, m, x0, y0, argb);
        vertex(vc, m, x0, y0, argb);
        vertex(vc, m, x1, y1, bord);
        vertex(vc, m, x1 + w1, y1, bord);
        vertex(vc, m, x0 + w0, y0, bord);
        fin(g);
    }

    private static final float[] SINUS = {0, 0.8660254F, 0.8660254F, 0, -0.8660254F, -0.8660254F, 0};
    private static final float[] COSINUS = {1, 0.5F, -0.5F, -1, -0.5F, 0.5F, 1};

    /** Un grain de lumière : six côtés suffisent à cette taille. */
    static void grain(GuiGraphics g, float x, float y, float r, int argb) {
        int bord = argb & 0xFFFFFF;
        VertexConsumer vc = buffer(g);
        Matrix4f m = g.pose().last().pose();
        for (int i = 0; i < 6; i++) {
            vertex(vc, m, x + r * SINUS[i], y - r * COSINUS[i], bord);
            vertex(vc, m, x, y, argb);
            vertex(vc, m, x, y, argb);
            vertex(vc, m, x + r * SINUS[i + 1], y - r * COSINUS[i + 1], bord);
        }
        fin(g);
    }

    /** Plain rectangle, its edges on whole screen pixels (a line one pixel thick never disappears, whatever the interface scale). */
    static void rect(GuiGraphics g, float x0, float y0, float x1, float y1, int argb) {
        if (x1 <= x0 || y1 <= y0 || argb >>> 24 == 0) {
            return;
        }
        Matrix4f m = g.pose().last().pose();
        quad(buffer(g), m, snap(x0, m.m00(), m.m30()), snap(y0, m.m11(), m.m31()), snap(x1, m.m00(), m.m30()), snap(y1, m.m11(), m.m31()), argb, argb, argb, argb);
        fin(g);
    }

    /** Horizontal gradient, left to right. */
    static void gradientH(GuiGraphics g, float x0, float y0, float x1, float y1, int left, int right) {
        if (x1 <= x0 || y1 <= y0 || (left >>> 24 == 0 && right >>> 24 == 0)) {
            return;
        }
        quad(buffer(g), g.pose().last().pose(), x0, y0, x1, y1, left, left, right, right);
        fin(g);
    }

    /** Vertical gradient, top to bottom. */
    static void gradientV(GuiGraphics g, float x0, float y0, float x1, float y1, int top, int bottom) {
        if (x1 <= x0 || y1 <= y0 || (top >>> 24 == 0 && bottom >>> 24 == 0)) {
            return;
        }
        quad(buffer(g), g.pose().last().pose(), x0, y0, x1, y1, top, bottom, bottom, top);
        fin(g);
    }

    /** Un voile fort dans le coin haut gauche, qui s'efface vers la droite et vers le bas. */
    static void coin(GuiGraphics g, float x0, float y0, float x1, float y1, int fort) {
        int rien = fort & 0xFFFFFF;
        quad(buffer(g), g.pose().last().pose(), x0, y0, x1, y1, fort, rien, rien, rien);
        fin(g);
    }

    /** Inner border of thickness {@code t} (one screen pixel), its edges on whole screen pixels. */
    static void border(GuiGraphics g, float x, float y, float w, float h, float t, int argb) {
        if (argb >>> 24 == 0 || w <= 0 || h <= 0) {
            return;
        }
        VertexConsumer vc = buffer(g);
        Matrix4f m = g.pose().last().pose();
        float x0 = snap(x, m.m00(), m.m30()), y0 = snap(y, m.m11(), m.m31()), x1 = snap(x + w, m.m00(), m.m30()), y1 = snap(y + h, m.m11(), m.m31());
        quad(vc, m, x0, y0, x1, y0 + t, argb, argb, argb, argb);
        quad(vc, m, x0, y1 - t, x1, y1, argb, argb, argb, argb);
        quad(vc, m, x0, y0 + t, x0 + t, y1 - t, argb, argb, argb, argb);
        quad(vc, m, x1 - t, y0 + t, x1, y1 - t, argb, argb, argb, argb);
        fin(g);
    }

    /** Arc of a ring from fraction {@code from} to fraction {@code to} of a turn (0 = noon, clockwise). */
    static void ring(GuiGraphics g, float cx, float cy, float rIn, float rOut, float from, float to, int argb) {
        float d = Math.max(0, Math.min(1, from));
        float f = Math.max(d, Math.min(1, to));
        if (f - d <= 0.0005F || argb >>> 24 == 0) {
            return;
        }
        int edge = argb & 0xFFFFFF;
        // one screen pixel fading across each edge (half inside, half outside): no stairs, and the true size
        float soft = (float) (1 / Math.max(1, Minecraft.getInstance().getWindow().getGuiScale()));
        // sides of about two and a half screen pixels: round at every size, without a hundred sides for a small dot
        int n = Math.max(2, (int) Math.ceil((f - d) * Math.max(16, Math.min(96, 2.5F * rOut / soft))));
        rOut = Math.max(soft / 2, rOut - soft / 2);
        rIn = rIn > soft ? Math.min(rIn + soft / 2, rOut) : rIn;
        VertexConsumer vc = buffer(g);
        Matrix4f m = g.pose().last().pose();
        double t0 = d * 2 * Math.PI;
        float s0 = (float) Math.sin(t0), c0 = (float) Math.cos(t0);
        for (int i = 1; i <= n; i++) {
            double t1 = (d + (f - d) * i / n) * 2 * Math.PI;
            float s1 = (float) Math.sin(t1), c1 = (float) Math.cos(t1);
            vertex(vc, m, cx + rOut * s0, cy - rOut * c0, argb);
            vertex(vc, m, cx + rIn * s0, cy - rIn * c0, argb);
            vertex(vc, m, cx + rIn * s1, cy - rIn * c1, argb);
            vertex(vc, m, cx + rOut * s1, cy - rOut * c1, argb);
            vertex(vc, m, cx + (rOut + soft) * s0, cy - (rOut + soft) * c0, edge);
            vertex(vc, m, cx + rOut * s0, cy - rOut * c0, argb);
            vertex(vc, m, cx + rOut * s1, cy - rOut * c1, argb);
            vertex(vc, m, cx + (rOut + soft) * s1, cy - (rOut + soft) * c1, edge);
            if (rIn > soft) {
                vertex(vc, m, cx + rIn * s0, cy - rIn * c0, argb);
                vertex(vc, m, cx + (rIn - soft) * s0, cy - (rIn - soft) * c0, edge);
                vertex(vc, m, cx + (rIn - soft) * s1, cy - (rIn - soft) * c1, edge);
                vertex(vc, m, cx + rIn * s1, cy - rIn * c1, argb);
            }
            s0 = s1;
            c0 = c1;
        }
        fin(g);
    }

    static void ring(GuiGraphics g, float cx, float cy, float rIn, float rOut, int argb) {
        ring(g, cx, cy, rIn, rOut, 0, 1, argb);
    }

    static void disc(GuiGraphics g, float cx, float cy, float r, int argb) {
        ring(g, cx, cy, 0, r, 0, 1, argb);
    }

    /** Dashed circle ({@code dashes} dashes and as many gaps). */
    static void dashedRing(GuiGraphics g, float cx, float cy, float r, float t, int dashes, int argb) {
        for (int i = 0; i < dashes; i++) {
            ring(g, cx, cy, r - t / 2, r + t / 2, (float) i / dashes, (i + 0.5F) / dashes, argb);
        }
    }

    /** Elliptic glow: the colour in the middle, fading to nothing at the edge. */
    static void glow(GuiGraphics g, float cx, float cy, float rx, float ry, int argb) {
        if (argb >>> 24 == 0 || rx <= 0 || ry <= 0) {
            return;
        }
        int edge = argb & 0xFFFFFF;
        int n = 48;
        VertexConsumer vc = buffer(g);
        Matrix4f m = g.pose().last().pose();
        for (int i = 0; i < n; i++) {
            double t0 = i * 2 * Math.PI / n;
            double t1 = (i + 1) * 2 * Math.PI / n;
            vertex(vc, m, cx + rx * (float) Math.sin(t0), cy - ry * (float) Math.cos(t0), edge);
            vertex(vc, m, cx, cy, argb);
            vertex(vc, m, cx, cy, argb);
            vertex(vc, m, cx + rx * (float) Math.sin(t1), cy - ry * (float) Math.cos(t1), edge);
        }
        fin(g);
    }

    /** Straight stroke of thickness {@code t}. */
    static void stroke(GuiGraphics g, float x0, float y0, float x1, float y1, float t, int argb) {
        float dx = x1 - x0, dy = y1 - y0;
        float l = (float) Math.sqrt(dx * dx + dy * dy);
        if (l < 1e-4F || argb >>> 24 == 0) {
            return;
        }
        float nx = -dy / l * t / 2, ny = dx / l * t / 2;
        VertexConsumer vc = buffer(g);
        Matrix4f m = g.pose().last().pose();
        vertex(vc, m, x0 - nx, y0 - ny, argb);
        vertex(vc, m, x0 + nx, y0 + ny, argb);
        vertex(vc, m, x1 + nx, y1 + ny, argb);
        vertex(vc, m, x1 - nx, y1 - ny, argb);
        fin(g);
    }

    // ------------------------------------------------------------------ buttons

    /** Le bouton qui valide tout l'écran : plein, or, avec une lueur ; {@code hover} de 0 à 1. */
    static void golden(GuiGraphics g, float x, float y, float w, float h, float hover, float px) {
        glow(g, x + w / 2, y + h / 2, w * 0.62F, h * (1.15F + 0.2F * hover), a(GOLD, 42 + 34 * hover));
        gradientV(g, x, y, x + w, y + h, a(mix(0xF0CE7C, WHITE, 0.16F * hover), 250), a(mix(0xCFA449, WHITE, 0.10F * hover), 250));
        border(g, x, y, w, h, px, a(0xFFE9B4, 255));
    }

    /** Lettres posées sur l'or. */
    static final int ON_GOLD = 0x1D1505;

    /** Background of an option: discreet grey, blue when chosen. */
    static void optionBack(GuiGraphics g, float x, float y, float w, float h, float px, boolean on, float hover, float alpha) {
        if (on) {
            gradientV(g, x, y, x + w, y + h, a(SELECT, 190 * alpha), a(SELECT, 130 * alpha));
            border(g, x, y, w, h, px, a(SELECT_EDGE, 235 * alpha));
        } else {
            rect(g, x, y, x + w, y + h, a(WHITE, (15 + 15 * hover) * alpha));
            border(g, x, y, w, h, px, a(WHITE, (34 + 70 * hover) * alpha));
        }
    }

    /** Fond d'une vignette : plus clair en haut, pour que des cheveux noirs s'y détachent ; bleu quand elle est choisie. */
    static void imageBack(GuiGraphics g, float x, float y, float w, float h, boolean on, float hover, float alpha) {
        if (on) {
            gradientV(g, x, y, x + w, y + h, a(SELECT, 255 * alpha), a(0x27518F, 255 * alpha));
        } else {
            gradientV(g, x, y, x + w, y + h, a(mix(0x4A5361, WHITE, 0.12F * hover), 255 * alpha), a(mix(0x20252D, WHITE, 0.08F * hover), 255 * alpha));
        }
    }

    /** Cadre d'une vignette : un trait fin, qui s'éclaire au survol ; large et bleu, doublé de clair, quand elle est choisie. */
    static void imageFrame(GuiGraphics g, float x, float y, float w, float h, float px, boolean on, float hover, float alpha) {
        if (on) {
            float t = Math.round(1.4F / px) * px;
            border(g, x - t, y - t, w + 2 * t, h + 2 * t, t, a(SELECT, 255 * alpha));
            border(g, x, y, w, h, px, a(SELECT_EDGE, 255 * alpha));
        } else {
            border(g, x, y, w, h, px, a(WHITE, (46 + 170 * hover) * alpha));
        }
    }

    /** An option with its centred label, bold when chosen and when it fits. Returns true when the label had to be cut. */
    static boolean option(GuiGraphics g, Font font, float x, float y, float w, float h, float px, String label, boolean small, boolean on, float hover,
                          float alpha) {
        optionBack(g, x, y, w, h, px, on, hover, alpha);
        float room = w - 4;
        ResourceLocation f = small ? TEXT : TEXT_9, bold = small ? TEXT_BOLD : BOLD_9;
        if (on && width(font, label, bold) <= room) {
            f = bold;
        }
        String s = Ui.ellipsis(font, label, f, Math.max(8, (int) room));
        text(g, font, s, f, x + w / 2, y + h / 2, a(on ? WHITE : mix(OPTION, WHITE, hover), 255 * alpha), CENTRE);
        return !s.equals(label);
    }

    /** Track of a slider from {@code x0} to {@code x1}, filled between {@code from} and the knob. */
    static void slide(GuiGraphics g, float x0, float x1, float cy, float from, float knob, boolean enabled, float alpha) {
        rect(g, x0, cy - 1, x1, cy + 1, a(WHITE, 40 * alpha));
        if (enabled) {
            rect(g, Math.min(from, knob), cy - 1, Math.max(from, knob), cy + 1, a(SELECT, 255 * alpha));
        }
    }

    /** Knob of a slider. */
    static void knob(GuiGraphics g, float x, float cy, boolean enabled, float hover, float alpha) {
        if (enabled) {
            disc(g, x, cy, 5F + 0.6F * hover, a(SELECT, 255 * alpha));
            disc(g, x, cy, 3.4F, a(WHITE, 255 * alpha));
        } else {
            disc(g, x, cy, 3F, a(FAINT, 255 * alpha));
        }
    }

    /** On/off switch ending at {@code right}; {@code on} goes from 0 to 1 while the knob moves. */
    static void toggle(GuiGraphics g, float right, float cy, float on, boolean hover) {
        float w = SWITCH_W, r = 6, x = right - w;
        int c = a(mix(hover ? 0x5A606C : 0x474C57, hover ? 0x5B93EE : SELECT, on), 255);
        ring(g, x + r, cy, 0, r, 0.5F, 1, c);
        ring(g, right - r, cy, 0, r, 0, 0.5F, c);
        rect(g, x + r, cy - r, right - r, cy + r, c);
        disc(g, x + r + on * (w - 2 * r), cy, 4, a(mix(0xC4C9D2, WHITE, on), 255));
    }

    static final float SWITCH_W = 24;

    /** Flèche « revenir en arrière » : un arc qui part vers la gauche. */
    static void retour(GuiGraphics g, float cx, float cy, float r, float t, int argb) {
        ring(g, cx, cy, r - t / 2, r + t / 2, 0, 0.60F, argb);
        ring(g, cx, cy, r - t / 2, r + t / 2, 0.84F, 1, argb);
        float x = cx - 0.82F * r, y = cy - 0.56F * r, k = r * 0.62F;
        stroke(g, x, y, x - 0.10F * k, y - 1.25F * k, t, argb);
        stroke(g, x, y, x + 1.20F * k, y - 0.05F * k, t, argb);
        disc(g, x, y, t / 2, argb);
    }

    /** Chevron ‹ or › drawn with two strokes, centred on (cx, cy). */
    static void chevron(GuiGraphics g, float cx, float cy, float k, boolean left, float t, int argb) {
        float s = left ? 1 : -1;
        float tipX = cx - s * k * 0.55F, backX = cx + s * k * 0.45F;
        stroke(g, backX, cy - k, tipX, cy, t, argb);
        stroke(g, tipX, cy, backX, cy + k, t, argb);
        disc(g, tipX, cy, t / 2, argb);
    }

    // ------------------------------------------------------------------ text

    /** Middle of the capitals below the drawing point (Minecraft 1.20.1 with DM Sans: size x 0.49309 - 1). */
    private static float middle(ResourceLocation f) {
        return switch (f.getPath()) {
            case "ui", "ui_bold" -> 4.424F;
            case "ui_small", "ui_small_bold" -> 3.438F;
            default -> 2.698F;   // ui_moyen, ui_moyen_bold
        };
    }

    /** {@code x} (ou {@code y}) ramené sur un pixel entier de l'écran : une image dessinée à sa vraie taille reste nette. */
    static float snapX(GuiGraphics g, float x) {
        Matrix4f m = g.pose().last().pose();
        return snap(x, m.m00(), m.m30());
    }

    static float snapY(GuiGraphics g, float y) {
        Matrix4f m = g.pose().last().pose();
        return snap(y, m.m11(), m.m31());
    }

    private static float snap(float v, float scale, float shift) {
        double s = Math.max(1, Minecraft.getInstance().getWindow().getGuiScale());
        return scale == 0 ? v : v + ((float) (Math.round((scale * v + shift) * s) / s) - (scale * v + shift)) / scale;
    }

    /** Text aligned on {@code x}, the middle of its capitals on {@code cy} (nothing below an opacity of 4: Minecraft would draw it opaque). */
    static void text(GuiGraphics g, Font font, String s, ResourceLocation f, float x, float cy, int argb, int align) {
        if (argb >>> 24 < 4) {
            return;
        }
        Component c = Ui.lit(s, f);
        float w = align == LEFT ? 0 : font.getSplitter().stringWidth(c);
        Matrix4f m = g.pose().last().pose();
        g.pose().pushPose();
        g.pose().translate(snap(align == LEFT ? x : align == CENTRE ? x - w / 2 : x - w, m.m00(), m.m30()), snap(cy - middle(f), m.m11(), m.m31()), 0);
        g.drawString(font, c, 0, 0, argb, false);
        g.pose().popPose();
    }

    /** Une ligne d'un texte déjà coupé ({@code Font.split}), dans la police {@code f}. */
    static void line(GuiGraphics g, Font font, FormattedCharSequence s, ResourceLocation f, float x, float cy, int argb) {
        Matrix4f m = g.pose().last().pose();
        g.pose().pushPose();
        g.pose().translate(snap(x, m.m00(), m.m30()), snap(cy - middle(f), m.m11(), m.m31()), 0);
        g.drawString(font, s, 0, 0, argb, false);
        g.pose().popPose();
    }

    /** Spaced capitals, aligned like {@link #text}; returns their width. */
    static float caps(GuiGraphics g, Font font, String s, ResourceLocation f, float x, float cy, float spacing, int argb, int align) {
        String up = s.toUpperCase(Locale.ROOT);
        float w = capsWidth(font, up, f, spacing);
        float cx = align == LEFT ? x : align == CENTRE ? x - w / 2 : x - w;
        for (int i = 0; i < up.length(); i = up.offsetByCodePoints(i, 1)) {
            String ch = new String(Character.toChars(up.codePointAt(i)));
            text(g, font, ch, f, cx, cy, argb, LEFT);
            cx += font.getSplitter().stringWidth(Ui.lit(ch, f)) + spacing;
        }
        return w;
    }

    static float capsWidth(Font font, String s, ResourceLocation f, float spacing) {
        String up = s.toUpperCase(Locale.ROOT);
        float w = 0;
        for (int i = 0; i < up.length(); i = up.offsetByCodePoints(i, 1)) {
            w += font.getSplitter().stringWidth(Ui.lit(new String(Character.toChars(up.codePointAt(i))), f)) + spacing;
        }
        return Math.max(0, w - spacing);
    }

    static float width(Font font, String s, ResourceLocation f) {
        return font.width(Ui.lit(s, f));
    }
}
