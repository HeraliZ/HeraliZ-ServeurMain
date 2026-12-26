package fr.heralisz.utils.cine;

import fr.heraliz.airstrike.client.fx.Nuee;

/**
 * Le grand feu du terminus, écrit pour la nuée des frappes (fr.heraliz.airstrike.client.fx.Nuee) et rien d'autre : l'aperçu hors du jeu
 * (outils/aeronefs) peut le peindre tel quel.
 */
final class CineFeux {
    private CineFeux() {}

    /** Le réservoir de la motrice : une boule de feu qui remplit la grotte et tient plus d'une seconde et demie (trois poussées), le souffle
     *  qui chasse la poussière au ras du sol, les morceaux qui volent en traînant leur feu ; la fumée noire ne vient qu'après. */
    static void embrasement(Nuee N, double X, double Y, double Z) {
        int i = N.naitre(Nuee.BOUFFEE, Nuee.I_ETOILE, Nuee.LUEUR, X, Y + 3, Z, 0, 0, 0, 6, false);
        N.taille(i, 20f, 34f, 0.6f).couleur(i, 0xFFF0CC, 1f).fondu(i, 0.01f, 0.2f);
        for (int k = 0; k < 3; k++) {                                // la lueur de l'air, relancée à chaque poussée
            i = N.naitre(Nuee.BOUFFEE, Nuee.I_HALO, Nuee.LUEUR, X, Y + 4, Z, 0, 0.02, 0, 30, false);
            N.taille(i, 26f, 46f, 0.12f).couleur(i, 0xFF7A26, 0.75f).fondu(i, 1f, 0.25f).plusTard(i, k * 13);
        }
        double[][] pousses = {{0, 0, 0, 44, 1.45}, {9, -7, -1.5, 24, 1.15}, {19, 4.0, -2.5, 26, 1.30}};       // retard, décalage, combien, force
        for (double[] p : pousses) {
            for (int k = 0; k < p[3]; k++) {
                double a = N.r() * Math.PI * 2, h = N.r(), c = Math.sqrt(1 - h * h * 0.85), v = p[4] * (0.16 + 0.52 * N.r());
                i = N.naitre(Nuee.BOUFFEE, Nuee.I_BOUFFEE + (int) (N.r() * 8), Nuee.FUMEE, X + p[1] + Math.cos(a) * c * 1.4, Y + 1.2 + 1.6 * h, Z + p[2] + Math.sin(a) * c * 1.4,
                        Math.cos(a) * c * v + 0.10, (0.10 + 0.75 * h) * v, Math.sin(a) * c * v, 78 + (int) (N.r() * 40), false);
                N.taille(i, 3.8f, 11.5f + 6.0f * N.r(), 0.15f).vol(i, 0.90f, -0.0034f, 0f).couleur(i, 0x241C16, 0.97f).chaleur(i, 1.24f + 0.16f * N.r(), 38f + 16f * N.r())
                        .fondu(i, 0.6f, 0.45f).tourne(i, N.r() * 6.28f, N.g() * 0.012f).auSol(i, Y).plusTard(i, (int) p[0] + (int) (N.r() * 4));
            }
        }
        for (int k = 0; k < 40; k++) {                               // le souffle : la poussière soulevée court sur le sol dans tous les sens
            double a = (k + N.r()) / 40 * Math.PI * 2, v = 0.55 + 0.30 * N.r();
            i = N.naitre(Nuee.BOUFFEE, Nuee.I_BOUFFEE + (int) (N.r() * 8), Nuee.FUMEE, X + Math.cos(a) * 2, Y + 0.3, Z + Math.sin(a) * 2, Math.cos(a) * v, 0.03 + 0.05 * N.r(), Math.sin(a) * v,
                    44 + (int) (N.r() * 22), false);
            N.taille(i, 0.8f, 2.6f + 1.4f * N.r(), 0.08f).vol(i, 0.968f, -0.0004f, 0f).couleur(i, 0x94826A, 0.60f).fondu(i, 1.5f, 0.25f).tourne(i, N.r() * 6.28f, N.g() * 0.02f).auSol(i, Y)
                    .plusTard(i, 1);
        }
        for (int k = 0; k < 30; k++) {                               // tôles, roues, éclats en feu
            double a = N.r() * Math.PI * 2, v = 0.25 + 0.55 * N.r();
            i = N.naitre(Nuee.ECLAT, Nuee.I_ECLAT + (int) (N.r() * 8), Nuee.MATIERE, X, Y + 1.5, Z, Math.cos(a) * v, 0.35 + 0.60 * N.r(), Math.sin(a) * v, 60 + (int) (N.r() * 30), false);
            float e = 0.16f + 0.34f * N.r() * N.r();
            N.taille(i, e, e, 0.1f).vol(i, 0.985f, 0.036f, 0f).couleur(i, k % 3 == 0 ? 0x7A1420 : 0x2E2A28, 1f).fondu(i, 0.01f, 0.9f).tourne(i, N.r() * 6.28f, N.g() * 0.3f)
                    .pose(i, (float) Y, k % 2 == 0 ? 2 : 0).plusTard(i, (int) (N.r() * 12));
        }
    }
}
