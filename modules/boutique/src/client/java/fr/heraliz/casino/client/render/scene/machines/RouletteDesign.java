package fr.heraliz.casino.client.render.scene.machines;

import fr.heraliz.casino.client.render.mesh.Mat;
import fr.heraliz.casino.client.render.mesh.Mesh;
import fr.heraliz.casino.client.render.mesh.MeshBuilder;
import fr.heraliz.casino.client.render.mesh.Occlusion;
import fr.heraliz.casino.client.render.scene.DrawList;
import fr.heraliz.casino.client.render.scene.Ease;
import fr.heraliz.casino.client.render.scene.FxSink;
import fr.heraliz.casino.client.render.scene.Hotspots;
import fr.heraliz.casino.client.render.scene.MachineDesign;
import fr.heraliz.casino.client.render.scene.Pose;
import fr.heraliz.casino.client.render.scene.Scene;
import fr.heraliz.casino.registry.Snd;
import fr.heraliz.casino.client.render.scene.Sprite;
import fr.heraliz.casino.game.roulette.Roulette;
import fr.heraliz.casino.game.roulette.RouletteLayout;

import java.util.Random;
import net.minecraft.client.resources.language.I18n;

import static fr.heraliz.casino.client.render.mesh.MeshBuilder.p;
import static fr.heraliz.casino.client.render.mesh.MeshBuilder.v;

/**
 * Table de roulette du casino clandestin (24/12, refaite) : feutre vert et tapis de mise a cases nettes, accoudoir de cuir
 * capitonne tout autour, meuble d'acajou a panneaux, repose-pieds de laiton. La roue est une vraie roue de casino : cuvette de
 * bois verni cerclee de laiton, huit losanges sur la pente, numeros peints dans leur case, separateurs de laiton, cone en
 * marqueterie et tourelle a quatre bras. Une bille d'ivoire tourne en sens inverse, ralentit, tombe et rebondit dans sa case ;
 * les piles de jetons de tous les joueurs couvrent le tapis, un marqueur de laiton et de verre montre le numero gagnant, et un
 * afficheur, sur son mat, donne les derniers numeros.
 */
public final class RouletteDesign extends MachineDesign<RouletteView> {
    // ---- atlas : peint par outils/tables/roulette.py (memes rectangles)
    public static final int[] R_LAYOUT = {0, 0, 1024, 512};
    /** Cases du cylindre : 0 a 36 puis 00, en deux rangees de 19 (53 x 64 chacune), le numero lu depuis l'exterieur. */
    public static final int[] R_NUMEROS = {0, 512, 53, 64};
    public static final int[] R_FEUTRE = {0, 640, 256, 256};
    public static final int[] R_PANNEAU = {256, 640, 128, 128};
    public static final int[] R_MARQUETERIE = {384, 640, 128, 128};
    public static final int[] R_CUIR = {512, 640, 256, 128};
    public static final int[] R_TUBE = {768, 640, 128, 128};
    public static final int[] R_LAITON = {896, 640, 128, 128};
    public static final int[] R_CUVE = {256, 768, 128, 128};
    public static final int[] R_PISTE = {384, 768, 128, 128};
    public static final int[] R_SIGN = {512, 768, 256, 64};
    public static final int[] R_ECRAN = {768, 768, 128, 256};
    public static final int[] R_WHITE = {512, 832, 64, 64};
    public static final int[] R_DARK = {576, 832, 64, 64};
    public static final int[] R_BALL = {640, 832, 64, 64};
    public static final int[] R_BULB = {704, 832, 64, 64};
    public static final int[] R_WOOD = {0, 896, 256, 128};
    public static final int[] R_PLINTHE = {256, 896, 128, 128};
    public static final int[] R_EMAIL = {384, 896, 64, 64};
    public static final int[] R_ACIER = {448, 896, 64, 64};
    /** Chiffres du tapis poses par le jeu (0 et 00, transparents autour), trait de separation. */
    public static final int[] R_ZERO = {512, 896, 64, 64}, R_ZERO2 = {576, 896, 64, 64}, R_TRAIT = {512, 960, 128, 16};
    public static final int[] R_VERRE = {640, 896, 64, 64};

    private static final Mat LAYOUT = Mats.fit(R_LAYOUT), FEUTRE = Mats.tri(R_FEUTRE, 14), PANNEAU = Mats.fit(R_PANNEAU), CONE = Mats.tri(R_MARQUETERIE, 8);
    private static final Mat CUIR = Mats.tri(R_CUIR, 6), TUBE = Mats.tri(R_TUBE, 6), LAITON = Mats.tri(R_LAITON, 6), CUVE = Mats.tri(R_CUVE, 8);
    private static final Mat PISTE = Mats.tri(R_PISTE, 8), SIGN = Mats.fit(R_SIGN), ECRAN = Mats.fit(R_ECRAN), WHITE = Mats.fit(R_WHITE), DARK = Mats.tri(R_DARK, 4);
    private static final Mat BALL = Mats.fit(R_BALL), BULB = Mats.fit(R_BULB), WOOD = Mats.tri(R_WOOD, 20), PLINTHE = Mats.tri(R_PLINTHE, 12);
    private static final Mat EMAIL = Mats.tri(R_EMAIL, 4), VERRE = Mats.tri(R_VERRE, 4);

    /** Plateau : assez large pour que le bourrelet fasse tout le tour sans toucher le pneu de la roue. */
    static final float TOP = 12f, X0 = -30.2f, X1 = 30.2f, Z0 = -13.3f, Z1 = 13.9f;
    static final float WX = -14.2f, WZ = 0.2f;
    static final float R_BOWL = 11.4f, R_TRACK = 10f, R_RING_OUT = 8.6f, R_RING_IN = 7.2f, R_POCK = 6.6f, R_CONE = 6f;
    static final float Y_TRACK = 2.6f, Y_RING = 1.5f, Y_POCK = 1.2f;
    /** Tapis : origine (coin cote croupier, a gauche) et echelle (unites de RouletteLayout -> px). */
    static final float LX = 1.5f, LZ = -11f, MAT_S = 1.1f;
    static final int GOLD_RGB = 0xFFD36A, PHOSPHOR = 0x8CFF7A, AMBER = 0xFFB040;
    /** Afficheur des derniers numeros (mat au coin gauche) et sa lampe, tournee vers la roue. */
    static final float BOX_X = -28.8f, BOX_Z = -10.6f;
    static final float[] LAMP = {BOX_X, TOP + 23.9f, BOX_Z + 1.5f};
    private static final float LAMPE_X = 0.55f, LAMPE_Z = 0.83f, LAMPE_PENCHE = 34;
    /** Plaque gravee vissee sur l'afficheur (px). */
    public static final float SIGN_W = 3.6f, SIGN_H = 1.6f;

    private Mesh body = Mesh.EMPTY, turret = Mesh.EMPTY, ball = Mesh.EMPTY, dolly = Mesh.EMPTY, signGlow = Mesh.EMPTY, bulb = Mesh.EMPTY;
    /** Cylindre a 37 et a 38 cases, chiffres du tapis (un zero, ou zero et double zero). */
    private Mesh head37 = Mesh.EMPTY, head38 = Mesh.EMPTY, zero1 = Mesh.EMPTY, zero2 = Mesh.EMPTY;
    private Mesh highlight = Mesh.EMPTY;
    private ChipStacks chips;

    public RouletteDesign() {
        super("roulette", 0xFF4D5E, GOLD_RGB);
        labelY = 32;
        itemScale = 0.2f;
    }

    @Override
    protected void build() {
        MeshBuilder b = new MeshBuilder();
        float[] up = v(0, 1, 0);
        // ---- plateau : chant d'acajou sous l'accoudoir et jonc de laiton, tout autour
        float[][] tour = Salon.boucle(X0 + 0.1f, Z0 + 0.1f, X1 - 0.1f, Z1 - 0.1f, 3.4f, detail < 1 ? 3 : 6);
        float perim = Salon.longueurs(tour)[tour.length - 1], pas = perim / Math.round(perim / 20f);
        float[][] chant = Salon.decoupe(tour, pas);
        Salon.moulure(b, chant, new float[][]{{-0.4f, TOP - 3.1f}, {0.66f, TOP - 2.9f}, {0.84f, TOP - 2.5f}, {0.84f, TOP - 0.1f}}, WOOD, pas, 0.92f, 0.55f, 1, false);
        Salon.moulure(b, chant, new float[][]{{0.82f, TOP - 2.42f}, {1.04f, TOP - 2.2f}, {0.82f, TOP - 1.98f}}, LAITON, pas, 0.2f, 0.8f, 1, true);
        b.box6(X0 + 0.5f, TOP - 3.1f, Z0 + 0.5f, X1 - 0.5f, TOP - 3, Z1 - 0.5f, null, null, DARK, null, null, null);
        // ---- meuble : socle d'acier peint, panneaux moulures (six devant, six derriere, deux de chaque cote), corniche
        Salon.meuble(b, -24, -7.2f, 24, 7.8f, TOP - 3, 6, 2, PANNEAU, PLINTHE, WOOD);
        Salon.reposePieds(b, -23.2f, 23.2f, 7.8f, 3.8f, 4, seg(8), TUBE);
        // ---- accoudoir de cuir capitonne
        Salon.accoudoirBoucle(b, tour, TOP + 0.58f, 1.18f, 0.74f, 27, seg(12), CUIR);
        // ---- la roue : cuvette de bois tourne, cerclee de laiton
        b.push().translate(0, TOP, 0);
        int sg = seg(80);
        Salon.tournee(b, WX, WZ, new float[][]{{12.35f, 0}, {12.5f, 0.4f}, {12.15f, 0.95f}, {11.95f, 1.5f}, {12.1f, 2.9f}}, sg, CUVE, 12, 1, 0, true);
        Salon.tournee(b, WX, WZ, new float[][]{{12.1f, 2.9f}, {12.32f, 3.2f}, {12.1f, 3.6f}, {11.6f, 3.78f}}, sg, LAITON, 8, 0.1f, 0.9f, true);
        Salon.tournee(b, WX, WZ, new float[][]{{11.6f, 3.78f}, {11.0f, 3.62f}, {10.5f, 3.05f}}, sg, CUVE, 12, 0, 0.5f, true);
        Salon.tournee(b, WX, WZ, new float[][]{{10.5f, 3.05f}, {R_TRACK + 0.2f, Y_TRACK + 0.04f}, {R_TRACK - 0.35f, Y_TRACK - 0.05f}}, sg, PISTE, 12, 0.1f, 0.7f, true);
        Salon.tournee(b, WX, WZ, new float[][]{{R_TRACK - 0.35f, Y_TRACK - 0.05f}, {R_TRACK - 0.5f, Y_TRACK + 0.02f}, {R_TRACK - 0.62f, Y_TRACK - 0.12f}}, sg, LAITON, 8, 0.3f, 0.7f, true);
        Salon.tournee(b, WX, WZ, new float[][]{{R_TRACK - 0.62f, Y_TRACK - 0.12f}, {R_RING_OUT + 0.12f, Y_RING + 0.02f}}, sg, CUVE, 12, 0.3f, 1, true);
        b.pop();
        // huit losanges de laiton sur la pente : un dans le sens de la descente, un en travers
        for (int k = 0; k < 8; k++) {
            boolean long0 = k % 2 == 0;
            float a = long0 ? 0.42f : 0.17f, t = long0 ? 0.17f : 0.5f;
            b.push().translate(WX, TOP, WZ).rotateY(k * 45 + 22.5f).translate(0, 2.02f, 9.06f).rotateX(-55);
            float[] o = p(0, 0.17f, 0), e = p(t, 0, 0), h = p(0, 0, a), w = p(-t, 0, 0), l = p(0, 0, -a), c = p(0, -1, 0);
            b.flatOut(LAITON, c, o, e, h);
            b.flatOut(LAITON, c, o, h, w);
            b.flatOut(LAITON, c, o, w, l);
            b.flatOut(LAITON, c, o, l, e);
            b.pop();
        }
        // ---- afficheur des derniers numeros : mat de laiton, cadre d'acajou, verre noir, plaque gravee, lampe d'atelier
        b.push().translate(BOX_X, TOP, BOX_Z);
        b.cylinder(0.95f, 0, 0.35f, seg(12), LAITON, null, LAITON);
        b.pop();
        Salon.tube(b, new float[][]{p(BOX_X, TOP + 0.3f, BOX_Z - 0.2f), p(BOX_X, TOP + 9.3f, BOX_Z - 0.2f)}, 0.3f, 8, TUBE, false);
        b.push().translate(BOX_X, TOP, BOX_Z);
        b.bevelBox(-2.05f, 9.0f, -0.5f, 2.05f, 20.4f, 0.5f, 0.2f, WOOD, new Mat[]{null, null, null, null, null, DARK}, 0);
        b.face(ECRAN, v(0, 0, 1), p(-1.7f, 9.35f, 0.53f), p(1.7f, 9.35f, 0.53f), p(1.7f, 20.05f, 0.53f), p(-1.7f, 20.05f, 0.53f));
        for (int k = -1; k <= 1; k += 2) b.box6(k * 1.76f - 0.07f, 9.28f, 0.5f, k * 1.76f + 0.07f, 20.12f, 0.6f, LAITON, LAITON, null, null, null, LAITON);
        for (float y : new float[]{9.21f, 20.05f}) b.box6(-1.83f, y, 0.5f, 1.83f, y + 0.14f, 0.6f, null, null, LAITON, LAITON, null, LAITON);
        b.bevelBox(-2.0f, 20.35f, -0.35f, 2.0f, 22.15f, 0.62f, 0.08f, LAITON, new Mat[]{null, null, null, null, null, SIGN}, 0);
        b.pop();
        float[] tete = p(LAMP[0] - LAMPE_X * 0.55f, LAMP[1] + 1.15f, LAMP[2] - LAMPE_Z * 0.55f);
        Salon.tube(b, new float[][]{p(BOX_X, TOP + 22.1f, BOX_Z), p(BOX_X - 0.1f, TOP + 23.7f, BOX_Z - 0.35f), p(BOX_X - 0.25f, TOP + 24.8f, BOX_Z + 0.1f), tete}, 0.16f, 6, TUBE, false);
        Salon.reflecteur(b, LAMP, LAMPE_X, LAMPE_Z, LAMPE_PENCHE, seg(16), EMAIL);
        Occlusion.bake(b, 0.5f, 3f, 0.38f, 0f);
        // ---- feutre : pose apres l'ombrage, avec ses propres ombres (contre l'accoudoir et au pied de la roue)
        int f0 = b.mark();
        Salon.dessus(b, X0 + 0.9f, Z0 + 0.9f, X1 - 0.9f, Z1 - 0.9f, TOP, 14, FEUTRE);
        // (ombre de l'accoudoir : quatre bandes en onglet, sombres sous le cuir, fondues dans le feutre)
        float[][] bande = {{X0 + 0.7f, Z0 + 0.7f}, {X1 - 0.7f, Z0 + 0.7f}, {X1 - 0.7f, Z1 - 0.7f}, {X0 + 0.7f, Z1 - 0.7f}};
        for (int k = 0; k < 4; k++) {
            float[] a = bande[k], c = bande[(k + 1) % 4];
            float dx = Math.signum(c[0] - a[0]), dz = Math.signum(c[1] - a[1]), w = 2.75f, lg = Math.abs(c[0] - a[0]) + Math.abs(c[1] - a[1]);
            int n = (int) Math.ceil(lg / 12);
            for (int q = 0; q < n; q++) {
                float o0 = lg * q / n, o1 = lg * (q + 1) / n, i0 = w + (lg - 2 * w) * q / n, i1 = w + (lg - 2 * w) * (q + 1) / n;
                b.face(FEUTRE, up, p(a[0] + dx * o0, TOP + 0.008f, a[1] + dz * o0), p(a[0] + dx * i0 - dz * w, TOP + 0.008f, a[1] + dz * i0 + dx * w),
                        p(a[0] + dx * i1 - dz * w, TOP + 0.008f, a[1] + dz * i1 + dx * w), p(a[0] + dx * o1, TOP + 0.008f, a[1] + dz * o1));
            }
        }
        Salon.tournee(b, WX, WZ, new float[][]{{14.1f, TOP + 0.016f}, {13.1f, TOP + 0.016f}, {12.2f, TOP + 0.016f}}, seg(40), FEUTRE, 8, 0.2f, 0.45f, false);
        b.shade(f0, (x, y, z, nx, ny, nz, c) -> {
            float k = 1;
            if (y > TOP + 0.004f) {
                float bord = Math.min(Math.min(x - X0, X1 - x), Math.min(z - Z0, Z1 - z));
                k = 0.45f + 0.55f * Math.min(1, Math.max(0, (bord - 1.1f) / 2.3f));
                float r = (float) Math.hypot(x - WX, z - WZ);
                if (y > TOP + 0.010f) k *= r < 12.6f ? 0.36f : r < 13.6f ? 0.76f : 1;
            }
            c[0] = c[1] = c[2] = k;
        });
        // tapis de mise, en carreaux : l'ombre de l'accoudoir tombe dessus aussi
        int t0 = b.mark();
        float mw = RouletteLayout.W * MAT_S, md = RouletteLayout.D * MAT_S;
        for (int i = 0; i < 6; i++) {
            for (int j = 0; j < 6; j++) {
                float a0 = i / 6f, a1 = (i + 1) / 6f, c0 = j / 6f, c1 = (j + 1) / 6f;
                b.poly(new float[][]{p(LX + mw * a0, TOP + 0.02f, LZ + md * c1), p(LX + mw * a1, TOP + 0.02f, LZ + md * c1), p(LX + mw * a1, TOP + 0.02f, LZ + md * c0), p(LX + mw * a0, TOP + 0.02f, LZ + md * c0)},
                        new float[][]{{LAYOUT.u(a0), LAYOUT.v(c1)}, {LAYOUT.u(a1), LAYOUT.v(c1)}, {LAYOUT.u(a1), LAYOUT.v(c0)}, {LAYOUT.u(a0), LAYOUT.v(c0)}}, null, up);
            }
        }
        b.shade(t0, (x, y, z, nx, ny, nz, c) -> {
            float bord = Math.min(X1 - x, Math.min(z - Z0, Z1 - z));
            c[0] = c[1] = c[2] = 0.80f + 0.20f * Math.min(1, Math.max(0, (bord - 1.2f) / 2.4f));
        });
        body = b.build();

        MeshBuilder sgn = new MeshBuilder();
        sgn.push().translate(BOX_X, TOP + 21.25f, BOX_Z + 0.64f);
        sgn.decalZ(SIGN, 0, 0, 0, SIGN_W, SIGN_H);
        sgn.pop();
        signGlow = sgn.build();
        MeshBuilder bu = new MeshBuilder();
        Salon.lampeAllumee(bu, LAMP, LAMPE_X, LAMPE_Z, LAMPE_PENCHE, seg(12), BULB);
        bulb = bu.build();

        head37 = head(37);
        head38 = head(38);
        zero1 = zeros(1);
        zero2 = zeros(2);
        // cone en marqueterie, tourelle de laiton et ses quatre bras a boule (tournent avec le cylindre)
        MeshBuilder t = new MeshBuilder();
        Salon.tournee(t, 0, 0, new float[][]{{R_CONE + 0.62f, Y_POCK + 0.02f}, {R_CONE, Y_POCK + 0.12f}, {5.2f, 1.72f}, {3.4f, 2.42f}, {1.7f, 2.82f}}, seg(48), CONE, 16, 0, 1, true);
        Salon.tournee(t, 0, 0, new float[][]{{1.95f, 2.74f}, {1.95f, 2.98f}, {1.2f, 3.2f}, {0.6f, 3.55f}, {0.5f, 4.0f}, {0.78f, 4.22f}, {0.78f, 4.5f}, {0.42f, 4.78f}, {0.5f, 5.05f},
                {0.3f, 5.36f}, {0, 5.44f}}, seg(16), TUBE, 2, 0.1f, 0.9f, true);
        for (int k = 0; k < 4; k++) {
            t.push().translate(0, 4.36f, 0).rotateY(k * 90 + 20);
            Salon.tube(t, new float[][]{p(0, 0, 0.5f), p(0, 0.10f, 1.5f), p(0, 0, 2.55f)}, 0.17f, 6, TUBE, false);
            t.translate(0, 0, 2.72f);
            t.sphere(0.34f, seg(10), seg(6), TUBE);
            t.pop();
        }
        turret = t.build();

        MeshBuilder bl = new MeshBuilder();
        bl.sphere(0.42f, seg(12), seg(8), BALL);
        ball = bl.build();
        // marqueur du numero gagnant : pion de laiton a tete de verre
        MeshBuilder dl = new MeshBuilder();
        Salon.tournee(dl, 0, 0, new float[][]{{0.58f, 0}, {0.58f, 0.14f}, {0.42f, 0.3f}, {0.17f, 0.52f}, {0.15f, 1.05f}, {0.3f, 1.2f}}, seg(14), TUBE, 2, 0.1f, 0.9f, true);
        Salon.tournee(dl, 0, 0, new float[][]{{0.3f, 1.2f}, {0.4f, 1.48f}, {0.3f, 1.76f}, {0, 1.88f}}, seg(14), VERRE, 2, 1, 0, true);
        dolly = dl.build();
        MeshBuilder hl = new MeshBuilder();
        hl.face(WHITE, v(0, 1, 0), p(-0.5f, 0, 0.5f), p(0.5f, 0, 0.5f), p(0.5f, 0, -0.5f), p(-0.5f, 0, -0.5f));
        highlight = hl.build();
        chips = new ChipStacks(0.62f, 0.2f, seg(16));
    }

    /** Case du numero n (37 = 00) dans l'atlas. */
    private static Mat numero(int n) {
        int k = n == Roulette.DOUBLE_ZERO ? 37 : n;
        return Mat.fit(R_NUMEROS[0] + (k % 19) * R_NUMEROS[2], R_NUMEROS[1] + (k / 19) * R_NUMEROS[3], R_NUMEROS[2], R_NUMEROS[3]);
    }

    /** Chiffres du zero (et du double zero) poses sur la case verte du tapis. */
    private static Mesh zeros(int zeros) {
        MeshBuilder b = new MeshBuilder();
        for (int z : zeros == 1 ? new int[]{0} : new int[]{0, Roulette.DOUBLE_ZERO}) {
            float[] r = RouletteLayout.rect(z, zeros);
            if (r == null) continue;
            float cx = LX + ((r[0] + r[2]) / 2 + 0.05f) * MAT_S, cz = LZ + (r[1] + r[3]) / 2 * MAT_S, h = 1.15f;
            Mat m = Mats.fit(z == 0 ? R_ZERO : R_ZERO2);
            b.face(m, v(0, 1, 0), p(cx - h, TOP + 0.03f, cz + h), p(cx + h, TOP + 0.03f, cz + h), p(cx + h, TOP + 0.03f, cz - h), p(cx - h, TOP + 0.03f, cz - h));
        }
        if (zeros == 2) {
            float x0 = LX + 0.3f * MAT_S, x1 = LX + (RouletteLayout.ZERO_W - 0.2f) * MAT_S, z = LZ + 1.5f * RouletteLayout.ROW_H * MAT_S;
            b.face(Mats.fit(R_TRAIT), v(0, 1, 0), p(x0, TOP + 0.03f, z + 0.09f), p(x1, TOP + 0.03f, z + 0.09f), p(x1, TOP + 0.03f, z - 0.09f), p(x0, TOP + 0.03f, z - 0.09f));
        }
        return b.build();
    }

    /**
     * Cylindre de n cases : couronne des numeros (peints dans leur case), fonds de case, separateurs et anneaux de laiton.
     * Case i centree a l'angle i * 360 / n (convention : x = r sin a, z = r cos a).
     */
    private Mesh head(int n) {
        MeshBuilder b = new MeshBuilder();
        int[] wheel = Roulette.wheel(n == 37 ? 1 : 2);
        float step = 360f / n;
        float[] up = v(0, 1, 0);
        for (int i = 0; i < n; i++) {
            Mat m = numero(wheel[i]), fond = m.sub(0.02f, 0.1f, 0.10f, 0.9f);
            double a0 = Math.toRadians(i * step - step / 2), a1 = Math.toRadians(i * step + step / 2);
            // couronne des numeros (legerement inclinee) : haut du chiffre vers le moyeu
            b.poly(new float[][]{pc(R_RING_IN, a0, Y_RING + 0.08f), pc(R_RING_IN, a1, Y_RING + 0.08f), pc(R_RING_OUT, a1, Y_RING), pc(R_RING_OUT, a0, Y_RING)},
                    new float[][]{{m.u(0), m.v(0)}, {m.u(1), m.v(0)}, {m.u(1), m.v(1)}, {m.u(0), m.v(1)}}, null, up);
            // fond de case, plus sombre au pied du cone
            b.polyColored(new float[][]{pc(R_CONE, a0, Y_POCK), pc(R_CONE, a1, Y_POCK), pc(R_RING_IN, a1, Y_POCK), pc(R_RING_IN, a0, Y_POCK)},
                    new float[][]{{fond.u(0), fond.v(0)}, {fond.u(1), fond.v(0)}, {fond.u(1), fond.v(1)}, {fond.u(0), fond.v(1)}}, null, up,
                    new float[][]{{0.5f, 0.5f, 0.5f}, {0.5f, 0.5f, 0.5f}, {0.95f, 0.95f, 0.95f}, {0.95f, 0.95f, 0.95f}});
            // separateur entre deux cases
            b.push().rotateY((float) Math.toDegrees(a0));
            b.box6(-0.05f, Y_POCK, R_CONE + 0.1f, 0.05f, Y_POCK + 0.36f, R_RING_IN, LAITON, LAITON, null, LAITON, null, null);
            b.pop();
        }
        Salon.tournee(b, 0, 0, new float[][]{{R_RING_IN + 0.09f, Y_RING + 0.08f}, {R_RING_IN, Y_RING + 0.24f}, {R_RING_IN - 0.09f, Y_RING + 0.08f}, {R_RING_IN - 0.02f, Y_POCK}}, seg(n), LAITON, 6, 0.3f, 0.7f, true);
        Salon.tournee(b, 0, 0, new float[][]{{R_RING_OUT + 0.14f, Y_RING - 0.02f}, {R_RING_OUT + 0.02f, Y_RING + 0.12f}, {R_RING_OUT - 0.08f, Y_RING}}, seg(n), LAITON, 6, 0.3f, 0.7f, true);
        return b.build();
    }

    private static float[] pc(float r, double a, float y) {
        return p(r * (float) Math.sin(a), y, r * (float) Math.cos(a));
    }

    // =================================================================== cinematique
    /** Angle du cylindre (degres, rotation autour de Y). */
    static float wheelAngle(RouletteView v) {
        if (v.phase == RoundView.RUNNING || v.phase == RoundView.RESULT) {
            return Roulette.wheelAngle(v.spinTime, v.spinTicks, v.wheelStart);
        }
        return v.restAngle + v.sinceRest * 0.6f;
    }

    /** Bille : angle (repere de la table), rayon, hauteur ; false si pas de bille visible. */
    static boolean ballPos(RouletteView v, float[] out) {
        int n = v.zeros == 1 ? 37 : 38;
        float step = 360f / n;
        float w = wheelAngle(v);
        int number = v.phase == RoundView.RUNNING || v.phase == RoundView.RESULT ? v.number : (v.history.length > 0 ? v.history[0] : -1);
        if (number < 0) return false;
        int idx = indexOf(Roulette.wheel(v.zeros), number);
        if (idx < 0) return false;
        float pocket = idx * step;
        if (v.phase != RoundView.RUNNING) {
            out[0] = w + pocket;
            out[1] = (R_POCK + R_RING_IN) / 2 - 0.1f;
            out[2] = Y_POCK + 0.34f;
            return true;
        }
        float T = v.spinTicks;
        float u = Math.min(1f, v.spinTime / T);
        float rel0 = v.ballStart - v.wheelStart;
        float d = (((rel0 - pocket) % 360f) + 360f) % 360f;
        float relStart = pocket + 4 * 360f + d;
        float e = 1 - (float) Math.pow(1 - u, 2.4);
        float rel = relStart + (pocket - relStart) * e;
        out[0] = w + rel;
        // chute depuis la piste vers la case, avec deux rebonds
        float drop = Ease.range(u, 0.6f, 0.8f);
        float r = Ease.lerp(R_TRACK - 0.1f, (R_POCK + R_RING_IN) / 2 - 0.1f, Ease.inQuad(drop));
        float hop = 0.9f * Ease.bell(u, 0.8f, 0.86f) + 0.4f * Ease.bell(u, 0.86f, 0.9f);
        out[1] = r + (u > 0.8f ? 0.5f * Ease.bell(u, 0.8f, 0.9f) : 0);
        out[2] = Ease.lerp(Y_TRACK + 0.34f, Y_POCK + 0.34f, Ease.inQuad(drop)) + hop;
        return true;
    }

    static int indexOf(int[] a, int v) {
        for (int i = 0; i < a.length; i++) if (a[i] == v) return i;
        return -1;
    }

    // =================================================================== rendu
    @Override
    protected void body(Pose p, DrawList out) {
        out.solid(p, body, 0);
    }

    @Override
    protected void animate(Scene s, RouletteView v, Pose p, DrawList out) {
        // lampe : elle vacille de temps en temps ; la plaque gravee luit faiblement dessous
        float lampK = s.item ? 1 : Ease.hash((int) (s.time / 3) + (int) (s.seed * 100)) > 0.95f ? 0.35f : 0.92f + 0.08f * (float) Math.sin(s.time * 1.1f);
        out.solid(p, bulb, lampK);
        out.solid(p, signGlow, 0.3f * lampK);
        if (!s.item) out.billboard(p, Sprite.HALO, LAMP[0], LAMP[1], LAMP[2], 3f, 0, 0xFFC880, 0.3f * lampK);
        int n = v.zeros == 1 ? 37 : 38;
        float w = wheelAngle(v);
        // ---- cylindre : numeros, separateurs, cone et tourelle tournent ensemble
        p.push().translate(WX, TOP, WZ).rotY(w);
        out.solid(p, n == 37 ? head37 : head38, 0);
        out.solid(p, turret, 0);
        p.pop();
        // ---- bille
        float[] bp = new float[3];
        if (!s.item && ballPos(v, bp)) {
            double a = Math.toRadians(bp[0]);
            p.push().translate(WX + bp[1] * (float) Math.sin(a), TOP + bp[2], WZ + bp[1] * (float) Math.cos(a));
            out.solid(p, ball, 0);
            p.pop();
        }
        if (s.item) return;
        // ---- chiffres des zeros (0, ou 0 et 00 selon la config)
        out.translucent(p, v.zeros == 1 ? zero1 : zero2, 0xFFFFFF, 1);
        // ---- jetons sur le tapis
        boolean result = v.phase == RoundView.RESULT && v.number >= 0;
        for (int spot = 0; spot < Roulette.SPOTS; spot++) {
            long total = v.totals[spot];
            if (total <= 0) continue;
            float[] r = RouletteLayout.rect(spot, v.zeros);
            if (r == null) continue;
            float cx = LX + (r[0] + r[2]) / 2 * MAT_S, cz = LZ + (r[1] + r[3]) / 2 * MAT_S;
            boolean win = result && Roulette.wins(spot, v.number);
            if (result && !win) {
                // mises perdantes ramassees vers la roue
                float k = Ease.inOutSine(Ease.range(v.sincePhase, 20, 44));
                if (k >= 1) continue;
                cx = Ease.lerp(cx, WX + 3, k);
                cz = Ease.lerp(cz, WZ - 6, k);
            }
            chips.amount(p, out, total, cx, TOP + 0.04f, cz, 1.3f, 2);
            if (v.mine[spot] > 0) {
                p.push().translate(cx, TOP + 0.05f, cz).scale(1.5f, 1, 1.5f);
                out.additive(p, highlight, GOLD_RGB, 0.35f + 0.2f * s.pulse(0.2f));
                p.pop();
            }
            if (win) {
                long gain = total * (Roulette.returnMultiplier(spot) - 1);
                float k = Ease.outCubic(Ease.range(v.sincePhase, 30, 50));
                if (k > 0) chips.amount(p, out, gain, Ease.lerp(WX + 3, cx + 1.2f, k), TOP + 0.04f + 2 * Ease.bell(k, 0, 1), Ease.lerp(WZ - 6, cz, k), 1.3f, 2);
            }
        }
        // ---- numero gagnant : un pion de laiton pose sur la case, qui s'eclaire
        if (result) {
            float[] r = RouletteLayout.rect(v.number, v.zeros);
            if (r != null) {
                float cx = LX + (r[0] + r[2]) / 2 * MAT_S, cz = LZ + (r[1] + r[3]) / 2 * MAT_S;
                float drop = Ease.outBounce(Ease.range(v.sincePhase, 6, 22));
                p.push().translate(cx, TOP + 0.05f + 4 * (1 - drop), cz);
                out.solid(p, dolly, 0);
                p.pop();
                p.push().translate(cx, TOP + 0.04f, cz).scale((r[2] - r[0]) * MAT_S, 1, (r[3] - r[1]) * MAT_S);
                out.additive(p, highlight, 0xFFE8B0, 0.4f + 0.22f * (float) Math.sin(s.time * 0.5f));
                p.pop();
            }
            out.billboard(p, Sprite.FLARE, WX, TOP + 3, WZ, 7f * (1 - Ease.range(v.sincePhase, 60, 110)), s.time * 2, Roulette.color(v.number) == 0x1B1B1F ? 0xFFF0D0 : Roulette.color(v.number), 0.3f);
        }
        // ---- afficheur (compte a rebours, annonces, derniers numeros)
        float bx = BOX_X, bz = BOX_Z + 0.65f;
        String head1;
        int c1 = AMBER;
        if (v.phase == RoundView.BETTING) {
            head1 = (int) Math.ceil(v.countdown) + " s";
            c1 = v.countdown < 5 ? 0xFF5A4A : AMBER;
        } else if (v.phase == RoundView.RUNNING) {
            head1 = I18n.get(v.spinTime > v.spinTicks * 0.55f ? "heralizcasino.roulette.rien_ne" : "heralizcasino.roulette.faites");
        } else if (result) {
            head1 = Roulette.label(v.number);
            c1 = v.number == 0 || v.number == Roulette.DOUBLE_ZERO ? PHOSPHOR : Roulette.isRed(v.number) ? 0xFF5A4A : 0xE8E0CC;
        } else {
            head1 = I18n.get("heralizcasino.roulette.misez");
        }
        String head2 = v.phase == RoundView.RUNNING ? I18n.get(v.spinTime > v.spinTicks * 0.55f ? "heralizcasino.roulette.va_plus" : "heralizcasino.roulette.vos_jeux") : null;
        out.text(p, head1, bx, TOP + 19.1f, bz, fit(head1, result ? 1.6f : 0.9f, 3.2f, true), c1, 1f, DrawList.T_CENTER | DrawList.T_BOLD);
        if (head2 != null) out.text(p, head2, bx, TOP + 18f, bz, fit(head2, 0.9f, 3.2f, true), c1, 1f, DrawList.T_CENTER | DrawList.T_BOLD);
        for (int i = 0; i < Math.min(8, v.history.length); i++) {
            int num = v.history[i];
            int col = num == 0 || num == Roulette.DOUBLE_ZERO ? PHOSPHOR : Roulette.isRed(num) ? 0xFF5A4A : 0xD8D0BC;
            float x = Roulette.isRed(num) ? bx - 0.7f : (num == 0 || num == Roulette.DOUBLE_ZERO ? bx : bx + 0.7f);
            out.text(p, Roulette.label(num), x, TOP + 16.4f - i * 0.95f, bz, i == 0 ? 0.8f : 0.62f, col, i == 0 ? 1f : 0.8f, DrawList.T_CENTER | (i == 0 ? DrawList.T_BOLD : 0));
        }
    }

    // =================================================================== camera et zones cliquables
    @Override
    public void camera(RouletteView v, Scene s, int mode, Shot out) {
        if (mode == CAM_MENU) {
            // vue plongeante sur le tapis de mise (la roue reste visible a gauche)
            float cx = LX + RouletteLayout.W * MAT_S / 2 - 2, cz = LZ + RouletteLayout.EVEN_V1 * MAT_S / 2;
            out.set(cx, TOP + 36, cz + 27, cx, TOP, cz + 1.5f, 46);
        } else {
            // gros plan sur le cylindre pendant le lancer
            out.set(WX, TOP + 26, WZ + 19, WX, TOP + 0.5f, WZ, 44);
        }
    }

    @Override
    public void hotspots(RouletteView v, Scene s, Hotspots out) {
        for (int spot = 0; spot < Roulette.SPOTS; spot++) {
            float[] r = RouletteLayout.rect(spot, v.zeros);
            if (r == null) continue;
            out.flat(spot, LX + r[0] * MAT_S, LZ + r[1] * MAT_S, LX + r[2] * MAT_S, LZ + r[3] * MAT_S, TOP + 0.06f);
        }
    }
    // =================================================================== sons et particules
    private float lastRel = Float.NaN;

    @Override
    public void tickFx(Scene s, RouletteView v, FxSink fx, Random r) {
        if (v.phase == RoundView.BETTING && v.countdown <= 5 && v.countdown > 0 && Math.abs(v.countdown - Math.round(v.countdown)) < 0.026f) {
            fx.sound(Snd.COUNTDOWN, X0 + 1.2f, TOP + 19, Z0 + 2, 0.5f, 1.2f);
        }
        if (v.phase == RoundView.RUNNING) {
            float u = v.spinTime / v.spinTicks;
            if (v.spinTime < 1) fx.sound(Snd.WHOOSH, WX, TOP + 2, WZ, 0.6f, 1.4f);
            if (u < 0.6f && ((int) v.spinTime) % 3 == 0) fx.sound(Snd.BALL_ROLL, WX, TOP + 2, WZ, 0.35f * (1 - u), 1.6f - u);
            if (u >= 0.6f && u < 0.95f && r.nextInt(3) == 0) fx.sound(Snd.BALL_CLACK, WX, TOP + 1, WZ, 0.5f, 1.3f + r.nextFloat() * 0.4f);
            if (Math.abs(v.spinTime - v.spinTicks * 0.3f) < 0.5f) fx.sound(Snd.BELL, X0 + 1, TOP + 18, Z0 + 2, 0.4f, 1.5f);
        }
        if (v.phase == RoundView.RESULT && v.sincePhase < 1 && v.number >= 0) {
            fx.sound(Snd.BALL_CLACK, WX, TOP + 1, WZ, 1f, 0.8f);
            boolean anyWin = false;
            for (int spot = 0; spot < Roulette.SPOTS; spot++) if (v.mine[spot] > 0 && Roulette.wins(spot, v.number)) anyWin = true;
            boolean anyBet = false;
            for (int spot = 0; spot < Roulette.SPOTS; spot++) if (v.mine[spot] > 0) anyBet = true;
            if (anyBet) fx.sound(anyWin ? Snd.WIN_SMALL : Snd.LOSE, WX, TOP + 2, WZ, 1f, 1f);
        }
        if (v.phase == RoundView.RESULT && Math.abs(v.sincePhase - 22) < 0.5f) fx.sound(Snd.CHIP, LX + 12, TOP, LZ + 8, 0.8f, 1f);
        if (v.phase == RoundView.RESULT && v.sincePhase > 30 && v.sincePhase < 31) fx.sound(Snd.COINS, LX + 12, TOP, LZ + 8, 0.6f, 1.1f);
    }

    // =================================================================== vues
    @Override
    public RouletteView newView() {
        RouletteView v = new RouletteView();
        v.history = new int[]{17, 0, 32, 5, 26, 11, 37, 20};
        return v;
    }

    @Override
    public RouletteView demoView(float t) {
        RouletteView v = newView();
        v.totals[17] = 50;
        v.totals[Roulette.RED_BET] = 1200;
        v.totals[Roulette.DOZEN2] = 300;
        v.totals[Roulette.COL1] = 25;
        v.totals[0] = 10;
        v.totals[Roulette.ODD] = 5000;
        v.mine[17] = 50;
        v.mine[Roulette.RED_BET] = 200;
        v.spinTicks = 220;
        v.wheelStart = 40;
        v.ballStart = 200;
        v.number = 5;
        if (t < 30) {
            v.phase = RoundView.BETTING;
            v.countdown = (30 - t) / 20f + 2;
            v.restAngle = 40;
            v.sinceRest = t;
        } else if (t < 30 + 230) {
            v.phase = RoundView.RUNNING;
            v.spinTime = t - 30;
            v.sincePhase = t - 30;
        } else {
            v.phase = RoundView.RESULT;
            v.spinTime = t - 30;
            v.sincePhase = t - 260;
            v.history = new int[]{5, 17, 0, 32, 5, 26, 11, 37};
        }
        return v;
    }

    @Override
    public int demoLength() {
        return 330;
    }
}
