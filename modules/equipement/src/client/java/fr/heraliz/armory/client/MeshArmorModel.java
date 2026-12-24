package fr.heraliz.armory.client;

import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultedVertexConsumer;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.noyau.client.EnvoisGroupes;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.model.geom.PartPose;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.LivingEntity;
import org.jetbrains.annotations.Nullable;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.joml.Vector4f;
import org.lwjgl.system.MemoryUtil;

import java.util.Arrays;
import java.util.Map;

/**
 * Modele d'armure : cubes vanilla (ModelPart) + surfaces libres (quadrilateres a sommets quelconques : coques de
 * casque, visieres, tubes de jumelles, palmes...) attachees a une partie du corps (tete, torse, bras, jambes ; 0.9.0 :
 * bras et jambes pour les combinaisons), ou a un groupe mobile de ces parties (cle "partie/groupe" : la surface suit la
 * charniere des lunettes). Les surfaces suivent la pose de leur partie (rotation de la tete, accroupi...), recoivent la
 * lumiere comme les cubes et respectent la visibilite des parties par slot. Les surfaces lumineuses (cle prefixee de
 * "!") ne sont dessinees que par renderGlow.
 * <p>0.9.0, superposition avec les ghillies (GearLayering) : chaque partie peut etre agrandie ou resserree autour d'un
 * point (« ajustement »), le temps d'un rendu (clearFit apres). Boites des cubes de chaque partie (toutes, et « de base » :
 * les grands cubes qui font la manche ou le torse) calculees une fois au chargement.
 */
public class MeshArmorModel extends HumanoidModel<LivingEntity> {
    /** Sommets par quadrilatere (4) x (x, y, z, u, v, nx, ny, nz) : positions en unites de modele, uv normalises. */
    public static final int STRIDE = 8;
    /** Parties, dans l'ordre des tableaux ci-dessous. */
    public static final String[] PARTS = {"head", "body", "right_arm", "left_arm", "right_leg", "left_leg"};

    private final Map<String, float[]> meshes;
    /**
     * Surfaces, cle deja lue (partie, groupe, lueur) : avant, chaque image recoupait la cle de chaque surface (indexOf,
     * substring, "g_" + ..., recherche du groupe) pour chaque piece de chaque joueur visible. Meme ordre que {@link #meshes}.
     */
    private final Mesh[] list;
    private final boolean glow;
    /** Tampons du calcul des sommets (fil du rendu seulement). */
    private final Vector4f tmpPos = new Vector4f();
    private final Vector3f tmpNormal = new Vector3f();

    /** Une surface : sommets, partie (index de {@link #PARTS}), groupe mobile (null : la partie elle-meme), lumineuse. */
    private record Mesh(float[] data, int part, @Nullable ModelPart group, boolean glow) {
    }
    /** Par partie : {min x, y, z, max x, y, z} de tous les cubes et surfaces, et des seuls cubes de base (null si aucun). */
    private final float[][] bounds, base;
    /** Ajustement par partie : {centre x, y, z (unites du modele), echelle x, y, z} ; actif si fitOn[i]. */
    private final float[][] fit = new float[6][6];
    private final boolean[] fitOn = new boolean[6];
    private boolean fitted;

    public MeshArmorModel(ModelPart root, Map<String, float[]> meshes, float[][] bounds, float[][] base) {
        super(root);
        this.meshes = meshes;
        this.glow = meshes.keySet().stream().anyMatch(k -> k.startsWith("!"));
        this.bounds = bounds;
        this.base = base;
        java.util.List<Mesh> l = new java.util.ArrayList<>();
        for (var e : meshes.entrySet()) {
            String key = e.getKey();
            boolean lueur = key.startsWith("!");
            if (lueur) key = key.substring(1);
            int slash = key.indexOf('/');
            int index = partIndex(slash < 0 ? key : key.substring(0, slash));
            if (index < 0) continue;
            ModelPart group = null;
            if (slash >= 0) {
                // meme regle qu'avant : une surface d'un groupe absent n'est jamais dessinee
                String child = "g_" + key.substring(slash + 1);
                ModelPart part = partAt(index);
                if (!part.hasChild(child)) continue;
                group = part.getChild(child);
            }
            l.add(new Mesh(e.getValue(), index, group, lueur));
        }
        this.list = l.toArray(new Mesh[0]);
    }

    // ------------------------------------------------------------------ ecriture directe (24/12, foule)

    /** Faux : cube par cube et sommet par sommet, comme avant (HeraliZ Capture mesure la difference). */
    public static boolean directe = true;
    /** Faux : les faces cachees sont envoyees quand meme ({@link FacesCachees} ; HeraliZ Capture mesure la difference). */
    public static boolean triees = true;
    private Plat plat;

    /** Un modele mis a plat une fois. */
    static final class Plat {
        /**
         * Cubes et surfaces de chaque partie : {@link #STRIDE} nombres par sommet, positions en blocs dans le repere de la partie, cubes inclines deja tournes.
         * Vide pour un modele a groupes mobiles (lunettes de vision nocturne) : il garde l'ancien chemin.
         */
        final float[][] faces;
        /** Plan de chaque face ({@link FacesCachees#plans}) ; null tant qu'ils ne sont pas calcules. */
        @Nullable
        volatile float[][] plans;

        Plat(float[][] faces) {
            this.faces = faces;
        }
    }

    /** Releve les sommets d'un cube au lieu de les dessiner. */
    private static final class Releve extends DefaultedVertexConsumer {
        private float[] f = new float[1024];
        private int n;

        @Override
        public void vertex(float x, float y, float z, float r, float g, float b, float a, float u, float v, int overlay, int light, float nx, float ny, float nz) {
            ajouter(x, y, z, u, v, nx, ny, nz);
        }

        void ajouter(float x, float y, float z, float u, float v, float nx, float ny, float nz) {
            if (n + STRIDE > f.length) f = Arrays.copyOf(f, f.length * 2);
            f[n++] = x;
            f[n++] = y;
            f[n++] = z;
            f[n++] = u;
            f[n++] = v;
            f[n++] = nx;
            f[n++] = ny;
            f[n++] = nz;
        }

        @Override
        public VertexConsumer vertex(double x, double y, double z) {
            throw new UnsupportedOperationException();
        }

        @Override
        public VertexConsumer color(int r, int g, int b, int a) {
            throw new UnsupportedOperationException();
        }

        @Override
        public VertexConsumer uv(float u, float v) {
            throw new UnsupportedOperationException();
        }

        @Override
        public VertexConsumer overlayCoords(int u, int v) {
            throw new UnsupportedOperationException();
        }

        @Override
        public VertexConsumer uv2(int u, int v) {
            throw new UnsupportedOperationException();
        }

        @Override
        public VertexConsumer normal(float x, float y, float z) {
            throw new UnsupportedOperationException();
        }

        @Override
        public void endVertex() {
            throw new UnsupportedOperationException();
        }
    }

    /** Faux : ce modele a des groupes mobiles, il garde l'ancien chemin. */
    boolean aPlat() {
        return plat().faces.length > 0;
    }

    private Plat plat() {
        if (plat == null) plat = new Plat(mettreAPlat());
        return plat;
    }

    private float[][] mettreAPlat() {
        for (Mesh m : list) if (m.group() != null || m.glow()) return new float[0][];
        float[][] p = new float[PARTS.length][];
        for (int i = 0; i < p.length; i++) {
            ModelPart part = partAt(i);
            Releve r = new Releve();
            PartPose pose = part.storePose();
            part.loadPose(PartPose.ZERO);
            boolean[] mobile = {false};
            part.visit(new PoseStack(), (repere, chemin, rang, cube) -> {
                mobile[0] |= chemin.contains("/g_");
                cube.compile(repere, r, 0, 0, 1.0F, 1.0F, 1.0F, 1.0F);
            });
            part.loadPose(pose);
            if (mobile[0]) return new float[0][];
            for (Mesh m : list) {
                if (m.part() != i) continue;
                float[] d = m.data();
                for (int k = 0; k < d.length; k += STRIDE) r.ajouter(d[k] / 16.0F, d[k + 1] / 16.0F, d[k + 2] / 16.0F, d[k + 3], d[k + 4], d[k + 5], d[k + 6], d[k + 7]);
            }
            p[i] = Arrays.copyOf(r.f, r.n);
        }
        return p;
    }

    /**
     * Ecrit d'un coup les parties demandees (un bit chacune, dans l'ordre de {@link #PARTS}) dans un tampon regroupe, avec la pose du joueur. Memes points
     * que renderToBuffer, sans ajustement ; avec corps, les faces dont le dos ne se voit jamais sont laissees quand elles tournent le dos. Seulement si
     * {@link #aPlat}.
     *
     * @param image image de la piece
     * @param corps le corps du joueur est dessine dessous (faux : invisible, l'interieur des pieces se voit)
     */
    void ecrire(BufferBuilder tampon, Os os, int parties, int light, ResourceLocation image, boolean corps) {
        float[][] p = plat().faces, plans = corps && triees ? plat.plans : null;
        if (!etudie) {
            etudie = true;
            FacesCachees.etudier(plat, image);
        }
        int n = 0;
        for (int i = 0; i < p.length; i++) if ((parties >> i & 1) != 0) n += p[i].length / STRIDE;
        if (n == 0) return;
        final long debut = EnvoisGroupes.place(tampon, n);
        long o = debut;
        for (int i = 0; i < p.length; i++) {
            if ((parties >> i & 1) != 0) o = ecrirePartie(o, p[i], plans == null ? null : plans[i], os.poses[i], os.normales[i], os.oeil, i * 3, light);
        }
        EnvoisGroupes.ecrits(tampon, (int) ((o - debut) / EnvoisGroupes.OCTETS));
    }

    private boolean etudie;
    /** Une face est laissee si la camera est a plus d'un millimetre derriere son plan ; de profil, la carte graphique decide. */
    private static final float DERRIERE = -1.0E-3F;

    private static long ecrirePartie(long o, float[] f, @Nullable float[] plans, Matrix4f m, Matrix3f nm, float[] oeil, int e, int light) {
        final float ex = oeil[e], ey = oeil[e + 1], ez = oeil[e + 2];
        final float m00 = m.m00(), m01 = m.m01(), m02 = m.m02(), m10 = m.m10(), m11 = m.m11(), m12 = m.m12();
        final float m20 = m.m20(), m21 = m.m21(), m22 = m.m22(), m30 = m.m30(), m31 = m.m31(), m32 = m.m32();
        final float n00 = nm.m00(), n01 = nm.m01(), n02 = nm.m02(), n10 = nm.m10(), n11 = nm.m11(), n12 = nm.m12(), n20 = nm.m20(), n21 = nm.m21(), n22 = nm.m22();
        float nx = Float.NaN, ny = 0.0F, nz = 0.0F;
        int normale = 0;
        for (int k = 0; k < f.length; k += STRIDE) {
            if (plans != null && (k & 4 * STRIDE - 1) == 0) {
                int q = k / STRIDE;   // quatre nombres par face, quatre sommets par face
                if (plans[q] * ex + plans[q + 1] * ey + plans[q + 2] * ez + plans[q + 3] < DERRIERE) {
                    k += 3 * STRIDE;
                    continue;
                }
            }
            float x = f[k + 5], y = f[k + 6], z = f[k + 7];
            if (x != nx || y != ny || z != nz) {
                nx = x;
                ny = y;
                nz = z;
                normale = octet(n00 * x + (n10 * y + n20 * z)) | octet(n01 * x + (n11 * y + n21 * z)) << 8 | octet(n02 * x + (n12 * y + n22 * z)) << 16;
            }
            x = f[k];
            y = f[k + 1];
            z = f[k + 2];
            MemoryUtil.memPutFloat(o, m00 * x + (m10 * y + (m20 * z + m30)));
            MemoryUtil.memPutFloat(o + 4, m01 * x + (m11 * y + (m21 * z + m31)));
            MemoryUtil.memPutFloat(o + 8, m02 * x + (m12 * y + (m22 * z + m32)));
            MemoryUtil.memPutInt(o + 12, -1);
            MemoryUtil.memPutFloat(o + 16, f[k + 3]);
            MemoryUtil.memPutFloat(o + 20, f[k + 4]);
            MemoryUtil.memPutInt(o + 24, OverlayTexture.NO_OVERLAY);
            MemoryUtil.memPutInt(o + 28, light);
            MemoryUtil.memPutInt(o + 32, normale);
            o += EnvoisGroupes.OCTETS;
        }
        return o;
    }

    /** Comme Minecraft et Embeddium : (int) (borne a +- 1, x 127), un octet. */
    private static int octet(float c) {
        return (int) (Math.max(-1.0F, Math.min(1.0F, c)) * 127.0F) & 255;
    }

    /** Le modele a des surfaces lumineuses (objectifs de jumelles). */
    public boolean hasGlow() {
        return glow;
    }

    public static int partIndex(String name) {
        for (int i = 0; i < PARTS.length; i++) if (PARTS[i].equals(name)) return i;
        return -1;
    }

    @Nullable
    public float[] bounds(int part) {
        return bounds[part];
    }

    @Nullable
    public float[] base(int part) {
        return base[part];
    }

    // ------------------------------------------------------------------ ajustements (superposition avec les ghillies)

    /** Agrandit (ou resserre) la partie autour du point (cx, cy, cz), en unites du modele, pour le prochain rendu. */
    public void fit(int part, float cx, float cy, float cz, float sx, float sy, float sz) {
        if (part < 0 || (sx == 1.0F && sy == 1.0F && sz == 1.0F)) return;
        float[] f = fit[part];
        f[0] = cx;
        f[1] = cy;
        f[2] = cz;
        f[3] = sx;
        f[4] = sy;
        f[5] = sz;
        fitOn[part] = true;
        fitted = true;
    }

    /** Retire les ajustements (le modele est partage entre toutes les entites qui portent la piece). */
    public void clearFit() {
        if (!fitted) return;
        for (int i = 0; i < fitOn.length; i++) fitOn[i] = false;
        fitted = false;
    }

    private ModelPart partAt(int i) {
        return switch (i) {
            case 0 -> this.head;
            case 1 -> this.body;
            case 2 -> this.rightArm;
            case 3 -> this.leftArm;
            case 4 -> this.rightLeg;
            default -> this.leftLeg;
        };
    }

    private void applyFit(PoseStack pose, int i) {
        float[] f = fit[i];
        pose.translate(f[0] / 16.0F, f[1] / 16.0F, f[2] / 16.0F);
        pose.scale(f[3], f[4], f[5]);
        pose.translate(-f[0] / 16.0F, -f[1] / 16.0F, -f[2] / 16.0F);
    }

    @Override
    public void renderToBuffer(PoseStack pose, VertexConsumer consumer, int light, int overlay, float r, float g, float b, float a) {
        if (!fitted) {
            super.renderToBuffer(pose, consumer, light, overlay, r, g, b, a);
        } else {
            // partie par partie (ajustements actifs : joueurs et mannequin seulement, jamais de tete de bebe)
            this.hat.render(pose, consumer, light, overlay, r, g, b, a);
            for (int i = 0; i < PARTS.length; i++) {
                ModelPart part = partAt(i);
                if (!fitOn[i]) {
                    part.render(pose, consumer, light, overlay, r, g, b, a);
                    continue;
                }
                if (!part.visible) continue;
                pose.pushPose();
                part.translateAndRotate(pose);
                applyFit(pose, i);
                PartPose saved = part.storePose();
                part.loadPose(PartPose.ZERO);
                part.render(pose, consumer, light, overlay, r, g, b, a);
                part.loadPose(saved);
                pose.popPose();
            }
        }
        for (Mesh m : list) {
            if (!m.glow()) renderMesh(pose, consumer, m.part(), m.group(), m.data(), light, overlay, r, g, b, a);
        }
    }

    /** Surfaces d'une seule partie (bras a la premiere personne), sans groupe mobile ni lueur. */
    public void renderPart(PoseStack pose, VertexConsumer consumer, String partName, int light, int overlay) {
        float[] data = meshes.get(partName);
        if (data == null) return;
        int slash = partName.indexOf('/');
        int index = partIndex(slash < 0 ? partName : partName.substring(0, slash));
        if (index < 0) return;
        ModelPart group = null;
        if (slash >= 0) {
            String child = "g_" + partName.substring(slash + 1);
            if (!partAt(index).hasChild(child)) return;
            group = partAt(index).getChild(child);
        }
        renderMesh(pose, consumer, index, group, data, light, overlay, 1.0F, 1.0F, 1.0F, 1.0F);
    }

    /** Surfaces lumineuses en pleine lumiere, intensite k (0..1, estompee avec la distance) : a dessiner dans un tampon
     *  additif (RenderType.eyes). */
    public void renderGlow(PoseStack pose, VertexConsumer consumer, float k) {
        for (Mesh m : list) {
            if (m.glow()) {
                renderMesh(pose, consumer, m.part(), m.group(), m.data(), LightTexture.FULL_BRIGHT, OverlayTexture.NO_OVERLAY, k, k, k, 1.0F);
            }
        }
    }

    private void renderMesh(PoseStack pose, VertexConsumer consumer, int index, @Nullable ModelPart group, float[] data, int light,
                            int overlay, float r, float g, float b, float a) {
        ModelPart part = partAt(index);
        if (!part.visible || part.skipDraw) return;
        if (group != null && !group.visible) return;
        pose.pushPose();
        if (this.young && index == 0) {
            // tete des bebes : meme mise a l'echelle que HumanoidModel (AgeableListModel)
            pose.scale(0.75F, 0.75F, 0.75F);
            pose.translate(0.0F, 1.0F, 0.0F);
        }
        part.translateAndRotate(pose);
        if (fitOn[index]) applyFit(pose, index);
        if (group != null) group.translateAndRotate(pose);
        PoseStack.Pose last = pose.last();
        Matrix4f m = last.pose();
        Matrix3f nm = last.normal();
        Vector4f p = tmpPos;
        Vector3f n = tmpNormal;
        for (int i = 0; i < data.length; i += STRIDE) {
            p.set(data[i] / 16.0F, data[i + 1] / 16.0F, data[i + 2] / 16.0F, 1.0F);
            m.transform(p);
            n.set(data[i + 5], data[i + 6], data[i + 7]);
            nm.transform(n);
            consumer.vertex(p.x(), p.y(), p.z(), r, g, b, a, data[i + 3], data[i + 4], overlay, light, n.x(), n.y(), n.z());
        }
        pose.popPose();
    }
}
