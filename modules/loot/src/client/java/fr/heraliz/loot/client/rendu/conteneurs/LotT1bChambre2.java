package fr.heraliz.loot.client.rendu.conteneurs;

import fr.heraliz.loot.client.rendu.mesh.Mat;
import fr.heraliz.loot.client.rendu.mesh.MeshBuilder;

import java.util.Random;

import static fr.heraliz.loot.client.rendu.conteneurs.AtlasUsure.*;
import static fr.heraliz.loot.client.rendu.conteneurs.KitUsure.*;
import static fr.heraliz.loot.client.rendu.conteneurs.LotT1bAtlas.*;
import static fr.heraliz.loot.client.rendu.conteneurs.LotT1bKit.*;
import static fr.heraliz.loot.client.rendu.mesh.MeshBuilder.p;
import static fr.heraliz.loot.client.rendu.mesh.MeshBuilder.v;

/** T1b — chambre (suite) : panier à linge, matelas, cartons, coffre à jouets, grand cabas, meuble à chaussures. */
final class LotT1bChambre2 {
    private LotT1bChambre2() {
    }

    // =================================================================== panier à linge
    /** Panier à linge ajouré en plastique bleu (45 x 32 x 55 cm), linge sale qui déborde, couvercle posé contre. */
    static void panierLinge(MeshBuilder b) {
        float x0 = 4.4f, x1 = 11.6f, z0 = 0.6f, z1 = 5.8f, h = 8.8f, t = 0.28f;
        b.color(0.64f, 0.76f, 0.86f);
        b.bevelBox(x0, 0, z0, x1, 0.5f, z1, 0.12f, PLAST);
        for (float[] c : new float[][]{{x0 + 0.35f, z0 + 0.35f}, {x1 - 0.35f, z0 + 0.35f}, {x0 + 0.35f, z1 - 0.35f}, {x1 - 0.35f, z1 - 0.35f}}) {
            b.bevelBox(c[0] - 0.35f, 0.48f, c[1] - 0.35f, c[0] + 0.35f, h - 0.68f, c[1] + 0.35f, 0.1f, PLAST);
        }
        for (float[] yb : new float[][]{{0.5f, 1.1f}, {4.3f, 4.9f}}) {
            b.bevelBox(x0 + 0.7f, yb[0], z1 - t, x1 - 0.7f, yb[1], z1, 0.06f, PLAST);
            b.bevelBox(x0, yb[0], z0 + 0.7f, x0 + t, yb[1], z1 - 0.7f, 0.06f, PLAST);
            b.bevelBox(x1 - t, yb[0], z0 + 0.7f, x1, yb[1], z1 - 0.7f, 0.06f, PLAST);
        }
        b.box(x0 + 0.7f, 0.5f, z0, x1 - 0.7f, h - 0.7f, z0 + t, PLAST);
        // bord supérieur épais (cadre)
        b.bevelBox(x0 - 0.15f, h - 0.7f, z1 - 0.4f, x1 + 0.15f, h, z1 + 0.15f, 0.15f, PLAST);
        b.bevelBox(x0 - 0.15f, h - 0.7f, z0 - 0.15f, x1 + 0.15f, h, z0 + 0.4f, 0.15f, PLAST);
        b.bevelBox(x0 - 0.15f, h - 0.7f, z0 + 0.38f, x0 + 0.4f, h, z1 - 0.38f, 0.15f, PLAST);
        b.bevelBox(x1 - 0.4f, h - 0.7f, z0 + 0.38f, x1 + 0.15f, h, z1 - 0.38f, 0.15f, PLAST);
        // barreaux entre les fentes (devant et côtés)
        for (float[] yb : new float[][]{{1.1f, 4.3f}, {4.9f, h - 0.7f}}) {
            for (int k = 1; k <= 5; k++) {
                float x = x0 + 0.7f + k * 0.97f - 0.2f;
                b.box(x, yb[0], z1 - t, x + 0.4f, yb[1], z1, PLAST);
            }
            for (int k = 1; k <= 3; k++) {
                float z = z0 + 0.7f + k * 0.95f - 0.2f;
                b.box(x0, yb[0], z, x0 + t, yb[1], z + 0.4f, PLAST);
                b.box(x1 - t, yb[0], z, x1, yb[1], z + 0.4f, PLAST);
            }
        }
        b.color(1);
        // linge dedans (vu par les fentes) et qui déborde
        tas(b, 8.0f, 4.4f, 3.2f, 2.9f, 3.6f, 2.1f, 5, LINGE);
        tas(b, 8.2f, 8.9f, 3.3f, 3.6f, 1.5f, 2.5f, 8, LINGE);
        b.color(0.62f, 0.3f, 0.28f);
        pendant(b, new float[][]{p(6.4f, 9.2f, 4.6f), p(6.2f, 9.0f, 6.3f), p(6.3f, 7.0f, 6.6f), p(6.0f, 4.6f, 6.5f)}, 0.5f, TOILE);
        b.color(0.9f, 0.86f, 0.7f);
        drape(b, new float[][]{p(5.0f, 9.6f, 2.6f), p(4.1f, 9.1f, 2.8f), p(3.8f, 7.0f, 3.0f), p(3.9f, 5.2f, 3.1f)}, 2.0f, v(0, 0, 1), EPONGE);
        b.color(0.85f);
        pendant(b, new float[][]{p(2.0f, 0.32f, 8.0f), p(2.8f, 0.32f, 8.8f), p(3.6f, 0.32f, 8.6f), p(4.0f, 0.34f, 7.9f)}, 0.28f, TOILE);
        b.color(1);
        tasSol(b, 9.6f, 8.6f, 2.2f, 0.5f, 1.5f, 0.12f, 12, LINGE);
        // couvercle posé contre le flanc droit
        b.color(0.64f, 0.76f, 0.86f);
        b.push().translate(14.0f, 0.09f, 3.2f).rotateZ(18);
        b.bevelBox(-0.25f, 0, -2.8f, 0.25f, 7.6f, 2.8f, 0.15f, PLAST);
        b.pop();
        b.color(1);
        decal(b, MOISI, 'z', 8.0f, 0.8f, z1, 4.4f, 0.55f);
        boue(b, 'x', x0 - 0.15f, 0, 3.2f, 4.0f, 0.5f, 1);
    }

    // =================================================================== cartons de déménagement
    /** Carton de déménagement : fermé (ruban brun) ou ouvert (parois, rabats), mot au feutre sur la face avant. */
    static void cartonT1(MeshBuilder b, float x0, float y0, float z0, float w, float h, float d, Mat matiere, Mat mot, float motW, boolean ferme) {
        float x1 = x0 + w, y1 = y0 + h, z1 = z0 + d, zc = z0 + d / 2;
        if (ferme) {
            b.bevelBox(x0, y0, z0, x1, y1, z1, 0.12f, matiere);
            scotchY(b, x0 - 0.02f, zc, x1 + 0.02f, zc, y1, 0.9f, SCOTCH_BRUN);
            b.box(x0 - 0.08f, y1 - 1.1f, zc - 0.45f, x0 - 0.02f, y1 + 0.02f, zc + 0.45f, SCOTCH_BRUN);
            b.box(x1 + 0.02f, y1 - 1.1f, zc - 0.45f, x1 + 0.08f, y1 + 0.02f, zc + 0.45f, SCOTCH_BRUN);
        } else {
            float e = 0.12f;
            b.box(x0, y0, z0, x1, y1, z0 + e, matiere);
            b.box(x0, y0, z1 - e, x1, y1, z1, matiere);
            b.box(x0, y0, z0 + e, x0 + e, y1, z1 - e, matiere);
            b.box(x1 - e, y0, z0 + e, x1, y1, z1 - e, matiere);
            b.box(x0 + e, y0, z0 + e, x1 - e, y0 + 0.12f, z1 - e, matiere);
            // rabats : arrière dressé, avant penché dehors, côtés ouverts
            b.push().translate(0, y1, z0).rotateX(-80);
            b.box(x0 + 0.1f, 0, 0, x1 - 0.1f, 0.08f, d * 0.48f, matiere);
            b.pop();
            b.push().translate(0, y1, z1).rotateX(115);
            b.box(x0 + 0.1f, 0, -d * 0.48f, x1 - 0.1f, 0.08f, 0, matiere);
            b.pop();
            b.push().translate(x0, y1, 0).rotateZ(110);
            b.box(0, 0, z0 + 0.1f, w * 0.26f, 0.08f, z1 - 0.1f, matiere);
            b.pop();
            b.push().translate(x1, y1, 0).rotateZ(-110);
            b.box(-w * 0.26f, 0, z0 + 0.1f, 0, 0.08f, z1 - 0.1f, matiere);
            b.pop();
        }
        if (mot != null) decal(b, mot, 'z', (x0 + x1) / 2, y0 + h * 0.45f, z1, motW, motW / 4, ferme ? -3 : 4);
    }

    /** Cartons empilés « CHAMBRE », « LIVRES », « CUISINE » (ouvert, vaisselle dans le journal), « PAPIERS » tombé. */
    static void cartons(MeshBuilder b) {
        cartonT1(b, 0.8f, 0, 0.5f, 9.6f, 6.4f, 6.4f, CARTON_MOUILLE, T_CHAMBRE, 7.0f, true);
        cartonT1(b, 10.8f, 0, 0.6f, 4.6f, 4.8f, 4.3f, AtlasCivil.CARTON, T_LIVRES, 4.0f, true);
        b.push().translate(5.6f, 6.52f, 3.6f).rotateY(7).translate(-5.6f, -6.52f, -3.6f);
        cartonT1(b, 1.6f, 6.52f, 0.9f, 8.0f, 5.0f, 5.4f, AtlasCivil.CARTON, T_CUISINE, 6.0f, false);
        // vaisselle emballée dans le journal, une assiette debout
        float[][] boules = {{3.2f, 10.9f, 2.4f}, {5.0f, 11.2f, 3.0f}, {7.0f, 10.8f, 2.2f}, {8.0f, 11.0f, 4.4f}, {3.8f, 10.9f, 4.6f}};
        for (int k = 0; k < boules.length; k++) {
            b.push().translate(boules[k][0], boules[k][1], boules[k][2]);
            b.blob(1.1f, 0.95f, 1.0f, 0.9f, 0.2f, 2.2f, 20 + k, 10, JOURNAL);
            b.pop();
        }
        b.push().translate(5.8f, 11.0f, 4.5f).rotateX(80);
        b.cylinder(1.9f, -0.08f, 0.08f, 16, CERAMIQUE, CERAMIQUE, CERAMIQUE);
        b.pop();
        b.pop();
        // carton « PAPIERS » tombé devant, ruban décollé
        b.push().translate(12.0f, 0, 9.4f).rotateY(-25);
        cartonT1(b, -2.4f, 0, -2.0f, 4.8f, 3.6f, 4.0f, CARTON_MOUILLE, T_PAPIERS, 3.8f, true);
        drape(b, new float[][]{p(-2.48f, 3.0f, 0.4f), p(-2.85f, 2.0f, 0.45f), p(-3.05f, 0.9f, 0.5f), p(-3.2f, 0.5f, 0.55f)}, 0.9f, v(0, 0, 1), SCOTCH_BRUN);
        b.pop();
        papiers(b, 2.0f, 8.0f, 10.0f, 13.0f, 6, 51);
        decal(b, AUREOLE, 'z', 3.0f, 1.6f, 6.9f, 3.0f, 2.4f);
        boue(b, 'z', 5.6f, 0, 6.9f, 9.0f, 1.2f, 1);
        decal(b, ETIQUETTE_DECHIREE, 'X', 15.4f, 2.6f, 2.8f, 2.4f, 1.1f);
    }

    // =================================================================== grand cabas
    /** Grand cabas en plastique tissé bleu (55 x 37 x 35 cm), plein de vêtements, appuyé contre le mur. */
    static void grandCabas(MeshBuilder b) {
        b.push().translate(8.0f, 0, 3.9f).rotateY(-6).rotateX(-7);
        b.push().translate(0, 3.2f, 0);
        b.blob(4.4f, 3.0f, 2.7f, 0.45f, 0.04f, 1.2f, 5, 18, CABAS);
        b.pop();
        tas(b, 0.2f, 6.0f, 0.1f, 3.9f, 1.6f, 2.4f, 7, LINGE);
        b.color(0.35f, 0.4f, 0.55f);
        pendant(b, new float[][]{p(1.5f, 6.4f, 1.6f), p(1.8f, 6.3f, 2.95f), p(2.0f, 4.8f, 3.15f), p(2.1f, 3.2f, 3.05f)}, 0.5f, TOILE);
        b.color(1);
        // anses : sangle avant dressée (aplatie), sangle arrière rabattue sur le linge
        b.push().translate(0, 0, 2.78f).scale(1, 1, 0.35f);
        b.tube(new float[][]{p(-2.4f, 4.8f, 0), p(-2.3f, 7.6f, 0), p(-1.2f, 9.0f, 0), p(1.2f, 9.0f, 0), p(2.3f, 7.6f, 0), p(2.4f, 4.8f, 0)}, fill(6, 0.34f), 6, CABAS, true, true, 0, false);
        b.pop();
        b.tube(new float[][]{p(-2.4f, 5.4f, -2.6f), p(-2.0f, 7.4f, -1.5f), p(0, 7.95f, 0.4f), p(2.0f, 7.4f, -1.5f), p(2.4f, 5.4f, -2.6f)}, fill(5, 0.32f), 6, CABAS, true, true, 0, false);
        decal(b, ETIQUETTE_DECHIREE, 'z', -1.8f, 2.4f, 2.82f, 2.2f, 1.0f, -6);
        b.pop();
    }
}
