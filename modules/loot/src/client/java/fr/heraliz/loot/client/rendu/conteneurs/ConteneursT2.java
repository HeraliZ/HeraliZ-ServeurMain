package fr.heraliz.loot.client.rendu.conteneurs;

import fr.heraliz.loot.client.rendu.mesh.Mat;
import fr.heraliz.loot.client.rendu.mesh.MeshBuilder;

import static fr.heraliz.loot.client.rendu.conteneurs.AtlasCivil.*;
import static fr.heraliz.loot.client.rendu.conteneurs.AtlasUsure.*;
import static fr.heraliz.loot.client.rendu.conteneurs.Kit.pochoir;
import static fr.heraliz.loot.client.rendu.conteneurs.KitCivil.*;
import static fr.heraliz.loot.client.rendu.conteneurs.KitUsure.*;
import static fr.heraliz.loot.client.rendu.mesh.MeshBuilder.p;

/**
 * T2 — maisons, villes, villages, fermes : objets du quotidien (carton, bois, émail, plastique, jute, osier, cuir),
 * abandonnés depuis des mois (monde post-apocalyptique : rouille, casse, scotch, objets renversés).
 * Échelle réelle (1 px = 6,25 cm, le joueur fait 1,8 m) ; placements vraisemblables, dos au mur (z = 0) ; les petits
 * objets sont en piles ; frigo et boîte aux lettres montent sur deux blocs, le coffre de jardin s'étale sur deux.
 */
final class ConteneursT2 {
    private ConteneursT2() {
    }

    /** Cagette à claire-voie : montants en retrait derrière les lattes (aucune face confondue) ; cassee : latte avant brisée. */
    static void cagette(MeshBuilder b, float x0, float y0, float z0, float L, float W, float H, Mat m, boolean cassee) {
        float x1 = x0 + L, z1 = z0 + W, e = 0.45f, t = 0.65f;
        b.bevelBox(x0 + 0.1f, y0, z0 + 0.1f, x1 - 0.1f, y0 + 0.4f, z1 - 0.1f, 0.06f, m);
        for (float[] c : new float[][]{{x0 + e, z0 + e}, {x1 - e - t, z0 + e}, {x0 + e, z1 - e - t}, {x1 - e - t, z1 - e - t}}) {
            b.bevelBox(c[0], y0 + 0.05f, c[1], c[0] + t, y0 + H - 0.05f, c[1] + t, 0.08f, m);
        }
        float hl = H * 0.3f;
        for (float y : new float[]{y0 + 0.45f, y0 + H - hl}) {
            boolean brisee = cassee && y > y0 + 1;
            if (brisee) {
                // latte avant cassée : un morceau tient, l'autre pend
                b.bevelBox(x0 + e, y, z1 - e, x0 + L * 0.42f, y + hl, z1, 0.08f, m);
                b.push().translate(x1 - e, y + hl, z1 - e / 2).rotateZ(-38).translate(-(x1 - e), -(y + hl), -(z1 - e / 2));
                b.bevelBox(x0 + L * 0.58f, y, z1 - e, x1 - e, y + hl, z1, 0.08f, m);
                b.pop();
            } else {
                b.bevelBox(x0 + e, y, z1 - e, x1 - e, y + hl, z1, 0.08f, m);
            }
            b.bevelBox(x0 + e, y, z0, x1 - e, y + hl, z0 + e, 0.08f, m);
            b.bevelBox(x0, y, z0 + e, x0 + e, y + hl, z1 - e, 0.08f, m);
            b.bevelBox(x1 - e, y, z0 + e, x1, y + hl, z1 - e, 0.08f, m);
        }
    }

    /** Deux cagettes de récolte empilées (celle du bas cassée), pommes de terre germées, mousse au pied. */
    static void caisseFerme(MeshBuilder b) {
        cagette(b, 3.0f, 0, 0.6f, 10.0f, 6.4f, 4.6f, PINE, true);
        b.push().translate(8, 4.6f, 3.8f).rotateY(6).translate(-8, -4.6f, -3.8f);
        cagette(b, 3.0f, 4.62f, 0.6f, 10.0f, 6.4f, 4.6f, PINE, false);
        b.bevelBox(3.6f, 5.0f, 1.2f, 12.4f, 7.6f, 6.4f, 0.35f, BURLAP);
        java.util.Random r = new java.util.Random(7);
        for (int k = 0; k < 14; k++) {
            float x = 4.3f + r.nextFloat() * 7.4f, z = 1.9f + r.nextFloat() * 3.8f;
            b.push().translate(x, 7.75f + r.nextFloat() * 0.25f, z).scale(1.25f, 0.85f, 1.0f);
            b.color(0.72f, 0.66f, 0.55f);
            b.sphere(0.6f, 10, 7, CARTON);
            b.color(1);
            b.pop();
        }
        b.pop();
        // pommes de terre tombées par la latte cassée
        for (float[] q : new float[][]{{9.6f, 7.9f}, {10.8f, 8.4f}, {8.7f, 9.3f}}) {
            b.push().translate(q[0], 0.5f, q[1]).scale(1.25f, 0.85f, 1.0f);
            b.color(0.62f, 0.55f, 0.45f);
            b.sphere(0.6f, 10, 7, CARTON);
            b.color(1);
            b.pop();
        }
        decal(b, MOUSSE_VERTE, 'z', 5.2f, 0.7f, 7.0f, 3.2f, 1.4f);
    }

    /** Valise trolley (70 x 45 x 27 cm) debout contre le mur, poignée sortie, une roue arrachée, fente scotchée. */
    static void valise(MeshBuilder b) {
        int m0 = b.mark();
        b.push().translate(8, 0, 2.4f).rotateY(-8).rotateX(-6);
        float w = 7.0f, e = 4.2f, h = 11.0f;
        b.bevelBox(-w / 2, 0.5f, -e / 2, w / 2, h, e / 2, 0.9f, PLASTIC_BLUE);
        for (float x = -2.4f; x <= 2.5f; x += 1.2f) b.bevelBox(x - 0.18f, 1.4f, e / 2 - 0.06f, x + 0.18f, h - 0.9f, e / 2 + 0.12f, 0.08f, PLASTIC_BLUE);
        b.bevelBox(-w / 2 - 0.06f, 0.6f, -0.12f, w / 2 + 0.06f, h - 0.1f, 0.12f, 0.06f, DARK);
        // roue gauche seule, l'axe droit est nu
        b.push().translate(-2.6f, 0.5f, -e / 2 + 0.5f).rotateZ(90);
        b.cylinder(0.5f, -0.35f, 0.35f, 12, RUBBER, RUBBER, RUBBER);
        b.pop();
        b.push().translate(2.6f, 0.5f, -e / 2 + 0.5f).rotateZ(90);
        b.cylinder(0.12f, -0.3f, 0.3f, 6, ROUILLE, null, ROUILLE);
        b.pop();
        for (float x : new float[]{-1.6f, 1.6f}) {
            b.push().translate(x, h - 0.2f, -e / 2 + 0.6f);
            b.cylinder(0.16f, 0, 3.6f, 8, CHROME_PIQUE, null, CHROME_PIQUE);
            b.pop();
        }
        b.bevelBox(-2.0f, h + 3.3f, -e / 2 + 0.3f, 2.0f, h + 4.0f, -e / 2 + 0.9f, 0.25f, DARK);
        b.bevelBox(-1.0f, h - 0.05f, 0.3f, 1.0f, h + 0.5f, 1.1f, 0.2f, DARK);
        // coque fendue rafistolée au scotch, étiquette déchirée
        b.push().translate(0, 0, 0.14f);
        scotchZ(b, -3.0f, 7.6f, 1.2f, 6.2f, e / 2, 0.9f, SCOTCH);
        scotchZ(b, -1.2f, 8.8f, -0.6f, 5.2f, e / 2 + 0.09f, 0.9f, SCOTCH);
        b.pop();
        decal(b, ETIQUETTE_DECHIREE, 'z', 1.8f, 3.0f, e / 2 + 0.12f, 2.4f, 1.2f, 8);
        decal(b, FISSURE, 'x', -w / 2 - 0.07f, 4.0f, 1.0f, 2.6f, 2.6f);
        b.pop();
        caler(b, m0, 0.05f);
    }

    /** Carton (scotch qui pend), coin bas-arrière-gauche (x0, y0, z0) ; ouvert : rabats relevés, journaux dedans. */
    static void carton(MeshBuilder b, float x0, float y0, float z0, float w, float h, float d, boolean fragile, boolean ouvert, Mat m) {
        if (!ouvert) {
            b.bevelBox(x0, y0, z0, x0 + w, y0 + h, z0 + d, 0.1f, m);
            b.box(x0 + w / 2 - 0.45f, y0 + h - 0.01f, z0 + 0.3f, x0 + w / 2 + 0.45f, y0 + h + 0.07f, z0 + d + 0.03f, TAPE);
            b.box(x0 + w / 2 - 0.45f, y0 + h - 0.9f, z0 + d - 0.01f, x0 + w / 2 + 0.45f, y0 + h, z0 + d + 0.07f, TAPE);
            // le bout de scotch décollé pend
            b.push().translate(x0 + w / 2, y0 + h - 0.9f, z0 + d + 0.07f).rotateX(-25);
            b.box(-0.45f, -1.1f, -0.02f, 0.45f, 0, 0.04f, TAPE);
            b.pop();
        } else {
            float e = 0.12f;
            b.bevelBox(x0, y0, z0, x0 + w, y0 + 0.2f, z0 + d, 0.05f, m);
            b.box(x0, y0 + 0.2f, z0, x0 + e, y0 + h, z0 + d, m);
            b.box(x0 + w - e, y0 + 0.2f, z0, x0 + w, y0 + h, z0 + d, m);
            b.box(x0 + e, y0 + 0.2f, z0, x0 + w - e, y0 + h, z0 + e, m);
            b.box(x0 + e, y0 + 0.2f, z0 + d - e, x0 + w - e, y0 + h, z0 + d, m);
            // rabats : avant rabattu vers l'extérieur, arrière dressé, côtés mous
            b.push().translate(0, y0 + h, z0 + d).rotateX(118);
            b.box(x0 + 0.1f, 0, -e, x0 + w - 0.1f, d * 0.48f, 0, m);
            b.pop();
            b.push().translate(0, y0 + h, z0).rotateX(-12);
            b.box(x0 + 0.1f, 0, 0, x0 + w - 0.1f, d * 0.48f, e, m);
            b.pop();
            b.push().translate(x0, y0 + h, 0).rotateZ(-60);
            b.box(-e, 0, z0 + 0.2f, 0, w * 0.4f, z0 + d - 0.2f, m);
            b.pop();
            // journaux en vrac
            for (int k = 0; k < 4; k++) {
                b.push().translate(x0 + w / 2 + (k - 1.5f) * 0.4f, y0 + h - 1.6f + k * 0.12f, z0 + d / 2).rotateY(k * 23 - 20).rotateZ(k * 4 - 6);
                b.box(-w * 0.36f, 0, -d * 0.34f, w * 0.36f, 0.1f, d * 0.34f, JOURNAL);
                b.pop();
            }
        }
        if (fragile) pochoir(b, S_FRAGILE, 'z', x0 + w / 2, y0 + h * 0.4f, z0 + d + 0.01f, Math.min(w * 0.7f, 4.6f), Math.min(w * 0.7f, 4.6f) / 4);
    }

    /** Trois cartons : celui du bas a pris l'eau, celui du haut est ouvert (journaux), le petit s'est affaissé. */
    static void cartons(MeshBuilder b) {
        carton(b, 1.0f, 0, 0.6f, 9.6f, 6.4f, 6.4f, true, false, CARTON_MOUILLE);
        b.push().translate(5.8f, 6.4f, 3.8f).rotateY(11).translate(-5.8f, -6.4f, -3.8f);
        carton(b, 2.4f, 6.42f, 1.0f, 7.0f, 5.0f, 5.0f, false, true, CARTON);
        b.pop();
        b.push().translate(13.0f, 0, 8.0f).rotateY(-18).translate(-13.0f, 0, -8.0f);
        b.push().translate(10.6f, 0, 0).rotateZ(4).scale(1, 0.72f, 1).translate(-10.6f, 0, 0);
        carton(b, 10.6f, 0, 6.2f, 5.0f, 4.0f, 4.0f, false, false, CARTON);
        b.pop();
        b.pop();
        decal(b, ETIQUETTE_DECHIREE, 'z', 2.6f, 1.0f, 7.0f, 2.4f, 1.2f);
        decal(b, AUREOLE, 'z', 8.4f, 4.8f, 7.0f, 3.6f, 3.0f);
    }

    /** Sac de jute plein (90 x 50 x 22 cm) couché, le long de X. */
    static void sacJute(MeshBuilder b, float cx, float y, float cz, float ang, int graine) {
        b.push().translate(cx, y, cz).rotateY(ang).rotateZ(90);
        b.lathe(new float[][]{{0.01f, -7.0f}, {1.3f, -6.7f}, {2.4f, -5.6f}, {2.6f, 0}, {2.4f, 5.4f}, {1.6f, 6.6f}, {0.6f, 7.2f}, {0.01f, 7.5f}},
                20, 0, 360, BURLAP, 0.66f, 1.45f, 0.04f, 0.6f, graine, false);
        b.pop();
    }

    /** Cagettes de pommes (50 x 30 x 30 cm) : deux au sol (une cassée), une dessus ; pommes blettes, certaines tombées. */
    static void caissesPommes(MeshBuilder b) {
        cagette(b, 0.6f, 0, 0.6f, 7.6f, 4.8f, 4.6f, PINE, false);
        cagette(b, 8.3f, 0, 0.8f, 7.6f, 4.8f, 4.6f, PINE, true);
        b.push().translate(8, 4.6f, 3.0f).rotateY(-5).translate(-8, -4.6f, -3.0f);
        cagette(b, 4.2f, 4.62f, 0.6f, 7.6f, 4.8f, 4.6f, PINE, false);
        java.util.Random r = new java.util.Random(11);
        for (int i = 0; i < 4; i++) {
            for (int k = 0; k < 2; k++) {
                if (i == 3 && k == 0) continue;
                float x = 5.4f + i * 1.75f + r.nextFloat() * 0.2f, z = 1.9f + k * 1.8f + r.nextFloat() * 0.2f;
                b.push().translate(x, 8.7f + r.nextFloat() * 0.2f, z);
                b.sphere(0.72f, 10, 7, APPLE);
                b.tube(new float[][]{p(0, 0.62f, 0), p(0.08f, 0.95f, 0.04f)}, new float[]{0.05f, 0.04f}, 4, WALNUT, false, false, 0, false);
                b.pop();
            }
        }
        b.pop();
        pochoir(b, S_POMMES, 'z', 4.4f, 1.6f, 5.41f, 4.4f, 1.1f);
        for (float[] q : new float[][]{{12.6f, 9.4f}, {10.2f, 10.6f}, {14.1f, 8.1f}}) {
            b.push().translate(q[0], 0.6f, q[1]).scale(1, 0.84f, 1);
            b.color(0.78f, 0.7f, 0.6f);
            b.sphere(0.72f, 10, 7, APPLE);
            b.color(1);
            b.pop();
        }
        jonchee(b, 1.0f, 7.0f, 15.0f, 12.0f, 5, FEUILLES, 1.0f, 33);
    }

    /** Panier à pique-nique en osier : anse cassée qui pend, torchon taché, baguette moisie. */
    static void panier(MeshBuilder b) {
        b.push().translate(8, 0, 4.4f).scale(1.2f, 1, 0.8f);
        b.lathe(new float[][]{{2.6f, 0}, {3.0f, 0.4f}, {3.3f, 2.0f}, {3.5f, 3.8f}}, 24, 0, 360, WICKER, 1, 1, 0, 0, 0, false);
        b.lathe(new float[][]{{3.25f, 3.8f}, {3.05f, 0.5f}}, 24, 0, 360, WICKER, 1, 1, 0, 0, 0, true);
        b.disc(2.6f, 0.03f, 24, WICKER, false);
        b.push().translate(0, 3.8f, 0);
        b.torus(3.4f, 0.24f, 24, 6, 0, 360, WICKER);
        b.pop();
        b.pop();
        // anse : tient à gauche, cassée en haut, le bout droit pend le long du flanc
        b.tube(new float[][]{p(4.0f, 3.8f, 4.4f), p(4.6f, 6.6f, 4.4f), p(6.8f, 7.6f, 4.4f)},
                new float[]{0.22f, 0.24f, 0.2f}, 8, WICKER, false, true, 0, false);
        b.tube(new float[][]{p(12.0f, 3.8f, 4.4f), p(12.7f, 2.6f, 5.0f), p(12.9f, 1.0f, 5.6f)},
                new float[]{0.22f, 0.22f, 0.2f}, 8, WICKER, false, true, 0, false);
        b.push().translate(8, 3.4f, 4.4f).scale(1.15f, 0.42f, 0.75f);
        b.sphereSection(3.0f, 16, 6, 0, 80, CHECK);
        b.pop();
        b.color(0.62f, 0.6f, 0.5f);
        b.tube(new float[][]{p(6.0f, 3.6f, 4.9f), p(7.6f, 5.0f, 4.6f), p(9.4f, 6.6f, 4.0f)}, new float[]{0.5f, 0.55f, 0.48f}, 10, TAPE, true, true, 0, false);
        b.color(1);
        decal(b, MOUSSE_VERTE, 'z', 8.2f, 5.6f, 4.98f, 1.2f, 0.6f, 50);
    }

    /** Bac de rangement (60 x 40 x 35 cm) ; ouvert : couvercle retiré, vêtements dedans. */
    static void bacPlastique(MeshBuilder b, float x0, float y0, float z0, boolean ouvert) {
        float L = 9.6f, W = 6.4f, H = 5.6f, x1 = x0 + L, z1 = z0 + W;
        b.bevelBox(x0 + 0.3f, y0, z0 + 0.3f, x1 - 0.3f, y0 + 2.0f, z1 - 0.3f, 0.35f, PLASTIC_GREEN);
        b.bevelBox(x0, y0 + 1.9f, z0, x1, y0 + H - 0.6f, z1, 0.35f, PLASTIC_GREEN);
        if (ouvert) {
            b.box(x0 + 0.4f, y0 + H - 0.65f, z0 + 0.4f, x1 - 0.4f, y0 + H - 0.54f, z1 - 0.4f, INTERIEUR_SALE);
            b.push().translate((x0 + x1) / 2, y0 + H - 0.6f, (z0 + z1) / 2).scale(1.9f, 0.5f, 1.1f);
            b.color(0.5f, 0.52f, 0.6f);
            b.sphereSection(2.4f, 12, 5, 0, 90, TISSU_USE);
            b.color(1);
            b.pop();
        } else {
            b.bevelBox(x0 - 0.2f, y0 + H - 0.62f, z0 - 0.2f, x1 + 0.2f, y0 + H, z1 + 0.2f, 0.22f, PLASTIC_GREEN);
            b.bevelBox(x0 + 0.8f, y0 + H - 0.02f, z0 + 0.8f, x1 - 0.8f, y0 + H + 0.16f, z1 - 0.8f, 0.14f, PLASTIC_GREEN);
            for (float x : new float[]{x0 - 0.3f, x1 + 0.04f}) b.bevelBox(x, y0 + H - 1.8f, z0 + 2.2f, x + 0.26f, y0 + H + 0.06f, z1 - 2.2f, 0.08f, WHITE);
        }
        decal(b, ETIQUETTE_DECHIREE, 'z', (x0 + x1) / 2, y0 + 3.4f, z1, 2.4f, 1.2f);
    }

    /** Deux bacs empilés : celui du haut ouvert (couvercle tombé à côté, fendu). */
    static void bacRangement(MeshBuilder b) {
        bacPlastique(b, 3.2f, 0, 0.6f, false);
        b.push().translate(8, 5.6f, 3.8f).rotateY(-6).translate(-8, -5.6f, -3.8f);
        bacPlastique(b, 3.3f, 5.78f, 0.7f, true);
        b.pop();
        b.push().translate(8.4f, 0, 11.0f).rotateY(12);
        b.bevelBox(-5.0f, 0, -3.4f, 5.0f, 0.6f, 3.4f, 0.22f, PLASTIC_GREEN);
        decal(b, FISSURE, 'y', 1.6f, 0.6f, 0.4f, 4.0f, 4.0f, 60);
        b.pop();
        decal(b, BOUE_2, 'z', 8.0f, 0.7f, 7.0f, 9.0f, 1.4f);
    }

    /** Sac de sport (60 x 30 x 30 cm) tassé contre le mur, fermeture à moitié ouverte d'où dépasse un t-shirt. */
    static void sacSport(MeshBuilder b) {
        int m0 = b.mark();
        float zc = 2.9f, yc = 2.3f;
        b.push().translate(8, yc, zc).rotateY(-5).rotateZ(90);
        b.lathe(new float[][]{{0.01f, -5.0f}, {1.6f, -4.9f}, {2.3f, -4.4f}, {2.6f, -3.4f}, {2.6f, 3.4f}, {2.3f, 4.4f}, {1.6f, 4.9f}, {0.01f, 5.0f}},
                24, 0, 360, FABRIC_RED, 0.88f, 1.1f, 0.02f, 0.35f, 4, false);
        b.lathe(new float[][]{{2.64f, -4.9f}, {2.64f, -3.4f}}, 24, 0, 360, DARK, 0.89f, 1.11f, 0, 0, 0, false);
        b.lathe(new float[][]{{2.64f, 3.4f}, {2.64f, 4.9f}}, 24, 0, 360, DARK, 0.89f, 1.11f, 0, 0, 0, false);
        b.pop();
        glissiere(b, 4.0f, 8.6f, yc + 2.25f, zc + 0.3f);
        b.push().translate(10.0f, yc + 2.3f, zc + 0.2f).scale(1.6f, 0.55f, 0.9f);
        b.color(0.72f, 0.74f, 0.7f);
        b.sphereSection(1.2f, 10, 5, 0, 90, TISSU_USE);
        b.color(1);
        b.pop();
        anse(b, 5.6f, 7.4f, yc + 2.1f, zc - 0.4f, 1.0f, DARK);
        anse(b, 8.6f, 10.4f, yc + 2.1f, zc - 0.4f, 1.0f, DARK);
        pochoir(b, S_SPRINT, 'z', 8, yc + 0.1f, zc + 2.9f, 3.4f, 0.85f);
        caler(b, m0, 0.05f);
        boue(b, 'z', 8, 0, 5.4f, 8.4f, 1.2f, 0);
    }

    /** Seau galvanisé (30 cm). */
    static void seauSimple(MeshBuilder b, float x, float z, boolean eau) {
        b.push().translate(x, 0, z);
        b.lathe(new float[][]{{2.0f, 0}, {2.15f, 0.25f}, {2.7f, 4.6f}, {2.85f, 4.85f}}, 20, 0, 360, GALVA, 1, 1, 0, 0, 0, false);
        b.lathe(new float[][]{{2.7f, 4.75f}, {2.1f, 0.4f}}, 20, 0, 360, GALVA, 1, 1, 0, 0, 0, true);
        b.disc(2.0f, 0.02f, 20, GALVA, false);
        for (float y : new float[]{1.5f, 3.4f}) {
            b.push().translate(0, y, 0);
            b.torus(2.28f + (y - 1.5f) * 0.12f, 0.08f, 20, 4, 0, 360, GALVA);
            b.pop();
        }
        if (eau) {
            b.push().translate(0, 3.6f, 0);
            b.disc(2.5f, 0, 20, MOISI, true);
            b.pop();
        }
        b.pop();
        b.tube(new float[][]{p(x - 2.7f, 4.3f, z), p(x - 1.6f, 6.6f, z + 0.6f), p(x, 7.4f, z + 0.9f), p(x + 1.6f, 6.6f, z + 0.6f), p(x + 2.7f, 4.3f, z)},
                new float[]{0.09f, 0.09f, 0.09f, 0.09f, 0.09f}, 5, ROUILLE, false, false, 0, false);
    }

    /** Deux seaux (l'un retourné, cabossé) et un balai-serpillière appuyé contre le mur. */
    static void seau(MeshBuilder b) {
        seauSimple(b, 6.0f, 3.6f, true);
        int m1 = b.mark();
        b.push().translate(12.0f, 4.85f, 4.0f).rotateZ(180).rotateX(4).translate(-12.0f, 0, -4.0f);
        b.push().translate(12.0f, 0, 4.0f).scale(1, 1, 0.9f);
        b.lathe(new float[][]{{2.0f, 0}, {2.15f, 0.25f}, {2.7f, 4.6f}, {2.85f, 4.85f}}, 20, 0, 360, GALVA_ROUILLE, 1, 1, 0.04f, 1.2f, 5, false);
        b.disc(2.0f, 0.02f, 20, GALVA_ROUILLE, false);
        b.pop();
        b.pop();
        float[] bo = b.bounds(m1);
        b.offset(m1, 0, -bo[1], 0);
        // manche appuyé : son haut touche le mur (z = 0,3), rien derrière
        int m2 = b.mark();
        b.push().translate(6.6f, 0.4f, 3.6f).rotateX(-9.6f).rotateZ(5);
        b.cylinder(0.22f, 0, 19.0f, 8, PINE, null, PINE);
        b.push().translate(0, 0.2f, 0);
        b.color(0.7f, 0.66f, 0.58f);
        b.lathe(new float[][]{{1.8f, -0.4f}, {1.4f, 0.4f}, {0.5f, 1.2f}, {0.25f, 1.6f}}, 14, 0, 360, BURLAP, 1, 0.8f, 0.08f, 1.5f, 3, false);
        b.color(1);
        b.pop();
        b.pop();
        float[] bm = b.bounds(m2);
        b.offset(m2, 0, Math.max(0, 0.02f - bm[1]), Math.max(0, 0.05f - bm[2]));
    }

    /** Casier à lait (33 cm). */
    static void casierLait(MeshBuilder b, float x0, float y0, float z0, boolean bouteilles, boolean cassee) {
        float L = 5.4f, H = 5.0f, x1 = x0 + L, z1 = z0 + L, e = 0.32f;
        b.bevelBox(x0 + 0.08f, y0, z0 + 0.08f, x1 - 0.08f, y0 + 0.32f, z1 - 0.08f, 0.06f, PLASTIC_BLUE);
        for (float y : new float[]{y0 + 0.32f, y0 + H - 0.8f}) {
            if (!(cassee && y > y0 + 1)) b.bevelBox(x0 + e, y, z1 - e, x1 - e, y + 0.8f, z1, 0.08f, PLASTIC_BLUE);
            b.bevelBox(x0 + e, y, z0, x1 - e, y + 0.8f, z0 + e, 0.08f, PLASTIC_BLUE);
            b.bevelBox(x0, y, z0 + e, x0 + e, y + 0.8f, z1 - e, 0.08f, PLASTIC_BLUE);
            b.bevelBox(x1 - e, y, z0 + e, x1, y + 0.8f, z1 - e, 0.08f, PLASTIC_BLUE);
        }
        for (float k = 0.9f; k < L - 0.6f; k += 1.1f) {
            if (!(cassee && k > 2)) b.bevelBox(x0 + k, y0 + 1.12f, z1 - e + 0.04f, x0 + k + 0.3f, y0 + H - 0.8f, z1 - 0.04f, 0.05f, PLASTIC_BLUE);
            b.bevelBox(x0 + k, y0 + 1.12f, z0 + 0.04f, x0 + k + 0.3f, y0 + H - 0.8f, z0 + e - 0.04f, 0.05f, PLASTIC_BLUE);
        }
        for (float[] c : new float[][]{{x0 + 0.04f, z0 + 0.04f}, {x1 - e - 0.04f, z0 + 0.04f}, {x0 + 0.04f, z1 - e - 0.04f}, {x1 - e - 0.04f, z1 - e - 0.04f}}) {
            b.bevelBox(c[0], y0 + 0.32f, c[1], c[0] + e, y0 + H, c[1] + e, 0.05f, PLASTIC_BLUE);
        }
        if (!bouteilles) return;
        int n = 0;
        for (float[] q : new float[][]{{1.4f, 1.4f}, {4.0f, 1.4f}, {1.4f, 4.0f}, {4.0f, 4.0f}}) {
            if (n++ == 3 && cassee) continue;
            b.push().translate(x0 + q[0], y0 + 0.33f, z0 + q[1]);
            b.lathe(new float[][]{{0.95f, 0}, {0.95f, 4.0f}, {0.65f, 5.0f}, {0.45f, 5.8f}, {0.5f, 5.82f}, {0.5f, 6.1f}, {0.01f, 6.11f}}, 10, 0, 360, MILK, 1, 1, 0, 0, 0, false);
            b.pop();
        }
    }

    /** Deux casiers à lait empilés, un troisième (fendu) au pied ; une bouteille brisée devant. */
    static void caisseLait(MeshBuilder b) {
        casierLait(b, 2.4f, 0, 0.6f, false, false);
        b.push().translate(5.1f, 5.0f, 3.3f).rotateY(8).translate(-5.1f, -5.0f, -3.3f);
        casierLait(b, 2.4f, 5.02f, 0.6f, true, false);
        b.pop();
        casierLait(b, 9.0f, 0, 2.2f, true, true);
        pochoir(b, S_LAIT, 'z', 5.1f, 4.6f, 6.01f, 2.4f, 0.6f);
        debris(b, 12.0f, 10.4f, 1.6f, 8, MILK, 9);
    }

    /** Boîte à chaussures (33 x 20 x 12 cm) ; ecrasee : affaissée ; sans couvercle : couvercle posé à côté. */
    static void boiteChaussures(MeshBuilder b, float x0, float y0, float z0, Mat m, boolean couvercle) {
        float L = 5.3f, W = 3.2f, H = 2.0f;
        b.bevelBox(x0, y0, z0, x0 + L, y0 + H - 0.42f, z0 + W, 0.06f, m);
        if (couvercle) {
            b.bevelBox(x0 - 0.08f, y0 + H - 0.62f, z0 - 0.08f, x0 + L + 0.08f, y0 + H, z0 + W + 0.08f, 0.06f, m);
            pochoir(b, S_SPRINT, 'z', x0 + L / 2, y0 + H * 0.45f, z0 + W + 0.09f, 2.6f, 0.65f);
        } else {
            b.box(x0 + 0.1f, y0 + H - 0.47f, z0 + 0.1f, x0 + L - 0.1f, y0 + H - 0.36f, z0 + W - 0.1f, INTERIEUR_SALE);
        }
    }

    /** Deux colonnes de boîtes à chaussures contre le mur (l'une penche), une boîte ouverte tombée devant. */
    static void boitesChaussures(MeshBuilder b) {
        Mat[] c = {RED_BOX, BLUE_BOX, GREY_BOX, CARTON};
        for (int k = 0; k < 5; k++) boiteChaussures(b, 2.0f + (k % 2) * 0.2f, k * 2.02f, 0.6f + (k % 3) * 0.12f, c[k % 4], true);
        for (int k = 0; k < 4; k++) {
            // pile de travers : chaque boîte glisse un peu sur celle du dessous
            b.push().translate(11.0f, 0, 2.3f).rotateY(k * 3 - 4).translate(-11.0f, 0, -2.3f);
            boiteChaussures(b, 8.4f + k * 0.3f, k * 2.02f, 0.7f, c[(k + 2) % 4], k != 3);
            b.pop();
        }
        b.push().translate(11.0f, 0, 6.6f).rotateY(-24).translate(-11.0f, 0, -6.6f);
        boiteChaussures(b, 8.4f, 0, 5.0f, BLUE_BOX, false);
        b.pop();
        b.push().translate(4.2f, 0, 8.8f).rotateY(14);
        b.bevelBox(-2.7f, 0, -1.7f, 2.7f, 0.62f, 1.7f, 0.06f, BLUE_BOX);
        b.pop();
    }

    /** Besace de cuir appuyée contre le mur, bandoulière arrachée enroulée au sol. */
    static void sacoche(MeshBuilder b) {
        int m0 = b.mark();
        b.push().translate(7.0f, 0, 1.6f).rotateY(6).rotateX(-15);
        float w = 6.8f, e = 2.4f, h = 5.2f;
        b.bevelBox(-w / 2, 0, -e / 2, w / 2, h, e / 2, 0.7f, CUIR_USE);
        b.bevelBox(-w / 2 - 0.08f, h - 3.2f, e / 2 - 0.25f, w / 2 + 0.08f, h + 0.15f, e / 2 + 0.3f, 0.4f, CUIR_USE);
        for (float x : new float[]{-1.8f, 1.8f}) {
            b.bevelBox(x - 0.28f, 1.0f, e / 2 + 0.25f, x + 0.28f, h - 0.6f, e / 2 + 0.4f, 0.05f, DARK);
            b.bevelBox(x - 0.42f, 1.8f, e / 2 + 0.36f, x + 0.42f, 2.4f, e / 2 + 0.52f, 0.06f, BRASS);
        }
        b.pop();
        caler(b, m0, 0.05f);
        float[][] p = new float[18][];
        for (int k = 0; k < 18; k++) {
            double a = k / 17.0 * Math.PI * 1.7;
            p[k] = MeshBuilder.p(11.8f + (float) Math.cos(a) * 1.5f, 0.25f + k * 0.015f, 5.4f + (float) Math.sin(a) * 2.0f);
        }
        float[] rr = new float[18];
        java.util.Arrays.fill(rr, 0.24f);
        b.tube(p, rr, 6, CUIR_USE, true, true, 0, false);
    }

    // ------------------------------------------------------------------ anciennes signatures (utilisables par les lots)
    static void cagette(MeshBuilder b, float x0, float y0, float z0, float L, float W, float H, Mat m) {
        cagette(b, x0, y0, z0, L, W, H, m, false);
    }

    static void carton(MeshBuilder b, float x0, float y0, float z0, float w, float h, float d, boolean fragile) {
        carton(b, x0, y0, z0, w, h, d, fragile, false, CARTON);
    }

    static void bacPlastique(MeshBuilder b, float x0, float y0, float z0) {
        bacPlastique(b, x0, y0, z0, false);
    }

    static void casierLait(MeshBuilder b, float x0, float y0, float z0, boolean bouteilles) {
        casierLait(b, x0, y0, z0, bouteilles, false);
    }

    static void boiteChaussures(MeshBuilder b, float x0, float y0, float z0, Mat m) {
        boiteChaussures(b, x0, y0, z0, m, true);
    }
}
