package fr.heraliz.evenements.client.cargo;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.PoseStack;
import fr.heraliz.evenements.cargo.Coque;
import fr.heraliz.evenements.cargo.Trajet;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.FogRenderer;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.util.Mth;
import net.minecraft.world.level.material.FogType;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;
import org.lwjgl.opengl.GL11;

/**
 * Dessine le cargo, en route comme à l'ancre : le même tampon du GPU ({@link ModeleCargo}), une place et un cap ; visible de loin (jusqu'à {@link #LOIN} blocs, bien au-delà de la distance de
 * vue), en version simple.
 * <p>
 * Trois moments dans l'image, pour ne peindre chaque point qu'une fois : tout ce qui est plein AVANT le terrain (la mer, la côte et les gardes cachés par une cloison ne sont plus peints), avec
 * le programme le plus court possible ; les grilles, échelles et inscriptions après les entités ; les vitres après l'eau.
 */
final class CargoRendu {
    private CargoRendu() {
    }

    /** Tout ce qui est plein ; et le reste : images trouées, inscriptions, vitres. */
    static ShaderInstance programme, programmeVoile;
    /** Vu jusqu'à cette distance ; dans la brume du large d'ici là. */
    static final double LOIN = 640;
    private static final Trajet.Place P = new Trajet.Place();
    /** Coût du dernier dessin (ns) et nombre d'appels et de faces, lus par les essais. */
    static long cout;
    static int appels, faces;
    /** Distance de l'oeil au milieu du navire à la dernière image. */
    static double distance = 1e9;

    // place du navire dans l'image en cours, calculée avant le terrain, reprise par les deux autres moments
    private static boolean dansLImage, coupe;
    private static float px, py, pz, reduction, cos, sin, brumeDebut, brumePas, brumeForce;

    /** Avant le terrain, juste après le ciel : la place du navire, le choix des faces, et tout ce qui est plein. */
    static void plein(PoseStack ps, Matrix4f proj, Camera camera, Frustum f, float partiel) {
        dansLImage = false;
        Trajet t = CargoClient.trajet();
        ModeleCargo m = CargoClient.modele();
        if (t == null || m == null || !m.pret() || programme == null || programmeVoile == null) return;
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
        int vue = mc.options.getEffectiveRenderDistance();
        // plan lointain de Minecraft : 4 fois la distance de vue ; au-delà, dessiné plus près et plus petit (même taille à l'écran)
        double limite = Math.max(60, vue * 64.0 * .82) - 62;
        reduction = d > limite ? (float) (limite / d) : 1f;
        px = (float) dx;
        py = (float) y;
        pz = (float) dz;
        cos = (float) c;
        sin = (float) s;
        brume(camera, mc, cam, partiel, vue);
        // au-delà du terrain dessiné, plus d'eau pour cacher le bas de la coque : coupé dans le programme
        coupe = d > vue * 16.0 - 8 && camera.getFluidInCamera() == FogType.NONE;
        m.choisir(-dx * c - dz * s, -y, dx * s - dz * c);              // l'oeil dans le repère du navire
        dansLImage = true;
        appels = faces = 0;
        BufferUploader.invalidate();
        RenderSystem.enableDepthTest();
        RenderSystem.depthFunc(GL11.GL_LEQUAL);
        RenderSystem.depthMask(true);
        RenderSystem.enableCull();
        ShaderInstance sh = coupe ? programmeVoile : programme;
        preparer(sh, m, m.couleur, ps, proj);
        if (coupe) genre(sh, 0);
        sh.apply();
        RenderSystem.disableBlend();                                  // après : un programme allume lui-même le mélange, qui coûte cher pour rien ici
        passe(m, ModeleCargo.PLEIN);
        finir(sh);
        cout = System.nanoTime() - t0;
    }

    /** Après les entités, avant l'eau : grilles, échelles, objets détourés, puis les inscriptions peintes sur la coque. */
    static void trous(PoseStack ps, Matrix4f proj) {
        ModeleCargo m = CargoClient.modele();
        if (!dansLImage || m == null || !m.pret()) return;
        long t0 = System.nanoTime();
        BufferUploader.invalidate();
        RenderSystem.enableDepthTest();
        RenderSystem.depthMask(true);
        RenderSystem.enableCull();
        ShaderInstance sh = programmeVoile;
        preparer(sh, m, m.couleur, ps, proj);
        genre(sh, 4);
        sh.apply();
        RenderSystem.disableBlend();
        passe(m, ModeleCargo.TROUE);
        RenderSystem.depthMask(false);
        RenderSystem.enablePolygonOffset();
        RenderSystem.polygonOffset(-1f, -8f);
        sh.setSampler("Sampler0", m.voile);
        genre(sh, 1);
        sh.apply();
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        passe(m, ModeleCargo.INSCRIPTION);
        RenderSystem.polygonOffset(0f, 0f);
        RenderSystem.disablePolygonOffset();
        RenderSystem.disableBlend();
        RenderSystem.depthMask(true);
        finir(sh);
        cout += System.nanoTime() - t0;
    }

    /** Après l'eau : les vitres. */
    static void vitres(PoseStack ps, Matrix4f proj) {
        ModeleCargo m = CargoClient.modele();
        if (!dansLImage || m == null || !m.pret()) return;
        dansLImage = false;
        long t0 = System.nanoTime();
        BufferUploader.invalidate();
        RenderSystem.enableDepthTest();
        RenderSystem.depthMask(false);
        RenderSystem.disableCull();
        ShaderInstance sh = programmeVoile;
        preparer(sh, m, m.voile, ps, proj);
        genre(sh, 2);
        sh.apply();
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        passe(m, ModeleCargo.VITRE);
        RenderSystem.enableCull();
        RenderSystem.disableBlend();
        RenderSystem.depthMask(true);
        finir(sh);
        cout += System.nanoTime() - t0;
    }

    /**
     * Brume du jour : celle du terrain, rapprochée par la météo ; de loin, le navire s'y fond peu à peu sans disparaître. Minecraft ne règle la brume du terrain que juste avant lui : à ce moment
     * de l'image, c'est encore celle du ciel.
     */
    private static void brume(Camera camera, Minecraft mc, Vec3 cam, float partiel, int vue) {
        boolean epaisse = mc.level.effects().isFoggyAt(Mth.floor(cam.x), Mth.floor(cam.y)) || mc.gui.getBossOverlay().shouldCreateWorldFog();
        FogRenderer.setupFog(camera, FogRenderer.FogMode.FOG_TERRAIN, Math.max(mc.gameRenderer.getRenderDistance(), 32f), epaisse, partiel);
        float debut = RenderSystem.getShaderFogStart(), fin = RenderSystem.getShaderFogEnd();
        if (camera.getFluidInCamera() != FogType.NONE) {
            brumeForce = 1f;
        } else {
            float k = Mth.clamp(fin / (vue * 16f), .18f, 1f);
            debut = 70f * k;
            fin = (float) LOIN * 1.05f * k;
            brumeForce = .97f;
        }
        brumeDebut = debut;
        brumePas = 1f / Math.max(1f, fin - debut);
    }

    private static void preparer(ShaderInstance sh, ModeleCargo m, int image, PoseStack ps, Matrix4f proj) {
        Minecraft mc = Minecraft.getInstance();
        mc.gameRenderer.lightTexture().turnOnLightLayer();
        sh.setSampler("Sampler0", image);
        sh.setSampler("Sampler2", RenderSystem.getShaderTexture(2));
        sh.setSampler("Sampler3", m.eclairage);
        if (sh.MODEL_VIEW_MATRIX != null) sh.MODEL_VIEW_MATRIX.set(ps.last().pose());
        if (sh.PROJECTION_MATRIX != null) sh.PROJECTION_MATRIX.set(proj);
        if (sh.COLOR_MODULATOR != null) sh.COLOR_MODULATOR.set(1f, 1f, 1f, 1f);
        if (sh.FOG_COLOR != null) sh.FOG_COLOR.set(RenderSystem.getShaderFogColor());
        sh.safeGetUniform("Place").set(px, py, pz, reduction);
        sh.safeGetUniform("Cap").set(cos, sin);
        sh.safeGetUniform("Eclairage").set(.5f / m.largeurE, .5f / m.hauteurE);
        sh.safeGetUniform("Brume").set(brumeDebut, brumePas, brumeForce);
    }

    private static void genre(ShaderInstance sh, int genre) {
        sh.safeGetUniform("Genre").set((float) genre, coupe ? 1f : 0f);
    }

    private static void passe(ModeleCargo m, int sorte) {
        int n = m.dessiner(sorte);
        if (n > 0) appels++;
        faces += n;
    }

    private static void finir(ShaderInstance sh) {
        sh.clear();
        GlStateManager._glBindVertexArray(0);
        Minecraft.getInstance().gameRenderer.lightTexture().turnOffLightLayer();
    }
}
