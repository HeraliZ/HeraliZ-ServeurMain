package fr.heraliz.casino.client.render.scene.machines;

import fr.heraliz.casino.client.render.mesh.Mat;
import fr.heraliz.casino.client.render.mesh.MeshBuilder;

import static fr.heraliz.casino.client.render.mesh.MeshBuilder.p;
import static fr.heraliz.casino.client.render.mesh.MeshBuilder.v;

/**
 * Cotes communes aux machines a sous (Rotten, Olympe, Loup, La Niche) : la fenetre du jeu (WX0..WX1 x WY0..WY1, ecran en SZ,
 * vitre en FZ), le titre de la machine au-dessus, dans le meme ecran et derriere la meme vitre (WY1..PY1), et le pupitre.
 * Le meuble lui-meme est dans BorneRig.
 */
final class SlotRig {
    private SlotRig() {
    }

    static final float FZ = 14.2f, SZ = 13.65f;
    static final float WX0 = 1.9f, WX1 = 14.1f, WY0 = 18.6f, WY1 = 31.4f;
    /** Titre affiche au-dessus du jeu : hauteur, haut de l'image (l'ecran va de WY0 a PY1). */
    static final float TITLE_H = 4.2f, PY1 = WY1 + TITLE_H;
    /** Cadre de l'ecran : cotes (x, bas, haut) et plan de la facade (devant la vitre). */
    static final float TV_X0 = 0.5f, TV_X1 = 15.5f, TV_Y0 = 16.8f, TV_Y1 = PY1 + 1.6f, TV_FRONT = 14.75f;
    /** Pupitre incline : translate(8, 15.5, 14.8), rotateX(10). */
    static final float DECK_X = 8, DECK_Y = 15.5f, DECK_Z = 14.8f, DECK_TILT = 10;

    /**
     * Titre affiche par l'ecran (zone WY1..PY1 de l'image) : un quad de l'atlas de la machine, a dessiner en
     * lumineux comme le reste de l'ecran.
     */
    static void title(MeshBuilder b, Mat card) {
        b.face(card, v(0, 0, 1), p(WX0 + 0.12f, WY1 + 0.14f, SZ + 0.012f), p(WX1 - 0.12f, WY1 + 0.14f, SZ + 0.012f), p(WX1 - 0.12f, PY1 - 0.12f, SZ + 0.012f),
                p(WX0 + 0.12f, PY1 - 0.12f, SZ + 0.012f));
    }

    /**
     * Embrasure de l'ecran : parois sombres de la fenetre entre l'ecran et la vitre (ne mordent pas sur l'image),
     * de y0 a y1 (une borne qui s'allonge la refait a sa hauteur).
     */
    static void embrasure(MeshBuilder b, Mat dark, float y0, float y1) {
        embrasure(b, dark, y0, y1, true, true);
    }

    /** Idem ; bottom / top : avec la paroi du bas (en y0) / du haut (en y1). Sans bottom ni top : les deux parois laterales. */
    static void embrasure(MeshBuilder b, Mat dark, float y0, float y1, boolean bottom, boolean top) {
        if (!bottom && top) {
            b.face(dark, v(0, -1, 0), p(WX0, y1, SZ), p(WX0, y1, TV_FRONT), p(WX1, y1, TV_FRONT), p(WX1, y1, SZ));
            return;
        }
        b.face(dark, v(1, 0, 0), p(WX0, y0, SZ), p(WX0, y0, TV_FRONT), p(WX0, y1, TV_FRONT), p(WX0, y1, SZ));
        b.face(dark, v(-1, 0, 0), p(WX1, y0, TV_FRONT), p(WX1, y0, SZ), p(WX1, y1, SZ), p(WX1, y1, TV_FRONT));
        if (bottom) b.face(dark, v(0, 1, 0), p(WX0, y0, TV_FRONT), p(WX0, y0, SZ), p(WX1, y0, SZ), p(WX1, y0, TV_FRONT));
        if (top) b.face(dark, v(0, -1, 0), p(WX0, y1, SZ), p(WX0, y1, TV_FRONT), p(WX1, y1, TV_FRONT), p(WX1, y1, SZ));
    }
}
