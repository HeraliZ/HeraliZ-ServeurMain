package fr.heraliz.recolte.client.enmain;

import org.joml.Matrix3f;
import org.joml.Matrix4f;

/**
 * Un bras du joueur à la première personne : de son coude (hors de l'image) vers sa prise. Le poing est tourné pour que le manche
 * le traverse : il entre au milieu d'un côté et ressort au milieu de l'autre, comme une main qui serre. Le bras de Minecraft
 * (4 x 12 x 4 px) est un peu affiné (la main nue l'est déjà, choix du propriétaire du 24/10) pour laisser voir le manche.
 * Calcul seul, sans le jeu.
 */
final class Bras {
    /** Taille du bras : en travers, en long. */
    static final float GROSSEUR = 0.72F, LONGUEUR = 1.17F;
    /** La prise dans le bras (px du modèle depuis l'épaule : la main finit à 10). */
    private static final float PRISE_Y = 8.55F;

    private Bras() {
    }

    /**
     * @param g prise, e coude (repère de la caméra) ; (mx, my, mz) sens du manche ; haut : main sous la tête de l'outil, sinon au bout
     *          du manche (chaque main garde toujours le même côté vers la tête : elle ne se retourne jamais d'un coup) ; droit : bras
     *          droit du personnage ; mince : bras de 3 px
     * @param m place du bras : repère de {@code ModelPart} sans son pivot (px / 16) vers la caméra ; n : sa rotation seule (normales)
     */
    static boolean poser(float[] g, float[] e, float mx, float my, float mz, boolean haut, boolean droit, boolean mince, Matrix4f m, Matrix3f n) {
        float f = droit ? 1.0F : -1.0F;
        float gx = g[0], gy = g[1], gz = g[2];
        // axe du bras (+y du bras : du coude vers la main)
        float dx = gx - e[0], dy = gy - e[1], dz = gz - e[2];
        float l = (float) Math.sqrt(dx * dx + dy * dy + dz * dz);
        if (l < 1.0E-4F) {
            return false;
        }
        dx /= l;
        dy /= l;
        dz /= l;
        // z du bras : le manche, redressé perpendiculaire au bras
        float d = mx * dx + my * dy + mz * dz;
        float zx = mx - d * dx, zy = my - d * dy, zz = mz - d * dz;
        l = (float) Math.sqrt(zx * zx + zy * zy + zz * zz);
        if (l < 1.0E-3F) {
            return false;
        }
        // au repos, les deux mains montrent leur dos
        l = haut ? l : -l;
        zx /= l;
        zy /= l;
        zz /= l;
        // x = y × z
        float xx = dy * zz - dz * zy, xy = dz * zx - dx * zz, xz = dx * zy - dy * zx;
        n.set(xx, xy, xz, dx, dy, dz, zx, zy, zz);
        float milieu = (mince ? 0.5F : 1.0F) * -f;
        m.set(xx, xy, xz, 0.0F, dx, dy, dz, 0.0F, zx, zy, zz, 0.0F, gx, gy, gz, 1.0F)
                .scale(GROSSEUR, LONGUEUR, GROSSEUR)
                .translate(-milieu / 16.0F, -PRISE_Y / 16.0F, 0.0F);
        return true;
    }
}
