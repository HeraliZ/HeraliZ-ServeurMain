package fr.heraliz.armory.client;

import com.mojang.blaze3d.vertex.PoseStack;
import fr.heraliz.noyau.client.EnvoisGroupes;
import java.util.Arrays;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.model.geom.ModelPart;
import org.joml.Matrix3f;
import org.joml.Matrix4f;

/**
 * Pose des six parties du corps d'un joueur, calculee une fois pour toutes ses pieces (24/12, foule) : chacune des huit la recalculait, avec les memes
 * nombres. Gardee tant que rien n'a bouge ; un autre joueur, ou une couche qui deplace un bras entre deux pieces, la fait refaire. Fil de rendu seulement.
 */
final class Os {
    private static final Os SEULS = new Os();
    private static final int RACINE = 25, PAR_PARTIE = 9;

    final Matrix4f[] poses = new Matrix4f[6];
    final Matrix3f[] normales = new Matrix3f[6];
    /** Camera dans le repere de chaque partie, en blocs ; pas un nombre : inconnue (aucune face n'est alors derriere elle). */
    final float[] oeil = new float[18];
    /** Racine et angles d'ou vient la pose gardee, et ceux qu'on demande. */
    private float[] cle = new float[RACINE + 6 * PAR_PARTIE + 1], demande = new float[RACINE + 6 * PAR_PARTIE + 1];

    private Os() {
        for (int i = 0; i < 6; i++) {
            poses[i] = new Matrix4f();
            normales[i] = new Matrix3f();
        }
        cle[0] = Float.NaN;
    }

    /** Pose de ce modele de joueur, comme si chaque piece la recopiait puis l'appliquait. */
    static Os de(PoseStack pose, HumanoidModel<?> m) {
        SEULS.suivre(pose, m);
        return SEULS;
    }

    private static ModelPart partie(HumanoidModel<?> m, int i) {
        return switch (i) {
            case 0 -> m.head;
            case 1 -> m.body;
            case 2 -> m.rightArm;
            case 3 -> m.leftArm;
            case 4 -> m.rightLeg;
            default -> m.leftLeg;
        };
    }

    private void suivre(PoseStack pose, HumanoidModel<?> m) {
        float[] d = demande;
        pose.last().pose().get(d, 0);
        pose.last().normal().get(d, 16);
        for (int i = 0, o = RACINE; i < 6; i++, o += PAR_PARTIE) {
            ModelPart p = partie(m, i);
            d[o] = p.x;
            d[o + 1] = p.y;
            d[o + 2] = p.z;
            d[o + 3] = p.xRot;
            d[o + 4] = p.yRot;
            d[o + 5] = p.zRot;
            d[o + 6] = p.xScale;
            d[o + 7] = p.yScale;
            d[o + 8] = p.zScale;
        }
        d[RACINE + 6 * PAR_PARTIE] = EnvoisGroupes.passage();   // la camera bouge, meme si le joueur est immobile
        if (Arrays.equals(d, cle)) return;
        demande = cle;
        cle = d;
        for (int i = 0; i < 6; i++) {
            pose.pushPose();
            partie(m, i).translateAndRotate(pose);
            poses[i].set(pose.last().pose());
            normales[i].set(pose.last().normal());
            pose.popPose();
            EnvoisGroupes.oeil(poses[i], oeil, i * 3);
        }
    }
}
