package fr.heraliz.recolte.client.enmain;

import org.joml.Matrix3f;
import org.joml.Quaternionf;

/**
 * Le corps d'un joueur qui tient un outil, vu des autres, comme à la première personne : la main principale sous la tête de l'outil
 * (elle glisse le long du manche), l'autre au bout du manche, toujours SUR le manche (sa place exacte est calculée), le buste qui
 * tourne. Même rythme ({@link Geste}). Repère du modèle de joueur (px, x vers sa gauche, y vers le bas, devant = -z), droitier. Calcul seul,
 * sans le jeu ; rien n'est alloué par image.
 * <p>Clés : {@code temps (s), bras principal (radians : x, y, z), sens du manche et côté qui frappe vus du joueur (à droite, en
 * haut, devant), buste (radians, + : épaule droite en arrière), tête (+ : baissée), élan[, élan après]}. Entre les repères
 * {@code <clés>}, elles sont écrites par {@code outils/outils_v2/gestes_corps.py}.</p>
 */
final class PoseCorps {
    private static final float I = Geste.IMPACT / 20.0F;
    // <clés>
    private static final float[] REPOS = {0, -1.11F, -0.743F, -0.135F, 0.38F, 0.9F, 0.22F, -0.8F, -0.02F, 0.6F, 0.047F, 0};
    private static final float[][] DROITE = {
            a(0),
            {0.17F, -2.271F, -0.292F, 0.023F, 0.5F, 0.76F, -0.42F, -0.22F, 0.6F, 0.77F, 0.491F, -0.05F, 0.2F},
            {0.24F, -1.992F, -0.498F, -0.01F, 0.18F, 0.95F, 0.25F, -0.45F, -0.14F, 0.88F, 0.163F, 0, 1.1F},
            {I, -1.327F, -0.505F, 0.019F, -0.24F, 0.32F, 0.92F, -0.62F, -0.77F, 0.1F, -0.243F, 0.05F, 1.2F, 0}};
    private static final float[][] DROITE_T = {
            {0.43F, -1.318F, -0.512F, 0.018F, -0.24F, 0.33F, 0.91F, -0.62F, -0.77F, 0.1F, -0.245F, 0.05F, 0.3F},
            {0.58F, -1.231F, -0.571F, -0.022F, 0.1F, 0.62F, 0.78F, -0.58F, -0.42F, 0.7F, -0.072F, 0.02F},
            {0.82F, -1.138F, -0.734F, -0.112F, 0.37F, 0.9F, 0.25F, -0.78F, -0.04F, 0.62F, 0.054F, 0, 0.6F},
            a(1.02F)};
    private static final float[][] DROITE_V = {
            {0.4F, -0.946F, -0.624F, 0.023F, -0.55F, -0.34F, 0.76F, -0.3F, -0.9F, -0.3F, -0.477F, 0.08F, 0.7F},
            {0.52F, -0.871F, -0.674F, 0.005F, -0.62F, -0.52F, 0.59F, -0.18F, -0.86F, -0.48F, -0.533F, 0.08F, 0.2F},
            {0.74F, -1.034F, -0.605F, -0.072F, 0.02F, 0.48F, 0.88F, -0.6F, -0.62F, 0.5F, -0.16F, 0.02F},
            a(1.02F)};
    private static final float[][] REVERS = {
            a(0),
            {0.17F, -1.768F, -1.091F, -0.014F, -0.42F, 0.8F, -0.42F, 0.25F, 0.45F, 0.86F, -0.515F, -0.05F, 0.2F},
            {0.24F, -1.708F, -0.712F, 0.016F, -0.2F, 0.95F, 0.24F, 0.45F, -0.12F, 0.88F, -0.162F, 0, 1.1F},
            {I, -1.288F, -0.506F, 0.017F, 0.18F, 0.32F, 0.93F, 0.64F, -0.76F, 0.1F, 0.22F, 0.05F, 1.2F, 0}};
    private static final float[][] REVERS_T = {
            {0.43F, -1.281F, -0.51F, 0.017F, 0.18F, 0.33F, 0.93F, 0.64F, -0.76F, 0.1F, 0.216F, 0.05F, 0.3F},
            {0.58F, -1.23F, -0.575F, -0.011F, 0.26F, 0.62F, 0.74F, 0.3F, -0.62F, 0.72F, 0.133F, 0.02F},
            {0.82F, -1.139F, -0.734F, -0.111F, 0.37F, 0.9F, 0.25F, -0.76F, -0.05F, 0.64F, 0.064F, 0, 0.6F},
            a(1.02F)};
    private static final float[][] REVERS_V = {
            {0.4F, -1.093F, -0.388F, 0.006F, 0.58F, -0.24F, 0.78F, 0.22F, -0.92F, -0.32F, 0.306F, 0.08F, 0.7F},
            {0.52F, -0.995F, -0.367F, -0.012F, 0.66F, -0.42F, 0.62F, 0.08F, -0.86F, -0.5F, 0.326F, 0.08F, 0.2F},
            {0.74F, -1.074F, -0.522F, -0.051F, 0.5F, 0.46F, 0.73F, -0.1F, -0.8F, 0.58F, 0.185F, 0.02F},
            a(1.02F)};
    private static final float[][] PIOCHE = {
            a(0),
            {0.18F, -2.447F, -0.599F, 0.107F, 0.24F, 0.8F, -0.55F, -0.02F, 0.57F, 0.82F, 0.32F, -0.16F, 0.2F},
            {0.245F, -2.101F, -0.557F, 0.001F, 0.06F, 0.98F, 0.18F, -0.05F, -0.18F, 0.98F, 0.08F, -0.05F, 1.1F},
            {I, -1.237F, -0.554F, 0.014F, -0.1F, 0.32F, 0.94F, 0, -0.95F, 0.32F, -0.01F, 0.14F, 1.3F, 0}};
    private static final float[][] PIOCHE_T = {
            {0.345F, -1.318F, -0.543F, 0.012F, -0.1F, 0.42F, 0.9F, 0, -0.9F, 0.43F, -0.012F, 0.11F, 0},
            {0.41F, -1.266F, -0.547F, 0.013F, -0.1F, 0.35F, 0.93F, 0, -0.93F, 0.35F, -0.011F, 0.12F, 0.2F},
            {0.56F, -1.246F, -0.58F, -0.024F, 0.05F, 0.6F, 0.8F, -0.05F, -0.8F, 0.6F, -0.003F, 0.05F},
            {0.8F, -1.138F, -0.734F, -0.112F, 0.37F, 0.9F, 0.25F, -0.76F, -0.05F, 0.64F, 0.054F, 0, 0.6F},
            a(1.02F)};
    private static final float[][] PIOCHE_V = {
            {0.4F, -0.967F, -0.536F, 0.023F, -0.06F, -0.4F, 0.91F, 0, -0.91F, -0.4F, -0.068F, 0.22F, 0.7F},
            {0.52F, -0.877F, -0.552F, 0.01F, -0.06F, -0.58F, 0.81F, 0, -0.81F, -0.58F, -0.092F, 0.24F, 0.2F},
            {0.76F, -1.041F, -0.577F, -0.055F, 0.18F, 0.42F, 0.89F, -0.1F, -0.88F, 0.44F, -0.02F, 0.06F},
            a(1.02F)};
    /** Main droite le long du manche (m depuis le bas) : elle glisse vers la tête à l'armé, vers l'autre main à la frappe. */
    private static final float[][] GLISSE = {{0, 0.38F, 0, 0, 0, 0, 0, 0}, {0.17F, 0.49F, 0, 0, 0, 0, 0, 0.4F}, {0.3F, 0.33F, 0, 0, 0, 0, 0, 0.4F}, {0.43F, 0.33F, 0, 0, 0, 0, 0, 0.4F}, {0.58F, 0.35F, 0, 0, 0, 0, 0, 0.4F}, {0.82F, 0.38F, 0, 0, 0, 0, 0, 0.4F}, {1.02F, 0.38F, 0, 0, 0, 0, 0, 0}};
    // </clés>

    /** Coups {touché, dans le vide} : hache de droite, revers, pioche. Le côté qui frappe de la pioche est -x du modèle de l'outil. */
    private static final Geste[] DROITES = {geste(DROITE, DROITE_T, false, false), geste(DROITE, DROITE_V, false, true)},
            REVERSES = {geste(REVERS, REVERS_T, false, false), geste(REVERS, REVERS_V, false, true)},
            PIOCHES = {geste(PIOCHE, PIOCHE_T, true, false), geste(PIOCHE, PIOCHE_V, true, true)};
    private static final Geste TENUE = geste(new float[][]{a(0)}, new float[0][], false, false), TENUE_PIC = geste(new float[][]{a(0)}, new float[0][], true, false);

    /** L'autre main (m depuis le bas du manche) : au plus bas, place préférée ; écart le plus court entre les deux mains. */
    private static final float BOUT = 0.07F, GAUCHE = 0.17F, ECART = 0.145F;

    // résultat : bras principal, autre bras (radians), buste, tête ; places des deux mains sur le manche (m) et écart (px, contrôle)
    float x, y, z, xa, ya, za, buste, tete, prise, autre, ecart;
    /** Orientation de l'outil dans le repère du bras principal. */
    final Matrix3f outil = new Matrix3f();
    private final float[] ligne = new float[Geste.N];
    private final Quaternionf q = new Quaternionf();
    private final Matrix3f bras = new Matrix3f();

    /** Calcule les gestes d'avance (appelé hors du fil d'affichage au démarrage). */
    static void preparer() {
        TENUE.lire(0.0F, new float[Geste.N]);
    }

    private static float[] a(float t) {
        float[] r = java.util.Arrays.copyOf(REPOS, 13);
        r[0] = t;
        r[12] = 0.0F;
        return r;
    }

    private static Geste geste(float[][] debut, float[][] suite, boolean pic, boolean vide) {
        float[][] c = new float[debut.length + suite.length][];
        for (int i = 0; i < c.length; i++) {
            float[] k = (i < debut.length ? debut[i] : suite[i - debut.length]).clone();
            // vu du joueur (à droite, en haut, devant) -> repère du modèle
            for (int j = 4; j < 10; j++) {
                k[j] = -k[j];
            }
            if (vide && i == debut.length - 1) {
                k = java.util.Arrays.copyOf(k, 13);
                k[12] = 1.0F;
            }
            c[i] = k;
        }
        return EcritureGeste.ecrire("corps", debut.length == 1 ? 0.0F : Geste.FIN / 20.0F, c, GLISSE, new float[][]{{0, 0, 0, 0}}, pic);
    }

    /**
     * @param t ticks depuis le début du coup (négatif : au repos) ; rang : rang du coup dans la suite ; pic : pioche ou côté pic ;
     *          touche : l'outil s'arrête dans la matière ; mince : bras de 3 px ; souffle : petit mouvement de repos (radians)
     */
    void calculer(float t, int rang, boolean pic, boolean touche, boolean mince, float souffle) {
        Geste g = t < 0.0F ? pic ? TENUE_PIC : TENUE : (pic ? PIOCHES : (rang & 1) == 0 ? DROITES : REVERSES)[touche ? 0 : 1];
        float[] l = ligne;
        g.lire(t / 20.0F, l);
        x = l[Geste.X] + souffle;
        y = l[Geste.Y];
        z = l[Geste.Z];
        buste = l[Geste.BAS];
        tete = l[Geste.HAUT];
        prise = l[Geste.COUDE_D];
        float cb = (float) Math.cos(buste), sb = (float) Math.sin(buste);
        // épaules tournées avec le buste (comme HumanoidModel.setupAttackAnimation) ; bras donné par rapport au buste
        float ex = -cb * 5.0F, ez = sb * 5.0F, ax = cb * 5.0F, az = -sb * 5.0F;
        y += buste;
        bras.rotationZYX(z, y, x);
        q.set(l[Geste.QX], l[Geste.QY], l[Geste.QZ], l[Geste.QW]);
        outil.set(q);
        float ux = outil.m10, uy = outil.m11, uz = outil.m12;
        // l'outil dans le repère du bras : rotation du bras défaite
        bras.transpose();
        outil.mulLocal(bras);
        bras.transpose();
        // main principale dans le modèle (pivot du bras décalé pour les bras minces, comme translateToHand)
        float[] p = TenueOutil.PRISE_MAIN;
        float dec = mince ? 0.5F : 0.0F;
        float px = bras.m00 * p[0] + bras.m10 * p[1] + bras.m20 * p[2] + ex + dec, py = bras.m01 * p[0] + bras.m11 * p[1] + bras.m21 * p[2] + 2.0F,
                pz = bras.m02 * p[0] + bras.m12 * p[1] + bras.m22 * p[2] + ez;
        // l'autre main, plus bas sur le manche : le point à longueur de bras de l'autre épaule, le plus près de sa place préférée
        float mx = mince ? 0.5F : 1.0F, my = 9.0F, ml = (float) Math.sqrt(mx * mx + my * my);
        float qx = px - ax, qy = py - 2.0F, qz = pz - az;
        float voulu = (GAUCHE - prise) * TenueOutil.PX;
        float bq = qx * ux + qy * uy + qz * uz, cq = qx * qx + qy * qy + qz * qz - ml * ml, disc = bq * bq - cq;
        float d;
        if (disc <= 0.0F) {
            d = -bq;
        } else {
            float rac = (float) Math.sqrt(disc), d1 = -bq - rac, d2 = -bq + rac;
            d = Math.abs(d1 - voulu) < Math.abs(d2 - voulu) ? d1 : d2;
        }
        d = Math.max((BOUT - prise) * TenueOutil.PX, Math.min(-ECART * TenueOutil.PX, d));
        autre = prise + d / TenueOutil.PX;
        float dx = qx + ux * d, dy = qy + uy * d, dz = qz + uz * d;
        float dl = (float) Math.sqrt(dx * dx + dy * dy + dz * dz);
        ecart = Math.abs(dl - ml);
        xa = x;
        ya = -y;
        za = 0.0F;
        if (dl > 1.0E-3F) {
            dx /= dl;
            dy /= dl;
            dz /= dl;
            // Rx(xa) amène la main à la bonne hauteur, Ry(ya) la tourne vers la prise
            xa = -(float) Math.acos(Math.max(-1.0F, Math.min(1.0F, dy * ml / my)));
            float vx = mx / ml, vz = my / ml * (float) Math.sin(xa);
            ya = (float) (Math.atan2(vz, vx) - Math.atan2(dz, dx));
            if (ya > Math.PI) {
                ya -= (float) (2.0 * Math.PI);
            } else if (ya < -Math.PI) {
                ya += (float) (2.0 * Math.PI);
            }
        }
    }
}
