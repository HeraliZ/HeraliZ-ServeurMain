package fr.heraliz.airstrike.client.render;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.math.Axis;
import com.mojang.blaze3d.systems.RenderSystem;
import fr.heraliz.airstrike.client.ClientStrikes;
import fr.heraliz.airstrike.client.fx.Flares;
import fr.heraliz.airstrike.client.fx.Reglage;
import fr.heraliz.airstrike.client.gpu.Aeronef;
import fr.heraliz.airstrike.client.gpu.Maille;
import fr.heraliz.airstrike.client.model.GeoModel;
import fr.heraliz.airstrike.client.model.ModModels;
import fr.heraliz.airstrike.strike.AircraftData;
import fr.heraliz.airstrike.strike.Drop;
import fr.heraliz.airstrike.strike.FlightPath;
import fr.heraliz.airstrike.strike.OrdnanceKind;
import fr.heraliz.airstrike.strike.PlaneType;
import fr.heraliz.airstrike.strike.Strike;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import fr.heraliz.airstrike.client.model.GeoPart;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.Mth;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import org.joml.Matrix4f;

/**
 * Avions des frappes, bombes qui tombent, traçantes et repère de la cible (RenderLevelStageEvent.AFTER_ENTITIES).
 * <p>26/12 : avions et bombes sont dans la carte graphique ({@link Aeronef}) : une matrice et une commande par pièce, au lieu de 13 000 sommets
 * recalculés à chaque image. Au-delà de {@link #LOIN_JET} et {@link #LOIN_CARGO} blocs, leur version légère. On les voit arriver de loin : pendant
 * leur dessin, le brouillard de la distance de vue commence au-delà de {@link #VUE} (plus près par mauvais temps), puis il est remis.</p>
 */
public final class StrikeRenderer {
    private static final int SKY_LIGHT = LightTexture.pack(0, 15);
    private static final double[] ORI = new double[3];
    private static final double[] PREV = new double[3];
    private static final ResourceLocation TEX_JET = ModModels.texture("attack_jet"), TEX_CARGO = ModModels.texture("cargo_plane"), TEX_MUNITIONS = ModModels.texture("ordnance");
    private static final String[] HELICES = {"prop_0", "prop_1", "prop_2", "prop_3"}, FLOUS = {"blur_0", "blur_1", "blur_2", "blur_3"};
    private static final ResourceLocation FLASH = ModModels.texture("designator_display");
    /** Version légère au-delà de ces distances ; distance où l'on voit encore l'avion. */
    private static final double LOIN_JET = 48, LOIN_CARGO = 80, VUE = 420;
    // réutilisées (fil d'affichage seulement) : rien d'alloué à l'image
    private static final Matrix4f BASE = new Matrix4f(), PIECE = new Matrix4f();

    private StrikeRenderer() {
    }

    public static void render(RenderLevelStageEvent event) {
        if (event.getStage() != RenderLevelStageEvent.Stage.AFTER_ENTITIES) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || ClientStrikes.all().isEmpty()) return;
        Camera camera = event.getCamera();
        Vec3 cam = camera.getPosition();
        PoseStack ps = event.getPoseStack();
        float pt = event.getPartialTick();
        Frustum frustum = event.getFrustum();
        MultiBufferSource.BufferSource buffers = mc.renderBuffers().bufferSource();
        float sky = Mth.clamp((mc.level.getSkyDarken(pt) - 0.2f) / 0.8f, 0f, 1f) * 0.85f + 0.15f;
        buffers.endLastBatch();            // ce qui attend encore garde le brouillard normal
        float debut = RenderSystem.getShaderFogStart(), fin = RenderSystem.getShaderFogEnd();
        float vue = mc.options.getEffectiveRenderDistance() * 16f, k = vue > 1f ? Mth.clamp(fin / vue, 0.15f, 1f) : 1f;
        try {
            RenderSystem.setShaderFogStart((float) VUE * 0.55f * k);
            RenderSystem.setShaderFogEnd((float) VUE * 1.25f * k);
            for (ClientStrikes.ClientStrike cs : ClientStrikes.all()) {
                double t = cs.time(pt);
                Strike s = cs.strike;
                if (Reglage.modeles() && t >= 0 && t <= s.path.duration) {
                    Vec3 pos = s.path.position(t);
                    boolean cargo = s.type.plane == PlaneType.CARGO;
                    if (frustum.isVisible(new AABB(pos, pos).inflate(cargo ? 24 : 12))) {
                        s.path.orientation(t, ORI);
                        double d = Math.sqrt(pos.distanceToSqr(cam));
                        if (cargo) cargo(cs, t, pos, d, ps, buffers, cam, pt);
                        else jet(cs, t, pos, d, ps, buffers, cam, pt);
                    }
                    s.path.orientation(t, ORI);
                    OmbreAuSol.dessiner(cargo ? OmbreAuSol.CARGO : OmbreAuSol.JET, pos.x, pos.y, pos.z, ORI[0], ORI[2], 75, 0.55f, sky, ps, buffers, cam, frustum);
                }
                if (Reglage.fumee()) cs.sillage.dessiner(cs, t, ps, buffers, cam, frustum, sky);
                if (Reglage.leurres()) Flares.render(cs, t, ps, buffers, cam, frustum, sky);
                if (Reglage.modeles()) renderDrops(cs, t, ps, buffers, cam, frustum, pt);
                if (cs.isMine() && t < s.firstImpactTime() + 10) renderMarker(cs, t, ps, buffers, cam);
            }
        } finally {
            buffers.endBatch();
            RenderSystem.setShaderFogStart(debut);
            RenderSystem.setShaderFogEnd(fin);
        }
    }

    // ------------------------------------------------------------------------------------------------------------ avion d'attaque

    private static void jet(ClientStrikes.ClientStrike cs, double t, Vec3 pos, double d, PoseStack ps, MultiBufferSource buffers, Vec3 cam, float pt) {
        FlightPath path = cs.strike.path;
        double[] prev = PREV;
        path.orientation(t - 1, prev);
        // gouvernes : elles suivent ce que fait l'avion ; soufflantes et canon tournent
        float ail = (float) Math.toRadians(Mth.clamp((ORI[2] - prev[2]) * 6.0, -18, 18));
        float prof = (float) Math.toRadians(Mth.clamp((ORI[1] - prev[1]) * 8.0, -15, 15));
        float dir = (float) Math.toRadians(Mth.clamp(Mth.wrapDegrees(ORI[0] - prev[0]) * 4.0, -12, 12));
        float tour = (float) (t * 1.7);
        boolean tire = cs.isFiring(t);
        long gt = (long) Math.floor(t);
        float gyro = (float) Math.max(0, Math.sin(t * 0.45));
        boolean eclat = gt % 24 < 2 || (gt + 5) % 24 < 1;
        if (!Aeronef.pret()) {
            GeoModel m = ModModels.jet();
            setRot(m.part("body/aileron_r"), ail, 0, 0);
            setRot(m.part("body/aileron_l"), -ail, 0, 0);
            setRot(m.part("body/elevator"), prof, 0, 0);
            setRot(m.part("body/rudder_r"), 0, dir, 0);
            setRot(m.part("body/rudder_l"), 0, dir, 0);
            pushAircraft(ps, pos, cam, ORI[0], ORI[1], ORI[2], 1f);
            secours(m, TEX_JET, ps, buffers, eclat, gyro, false);
            VertexConsumer vc = buffers.getBuffer(RenderType.entityCutout(TEX_MUNITIONS));
            for (int i = 0; i < 8; i++) {
                OrdnanceKind o = cs.emport[i];
                if (o == null || t >= cs.releaseAt[i]) continue;
                double[] h = AircraftData.JET_HARDPOINTS[i];
                ps.pushPose();
                ps.translate(-h[0], -h[1], h[2]);
                ModModels.ordnance().renderPart(o.part, ps, vc, SKY_LIGHT, OverlayTexture.NO_OVERLAY, 1, 1, 1, 1);
                ps.popPose();
            }
            ps.popPose();
        } else {
            Maille m = ModModels.maille(d > LOIN_JET ? ModModels.JET_LOIN : ModModels.JET);
            tourner(m, "body/aileron_r", ail, 0, 0);
            tourner(m, "body/aileron_l", -ail, 0, 0);
            tourner(m, "body/elevator", prof, 0, 0);
            tourner(m, "body/rudder_r", 0, dir, 0);
            tourner(m, "body/rudder_l", 0, dir, 0);
            tourner(m, "body/fan_r", 0, 0, tour);
            tourner(m, "body/fan_l", 0, 0, -tour);
            tourner(m, "gun", 0, 0, tire ? (float) (t * 2.9) : 0f);
            Matrix4f vue = ps.last().pose();
            m.placer(Aeronef.poser(BASE, vue, pos.x - cam.x, pos.y - cam.y, pos.z - cam.z, (float) ORI[0], (float) ORI[1], (float) ORI[2], 0, 0, 0, 1f));
            // ce qui pend sous les ailes
            boolean charge = false;
            for (int i = 0; i < 8 && !charge; i++) charge = cs.emport[i] != null && t < cs.releaseAt[i];
            if (charge && d < 220) {
                Aeronef.commencer(vue, TEX_MUNITIONS, 0, 15, pt);
                Maille mun = ModModels.maille(ModModels.MUNITIONS);
                for (int i = 0; i < 8; i++) {
                    if (cs.emport[i] == null || t >= cs.releaseAt[i]) continue;
                    double[] h = AircraftData.JET_HARDPOINTS[i];
                    Aeronef.dessiner(mun.piece(cs.emport[i].part), PIECE.set(BASE).translate((float) -h[0], (float) -h[1], (float) h[2]));
                }
            }
            Aeronef.commencer(vue, TEX_JET, 0, 15, pt);
            if (tire) Aeronef.chaleur(1f, 0.62f, 0.25f, 0.35f + 0.35f * Mth.abs(Mth.sin((float) t * 9.7f)));
            Aeronef.dessiner(m.piece("body"));
            Aeronef.dessiner(m.piece("body/aileron_r"));
            Aeronef.dessiner(m.piece("body/aileron_l"));
            Aeronef.dessiner(m.piece("body/elevator"));
            Aeronef.dessiner(m.piece("body/rudder_r"));
            Aeronef.dessiner(m.piece("body/rudder_l"));
            Aeronef.dessiner(m.piece("body/fan_r"));
            Aeronef.dessiner(m.piece("body/fan_l"));
            Aeronef.dessiner(m.piece("gun"));
            Aeronef.mode(Aeronef.VERRE);
            Aeronef.dessiner(m.piece("glass"));
            Aeronef.mode(Aeronef.FEUX);
            feux(m, eclat, gyro);
            Aeronef.teinte(0.75f, 0.75f, 0.75f, 1f);
            Aeronef.dessiner(m.piece("emit_exhaust"));
            Aeronef.teinte(0.5f, 0.5f, 0.5f, 1f);
            Aeronef.dessiner(m.piece("emit_form"));
            Aeronef.finir();
        }
        if (tire) renderMuzzle(cs, t, pos, ps, buffers, cam);
    }

    private static void feux(Maille m, boolean eclat, float gyro) {
        Aeronef.teinte(1f, 1f, 1f, 1f);
        Aeronef.dessiner(m.piece("emit_nav_l"));
        Aeronef.dessiner(m.piece("emit_nav_r"));
        if (eclat) Aeronef.dessiner(m.piece("emit_strobe"));
        if (gyro > 0.05f) {
            Aeronef.teinte(gyro, gyro, gyro, 1f);
            Aeronef.dessiner(m.piece("emit_beacon"));
        }
    }

    private static void tourner(Maille m, String piece, float x, float y, float z) {
        Maille.Piece p = m.piece(piece);
        if (p == null) return;
        p.ax = x;
        p.ay = y;
        p.az = z;
    }

    // ------------------------------------------------------------------------------------------------------------ avion cargo

    private static void cargo(ClientStrikes.ClientStrike cs, double t, Vec3 pos, double d, PoseStack ps, MultiBufferSource buffers, Vec3 cam, float pt) {
        double tDrop = cs.largage;
        // la rampe s'ouvre cinq secondes avant le largage et se referme trois secondes après
        float ouverte = (float) (Mth.clamp((t - (tDrop - 100)) / 30.0, 0, 1) * Mth.clamp(((tDrop + 60) - t) / 30.0, 0, 1));
        float rampe = (float) Math.toRadians(-21 * ouverte), tour = (float) (t * 1.35);
        long gt = (long) Math.floor(t);
        boolean eclat = gt % 30 < 2;
        float gyro = (float) Math.max(0, Math.sin(t * 0.4));
        if (!Aeronef.pret()) {
            GeoModel m = ModModels.cargo();
            for (int i = 0; i < 4; i++) {
                setRot(m.part(HELICES[i]), 0, 0, tour + i * 0.7f);
                setRot(m.part(FLOUS[i]), 0, 0, -tour * 0.37f);
            }
            setRot(m.part("body/ramp"), rampe, 0, 0);
            pushAircraft(ps, pos, cam, ORI[0], ORI[1], ORI[2], CARGO_SCALE);
            secours(m, TEX_CARGO, ps, buffers, eclat, gyro, ouverte > 0.5f);
            ps.popPose();
        } else {
            Maille m = ModModels.maille(d > LOIN_CARGO ? ModModels.CARGO_LOIN : ModModels.CARGO);
            for (int i = 0; i < 4; i++) {
                tourner(m, HELICES[i], 0, 0, tour + i * 0.7f);
                tourner(m, FLOUS[i], 0, 0, -tour * 0.37f);
            }
            tourner(m, "body/ramp", rampe, 0, 0);
            Matrix4f vue = ps.last().pose();
            m.placer(Aeronef.poser(BASE, vue, pos.x - cam.x, pos.y - cam.y, pos.z - cam.z, (float) ORI[0], (float) ORI[1], (float) ORI[2], 0, 0, 0, CARGO_SCALE));
            Aeronef.commencer(vue, TEX_CARGO, 0, 15, pt);
            Aeronef.dessiner(m.piece("body"));
            Aeronef.dessiner(m.piece("body/ramp"));
            for (int i = 0; i < 4; i++) Aeronef.dessiner(m.piece(HELICES[i]));
            Aeronef.mode(Aeronef.VERRE);
            Aeronef.dessiner(m.piece("glass"));
            Aeronef.mode(Aeronef.FLOU);
            for (int i = 0; i < 4; i++) Aeronef.dessiner(m.piece(FLOUS[i]));
            Aeronef.mode(Aeronef.FEUX);
            feux(m, eclat, gyro);
            if (ouverte > 0f) {
                Aeronef.teinte(0.9f * ouverte, 0.9f * ouverte, 0.9f * ouverte, 1f);
                Aeronef.dessiner(m.piece("emit_bay"));
            }
            Aeronef.finir();
        }
        // la caisse, visible seulement rampe ouverte : elle attend dans la soute, puis glisse sur les rouleaux
        if (t < tDrop && ouverte > 0f && d < 260) {
            double glisse = Mth.clamp((t - (tDrop - 16)) / 16.0, 0, 1);
            Vec3 soute = ModModels.cargo().point("cargo_bay");
            pushAircraft(ps, pos, cam, ORI[0], ORI[1], ORI[2], 1f);
            ps.translate(-soute.x / 16.0 * CARGO_SCALE, -soute.y / 16.0 * CARGO_SCALE, (soute.z + glisse * glisse * 60.0) / 16.0 * CARGO_SCALE);
            GeoModel caisse = ModModels.crate();
            SupplyCrateRenderer.pose(caisse, -1f, fr.heraliz.airstrike.entity.SupplyCrateEntity.GEAR_PIECES);
            caisse.renderList(caisse.solid, ps, buffers.getBuffer(RenderType.entityCutout(ModModels.texture("supply_crate"))), SKY_LIGHT, OverlayTexture.NO_OVERLAY, 1, 1, 1, 1);
            ps.popPose();
        }
    }

    /** Le cargo est écrit à la moitié de sa taille et dessiné deux fois plus grand. */
    public static final float CARGO_SCALE = 2.0f;

    // ------------------------------------------------------------------------------------------------------------ secours : dessin par le processeur

    private static void pushAircraft(PoseStack ps, Vec3 pos, Vec3 cam, double yaw, double pitch, double roll, float scale) {
        ps.pushPose();
        ps.translate(pos.x - cam.x, pos.y - cam.y, pos.z - cam.z);
        ps.mulPose(Axis.YP.rotationDegrees((float) (180.0 - yaw)));
        ps.mulPose(Axis.XP.rotationDegrees((float) -pitch));
        ps.mulPose(Axis.ZP.rotationDegrees((float) -roll));
        ps.scale(-scale, -scale, scale);
    }

    private static void setRot(GeoPart p, float x, float y, float z) {
        if (p == null) return;
        p.xRot = x;
        p.yRot = y;
        p.zRot = z;
    }

    /** Programme absent ou pack de shaders : l'ancien dessin, sommet par sommet. */
    private static void secours(GeoModel m, ResourceLocation image, PoseStack ps, MultiBufferSource buffers, boolean eclat, float gyro, boolean soute) {
        int ov = OverlayTexture.NO_OVERLAY;
        m.renderList(m.solid, ps, buffers.getBuffer(RenderType.entitySolid(image)), SKY_LIGHT, ov, 1, 1, 1, 1);
        m.renderList(m.glass, ps, buffers.getBuffer(RenderType.entityTranslucentCull(image)), SKY_LIGHT, ov, 1, 1, 1, 1);
        VertexConsumer feux = buffers.getBuffer(RenderType.eyes(image));
        m.renderPart("emit_nav_l", ps, feux, SKY_LIGHT, ov, 1, 1, 1, 1);
        m.renderPart("emit_nav_r", ps, feux, SKY_LIGHT, ov, 1, 1, 1, 1);
        if (eclat) m.renderPart("emit_strobe", ps, feux, SKY_LIGHT, ov, 1, 1, 1, 1);
        if (gyro > 0.05f) m.renderPart("emit_beacon", ps, feux, SKY_LIGHT, ov, gyro, gyro, gyro, 1);
        if (soute) m.renderPart("emit_bay", ps, feux, SKY_LIGHT, ov, 0.9f, 0.9f, 0.9f, 1);
        m.renderPart("emit_exhaust", ps, feux, SKY_LIGHT, ov, 0.7f, 0.7f, 0.7f, 1);
    }

    // ------------------------------------------------------------------------------------------------------------ tir du canon

    /** Cannon fire: a flickering star of flame at the muzzle and a tongue of fire ahead of the nose. */
    private static void renderMuzzle(ClientStrikes.ClientStrike cs, double t, Vec3 pos, PoseStack ps,
                                     MultiBufferSource buffers, Vec3 cam) {
        FlightPath path = cs.strike.path;
        double[] g = AircraftData.JET_GUN;
        Vec3 muzzle = pos.add(path.frameOffset(t, g[0], g[1], g[2])).subtract(cam);
        Vec3 fwd = path.position(t + 0.5).subtract(path.position(t - 0.5)).normalize();
        // fast irregular flicker (the cannon fires ~65 rounds per second)
        double ph = t * 9.7;
        float k = 0.55f + 0.45f * (float) Math.abs(Math.sin(ph) * Math.sin(ph * 1.7 + 1.1));
        Matrix4f mat = ps.last().pose();
        VertexConsumer fire = buffers.getBuffer(ModRenderTypes.GLOW);
        Vec3 tip = muzzle.add(fwd.scale(3.0 + 3.0 * k));
        // ribbon(a, b): transparent at a, opaque at b
        ribbon(fire, mat, tip, muzzle, 1.1f * k, 1.0f, 0.55f, 0.15f, 0.9f);
        ribbon(fire, mat, muzzle.add(fwd.scale(1.8 + 1.6 * k)), muzzle, 0.45f * k, 1.0f, 0.92f, 0.65f, 1.0f);
        Camera camera = Minecraft.getInstance().gameRenderer.getMainCamera();
        VertexConsumer glow = buffers.getBuffer(RenderType.eyes(FLASH));
        org.joml.Vector3f c = new org.joml.Vector3f((float) muzzle.x, (float) muzzle.y, (float) muzzle.z);
        Flares.billboard(glow, mat, ps.last().normal(), c, camera.getLeftVector(), camera.getUpVector(), 10f * k, 1f * k, 0.62f * k, 0.22f * k);
        Flares.billboard(glow, mat, ps.last().normal(), c, camera.getLeftVector(), camera.getUpVector(), 4f * k, k, 0.95f * k, 0.75f * k);
    }

    // ------------------------------------------------------------------------------------------------------------ ce qui tombe

    private static void renderDrops(ClientStrikes.ClientStrike cs, double t, PoseStack ps, MultiBufferSource buffers, Vec3 cam, Frustum frustum, float pt) {
        boolean carte = Aeronef.pret(), commence = false;
        Matrix4f vue = ps.last().pose();
        VertexConsumer glow = null, vc = null;
        Maille mun = null;
        java.util.List<Drop> drops = cs.strike.drops;
        for (int i = 0; i < drops.size(); i++) {
            Drop d = drops.get(i);
            if (t < d.t0 || t > d.t1 || d.kind == OrdnanceKind.CRATE) continue;
            Vec3 p = d.position(t);
            boolean balle = d.kind == OrdnanceKind.BULLET;
            double g = balle ? 8 : 3;
            if (!frustum.isVisible(new AABB(p.x - g, p.y - g, p.z - g, p.x + g, p.y + g, p.z + g))) continue;
            if (balle) {
                if (glow == null) glow = buffers.getBuffer(ModRenderTypes.GLOW);
                Vec3 dir = d.velocity(t).normalize();
                Vec3 tail = p.subtract(dir.scale(5.5));
                ribbon(glow, vue, tail.subtract(cam), p.subtract(cam), 0.12f, 1.0f, 0.78f, 0.35f, 0.9f);
                ribbon(glow, vue, tail.subtract(cam), p.subtract(cam), 0.35f, 1.0f, 0.45f, 0.1f, 0.35f);
                continue;
            }
            Vec3 v = d.velocity(t);
            double h = Math.sqrt(v.x * v.x + v.z * v.z);
            double yaw = FlightPath.yawOf(v.x, v.z);
            double pitch = Math.toDegrees(Math.atan2(-v.y, Math.max(1e-4, h)));
            double tau = t - d.t0;
            double roll = 0;
            if (d.kind.wobbles) {
                roll = Math.sin(tau * 0.5 + d.x0) * 8.0;
                pitch += Math.sin(tau * 0.37 + d.z0) * (d.kind == OrdnanceKind.NAPALM ? 25.0 : 4.0);
            }
            if (d.kind == OrdnanceKind.BOMBLET) {
                roll = tau * 45.0;
                pitch = tau * 31.0;
            }
            if (carte) {
                if (!commence) {
                    commence = true;
                    mun = ModModels.maille(ModModels.MUNITIONS);
                    Aeronef.commencer(vue, TEX_MUNITIONS, 0, 15, pt);
                }
                Aeronef.dessiner(mun.piece(d.kind.part), Aeronef.poser(PIECE, vue, p.x - cam.x, p.y - cam.y, p.z - cam.z, (float) yaw, (float) pitch, (float) roll, 0, 0, 0, 1f));
            } else {
                if (vc == null) vc = buffers.getBuffer(RenderType.entityCutout(TEX_MUNITIONS));
                pushAircraft(ps, p, cam, yaw, pitch, roll, 1f);
                ModModels.ordnance().renderPart(d.kind.part, ps, vc, SKY_LIGHT, OverlayTexture.NO_OVERLAY, 1, 1, 1, 1);
                ps.popPose();
            }
        }
        if (commence) Aeronef.finir();
    }

    /** Camera facing quad between two points (relative to the camera). */
    private static void ribbon(VertexConsumer vc, Matrix4f mat, Vec3 a, Vec3 b, float width, float r, float g, float bl, float alpha) {
        Vec3 dir = b.subtract(a);
        Vec3 side = dir.cross(a).normalize().scale(width);
        if (!Double.isFinite(side.x)) return;
        vc.vertex(mat, (float) (a.x - side.x), (float) (a.y - side.y), (float) (a.z - side.z)).color(r, g, bl, 0f).endVertex();
        vc.vertex(mat, (float) (a.x + side.x), (float) (a.y + side.y), (float) (a.z + side.z)).color(r, g, bl, 0f).endVertex();
        vc.vertex(mat, (float) (b.x + side.x), (float) (b.y + side.y), (float) (b.z + side.z)).color(r, g, bl, alpha).endVertex();
        vc.vertex(mat, (float) (b.x - side.x), (float) (b.y - side.y), (float) (b.z - side.z)).color(r, g, bl, alpha).endVertex();
    }

    /** Pulsing red diamond on the designated point, visible through terrain, for the caller only. */
    private static void renderMarker(ClientStrikes.ClientStrike cs, double t, PoseStack ps, MultiBufferSource buffers, Vec3 cam) {
        Vec3 target = cs.strike.target;
        Vec3 rel = target.subtract(cam);
        double dist = rel.length();
        if (dist < 1.0) return;
        VertexConsumer vc = buffers.getBuffer(ModRenderTypes.MARKER);
        Matrix4f mat = ps.last().pose();
        Camera camera = Minecraft.getInstance().gameRenderer.getMainCamera();
        org.joml.Vector3f up = camera.getUpVector();
        org.joml.Vector3f left = camera.getLeftVector();
        float size = (float) (dist * 0.012 * (1.0 + 0.25 * Math.sin(t * 0.5)));
        float a = 0.85f;
        Vec3 u = new Vec3(up.x(), up.y(), up.z()).scale(size);
        Vec3 l = new Vec3(left.x(), left.y(), left.z()).scale(size);
        // diamond outline made of 4 thin quads
        Vec3[] pts = {rel.add(u), rel.add(l), rel.subtract(u), rel.subtract(l)};
        for (int i = 0; i < 4; i++) {
            Vec3 p0 = pts[i], p1 = pts[(i + 1) % 4];
            Vec3 inward = rel.subtract(p0.add(p1).scale(0.5)).normalize().scale(size * 0.18);
            quad(vc, mat, p0, p1, p1.add(inward), p0.add(inward), 1.0f, 0.12f, 0.08f, a);
        }
        Vec3 c0 = rel.add(u.scale(0.15)), c1 = rel.add(l.scale(0.15)), c2 = rel.subtract(u.scale(0.15)), c3 = rel.subtract(l.scale(0.15));
        quad(vc, mat, c0, c1, c2, c3, 1.0f, 0.2f, 0.1f, a);
    }

    private static void quad(VertexConsumer vc, Matrix4f mat, Vec3 a, Vec3 b, Vec3 c, Vec3 d, float r, float g, float bl, float alpha) {
        vc.vertex(mat, (float) a.x, (float) a.y, (float) a.z).color(r, g, bl, alpha).endVertex();
        vc.vertex(mat, (float) b.x, (float) b.y, (float) b.z).color(r, g, bl, alpha).endVertex();
        vc.vertex(mat, (float) c.x, (float) c.y, (float) c.z).color(r, g, bl, alpha).endVertex();
        vc.vertex(mat, (float) d.x, (float) d.y, (float) d.z).color(r, g, bl, alpha).endVertex();
    }
}
