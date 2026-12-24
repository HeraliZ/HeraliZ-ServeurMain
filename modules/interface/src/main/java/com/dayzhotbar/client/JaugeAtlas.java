package com.dayzhotbar.client;

import com.dayzhotbar.DayzHotbar;
import com.mojang.blaze3d.platform.GlStateManager;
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
 * Les cellules de {@link JaugeArt} dans une texture par échelle d'interface, dessinées d'un seul envoi, teintées. Comme
 * {@link ChalkAtlas} : chaque échelle est peinte une fois, en arrière-plan, et gardée ; en attendant, celle d'avant sert.
 */
final class JaugeAtlas {
    private static final int GARDEES = 6;

    private record Peinte(JaugeArt art, ResourceLocation id) {
    }

    private final List<Peinte> peintes = new ArrayList<>(GARDEES);
    private int nombre;
    private JaugeArt enCours;
    private Peinte p;
    private BufferBuilder tampon;
    private Matrix4f pose;

    void commencer(GuiGraphics g, float echelle, float k) {
        if (p == null || p.art.scale != echelle || p.art.k != k) choisir(echelle, k);
        g.flush();
        RenderSystem.enableBlend();
        // mêmes couleurs que le mélange habituel ; l'opacité s'ajoute, pour être juste aussi dans une image gardée
        RenderSystem.blendFuncSeparate(GlStateManager.SourceFactor.SRC_ALPHA, GlStateManager.DestFactor.ONE_MINUS_SRC_ALPHA,
                GlStateManager.SourceFactor.ONE, GlStateManager.DestFactor.ONE_MINUS_SRC_ALPHA);
        RenderSystem.setShader(GameRenderer::getPositionTexColorShader);
        RenderSystem.setShaderTexture(0, p.id);
        tampon = Tesselator.getInstance().getBuilder();
        tampon.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX_COLOR);
        pose = g.pose().last().pose();
    }

    /** Une cellule entière ; {@code x}, {@code y} : coin haut gauche de la jauge (sans inclinaison). */
    void entiere(int cellule, float x, float y, int couleur) {
        bande(cellule, x, y, -JaugeArt.MARGE, JaugeArt.LARGEUR + JaugeArt.MARGE, -JaugeArt.MARGE, JaugeArt.HAUTEUR + JaugeArt.MARGE, couleur);
    }

    /**
     * Le morceau d'une cellule entre deux coupes penchées comme les cases ({@code de} à {@code a}, depuis la gauche de la jauge) et
     * deux hauteurs ({@code h0} à {@code h1}, depuis son haut).
     */
    void bande(int cellule, float x, float y, float de, float a, float h0, float h1, int couleur) {
        JaugeArt art = p.art;
        float e = art.scale, cx = Math.round((x - art.origine) * e) / e, cy = Math.round((y - JaugeArt.MARGE) * e) / e;
        float haut = JaugeArt.MARGE + h0, bas = JaugeArt.MARGE + h1, milieu = art.hauteur / 2f;
        float ph = art.k * (milieu - haut), pb = art.k * (milieu - bas), g = art.origine + de, d = art.origine + a;
        float lu = 1f / art.largeur, lv = 1f / (art.hauteur * JaugeArt.CELLULES), v = cellule * art.hauteur;
        int al = couleur >>> 24, r = couleur >> 16 & 0xFF, ve = couleur >> 8 & 0xFF, b = couleur & 0xFF;
        sommet(cx + g + ph, cy + haut, (g + ph) * lu, (v + haut) * lv, r, ve, b, al);
        sommet(cx + g + pb, cy + bas, (g + pb) * lu, (v + bas) * lv, r, ve, b, al);
        sommet(cx + d + pb, cy + bas, (d + pb) * lu, (v + bas) * lv, r, ve, b, al);
        sommet(cx + d + ph, cy + haut, (d + ph) * lu, (v + haut) * lv, r, ve, b, al);
    }

    /** Un signe (cœur, boîte), centré à {@code x} et sur le milieu de la jauge de haut {@code y}, sans inclinaison. */
    void signe(int cellule, float x, float y, int couleur) {
        JaugeArt art = p.art;
        float e = art.scale, r = JaugeArt.MARGE, cx = Math.round((x - art.origine) * e) / e, cy = Math.round((y - JaugeArt.MARGE) * e) / e;
        float g = art.origine - r, d = art.origine + r, lu = 1f / art.largeur, v0 = cellule / (float) JaugeArt.CELLULES, v1 = (cellule + 1) / (float) JaugeArt.CELLULES;
        int al = couleur >>> 24, ro = couleur >> 16 & 0xFF, ve = couleur >> 8 & 0xFF, b = couleur & 0xFF;
        sommet(cx + g, cy, g * lu, v0, ro, ve, b, al);
        sommet(cx + g, cy + art.hauteur, g * lu, v1, ro, ve, b, al);
        sommet(cx + d, cy + art.hauteur, d * lu, v1, ro, ve, b, al);
        sommet(cx + d, cy, d * lu, v0, ro, ve, b, al);
    }

    private void sommet(float x, float y, float u, float v, int r, int g, int b, int a) {
        tampon.vertex(pose, x, y, 0).uv(u, v).color(r, g, b, a).endVertex();
    }

    void finir() {
        BufferUploader.drawWithShader(tampon.end());
        RenderSystem.defaultBlendFunc();
    }

    /** Les cellules qui servent : un autre objet quand l'échelle change, ou quand les siennes viennent d'être peintes. */
    Object cellules() {
        return p;
    }

    private void choisir(float echelle, float k) {
        for (int i = 0; i < peintes.size(); i++) {
            Peinte q = peintes.get(i);
            if (q.art.scale == echelle && q.art.k == k) {
                p = q;
                return;
            }
        }
        if (p == null) {
            JaugeArt premier = new JaugeArt(echelle, k);
            installer(premier, peindre(premier));
        } else if (enCours == null || enCours.scale != echelle || enCours.k != k) {
            JaugeArt suivant = new JaugeArt(echelle, k);
            enCours = suivant;
            Util.backgroundExecutor().execute(() -> {
                NativeImage image = peindre(suivant);
                Minecraft.getInstance().execute(() -> installer(suivant, image));
            });
        }
    }

    /** Fil d'affichage : envoie les cellules peintes, et s'en sert dès maintenant. */
    private void installer(JaugeArt art, NativeImage image) {
        if (enCours == art) enCours = null;
        if (peintes.size() >= GARDEES) Minecraft.getInstance().getTextureManager().release(peintes.remove(0).id);
        ResourceLocation id = new ResourceLocation(DayzHotbar.MOD_ID, "jauges_craie_" + nombre++);
        Minecraft.getInstance().getTextureManager().register(id, new DynamicTexture(image));
        p = new Peinte(art, id);
        peintes.add(p);
    }

    /** N'importe quel fil : aucun appel graphique. */
    private static NativeImage peindre(JaugeArt art) {
        int l = art.pixelsX(), h = art.pixelsY();
        NativeImage image = new NativeImage(l, h * JaugeArt.CELLULES, true);
        for (int c = 0; c < JaugeArt.CELLULES; c++) {
            Chalk craie = art.paint(c);
            for (int y = 0; y < h; y++) {
                for (int x = 0; x < l; x++) {
                    // blanc partout, même sans opacité : aucun bord sombre
                    image.setPixelRGBA(x, c * h + y, Math.round(Math.max(0, Math.min(1, craie.alpha[y * l + x])) * 255) << 24 | 0xFFFFFF);
                }
            }
        }
        return image;
    }
}
