package fr.heraliz.recolte.client.enmain;

import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Quaternionf;

/**
 * Où sont l'outil, les deux mains et les coudes à cette image (première personne) : le geste en cours ({@link Geste}), puis ce
 * qui le rend vivant (respiration, pas, course, regard qui tourne, saut, accroupi). Calcul seul, sans le jeu : les vidéos de
 * contrôle sont faites avec ce même code. Rien n'est alloué par image.
 * <p>Un geste qui commence part toujours de la pose affichée : le mélange ({@link #lancer}) évite tout saut.</p>
 */
final class Attitude {
    private static final float RAD = (float) (Math.PI / 180.0);

    // réglé par le jeu avant chaque image
    /** Horloge douce (s), avancée des pas (radians, un demi-tour par pas), force des pas (0 à 1). */
    float temps, pas, marche;
    /** Course, accroupi (0 à 1, déjà adoucis) ; retard de la main sur le regard (degrés) ; vitesse verticale adoucie (blocs par tick). */
    float course, accroupi, retardLacet, retardTangage, chute;

    // résultat
    /** Bas du manche, orientation de l'outil. */
    float bx, by, bz;
    final Matrix3f r = new Matrix3f();
    /** Prises : main principale (sous la tête, elle glisse), autre main (bout du manche) ; coudes d'où viennent leurs bras. */
    final float[] prise1 = new float[3], prise2 = new float[3], coude1 = new float[3], coude2 = new float[3];
    /** Mouvement de la vue (degrés) : tangage, lacet, roulis. */
    float vueT, vueL, vueR;

    /** Pose du geste (sans la vie autour), pose gardée au départ du geste, mélange. */
    private final float[] pose = new float[Geste.N], depart = new float[Geste.N], p = new float[Geste.N];
    private float fondu;
    /** Retour au repos sans geste : temps déjà passé (s), avancé par l'horloge. */
    private boolean lache;
    private float lacheA;
    private boolean pret;
    private final Quaternionf q = new Quaternionf(), petit = new Quaternionf();

    /** Un geste commence : il part de la pose affichée et l'a rejointe au bout de {@code fondu} secondes (0 : tout de suite). */
    void lancer(float fondu) {
        System.arraycopy(pose, 0, depart, 0, Geste.N);
        this.fondu = pret ? fondu : 0.0F;
        lache = false;
    }

    /** Le geste est abandonné : la pose affichée revient au repos en {@code fondu} secondes. */
    void lacher(float fondu) {
        lancer(fondu);
        lache = true;
        lacheA = temps;
    }

    /** Oublie la pose affichée (autre outil, retour au jeu). */
    void oublier() {
        pret = false;
        fondu = 0.0F;
        lache = false;
    }

    private static float doux(float u) {
        return u <= 0.0F ? 0.0F : u >= 1.0F ? 1.0F : u * u * (3.0F - 2.0F * u);
    }

    /** Écart ramené en douceur vers un plafond m. */
    private static float borne(float x, float m) {
        return x / (1.0F + Math.abs(x) / m);
    }

    /**
     * Calcule l'image.
     * @param jeu gestes de l'outil tenu ; geste : geste en cours, ou null au repos ; age : secondes depuis son début
     * @param libre part de vie laissée à l'outil (1 au repos, moins pendant un geste)
     */
    void calculer(GestesOutils.Jeu jeu, Geste geste, float age, float libre, boolean gaucher) {
        (geste == null ? jeu.repos : geste).lire(age, pose);
        if (fondu > 0.0F) {
            float f = (lache ? temps - lacheA : geste == null ? fondu : age) / fondu;
            if (f >= 0.0F && f < 1.0F) {
                float k = 1.0F - doux(f);
                Geste.meler(pose, depart, k);
            } else {
                fondu = 0.0F;
            }
        }
        pret = true;
        System.arraycopy(pose, 0, p, 0, Geste.N);
        float c = doux(course) * libre;
        if (c > 0.001F) {
            jeu.course.lire(0.0F, depart2);
            Geste.meler(p, depart2, c);
        }
        vivre(c, libre);
        q.set(p[Geste.QX], p[Geste.QY], p[Geste.QZ], p[Geste.QW]);
        r.set(q);
        float bas = p[Geste.BAS], haut = p[Geste.HAUT];
        float t = GestesOutils.TAILLE;
        bx = p[Geste.X] - r.m10 * bas * t;
        by = p[Geste.Y] - r.m11 * bas * t;
        bz = p[Geste.Z] - r.m12 * bas * t;
        System.arraycopy(p, Geste.COUDE_D, coude1, 0, 3);
        System.arraycopy(p, Geste.COUDE_G, coude2, 0, 3);
        if (gaucher) {
            // miroir de la scène (x opposé) sans retourner l'outil : R' = Sx · R · Sz
            bx = -bx;
            r.m00 = -r.m00;
            r.m10 = -r.m10;
            r.m21 = -r.m21;
            r.m22 = -r.m22;
            coude1[0] = -coude1[0];
            coude2[0] = -coude2[0];
        }
        prise(prise1, haut);
        prise(prise2, bas);
        vueT = p[Geste.VUE_T];
        vueL = gaucher ? -p[Geste.VUE_L] : p[Geste.VUE_L];
        vueR = gaucher ? -p[Geste.VUE_R] : p[Geste.VUE_R];
    }

    private final float[] depart2 = new float[Geste.N];

    /** Respiration, pas, retard sur le regard, saut, accroupi : petits décalages autour de la main du bas du manche. */
    private void vivre(float c, float libre) {
        float t = temps, m = marche * (0.35F + 0.65F * libre);
        float sin = (float) Math.sin(pas), cos = (float) Math.cos(pas), cos2 = (float) Math.cos(2.0F * pas);
        float souffle = (float) Math.sin(t * 1.75F), souffle2 = (float) Math.sin(t * 0.83F + 1.3F);
        float dl = borne(retardLacet, 14.0F), dt = borne(retardTangage, 14.0F);
        float saut = borne(-chute, 0.45F);
        // déplacement (m)
        float x = 0.0016F * souffle2 * libre + m * (0.011F + 0.022F * c) * sin - 0.0024F * dl - 0.012F * accroupi;
        float y = 0.0042F * souffle * libre - m * (0.007F + 0.018F * c) * (1.0F + cos2) * 0.5F + 0.0020F * dt + 0.075F * saut + 0.012F * accroupi;
        float z = m * 0.012F * c * cos - 0.010F * accroupi;
        // rotation (radians) : tangage, lacet, roulis de l'image
        float rx = RAD * (0.35F * souffle * libre + m * (0.7F + 2.4F * c) * cos2 * 0.5F + 0.22F * dt + 9.0F * saut);
        float ry = RAD * (0.25F * souffle2 * libre + m * (0.6F + 2.2F * c) * sin + 0.16F * dl);
        float rz = RAD * (0.40F * souffle2 * libre - m * (0.9F + 2.6F * c) * sin + 0.30F * dl + 5.0F * accroupi);
        p[Geste.X] += x;
        p[Geste.Y] += y;
        p[Geste.Z] += z;
        petit.rotationXYZ(rx, ry, rz);
        q.set(p[Geste.QX], p[Geste.QY], p[Geste.QZ], p[Geste.QW]).premul(petit);
        p[Geste.QX] = q.x;
        p[Geste.QY] = q.y;
        p[Geste.QZ] = q.z;
        p[Geste.QW] = q.w;
        // les coudes suivent d'un peu moins que les mains
        for (int k = 0; k <= 3; k += 3) {
            p[Geste.COUDE_D + k] += 0.6F * x;
            p[Geste.COUDE_D + 1 + k] += 0.5F * y + (k == 0 ? 0.012F : -0.012F) * m * sin;
            p[Geste.COUDE_D + 2 + k] += 0.6F * z;
        }
    }

    /** Prise à d mètres du bas du manche (mesure du modèle). */
    private void prise(float[] out, float d) {
        d *= GestesOutils.TAILLE;
        out[0] = bx + r.m10 * d;
        out[1] = by + r.m11 * d;
        out[2] = bz + r.m12 * d;
    }

    /** Place l'outil : repère du modèle (mètres) vers celui de la caméra. */
    Matrix4f outil(Matrix4f m) {
        return m.set(r.m00, r.m01, r.m02, 0.0F, r.m10, r.m11, r.m12, 0.0F, r.m20, r.m21, r.m22, 0.0F, bx, by, bz, 1.0F).scale(GestesOutils.TAILLE);
    }
}
