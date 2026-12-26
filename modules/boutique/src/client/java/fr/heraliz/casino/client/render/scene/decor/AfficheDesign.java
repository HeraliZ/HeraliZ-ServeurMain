package fr.heraliz.casino.client.render.scene.decor;

import fr.heraliz.casino.client.render.mesh.Mat;
import fr.heraliz.casino.client.render.mesh.Mesh;
import fr.heraliz.casino.client.render.mesh.MeshBuilder;
import fr.heraliz.casino.client.render.scene.DrawList;
import fr.heraliz.casino.client.render.scene.Pose;
import fr.heraliz.casino.client.render.scene.Scene;

import static fr.heraliz.casino.client.render.mesh.MeshBuilder.p;
import static fr.heraliz.casino.client.render.scene.decor.DecorAtlas.*;

/**
 * Affiche encadree : une impression nette sous verre, un cadre de noyer verni et un filet de laiton. Huit modeles
 * (atlas "decor_affiches"), accroches bien droits.
 */
public final class AfficheDesign extends DecorDesign {
    /** Image (demi-largeur, demi-hauteur), centre, largeur de la moulure et epaisseur du cadre. */
    static final float IW = 5.06f, IH = 6.96f, CX = 8, CY = 8, MOULURE = 0.82f, EP = 0.62f;

    private final int k;
    private Mesh body = Mesh.EMPTY;

    public AfficheDesign(int k) {
        super("affiche_" + k, POSTERS, 0xE8D8A8);
        this.k = k;
        itemScale = 1.15f;
        itemCenter = new float[]{8, 8, 0.4f};
    }

    @Override
    protected void build() {
        MeshBuilder b = new MeshBuilder();
        b.push().translate(CX, CY, 0);
        int[] r = poster(k);
        b.decalZ(Mat.fit(r[0], r[1], r[2], r[3]), 0, 0, 0.18f, IW * 2, IH * 2);
        // quatre cotes : tranche, dessus de la moulure, pente vers l'image, filet de laiton
        for (int c = 0; c < 4; c++) {
            float l = c % 2 == 0 ? IW : IH, d = c % 2 == 0 ? IH : IW, f = 0.2f;
            b.push().rotateZ(c * 90);
            cote(b, P_BACK_M, l + MOULURE, l + MOULURE, d + MOULURE, d + MOULURE, 0, EP);
            cote(b, P_BACK_M, l + MOULURE, l + 0.45f, d + MOULURE, d + 0.45f, EP, EP + 0.12f);
            cote(b, P_BACK_M, l + 0.45f, l + f, d + 0.45f, d + f, EP + 0.12f, 0.34f);
            cote(b, P_NAIL_M, l + f, l, d + f, d, 0.36f, 0.24f);
            b.pop();
        }
        b.pop();
        body = b.build();
    }

    /** Bande du haut du cadre, coupee d'onglet : de (demi-longueur la, hauteur ha, profondeur za) a (lb, hb, zb). */
    private static void cote(MeshBuilder b, Mat m, float la, float lb, float ha, float hb, float za, float zb) {
        float dy = ha - hb, dz = zb - za, n = (float) Math.hypot(dy, dz);
        float[] nr = dy == 0 ? p(0, 1, 0) : p(0, dz / n, dy / n);
        float[][] uv = {{m.u(0), m.v(0.1f)}, {m.u(1), m.v(0.1f)}, {m.u(1), m.v(0.32f)}, {m.u(0), m.v(0.32f)}};
        b.poly(new float[][]{p(-la, ha, za), p(la, ha, za), p(lb, hb, zb), p(-lb, hb, zb)}, uv, null, nr);
    }

    @Override
    protected void body(Pose p, DrawList out) {
        out.solid(p, body, 0);
    }

    @Override
    protected void animate(Scene s, DecorView v, Pose p, DrawList out) {
    }
}
