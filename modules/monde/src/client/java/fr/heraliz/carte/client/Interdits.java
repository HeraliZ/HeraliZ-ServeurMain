package fr.heraliz.carte.client;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.GameRenderer;
import org.joml.Matrix4f;

import javax.annotation.Nullable;
import java.util.Arrays;

/**
 * Où l'on ne construit pas, sur la carte (24/12, choix du propriétaire) : contour rouge et léger voile des villes et des grands lieux ; maisons isolées, routes
 * et rails en trait fin, seulement de près. Le tracé est calculé une fois, sur un fil à part ({@link #tracer}), puis gardé dans la carte graphique : en se
 * déplaçant, rien n'est refait ; en zoomant, seulement l'épaisseur des traits.
 */
final class Interdits {
    private Interdits() {
    }

    private static final int VOILE = 0x28C23A26, GROS = 0xFFE84A34, FIN = 0xB4F06850;
    private static final int GRAND_LIEU = 2;

    /** Rectangles du voile et segments des deux contours, en cases : x0, y0, x1, y1 à la suite. */
    record Trace(int[] voile, int[] gros, int[] fins) {
    }

    /** Suite d'entiers qui grandit. */
    private static final class Suite {
        int[] t = new int[4096];
        int n;

        void quatre(int a, int b, int c, int d) {
            if (n + 4 > t.length) t = Arrays.copyOf(t, t.length * 2);
            t[n++] = a;
            t[n++] = b;
            t[n++] = c;
            t[n++] = d;
        }

        int[] fini() {
            return Arrays.copyOf(t, n);
        }
    }

    /** 1 : bord d'un grand lieu ; 2 : trait fin ; 0 : rien. */
    private static int bord(byte a, byte b) {
        if ((a == GRAND_LIEU) != (b == GRAND_LIEU)) return 1;
        return a != b ? 2 : 0;
    }

    static Trace tracer(byte[] c, int l, int h) {
        Suite voile = new Suite(), gros = new Suite(), fins = new Suite();
        // voile : suites de cases d'une ligne, prolongées vers le bas tant que la ligne suivante a la même
        int[] debuts = new int[l];
        Arrays.fill(debuts, -1);
        int[] fins0 = new int[l];
        for (int j = 0; j <= h; j++) {
            for (int i = 0; i < l; ) {
                int i1 = i;
                if (j < h) while (i1 < l && c[j * l + i1] == GRAND_LIEU) i1++;
                // suite ouverte au-dessus qui commence ici et ne continue pas pareil : fermée
                if (debuts[i] >= 0 && (i1 == i || fins0[i] != i1)) {
                    voile.quatre(i, debuts[i], fins0[i], j);
                    debuts[i] = -1;
                }
                if (i1 > i) {
                    if (debuts[i] < 0) {
                        debuts[i] = j;
                        fins0[i] = i1;
                    }
                    for (int k = i + 1; k < i1; k++) {
                        if (debuts[k] >= 0) {
                            voile.quatre(k, debuts[k], fins0[k], j);
                            debuts[k] = -1;
                        }
                    }
                    i = i1;
                } else i++;
            }
        }
        for (int i = 1; i < l; i++) {
            for (int j = 0, d = 0, genre = 0; j <= h; j++) {
                int b = j < h ? bord(c[j * l + i - 1], c[j * l + i]) : 0;
                if (b == genre) continue;
                if (genre != 0) (genre == 1 ? gros : fins).quatre(i, d, i, j);
                genre = b;
                d = j;
            }
        }
        for (int j = 1; j < h; j++) {
            for (int i = 0, d = 0, genre = 0; i <= l; i++) {
                int b = i < l ? bord(c[(j - 1) * l + i], c[j * l + i]) : 0;
                if (b == genre) continue;
                if (genre != 0) (genre == 1 ? gros : fins).quatre(d, j, i, j);
                genre = b;
                d = i;
            }
        }
        return new Trace(voile.fini(), gros.fini(), fins.fini());
    }

    @Nullable
    private static Trace envoye;
    @Nullable
    private static VertexBuffer voile, gros, fins;
    private static float epaisseurGros, epaisseurFins;

    /** (x0, y0) : point de l'écran du coin nord-ouest du masque ; caseEcran : côté d'une case à l'écran ; unPixel : un point de la fenêtre ; opacité des traits fins. */
    static void dessiner(GuiGraphics g, Trace t, float x0, float y0, float caseEcran, float unPixel, float opaciteFins) {
        g.flush();
        if (envoye != t) {
            fermer();
            envoye = t;
            voile = envoyer(null, t.voile(), 0f, VOILE);
        }
        float eg = 1f / caseEcran, ef = 1.5f * unPixel / caseEcran;
        if (gros == null || Math.abs(eg - epaisseurGros) > epaisseurGros * 0.01f) gros = envoyer(gros, t.gros(), epaisseurGros = eg, GROS);
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        Matrix4f m = new Matrix4f(RenderSystem.getModelViewMatrix()).mul(g.pose().last().pose()).translate(x0, y0, 0f).scale(caseEcran, caseEcran, 1f);
        poser(voile, m);
        if (opaciteFins > 0.02f) {
            if (fins == null || Math.abs(ef - epaisseurFins) > epaisseurFins * 0.01f) fins = envoyer(fins, t.fins(), epaisseurFins = ef, FIN);
            RenderSystem.setShaderColor(1f, 1f, 1f, opaciteFins);
            poser(fins, m);
            RenderSystem.setShaderColor(1f, 1f, 1f, 1f);
        }
        poser(gros, m);
        VertexBuffer.unbind();
    }

    private static void poser(@Nullable VertexBuffer v, Matrix4f m) {
        if (v == null) return;
        v.bind();
        v.drawWithShader(m, RenderSystem.getProjectionMatrix(), GameRenderer.getPositionColorShader());
    }

    /** Rectangles élargis de la moitié de l'épaisseur (0 : tels quels), dans la carte graphique. */
    @Nullable
    private static VertexBuffer envoyer(@Nullable VertexBuffer v, int[] r, float epaisseur, int argb) {
        if (r.length == 0) return v;
        if (v == null) v = new VertexBuffer(VertexBuffer.Usage.DYNAMIC);
        BufferBuilder b = Tesselator.getInstance().getBuilder();
        b.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_COLOR);
        float e = epaisseur / 2f;
        int a = argb >>> 24, ro = argb >> 16 & 0xFF, ve = argb >> 8 & 0xFF, bl = argb & 0xFF;
        for (int i = 0; i < r.length; i += 4) {
            float x0 = r[i] - e, y0 = r[i + 1] - e, x1 = r[i + 2] + e, y1 = r[i + 3] + e;
            b.vertex(x0, y1, 0).color(ro, ve, bl, a).endVertex();
            b.vertex(x1, y1, 0).color(ro, ve, bl, a).endVertex();
            b.vertex(x1, y0, 0).color(ro, ve, bl, a).endVertex();
            b.vertex(x0, y0, 0).color(ro, ve, bl, a).endVertex();
        }
        v.bind();
        v.upload(b.end());
        VertexBuffer.unbind();
        return v;
    }

    /** Fermeture de la carte : rendu à la carte graphique. */
    static void fermer() {
        for (VertexBuffer v : new VertexBuffer[]{voile, gros, fins}) if (v != null) v.close();
        voile = gros = fins = null;
        envoye = null;
    }
}
