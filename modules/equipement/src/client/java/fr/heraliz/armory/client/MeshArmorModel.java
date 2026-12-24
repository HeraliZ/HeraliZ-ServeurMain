package fr.heraliz.armory.client;

import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.mojang.blaze3d.vertex.VertexFormat;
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

import java.nio.ByteBuffer;
import java.util.ArrayList;
import java.util.List;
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

    /**
     * Des faces qui se placent avec une seule pose : les cubes droits d'une partie, ceux qui partagent une meme inclinaison, ou ses surfaces libres.
     *
     * @param enfant partie inclinee qui les porte, ou null : dans le repere de la partie du corps
     * @param faces  {@link #STRIDE} nombres par sommet, positions en blocs
     */
    record Bloc(int partie, @Nullable ModelPart enfant, float[] faces) {
        int sommets() {
            return faces.length / STRIDE;
        }
    }

    /**
     * Le modele releve une fois, exactement comme Minecraft et Embeddium l'ecrivent : memes nombres, meme ordre des faces et des coins. Des pieces ont des faces
     * posees dans le meme plan (filtre d'un masque, poches) : le moindre arrondi different, ou un autre ordre, en montre une autre. C'est pour cela que les cubes
     * inclines gardent leur pose a eux au lieu d'etre tournes d'avance.
     */
    static final class Plat {
        /** Vide pour un modele a groupes mobiles (lunettes de vision nocturne) : il garde l'ancien chemin. */
        final Bloc[] blocs;
        /** Plans des faces de chaque bloc ({@link FacesCachees}) ; null tant qu'ils ne sont pas calcules. */
        @Nullable
        volatile float[][] plans;

        Plat(Bloc[] blocs) {
            this.blocs = blocs;
        }
    }

    /** Faux : ce modele a des groupes mobiles, il garde l'ancien chemin. */
    boolean aPlat() {
        return plat().blocs.length > 0;
    }

    private Plat plat() {
        if (plat == null) plat = new Plat(relever());
        return plat;
    }

    private Bloc[] relever() {
        for (Mesh m : list) if (m.group() != null || m.glow()) return new Bloc[0];
        List<Bloc> blocs = new ArrayList<>();
        // meme ordre que renderToBuffer : les cubes de chaque partie (tete, torse, bras, jambes), droits puis inclines ; ensuite les surfaces libres
        for (int i = 0; i < PARTS.length; i++) {
            ModelPart part = partAt(i);
            List<ModelPart> enfants = new ArrayList<>();
            boolean[] mobile = {false};
            part.visit(new PoseStack(), (repere, chemin, rang, cube) -> {
                if (chemin.isEmpty()) return;
                String nom = chemin.substring(1);
                mobile[0] |= nom.startsWith("g_") || nom.indexOf('/') >= 0;
                if (!mobile[0] && !enfants.contains(part.getChild(nom))) enfants.add(part.getChild(nom));
            });
            if (mobile[0]) return new Bloc[0];
            for (ModelPart e : enfants) e.visible = false;
            ajouter(blocs, i, null, dessines(part));
            for (ModelPart e : enfants) {
                e.visible = true;
                ajouter(blocs, i, e, dessines(e));
            }
        }
        for (Mesh m : list) {
            float[] f = m.data().clone();
            for (int k = 0; k < f.length; k += STRIDE) for (int c = 0; c < 3; c++) f[k + c] /= 16.0F;
            ajouter(blocs, m.part(), null, f);
        }
        return blocs.toArray(new Bloc[0]);
    }

    private static void ajouter(List<Bloc> blocs, int partie, @Nullable ModelPart enfant, float[] faces) {
        if (faces.length > 0) blocs.add(new Bloc(partie, enfant, faces));
    }

    /** Un seul tampon pour tous les releves : Minecraft ne rend jamais la memoire d'un tampon. */
    private static final BufferBuilder RELEVE = new BufferBuilder(4096);

    /** Ce que le jeu ecrit pour les cubes de cette partie, dans son propre repere (sa pose mise a zero, puis rendue). */
    private static float[] dessines(ModelPart p) {
        PartPose pose = p.storePose();
        boolean visible = p.visible, cache = p.skipDraw;
        p.loadPose(PartPose.ZERO);
        p.visible = true;
        p.skipDraw = false;
        RELEVE.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.NEW_ENTITY);
        try {
            p.render(new PoseStack(), RELEVE, 0, 0);
        } finally {
            p.loadPose(pose);
            p.visible = visible;
            p.skipDraw = cache;
        }
        BufferBuilder.RenderedBuffer fini = RELEVE.end();
        try {
            ByteBuffer b = fini.vertexBuffer();
            float[] f = new float[fini.drawState().vertexCount() * STRIDE];
            for (int k = 0, o = 0; k < f.length; k += STRIDE, o += EnvoisGroupes.OCTETS) {
                f[k] = b.getFloat(o);
                f[k + 1] = b.getFloat(o + 4);
                f[k + 2] = b.getFloat(o + 8);
                f[k + 3] = b.getFloat(o + 16);
                f[k + 4] = b.getFloat(o + 20);
                for (int c = 0; c < 3; c++) f[k + 5 + c] = b.get(o + 32 + c) / 127.0F;   // cube droit : -1, 0 ou 1
            }
            return f;
        } finally {
            fini.release();
        }
    }

    /** Pile a un seul etage : la pose d'une partie inclinee. */
    private static final PoseStack INCLINEE = new PoseStack();
    private boolean etudie;
    /** Une face est laissee si la camera est a plus d'un millimetre derriere son plan ; de profil, la carte graphique decide. */
    private static final float DERRIERE = -1.0E-3F;

    /**
     * Ecrit d'un coup les parties demandees (un bit chacune, dans l'ordre de {@link #PARTS}) dans un tampon regroupe, avec la pose du joueur. Memes points
     * que renderToBuffer, sans ajustement ; avec corps, les faces dont le dos ne se voit jamais sont laissees quand elles tournent le dos. Seulement si
     * {@link #aPlat}.
     *
     * @param image image de la piece
     * @param corps le corps du joueur est dessine dessous (faux : invisible, l'interieur des pieces se voit)
     */
    void ecrire(BufferBuilder tampon, Os os, int parties, int light, ResourceLocation image, boolean corps) {
        Bloc[] blocs = plat().blocs;
        float[][] plans = corps && triees ? plat.plans : null;
        if (!etudie) {
            etudie = true;
            FacesCachees.etudier(plat, image);
        }
        int n = 0;
        for (Bloc b : blocs) if ((parties >> b.partie & 1) != 0) n += b.sommets();
        if (n == 0) return;
        final long debut = EnvoisGroupes.place(tampon, n);
        long o = debut;
        for (int i = 0; i < blocs.length; i++) {
            Bloc b = blocs[i];
            if ((parties >> b.partie & 1) == 0) continue;
            Matrix4f m = os.poses[b.partie];
            Matrix3f nm = os.normales[b.partie];
            if (b.enfant != null) {
                PoseStack.Pose p = INCLINEE.last();
                p.pose().set(m);
                p.normal().set(nm);
                b.enfant.translateAndRotate(INCLINEE);
                m = p.pose();
                nm = p.normal();
            }
            o = ecrireBloc(o, b.faces, plans == null ? null : plans[i], m, nm, os.oeil, b.partie * 3, light);
        }
        EnvoisGroupes.ecrits(tampon, (int) ((o - debut) / EnvoisGroupes.OCTETS));
    }

    /** Le calcul de Minecraft et d'Embeddium, dans le meme ordre d'operations : un arrondi different deplacerait les faces posees dans le meme plan. */
    private static long ecrireBloc(long o, float[] f, @Nullable float[] plans, Matrix4f m, Matrix3f nm, float[] oeil, int e, int light) {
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
