package com.caracrea.client;

import com.caracrea.CaraCreaConfig;
import com.caracrea.perso2.Atelier2;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.LivingEntity;
import org.joml.Matrix3f;
import org.joml.Matrix4f;

/**
 * Le corps d'un personnage version 2, prêt à dessiner : ses volumes (fabriqués une fois, {@link Atelier2}) et son image. Il se pose sur les
 * six os d'un modèle de Minecraft (celui du joueur, celui d'un PNJ) : il suit donc toutes les animations, les armures et les objets tenus se
 * placent comme avant. À chaque image : une pose par os, puis les points envoyés tels quels ; rien n'est créé ni calculé d'avance.
 */
public final class Corps2 {
    private static final float UNITE = 1 / 16F;
    /** Les familles dessinées dans l'ordre : le corps d'abord, les cheveux (bords découpés) en dernier. */
    private static final int[] ORDRE = {Atelier2.CORPS, Atelier2.RELIEF, Atelier2.ACC_HAUT, Atelier2.ACC_BAS, Atelier2.BOUT};

    private final Atelier2.Maille maille;
    private final ResourceLocation image;

    Corps2(Atelier2.Maille maille, ResourceLocation image) {
        this.maille = maille;
        this.image = image;
    }

    public ResourceLocation image() {
        return image;
    }

    /** Nombre de faces du personnage (une pose de mains). */
    public int faces() {
        return maille.nombre;
    }

    /**
     * Les familles de volumes à cacher sous l'équipement (un bit par famille de {@link Atelier2}) : cheveux, nez, oreilles et barbe sous un
     * casque ou une capuche, col et capuche sous un plastron, poches sous un pantalon d'armure, bout des chaussures sous des bottes.
     */
    public static int cachees(LivingEntity porteur, boolean capuche) {
        int cachees = 0;
        if (capuche || !porteur.getItemBySlot(EquipmentSlot.HEAD).isEmpty() && CaraCreaConfig.CLIENT.hideHairUnderHelmet.get()) {
            cachees |= 1 << Atelier2.CHEVEUX | 1 << Atelier2.RELIEF;
        }
        if (!porteur.getItemBySlot(EquipmentSlot.CHEST).isEmpty()) {
            cachees |= 1 << Atelier2.ACC_HAUT;
        }
        if (!porteur.getItemBySlot(EquipmentSlot.LEGS).isEmpty()) {
            cachees |= 1 << Atelier2.ACC_BAS;
        }
        if (!porteur.getItemBySlot(EquipmentSlot.FEET).isEmpty()) {
            cachees |= 1 << Atelier2.BOUT;
        }
        return cachees;
    }

    /** La pose de la main droite (poids fort) et de la main gauche : refermée sur l'objet tenu, sinon au repos. */
    public static int mains(LivingEntity porteur) {
        boolean droitier = porteur.getMainArm() == HumanoidArm.RIGHT;
        boolean principale = !porteur.getMainHandItem().isEmpty();
        boolean seconde = !porteur.getOffhandItem().isEmpty();
        int droite = (droitier ? principale : seconde) ? Atelier2.MAIN_PRISE : Atelier2.MAIN_REPOS;
        int gauche = (droitier ? seconde : principale) ? Atelier2.MAIN_PRISE : Atelier2.MAIN_REPOS;
        return droite << 4 | gauche;
    }

    /** Le type de rendu : découpé net quand rien n'est à demi transparent, sinon mélangé (sans tri : les cheveux passent en dernier). */
    public RenderType rendu(int cachees, float alpha) {
        if (alpha < 1 || !DetailLayer.sansTri) {
            return RenderType.entityTranslucent(image);
        }
        return CorpsRendu.corps(image, maille.ajoure);
    }

    public void dessiner(PoseStack pose, MultiBufferSource buffers, HumanoidModel<?> os, int light, int overlay, float alpha, int cachees, int mains) {
        dessiner(pose, buffers.getBuffer(rendu(cachees, alpha)), os, light, overlay, alpha, cachees, mains);
    }

    /**
     * Dessine le corps sur les os du modèle. {@code cachees} : voir {@link #cachees} ; {@code mains} : voir {@link #mains}
     * (pose de la main droite sur les bits 4 à 7, de la gauche sur les bits 0 à 3).
     */
    public void dessiner(PoseStack pose, VertexConsumer buffer, HumanoidModel<?> os, int light, int overlay, float alpha, int cachees, int mains) {
        for (int i = 0; i < Atelier2.OS; i++) {
            ModelPart part = os(os, i);
            pose.pushPose();
            part.translateAndRotate(pose);
            Matrix4f m = pose.last().pose();
            Matrix3f n = pose.last().normal();
            for (int famille : ORDRE) {
                if ((cachees & 1 << famille) == 0) {
                    envoyer(maille.faces[i * Atelier2.FAMILLES + famille], buffer, m, n, light, overlay, alpha);
                }
            }
            if (i == 2 || i == 3) {
                int poseMain = i == 2 ? mains >> 4 & 15 : mains & 15;
                float[] main = maille.mains[Math.min(Atelier2.POSES - 1, poseMain) * 2 + i - 2];
                envoyer(main != null ? main : maille.mains[i - 2], buffer, m, n, light, overlay, alpha);
            }
            pose.popPose();
        }
        if ((cachees & 1 << Atelier2.CHEVEUX) == 0) {
            for (int i = 0; i < Atelier2.OS; i++) {
                float[] cheveux = maille.faces[i * Atelier2.FAMILLES + Atelier2.CHEVEUX];
                if (cheveux != null) {
                    pose.pushPose();
                    os(os, i).translateAndRotate(pose);
                    envoyer(cheveux, buffer, pose.last().pose(), pose.last().normal(), light, overlay, alpha);
                    pose.popPose();
                }
            }
        }
    }

    private static ModelPart os(HumanoidModel<?> modele, int os) {
        return switch (os) {
            case 0 -> modele.head;
            case 1 -> modele.body;
            case 2 -> modele.rightArm;
            case 3 -> modele.leftArm;
            case 4 -> modele.rightLeg;
            default -> modele.leftLeg;
        };
    }

    private static void envoyer(float[] f, VertexConsumer buffer, Matrix4f m, Matrix3f n, int light, int overlay, float alpha) {
        if (f == null) {
            return;
        }
        float m00 = m.m00() * UNITE, m01 = m.m01() * UNITE, m02 = m.m02() * UNITE;
        float m10 = m.m10() * UNITE, m11 = m.m11() * UNITE, m12 = m.m12() * UNITE;
        float m20 = m.m20() * UNITE, m21 = m.m21() * UNITE, m22 = m.m22() * UNITE;
        float m30 = m.m30(), m31 = m.m31(), m32 = m.m32();
        for (int q = 0; q < f.length; q += Atelier2.PAS) {
            float x = f[q + 20], y = f[q + 21], z = f[q + 22];
            float nx = n.m00() * x + n.m10() * y + n.m20() * z;
            float ny = n.m01() * x + n.m11() * y + n.m21() * z;
            float nz = n.m02() * x + n.m12() * y + n.m22() * z;
            for (int k = q; k < q + 20; k += 5) {
                x = f[k];
                y = f[k + 1];
                z = f[k + 2];
                buffer.vertex(m00 * x + m10 * y + m20 * z + m30, m01 * x + m11 * y + m21 * z + m31, m02 * x + m12 * y + m22 * z + m32,
                        1, 1, 1, alpha, f[k + 3], f[k + 4], overlay, light, nx, ny, nz);
            }
        }
    }
}
