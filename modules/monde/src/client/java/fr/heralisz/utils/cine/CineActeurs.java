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
 * coulures, fissures, lambeaux restés collés ; Sang : la traînée de la tête arrachée et ses coulures). Rien n'existe hors de la cinématique.
 */
@OnlyIn(Dist.CLIENT)
public final class CineActeurs {
    static final List<Goule> GOULES = new ArrayList<>();
    static final List<Trace> TRACES = new ArrayList<>();
    static Corps corps;
    static Sang sang;

    private CineActeurs() {}

    static ResourceLocation tex(String nom) {
        return new ResourceLocation(HeraliszUtils.MODID, "textures/cine/" + nom + ".png");
    }

    static void vider() {
        GOULES.clear();
        TRACES.clear();
        sang = null;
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
        if (sang != null) {
            sang.tick();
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
            this.tex = tex.equals("fissures") ? FISSURES : CineActeurs.tex(tex);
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

    /** Le sang de la tête sur la vitre (z constant), en un seul envoi : la traînée étalée le long de son chemin, et seize coulures qui en
     *  partent. Chacune descend à son allure, s'arrête, repart, sa goutte au bout ; certaines rejoignent leur voisine (qui repart plus
     *  chargée), d'autres vont jusqu'au rebord de la baie, où elles s'étalent en flaque. Tout est réservé d'avance : rien d'alloué à
     *  l'image. Image « sang_tete » : outils/cine_decor/traces.py, 128 points de côté, 1/116 de bloc chacun. */
    static final class Sang {
        static final int COULURES = 16;
        private static final int MAX = 40, PAS = 12;
        /** Un point de l'image, en blocs, et sa part de l'image. */
        private static final float P = 1.1f / 128f, U = 1f / 128f;
        private final float[] px = new float[MAX], py = new float[MAX], chemin = new float[MAX];
        private int n;
        final float z, demi, rebord;
        float x, y, xo, yo;
        /** Coulures : coudes déjà passés, bout (et celui du tick d'avant), allure, décalage de ses arrêts, où elle finit, celle qu'elle
         *  rejoint (-1 : aucune), élan pris d'une autre, largeur et goutte (0 à 3), état (0 : pas née, 1 : coule, 2 : finie, 3 : flaque). */
        private final float[] cx = new float[COULURES * PAS], cy = new float[COULURES * PAS], bx = new float[COULURES], by = new float[COULURES], bxo = new float[COULURES],
                byo = new float[COULURES], allure = new float[COULURES], fin = new float[COULURES], flaque = new float[COULURES], flaqueO = new float[COULURES];
        private final int[] cn = new int[COULURES], phase = new int[COULURES], vers = new int[COULURES], elan = new int[COULURES], larg = new int[COULURES], goutte = new int[COULURES],
                etat = new int[COULURES];

        Sang(float z, float demi, float rebord) {
            this.z = z;
            this.demi = demi;
            this.rebord = rebord;
        }

        /** Fin de tick : l'état courant devient l'état d'avant. */
        void tick() {
            xo = x;
            yo = y;
            System.arraycopy(bx, 0, bxo, 0, COULURES);
            System.arraycopy(by, 0, byo, 0, COULURES);
            System.arraycopy(flaque, 0, flaqueO, 0, COULURES);
        }

        /** Le bout de la traînée avance (une fois par tick). */
        void aller(double nx, double ny) {
            x = (float) nx;
            y = (float) ny;
            if (n == 0) {
                px[0] = xo = x;
                py[n++] = yo = y;
                return;
            }
            float dx = x - px[n - 1], dy = y - py[n - 1];
            if (n < MAX - 1 && dx * dx + dy * dy > 0.0016f) {
                chemin[n] = chemin[n - 1] + Mth.sqrt(dx * dx + dy * dy);
                px[n] = x;
                py[n++] = y;
            }
        }

        boolean nee(int i) {
            return etat[i] != 0;
        }

        /** Une coulure part de (x, y) ; longueur : jusqu'où elle descend (le rebord au plus). */
        void naitre(int i, double x, double y, int largeur, float allure, int phase, float longueur, int vers) {
            etat[i] = 1;
            cn[i] = 1;
            cx[i * PAS] = bx[i] = bxo[i] = (float) x;
            cy[i * PAS] = by[i] = byo[i] = (float) y;
            larg[i] = goutte[i] = largeur;
            this.allure[i] = allure;
            this.phase[i] = phase;
            this.vers[i] = vers;
            fin[i] = Math.max(rebord, (float) y - longueur);
        }

        /** Où passe la coulure j à la hauteur y ; NaN si elle n'y est pas (encore). */
        private float passe(int j, float y) {
            if (etat[j] == 0 || y > cy[j * PAS] || y < by[j]) {
                return Float.NaN;
            }
            float x1 = bx[j], y1 = by[j];
            for (int k = cn[j] - 1; k >= 0; k--) {
                float x0 = cx[j * PAS + k], y0 = cy[j * PAS + k];
                if (y <= y0) {
                    return Mth.lerp((y - y1) / Math.max(1e-5f, y0 - y1), x1, x0);
                }
                x1 = x0;
                y1 = y0;
            }
            return x1;
        }

        /** Les coulures descendent d'un tick. */
        void couler(int t) {
            for (int i = 0; i < COULURES; i++) {
                if (etat[i] == 3) {
                    flaque[i] = Math.min(larg[i] > 1 ? 26 * P : 18 * P, flaque[i] + 0.0016f);
                }
                if (etat[i] != 1) {
                    continue;
                }
                int periode = 23 + 6 * (i * 7 % 5);
                float s = Math.floorMod(t + phase[i], periode) / (float) periode, v = allure[i] * (s < 0.48f ? 1.9f * (1f - 1.5f * s) : 0f);      // elle part vite, ralentit, s'arrête
                if (elan[i] > 0) {
                    elan[i]--;
                    v = allure[i] * 1.7f;
                }
                if (v <= 0f) {
                    continue;
                }
                by[i] -= v;
                float but = vers[i] < 0 || cy[i * PAS] - by[i] < 0.07f ? Float.NaN : passe(vers[i], by[i]);
                if (!Float.isNaN(but)) {                                      // attirée par sa voisine : elle oblique, la rejoint
                    bx[i] += Mth.clamp(but - bx[i], -v * 0.8f, v * 0.8f);
                    if (Math.abs(but - bx[i]) < 0.004f) {
                        etat[i] = 2;
                        goutte[i] = -1;
                        int j = vers[i];
                        if (etat[j] == 1) {
                            elan[j] = 16;
                            goutte[j] = Math.min(3, goutte[j] + 1);
                            fin[j] = Math.max(rebord, fin[j] - 0.12f);
                        }
                    }
                } else {
                    bx[i] += 0.16f * v * Mth.sin(by[i] * 31f + phase[i]);
                }
                if (by[i] <= fin[i]) {
                    by[i] = fin[i];
                    etat[i] = fin[i] <= rebord ? 3 : 2;
                    if (etat[i] == 3) {
                        goutte[i] = -1;
                    }
                }
                int k = i * PAS + cn[i];
                if (cn[i] < PAS && cy[k - 1] - by[i] > 0.055f) {
                    cx[k] = bx[i];
                    cy[k] = by[i];
                    cn[i]++;
                }
            }
        }

        private float ax(int i, float fx) {
            return i < 0 ? px[0] : i >= n ? fx : px[i];
        }

        private float ay(int i, float fy) {
            return i < 0 ? py[0] : i >= n ? fy : py[i];
        }

        private void quad(com.mojang.blaze3d.vertex.BufferBuilder b, float x0, float y0, float x1, float y1, float w, float u, float v0, float v1, float lu, double ox, double oy, double oz) {
            point(b, x1 - w, y1, u, v1, 1f, ox, oy, oz);
            point(b, x1 + w, y1, u + lu, v1, 1f, ox, oy, oz);
            point(b, x0 + w, y0, u + lu, v0, 1f, ox, oy, oz);
            point(b, x0 - w, y0, u, v0, 1f, ox, oy, oz);
        }

        /** Les faces : coulures, gouttes, flaques, puis la traînée (image étirée sur 1,1 bloc, sang qui s'amincit au bout). */
        private boolean faces(com.mojang.blaze3d.vertex.BufferBuilder b, double ox, double oy, double oz, float p) {
            boolean rien = true;
            for (int i = 0; i < COULURES; i++) {
                if (etat[i] == 0) {
                    continue;
                }
                float fx = Mth.lerp(p, bxo[i], bx[i]), fy = Mth.lerp(p, byo[i], by[i]), l = 0f;
                int px4 = larg[i] + 2;
                float w = px4 * P / 2, u = (4 + 10 * larg[i]) * U, y0 = cy[i * PAS];
                for (int k = 0; k < cn[i]; k++) {
                    boolean bout = k == cn[i] - 1;
                    float xa = cx[i * PAS + k], ya = cy[i * PAS + k], xb = bout ? fx : cx[i * PAS + k + 1], yb = bout ? fy : cy[i * PAS + k + 1];
                    if (ya - yb < 1e-5f) {
                        continue;
                    }
                    quad(b, xa, ya, xb, yb, w, u, (60 + Math.min(64f, (y0 - ya) / P)) * U, (60 + Math.min(64f, (y0 - yb) / P)) * U, px4 * U, ox, oy, oz);
                    rien = false;
                }
                int g = goutte[i];
                if (g >= 0) {
                    float h = (g + 6) * P;
                    quad(b, fx, fy + h * 0.6f, fx, fy - h * 0.4f, (g + 4) * P / 2, (46 + 12 * g) * U, 60 * U, (66 + g) * U, (g + 4) * U, ox, oy, oz);
                    rien = false;
                } else if (etat[i] == 3) {
                    int grande = larg[i] > 1 ? 0 : 1;
                    float d = Mth.lerp(p, flaqueO[i], flaque[i]) / 2, h = (5 - grande) * P;
                    quad(b, fx, rebord + h - 0.004f, fx, rebord - 0.004f, d, 46 * U, (80 + 10 * grande) * U, (85 + 9 * grande) * U, (26 - 8 * grande) * U, ox, oy, oz);
                    rien = false;
                }
            }
            if (n == 0) {
                return !rien;
            }
            float fx = Mth.lerp(p, xo, x), fy = Mth.lerp(p, yo, y), d = 0, gx = 0, gy = 0, hx = 0, hy = 0, u = 0, au = 0, bas = 56 * U;
            float longueur = chemin[n - 1] + Mth.sqrt((fx - px[n - 1]) * (fx - px[n - 1]) + (fy - py[n - 1]) * (fy - py[n - 1]));
            for (int i = 0; i <= n; i++) {
                float mx = ax(i, fx), my = ay(i, fy), tx = ax(i + 1, fx) - ax(i - 1, fx), ty = ay(i + 1, fy) - ay(i - 1, fy), l = Mth.sqrt(tx * tx + ty * ty);
                if (l < 1e-5f) {
                    continue;
                }
                float qx = ax(i - 1, fx), qy = ay(i - 1, fy);
                d += Mth.sqrt((mx - qx) * (mx - qx) + (my - qy) * (my - qy));
                float wx = -ty / l * demi, wy = tx / l * demi, v = d / 1.1f, av = Mth.clamp((longueur - d) / 0.07f, 0f, 1f);
                if (wy < 0) {                                                 // le haut de l'image toujours en haut de la vitre, où que la tête aille
                    wx = -wx;
                    wy = -wy;
                }
                if (i > 0) {
                    point(b, gx, gy, u, bas, au, ox, oy, oz);
                    point(b, mx - wx, my - wy, v, bas, av, ox, oy, oz);
                    point(b, mx + wx, my + wy, v, 0f, av, ox, oy, oz);
                    point(b, hx, hy, u, 0f, au, ox, oy, oz);
                    rien = false;
                }
                gx = mx - wx;
                gy = my - wy;
                hx = mx + wx;
                hy = my + wy;
                u = v;
                au = av;
            }
            return !rien;
        }

        private void point(com.mojang.blaze3d.vertex.BufferBuilder b, float x, float y, float u, float v, float a, double ox, double oy, double oz) {
            b.vertex((float) (x + ox), (float) (y + oy), (float) (z + oz)).uv(u, v).color(1f, 1f, 1f, a).normal(0f, 0f, 1f).endVertex();
        }
    }

    private static final ResourceLocation SANG_TETE = tex("sang_tete"), FISSURES = tex("fissures");

    /** Le sang prend moins la lampe et garde un fond à lui : ni rouge vif sous la lampe, ni noir quand la lumière baisse. */
    private static void eclat(net.minecraft.client.renderer.ShaderInstance sh, boolean sang) {
        sh.safeGetUniform("Eclat").set(sang ? 0.34f : 0.10f, 1f, sang ? 0.34f : 1f, 0f);
    }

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
        if (!Cinematique.actif() || TRACES.isEmpty() && sang == null || !CineLumiere.pret()) {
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
            eclat(sh, t.tex != FISSURES);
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
        if (sang != null) {                                                   // par-dessus l'éclaboussure : coulures et traînée, d'un seul envoi
            eclat(sh, true);
            fr.heralisz.utils.train.ModeleTrain.lier(SANG_TETE);
            var b = com.mojang.blaze3d.vertex.Tesselator.getInstance().getBuilder();
            b.begin(com.mojang.blaze3d.vertex.VertexFormat.Mode.QUADS, com.mojang.blaze3d.vertex.DefaultVertexFormat.POSITION_TEX_COLOR_NORMAL);
            boolean plein = sang.faces(b, ox, oy, oz, p);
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
