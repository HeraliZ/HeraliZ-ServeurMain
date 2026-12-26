package fr.heraliz.evenements.client.cargo;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.PoseStack;
import fr.heraliz.evenements.cargo.Coque;
import fr.heraliz.evenements.cargo.Trajet;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.util.Mth;
import net.minecraft.world.level.material.FogType;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;

/**
 * Dessine le cargo, en route comme à l'ancre : les mêmes tampons du GPU ({@link ModeleCargo}), une place et un cap. De loin (jusqu'à {@link #LOIN} blocs, bien au-delà de la distance de vue)
 * sa version simple (moins de 1 500 faces) ; de près, ses tronçons qui sont dans le champ ; ses intérieurs seulement quand on y est ou tout contre, leurs ouvertures bouchées sinon. Matière après le terrain plein (la mer se dessine par-dessus), verre et inscriptions après l'eau.
 */
final class CargoRendu {
    private CargoRendu() {
    }

    static ShaderInstance programme;
    /** Vu jusqu'à cette distance ; dans la brume du large d'ici là. */
    static final double LOIN = 640;
    private static final Trajet.Place P = new Trajet.Place();
    /** Le navire entier, dans son repère. */
    private static final float[] NAVIRE = {-55, -7, -9, 55, 24, 9};
    /** Coût du dernier dessin (ns) et nombre d'appels et de faces, lus par les essais. */
    static long cout;
    static int appels, faces;
    /** Distance de l'oeil au milieu du navire à la dernière image. */
    static double distance = 1e9;

    static void dessiner(PoseStack ps, Matrix4f proj, Camera camera, Frustum f, float partiel, boolean apresEau) {
        Trajet t = CargoClient.trajet();
        ModeleCargo m = CargoClient.modele();
        ShaderInstance sh = programme;
        if (t == null || m == null || !m.pret() || sh == null) return;
        double temps = CargoClient.temps(partiel);
        int etape = t.etape(temps);
        if (etape == Trajet.AVANT || etape == Trajet.FINI) return;
        t.place(temps, P);
        Vec3 cam = camera.getPosition();
        double dx = P.x - cam.x, dz = P.z - cam.z, d = Math.sqrt(dx * dx + dz * dz);
        distance = d;
        if (d > LOIN) return;
        if (d < 200 && !f.isVisible(new AABB(P.x - 57, Coque.NIVEAU - 8, P.z - 57, P.x + 57, Coque.NIVEAU + 34, P.z + 57))) return;
        long t0 = System.nanoTime();
        double houle = etape == Trajet.ANCRE ? 0 : Math.sin(temps * .045) * .05;       // en route seulement : il soulage un peu
        double y = Coque.NIVEAU - cam.y + houle, c = Math.cos(Math.toRadians(P.cap)), s = Math.sin(Math.toRadians(P.cap));
        Minecraft mc = Minecraft.getInstance();
        // plan lointain de Minecraft : 4 fois la distance de vue ; au-delà, dessiné plus près et plus petit (même taille à l'écran)
        double limite = Math.max(60, mc.options.getEffectiveRenderDistance() * 64.0 * .82) - 62;
        float echelle = d > limite ? (float) (limite / d) : 1f;
        boolean sousEau = camera.getFluidInCamera() != FogType.NONE;
        boolean loin = d > mc.options.getEffectiveRenderDistance() * 16.0 - 8;
        // l'oeil dans le repère du navire
        double ox = -dx * c - dz * s, oz = dx * s - dz * c, oy = -y;

        RenderSystem.setShaderTexture(0, apresEau ? m.voile : m.couleur);
        RenderSystem.setShaderTexture(1, m.matiere);
        mc.gameRenderer.lightTexture().turnOnLightLayer();
        RenderSystem.setShaderTexture(3, m.eclairage);
        for (int i = 0; i < 4; i++) sh.setSampler("Sampler" + i, RenderSystem.getShaderTexture(i));
        if (sh.MODEL_VIEW_MATRIX != null) sh.MODEL_VIEW_MATRIX.set(ps.last().pose());
        if (sh.PROJECTION_MATRIX != null) sh.PROJECTION_MATRIX.set(proj);
        if (sh.COLOR_MODULATOR != null) sh.COLOR_MODULATOR.set(1f, 1f, 1f, 1f);
        if (sh.FOG_COLOR != null) sh.FOG_COLOR.set(RenderSystem.getShaderFogColor());
        sh.safeGetUniform("Place").set((float) dx, (float) y, (float) dz, echelle);
        sh.safeGetUniform("Cap").set((float) c, (float) s);
        sh.safeGetUniform("Eclairage").set((float) m.largeurE, (float) m.hauteurE);
        if (sousEau) {
            sh.safeGetUniform("Brume").set(RenderSystem.getShaderFogStart(), Math.max(RenderSystem.getShaderFogStart() + 1, RenderSystem.getShaderFogEnd()), 1f);
        } else {
            // brume du jour : celle du terrain rapprochée par la météo ; de loin, le navire s'y fond peu à peu sans disparaître
            float k = Mth.clamp(RenderSystem.getShaderFogEnd() / (mc.options.getEffectiveRenderDistance() * 16f), .18f, 1f);
            sh.safeGetUniform("Brume").set(70f * k, (float) LOIN * 1.05f * k, .97f);
        }
        RenderSystem.enableDepthTest();
        BufferUploader.invalidate();
        appels = apresEau ? appels : 0;
        faces = apresEau ? faces : 0;
        if (!apresEau) {
            RenderSystem.disableBlend();
            RenderSystem.depthMask(true);
            RenderSystem.enableCull();
            genre(sh, ModeleCargo.MATIERE, loin && !sousEau);
            passe(m, ModeleCargo.MATIERE, f, cam, dx, y, dz, c, s, ox, oy, oz);
            genre(sh, ModeleCargo.LUMIERE, false);
            passe(m, ModeleCargo.LUMIERE, f, cam, dx, y, dz, c, s, ox, oy, oz);
            RenderSystem.enableBlend();
            RenderSystem.defaultBlendFunc();
            RenderSystem.depthMask(false);
            RenderSystem.enablePolygonOffset();
            RenderSystem.polygonOffset(-1f, -8f);
            sh.setSampler("Sampler0", m.voile);
            genre(sh, ModeleCargo.DECALQUE, loin && !sousEau);
            passe(m, ModeleCargo.DECALQUE, f, cam, dx, y, dz, c, s, ox, oy, oz);
            RenderSystem.polygonOffset(0f, 0f);
            RenderSystem.disablePolygonOffset();
            RenderSystem.disableBlend();
        } else {
            RenderSystem.enableBlend();
            RenderSystem.defaultBlendFunc();
            RenderSystem.depthMask(false);
            RenderSystem.disableCull();
            genre(sh, ModeleCargo.VERRE, false);
            passe(m, ModeleCargo.VERRE, f, cam, dx, y, dz, c, s, ox, oy, oz);
            RenderSystem.enableCull();
            RenderSystem.disableBlend();
        }
        RenderSystem.depthMask(true);
        sh.clear();
        GlStateManager._glBindVertexArray(0);
        mc.gameRenderer.lightTexture().turnOffLightLayer();
        cout = apresEau ? cout + System.nanoTime() - t0 : System.nanoTime() - t0;
    }

    private static void genre(ShaderInstance sh, int genre, boolean coupe) {
        sh.safeGetUniform("Genre").set((float) genre, coupe ? 1f : 0f);
        sh.apply();
    }

    /** Les morceaux de ce genre qui sont à la bonne distance et dans le champ. */
    private static void passe(ModeleCargo m, int genre, Frustum f, Vec3 cam, double dx, double y, double dz, double c, double s, double ox, double oy, double oz) {
        boolean simple = ecart(NAVIRE, ox, oy, oz) >= m.lointain;
        for (int i = 0; i < m.morceaux.size(); i++) {
            ModeleCargo.Morceau q = m.morceaux.get(i);
            if (q.genre != genre) continue;
            float[] b = q.boite;
            if (q.lointain != simple) continue;                       // la version simple, ou tout le reste : jamais les deux
            if (!simple) {
                double e = ecart(b, ox, oy, oz);
                if (e < q.portee || e >= q.loin) continue;
                // boîte du morceau, tournée avec le navire
                double mx = (b[0] + b[3]) / 2, mz = (b[2] + b[5]) / 2, hx = (b[3] - b[0]) / 2, hz = (b[5] - b[2]) / 2;
                double wx = cam.x + dx + mx * c - mz * s, wz = cam.z + dz + mx * s + mz * c, ex = Math.abs(hx * c) + Math.abs(hz * s), ez = Math.abs(hx * s) + Math.abs(hz * c);
                if (!f.isVisible(new AABB(wx - ex, cam.y + y + b[1], wz - ez, wx + ex, cam.y + y + b[4], wz + ez))) continue;
            }
            q.dessiner();
            appels++;
            faces += q.faces();
        }
    }

    /** Distance de l'oeil à la boîte d'un morceau (repère du navire). */
    private static double ecart(float[] b, double x, double y, double z) {
        double dx = Math.max(0, Math.max(b[0] - x, x - b[3])), dy = Math.max(0, Math.max(b[1] - y, y - b[4])), dz = Math.max(0, Math.max(b[2] - z, z - b[5]));
        return Math.sqrt(dx * dx + dy * dy + dz * dz);
    }
}
