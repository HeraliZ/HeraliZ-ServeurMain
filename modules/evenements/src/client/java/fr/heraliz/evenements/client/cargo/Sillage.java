package fr.heraliz.evenements.client.cargo;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.Tesselator;
import com.mojang.blaze3d.vertex.VertexFormat;
import fr.heraliz.evenements.HeralizEvenements;
import fr.heraliz.evenements.cargo.Coque;
import fr.heraliz.evenements.cargo.Trajet;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.GameRenderer;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;

/**
 * L'écume du cargo en route : la vague d'étrave ouverte en V le long de la coque et la traînée de l'hélice, posées sur la mer là où il est passé (calculées d'après son trajet, rien n'est
 * gardé). Une centaine de rectangles, une image ; à l'ancre, rien.
 */
final class Sillage {
    private Sillage() {
    }

    private static final ResourceLocation ECUME = new ResourceLocation(HeralizEvenements.MODID, "textures/cargo/ecume.png");
    private static final int PAS = 22;
    private static final Trajet.Place Q = new Trajet.Place();
    private static final double[] X = new double[PAS + 1], Z = new double[PAS + 1], NX = new double[PAS + 1], NZ = new double[PAS + 1];

    static void dessiner(PoseStack ps, Camera camera, Trajet t, double temps, double distance) {
        if (distance > 190) return;
        t.place(temps, Q);
        float force = (float) Math.min(1, Q.vitesse / .2);
        if (force < .04f) return;
        Vec3 cam = camera.getPosition();
        double y = Coque.NIVEAU - .075 - cam.y;
        if (y > 0) return;                                            // vu du dessous : rien
        float lum = clarte();
        RenderSystem.setShader(GameRenderer::getPositionTexColorShader);
        RenderSystem.setShaderTexture(0, ECUME);
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        RenderSystem.enableDepthTest();
        RenderSystem.depthMask(false);
        RenderSystem.disableCull();
        Matrix4f m = ps.last().pose();
        BufferBuilder b = Tesselator.getInstance().getBuilder();
        b.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX_COLOR);
        double v = Math.max(.05, Q.vitesse), s0 = temps * .012;
        // étrave : deux branches le long de la coque, qui s'écartent et s'éteignent
        double c = Math.cos(Math.toRadians(Q.cap)), s = Math.sin(Math.toRadians(Q.cap));
        for (int cote = -1; cote <= 1; cote += 2) {
            for (int i = 0; i < 14; i++) {
                double a0 = 52.5 - i * 6, a1 = a0 - 6;
                bande(b, m, cam, y, c, s, a0, bord(a0) * cote, (bord(a0) + 1.1 + i * .22) * cote, alpha(i, 14) * force, a1, bord(a1) * cote, (bord(a1) + 1.1 + (i + 1) * .22) * cote,
                        alpha(i + 1, 14) * force, lum, s0);
            }
        }
        // traînée : là où la poupe est passée
        for (int i = 0; i <= PAS; i++) {
            t.place(temps - i * 5 / v, Q);
            double k = Math.cos(Math.toRadians(Q.cap)), q = Math.sin(Math.toRadians(Q.cap));
            X[i] = Q.x - k * 52;
            Z[i] = Q.z - q * 52;
            NX[i] = -q;
            NZ[i] = k;
        }
        for (int i = 0; i < PAS; i++) {
            float a0 = (1 - (float) i / PAS) * .75f * force, a1 = (1 - (float) (i + 1) / PAS) * .75f * force;
            double w0 = 3.4 + i * .32, w1 = 3.4 + (i + 1) * .32;
            for (int cote = -1; cote <= 1; cote += 2) {
                float u = (float) (i * .42), u1 = (float) ((i + 1) * .42);
                sommet(b, m, X[i] - cam.x, y, Z[i] - cam.z, u, .5f, a0, lum);
                sommet(b, m, X[i] + NX[i] * w0 * cote - cam.x, y, Z[i] + NZ[i] * w0 * cote - cam.z, u, .5f + .5f * cote, 0, lum);
                sommet(b, m, X[i + 1] + NX[i + 1] * w1 * cote - cam.x, y, Z[i + 1] + NZ[i + 1] * w1 * cote - cam.z, u1, .5f + .5f * cote, 0, lum);
                sommet(b, m, X[i + 1] - cam.x, y, Z[i + 1] - cam.z, u1, .5f, a1, lum);
            }
        }
        BufferUploader.drawWithShader(b.end());
        RenderSystem.enableCull();
        RenderSystem.depthMask(true);
        RenderSystem.disableBlend();
    }

    private static float alpha(int i, int n) {
        return i == 0 ? .35f : .9f * (1 - (float) i / n);
    }

    /** Demi-largeur de la coque à la flottaison. */
    private static double bord(double x) {
        double k = x > 25 ? (x - 25) / 29 : 0;
        return x < -52 ? 0 : 8.5 * (1 - Math.pow(Math.min(1, k), 2.0));
    }

    private static void bande(BufferBuilder b, Matrix4f m, Vec3 cam, double y, double c, double s, double a0, double p0, double q0, float t0, double a1, double p1, double q1, float t1, float lum,
                              double defile) {
        float u0 = (float) (a0 * .09 - defile), u1 = (float) (a1 * .09 - defile);
        point(b, m, cam, y, c, s, a0, p0, u0, .5f, t0, lum);
        point(b, m, cam, y, c, s, a0, q0, u0, 1, 0, lum);
        point(b, m, cam, y, c, s, a1, q1, u1, 1, 0, lum);
        point(b, m, cam, y, c, s, a1, p1, u1, .5f, t1, lum);
    }

    private static void point(BufferBuilder b, Matrix4f m, Vec3 cam, double y, double c, double s, double a, double p, float u, float v, float alpha, float lum) {
        Trajet.Place q = Q;
        sommet(b, m, q.x + a * c - p * s - cam.x, y, q.z + a * s + p * c - cam.z, u, v, alpha, lum);
    }

    private static void sommet(BufferBuilder b, Matrix4f m, double x, double y, double z, float u, float v, float a, float lum) {
        b.vertex(m, (float) x, (float) y, (float) z).uv(u, v).color(lum * .97f, lum, lum, Math.max(0, Math.min(1, a))).endVertex();
    }

    /** Clarté du jour (l'écume n'est pas éclairée par la carte de lumière). */
    private static float clarte() {
        Minecraft mc = Minecraft.getInstance();
        return mc.level == null ? 1 : .12f + .82f * mc.level.getSkyDarken(1f);
    }
}
