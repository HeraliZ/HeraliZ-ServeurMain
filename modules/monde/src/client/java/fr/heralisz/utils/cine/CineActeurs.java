package fr.heralisz.utils.cine;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import fr.heralisz.utils.HeraliszUtils;
import fr.heralisz.utils.train.PlateauRendu;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.model.geom.ModelLayers;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;
import org.joml.Matrix4f;

/**
 * Les acteurs de la cinématique, dessinés par le mod sur le plateau (TrainClient les appelle avec la rame) : les morts
 * (Goule), le corps du joueur (son skin, sur le modèle du joueur : ses jambes et ses mains qu'il voit en tombant, puis
 * tout son corps éjecté du train) et les décors posés sur les vitres et le plancher (Trace : éclaboussure du choc,
 * coulures, fissures, lambeaux restés collés ; Ruban : la traînée de la tête arrachée). Rien n'existe hors de la cinématique.
 */
@OnlyIn(Dist.CLIENT)
public final class CineActeurs {
    static final List<Goule> GOULES = new ArrayList<>();
    static final List<Trace> TRACES = new ArrayList<>();
    static Corps corps;
    static Ruban ruban;

    private CineActeurs() {}

    static ResourceLocation tex(String nom) {
        return new ResourceLocation(HeraliszUtils.MODID, "textures/cine/" + nom + ".png");
    }

    static void vider() {
        GOULES.clear();
        TRACES.clear();
        ruban = null;
        corps = null;
    }

    /** Fin de tick : chacun retient son état pour l'interpolation de l'image suivante. */
    static void tick() {
        for (Goule g : GOULES) {
            g.tick();
        }
        for (Trace t : TRACES) {
            t.tick();
        }
        if (ruban != null) {
            ruban.xo = ruban.x;
            ruban.yo = ruban.y;
        }
        if (corps != null) {
            corps.tick();
        }
    }

    // ---------------------------------------------------------------------------------------------- traces
    /** Un décor plat : de p0 à p1 (le long de la largeur de l'image), demi-hauteur dv ; zone (u0, v0, u1, v1) de la texture ;
     *  opacité ; p1 peut avancer (la coulure qui descend) : interpolé à l'image. */
    static final class Trace {
        final ResourceLocation tex;
        Vec3 p0, p1, p1o, dv;
        float u0, v0, u1, v1, alpha = 1f, alphaO = 1f;

        Trace(String tex, Vec3 p0, Vec3 p1, Vec3 dv, float u0, float v0, float u1, float v1) {
            this.tex = CineActeurs.tex(tex);
            this.p0 = p0;
            this.p1 = this.p1o = p1;
            this.dv = dv;
            this.u0 = u0;
            this.v0 = v0;
            this.u1 = u1;
            this.v1 = v1;
        }

        void tick() {
            p1o = p1;
            alphaO = alpha;
        }
    }

    static Trace trace(String tex, Vec3 p0, Vec3 p1, Vec3 dv) {
        Trace t = new Trace(tex, p0, p1, dv, 0, 0, 1, 1);
        TRACES.add(t);
        return t;
    }

    /** La traînée de sang de la tête qui glisse : une bande qui suit son chemin sur la vitre (z constant), points gardés tous les quatre
     *  centièmes de bloc, bout vivant (x, y) interpolé à l'image. Tout est réservé d'avance : rien d'alloué à l'image. */
    static final class Ruban {
        private static final int MAX = 40;
        private final float[] px = new float[MAX], py = new float[MAX], chemin = new float[MAX];
        private int n;
        final float z, demi;
        float x, y, xo, yo;

        Ruban(float x, float y, float z, float demi) {
            this.x = xo = px[0] = x;
            this.y = yo = py[0] = y;
            this.z = z;
            this.demi = demi;
            n = 1;
        }

        /** Le bout avance (une fois par tick). */
        void aller(double nx, double ny) {
            x = (float) nx;
            y = (float) ny;
            float dx = x - px[n - 1], dy = y - py[n - 1];
            if (n < MAX - 1 && dx * dx + dy * dy > 0.0016f) {
                chemin[n] = chemin[n - 1] + Mth.sqrt(dx * dx + dy * dy);
                px[n] = x;
                py[n++] = y;
            }
        }

        private float ax(int i, float bx) {
            return i < 0 ? px[0] : i >= n ? bx : px[i];
        }

        private float ay(int i, float by) {
            return i < 0 ? py[0] : i >= n ? by : py[i];
        }

        /** Les faces (une par point) : largeur qui naît sur les premiers centimètres, sang qui s'amincit sur les derniers, image « sang_tete » étirée sur 1,1 bloc. */
        private boolean faces(com.mojang.blaze3d.vertex.BufferBuilder b, double ox, double oy, double oz, float p) {
            float bx = Mth.lerp(p, xo, x), by = Mth.lerp(p, yo, y), d = 0, gx = 0, gy = 0, hx = 0, hy = 0, u = 0, au = 0;
            float longueur = chemin[n - 1] + Mth.sqrt((bx - px[n - 1]) * (bx - px[n - 1]) + (by - py[n - 1]) * (by - py[n - 1]));
            boolean rien = true;
            for (int i = 0; i <= n; i++) {
                float cx = ax(i, bx), cy = ay(i, by), tx = ax(i + 1, bx) - ax(i - 1, bx), ty = ay(i + 1, by) - ay(i - 1, by), l = Mth.sqrt(tx * tx + ty * ty);
                if (l < 1e-5f) {
                    continue;
                }
                float px0 = i == 0 ? cx : ax(i - 1, bx), py0 = i == 0 ? cy : ay(i - 1, by);
                d += Mth.sqrt((cx - px0) * (cx - px0) + (cy - py0) * (cy - py0));
                float w = demi * Math.min(1f, 0.45f + d * 4f), wx = -ty / l * w, wy = tx / l * w, v = d / 1.1f, av = Mth.clamp((longueur - d) / 0.12f, 0f, 1f);
                if (i > 0) {
                    point(b, gx, gy, u, 0.5f, au, ox, oy, oz);
                    point(b, cx - wx, cy - wy, v, 0.5f, av, ox, oy, oz);
                    point(b, cx + wx, cy + wy, v, 0f, av, ox, oy, oz);
                    point(b, hx, hy, u, 0f, au, ox, oy, oz);
                    rien = false;
                }
                gx = cx - wx;
                gy = cy - wy;
                hx = cx + wx;
                hy = cy + wy;
                u = v;
                au = av;
            }
            return !rien;
        }

        private void point(com.mojang.blaze3d.vertex.BufferBuilder b, float x, float y, float u, float v, float a, double ox, double oy, double oz) {
            b.vertex((float) (x + ox), (float) (y + oy), (float) (z + oz)).uv(u, v).color(1f, 1f, 1f, a).normal(0f, 0f, 1f).endVertex();
        }
    }

    private static final ResourceLocation SANG_TETE = tex("sang_tete");
    private static final Matrix4f SUR_PLACE = new Matrix4f();

    // ---------------------------------------------------------------------------------------------- corps du joueur
    /** Le corps du joueur (repère du plateau) : position des pieds… ou de n'importe quel point, orientation, angles des
     *  membres (radians, repère du modèle du joueur), tête cachée quand on voit par ses yeux. */
    static final class Corps {
        double x, y, z, xo, yo, zo;
        float lacet, tangage, roulis, lacetO, tangageO, roulisO;
        final Map<String, float[]> ang = new HashMap<>(), angO = new HashMap<>();
        boolean tete = true, visible = true, bras = true;
        int lumiere = -1;
        /** Hauteur (au-dessus des pieds) du pivot du tangage et du roulis : 0,7 = les hanches (on bascule assis). */
        float pivot = 0.703f;
        private PlayerModel<?> modele;
        private boolean fin;

        void tick() {
            xo = x;
            yo = y;
            zo = z;
            lacetO = lacet;
            tangageO = tangage;
            roulisO = roulis;
            ang.forEach((k, v) -> System.arraycopy(v, 0, angO.computeIfAbsent(k, kk -> new float[3]), 0, 3));
        }

        void a(String m, float rx, float ry, float rz) {
            float[] v = ang.computeIfAbsent(m, k -> new float[3]);
            v[0] = rx;
            v[1] = ry;
            v[2] = rz;
        }

        private float[] i(String k, float p) {
            float[] c = ang.get(k);
            if (c == null) {
                return new float[3];
            }
            float[] o = angO.getOrDefault(k, c);
            return new float[]{Mth.lerp(p, o[0], c[0]), Mth.lerp(p, o[1], c[1]), Mth.lerp(p, o[2], c[2])};
        }

        private static void mettre(ModelPart m, float[] a) {
            m.xRot = a[0];
            m.yRot = a[1];
            m.zRot = a[2];
        }

        /** Repère du modèle (unités du modèle du joueur, y vers le bas) dans celui du plateau. */
        private void repere(PoseStack ps, float p) {
            ps.translate(Mth.lerp(p, xo, x), Mth.lerp(p, yo, y), Mth.lerp(p, zo, z));
            ps.mulPose(Axis.YP.rotationDegrees(180f - Mth.rotLerp(p, lacetO, lacet)));
            ps.translate(0, pivot, 0);
            ps.mulPose(Axis.XP.rotationDegrees(Mth.lerp(p, tangageO, tangage)));
            ps.mulPose(Axis.ZP.rotationDegrees(Mth.lerp(p, roulisO, roulis)));
            ps.translate(0, -pivot, 0);
            ps.scale(-0.9375f, -0.9375f, 0.9375f);                                // comme le rendu des joueurs
            ps.translate(0, -1.501, 0);
        }

        /** Les yeux (repère du plateau), pour poser la caméra quand on voit par eux. */
        Vec3 oeil(float p) {
            PoseStack ps = new PoseStack();
            repere(ps, p);
            float[] a = i("tete", p);
            ps.mulPose(Axis.ZP.rotation(a[2]));
            ps.mulPose(Axis.YP.rotation(a[1]));
            ps.mulPose(Axis.XP.rotation(a[0]));
            org.joml.Vector3f v = ps.last().pose().transformPosition(new org.joml.Vector3f(0f, -4.2f / 16f, -1.2f / 16f));
            return new Vec3(v.x, v.y, v.z);
        }

        void dessiner(PoseStack ps, MultiBufferSource src, double ox, double oy, double oz, Vec3 cam, float p, int lum) {
            Minecraft mc = Minecraft.getInstance();
            if (mc.player == null || !visible) {
                return;
            }
            boolean fin2 = "slim".equals(mc.player.getModelName());
            if (modele == null || fin2 != fin) {
                fin = fin2;
                modele = new PlayerModel<>(mc.getEntityModels().bakeLayer(fin ? ModelLayers.PLAYER_SLIM : ModelLayers.PLAYER), fin);
            }
            PlayerModel<?> m = modele;
            m.young = false;
            m.crouching = false;
            mettre(m.head, i("tete", p));
            mettre(m.body, i("corps", p));
            mettre(m.rightArm, i("bras_d", p));
            mettre(m.leftArm, i("bras_g", p));
            mettre(m.rightLeg, i("jambe_d", p));
            mettre(m.leftLeg, i("jambe_g", p));
            m.rightArm.x = -5f;
            m.leftArm.x = 5f;
            m.rightArm.y = m.leftArm.y = 2f;
            m.rightLeg.x = -1.9f;
            m.leftLeg.x = 1.9f;
            m.rightLeg.y = m.leftLeg.y = 12f;
            m.rightLeg.z = m.leftLeg.z = 0.1f;
            m.head.y = 0;
            m.hat.copyFrom(m.head);
            m.jacket.copyFrom(m.body);
            m.rightSleeve.copyFrom(m.rightArm);
            m.leftSleeve.copyFrom(m.leftArm);
            m.rightPants.copyFrom(m.rightLeg);
            m.leftPants.copyFrom(m.leftLeg);
            m.head.visible = m.hat.visible = tete;
            m.body.visible = m.jacket.visible = tete;                             // par ses yeux : ni tête ni torse
            m.rightArm.visible = m.leftArm.visible = m.rightSleeve.visible = m.leftSleeve.visible = bras;
            ps.pushPose();
            ps.translate(ox - cam.x, oy - cam.y, oz - cam.z);
            repere(ps, p);
            int light = LightTexture.pack(lumiere >= 0 ? lumiere : lum, 0);
            m.renderToBuffer(ps, src.getBuffer(RenderType.entityTranslucent(mc.player.getSkinTextureLocation())), light,
                    OverlayTexture.NO_OVERLAY, 1f, 1f, 1f, 1f);
            ps.popPose();
            m.head.visible = m.hat.visible = true;
            m.body.visible = m.jacket.visible = true;
            m.rightArm.visible = m.leftArm.visible = m.rightSleeve.visible = m.leftSleeve.visible = true;
        }
    }

    // ---------------------------------------------------------------------------------------------- rendu
    private static int lumiereScene() {
        return Math.max(0, Cinematique.lumiereActeurs);
    }

    /** Opaques (après la rame) : les morts et le corps du joueur. */
    public static void opaque(PoseStack ps, Matrix4f proj, Vec3 cam, float p) {
        if (!Cinematique.actif() || (GOULES.isEmpty() && corps == null)) {
            return;
        }
        double ox = PlateauRendu.ox, oy = PlateauRendu.oy, oz = PlateauRendu.oz;
        // hors de vue (loin dans la brume, ou nettement derrière la caméra) : corps non dessiné, on n'en garde que les yeux
        org.joml.Vector3f vue = Minecraft.getInstance().gameRenderer.getMainCamera().getLookVector();
        com.mojang.blaze3d.systems.RenderSystem.enableDepthTest();
        com.mojang.blaze3d.systems.RenderSystem.depthMask(true);
        com.mojang.blaze3d.systems.RenderSystem.disableBlend();
        com.mojang.blaze3d.systems.RenderSystem.enableCull();
        for (Goule g : GOULES) {
            double dx = ox + g.x - cam.x, dy = oy + g.y - cam.y, dz = oz + g.z - cam.z, d2 = dx * dx + dy * dy + dz * dz;
            boolean cache = d2 > 90 * 90 || d2 > 9 && dx * vue.x() + dy * vue.y() + dz * vue.z() < -2.5;
            g.dessiner(ps.last().pose(), proj, ox, oy, oz, cam, p, !cache);
        }
        com.mojang.blaze3d.vertex.VertexBuffer.unbind();
        if (corps != null) {
            MultiBufferSource.BufferSource src = Minecraft.getInstance().renderBuffers().bufferSource();
            corps.dessiner(ps, src, ox, oy, oz, cam, p, lumiereScene());
            src.endBatch();
        }
    }

    /** Les yeux rouges de la horde : deux lueurs additives par goule, sans brume (on ne voit qu'elles dans le brouillard),
     *  cachées par ce qui est devant (test de profondeur), plus grosses de loin pour rester visibles. */
    private static void lueurs(PoseStack ps, Vec3 cam) {
        boolean aucune = true;                                      // rien à dessiner : on n'ouvre pas le tampon (un tampon
        for (Goule g : GOULES) {                                    // terminé sans être dessiné = « Clearing BufferBuilder
            if (g.rouges && g.yeuxOk && g.visible) {                // with unused batches » à chaque image dans le journal)
                aucune = false;
                break;
            }
        }
        if (aucune) {
            return;
        }
        var camera = Minecraft.getInstance().gameRenderer.getMainCamera();
        org.joml.Vector3f gauche = camera.getLeftVector(), haut = camera.getUpVector();
        com.mojang.blaze3d.systems.RenderSystem.setShader(net.minecraft.client.renderer.GameRenderer::getPositionColorShader);
        com.mojang.blaze3d.systems.RenderSystem.enableBlend();
        com.mojang.blaze3d.systems.RenderSystem.blendFunc(com.mojang.blaze3d.platform.GlStateManager.SourceFactor.SRC_ALPHA,
                com.mojang.blaze3d.platform.GlStateManager.DestFactor.ONE);
        com.mojang.blaze3d.systems.RenderSystem.depthMask(false);
        com.mojang.blaze3d.systems.RenderSystem.enableDepthTest();
        com.mojang.blaze3d.systems.RenderSystem.disableCull();
        var b = com.mojang.blaze3d.vertex.Tesselator.getInstance().getBuilder();
        b.begin(com.mojang.blaze3d.vertex.VertexFormat.Mode.QUADS, com.mojang.blaze3d.vertex.DefaultVertexFormat.POSITION_COLOR);
        Matrix4f m = ps.last().pose();
        double ox = PlateauRendu.ox - cam.x, oy = PlateauRendu.oy - cam.y, oz = PlateauRendu.oz - cam.z;
        int n = 0;
        for (Goule g : GOULES) {
            if (!g.rouges || !g.yeuxOk || !g.visible) {
                continue;
            }
            for (int i = 0; i < 2; i++) {
                float x = (float) (g.yeuxPos[i * 3] + ox), y = (float) (g.yeuxPos[i * 3 + 1] + oy), z = (float) (g.yeuxPos[i * 3 + 2] + oz);
                float d = (float) Math.sqrt(x * x + y * y + z * z);
                float k = Math.max(1f, d / 11f), a = Mth.clamp((d - 4f) / 10f, 0f, 1f);     // de près, ses vrais yeux suffisent
                quadLueur(b, m, x, y, z, gauche, haut, 0.020f * k, 1f, 0.10f, 0.04f, a);
                n++;
            }
        }
        com.mojang.blaze3d.vertex.BufferUploader.drawWithShader(b.end());
        com.mojang.blaze3d.systems.RenderSystem.enableCull();
        com.mojang.blaze3d.systems.RenderSystem.depthMask(true);
        com.mojang.blaze3d.systems.RenderSystem.defaultBlendFunc();
        com.mojang.blaze3d.systems.RenderSystem.disableBlend();
    }

    private static void quadLueur(com.mojang.blaze3d.vertex.BufferBuilder b, Matrix4f m, float x, float y, float z, org.joml.Vector3f g,
                                  org.joml.Vector3f h, float r, float cr, float cg, float cb, float a) {
        float gx = g.x() * r, gy = g.y() * r, gz = g.z() * r, hx = h.x() * r, hy = h.y() * r, hz = h.z() * r;
        b.vertex(m, x - gx - hx, y - gy - hy, z - gz - hz).color(cr, cg, cb, a).endVertex();
        b.vertex(m, x + gx - hx, y + gy - hy, z + gz - hz).color(cr, cg, cb, a).endVertex();
        b.vertex(m, x + gx + hx, y + gy + hy, z + gz + hz).color(cr, cg, cb, a).endVertex();
        b.vertex(m, x - gx + hx, y - gy + hy, z - gz + hz).color(cr, cg, cb, a).endVertex();
    }

    /** Décors plats (sang, fissures, lambeaux), avant les vitres de la rame (ils sont collés dehors, sur le verre) : éclairés par le
     *  programme de la scène, comme le reste. */
    public static void decors(PoseStack ps, Matrix4f proj, Vec3 cam, float p) {
        if (Cinematique.actif() && !GOULES.isEmpty()) {
            lueurs(ps, cam);
        }
        if (!Cinematique.actif() || TRACES.isEmpty() && ruban == null || !CineLumiere.pret()) {
            return;
        }
        var sh = CineLumiere.decorPret();
        double ox = PlateauRendu.ox - cam.x, oy = PlateauRendu.oy - cam.y, oz = PlateauRendu.oz - cam.z;
        com.mojang.blaze3d.systems.RenderSystem.setShader(() -> sh);
        com.mojang.blaze3d.systems.RenderSystem.enableBlend();
        com.mojang.blaze3d.systems.RenderSystem.defaultBlendFunc();
        com.mojang.blaze3d.systems.RenderSystem.depthMask(false);
        com.mojang.blaze3d.systems.RenderSystem.enableDepthTest();
        com.mojang.blaze3d.systems.RenderSystem.disableCull();
        sh.safeGetUniform("Place").set(SUR_PLACE);
        sh.safeGetUniform("Eclat").set(0.10f, 1f, 1f, 0f);
        sh.safeGetUniform("Regle").set(8f, 1f, 0f, 0f);
        for (Trace t : TRACES) {
            float a = Mth.lerp(p, t.alphaO, t.alpha);
            if (a <= 0.01f) {
                continue;
            }
            float x1 = (float) Mth.lerp(p, t.p1o.x, t.p1.x), y1 = (float) Mth.lerp(p, t.p1o.y, t.p1.y), z1 = (float) Mth.lerp(p, t.p1o.z, t.p1.z);
            float x0 = (float) t.p0.x, y0 = (float) t.p0.y, z0 = (float) t.p0.z;
            if ((x1 - x0) * (x1 - x0) + (y1 - y0) * (y1 - y0) + (z1 - z0) * (z1 - z0) < 1e-6f) {
                continue;
            }
            fr.heralisz.utils.train.ModeleTrain.lier(t.tex);
            var b = com.mojang.blaze3d.vertex.Tesselator.getInstance().getBuilder();
            b.begin(com.mojang.blaze3d.vertex.VertexFormat.Mode.QUADS, com.mojang.blaze3d.vertex.DefaultVertexFormat.POSITION_TEX_COLOR_NORMAL);
            sommet(b, x0, y0, z0, t.dv, -1, ox, oy, oz, t.u0, t.v1, a);
            sommet(b, x1, y1, z1, t.dv, -1, ox, oy, oz, t.u1, t.v1, a);
            sommet(b, x1, y1, z1, t.dv, 1, ox, oy, oz, t.u1, t.v0, a);
            sommet(b, x0, y0, z0, t.dv, 1, ox, oy, oz, t.u0, t.v0, a);
            com.mojang.blaze3d.vertex.VertexBuffer v = tampon();
            v.bind();
            v.upload(b.end());
            v.drawWithShader(ps.last().pose(), proj, sh);
        }
        if (ruban != null) {                                                  // par-dessus les gouttes et les coulures
            fr.heralisz.utils.train.ModeleTrain.lier(SANG_TETE);
            var b = com.mojang.blaze3d.vertex.Tesselator.getInstance().getBuilder();
            b.begin(com.mojang.blaze3d.vertex.VertexFormat.Mode.QUADS, com.mojang.blaze3d.vertex.DefaultVertexFormat.POSITION_TEX_COLOR_NORMAL);
            boolean plein = ruban.faces(b, ox, oy, oz, p);
            var r = b.end();
            if (plein) {
                com.mojang.blaze3d.vertex.VertexBuffer v = tampon();
                v.bind();
                v.upload(r);
                v.drawWithShader(ps.last().pose(), proj, sh);
            } else {
                r.release();
            }
        }
        com.mojang.blaze3d.vertex.VertexBuffer.unbind();
        com.mojang.blaze3d.systems.RenderSystem.depthMask(true);
        com.mojang.blaze3d.systems.RenderSystem.enableCull();
        com.mojang.blaze3d.systems.RenderSystem.disableBlend();
    }

    private static com.mojang.blaze3d.vertex.VertexBuffer tampon;

    private static com.mojang.blaze3d.vertex.VertexBuffer tampon() {
        if (tampon == null) {
            tampon = new com.mojang.blaze3d.vertex.VertexBuffer(com.mojang.blaze3d.vertex.VertexBuffer.Usage.DYNAMIC);
        }
        return tampon;
    }

    private static void sommet(com.mojang.blaze3d.vertex.BufferBuilder b, float x, float y, float z, Vec3 dv, int s, double ox, double oy, double oz, float u, float v, float a) {
        b.vertex((float) (x + s * dv.x + ox), (float) (y + s * dv.y + oy), (float) (z + s * dv.z + oz)).uv(u, v).color(1f, 1f, 1f, a).normal(0f, 0f, 1f)
                .endVertex();
    }
}
