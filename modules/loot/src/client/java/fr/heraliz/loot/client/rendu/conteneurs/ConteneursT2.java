package fr.heraliz.loot.client.rendu.conteneurs;

import fr.heraliz.loot.client.rendu.mesh.MeshBuilder;

import static fr.heraliz.loot.client.rendu.conteneurs.AtlasCivil.*;
import static fr.heraliz.loot.client.rendu.conteneurs.AtlasUsure.*;
import static fr.heraliz.loot.client.rendu.conteneurs.KitCivil.*;
import static fr.heraliz.loot.client.rendu.conteneurs.KitUsure.*;

/**
 * T2 — maisons, villes, villages, fermes : objets du quotidien (carton, bois, émail, plastique, jute, osier, cuir),
 * abandonnés depuis des mois (monde post-apocalyptique : rouille, casse, scotch, objets renversés).
 * Échelle réelle (1 px = 6,25 cm, le joueur fait 1,8 m) ; placements vraisemblables, dos au mur (z = 0) ; les petits
 * objets sont en piles ; frigo et boîte aux lettres montent sur deux blocs, le coffre de jardin s'étale sur deux.
 */
final class ConteneursT2 {
    private ConteneursT2() {
    }

    /** Sac de jute plein (90 x 50 x 22 cm) couché, le long de X. */
    static void sacJute(MeshBuilder b, float cx, float y, float cz, float ang, int graine) {
        b.push().translate(cx, y, cz).rotateY(ang).rotateZ(90);
        b.lathe(new float[][]{{0.01f, -7.0f}, {1.3f, -6.7f}, {2.4f, -5.6f}, {2.6f, 0}, {2.4f, 5.4f}, {1.6f, 6.6f}, {0.6f, 7.2f}, {0.01f, 7.5f}},
                20, 0, 360, BURLAP, 0.66f, 1.45f, 0.04f, 0.6f, graine, false);
        b.pop();
    }
}
