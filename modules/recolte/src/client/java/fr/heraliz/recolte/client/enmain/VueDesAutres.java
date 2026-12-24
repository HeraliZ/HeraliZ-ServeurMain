package fr.heraliz.recolte.client.enmain;

import fr.heraliz.recolte.objets.OutilRecolte;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.LivingEntity;
import org.joml.Matrix3f;

/**
 * Outil de récolte vu des autres (et de soi, vue de dos ; A_FAIRE §7) : pose de bras à deux mains ({@code HumanoidModel.ArmPose},
 * comme {@code TenueExplosifs.ARM_POSE} de CRac), calculée par {@link PoseCorps} : le bras de la main principale et l'outil suivent
 * le geste du coup, le buste tourne avec les épaules, l'autre main reste sur le manche. Le geste de Minecraft (coup d'un seul
 * bras) est retiré pendant qu'on tient l'outil, et ce que Minecraft ajoute après la pose (accroupi, respiration) est compensé.
 * <p>L'orientation de l'outil dans la main ({@link #tenue}) est lue juste après par le rendu de l'objet ({@link RenduOutilObjet}) :
 * Minecraft dessine l'objet tenu tout de suite après avoir posé le modèle, joueur par joueur.</p>
 */
public final class VueDesAutres {
    /** Pose à deux bras, donnée pour la main principale ({@link ExtensionsOutil#getArmPose}). */
    public static final HumanoidModel.ArmPose POSE = HumanoidModel.ArmPose.create("HERALIZ_RECOLTE_OUTIL", true, VueDesAutres::bras);

    private static final PoseCorps CORPS = new PoseCorps();
    /** Vrai entre la pose du corps et le dessin de l'outil dans sa main. */
    private static boolean pose;

    private VueDesAutres() {
    }

    /** Où la main principale tient le manche (m depuis le bas), pour le corps qui vient d'être posé. */
    static float prise() {
        return CORPS.prise;
    }

    /** Orientation de l'outil dans le bras qui vient d'être posé (droitier), null si aucun corps n'attend son outil. Lue une fois. */
    static Matrix3f tenue() {
        boolean p = pose;
        pose = false;
        return p ? CORPS.outil : null;
    }

    /** Pose des deux bras (appelée par HumanoidModel.setupAnim, pour la main principale). */
    private static void bras(HumanoidModel<?> m, LivingEntity e, HumanoidArm principal) {
        if (PremierePersonne.dessinEnCours) {
            // mains de la première personne : aucune rotation laissée sur les bras (PremierePersonne les place)
            m.rightArm.yRot = 0.0F;
            m.rightArm.zRot = 0.0F;
            m.leftArm.yRot = 0.0F;
            m.leftArm.zRot = 0.0F;
            return;
        }
        // notre geste remplace le coup d'un bras de Minecraft (setupAttackAnimation ne fait rien à 0)
        m.attackTime = 0.0F;
        float partiel = Minecraft.getInstance().getFrameTime();
        CoupClient.CoupVu c = CoupClient.coupVu(e);
        float t = CoupClient.ageVu(c, partiel);
        boolean pic = e.getMainHandItem().getItem() instanceof OutilRecolte o && o.casseLesGisements() && (!o.legendaire() || t >= 0.0F && c.cible == 2);
        boolean mince = e instanceof AbstractClientPlayer p && "slim".equals(p.getModelName());
        float age = e.tickCount + partiel;
        PoseCorps k = CORPS;
        k.calculer(t, c == null ? 0 : c.rang, pic, c != null && c.cible != 0, mince, Mth.sin(age * 0.07F) * 0.025F);
        pose = true;
        // gaucher : tout en miroir (le bras gauche tient l'outil sous la tête)
        boolean droitier = principal == HumanoidArm.RIGHT;
        float s = droitier ? 1.0F : -1.0F;
        ModelPart main = droitier ? m.rightArm : m.leftArm, autre = droitier ? m.leftArm : m.rightArm;
        main.xRot = k.x;
        main.yRot = k.y * s;
        main.zRot = k.z * s;
        autre.xRot = k.xa;
        autre.yRot = k.ya * s;
        autre.zRot = k.za * s;
        // buste et épaules (comme HumanoidModel.setupAttackAnimation)
        float cb = Mth.cos(k.buste) * 5.0F, sb = Mth.sin(k.buste * s) * 5.0F;
        m.body.yRot = k.buste * s;
        m.rightArm.x = -cb;
        m.rightArm.z = sb;
        m.leftArm.x = cb;
        m.leftArm.z = -sb;
        m.head.xRot += k.tete;
        // ce que setupAnim ajoute après la pose : bras levés de 0,4 accroupi, respiration (AnimationUtils.bobModelPart)
        float accroupi = m.crouching ? 0.4F : 0.0F;
        float bz = Mth.cos(age * 0.09F) * 0.05F + 0.05F, bx = Mth.sin(age * 0.067F) * 0.05F;
        m.rightArm.xRot -= accroupi + bx;
        m.rightArm.zRot -= bz;
        m.leftArm.xRot -= accroupi - bx;
        m.leftArm.zRot += bz;
    }
}
