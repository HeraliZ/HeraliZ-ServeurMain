package com.dayzhotbar.client;

import com.dayzhotbar.DayzHotbar;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.resources.ResourceLocation;
import org.joml.Matrix4f;

/**
 * L'image de la vie, de la nourriture et de la barre d'objets (24/12) : un point de l'image = un pixel de l'interface, comme dans Minecraft. Dessins à nous,
 * écrits par {@code modules/interface/outils/hud_pixels.py}. Tout ce qui est posé entre {@link #debut} et {@link #fin} part d'un seul envoi.
 */
final class Pixels {
    static final ResourceLocation IMAGE = new ResourceLocation(DayzHotbar.MOD_ID, "textures/gui/hud.png");
    private static final float LARGEUR = 256f, HAUTEUR = 64f;
    private static BufferBuilder tampon;
    private static Matrix4f pose;

    private Pixels() {
    }

    static void debut(GuiGraphics g) {
        g.flush();
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        RenderSystem.setShader(GameRenderer::getPositionTexColorShader);
        RenderSystem.setShaderTexture(0, IMAGE);
        tampon = Tesselator.getInstance().getBuilder();
        tampon.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX_COLOR);
        pose = g.pose().last().pose();
    }

    static void fin() {
        BufferUploader.drawWithShader(tampon.end());
    }

    /** Le morceau (u, v, w, h) de l'image, posé en (x, y). */
    static void poser(int x, int y, int u, int v, int w, int h) {
        poser(x, y, u, v, w, h, 0xFFFFFFFF);
    }

    static void poser(int x, int y, int u, int v, int w, int h, int argb) {
        quad(x, y, x + w, y + h, u / LARGEUR, v / HAUTEUR, (u + w) / LARGEUR, (v + h) / HAUTEUR, argb);
    }

    /** Un aplat de couleur (le point plein du premier numéro). */
    static void aplat(int x0, int y0, int x1, int y1, int argb) {
        quad(x0, y0, x1, y1, 100.5f / LARGEUR, 9.5f / HAUTEUR, 100.5f / LARGEUR, 9.5f / HAUTEUR, argb);
    }

    /** Un aplat penché comme les cases de la barre d'objets, autour de la hauteur {@code axe} ; {@code haut} et {@code bas} : ses deux couleurs (dégradé). */
    static void penche(float x0, float y0, float x1, float y1, float pente, float axe, int haut, int bas) {
        float u = 100.5f / LARGEUR, v = 9.5f / HAUTEUR, dh = pente * (axe - y0), db = pente * (axe - y1);
        sommet(x0 + db, y1, u, v, bas);
        sommet(x1 + db, y1, u, v, bas);
        sommet(x1 + dh, y0, u, v, haut);
        sommet(x0 + dh, y0, u, v, haut);
    }

    private static void sommet(float x, float y, float u, float v, int c) {
        tampon.vertex(pose, x, y, 0).uv(u, v).color(c >> 16 & 0xFF, c >> 8 & 0xFF, c & 0xFF, c >>> 24).endVertex();
    }

    private static void quad(float x0, float y0, float x1, float y1, float u0, float v0, float u1, float v1, int c) {
        int a = c >>> 24, r = c >> 16 & 0xFF, g = c >> 8 & 0xFF, b = c & 0xFF;
        tampon.vertex(pose, x0, y1, 0).uv(u0, v1).color(r, g, b, a).endVertex();
        tampon.vertex(pose, x1, y1, 0).uv(u1, v1).color(r, g, b, a).endVertex();
        tampon.vertex(pose, x1, y0, 0).uv(u1, v0).color(r, g, b, a).endVertex();
        tampon.vertex(pose, x0, y0, 0).uv(u0, v0).color(r, g, b, a).endVertex();
    }
}
