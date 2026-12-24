package fr.heraliz.loot.client.rendu.conteneurs;

import fr.heraliz.loot.client.rendu.mesh.Mat;
import fr.heraliz.loot.client.rendu.mesh.MeshBuilder;

import static fr.heraliz.loot.client.rendu.conteneurs.AtlasCivil.BOTTLE_BROWN;
import static fr.heraliz.loot.client.rendu.conteneurs.AtlasCivil.BOTTLE_GREEN;
import static fr.heraliz.loot.client.rendu.conteneurs.AtlasCivil.BRASS;
import static fr.heraliz.loot.client.rendu.conteneurs.AtlasCivil.DARK;
import static fr.heraliz.loot.client.rendu.conteneurs.AtlasCivil.ENAMEL;
import static fr.heraliz.loot.client.rendu.conteneurs.AtlasCivil.PAINT_RED;
import static fr.heraliz.loot.client.rendu.conteneurs.AtlasCivil.PLASTIC_GREY;
import static fr.heraliz.loot.client.rendu.conteneurs.AtlasCivil.WHITE;
import static fr.heraliz.loot.client.rendu.conteneurs.AtlasUsure.*;
import static fr.heraliz.loot.client.rendu.conteneurs.KitUsure.*;
import static fr.heraliz.loot.client.rendu.conteneurs.LotT2bAtlas.*;
import static fr.heraliz.loot.client.rendu.conteneurs.LotT2bKit.*;
import static fr.heraliz.loot.client.rendu.mesh.MeshBuilder.p;
import static fr.heraliz.loot.client.rendu.mesh.MeshBuilder.v;

/**
 * Lot T2b, atelier, cave et cuisine : établi, servante d'atelier, tonneau sur chantier, casier à bouteilles, étagère
 * de cave, congélateur coffre, cuisinière à bois.
 */
final class LotT2bAtelier {
    private LotT2bAtelier() {
    }

    // =================================================================== tonneau
    static float rayonTonneau(float y, float L, float rb, float rt) {
        return rt + (rb - rt) * (float) Math.sin(Math.PI * Math.max(0, Math.min(1, y / L)));
    }

    /**
     * Tonneau de vin (110 L) couché sur son chantier, fond tourné vers l'avant : douelles tachées de vin et de
     * moisissure, cercles rouillés, fond marqué à la craie, bonde, cannelle de laiton qui a coulé (flaque séchée) ;
     * bouteille vide au sol, toiles d'araignée.
     */
    static void tonneau(MeshBuilder b) {
        float cx = 8.0f, cy = 6.9f, zA = 1.0f, L = 12.0f, rb = 4.5f, rt = 3.65f;
        // chantier : longrines, traverses à cales
        b.color(0.72f, 0.68f, 0.62f);
        for (float x : new float[]{3.0f, 11.8f}) bois(b, x, 0, zA + 0.2f, x + 1.2f, 0.9f, zA + L - 0.2f, 0.1f, SAPIN);
        for (float z : new float[]{zA + 2.0f, zA + L - 3.2f}) {
            bois(b, 2.4f, 0.85f, z, 13.6f, 2.4f, z + 1.2f, 0.1f, SAPIN);
            b.push().translate(0, 0, z + 0.05f);
            b.prism(new float[][]{{3.2f, 2.38f}, {6.0f, 2.38f}, {3.2f, 6.6f}}, 1.1f, SAPIN, SAPIN);
            b.prism(new float[][]{{12.8f, 2.38f}, {12.8f, 6.6f}, {10.0f, 2.38f}}, 1.1f, SAPIN, SAPIN);
            b.pop();
        }
        b.color(1);
        // tonneau
        b.push().translate(cx, cy, zA).rotateX(90);
        float[][] prof = new float[11][];
        for (int k = 0; k <= 10; k++) {
            float y = k * L / 10;
            prof[k] = new float[]{rayonTonneau(y, L, rb, rt), y};
        }
        b.lathe(prof, 20, 0, 360, TONNEAU, 1, 1, 0, 0, 0, false);
        b.hollowCylinder(rt, rt - 0.3f, L - 0.4f, L, 20, TONNEAU);
        b.push().translate(0, L - 0.4f, 0);
        b.disc(rt - 0.29f, 0, 20, FOND_TONNEAU, true);
        b.pop();
        b.disc(rt, 0.02f, 20, TONNEAU, false);
        // cercles : chacun sur un seul segment du profil, parallèle aux douelles (décalé de 0,15 le long de la normale)
        for (float y : new float[]{0.3f, 1.5f, 2.65f, 8.65f, 9.95f, 11.15f}) {
            int k = Math.min(9, (int) (y / (L / 10)));
            float ya = prof[k][1], yb = prof[k + 1][1], ra = prof[k][0], rb2 = prof[k + 1][0];
            float t0 = (y - ya) / (yb - ya), t1 = (y + 0.55f - ya) / (yb - ya);
            float dr = rb2 - ra, dy = yb - ya, ln = (float) Math.hypot(dr, dy), nr = dy / ln * 0.15f, ny = -dr / ln * 0.15f;
            float r0 = ra + dr * t0, y0 = ya + dy * t0, r1 = ra + dr * t1, y1 = ya + dy * t1;
            b.lathe(new float[][]{{r0, y0}, {r0 + nr, y0 + ny}, {r1 + nr, y1 + ny}, {r1, y1}}, 20, 0, 360, ROUILLE, 1, 1, 0, 0, 0, false);
        }
        // bonde sur le dessus (local -Z = monde +Y)
        b.push().translate(0, L * 0.5f, -rb + 0.15f).rotateX(-90);
        b.cylinder(0.6f, 0, 0.4f, 10, CHENE, null, CHENE);
        b.pop();
        b.pop();
        // cannelle de laiton (robinet) sur le fond, en bas
        float yr = cy - 2.1f, zr = zA + L - 0.4f;
        b.push().translate(cx, yr, zr).rotateX(90);
        b.cylinder(0.32f, 0, 1.7f, 10, BRASS, null, BRASS);
        b.pop();
        b.push().translate(cx, yr - 0.9f, zr + 1.5f);
        b.cylinder(0.2f, 0, 0.9f, 8, BRASS, BRASS, null);
        b.pop();
        b.bevelBox(cx - 0.12f, yr + 0.25f, zr + 1.05f, cx + 0.12f, yr + 1.1f, zr + 1.35f, 0.05f, BRASS);
        b.bevelBox(cx - 0.6f, yr + 1.05f, zr + 1.08f, cx + 0.6f, yr + 1.3f, zr + 1.32f, 0.05f, BRASS);
        b.color(0.55f, 0.24f, 0.28f);
        decal(b, AUREOLE, 'y', cx + 0.3f, 0, zr + 2.0f, 3.6f, 2.6f, 10);
        b.color(1);
        // bouteille vide couchée, toiles
        b.push().translate(3.0f, 0.6f, 14.2f).rotateY(-20).rotateZ(-90).translate(0, -2.4f, 0);
        bouteille(b, BOTTLE_GREEN, DARK, 8);
        b.pop();
        toile(b, 12.3f, 6.2f, 4.6f, 1.4f, 5.2f, 0, 0);
        toile(b, 8.0f, 12.6f, 0.06f, 2.4f, 2.0f, -90, 0);
        toile(b, 3.7f, 6.3f, zA + L - 0.6f, 1.6f, 3.6f, 180, 0);
    }

    // =================================================================== congélateur coffre
    /**
     * Congélateur coffre (110 x 60 x 85 cm) sur deux blocs : émail jauni et rouillé en bas, couvercle entrouvert calé
     * par un manche cassé sur un intérieur moisi (sacs de congélation pourris, flaque), grille de compresseur,
     * thermostat, badge ; fuite séchée au pied.
     */
    static void congelateur(MeshBuilder b) {
        float x0 = 0.5f, x1 = 18.1f, z0 = 0.6f, z1 = 10.2f, yb = 0.6f, yt = 13.6f, e = 0.6f;
        b.bevelBox(x0 + 0.4f, 0, z0 + 0.4f, x1 - 0.4f, yb + 0.05f, z1 - 0.4f, 0.1f, DARK, null, NZ);
        b.bevelBox(x0, yb, z0, x1, yt, z1, 0.3f, ENAMEL, null, PY | NZ);
        // rebord et parois intérieures
        float yi = 2.4f, ix0 = x0 + e, ix1 = x1 - e, iz0 = z0 + e, iz1 = z1 - e, yr = yt - 0.03f;
        b.face(ENAMEL, v(0, 1, 0), p(x0 + 0.29f, yr, z1 - 0.29f), p(x1 - 0.29f, yr, z1 - 0.29f), p(ix1, yr, iz1), p(ix0, yr, iz1));
        b.face(ENAMEL, v(0, 1, 0), p(ix0, yr, iz0), p(ix1, yr, iz0), p(x1 - 0.29f, yr, z0 + 0.29f), p(x0 + 0.29f, yr, z0 + 0.29f));
        b.face(ENAMEL, v(0, 1, 0), p(x0 + 0.29f, yr, z0 + 0.29f), p(ix0, yr, iz0), p(ix0, yr, iz1), p(x0 + 0.29f, yr, z1 - 0.29f));
        b.face(ENAMEL, v(0, 1, 0), p(ix1, yr, iz0), p(x1 - 0.29f, yr, z0 + 0.29f), p(x1 - 0.29f, yr, z1 - 0.29f), p(ix1, yr, iz1));
        b.face(INTERIEUR_SALE, v(0, 0, -1), p(ix1, yi, iz1), p(ix0, yi, iz1), p(ix0, yr, iz1), p(ix1, yr, iz1));
        b.face(INTERIEUR_SALE, v(0, 0, 1), p(ix0, yi, iz0), p(ix1, yi, iz0), p(ix1, yr, iz0), p(ix0, yr, iz0));
        b.face(INTERIEUR_SALE, v(1, 0, 0), p(ix0, yi, iz1), p(ix0, yi, iz0), p(ix0, yr, iz0), p(ix0, yr, iz1));
        b.face(INTERIEUR_SALE, v(-1, 0, 0), p(ix1, yi, iz0), p(ix1, yi, iz1), p(ix1, yr, iz1), p(ix1, yr, iz0));
        b.face(MOISI, v(0, 1, 0), p(ix0, yi, iz1), p(ix1, yi, iz1), p(ix1, yi, iz0), p(ix0, yi, iz0));
        // contenu pourri
        for (int k = 0; k < 5; k++) {
            b.push().translate(3.0f + k * 3.0f, yi + 0.9f + (k % 2) * 0.4f, 3.4f + (k % 3) * 1.6f).rotateY(k * 37);
            b.blob(1.5f, 0.9f, 1.1f, 0.7f, 0.12f, 1.4f, k, 10, SAC_POUBELLE);
            b.pop();
        }
        b.color(0.4f, 0.36f, 0.3f);
        decal(b, AUREOLE, 'y', 12.0f, yi, 7.0f, 4.0f, 3.0f, 30);
        b.color(1);
        // couvercle entrouvert (charnières à l'arrière), calé par un manche cassé
        float hz = z0 + 0.1f, ang = -11.5f;
        b.push().translate(0, yt, hz).rotateX(ang).translate(0, -yt, -hz);
        b.bevelBox(x0 - 0.05f, yt + 0.02f, z0 + 0.05f, x1 + 0.05f, yt + 1.25f, z1 + 0.15f, 0.4f, ENAMEL, new Mat[]{null, null, PLASTIC_GREY, null, null, null}, 0);
        b.box(x0 + 0.5f, yt - 0.1f, z0 + 0.5f, x1 - 0.5f, yt + 0.03f, z0 + 0.8f, CAOUTCHOUC_USE);
        b.box(x0 + 0.5f, yt - 0.1f, z1 - 0.7f, x1 - 0.5f, yt + 0.03f, z1 - 0.4f, CAOUTCHOUC_USE);
        b.bevelBox(7.6f, yt + 0.3f, z1 + 0.1f, 11.0f, yt + 0.95f, z1 + 0.6f, 0.15f, PLASTIC_GREY);
        b.push().translate(12.2f, yt + 0.62f, z1 + 0.15f).rotateX(90);
        b.cylinder(0.25f, 0, 0.15f, 8, CHROME_PIQUE, null, DARK);
        b.pop();
        b.pop();
        b.color(1.1f, 1.0f, 0.86f);
        b.tube(new float[][]{p(3.2f, yt - 0.3f, iz1 - 0.3f), p(3.4f, yt + 1.95f, iz1 - 0.55f)}, fill(2, 0.24f), 7, SAPIN, true, true, 0, false);
        b.color(1);
        // grille de compresseur (flanc droit), thermostat et voyants, badge
        for (int k = 0; k < 6; k++) b.box(x1 - 0.05f, 1.4f + k * 0.55f, 2.6f, x1 + 0.08f, 1.7f + k * 0.55f, 7.6f, DARK);
        b.bevelBox(1.6f, 10.8f, z1 - 0.05f, 4.4f, 12.6f, z1 + 0.2f, 0.1f, PLASTIC_GREY);
        bouton(b, 2.4f, 11.7f, z1 + 0.2f, 0.4f, DARK);
        b.box(3.4f, 11.9f, z1 + 0.19f, 3.8f, 12.2f, z1 + 0.26f, PAINT_RED);
        b.box(3.4f, 11.2f, z1 + 0.19f, 3.8f, 11.5f, z1 + 0.26f, BOTTLE_GREEN);
        decal(b, P_CONGEL, 'z', 7.0f, 11.8f, z1, 3.2f, 0.8f);
        // usure : rouille en bas, coulures, fuite au pied
        coulure(b, 'z', 6.0f, 3.2f, z1, 1.4f, 0);
        coulure(b, 'z', 14.6f, 4.4f, z1, 1.6f, 2);
        coulure(b, 'X', x1, 9.0f, 9.0f, 1.2f, 1);
        boue(b, 'z', 9.0f, yb, z1, 16.0f, 1.6f, 1);
        decal(b, AFFICHE, 'X', x1 + 0.08f, 9.4f, 4.4f, 3.2f, 3.2f, 6);
        b.color(0.3f, 0.28f, 0.24f);
        decal(b, AUREOLE, 'y', 12.4f, 0, 12.2f, 4.4f, 2.6f, -15);
        b.color(1);
    }

    // =================================================================== cuisinière à bois
    /**
     * Cuisinière mixte bois-charbon de ferme (85 x 55 x 85 cm) en fonte émaillée vert amande : porte du foyer ouverte
     * sur les cendres et un reste de bûche, cendrier tiré (cendre répandue), four à thermomètre, barre chromée,
     * plaque à rondelles, dosseret, tuyau qui rentre dans le mur ; bouilloire, bûches au pied ; suie, rouille, toile.
     */
    static void cuisiniere(MeshBuilder b) {
        float x0 = 1.2f, x1 = 14.8f, z0 = 0.8f, zf = 9.6f, yb = 1.0f, yt = 12.6f;
        for (float x : new float[]{x0 + 0.5f, x1 - 1.3f}) {
            for (float z : new float[]{z0 + 0.4f, zf - 1.2f}) b.bevelBox(x, 0, z, x + 0.8f, yb + 0.05f, z + 0.8f, 0.15f, FONTE);
        }
        vert(b);
        b.bevelBox(x0, yb, z0, x1, yt, zf, 0.3f, EMAIL, null, NZ | PZ);
        // façade autour de l'ouverture du foyer (x 2.0..6.0, y 7.4..11.0)
        float fx0 = 2.0f, fx1 = 6.0f, fy0 = 7.4f, fy1 = 11.0f, a = 0.3f;
        b.face(EMAIL, v(0, 0, 1), p(x0 + a, yb + a, zf), p(x1 - a, yb + a, zf), p(x1 - a, fy0, zf), p(x0 + a, fy0, zf));
        b.face(EMAIL, v(0, 0, 1), p(x0 + a, fy1, zf), p(x1 - a, fy1, zf), p(x1 - a, yt - a, zf), p(x0 + a, yt - a, zf));
        b.face(EMAIL, v(0, 0, 1), p(x0 + a, fy0, zf), p(fx0, fy0, zf), p(fx0, fy1, zf), p(x0 + a, fy1, zf));
        b.face(EMAIL, v(0, 0, 1), p(fx1, fy0, zf), p(x1 - a, fy0, zf), p(x1 - a, fy1, zf), p(fx1, fy1, zf));
        b.color(1);
        float zr = zf - 2.0f;
        b.face(FONTE, v(1, 0, 0), p(fx0, fy0, zf), p(fx0, fy0, zr), p(fx0, fy1, zr), p(fx0, fy1, zf));
        b.face(FONTE, v(-1, 0, 0), p(fx1, fy0, zr), p(fx1, fy0, zf), p(fx1, fy1, zf), p(fx1, fy1, zr));
        b.face(FONTE, v(0, -1, 0), p(fx0, fy1, zf), p(fx0, fy1, zr), p(fx1, fy1, zr), p(fx1, fy1, zf));
        b.face(CENDRE, v(0, 1, 0), p(fx0, fy0, zr), p(fx0, fy0, zf), p(fx1, fy0, zf), p(fx1, fy0, zr));
        b.face(FONTE, v(0, 0, 1), p(fx0, fy0, zr), p(fx1, fy0, zr), p(fx1, fy1, zr), p(fx0, fy1, zr));
        b.push().translate(4.0f, fy0 + 0.6f, zf - 1.0f).rotateY(20);
        b.color(0.35f);
        buche(b, 3.2f, 0.55f);
        b.color(1);
        b.pop();
        b.push().translate(4.0f, fy0, zf - 1.0f).scale(1.6f, 0.4f, 0.8f);
        b.sphereSection(1.0f, 8, 3, 0, 90, CENDRE);
        b.pop();
        decal(b, BRULURE, 'z', 4.0f, fy1 + 0.6f, zf, 3.6f, 1.1f);
        // porte du foyer ouverte (gond à gauche)
        float hx = fx0 - 0.15f, dz = zf + 0.05f;
        b.push().translate(hx, 0, dz).rotateY(-105).translate(-hx, 0, -dz);
        b.bevelBox(hx, fy0 - 0.2f, dz, hx + 4.3f, fy1 + 0.2f, dz + 0.3f, 0.1f, FONTE);
        b.bevelBox(hx + 0.4f, fy0 + 0.3f, dz + 0.28f, hx + 3.9f, fy1 - 0.3f, dz + 0.45f, 0.1f, FONTE);
        b.bevelBox(hx + 3.5f, (fy0 + fy1) / 2 - 0.2f, dz + 0.4f, hx + 4.6f, (fy0 + fy1) / 2 + 0.2f, dz + 0.7f, 0.08f, CHROME_PIQUE);
        b.pop();
        // cendrier tiré
        b.push().translate(0, 0, 1.6f);
        b.bevelBox(fx0, 2.0f, zf - 0.4f, fx1, 4.0f, zf + 0.2f, 0.1f, FONTE);
        b.bevelBox(fx0 + 0.2f, 2.1f, zf - 3.4f, fx1 - 0.2f, 3.4f, zf - 0.35f, 0.05f, ROUILLE);
        b.bevelBox(3.4f, 2.9f, zf + 0.15f, 4.6f, 3.2f, zf + 0.5f, 0.06f, CHROME_PIQUE);
        b.pop();
        b.push().translate(4.0f, 0, zf + 3.2f).scale(2.0f, 0.35f, 1.2f);
        b.sphereSection(1.0f, 10, 3, 0, 90, CENDRE);
        b.pop();
        // four : porte émaillée, thermomètre, poignée chromée ; tiroir à bois
        vert(b);
        b.bevelBox(6.6f, 3.0f, zf - 0.05f, 14.2f, 10.6f, zf + 0.3f, 0.2f, EMAIL);
        b.bevelBox(6.6f, 1.25f, zf - 0.05f, 14.2f, 2.75f, zf + 0.25f, 0.12f, EMAIL);
        b.color(1);
        b.push().translate(10.4f, 8.4f, zf + 0.3f).rotateX(90);
        b.cylinder(1.0f, 0, 0.12f, 14, BRASS, null, THERMO);
        b.pop();
        b.tube(new float[][]{p(7.4f, 10.1f, zf + 0.3f), p(7.6f, 10.1f, zf + 0.85f), p(13.2f, 10.1f, zf + 0.85f), p(13.4f, 10.1f, zf + 0.3f)}, fill(4, 0.14f), 6, CHROME_PIQUE, false, false, 0, false);
        b.bevelBox(9.6f, 1.8f, zf + 0.24f, 11.2f, 2.2f, zf + 0.5f, 0.06f, CHROME_PIQUE);
        decal(b, P_FOURNEAU, 'z', 10.4f, 11.6f, zf, 5.0f, 1.25f);
        bouton(b, 1.65f, 5.4f, zf, 0.25f, CHROME_PIQUE);
        // plaque de cuisson en fonte, rondelles, dosseret, barre chromée
        bois(b, x0 - 0.2f, yt - 0.05f, z0 + 0.05f, x1 + 0.2f, yt + 0.8f, zf + 0.3f, 0.12f, FONTE, NZ);
        float yp = yt + 0.8f;
        for (float r : new float[]{0.7f, 1.4f, 2.1f}) {
            b.push().translate(4.6f, yp, 5.0f);
            b.torus(r, 0.06f, 16, 3, 0, 360, METAL_NU);
            b.pop();
        }
        b.push().translate(10.6f, yp, 5.0f);
        b.torus(1.5f, 0.06f, 16, 3, 0, 360, METAL_NU);
        b.pop();
        vert(b);
        bois(b, x0, yp - 0.05f, z0 + 0.1f, x1, yp + 0.8f, z0 + 0.85f, 0.12f, EMAIL, NZ);
        b.color(1);
        b.tube(new float[][]{p(x0 + 0.4f, 11.7f, zf + 1.0f), p(x1 - 0.4f, 11.7f, zf + 1.0f)}, fill(2, 0.15f), 8, CHROME_PIQUE, true, true, 0, false);
        for (float x : new float[]{x0 + 0.6f, x1 - 0.6f}) {
            b.tube(new float[][]{p(x, 11.7f, zf - 0.05f), p(x, 11.7f, zf + 1.0f)}, fill(2, 0.1f), 5, CHROME_PIQUE, false, false, 0, false);
            coulure(b, 'z', x, 11.5f, zf, 0.7f, (int) x);
        }
        // tuyau : monte de la plaque puis rentre dans le mur
        b.tube(new float[][]{p(12.0f, yp - 0.2f, 2.6f), p(12.0f, 14.8f, 2.6f), p(12.0f, 15.5f, 2.15f), p(12.0f, 15.6f, 1.2f), p(12.0f, 15.6f, 0.06f)},
                fill(5, 0.82f), 12, FONTE, false, false, 0, false);
        b.tube(new float[][]{p(11.1f, 14.2f, 2.6f), p(12.9f, 14.2f, 2.6f)}, fill(2, 0.07f), 4, METAL_NU, false, false, 0, false);
        b.push().translate(12.0f, 15.6f, 0.06f).rotateX(90);
        b.cylinder(1.15f, 0, 0.14f, 14, ROUILLE, null, ROUILLE);
        b.pop();
        // bouilloire émaillée sur le feu
        b.push().translate(4.6f, yp, 5.0f);
        b.color(0.5f, 0.6f, 0.76f);
        b.lathe(new float[][]{{0.01f, 0}, {1.2f, 0}, {1.35f, 0.25f}, {1.35f, 1.3f}, {1.0f, 1.8f}, {0.5f, 1.95f}}, 14, 0, 360, EMAIL, 1, 1, 0, 0, 0, false);
        b.color(1);
        b.cylinder(0.52f, 1.9f, 2.05f, 10, DARK, null, DARK);
        b.tube(new float[][]{p(1.2f, 0.6f, 0), p(1.8f, 1.2f, 0), p(2.2f, 1.9f, 0)}, new float[]{0.24f, 0.17f, 0.12f}, 6, EMAIL, false, true, 0, false);
        b.tube(new float[][]{p(-0.9f, 1.6f, 0), p(-0.6f, 2.7f, 0), p(0.6f, 2.7f, 0), p(0.9f, 1.6f, 0)}, fill(4, 0.08f), 5, METAL_NU, false, false, 0, false);
        b.pop();
        // bûches au pied, petit bois
        b.push().translate(11.0f, 0.75f, 12.2f).rotateY(8);
        buche(b, 5.2f, 0.75f);
        b.pop();
        b.push().translate(11.4f, 0.75f, 13.8f).rotateY(-4);
        buche(b, 4.8f, 0.7f);
        b.pop();
        b.push().translate(11.2f, 2.0f, 13.0f).rotateY(15);
        buche(b, 4.6f, 0.65f);
        b.pop();
        for (int k = 0; k < 4; k++) {
            b.push().translate(7.0f + k * 0.5f, 0.15f, 12.6f + k * 0.3f).rotateY(30 + k * 25);
            b.bevelBox(-1.4f, 0, -0.15f, 1.4f, 0.3f, 0.15f, 0.05f, SAPIN);
            b.pop();
        }
        // usure
        coulure(b, 'x', x0, 6.0f, 5.0f, 1.2f, 1);
        decal(b, AUREOLE, 'X', x1, 5.0f, 4.6f, 3.0f, 2.4f);
        toile(b, 13.2f, 16.4f, 0.06f, 1.6f, 1.6f, -90, 0);
    }

    static void vert(MeshBuilder b) {
        b.color(0.6f, 0.74f, 0.62f);
    }
}
