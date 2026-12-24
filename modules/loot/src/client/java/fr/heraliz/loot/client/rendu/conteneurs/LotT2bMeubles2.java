package fr.heraliz.loot.client.rendu.conteneurs;

import fr.heraliz.loot.client.rendu.mesh.Mat;
import fr.heraliz.loot.client.rendu.mesh.MeshBuilder;

import static fr.heraliz.loot.client.rendu.conteneurs.AtlasCivil.BOTTLE_GREEN;
import static fr.heraliz.loot.client.rendu.conteneurs.AtlasCivil.BRASS;
import static fr.heraliz.loot.client.rendu.conteneurs.AtlasCivil.PAINT_RED;
import static fr.heraliz.loot.client.rendu.conteneurs.AtlasCivil.WHITE;
import static fr.heraliz.loot.client.rendu.conteneurs.AtlasUsure.*;
import static fr.heraliz.loot.client.rendu.conteneurs.KitUsure.*;
import static fr.heraliz.loot.client.rendu.conteneurs.LotT2bAtlas.*;
import static fr.heraliz.loot.client.rendu.conteneurs.LotT2bKit.*;
import static fr.heraliz.loot.client.rendu.mesh.MeshBuilder.p;
import static fr.heraliz.loot.client.rendu.mesh.MeshBuilder.v;

/**
 * Lot T2b, meubles (suite) : buffet de ferme peint, vaisselier, coffre de bout de lit, machine à coudre à pédale,
 * pile de valises anciennes.
 */
final class LotT2bMeubles2 {
    private LotT2bMeubles2() {
    }

    /** Côtés à cadre et panneau d'un meuble (montants d'angle de 1,3 de profondeur). */
    static void cotes(MeshBuilder b, float x0, float x1, float z0, float zf, float yb, float yp0, float yp1, float yt, Mat m) {
        for (int c = 0; c < 2; c++) {
            b.push();
            if (c == 0) b.translate(x0 + 0.1f, 0, z0 + 1.25f).rotateY(-90);
            else b.translate(x1 - 0.1f, 0, zf - 1.25f).rotateY(90);
            float L = zf - z0 - 2.5f;
            bois(b, -0.05f, yp1, -1.0f, L + 0.05f, yt, -0.05f, 0.12f, m);
            bois(b, -0.05f, yb, -1.0f, L + 0.05f, yp0, -0.05f, 0.12f, m);
            panneau(b, 0, yp0, L, yp1, -0.05f, m);
            b.pop();
        }
    }

    // =================================================================== coffre
    /**
     * Coffre de bout de lit en chêne (85 x 45 x 48 cm) à panneaux : couvercle entrouvert, retenu par une couverture
     * écossaise qui dépasse et pend devant ; poignées de fer, moraillon, pieds à patins ; lettres éparpillées au sol.
     */
    static void coffreBois(MeshBuilder b) {
        Mat bo = CHENE;
        float x0 = 1.2f, x1 = 14.8f, z0 = 0.8f, zf = 7.8f, yb = 0.9f, yt = 7.4f;
        for (float[] q : new float[][]{{x0 + 0.1f, zf - 1.2f}, {x1 - 1.3f, zf - 1.2f}, {x0 + 0.1f, z0 + 0.1f}, {x1 - 1.3f, z0 + 0.1f}}) {
            b.bevelBox(q[0], 0, q[1], q[0] + 1.2f, yb + 0.05f, q[1] + 1.1f, 0.15f, bo);
        }
        bois(b, x0 - 0.05f, yb, zf - 1.0f, x0 + 1.0f, yt, zf, 0.14f, bo);
        bois(b, x1 - 1.0f, yb, zf - 1.0f, x1 + 0.05f, yt, zf, 0.14f, bo);
        bois(b, x0 - 0.05f, yb, z0, x0 + 1.0f, yt, z0 + 1.0f, 0.14f, bo, NZ);
        bois(b, x1 - 1.0f, yb, z0, x1 + 0.05f, yt, z0 + 1.0f, 0.14f, bo, NZ);
        float rz0 = zf - 0.85f, rz1 = zf - 0.08f;
        bois(b, x0 + 0.95f, yb, rz0, x1 - 0.95f, yb + 1.1f, rz1, 0.12f, bo);
        bois(b, x0 + 0.95f, yt - 1.0f, rz0, x1 - 0.95f, yt, rz1, 0.12f, bo);
        bois(b, 7.5f, yb + 1.05f, rz0 + 0.05f, 8.5f, yt - 0.95f, rz1 + 0.05f, 0.12f, bo);
        panneau(b, x0 + 1.0f, yb + 1.1f, 7.5f, yt - 1.0f, rz1, bo);
        panneau(b, 8.5f, yb + 1.1f, x1 - 1.0f, yt - 1.0f, rz1, bo);
        cotes(b, x0, x1, z0 - 0.25f, zf + 0.25f, yb, yb + 1.1f, yt - 1.0f, yt, bo);
        // intérieur sombre (vu par l'entrebâillement)
        b.color(0.5f, 0.46f, 0.42f);
        bois(b, x0 + 0.9f, yb, z0 + 0.9f, x1 - 0.9f, yb + 0.6f, zf - 0.9f, 0.04f, bo);
        b.color(1);
        // poignées de fer forgé et moraillon
        for (int c = -1; c <= 1; c += 2) {
            float x = c < 0 ? x0 + 0.28f : x1 - 0.28f;
            for (float z : new float[]{3.0f, 5.6f}) b.bevelBox(Math.min(x - c * 0.04f, x + c * 0.25f), 4.6f, z - 0.35f, Math.max(x - c * 0.04f, x + c * 0.25f), 5.6f, z + 0.35f, 0.06f, AtlasCivil.DARK);
            b.tube(new float[][]{p(x + c * 0.2f, 5.0f, 3.0f), p(x + c * 0.55f, 4.0f, 3.2f), p(x + c * 0.55f, 4.0f, 5.4f), p(x + c * 0.2f, 5.0f, 5.6f)}, fill(4, 0.14f), 6, ROUILLE, false, false, 0, false);
            coulure(b, c < 0 ? 'x' : 'X', x, 4.6f, 3.0f, 0.9f, c < 0 ? 0 : 2);
        }
        b.bevelBox(7.3f, yt - 1.6f, rz1 + 0.04f, 8.7f, yt - 0.1f, rz1 + 0.2f, 0.06f, ROUILLE);
        b.box(7.9f, yt - 1.3f, rz1 + 0.19f, 8.1f, yt - 0.7f, rz1 + 0.26f, AtlasCivil.DARK);
        // couvercle entrouvert (gonds à l'arrière), retenu par la couverture
        float ang = -8;
        b.push().translate(0, yt, z0 + 0.1f).rotateX(ang).translate(0, -yt, -(z0 + 0.1f));
        bois(b, x0 - 0.3f, yt + 0.02f, z0 - 0.05f, x1 + 0.3f, yt + 0.75f, zf + 0.35f, 0.2f, bo);
        bois(b, x0 + 0.2f, yt + 0.72f, z0 + 0.4f, x1 - 0.2f, yt + 1.0f, zf - 0.1f, 0.12f, bo);
        b.bevelBox(7.55f, yt - 0.9f, zf + 0.3f, 8.45f, yt + 0.6f, zf + 0.45f, 0.05f, ROUILLE);
        b.pop();
        drap(b, couvertureCoffre(yt, zf), PLAID);
        // usure : lettres éparpillées, auréole, boue, toile sous le coffre
        epars(b, 3.0f, 9.2f, 13.0f, 13.6f, 7, PAPIER, 1.6f, 21);
        epars(b, 9.0f, 10.0f, 12.0f, 13.0f, 2, JOURNAL, 2.2f, 22);
        decal(b, AUREOLE, 'z', 11.6f, 4.0f, rz1 - 0.1f, 2.2f, 1.8f);
        boue(b, 'z', 8.0f, yb, rz1, 10.0f, 1.0f, 1);
        toile(b, x0 + 1.35f, yb - 0.02f, zf - 0.5f, 2.0f, 0.85f, 0, 0);
    }

    /** Couverture coincée sous le couvercle : elle sort de la caisse et pend devant les panneaux. */
    static float[][][] couvertureCoffre(float yt, float zf) {
        float[][] yz = {{yt - 1.2f, 4.0f}, {yt - 0.4f, 5.5f}, {yt + 0.2f, 6.8f}, {yt + 0.42f, zf - 0.2f}, {yt + 0.3f, zf + 0.4f}, {yt - 0.4f, zf + 0.7f},
                {yt - 1.6f, zf + 0.78f}, {yt - 2.8f, zf + 0.8f}, {yt - 3.9f, zf + 0.88f}};
        int ni = yz.length, nj = 8;
        float[][][] P = new float[ni][nj][];
        for (int i = 0; i < ni; i++) {
            float pend = i >= 5 ? (i - 4) / 4f : 0;
            for (int j = 0; j < nj; j++) {
                float u = j / (float) (nj - 1);
                float xa = 4.4f - pend * 0.3f, xc = 10.6f + pend * 0.2f;
                float x = xa + (xc - xa) * u;
                float pli = (float) Math.sin(u * Math.PI * 3 + i * 0.5f) * (0.08f + 0.22f * pend);
                float dy = i >= 5 ? -(float) Math.sin(u * Math.PI) * 0.6f * pend : (i == 3 || i == 4 ? (float) Math.sin(u * Math.PI * 4) * 0.08f : 0);
                P[i][j] = new float[]{x, yz[i][0] + dy, yz[i][1] + pli};
            }
        }
        return P;
    }

    // =================================================================== machine à coudre
    /**
     * Machine à coudre ancienne (tête noire à décor doré « AURORE ») sur son meuble à pédale : piétement de fonte
     * ajouré, volant, courroie, pédale ; caisson de tiroirs à gauche (un tiroir ouvert sur des bobines) ; tissu sous
     * le pied, ciseaux, bobine tombée qui déroule son fil, toile d'araignée dans le piétement.
     */
    static void machineCoudre(MeshBuilder b) {
        float x0 = 1.0f, x1 = 15.0f, z0 = 0.8f, z1 = 7.8f, yt = 11.2f;
        // piétement : deux montants ajourés (double face), traverse, pédale, volant
        for (float x : new float[]{5.8f, 13.2f}) {
            b.face(FONTE_AJOUREE, v(1, 0, 0), p(x + 0.12f, 0, 7.4f), p(x + 0.12f, 0, 1.2f), p(x + 0.12f, yt - 0.05f, 1.2f), p(x + 0.12f, yt - 0.05f, 7.4f));
            b.face(FONTE_AJOUREE, v(-1, 0, 0), p(x - 0.12f, 0, 1.2f), p(x - 0.12f, 0, 7.4f), p(x - 0.12f, yt - 0.05f, 7.4f), p(x - 0.12f, yt - 0.05f, 1.2f));
        }
        b.tube(new float[][]{p(5.8f, 1.65f, 4.3f), p(13.2f, 1.65f, 4.3f)}, fill(2, 0.22f), 8, FONTE, false, false, 0, false);
        b.push().translate(9.5f, 1.2f, 5.0f).rotateX(-12);
        b.bevelBox(-3.0f, 0, -1.6f, 3.0f, 0.28f, 1.6f, 0.1f, FONTE);
        for (float x = -2.4f; x < 2.5f; x += 0.8f) b.box(x, 0.27f, -1.2f, x + 0.35f, 0.32f, 1.2f, ROUILLE);
        b.pop();
        b.push().translate(12.6f, 6.0f, 4.3f).rotateZ(90);
        b.torus(2.3f, 0.2f, 18, 5, 0, 360, FONTE);
        b.cylinder(0.35f, -0.3f, 0.3f, 8, FONTE, FONTE, FONTE);
        b.pop();
        for (int k = 0; k < 4; k++) {
            double a = Math.toRadians(k * 90 + 20);
            b.tube(new float[][]{p(12.6f, 6.0f, 4.3f), p(12.6f, 6.0f + 2.15f * (float) Math.sin(a), 4.3f + 2.15f * (float) Math.cos(a))}, fill(2, 0.12f), 5, FONTE, false, false, 0, false);
        }
        b.tube(new float[][]{p(12.45f, 7.0f, 5.2f), p(11.2f, 1.6f, 5.6f)}, fill(2, 0.1f), 5, FONTE, false, false, 0, false);
        b.tube(new float[][]{p(12.4f, 8.3f, 4.3f), p(12.0f, yt + 0.6f, 3.8f), p(11.9f, yt + 2.9f, 3.9f)}, fill(3, 0.06f), 4, CUIR_FAUVE, false, false, 0, false);
        // plateau et caisson de tiroirs
        bois(b, x0, yt, z0, x1, yt + 0.5f, z1, 0.16f, CHENE, NZ);
        bois(b, 1.4f, 5.6f, 1.1f, 5.2f, yt + 0.02f, 7.3f, 0.1f, CHENE, NZ);
        for (int k = 0; k < 3; k++) {
            float y0 = 5.85f + k * 1.8f;
            float s = k == 1 ? 1.8f : 0;
            b.color(0.9f, 0.85f, 0.8f);
            bois(b, 1.6f, y0, 7.25f + s, 5.0f, y0 + 1.6f, 7.65f + s, 0.1f, CHENE);
            b.color(1);
            if (k != 2) bouton(b, 3.3f, y0 + 0.8f, 7.65f + s, 0.22f, BRASS);
            else boulon(b, 3.3f, y0 + 0.8f, 7.65f, 0.07f);
            if (s > 0) {
                bois(b, 1.7f, y0 + 0.05f, 7.25f + s - 3.5f, 4.9f, y0 + 0.3f, 7.27f + s, 0.04f, CHENE);
                bois(b, 1.62f, y0 + 0.12f, 7.31f + s - 3.5f, 1.87f, y0 + 1.3f, 7.22f + s, 0.03f, CHENE);
                bois(b, 4.73f, y0 + 0.12f, 7.31f + s - 3.5f, 4.98f, y0 + 1.3f, 7.22f + s, 0.03f, CHENE);
                for (int q = 0; q < 3; q++) bobine(b, 2.5f + q * 0.9f, y0 + 0.3f, 7.25f + s - 1.0f - (q % 2) * 0.8f, q);
            }
        }
        // tête de machine
        float yb = yt + 0.5f;
        b.bevelBox(4.8f, yb - 0.02f, 2.4f, 11.8f, yb + 0.5f, 5.8f, 0.15f, FONTE);
        b.bevelBox(9.9f, yb + 0.45f, 3.2f, 11.4f, yb + 3.4f, 5.0f, 0.5f, FONTE);
        b.bevelBox(5.8f, yb + 2.5f, 3.3f, 11.2f, yb + 3.8f, 4.9f, 0.3f, FONTE);
        b.bevelBox(5.2f, yb + 1.6f, 3.2f, 6.6f, yb + 3.9f, 5.0f, 0.4f, FONTE);
        decal(b, DECOR_MACHINE, 'z', 8.6f, yb + 3.15f, 4.9f, 3.2f, 0.66f);
        b.push().translate(5.75f, yb + 0.5f, 4.6f);
        b.cylinder(0.08f, 0, 1.15f, 5, CHROME_PIQUE, null, null);
        b.pop();
        b.bevelBox(5.45f, yb + 0.6f, 4.3f, 6.1f, yb + 0.8f, 5.1f, 0.05f, CHROME_PIQUE);
        b.push().translate(11.45f, yb + 3.0f, 4.1f).rotateZ(-90);
        b.cylinder(1.05f, 0, 0.45f, 14, FONTE, CHROME_PIQUE, CHROME_PIQUE);
        b.pop();
        b.push().translate(8.6f, yb + 3.78f, 4.1f);
        b.cylinder(0.07f, 0, 0.9f, 5, CHROME_PIQUE, null, null);
        b.cylinder(0.3f, 0.15f, 0.75f, 8, PAINT_RED, CHROME_PIQUE, CHROME_PIQUE);
        b.pop();
        // tissu sous le pied, ciseaux, pelote, bobine tombée et son fil
        b.push().translate(6.4f, yb + 0.52f, 5.0f).rotateY(14);
        b.bevelBox(-2.2f, 0, -1.3f, 1.6f, 0.1f, 1.6f, 0.04f, TORCHON);
        b.pop();
        b.push().translate(12.8f, yt + 0.5f, 6.3f).rotateY(-35);
        b.bevelBox(-1.0f, 0, -0.08f, 0.6f, 0.08f, 0.08f, 0.02f, CHROME_PIQUE);
        b.push().rotateY(14);
        b.bevelBox(-1.0f, 0.06f, -0.08f, 0.6f, 0.14f, 0.08f, 0.02f, CHROME_PIQUE);
        b.pop();
        b.push().translate(0.85f, 0.04f, 0.2f);
        b.torus(0.25f, 0.06f, 8, 3, 0, 360, AtlasCivil.DARK);
        b.translate(0, 0.04f, -0.5f);
        b.torus(0.25f, 0.06f, 8, 3, 0, 360, AtlasCivil.DARK);
        b.pop();
        b.pop();
        b.push().translate(2.8f, yt + 0.5f, 3.4f);
        b.cylinder(0.55f, 0, 0.3f, 10, CHENE, null, CHENE);
        b.translate(0, 0.3f, 0).scale(1, 0.75f, 1);
        b.sphereSection(0.6f, 10, 4, 0, 90, PLAID);
        b.pop();
        b.push().translate(9.2f, 0.34f, 10.6f).rotateY(30).rotateZ(90);
        bobine(b, 0, -0.35f, 0, 0);
        b.pop();
        b.tube(new float[][]{p(9.2f, 0.4f, 10.6f), p(10.4f, 0.05f, 9.6f), p(11.0f, 0.05f, 8.2f), p(11.6f, 0.2f, 7.2f), p(12.1f, 2.0f, 6.6f), p(12.6f, yt - 0.2f, 6.9f)},
                fill(6, 0.035f), 3, PAINT_RED, false, false, 0, false);
        // usure
        toile(b, 5.95f, 4.6f, 3.3f, 3.0f, 2.4f, 0, 0);
        toile(b, 13.0f, yt - 0.02f, 2.0f, 2.4f, 2.0f, 180, 0);
        epars(b, 4.0f, 8.4f, 9.0f, 11.6f, 3, TORCHON, 1.0f, 33);
    }

    /** Bobine de fil (bois et fil coloré), axe +Y local, posée en (x, y, z). */
    static void bobine(MeshBuilder b, float x, float y, float z, int c) {
        Mat[] fils = {PAINT_RED, AtlasCivil.POLICE_BLUE, AtlasCivil.YELLOW};
        b.push().translate(x, y, z);
        b.cylinder(0.32f, 0, 0.1f, 8, CHENE, CHENE, CHENE);
        b.cylinder(0.26f, 0.1f, 0.6f, 8, fils[c % 3], null, null);
        b.cylinder(0.32f, 0.6f, 0.7f, 8, CHENE, null, CHENE);
        b.pop();
    }

    // =================================================================== valises
    /**
     * Pile de valises anciennes contre le mur : grande valise de cuir fauve, valise de toile rayée, petite valise de
     * cuir sombre, carton à chapeau ; une quatrième debout, appuyée contre la pile. Sangles et boucles, coins de laiton,
     * étiquettes d'hôtel délavées, poignée cassée, poussière.
     */
    static void valisesAnciennes(MeshBuilder b) {
        valise(b, 6.4f, 0, 4.0f, 11.2f, 6.6f, 3.2f, 3, CUIR_FAUVE, CUIR_USE, 0, true);
        valise(b, 6.0f, 3.22f, 3.9f, 9.6f, 5.8f, 2.9f, -6, TOILE_VALISE, CUIR_USE, 1, false);
        valise(b, 6.6f, 6.14f, 3.6f, 7.4f, 4.8f, 2.4f, 9, CUIR_USE, CUIR_USE, 2, true);
        // carton à chapeau
        b.push().translate(6.2f, 8.56f, 3.4f).rotateY(20);
        b.cylinder(2.1f, 0, 2.3f, 16, TOILE_VALISE, null, null);
        b.cylinder(2.2f, 1.75f, 2.55f, 16, CUIR_FAUVE, null, CUIR_FAUVE);
        b.tube(new float[][]{p(-1.4f, 2.55f, 0), p(-0.6f, 3.3f, 0.2f), p(0.6f, 3.3f, 0.2f), p(1.4f, 2.55f, 0)}, fill(4, 0.08f), 5, AtlasCivil.TAPE, false, false, 0, false);
        b.pop();
        // valise debout sur la tranche, penchée contre la pile (poignée vers l'avant)
        float L = 8.8f, W = 5.6f, H = 2.5f;
        b.push().translate(12.75f, 0.1f, 3.9f).rotateZ(10).translate(H / 2, 0, 0).rotateZ(90).translate(L / 2, 0, 0);
        valiseLocale(b, L, W, H, TOILE_VALISE, CUIR_FAUVE, 3, false, 0);
        b.pop();
        decal(b, AUREOLE, 'y', 9.0f, 3.22f + 2.9f, 6.2f, 2.4f, 1.6f, 30);
        toile(b, 6.2f, 11.1f, 0.06f, 1.5f, 2.4f, -90, 0);
    }

    /** Valise couchée (centre (cx, y, cz) au sol de la valise, L le long de X, W en profondeur, H en hauteur), tournée de ang degrés. */
    static void valise(MeshBuilder b, float cx, float y, float cz, float L, float W, float H, float ang, Mat cuir, Mat bord, int eti, boolean poignee) {
        b.push().translate(cx, y, cz).rotateY(ang).translate(0, H / 2, 0);
        valiseLocale(b, L, W, H, cuir, bord, eti, poignee, MeshBuilder.SKIP_NY);
        b.pop();
    }

    /** Valise centrée en 0 (L selon X, H selon Y, W selon Z), face avant (poignée, serrures) vers +Z. */
    static void valiseLocale(MeshBuilder b, float L, float W, float H, Mat cuir, Mat bord, int eti, boolean poignee, int skip) {
        float l = L / 2, h = H / 2, w = W / 2;
        b.bevelBox(-l, -h, -w, l, h, w, Math.min(0.4f, H * 0.18f), cuir, null, skip);
        b.bevelBox(-l - 0.08f, -0.18f, -w - 0.08f, l + 0.08f, 0.12f, w + 0.08f, 0.1f, bord);
        b.box(-l - 0.14f, -h + 0.05f, w - 0.5f, -l + 0.5f, h - 0.05f, w + 0.14f, BRASS);
        b.box(l - 0.5f, -h + 0.05f, w - 0.5f, l + 0.14f, h - 0.05f, w + 0.14f, BRASS);
        for (float x : new float[]{-l * 0.55f, l * 0.55f}) {
            b.box(x - 0.4f, -h - 0.04f, -w - 0.04f, x + 0.4f, h + 0.04f, w + 0.04f, bord);
            b.bevelBox(x - 0.5f, h - 0.9f, w + 0.02f, x + 0.5f, h - 0.3f, w + 0.14f, 0.05f, BRASS);
        }
        for (float x : new float[]{-l * 0.25f, l * 0.25f}) b.bevelBox(x - 0.35f, -0.35f, w + 0.06f, x + 0.35f, 0.35f, w + 0.2f, 0.06f, BRASS);
        b.bevelBox(-1.3f, 0.2f, w + 0.02f, -0.9f, 0.5f, w + 0.25f, 0.05f, BRASS);
        if (poignee) {
            b.bevelBox(0.9f, 0.2f, w + 0.02f, 1.3f, 0.5f, w + 0.25f, 0.05f, BRASS);
            b.tube(new float[][]{p(-1.1f, 0.4f, w + 0.2f), p(-0.8f, 0.6f, w + 0.75f), p(0.8f, 0.6f, w + 0.75f), p(1.1f, 0.4f, w + 0.2f)}, fill(4, 0.18f), 6, bord, false, false, 0, false);
        } else {
            // poignée cassée : un seul côté, qui pend
            b.tube(new float[][]{p(-1.1f, 0.4f, w + 0.2f), p(-0.85f, 0.15f, w + 0.6f), p(-0.6f, -0.5f, w + 0.55f)}, fill(3, 0.18f), 6, bord, false, true, 0, false);
        }
        Mat sticker = ETIQ_VALISE.sub((eti % 2) * 0.5f, (eti / 2) * 0.5f, (eti % 2) * 0.5f + 0.5f, (eti / 2) * 0.5f + 0.5f);
        float s = Math.min(3.0f, W * 0.55f);
        b.push().translate(-l * 0.12f, h, 0).rotateX(-90).rotateZ(eti * 37 % 30 - 15);
        b.decalZ(sticker, 0, 0, 0.11f, s, s);
        b.pop();
    }
}
