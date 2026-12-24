package fr.heraliz.casino.client.render.scene.machines;

import fr.heraliz.casino.client.render.mesh.Mat;
import fr.heraliz.casino.client.render.mesh.MeshBuilder;

import static fr.heraliz.casino.client.render.mesh.MeshBuilder.p;
import static fr.heraliz.casino.client.render.mesh.MeshBuilder.v;

/**
 * Meuble commun aux machines a sous du casino du bunker : une vraie borne de salle de jeu, socle d'acajou verni, grands flancs
 * peints, facade eclairee sous le pupitre, cadre d'email noir et de laiton autour de l'ecran, rampe d'ampoules, pupitre
 * incline aux gros boutons cercles de chrome, tabouret de casino. Chaque machine y ajoute son theme (enseigne, colonnes,
 * tubes...). La fenetre du jeu garde les cotes de SlotRig (ecran en SZ, vitre en FZ, titre en haut).
 * <p>
 * Tout est cuit une fois dans la carrosserie figee, sur une seule feuille (Bornes.SHEET) : moins de la moitie des faces de
 * l'ancien montage de recuperation.
 */
final class BorneRig {
    private BorneRig() {
    }

    static final float X0 = SlotRig.TV_X0, X1 = SlotRig.TV_X1, HAUT = SlotRig.TV_Y1, DOS = 4.6f, AV = SlotRig.FZ, FACADE = SlotRig.TV_FRONT;
    /** Rampe d'ampoules : nombre, demi-taille, hauteur. */
    static final int AMPOULES = 11;
    static final float AMP = 0.46f, AMP_Y = (SlotRig.PY1 + SlotRig.TV_Y1) / 2;

    // =================================================================== outils
    /** Face dont la texture court le long de la piece : u de p0 vers p1 (longueur), v de p0 vers p3 (largeur). */
    static void ruban(MeshBuilder b, Mat m, float[] n, float[] p0, float[] p1, float[] p2, float[] p3) {
        float[][] uv = {{m.u(0), m.v(1)}, {m.u(1), m.v(1)}, {m.u(1), m.v(0)}, {m.u(0), m.v(0)}};
        b.poly(new float[][]{p0, p1, p2, p3}, uv, null, n);
    }

    /** Jonc de section carree (axe = 0 : x, 1 : y, 2 : z), galbe dans la longueur ; sans la face du fond (-Z). */
    static void filet(MeshBuilder b, float x0, float y0, float z0, float x1, float y1, float z1, int axe, Mat m) {
        if (axe == 0) {
            ruban(b, m, v(0, 0, 1), p(x0, y0, z1), p(x1, y0, z1), p(x1, y1, z1), p(x0, y1, z1));
            ruban(b, m, v(0, 1, 0), p(x0, y1, z1), p(x1, y1, z1), p(x1, y1, z0), p(x0, y1, z0));
            ruban(b, m, v(0, -1, 0), p(x0, y0, z0), p(x1, y0, z0), p(x1, y0, z1), p(x0, y0, z1));
        } else if (axe == 1) {
            ruban(b, m, v(0, 0, 1), p(x1, y0, z1), p(x1, y1, z1), p(x0, y1, z1), p(x0, y0, z1));
            ruban(b, m, v(1, 0, 0), p(x1, y0, z0), p(x1, y1, z0), p(x1, y1, z1), p(x1, y0, z1));
            ruban(b, m, v(-1, 0, 0), p(x0, y0, z1), p(x0, y1, z1), p(x0, y1, z0), p(x0, y0, z0));
        } else {
            ruban(b, m, v(1, 0, 0), p(x1, y0, z1), p(x1, y0, z0), p(x1, y1, z0), p(x1, y1, z1));
            ruban(b, m, v(-1, 0, 0), p(x0, y0, z0), p(x0, y0, z1), p(x0, y1, z1), p(x0, y1, z0));
            ruban(b, m, v(0, 1, 0), p(x0, y1, z0), p(x0, y1, z1), p(x1, y1, z1), p(x1, y1, z0));
        }
    }

    /** Deux flancs de bois (-X et +X) dont le fil monte avec le meuble (et ne fait pas de rayures en travers). */
    static void flancs(MeshBuilder b, Mat bois, float x0, float y0, float z0, float x1, float y1, float z1) {
        Mat m = bois.asFit();
        ruban(b, m, v(-1, 0, 0), p(x0, y0, z1), p(x0, y1, z1), p(x0, y1, z0), p(x0, y0, z0));
        ruban(b, m, v(1, 0, 0), p(x1, y0, z0), p(x1, y1, z0), p(x1, y1, z1), p(x1, y0, z1));
    }

    /** Montant de bois vertical : devant et cotes, fil dans la hauteur ; sans le dos ni les bouts. */
    static void montantBois(MeshBuilder b, Mat bois, float x0, float y0, float z0, float x1, float y1, float z1) {
        flancs(b, bois, x0, y0, z0, x1, y1, z1);
        ruban(b, bois.asFit(), v(0, 0, 1), p(x1, y0, z1), p(x1, y1, z1), p(x0, y1, z1), p(x0, y0, z1));
    }

    /** Panneau arriere (tourne vers -Z) : le meuble est ferme quand on passe derriere. */
    static void dos(MeshBuilder b, Mat m, float x0, float y0, float x1, float y1, float z) {
        b.face(m, v(0, 0, -1), p(x1, y0, z), p(x0, y0, z), p(x0, y1, z), p(x1, y1, z));
    }

    /** Demi-tube vertical tourne vers nous (de 0 a 180 degres) : la tuile fait le tour visible, repetee en hauteur. */
    static void tube(MeshBuilder b, float x, float z, float r, float y0, float y1, int cotes, int fois, Mat m) {
        for (int k = 0; k < fois; k++) {
            float ya = y0 + (y1 - y0) * k / fois, yb = y0 + (y1 - y0) * (k + 1) / fois;
            for (int i = 0; i < cotes; i++) {
                double a0 = Math.PI * i / cotes, a1 = Math.PI * (i + 1) / cotes;
                float c0 = (float) Math.cos(a0), s0 = (float) Math.sin(a0), c1 = (float) Math.cos(a1), s1 = (float) Math.sin(a1);
                float ua = 1 - (1 - c0) / 2, ub = 1 - (1 - c1) / 2;
                float[][] pts = {p(x + r * c0, ya, z + r * s0), p(x + r * c1, ya, z + r * s1), p(x + r * c1, yb, z + r * s1), p(x + r * c0, yb, z + r * s0)};
                float[][] nr = {v(c0, 0, s0), v(c1, 0, s1), v(c1, 0, s1), v(c0, 0, s0)};
                float[][] uv = {{m.u(ua), m.v(1)}, {m.u(ub), m.v(1)}, {m.u(ub), m.v(0)}, {m.u(ua), m.v(0)}};
                b.poly(pts, uv, nr, v((c0 + c1) / 2, 0, (s0 + s1) / 2));
            }
        }
    }

    // =================================================================== meuble
    /** Socle, caisse, flancs, facade sous le pupitre, joncs de laiton. lum : la facade eclairee (calque lumineux). */
    static void caisse(MeshBuilder k, MeshBuilder lum, Bornes.Pieces q) {
        caisse(k, lum, q, HAUT);
    }

    /** Idem jusqu'a la hauteur yTop (borne qui s'allonge : le reste est dans caisseHaut). */
    static void caisse(MeshBuilder k, MeshBuilder lum, Bornes.Pieces q, float yTop) {
        k.bevelBox(0.0f, 0, 4.0f, 16.0f, SOCLE, 15.3f, 0.14f, Bornes.BOIS, null, MeshBuilder.SKIP_NY | MeshBuilder.SKIP_NZ);
        filet(k, -0.04f, 0.80f, 15.0f, 16.04f, 1.06f, 15.36f, 0, Bornes.BANDE);
        filet(k, -0.06f, 0.80f, 4.0f, 16.06f, 1.06f, 15.3f, 2, Bornes.BANDE);
        coque(k, q, SOCLE, yTop, MeshBuilder.SKIP_NY | (yTop < HAUT ? MeshBuilder.SKIP_PY : 0));
        k.face(Bornes.NOIR, v(0, 0, 1), p(X0 + 0.1f, SOCLE, AV), p(X1 - 0.1f, SOCLE, AV), p(X1 - 0.1f, SlotRig.TV_Y0 + 0.4f, AV), p(X0 + 0.1f, SlotRig.TV_Y0 + 0.4f, AV));
        for (float x : new float[]{X0 - 0.05f, X1 - 0.31f}) filet(k, x, SOCLE, AV - 0.32f, x + 0.36f, SlotRig.TV_Y0 + 0.1f, AV + 0.1f, 1, Bornes.BANDE);
        lum.box6(1.35f, 1.75f, AV, 14.65f, 13.25f, AV + 0.32f, Bornes.LAITON, Bornes.LAITON, Bornes.LAITON, Bornes.LAITON, null, q.facade());
    }

    static final float SOCLE = 1.15f;

    /** Coque de y0 a y1 : les deux flancs peints (la part de leur image qui va de y0 a y1), le dessus et le dessous. */
    private static void coque(MeshBuilder k, Bornes.Pieces q, float y0, float y1, int skip) {
        Mat f = q.flanc().sub(0, (HAUT - y1) / (HAUT - SOCLE), 1, (HAUT - y0) / (HAUT - SOCLE));
        k.bevelBox(X0, y0, DOS, X1, y1, AV, 0.06f, Bornes.NOIR, new Mat[]{f, f, null, null, null, null}, skip | MeshBuilder.SKIP_PZ | MeshBuilder.SKIP_NZ);
        dos(k, Bornes.NOIR, X0, y0 <= SOCLE ? 0 : y0, X1, y1, DOS);
    }

    /** Haut de la caisse, au-dessus de y0. */
    static void caisseHaut(MeshBuilder k, Bornes.Pieces q, float y0) {
        coque(k, q, y0, HAUT, MeshBuilder.SKIP_NY);
    }

    /** Cadre de l'ecran : traverse du haut (rampe d'ampoules), du bas (haut-parleurs), deux montants, embrasure noire. */
    static void cadre(MeshBuilder k, Bornes.Pieces q) {
        cadreBas(k, q, SlotRig.PY1);
        cadreHaut(k, q, SlotRig.PY1);
        SlotRig.embrasure(k, Bornes.SOMBRE, SlotRig.WY0, SlotRig.PY1);
    }

    /** Traverse du bas et montants jusqu'a y1. */
    static void cadreBas(MeshBuilder k, Bornes.Pieces q, float y1) {
        k.bevelBox(X0, SlotRig.TV_Y0, SlotRig.FZ - 0.05f, X1, SlotRig.WY0, FACADE, 0.18f, Bornes.NOIR, new Mat[]{null, null, null, null, null, Bornes.BAS}, MeshBuilder.SKIP_NZ);
        montants(k, q, SlotRig.WY0, y1);
    }

    /** Traverse du haut et montants depuis y0 (rien si y0 est deja le haut de l'image). */
    static void cadreHaut(MeshBuilder k, Bornes.Pieces q, float y0) {
        k.bevelBox(X0, SlotRig.PY1, SlotRig.FZ - 0.05f, X1, HAUT, FACADE, 0.18f, Bornes.NOIR, new Mat[]{null, null, null, null, null, Bornes.HAUT}, MeshBuilder.SKIP_NZ);
        if (y0 < SlotRig.PY1) montants(k, q, y0, SlotRig.PY1);
    }

    private static void montants(MeshBuilder k, Bornes.Pieces q, float y0, float y1) {
        float h = SlotRig.PY1 - SlotRig.WY0;
        Mat[] f = {null, null, null, null, null, q.montant().sub(0, (SlotRig.PY1 - y1) / h, 1, (SlotRig.PY1 - y0) / h)};
        int s = MeshBuilder.SKIP_NZ | MeshBuilder.SKIP_NY | MeshBuilder.SKIP_PY;
        k.bevelBox(X0, y0, SlotRig.FZ - 0.05f, SlotRig.WX0, y1, FACADE, 0.05f, Bornes.NOIR, f, s);
        k.bevelBox(SlotRig.WX1, y0, SlotRig.FZ - 0.05f, X1, y1, FACADE, 0.05f, Bornes.NOIR, f, s);
    }

    /** Filet lumineux au bord de la vitre (quatre faces, teinte donnee par la machine : a dessiner en additif). */
    static void lisere(MeshBuilder b) {
        float x0 = SlotRig.WX0, x1 = SlotRig.WX1, y0 = SlotRig.WY0, y1 = SlotRig.PY1, e = 0.13f, z = FACADE + 0.012f;
        float[] n = v(0, 0, 1);
        Mat m = Bornes.BLANC;
        b.face(m, n, p(x0 - e, y0 - e, z), p(x1 + e, y0 - e, z), p(x1 + e, y0, z), p(x0 - e, y0, z));
        b.face(m, n, p(x0 - e, y1, z), p(x1 + e, y1, z), p(x1 + e, y1 + e, z), p(x0 - e, y1 + e, z));
        b.face(m, n, p(x0 - e, y0, z), p(x0, y0, z), p(x0, y1, z), p(x0 - e, y1, z));
        b.face(m, n, p(x1, y0, z), p(x1 + e, y0, z), p(x1 + e, y1, z), p(x1, y1, z));
    }

    /** Rampe d'ampoules de la traverse du haut : une image ronde par ampoule (dans base, et la meme dans lueur). */
    static void ampoules(MeshBuilder base, MeshBuilder lueur, float y, float z, float xa, float xb, int n) {
        for (int i = 0; i < n; i++) {
            float x = xa + (xb - xa) * i / (n - 1);
            for (MeshBuilder b : new MeshBuilder[]{base, lueur}) {
                float d = b == lueur ? z + 0.02f : z;
                b.face(Bornes.AMPOULE, v(0, 0, 1), p(x - AMP, y - AMP, d), p(x + AMP, y - AMP, d), p(x + AMP, y + AMP, d), p(x - AMP, y + AMP, d));
            }
        }
    }

    /**
     * Pupitre incline (memes cotes que SlotRig : translate(8, 15.5, 14.8), rotateX(10)) : tole noire filetee de laiton,
     * bande de danger propre, trois petits boutons, deux bagues de chrome autour des gros boutons.
     */
    static void pupitre(MeshBuilder k, float[] lancer, float rl, float[] bonus, float rb) {
        k.push().translate(SlotRig.DECK_X, SlotRig.DECK_Y, SlotRig.DECK_Z).rotateX(SlotRig.DECK_TILT);
        k.bevelBox(-7.1f, -1.75f, -0.5f, 7.1f, 1.42f, 1.62f, 0.13f, Bornes.NOIR, new Mat[]{null, null, null, Bornes.PUPITRE, null, Bornes.PUPITRE_FACE}, MeshBuilder.SKIP_NZ);
        for (int i = 0; i < 3; i++) {
            float x = -1.85f + i * 1.85f;
            k.box6(x - 0.68f, 1.42f, -0.08f, x + 0.68f, 1.66f, 1.22f, Bornes.CHROME, Bornes.CHROME, null, Bornes.PETITS[i], null, Bornes.CHROME);
        }
        for (int i = 0; i < 2; i++) {
            float[] at = i == 0 ? lancer : bonus;
            float r = i == 0 ? rl : rb;
            k.push().translate(at[0] - SlotRig.DECK_X, 1.4f, at[2] - SlotRig.DECK_Z);
            k.lathe(new float[][]{{r + 0.36f, 0}, {r + 0.33f, 0.20f}, {r + 0.14f, 0.34f}, {r + 0.02f, 0.22f}}, 16, 0, 360, Bornes.CHROME, 1, 1, 0, 0, 0, false);
            k.pop();
        }
        k.pop();
    }

    /** Gros bouton bombe (feuille de la machine) : sur le pupitre, image d'un seul tenant sur le dessus. */
    static void bouton(MeshBuilder b, float[] at, float r, Mat face) {
        b.push().translate(SlotRig.DECK_X, SlotRig.DECK_Y, SlotRig.DECK_Z).rotateX(SlotRig.DECK_TILT).translate(at[0] - SlotRig.DECK_X, 1.4f, at[2] - SlotRig.DECK_Z);
        int n = 16;
        float ri = r * 0.80f, y0 = 0.10f, y1 = 0.52f, y2 = 0.74f;
        Mat cote = face.sub(0.44f, 0.90f, 0.56f, 0.97f);
        for (int i = 0; i < n; i++) {
            double a0 = 2 * Math.PI * i / n, a1 = 2 * Math.PI * (i + 1) / n;
            float c0 = (float) Math.cos(a0), s0 = (float) Math.sin(a0), c1 = (float) Math.cos(a1), s1 = (float) Math.sin(a1);
            float[] h = v((c0 + c1) / 2, 0, (s0 + s1) / 2);
            b.poly(new float[][]{p(r * c0, y0, r * s0), p(r * c1, y0, r * s1), p(r * c1, y1, r * s1), p(r * c0, y1, r * s0)},
                    new float[][]{{cote.u(0), cote.v(1)}, {cote.u(1), cote.v(1)}, {cote.u(1), cote.v(0)}, {cote.u(0), cote.v(0)}}, new float[][]{v(c0, 0, s0), v(c1, 0, s1), v(c1, 0, s1), v(c0, 0, s0)}, h);
            b.poly(new float[][]{p(r * c0, y1, r * s0), p(r * c1, y1, r * s1), p(ri * c1, y2, ri * s1), p(ri * c0, y2, ri * s0)}, disque(face, r, c0, s0, c1, s1, ri),
                    new float[][]{v(c0 * 0.7f, 0.7f, s0 * 0.7f), v(c1 * 0.7f, 0.7f, s1 * 0.7f), v(0, 1, 0), v(0, 1, 0)}, v(h[0] * 0.5f, 0.8f, h[2] * 0.5f));
            b.poly(new float[][]{p(0, y2, 0), p(ri * c0, y2, ri * s0), p(ri * c1, y2, ri * s1)},
                    new float[][]{{face.u(0.5f), face.v(0.5f)}, uv(face, ri * c0 / r, ri * s0 / r), uv(face, ri * c1 / r, ri * s1 / r)}, null, v(0, 1, 0));
        }
        b.pop();
    }

    private static float[] uv(Mat m, float x, float z) {
        return new float[]{m.u(0.5f + x / 2), m.v(0.5f + z / 2)};
    }

    private static float[][] disque(Mat m, float r, float c0, float s0, float c1, float s1, float ri) {
        return new float[][]{uv(m, c0, s0), uv(m, c1, s1), uv(m, ri * c1 / r, ri * s1 / r), uv(m, ri * c0 / r, ri * s0 / r)};
    }

    /** Tabouret de casino en (8, 0, 24) : pied de chrome, repose-pied, assise de cuir brun cloutee de laiton. */
    static void tabouret(MeshBuilder k) {
        k.push().translate(8, 0, 24);
        k.lathe(new float[][]{{2.45f, 0}, {2.40f, 0.28f}, {0.75f, 0.70f}, {0.46f, 1.1f}}, 14, 0, 360, Bornes.CHROME, 1, 1, 0, 0, 0, false);
        k.cylinder(0.42f, 1.0f, 7.0f, 8, Bornes.CHROME, null, null);
        k.push().translate(0, 2.9f, 0);
        k.torus(1.55f, 0.15f, 12, 4, 0, 360, Bornes.CHROME);
        k.pop();
        k.cylinder(2.7f, 6.9f, 8.5f, 16, Bornes.VINYLE_COTE, Bornes.SOMBRE, Bornes.VINYLE);
        k.pop();
    }
}
