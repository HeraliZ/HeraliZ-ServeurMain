package fr.heraliz.loot.client.rendu.conteneurs;

import fr.heraliz.loot.client.rendu.mesh.Mat;
import fr.heraliz.loot.client.rendu.mesh.MeshBuilder;
import org.joml.Matrix4f;
import org.joml.Vector3f;

import static fr.heraliz.loot.client.rendu.conteneurs.AtlasCivil.*;
import static fr.heraliz.loot.client.rendu.conteneurs.AtlasUsure.*;
import static fr.heraliz.loot.client.rendu.conteneurs.KitUsure.*;
import static fr.heraliz.loot.client.rendu.conteneurs.LotT1aAtlas.*;
import static fr.heraliz.loot.client.rendu.conteneurs.LotT1aKit.*;
import static fr.heraliz.loot.client.rendu.mesh.MeshBuilder.p;

/**
 * Lot T1a — rue, commerces, déchets : le loot le plus commun, partout en ville (sacs poubelle, bacs, bennes, cartons,
 * journaux, caddie, palettes, cagettes, vitrines et distributeurs pillés, affaires abandonnées, pneus, fûts...).
 * Échelle réelle (1 px = 6,25 cm, joueur 1,8 m), dos au mur en z = 0, posés au sol, usure DayZ partout.
 * Modèles : ce fichier (rue, déchets), {@link LotT1a2} (commerces), {@link LotT1a3} (affaires, atelier, marché).
 */
public final class LotT1a {
    private LotT1a() {
    }

    public static void enregistrer() {
        Conteneurs.ajouter("t1_poubelle_metal", "t1", "metal", "Poubelle en tôle", "Metal trash can", LotT1a::poubelleMetal);
        Conteneurs.ajouter("t1_cartons_ecrases", "t1", "carton", "Cartons abandonnés", "Abandoned boxes", LotT1a::cartonsEcrases);
        Conteneurs.ajouter("t1_paquets_journaux", "t1", "carton", "Paquets de journaux", "Newspaper bundles", LotT1a2::paquetsJournaux);
        Conteneurs.ajouter("t1_caddie_renverse", "t1", "metal", "Caddie renversé", "Overturned shopping cart", LotT1a2::caddie);
        Conteneurs.ajouter("t1_cagettes_marche", "t1", "plastique", "Cagettes de marché", "Market crates", LotT1a2::cagettesMarche);
        Conteneurs.ajouter("t1_caisses_biere", "t1", "plastique", "Casiers à bière", "Beer crates", LotT1a2::caissesBiere);
        Conteneurs.ajouter("t1_frigo_boissons", "t1", "metal", "Vitrine réfrigérée", "Drinks fridge", LotT1a2::frigoBoissons);
        Conteneurs.verre("t1_frigo_boissons", LotT1a2::frigoVerre);
        Conteneurs.collision("t1_frigo_boissons", new float[]{3.0f, 0, 0.3f, 13.0f, 31.6f, 10.2f});
        Conteneurs.ajouter("t1_distributeur_snacks", "t1", "metal", "Distributeur automatique", "Vending machine", LotT1a2::distributeur);
        Conteneurs.verre("t1_distributeur_snacks", LotT1a2::distributeurVerre);
        Conteneurs.ajouter("t1_corbeille_rue", "t1", "metal", "Corbeille de rue", "Street litter bin", LotT1a2::corbeilleRue);
        Conteneurs.verre("t1_corbeille_rue", LotT1a2::corbeilleSac);
        Conteneurs.collision("t1_corbeille_rue", new float[]{3.6f, 0, 0.8f, 12.8f, 15.6f, 9.4f});
        Conteneurs.ajouter("t1_sacs_courses", "t1", "plastique", "Sacs de courses", "Grocery bags", LotT1a3::sacsCourses);
        Conteneurs.ajouter("t1_cartable", "t1", "tissu", "Cartable d'écolier", "School backpack", LotT1a3::cartable);
        Conteneurs.ajouter("t1_sac_a_main", "t1", "tissu", "Sac à main", "Handbag", LotT1a3::sacAMain);
        Conteneurs.ajouter("t1_valise_ouverte", "t1", "plastique", "Valise ouverte", "Open suitcase", LotT1a3::valiseOuverte);
        Conteneurs.ajouter("t1_tas_vetements", "t1", "tissu", "Tas de vêtements", "Pile of clothes", LotT1a3::tasVetements);
        Conteneurs.ajouter("t1_fut_brule", "t1", "metal", "Fût brûle-tout", "Burn barrel", LotT1a3::futBrule);
        Conteneurs.ajouter("t1_boites_pizza", "t1", "carton", "Boîtes à pizza", "Pizza boxes", LotT1a3::boitesPizza);
        Conteneurs.ajouter("t1_presentoir_journaux", "t1", "metal", "Présentoir à journaux", "Newspaper box", LotT1a2::presentoir);
        Conteneurs.verre("t1_presentoir_journaux", LotT1a2::presentoirVerre);
    }

    // =================================================================== 2. poubelle en tôle

    /**
     * Poubelle ronde galvanisée (75 cm, Ø 50) contre le mur : nervurée, cabossée, piquée de rouille, deux anses ; un sac
     * noir déborde, noué ; le couvercle tombé est appuyé contre elle ; canette et papiers au pied.
     */
    static void poubelleMetal(MeshBuilder b) {
        float cx = 6.1f, cz = 5.0f;
        Bosse coups = (x, y, z) -> coup(cx + 1.7f, 6.0f, cz + 3.9f, 2.4f, 0.55f).enfonce(x, y, z)
                + coup(cx - 3.0f, 10.2f, cz + 2.6f, 1.9f, 0.4f).enfonce(x, y, z);
        float[][] corps = rond(new float[]{7.1f, 0}, new float[]{7.4f, 0.2f}, new float[]{7.4f, 0.6f}, new float[]{7.3f, 0.75f},
                new float[]{7.45f, 3.2f}, new float[]{7.85f, 3.45f}, new float[]{7.85f, 3.65f}, new float[]{7.5f, 3.9f},
                new float[]{7.75f, 7.7f}, new float[]{8.15f, 7.95f}, new float[]{8.15f, 8.15f}, new float[]{7.8f, 8.4f},
                new float[]{8.0f, 11.1f}, new float[]{8.35f, 11.25f}, new float[]{8.4f, 11.55f}, new float[]{8.1f, 11.7f});
        cuve(b, cx, cz, corps, 5, GALVA_ROUILLE, false, coups);
        cuve(b, cx, cz, rond(new float[]{7.95f, 11.68f}, new float[]{7.6f, 8.0f}), 5, GALVA_ROUILLE, true, null);
        // anses
        for (int sg = -1; sg <= 1; sg += 2) {
            float x = cx + sg * 3.95f;
            for (float dz : new float[]{-1.1f, 1.1f}) b.bevelBox(Math.min(x, x + sg * 0.45f), 9.1f, cz + dz - 0.3f, Math.max(x, x + sg * 0.45f), 10.1f, cz + dz + 0.3f, 0.08f, GALVA);
            b.tube(new float[][]{p(x + sg * 0.35f, 9.5f, cz - 1.1f), p(x + sg * 0.85f, 8.95f, cz - 0.9f), p(x + sg * 0.95f, 8.75f, cz),
                    p(x + sg * 0.85f, 8.95f, cz + 0.9f), p(x + sg * 0.35f, 9.5f, cz + 1.1f)}, fill(5, 0.13f), 6, GALVA, false, false, 0, false);
        }
        // sac qui déborde : jupe rabattue sur le bord, dôme noué
        Bosse ondule = (x, y, z) -> -0.13f * (float) Math.sin(Math.atan2(z - cz, x - cx) * 7) * (y < 11.0f ? 1 : 0.3f);
        cuve(b, cx, cz, rond(new float[]{8.55f, 10.1f}, new float[]{8.8f, 11.3f}, new float[]{8.75f, 11.85f}, new float[]{8.05f, 12.02f}, new float[]{7.4f, 11.98f}), 5, SAC_POUBELLE, false, ondule);
        mou(b, place(cx, 11.7f, cz, 0, 0, 0), new float[][]{{3.75f, 0}, {3.9f, 0.7f}, {3.4f, 1.6f}, {2.4f, 2.3f}, {1.0f, 2.75f}, {0.35f, 2.95f}, {0.01f, 3.05f}},
                16, 1, 1, 0.08f, 0.5f, 5, SAC_POUBELLE, 0);
        noeud(b, cx + 0.2f, 14.6f, cz, 40, SAC_POUBELLE);
        // couvercle tombé, appuyé contre la poubelle (bombé vers l'extérieur)
        b.push().translate(11.55f, 4.12f, cz + 0.5f).rotateY(-12).rotateZ(-68);
        b.cylinder(4.2f, -0.25f, 0.25f, 24, GALVA_ROUILLE, GALVA_ROUILLE, null);
        b.push().translate(0, 0.24f, 0).scale(1, 0.3f, 1);
        b.sphereSection(4.0f, 20, 5, 0, 90, GALVA_ROUILLE);
        b.pop();
        b.push().translate(0, 0.3f, 0);
        b.torus(2.6f, 0.1f, 20, 4, 0, 360, GALVA);
        b.pop();
        for (float x : new float[]{-1.3f, 1.3f}) b.bevelBox(x - 0.3f, 1.25f, -0.35f, x + 0.3f, 1.85f, 0.35f, 0.08f, GALVA);
        b.tube(new float[][]{p(-1.3f, 1.8f, 0), p(-0.9f, 2.25f, 0), p(0.9f, 2.25f, 0), p(1.3f, 1.8f, 0)}, fill(4, 0.14f), 6, GALVA, false, false, 0, false);
        b.pop();
        // rouille et coulures sous le bord, sous l'anse ; boue au pied
        decalCyl(b, COULURE_1, cx, cz, 4.05f, 70, 9.9f, 1.1f, 2.2f, 0);
        decalCyl(b, COULURE_3, cx, cz, 4.0f, 118, 10.3f, 0.9f, 1.8f, 0);
        decalCyl(b, ROUILLE.asFit().sub(0.2f, 0.2f, 0.6f, 0.5f), cx, cz, 3.95f, 100, 2.0f, 2.2f, 1.4f, 0);
        decalCyl(b, BOUE_1, cx, cz, 3.92f, 85, 1.3f, 3.6f, 1.6f, 0);
        decalCyl(b, AFFICHE, cx, cz, 3.96f, 58, 5.6f, 2.4f, 2.4f, -6);
        // au pied
        canetteEcrasee(b, 13.9f, 11.6f, CAN_BIERE, -20, 7);
        papierFroisse(b, 2.6f, 0, 11.4f, 0.7f, JOURNAL, 8);
        feuille(b, 7.2f, 0, 12.2f, 2.4f, 3.0f, -15, 0.1f, JOURNAL);
        jonchee(b, 1.5f, 10.5f, 14.5f, 15.0f, 5, FEUILLES, 1.2f, 9);
    }

    // =================================================================== 5. cartons abandonnés

    /** Carton aplati (deux panneaux, rabats pliés), appuyé contre le mur ; face imprimée optionnelle. */
    static void cartonAplati(MeshBuilder b, float x, float zBas, float ry, float inclin, float l1, float l2, float h, Mat face, Mat m) {
        b.push().translate(x, 0, zBas).rotateY(ry).rotateX(-inclin);
        float hr = h * 0.24f, ep = 0.28f;
        // panneau 1 (imprimé), panneau 2 un peu plié en V
        for (int k = 0; k < 2; k++) {
            float l = k == 0 ? l1 : l2;
            b.push();
            if (k == 1) b.translate(l1 + 0.04f, 0, 0).rotateY(-9);
            b.bevelBox(0, 0, 0, l, hr - 0.03f, ep, 0.06f, m);
            b.push().translate(0, hr, 0).rotateX(-5);
            b.bevelBox(0, 0, 0, l, h - 2 * hr - 0.03f, ep, 0.06f, m, new Mat[]{null, null, null, null, null, k == 0 ? face : null}, 0);
            b.push().translate(0, h - 2 * hr, 0).rotateX(9);
            b.bevelBox(0, 0, 0, l, hr, ep, 0.06f, m);
            b.pop();
            b.pop();
            b.pop();
        }
        b.pop();
    }

    /** Carton de 40 x 30 x 30 cm ouvert, affaissé, rabats ouverts (un arraché), rempli de vieux journaux. */
    static void cartonOuvert(MeshBuilder b, float x, float z, float ry) {
        cartonOuvert(b, x, 0, z, ry, 0);
    }

    /** contenu : 0 = vieux journaux, 1 = bouteilles d'eau (palette). */
    static void cartonOuvert(MeshBuilder b, float x, float y0, float z, float ry, int contenu) {
        b.push().translate(x, y0, z).rotateY(ry);
        float w = 6.4f, d = 4.8f, h = 4.6f;
        float[][] prof = {{w, d, 0.12f, 0}, {w + 0.3f, d + 0.25f, 0.14f, h}, {w + 0.3f - 0.5f, d + 0.25f - 0.5f, 0.14f, h}};
        cuve(b, 0, 0, prof, 1, CARTON, false, null);
        cuve(b, 0, 0, new float[][]{{w - 0.2f, d - 0.25f, 0.12f, h}, {w - 0.5f, d - 0.5f, 0.12f, 0.2f}}, 1, CARTON_MOUILLE, true, null);
        decalT(b, CT_LESSIVE, 0, h / 2, d / 2 + 0.07f, w - 0.4f, h - 0.4f, 0, 1.56f, 0, 0.1f);
        decalT(b, ETIQUETTE_DECHIREE, (w + 0.15f) / 2 + 0.02f, 2.6f, 0.4f, 2.4f, 1.2f, 90, 1.9f, 0, 0.05f);
        if (contenu == 0) {
            // journaux dedans (pile), journal plié qui dépasse
            b.bevelBox(-2.7f, 0.2f, -1.9f, 2.6f, 4.2f, 1.8f, 0.1f, TRANCHE, new Mat[]{null, null, null, UNE, null, null}, 0);
            b.push().translate(-0.6f, 4.0f, 0.8f).rotateY(15).rotateX(-38);
            b.bevelBox(-1.6f, 0, -0.12f, 1.6f, 3.6f, 0.12f, 0.04f, JOURNAL);
            b.pop();
            papierFroisse(b, 1.4f, 4.15f, -0.6f, 0.75f, JOURNAL, 31);
        } else {
            b.face(CARTON_MOUILLE, MeshBuilder.v(0, 1, 0), p(-2.9f, 0.22f, 2.1f), p(2.9f, 0.22f, 2.1f), p(2.9f, 0.22f, -2.1f), p(-2.9f, 0.22f, -2.1f));
            for (float[] q : new float[][]{{-2.0f, -1.1f}, {0, -1.1f}, {2.0f, 1.1f}, {-2.0f, 1.1f}}) {
                b.push().translate(q[0], 0.25f, q[1]);
                b.lathe(new float[][]{{0.72f, 0}, {0.72f, 3.3f}, {0.5f, 4.0f}, {0.24f, 4.5f}}, 8, 0, 360, PLASTIQUE_USE, 1, 1, 0, 0, 0, false);
                b.cylinder(0.26f, 4.5f, 4.85f, 8, PLASTIC_BLUE, null, PLASTIC_BLUE);
                b.pop();
            }
        }
        // rabats : avant rabattu dehors, gauche ouvert, arrière dressé, droit arraché
        float yh = h - 0.05f, ep = 0.14f;
        b.push().translate(0, yh, d / 2 + 0.12f).rotateX(118);
        b.bevelBox(-w / 2 - 0.1f, 0, -ep, w / 2 + 0.1f, d / 2, 0, 0.04f, CARTON);
        b.pop();
        b.push().translate(0, yh, -d / 2 - 0.12f).rotateX(-22);
        b.bevelBox(-w / 2 - 0.1f, 0, 0, w / 2 + 0.1f, d / 2 - 0.1f, ep, 0.04f, CARTON);
        b.pop();
        b.push().translate(-w / 2 - 0.15f, yh, 0).rotateZ(76);
        b.bevelBox(-ep, 0, -d / 2, 0, w / 2 - 0.2f, d / 2, 0.04f, CARTON_MOUILLE);
        b.pop();
        b.push().translate(w / 2 + 0.15f, yh, 0).rotateZ(-14);
        b.bevelBox(0, 0, -d / 2 + 0.3f, ep, 0.9f, d / 2 - 1.4f, 0.04f, CARTON);
        b.bevelBox(0, 0, d / 2 - 1.35f, ep, 0.45f, d / 2 - 0.2f, 0.04f, CARTON);
        b.pop();
        b.pop();
    }

    /**
     * Cartons abandonnés contre le mur : deux cartons aplatis appuyés (l'un imprimé, l'autre détrempé) et un carton ouvert
     * affaissé plein de vieux journaux ; journaux épars et flaque au sol.
     */
    static void cartonsEcrases(MeshBuilder b) {
        cartonAplati(b, 0.8f, 2.64f, 0, 14, 6.4f, 4.8f, 9.6f, CT_EAU, CARTON);
        cartonAplati(b, 5.6f, 3.0f, -7, 15, 5.2f, 4.0f, 7.8f, CT_FRAGILE, CARTON_MOUILLE);
        cartonOuvert(b, 11.6f, 10.3f, -14);
        feuille(b, 4.0f, 0, 12.4f, 3.0f, 3.8f, 35, 0.15f, UNE);
        feuille(b, 6.4f, 0, 14.0f, 2.8f, 3.4f, -20, 0.1f, JOURNAL);
        papierFroisse(b, 2.2f, 0, 9.6f, 0.7f, JOURNAL, 32);
        decalO(b, D_FLAQUE, 'y', 4.6f, 0, 7.0f, 6.0f, 4.0f, -10, 0.07f);
        jonchee(b, 8.0f, 13.0f, 15.0f, 15.6f, 4, FEUILLES, 1.2f, 33);
    }
}
