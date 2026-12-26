package fr.heraliz.airstrike.client.render;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.airstrike.client.model.ModModels;
import fr.heraliz.noyau.api.Sols;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix3f;
import org.joml.Matrix4f;

/**
 * Ombre d'un appareil qui passe bas : sa silhouette ({@code modules/monde/outils/aeronefs/ombres.py}) posée sur une petite grille qui suit le relief,
 * plus pâle et plus large quand il est haut. Trop haut, hors de vue ou de nuit : une comparaison, aucune lecture du monde.
 */
public final class OmbreAuSol {
    /** Images et demi-côtés de leur carré, en blocs (les mêmes que dans ombres.py). */
    public static final int JET = 0, CARGO = 1, HELICO = 2;
    private static final ResourceLocation[] IMAGES = {ModModels.texture("shadow_attack_jet"), ModModels.texture("shadow_cargo_plane"), ModModels.texture("shadow_helicopter")};
    private static final float[] DEMI = {10.2f, 22.3f, 9.2f};
    private static final int N = 6;
    private static final float[] X = new float[(N + 1) * (N + 1)], Y = new float[X.length], Z = new float[X.length];

    private OmbreAuSol() {
    }

    /** {@code plafond} : hauteur au-dessus du sol où l'ombre disparaît ; {@code ciel} : clarté du jour (0,15 la nuit, 1 à midi). */
    public static void dessiner(int quoi, double px, double py, double pz, double lacet, double roulis, double plafond, float force, float ciel, PoseStack ps,
                                MultiBufferSource buffers, Vec3 cam, Frustum frustum) {
        if (ciel < 0.2f || (px - cam.x) * (px - cam.x) + (pz - cam.z) * (pz - cam.z) > 140 * 140) return;
        ClientLevel level = Minecraft.getInstance().level;
        int sol = level.getHeight(Heightmap.Types.MOTION_BLOCKING, Mth.floor(px), Mth.floor(pz));
        double alt = py - sol;
        if (alt < 0 || alt > plafond) return;
        float a = (float) (force * Mth.clamp((plafond - alt) / (plafond * 0.6), 0, 1)) * (ciel - 0.15f) / 0.85f;
        if (a < 0.03f) return;
        float demi = DEMI[quoi] * (float) (1.0 + alt / 140.0);
        if (!frustum.isVisible(new AABB(px - demi, sol - 2, pz - demi, px + demi, sol + 4, pz + demi))) return;
        double t = Math.toRadians(180.0 - lacet);
        float cos = (float) Math.cos(t), sin = (float) Math.sin(t);
        float hx = demi * (float) Math.max(0.3, Math.abs(Math.cos(Math.toRadians(roulis))));     // penché, l'ombre est plus étroite
        for (int j = 0, k = 0; j <= N; j++) {
            for (int i = 0; i <= N; i++, k++) {
                float lx = (-1f + 2f * i / N) * hx, lz = (-1f + 2f * j / N) * demi;
                float x = (float) px + lx * cos + lz * sin, z = (float) pz - lx * sin + lz * cos;
                int bx = Mth.floor(x), bz = Mth.floor(z);
                X[k] = x;
                Z[k] = z;
                Y[k] = (float) Sols.dessus(level, bx, level.getHeight(Heightmap.Types.MOTION_BLOCKING, bx, bz), bz) + 0.02f;
            }
        }
        VertexConsumer vc = buffers.getBuffer(RenderType.entityShadow(IMAGES[quoi]));
        Matrix4f m = ps.last().pose();
        Matrix3f nm = ps.last().normal();
        // même sens que les ombres de Minecraft : ce dessin écarte les faces vues de dessous
        for (int j = 0; j < N; j++) {
            for (int i = 0; i < N; i++) {
                for (int v = 0; v < 4; v++) {
                    int ci = i + (v >= 2 ? 1 : 0), cj = j + (v == 1 || v == 2 ? 1 : 0), k = cj * (N + 1) + ci;
                    vc.vertex(m, (float) (X[k] - cam.x), (float) (Y[k] - cam.y), (float) (Z[k] - cam.z)).color(1f, 1f, 1f, a).uv(ci / (float) N, cj / (float) N)
                            .overlayCoords(OverlayTexture.NO_OVERLAY).uv2(LightTexture.FULL_BRIGHT).normal(nm, 0, 1, 0).endVertex();
                }
            }
        }
    }
}
