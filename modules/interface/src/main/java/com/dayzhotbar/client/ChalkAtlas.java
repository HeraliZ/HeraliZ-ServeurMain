package com.dayzhotbar.client;

import com.dayzhotbar.DayzHotbar;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.client.renderer.texture.DynamicTexture;
import net.minecraft.resources.ResourceLocation;
import org.joml.Matrix4f;

import java.util.ArrayList;
import java.util.List;

/**
 * The {@link SlotArt} cells in one texture per GUI scale (and slant), drawn tinted, one texel per screen pixel.
 * <p>23/12 : peindre les cellules prend 10 à 80 ms (140 la première fois). C'était fait sur le fil d'affichage à chaque
 * changement d'échelle, donc deux fois par corps fouillé (l'écran de fouille baisse l'échelle d'interface puis la rend) :
 * l'image sautait. Chaque échelle est maintenant peinte une seule fois et gardée, en arrière-plan ; le temps qu'elle
 * arrive (quelques images), la barre est dessinée avec l'échelle d'avant.
 */
final class ChalkAtlas {
    private static final int COLUMNS = 8;
    /** Échelles gardées (2 Mo chacune au plus) ; la plus ancienne est rendue au-delà. */
    private static final int KEPT = 6;

    /** The cells painted for one scale and slant, and their texture. */
    private record Painted(SlotArt art, int width, int height, ResourceLocation id) {
    }

    private final List<Painted> painted = new ArrayList<>(KEPT);
    private int count;
    /** Cells being painted in the background, null if none. */
    private SlotArt pending;
    private SlotArt art;
    private ResourceLocation texture;
    private int textureWidth;
    private int textureHeight;
    private BufferBuilder buffer;
    private Matrix4f pose;

    /** Starts a batch of cells. */
    SlotArt begin(GuiGraphics g, float guiScale, float k) {
        if (art == null || art.scale != guiScale || art.k != k) {
            choose(guiScale, k);
        }
        g.flush();
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        RenderSystem.setShader(GameRenderer::getPositionTexColorShader);
        RenderSystem.setShaderTexture(0, texture);
        buffer = Tesselator.getInstance().getBuilder();
        buffer.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX_COLOR);
        pose = g.pose().last().pose();
        return art;
    }

    /** Draws a cell over the slot whose unslanted rectangle starts at (slotX, top), in GUI pixels. */
    void draw(int cell, float slotX, float top, int color) {
        float x0 = snap(slotX - art.slotX);
        float y0 = snap(top - SlotArt.MARGIN);
        float x1 = x0 + art.cellWidth;
        float y1 = y0 + art.cellHeight;
        float u0 = cell % COLUMNS * art.cellPixelsX() / (float) textureWidth;
        float v0 = cell / COLUMNS * art.cellPixelsY() / (float) textureHeight;
        float u1 = u0 + art.cellPixelsX() / (float) textureWidth;
        float v1 = v0 + art.cellPixelsY() / (float) textureHeight;
        int a = color >>> 24;
        int r = color >> 16 & 0xFF;
        int g = color >> 8 & 0xFF;
        int b = color & 0xFF;
        buffer.vertex(pose, x0, y0, 0).uv(u0, v0).color(r, g, b, a).endVertex();
        buffer.vertex(pose, x0, y1, 0).uv(u0, v1).color(r, g, b, a).endVertex();
        buffer.vertex(pose, x1, y1, 0).uv(u1, v1).color(r, g, b, a).endVertex();
        buffer.vertex(pose, x1, y0, 0).uv(u1, v0).color(r, g, b, a).endVertex();
    }

    void end() {
        BufferUploader.drawWithShader(buffer.end());
    }

    private float snap(float v) {
        return Math.round(v * art.scale) / art.scale;
    }

    /** Atlas already painted for this scale, or painted now (first one) or in the background (the current one meanwhile). */
    private void choose(float guiScale, float k) {
        for (int i = 0; i < painted.size(); i++) {
            Painted p = painted.get(i);
            if (p.art.scale == guiScale && p.art.k == k) {
                use(p);
                return;
            }
        }
        if (art == null) {
            SlotArt first = new SlotArt(guiScale, k);
            install(first, paint(first));
            return;
        }
        if (pending != null && pending.scale == guiScale && pending.k == k) {
            return;
        }
        SlotArt next = new SlotArt(guiScale, k);
        pending = next;
        Util.backgroundExecutor().execute(() -> {
            NativeImage image = paint(next);
            Minecraft.getInstance().execute(() -> install(next, image));
        });
    }

    private void use(Painted p) {
        art = p.art;
        texture = p.id;
        textureWidth = p.width;
        textureHeight = p.height;
    }

    /** Render thread: uploads the painted cells and draws with them from now on. */
    private void install(SlotArt done, NativeImage image) {
        if (pending == done) {
            pending = null;
        }
        if (painted.size() >= KEPT) {
            Minecraft.getInstance().getTextureManager().release(painted.remove(0).id);
        }
        ResourceLocation id = new ResourceLocation(DayzHotbar.MOD_ID, "hotbar_chalk_" + count++);
        Painted p = new Painted(done, image.getWidth(), image.getHeight(), id);
        Minecraft.getInstance().getTextureManager().register(id, new DynamicTexture(image));
        painted.add(p);
        use(p);
    }

    /** The cells of an atlas (any thread: no graphics call). */
    private static NativeImage paint(SlotArt art) {
        int cellX = art.cellPixelsX();
        int cellY = art.cellPixelsY();
        NativeImage image = new NativeImage(cellX * COLUMNS, cellY * ((SlotArt.CELLS + COLUMNS - 1) / COLUMNS), true);
        for (int cell = 0; cell < SlotArt.CELLS; cell++) {
            Chalk chalk = art.paint(cell);
            int ox = cell % COLUMNS * cellX;
            int oy = cell / COLUMNS * cellY;
            for (int y = 0; y < chalk.height; y++) {
                for (int x = 0; x < chalk.width; x++) {
                    int a = Math.round(chalk.alpha[y * chalk.width + x] * 255);
                    if (a > 0) {
                        image.setPixelRGBA(ox + x, oy + y, a << 24 | 0xFFFFFF);
                    }
                }
            }
        }
        return image;
    }
}
