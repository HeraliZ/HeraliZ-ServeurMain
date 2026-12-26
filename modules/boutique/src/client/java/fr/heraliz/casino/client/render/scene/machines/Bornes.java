package fr.heraliz.casino.client.render.scene.machines;

import fr.heraliz.casino.client.render.mesh.Mat;

/**
 * Feuille commune des quatre machines a sous : textures/machine/bornes.png et son calque _glow, dessines par
 * modules/boutique/outils/bornes/feuille_bornes.py (memes rectangles des deux cotes). En haut, ce que toutes partagent
 * (laiton, chrome, email noir, ampoules, pupitre) ; dessous, une colonne de 256 par machine : flanc, montant, facade
 * eclairee sous le pupitre, enseigne du dessus, deux matieres.
 */
final class Bornes {
    private Bornes() {
    }

    static final String SHEET = "/bornes";

    static final Mat LAITON = tri(0, 0, 64, 64, 4), CHROME = tri(64, 0, 64, 64, 4), NOIR = tri(128, 0, 64, 64, 12), ACIER = tri(192, 0, 64, 64, 4);
    /** Joncs (demi-ronds) : le long de u, le galbe dans v ; a poser avec BorneRig.filet. */
    static final Mat BANDE = Mat.fit(0, 64, 256, 16), BANDE_NOIRE = Mat.fit(0, 80, 256, 16);
    static final Mat AMPOULE = Mat.fit(0, 96, 64, 64);
    static final Mat[] PETITS = {Mat.fit(64, 96, 48, 48), Mat.fit(112, 96, 48, 48), Mat.fit(160, 96, 48, 48)};
    static final Mat PUPITRE = Mat.fit(256, 0, 512, 80), PUPITRE_FACE = Mat.fit(256, 80, 512, 112), BAS = Mat.fit(256, 192, 512, 64), HAUT = Mat.fit(0, 192, 256, 64);
    static final Mat VINYLE = Mat.fit(768, 0, 128, 128), VINYLE_COTE = Mat.fit(768, 128, 256, 32), LIQUIDE = Mat.fit(896, 0, 64, 128);
    static final Mat BLANC = Mat.fit(960, 0, 64, 64), BOIS = tri(768, 160, 256, 96, 17), SOMBRE = tri(960, 64, 64, 64, 6);

    /** Pieces d'une machine : k = 0 Rotten, 1 Olympe, 2 Loup, 3 La Niche. */
    record Pieces(Mat flanc, Mat montant, Mat a, Mat b, Mat facade, int x) {
        /** Rectangle de l'enseigne du dessus (256 x 112). */
        Mat enseigne(int dx, int dy, int w, int h) {
            return Mat.fit(x + dx, 912 + dy, w, h);
        }
    }

    static Pieces pieces(int k, float worldA, float worldB) {
        int x = 256 * k;
        return new Pieces(Mat.fit(x, 256, 128, 448), Mat.fit(x + 128, 256, 48, 448), tri(x + 176, 256, 80, 224, worldA), tri(x + 176, 480, 80, 224, worldB), Mat.fit(x, 704, 256, 208), x);
    }

    private static Mat tri(int x, int y, int w, int h, float world) {
        return Mat.tri(x, y, w, h, world);
    }
}
