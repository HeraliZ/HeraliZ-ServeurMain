package fr.heraliz.noyau.client.kit;

import com.mojang.blaze3d.pipeline.TextureTarget;
import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.platform.Window;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.GameRenderer;
import org.joml.Matrix4f;
import org.lwjgl.opengl.GL30;

/**
 * Un morceau de HUD gardé dans une petite image (24/12) : ses formes et ses textes sont dessinés une fois, hors de l'écran, puis repris d'un seul rectangle
 * tant que rien n'a changé ({@link #refaire}). À chaque image du jeu, il ne reste ni forme à calculer ni lettre à chercher. Le même dessin au point près :
 * mêmes polices, même échelle, posé sur des points entiers de l'écran ({@link Formes#caler}).
 * <p>Le dessin part du coin haut gauche (0, 0) et n'emploie que {@link Formes}, {@link Pictogrammes} et {@link TexteHud} (une image collée par
 * {@code GuiGraphics.blit} écrirait mal son opacité ici). Fil de rendu seulement.
 */
public final class ImageGardee {
    private static final Matrix4f VUE = new Matrix4f();
    private final float largeur, hauteur;
    private final Consumer<GuiGraphics> dessin;
    private TextureTarget image;
    private VertexBuffer cadre;
    private double echelle;
    private boolean perimee = true;

    /** {@code largeur} et {@code hauteur} : place au plus, en unités d'interface. */
    public ImageGardee(float largeur, float hauteur, Consumer<GuiGraphics> dessin) {
        this.largeur = largeur;
        this.hauteur = hauteur;
        this.dessin = dessin;
    }

    /** Ce que montre le dessin a changé : il est refait la prochaine fois qu'on le pose. */
    public void refaire() {
        perimee = true;
    }

    /** Pose l'image, coin haut gauche en (x, y), à cette opacité (0..1) ; ce qui attendait dans {@code g} part d'abord. */
    public void poser(GuiGraphics g, float x, float y, float opacite) {
        if (opacite <= 0f) return;
        g.flush();
        double s = Minecraft.getInstance().getWindow().getGuiScale();
        if (perimee || s != echelle) peindre(s);
        RenderSystem.disableDepthTest();
        RenderSystem.enableBlend();
        // couleurs de l'image déjà multipliées par leur opacité
        RenderSystem.blendFuncSeparate(GlStateManager.SourceFactor.ONE, GlStateManager.DestFactor.ONE_MINUS_SRC_ALPHA,
                GlStateManager.SourceFactor.ONE, GlStateManager.DestFactor.ONE_MINUS_SRC_ALPHA);
        RenderSystem.setShaderTexture(0, image.getColorTextureId());
        RenderSystem.setShaderColor(opacite, opacite, opacite, opacite);
        VUE.set(RenderSystem.getModelViewMatrix()).mul(g.pose().last().pose()).translate(x, y, 0f);
        cadre.bind();
        cadre.drawWithShader(VUE, RenderSystem.getProjectionMatrix(), GameRenderer.getPositionTexShader());
        VertexBuffer.unbind();
        RenderSystem.setShaderColor(1f, 1f, 1f, 1f);
        RenderSystem.defaultBlendFunc();
        RenderSystem.enableDepthTest();
    }

    private void peindre(double s) {
        Minecraft mc = Minecraft.getInstance();
        Window w = mc.getWindow();
        int l = (int) Math.ceil(largeur * s), h = (int) Math.ceil(hauteur * s);
        int ecran = GlStateManager.getBoundFramebuffer();
        int vx = GlStateManager.Viewport.x(), vy = GlStateManager.Viewport.y(), vl = GlStateManager.Viewport.width(), vh = GlStateManager.Viewport.height();
        try {
            if (image == null) image = new TextureTarget(l, h, false, Minecraft.ON_OSX);
            else if (image.width != l || image.height != h) image.resize(l, h, Minecraft.ON_OSX);
            if (s != echelle) cadrer((float) (l / s), (float) (h / s));
            image.setClearColor(0f, 0f, 0f, 0f);
            image.clear(Minecraft.ON_OSX);
            image.bindWrite(false);
            // même projection et même fenêtre que l'interface (les lettres nettes en dépendent) : l'image en est le coin bas gauche
            RenderSystem.viewport(0, 0, w.getWidth(), w.getHeight());
            GuiGraphics g = new GuiGraphics(mc, mc.renderBuffers().bufferSource());
            g.pose().translate(0.0, (w.getHeight() - h) / s, 0.0);
            dessin.accept(g);
            g.flush();
            echelle = s;
            perimee = false;
        } finally {
            GlStateManager._glBindFramebuffer(GL30.GL_FRAMEBUFFER, ecran);
            RenderSystem.viewport(vx, vy, vl, vh);
        }
    }

    /** Le rectangle qui porte l'image (la première ligne d'une image de la carte graphique est celle du bas). */
    private void cadrer(float l, float h) {
        BufferBuilder b = Tesselator.getInstance().getBuilder();
        b.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX);
        b.vertex(0, 0, 0).uv(0f, 1f).endVertex();
        b.vertex(0, h, 0).uv(0f, 0f).endVertex();
        b.vertex(l, h, 0).uv(1f, 0f).endVertex();
        b.vertex(l, 0, 0).uv(1f, 1f).endVertex();
        if (cadre == null) cadre = new VertexBuffer(VertexBuffer.Usage.STATIC);
        cadre.bind();
        cadre.upload(b.end());
        VertexBuffer.unbind();
    }
}
