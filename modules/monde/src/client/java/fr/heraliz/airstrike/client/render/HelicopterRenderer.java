package fr.heraliz.airstrike.client.render;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.airstrike.client.HelicoClient;
import fr.heraliz.airstrike.client.fx.Flares;
import fr.heraliz.airstrike.client.fx.Reglage;
import fr.heraliz.airstrike.client.gpu.Aeronef;
import fr.heraliz.airstrike.client.gpu.Maille;
import fr.heraliz.airstrike.client.model.GeoModel;
import fr.heraliz.airstrike.client.model.GeoPart;
import fr.heraliz.airstrike.client.model.ModModels;
import fr.heraliz.airstrike.entity.Helicopter;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;

/**
 * Hélicoptère de l'événement (modèle {@code helicopter}, hélicoptère de combat depuis le 26/12) : même façon de tourner le modèle que les
 * avions de {@link StrikeRenderer} (lacet, puis tangage et roulis autour du centre de la cabine, repère retourné). Le rotor principal tourne
 * autour du moyeu ({@code rotor}), le rotor de queue autour de x ({@code tail_rotor}) ; à pleine vitesse, les disques flous
 * ({@code rotor_blur}, {@code tail_blur}) remplacent les pales ({@code rotor/pales}), les moyeux restent. Tourelles minigun
 * ({@code gun_l}, {@code gun_r}) tournées vers leur cible, canons qui tournent ({@code gun_l/barrels}) et éclair à la bouche pendant le tir.
 * Feux de position, flash anticollision, cockpit. Éclairé par la lumière du monde à sa position.
 * <p>26/12 : dessiné par la carte graphique ({@link Maille}, {@link Aeronef}) ; au-delà de {@link #LOIN} blocs, la version légère. L'ancien
 * dessin, sommet par sommet, ne sert plus qu'en secours (programme de dessin illisible). {@link #dessiner} est partagé avec l'hélicoptère
 * lointain (sans entité chez le joueur, {@code HelicoClient}) ; rien n'y est alloué.</p>
 */
public class HelicopterRenderer extends EntityRenderer<Helicopter> {
    private static final ResourceLocation TEXTURE = ModModels.texture("helicopter");
    private static final ResourceLocation FLASH = ModModels.texture("designator_display");
    /** Au-dessus de ce régime, disque flou plein et pales pâles. */
    private static final float FLOU_DEBUT = 0.35f, FLOU_PLEIN = 0.8f;
    /** Vitesse des canons qui tournent pendant le tir (radians par tick). */
    private static final float CANONS = 0.9f;
    /** Version légère du modèle au-delà de cette distance (blocs). */
    public static final double LOIN = 72;
    private static final float PX = (float) Helicopter.CENTRE[0], PY = (float) Helicopter.CENTRE[1], PZ = (float) Helicopter.CENTRE[2];

    /** Tout ce qui change d'une image à l'autre ; un seul objet, rempli avant {@link #dessiner}. */
    public static final class Pose {
        /** Place par rapport à la caméra (blocs), et échelle (hélicoptère très lointain ramené devant la caméra). */
        public double x, y, z;
        public float echelle = 1f;
        public int bloc, ciel = 15;
        /** Degrés, radians, régime de 0 à 1. */
        public float lacet, tangage, roulis, pales, queue, regime;
        /** Ticks (flash anticollision), ticks et fraction (canons, éclair), fraction seule. */
        public long horloge;
        public float t, pt;
        /** Ticks depuis le dernier coup de chaque minigun ; visée des tourelles (radians, repère du modèle naturel). */
        public long tirG, tirD;
        public float lacetG, siteG, lacetD, siteD;
        /** Rotor de queue arraché ; lueur du feu (0 à 1). */
        public boolean sansQueue;
        public float feu;
    }

    public static final Pose POSE = new Pose();

    // objets réutilisés (rendu sur le fil du jeu seulement) : rien d'alloué à l'image
    private static final Matrix4f BASE = new Matrix4f();
    private static final Vector3f POINT = new Vector3f();
    private static final Quaternionf ROT = new Quaternionf();

    public HelicopterRenderer(EntityRendererProvider.Context ctx) {
        super(ctx);
        this.shadowRadius = 0f;
    }

    private static float lisse(float a, float b, float x) {
        float t = Mth.clamp((x - a) / (b - a), 0f, 1f);
        return t * t * (3f - 2f * t);
    }

    @Override
    public void render(Helicopter h, float yaw, float pt, PoseStack ps, MultiBufferSource buffers, int light) {
        Pose p = POSE;
        HelicoClient.pose(h, pt, p);
        // la pile est déjà à la place de l'entité : décalage nul, seule la distance sert au choix du modèle
        Matrix4f vue = ps.last().pose();
        double d2 = Minecraft.getInstance().gameRenderer.getMainCamera().getPosition().distanceToSqr(h.getX(pt), h.getY(pt), h.getZ(pt));
        p.x = p.y = p.z = 0;
        p.echelle = 1f;
        p.bloc = LightTexture.block(light);
        p.ciel = LightTexture.sky(light);
        dessiner(p, vue, d2 > LOIN * LOIN, ps, buffers);
        super.render(h, yaw, pt, ps, buffers, light);
    }

    /** Le modèle à la place et dans l'attitude de {@code p} ; {@code vue} : repère où cette place est donnée. */
    public static void dessiner(Pose p, Matrix4f vue, boolean loin, PoseStack ps, MultiBufferSource buffers) {
        if (!Reglage.modeles()) return;
        float flou = lisse(FLOU_DEBUT, FLOU_PLEIN, p.regime);
        if (Aeronef.pret()) parLaCarte(p, vue, loin, flou);
        else parLeProcesseur(p, ps, buffers, flou);

        // éclair à la bouche du minigun qui tire (scintillement rapide)
        if (p.tirG < 3 || p.tirD < 3) {
            Camera camera = Minecraft.getInstance().gameRenderer.getMainCamera();
            VertexConsumer flash = buffers.getBuffer(RenderType.eyes(FLASH));
            for (int c = 0; c < 2; c++) {
                if ((c == 0 ? p.tirG : p.tirD) >= 3) continue;
                bouche(p, c == 1, POINT);
                float k = 0.6f + 0.4f * Mth.abs(Mth.sin(p.t * 7.3f + c));
                Flares.billboard(flash, ps.last().pose(), ps.last().normal(), POINT, camera.getLeftVector(), camera.getUpVector(), 2.2f * k * p.echelle, k, 0.75f * k, 0.3f * k);
            }
        }
    }

    private static final double[] OU = new double[3];

    /** Bouche du minigun là où la tourelle la tient, par rapport à la caméra (ou à l'entité : même repère que {@code p.x}). */
    public static void bouche(Pose p, boolean droite, Vector3f sortie) {
        double[] c = droite ? Helicopter.CANON_D : Helicopter.CANON_G;
        double l = HelicoClient.PIVOT_ARME_Z - c[2];
        float a = droite ? p.lacetD : p.lacetG, s = droite ? p.siteD : p.siteG;
        double cs = Mth.cos(s);
        Helicopter.versMonde(c[0] - cs * Mth.sin(a) * l, c[1] + Mth.sin(s) * l, HelicoClient.PIVOT_ARME_Z - cs * Mth.cos(a) * l, p.lacet, p.tangage, p.roulis,
                Helicopter.CENTRE, OU);
        sortie.set((float) (p.x + OU[0] * p.echelle), (float) (p.y + OU[1] * p.echelle), (float) (p.z + OU[2] * p.echelle));
    }

    private static void parLaCarte(Pose p, Matrix4f vue, boolean loin, float flou) {
        Maille m = ModModels.maille(loin ? ModModels.HELICO_LOIN : ModModels.HELICO);
        Maille.Piece rotor = m.piece("rotor"), pales = m.piece("rotor/pales"), queue = m.piece("tail_rotor"), palesQ = m.piece("tail_rotor/pales");
        Maille.Piece flouR = m.piece("rotor_blur"), flouQ = m.piece("tail_blur"), ag = m.piece("gun_l"), ad = m.piece("gun_r");
        Maille.Piece cg = m.piece("gun_l/barrels"), cd = m.piece("gun_r/barrels"), corps = m.piece("body");
        if (corps == null || rotor == null || queue == null || flouR == null || flouQ == null) return;
        rotor.ay = p.pales;
        queue.ax = p.queue;
        flouR.ay = -p.pales * 0.37f;
        flouQ.ax = -p.queue * 0.37f;
        if (ag != null) {
            ag.ay = -p.lacetG;
            ag.ax = -p.siteG;
        }
        if (ad != null) {
            ad.ay = -p.lacetD;
            ad.ax = -p.siteD;
        }
        if (cg != null) cg.az = p.tirG < 8 ? p.t * CANONS : 0f;
        if (cd != null) cd.az = p.tirD < 8 ? p.t * CANONS : 0f;
        m.placer(Aeronef.poser(BASE, vue, p.x, p.y, p.z, p.lacet, p.tangage, p.roulis, PX, PY, PZ, p.echelle));

        Aeronef.commencer(vue, TEXTURE, p.bloc, p.ciel, p.pt);
        if (p.feu > 0f) {
            float k = p.feu * (0.8f + 0.2f * Mth.sin(p.t * 1.9f) * Mth.sin(p.t * 3.1f));
            Aeronef.chaleur(1f, 0.42f, 0.12f, k);
        }
        Aeronef.dessiner(corps);
        Aeronef.dessiner(ag);
        Aeronef.dessiner(ad);
        Aeronef.dessiner(cg);
        Aeronef.dessiner(cd);
        Aeronef.dessiner(rotor);
        if (!p.sansQueue) Aeronef.dessiner(queue);
        boolean palesPleines = flou < 0.95f;
        if (palesPleines) {
            Aeronef.dessiner(pales);
            if (!p.sansQueue) Aeronef.dessiner(palesQ);
        }
        Aeronef.mode(Aeronef.VERRE);
        Aeronef.dessiner(m.piece("glass"));
        if (flou > 0.02f) {
            Aeronef.mode(Aeronef.FLOU);
            Aeronef.teinte(1f, 1f, 1f, flou);
            Aeronef.dessiner(flouR);
            if (!p.sansQueue) Aeronef.dessiner(flouQ);
        }
        Aeronef.mode(Aeronef.FEUX);
        Aeronef.teinte(1f, 1f, 1f, 1f);
        Aeronef.dessiner(m.piece("emit_nav_l"));
        Aeronef.dessiner(m.piece("emit_nav_r"));
        if (p.horloge % 24 < 2 || (p.horloge + 5) % 24 < 1) Aeronef.dessiner(m.piece("emit_strobe"));
        Aeronef.teinte(0.7f, 0.7f, 0.7f, 1f);
        Aeronef.dessiner(m.piece("emit_cockpit"));
        Aeronef.finir();
    }

    /** Secours : l'ancien dessin, sommet par sommet, avec l'éclairage des créatures de Minecraft. */
    private static void parLeProcesseur(Pose p, PoseStack ps, MultiBufferSource buffers, float flou) {
        GeoModel m = ModModels.helicopter();
        if (m.topLevel.isEmpty()) return;
        GeoPart rotor = m.topLevel.get("rotor"), queue = m.topLevel.get("tail_rotor"), flouR = m.topLevel.get("rotor_blur"), flouQ = m.topLevel.get("tail_blur");
        GeoPart pales = m.part("rotor/pales"), palesQ = m.part("tail_rotor/pales");
        if (rotor != null) rotor.yRot = p.pales;
        if (queue != null) {
            queue.xRot = p.queue;
            queue.visible = !p.sansQueue;
        }
        if (flouR != null) flouR.yRot = -p.pales * 0.37f;
        if (flouQ != null) flouQ.xRot = -p.queue * 0.37f;
        boolean pleines = flou < 0.95f;
        if (pales != null) pales.visible = pleines;
        if (palesQ != null) palesQ.visible = pleines;
        int light = LightTexture.pack(p.bloc, p.ciel), full = LightTexture.FULL_BRIGHT, ov = OverlayTexture.NO_OVERLAY;
        ps.pushPose();
        ps.translate(p.x, p.y, p.z);
        ps.scale(p.echelle, p.echelle, p.echelle);
        ps.mulPose(ROT.rotationY((float) Math.toRadians(180f - p.lacet)));
        ps.translate(PX, PY, PZ);
        ps.mulPose(ROT.rotationX((float) Math.toRadians(-p.tangage)));
        ps.mulPose(ROT.rotationZ((float) Math.toRadians(-p.roulis)));
        ps.translate(-PX, -PY, -PZ);
        ps.scale(-1f, -1f, 1f);
        m.renderList(m.solid, ps, buffers.getBuffer(RenderType.entitySolid(TEXTURE)), light, ov, 1, 1, 1, 1);
        VertexConsumer verre = buffers.getBuffer(RenderType.entityTranslucentCull(TEXTURE));
        m.renderPart("glass", ps, verre, light, ov, 1, 1, 1, 1);
        if (flou > 0.02f) {
            m.renderPart("rotor_blur", ps, verre, light, ov, 1, 1, 1, flou);
            if (!p.sansQueue) m.renderPart("tail_blur", ps, verre, light, ov, 1, 1, 1, flou);
        }
        VertexConsumer lumiere = buffers.getBuffer(RenderType.eyes(TEXTURE));
        m.renderPart("emit_nav_l", ps, lumiere, full, ov, 1, 1, 1, 1);
        m.renderPart("emit_nav_r", ps, lumiere, full, ov, 1, 1, 1, 1);
        m.renderPart("emit_cockpit", ps, lumiere, full, ov, 0.6f, 0.6f, 0.6f, 1);
        if (p.horloge % 24 < 2 || (p.horloge + 5) % 24 < 1) m.renderPart("emit_strobe", ps, lumiere, full, ov, 1, 1, 1, 1);
        ps.popPose();
    }

    /**
     * Dessine tout de suite ce que {@link #dessiner} a laissé en attente (seulement ses propres passes) : l'hélicoptère
     * lointain est dessiné avec son propre brouillard, rendu juste après.
     */
    public static void finir(MultiBufferSource.BufferSource buffers) {
        if (!Aeronef.pret()) {
            buffers.endBatch(RenderType.entitySolid(TEXTURE));
            buffers.endBatch(RenderType.entityTranslucentCull(TEXTURE));
            buffers.endBatch(RenderType.eyes(TEXTURE));
        }
        buffers.endBatch(RenderType.eyes(FLASH));
    }

    @Override
    public ResourceLocation getTextureLocation(Helicopter h) {
        return TEXTURE;
    }
}
