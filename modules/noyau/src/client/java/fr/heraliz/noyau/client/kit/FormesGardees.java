package fr.heraliz.noyau.client.kit;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.blaze3d.vertex.VertexFormat;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.RenderType;
import org.joml.Matrix4f;

/**
 * Icône de {@link Formes} qui ne bouge pas, gardée dans la carte graphique (24/12, images par seconde) : tracée une fois en
 * blanc par échelle d'interface, puis dessinée d'un coup, à la place et de la couleur voulues. Même dessin ; à chaque image il
 * ne reste ni sinus ni sommet à calculer (l'icône « s'allonger » en demandait 1 100 et 4 500). Fil de rendu seulement.
 */
public final class FormesGardees {
    /** Trace l'icône depuis (0, 0) avec les fonctions de {@link Formes}, en blanc opaque ; {@code px} : un pixel d'écran. */
    @FunctionalInterface
    public interface Trace {
        void tracer(VertexConsumer vc, Matrix4f m, float px);
    }

    private static final Matrix4f IDENTITE = new Matrix4f(), VUE = new Matrix4f();
    private final Trace trace;
    private VertexBuffer tampon;
    private float px = -1f;

    public FormesGardees(Trace trace) {
        this.trace = trace;
    }

    /** Dessine l'icône en (x, y), dans le repère courant de {@code g} ; ce qui y attendait d'être dessiné part d'abord. */
    public void dessiner(GuiGraphics g, float x, float y, int argb) {
        if ((argb >>> 24) == 0) return;
        g.flush();
        float p = Formes.pixel();
        if (tampon == null || p != px) tracer(p);
        float[] c = RenderSystem.getShaderColor();
        float r0 = c[0], v0 = c[1], b0 = c[2], a0 = c[3];
        RenderType type = RenderType.gui();
        type.setupRenderState();
        RenderSystem.setShaderColor((argb >> 16 & 255) / 255f * r0, (argb >> 8 & 255) / 255f * v0, (argb & 255) / 255f * b0, (argb >>> 24) / 255f * a0);
        VUE.set(RenderSystem.getModelViewMatrix()).mul(g.pose().last().pose()).translate(x, y, 0f);
        tampon.bind();
        tampon.drawWithShader(VUE, RenderSystem.getProjectionMatrix(), RenderSystem.getShader());
        VertexBuffer.unbind();
        RenderSystem.setShaderColor(r0, v0, b0, a0);
        type.clearRenderState();
    }

    /** Premier dessin, ou échelle d'interface changée : les bords adoucis font un pixel d'écran. */
    private void tracer(float p) {
        BufferBuilder b = Tesselator.getInstance().getBuilder();
        b.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR);
        trace.tracer(b, IDENTITE, p);
        if (tampon == null) tampon = new VertexBuffer(VertexBuffer.Usage.STATIC);
        tampon.bind();
        tampon.upload(b.end());
        VertexBuffer.unbind();
        px = p;
    }
}
