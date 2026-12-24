package fr.heraliz.loot.client.rendu.conteneurs;

import fr.heraliz.loot.client.rendu.mesh.Mat;
import fr.heraliz.loot.client.rendu.mesh.MeshBuilder;

import static fr.heraliz.loot.client.rendu.conteneurs.AtlasUsure.*;
import static fr.heraliz.loot.client.rendu.conteneurs.LotT3bAtlas.*;
import static fr.heraliz.loot.client.rendu.mesh.MeshBuilder.p;
import static fr.heraliz.loot.client.rendu.mesh.MeshBuilder.v;

/** Pièces communes du lot T3b (repère : px, sol en y = 0, avant vers +Z, dos au mur en z = 0). */
final class LotT3bKit {
    private LotT3bKit() {
    }

    /** Intérieur d'un bac ouvert vers le haut : fond et quatre parois tournées vers la cavité. */
    static void interieurHaut(MeshBuilder b, float x0, float y0, float z0, float x1, float y1, float z1, Mat murs, Mat fond) {
        b.face(fond, v(0, 1, 0), p(x0, y0, z0), p(x0, y0, z1), p(x1, y0, z1), p(x1, y0, z0));
        b.face(murs, v(0, 0, 1), p(x0, y0, z0), p(x1, y0, z0), p(x1, y1, z0), p(x0, y1, z0));
        b.face(murs, v(0, 0, -1), p(x0, y0, z1), p(x1, y0, z1), p(x1, y1, z1), p(x0, y1, z1));
        b.face(murs, v(1, 0, 0), p(x0, y0, z1), p(x0, y0, z0), p(x0, y1, z0), p(x0, y1, z1));
        b.face(murs, v(-1, 0, 0), p(x1, y0, z0), p(x1, y0, z1), p(x1, y1, z1), p(x1, y1, z0));
    }

    /**
     * Cadenas de laiton terni (5 cm) accroché en (x, y : haut du corps, z : dos), face +Z. force : anse forcée (sortie
     * du corps et tournée).
     */
    static void cadenas(MeshBuilder b, float x, float y, float z, boolean force) {
        b.bevelBox(x - 0.62f, y - 1.25f, z, x + 0.62f, y, z + 0.48f, 0.14f, AtlasCivil.BRASS);
        b.push().translate(x, y + (force ? 0.45f : 0), z + 0.24f);
        if (force) b.rotateY(55);
        b.rotateX(90);
        b.torus(0.4f, 0.1f, 12, 5, 0, 180, METAL_NU);
        b.pop();
        b.push().translate(x, y - 0.75f, z + 0.48f).rotateX(90);
        b.cylinder(0.12f, 0, 0.04f, 6, DARK_KEY, null, DARK_KEY);
        b.pop();
    }

    static final Mat DARK_KEY = AtlasCivil.DARK;

    /** Panneau de grillage soudé double face (rendu en découpe) : quadrilatère pts, normale n (côté avant). */
    static void grillage(MeshBuilder b, float[] n, float[]... pts) {
        float e = 0.025f;
        float[][] av = new float[pts.length][], ar = new float[pts.length][];
        for (int k = 0; k < pts.length; k++) {
            av[k] = p(pts[k][0] + n[0] * e, pts[k][1] + n[1] * e, pts[k][2] + n[2] * e);
            ar[k] = p(pts[k][0] - n[0] * e, pts[k][1] - n[1] * e, pts[k][2] - n[2] * e);
        }
        b.face(GRILLE_FINE, n, av);
        b.face(GRILLE_FINE, v(-n[0], -n[1], -n[2]), ar);
    }

    /**
     * Grillage sur un rectangle vertical, plan x = c (planX) ou z = c, de a0 à a1 (z ou x) et de y0 à y1 ; découpé sur
     * la grille de la tuile (4 px) pour que la maille ne soit jamais étirée. sens : signe de la normale.
     */
    static void grillageRect(MeshBuilder b, boolean planX, float c, float a0, float a1, float y0, float y1, float sens) {
        java.util.List<Float> as = coupes(a0, a1), ys = coupes(y0, y1);
        for (int i = 0; i + 1 < as.size(); i++) {
            for (int j = 0; j + 1 < ys.size(); j++) {
                float aa = as.get(i), ab = as.get(i + 1), ya = ys.get(j), yb = ys.get(j + 1);
                if (planX) grillage(b, v(sens, 0, 0), p(c, ya, aa), p(c, ya, ab), p(c, yb, ab), p(c, yb, aa));
                else grillage(b, v(0, 0, sens), p(aa, ya, c), p(ab, ya, c), p(ab, yb, c), p(aa, yb, c));
            }
        }
    }

    /** Bornes a, b et les lignes de la grille des tuiles de 4 px (coordonnée + 8 multiple de 4) entre les deux. */
    static java.util.List<Float> coupes(float a, float b) {
        java.util.List<Float> o = new java.util.ArrayList<>();
        o.add(a);
        for (float g = (float) Math.ceil((a + 8) / 4f) * 4f - 8; g < b - 0.05f; g += 4f) if (g > a + 0.05f) o.add(g);
        o.add(b);
        return o;
    }
}
