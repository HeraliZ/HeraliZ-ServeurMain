package fr.heraliz.loot.client.rendu.conteneurs;

import fr.heraliz.loot.client.rendu.mesh.MeshBuilder;

import static fr.heraliz.loot.client.rendu.conteneurs.AtlasLoot.*;
import static fr.heraliz.loot.client.rendu.conteneurs.Kit.*;
import static fr.heraliz.loot.client.rendu.conteneurs.KitUsure.*;
import static fr.heraliz.loot.client.rendu.mesh.MeshBuilder.p;

/**
 * T4 — militaire : acier et planches peints olive, toile, pochoirs, cordes, ferrures. Petites bases, piste, cité des
 * nains, abandonnées en hâte : caisses forcées, cadenas coupés, boue, rouille. Échelle réelle (1 px = 6,25 cm) ; posés
 * dos au mur (z = 0 : mur, avant vers +Z) ; les longues caisses occupent deux blocs vers la droite (x jusqu'à 32).
 */
final class ConteneursT4 {
    private ConteneursT4() {
    }

    /** Boîte à munitions (type M2A1, 30 x 15 x 19 cm), couchée le long de X, coin bas-arrière-gauche (x0, y0, z0). */
    static void boiteMunitions(MeshBuilder b, float x0, float y0, float z0, boolean pochoir) {
        boiteMunitions(b, x0, y0, z0, pochoir, false);
    }

    /** ouverte : couvercle arraché (il est posé ailleurs), boîte vide. */
    static void boiteMunitions(MeshBuilder b, float x0, float y0, float z0, boolean pochoir, boolean ouverte) {
        float L = 4.9f, W = 2.5f, H = 3.0f;
        float yc = y0 + H * 0.78f, x1 = x0 + L, z1 = z0 + W, zc = (z0 + z1) / 2;
        b.bevelBox(x0, y0, z0, x1, yc, z1, 0.14f, OD_STEEL);
        b.bevelBox(x0 + 0.35f, y0 + 0.55f, z1 - 0.02f, x1 - 0.35f, y0 + 0.7f, z1 + 0.06f, 0.03f, OD_STEEL);
        if (ouverte) {
            b.box(x0 + 0.25f, yc - 0.06f, z0 + 0.25f, x1 - 0.25f, yc + 0.05f, z1 - 0.25f, AtlasUsure.INTERIEUR_SALE);
        } else {
            b.bevelBox(x0 - 0.08f, yc - 0.02f, z0 - 0.08f, x1 + 0.08f, y0 + H, z1 + 0.08f, 0.12f, OD_STEEL);
            b.bevelBox(x0 + 0.5f, y0 + H - 0.03f, z0 + 0.45f, x1 - 0.5f, y0 + H + 0.08f, z1 - 0.45f, 0.04f, OD_STEEL);
            // poignée rabattue, levier de fermeture
            b.tube(new float[][]{p(x0 + 1.3f, y0 + H + 0.12f, zc), p(x1 - 1.3f, y0 + H + 0.12f, zc)}, new float[]{0.12f, 0.12f}, 6, OD_DARK, true, true, 0, false);
        }
        b.bevelBox(x1 + 0.04f, y0 + H * 0.45f, zc - 0.5f, x1 + 0.2f, y0 + H + 0.02f, zc + 0.5f, 0.05f, OD_STEEL);
        if (pochoir) pochoir(b, S_762, 'z', x0 + L / 2, y0 + 1.1f, z1 + 0.07f, 3.2f, 0.8f);
    }
}
