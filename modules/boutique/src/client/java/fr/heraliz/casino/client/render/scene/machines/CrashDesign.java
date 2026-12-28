package fr.heraliz.casino.client.render.scene.machines;

import fr.heraliz.casino.client.render.mesh.Mat;
import fr.heraliz.casino.client.render.mesh.Mesh;
import fr.heraliz.casino.client.render.mesh.MeshBuilder;
import fr.heraliz.casino.client.render.mesh.Occlusion;
import fr.heraliz.casino.client.render.scene.DrawList;
import fr.heraliz.casino.client.render.scene.Ease;
import fr.heraliz.casino.client.render.scene.FxSink;
import fr.heraliz.casino.client.render.scene.MachineDesign;
import fr.heraliz.casino.client.render.scene.Pose;
import fr.heraliz.casino.client.render.scene.Scene;
import fr.heraliz.casino.registry.Snd;
import fr.heraliz.casino.client.render.scene.Sprite;

import java.util.Locale;
import java.util.Random;
import net.minecraft.client.resources.language.I18n;

import static fr.heraliz.casino.client.render.mesh.MeshBuilder.p;
import static fr.heraliz.casino.client.render.mesh.MeshBuilder.v;

/**
 * La Fusee (Crash) du casino du bunker : un grand poste de tir d'acajou et de laiton dont l'ecran trace en direct la courbe du
 * multiplicateur, bandeau de cadrans et de voyants, enseigne bordee d'ampoules, gyrophare. Devant, sur une estrade de tole
 * bordee de bandes de danger, une petite fusee ivoire et rouge attend sur son pas de tir, contre son portique. Elle decolle
 * dans un nuage de fumee et explose au "crash".
 */
public final class CrashDesign extends MachineDesign<CrashView> {
    // ---- atlas : partage avec modules/boutique/outils/bornes/atlas_crash.py
    public static final int[] R_SCREEN = {0, 0, 640, 544};
    public static final int[] R_SIGN = {0, 544, 640, 152};
    public static final int[] R_PANEL = {0, 696, 1024, 64};
    public static final int[] R_WOOD = {640, 0, 256, 192};
    public static final int[] R_BRASS = {896, 0, 128, 128};
    public static final int[] R_BLACK = {896, 128, 64, 64};
    public static final int[] R_DARK = {960, 128, 64, 64};
    public static final int[] R_RED = {640, 192, 128, 128};
    public static final int[] R_IVORY = {768, 192, 128, 128};
    public static final int[] R_FLAME = {896, 192, 128, 128};
    public static final int[] R_HAZARD = {640, 320, 256, 64};
    public static final int[] R_LED = {896, 320, 64, 64};
    public static final int[] R_BULB = {960, 320, 64, 64};
    public static final int[] R_FLOOR = {640, 384, 256, 160};
    /** Aire de tir peinte sur l'estrade, ampoule, hublot, treillis du portique (images detourees). */
    public static final int[] R_TARGET = {896, 384, 128, 128};
    public static final int[] R_LAMP = {896, 512, 64, 64};
    public static final int[] R_WINDOW = {960, 512, 64, 64};
    public static final int[] R_LATTICE = {640, 544, 128, 152};
    public static final int[] R_GLASS = {768, 544, 128, 152};
    /** Jonc de laiton (le long de u). */
    public static final int[] R_STRIP = {896, 576, 128, 16};

    private static final Mat SCREEN = Mats.fit(R_SCREEN), SIGN = Mats.fit(R_SIGN), PANEL = Mats.fit(R_PANEL), WOOD = Mats.tri(R_WOOD, 26);
    private static final Mat BRASS = Mats.tri(R_BRASS, 6), BLACK = Mats.tri(R_BLACK, 10), DARK = Mats.tri(R_DARK, 8), RED = Mats.tri(R_RED, 8), IVORY = Mats.tri(R_IVORY, 10);
    private static final Mat FLAME = Mats.fit(R_FLAME), HAZARD = Mats.fit(R_HAZARD), LED = Mats.fit(R_LED), BULB = Mats.fit(R_BULB), FLOOR = Mats.tri(R_FLOOR, 16);
    private static final Mat TARGET = Mats.fit(R_TARGET), AMPOULE = Mats.fit(R_LAMP), WINDOW = Mats.fit(R_WINDOW), LATTICE = Mats.fit(R_LATTICE);
    private static final Mat GLASS = Mats.fit(R_GLASS), STRIP = Mats.fit(R_STRIP);

    /** Ecran : rectangle (monde) et zone du graphe. */
    static final float SX0 = -13.2f, SX1 = 29.2f, SY0 = 7.2f, SY1 = 43.2f, SZ = -8.9f;
    static final float GX0 = -10.5f, GX1 = 26.5f, GY0 = 11f, GY1 = 38.5f;
    /** Pas de tir. */
    static final float PX = -5.5f, PZ = 6.5f, PAD_Y = 6.2f;
    /** Gyrophare et lampe, sur le dessus du poste. */
    static final float[] BEACON = {24.5f, SY1 + 4.3f, -11.4f}, LAMP = {-8.5f, SY1 + 6.2f, -11.3f};
    static final int ORANGE = 0xFF7A2E, CYAN = 0x5FE3FF, GOLD_RGB = 0xFFD36A, RED_RGB = 0xFF3A3A, PHOSPHOR = 0x8CFF7A, AMBER = 0xFFB040, PALE = 0xC8F0C0;

    private Mesh body = Mesh.EMPTY, screenGlow = Mesh.EMPTY, signGlow = Mesh.EMPTY, rocket = Mesh.EMPTY, rocketSmall = Mesh.EMPTY;
    private Mesh garland = Mesh.EMPTY, flame = Mesh.EMPTY, dot = Mesh.EMPTY, glass = Mesh.EMPTY, beacon = Mesh.EMPTY, bulb = Mesh.EMPTY, panelGlow = Mesh.EMPTY;

    public CrashDesign() {
        super("crash", ORANGE, CYAN);
        labelY = 52;
        itemScale = 0.22f;
    }

    @Override
    protected void build() {
        MeshBuilder b = new MeshBuilder();
        float[] nz = v(0, 0, 1);
        int cache = MeshBuilder.SKIP_NZ | MeshBuilder.SKIP_NY;
        // ---- estrade : tole larmee en huit panneaux, trois cotes en bandes de danger, jonc de laiton
        for (int i = 0; i < 4; i++) {
            for (int j = 0; j < 2; j++) {
                float xa = -15 + 46 * i / 4f, xb = -15 + 46 * (i + 1) / 4f, za = -14 + 29 * j / 2f, zb = -14 + 29 * (j + 1) / 2f;
                b.face(FLOOR, v(0, 1, 0), p(xa, 3.4f, zb), p(xb, 3.4f, zb), p(xb, 3.4f, za), p(xa, 3.4f, za));
            }
        }
        for (int i = 0; i < 4; i++) {
            float xa = -15 + 46 * i / 4f, xb = -15 + 46 * (i + 1) / 4f;
            b.face(HAZARD, nz, p(xa, 0, 15), p(xb, 0, 15), p(xb, 2.9f, 15), p(xa, 2.9f, 15));
        }
        for (int i = 0; i < 3; i++) {
            float za = -14 + 29 * i / 3f, zb = -14 + 29 * (i + 1) / 3f;
            b.face(HAZARD, v(-1, 0, 0), p(-15, 0, za), p(-15, 0, zb), p(-15, 2.9f, zb), p(-15, 2.9f, za));
            b.face(HAZARD, v(1, 0, 0), p(31, 0, zb), p(31, 0, za), p(31, 2.9f, za), p(31, 2.9f, zb));
        }
        BorneRig.filet(b, -15.1f, 2.85f, 14.6f, 31.1f, 3.45f, 15.12f, 0, STRIP);
        BorneRig.filet(b, -15.1f, 2.85f, -14f, -14.6f, 3.45f, 14.6f, 2, STRIP);
        BorneRig.filet(b, 30.6f, 2.85f, -14f, 31.1f, 3.45f, 14.6f, 2, STRIP);
        // ---- poste de tir : caisse d'acajou, montants et corniche, cadre d'email noir filete de laiton
        for (int sd = -1; sd <= 1; sd += 2) {
            float x = sd < 0 ? SX0 - 2.2f : SX1 + 1.0f;
            BorneRig.montantBois(b, WOOD, x, 3.4f, -13.9f, x + 1.2f, SY1 + 1.6f, SZ + 0.7f);
            float xi = sd < 0 ? x + 0.92f : x;
            BorneRig.filet(b, xi, 3.4f, SZ + 0.6f, xi + 0.28f, SY1 + 1.6f, SZ + 0.82f, 1, STRIP);
        }
        b.bevelBox(SX0 - 2.9f, SY1 + 1.6f, -14f, SX1 + 2.9f, SY1 + 3.4f, SZ + 1.3f, 0.2f, WOOD, null, MeshBuilder.SKIP_NZ);
        BorneRig.filet(b, SX0 - 2.95f, SY1 + 1.72f, SZ + 1.0f, SX1 + 2.95f, SY1 + 2.08f, SZ + 1.42f, 0, STRIP);
        BorneRig.dos(b, BLACK, SX0 - 2.8f, 0, SX1 + 2.8f, SY1 + 3.3f, -13.98f);
        float fz = SZ + 0.55f, fw = 1.0f;
        b.bevelBox(SX0 - fw, SY1, SZ - 0.05f, SX1 + fw, SY1 + 1.6f, fz, 0.2f, BLACK, null, MeshBuilder.SKIP_NZ);
        b.bevelBox(SX0 - fw, SY0 - fw, SZ - 0.05f, SX1 + fw, SY0, fz, 0.2f, BLACK, null, MeshBuilder.SKIP_NZ);
        b.bevelBox(SX0 - fw, SY0, SZ - 0.05f, SX0, SY1, fz, 0.2f, BLACK, null, MeshBuilder.SKIP_NZ);
        b.bevelBox(SX1, SY0, SZ - 0.05f, SX1 + fw, SY1, fz, 0.2f, BLACK, null, MeshBuilder.SKIP_NZ);
        float e = 0.24f, zl = fz + 0.01f;
        BorneRig.ruban(b, STRIP, nz, p(SX0 - e, SY0 - e, zl), p(SX1 + e, SY0 - e, zl), p(SX1 + e, SY0, zl), p(SX0 - e, SY0, zl));
        BorneRig.ruban(b, STRIP, nz, p(SX0 - e, SY1, zl), p(SX1 + e, SY1, zl), p(SX1 + e, SY1 + e, zl), p(SX0 - e, SY1 + e, zl));
        BorneRig.ruban(b, STRIP, nz, p(SX0, SY0, zl), p(SX0, SY1, zl), p(SX0 - e, SY1, zl), p(SX0 - e, SY0, zl));
        BorneRig.ruban(b, STRIP, nz, p(SX1 + e, SY0, zl), p(SX1 + e, SY1, zl), p(SX1, SY1, zl), p(SX1, SY0, zl));
        b.face(SCREEN, nz, p(SX0, SY0, SZ), p(SX1, SY0, SZ), p(SX1, SY1, SZ), p(SX0, SY1, SZ));
        // bandeau de commandes sous l'ecran (cadrans, interrupteurs, voyants)
        b.push().translate(8, 4.75f, SZ - 0.06f);
        b.decalZ(PANEL, 0, 0, 0, SX1 - SX0 + 2f, 2.7f);
        b.pop();
        // ---- enseigne, rampe d'ampoules sur la corniche, socle du gyrophare, lampe
        b.bevelBox(8 - 9.6f, SY1 + 3.4f, -12.6f, 8 + 9.6f, SY1 + 7.96f, -10.4f, 0.14f, BRASS, new Mat[]{null, null, null, null, null, SIGN}, MeshBuilder.SKIP_NY);
        MeshBuilder bulbs = new MeshBuilder();
        for (int i = 0; i < 21; i++) {
            float x = SX0 - 1.6f + (SX1 - SX0 + 3.2f) * i / 20f, y = SY1 + 2.66f, z = SZ + 1.33f, q = 0.56f;
            b.face(AMPOULE, nz, p(x - q, y - q, z), p(x + q, y - q, z), p(x + q, y + q, z), p(x - q, y + q, z));
            bulbs.face(AMPOULE, nz, p(x - q, y - q, z + 0.02f), p(x + q, y - q, z + 0.02f), p(x + q, y + q, z + 0.02f), p(x - q, y + q, z + 0.02f));
        }
        garland = bulbs.build();
        b.push().translate(BEACON[0], SY1 + 3.4f, BEACON[2]);
        b.cylinder(1.25f, 0, 0.5f, 12, BRASS, null, BRASS);
        b.pop();
        b.push().translate(LAMP[0], SY1 + 3.4f, LAMP[2] + 0.9f);
        b.cylinder(0.75f, 0, 0.3f, 8, BRASS, null, BRASS);
        b.cylinder(0.22f, 0.3f, LAMP[1] - SY1 - 3.6f, 6, BRASS, null, null);
        b.pop();
        b.push().translate(LAMP[0], LAMP[1], LAMP[2] + 0.9f);
        b.lathe(new float[][]{{1.20f, -0.05f}, {0.92f, 0.62f}, {0.30f, 1.08f}, {0.06f, 1.14f}}, 12, 0, 360, BRASS, 1, 1, 0, 0, 0, false);
        b.pop();
        // ---- pas de tir : aire peinte, socle d'acier au bandeau de danger, anneau de laiton
        b.face(TARGET, v(0, 1, 0), p(PX - 7.2f, 3.43f, PZ + 7.2f), p(PX + 7.2f, 3.43f, PZ + 7.2f), p(PX + 7.2f, 3.43f, PZ - 7.2f), p(PX - 7.2f, 3.43f, PZ - 7.2f));
        b.push().translate(PX, 3.4f, PZ);
        b.cylinder(4.4f, 0, 1.3f, 20, BLACK, null, BLACK);
        b.cylinder(3.4f, 1.3f, 2.8f, 20, BLACK, null, FLOOR);
        b.cylinder(2.1f, 2.8f, 2.95f, 16, DARK, null, DARK);
        b.push().translate(0, 1.3f, 0);
        b.torus(4.35f, 0.22f, 20, 4, 0, 360, BRASS);
        b.pop();
        b.push().translate(0, 2.8f, 0);
        b.torus(3.36f, 0.16f, 20, 4, 0, 360, BRASS);
        b.pop();
        b.pop();
        // ---- portique : trois etages de treillis rouge, plateforme, bras de maintien vers la fusee
        float tx = PX + 6.2f, tz = PZ - 3.8f, tw = 1.35f;
        for (int k = 0; k < 4; k++) {
            float ya = 3.4f + k * 5.2f, yb = ya + 5.2f;
            for (int q = 0; q < 2; q++) {
                float d = q == 0 ? -tw : tw;
                b.face(LATTICE, v(0, 0, q == 0 ? -1 : 1), p(tx - tw, ya, tz + d), p(tx + tw, ya, tz + d), p(tx + tw, yb, tz + d), p(tx - tw, yb, tz + d));
                b.face(LATTICE, v(q == 0 ? -1 : 1, 0, 0), p(tx + d, ya, tz - tw), p(tx + d, ya, tz + tw), p(tx + d, yb, tz + tw), p(tx + d, yb, tz - tw));
            }
        }
        b.bevelBox(tx - 1.8f, PAD_Y + 18f, tz - 1.8f, tx + 1.8f, PAD_Y + 18.6f, tz + 1.8f, 0.1f, RED);
        b.box6(PX + 1.5f, PAD_Y + 7.4f, tz + 0.4f, tx, PAD_Y + 7.95f, tz + 0.95f, RED, RED, RED, RED, RED, RED);
        // ---- borne de mise a feu : pied d'acajou, plateau de laiton, gros bouton rouge
        float cx = 25.2f, cz = 8.6f;
        BorneRig.montantBois(b, WOOD, cx - 1.7f, 3.4f, cz - 1.5f, cx + 1.7f, 9.0f, cz + 1.5f);
        b.bevelBox(cx - 2.1f, 9.0f, cz - 1.9f, cx + 2.1f, 9.5f, cz + 1.9f, 0.12f, BRASS);
        b.push().translate(cx, 9.5f, cz);
        b.lathe(new float[][]{{1.35f, 0}, {1.28f, 0.45f}, {0.80f, 0.80f}, {0.05f, 0.92f}}, 14, 0, 360, RED, 1, 1, 0, 0, 0, false);
        b.pop();
        Occlusion.bake(b, 0.5f, 3.5f, 0.4f, 0f);
        body = b.build();

        MeshBuilder sg = new MeshBuilder();
        sg.face(SCREEN, nz, p(SX0, SY0, SZ + 0.02f), p(SX1, SY0, SZ + 0.02f), p(SX1, SY1, SZ + 0.02f), p(SX0, SY1, SZ + 0.02f));
        screenGlow = sg.build();
        MeshBuilder gl = new MeshBuilder();
        gl.face(GLASS, nz, p(SX0, SY0, SZ + 0.4f), p(SX1, SY0, SZ + 0.4f), p(SX1, SY1, SZ + 0.4f), p(SX0, SY1, SZ + 0.4f));
        glass = gl.build();
        MeshBuilder sn = new MeshBuilder();
        sn.push().translate(8, SY1 + 5.68f, -10.38f);
        sn.decalZ(SIGN, 0, 0, 0, 18.92f, 4.28f);
        sn.pop();
        signGlow = sn.build();
        MeshBuilder pg = new MeshBuilder();
        pg.push().translate(8, 4.75f, SZ - 0.04f);
        pg.decalZ(PANEL, 0, 0, 0, SX1 - SX0 + 2f, 2.7f);
        pg.pop();
        panelGlow = pg.build();
        // gyrophare : dome teinte selon l'etat du vol
        MeshBuilder bc = new MeshBuilder();
        bc.push().translate(BEACON[0], SY1 + 3.9f, BEACON[2]);
        bc.cylinder(0.95f, 0, 0.9f, seg(12), LED, null, null);
        bc.push().translate(0, 0.9f, 0);
        bc.sphereSection(0.95f, seg(12), 4, 0, 90, LED);
        bc.pop();
        bc.pop();
        beacon = bc.build();
        MeshBuilder bu = new MeshBuilder();
        bu.push().translate(LAMP[0], LAMP[1], LAMP[2] + 0.9f);
        bu.sphere(0.42f, 8, 5, BULB);
        bu.pop();
        bulb = bu.build();
        rocket = rocket(1f);
        rocketSmall = rocket(0.28f);
        MeshBuilder fl = new MeshBuilder();
        fl.lathe(new float[][]{{0.05f, -5f}, {0.7f, -3.2f}, {1.1f, -1.2f}, {0.95f, 0f}, {0.05f, 0.1f}}, seg(14), 0, 360, FLAME, 1, 1, 0, 0, 0, false);
        flame = fl.build();
        MeshBuilder dm = new MeshBuilder();
        dm.face(LED, nz, p(-0.5f, -0.5f, 0), p(0.5f, -0.5f, 0), p(0.5f, 0.5f, 0), p(-0.5f, 0.5f, 0));
        dot = dm.build();
    }

    /** Fusee (base en y = 0, axe Y) : corps ivoire, coiffe et ailerons rouges, deux bagues et tuyere de laiton, hublot. */
    private Mesh rocket(float k) {
        MeshBuilder b = new MeshBuilder();
        int n = 16;
        b.push().scale(k);
        b.lathe(new float[][]{{1.10f, 0.1f}, {1.52f, 1.5f}, {1.70f, 3.6f}, {1.60f, 6.0f}, {1.22f, 8.2f}}, n, 0, 360, IVORY, 1, 1, 0, 0, 0, false);
        b.lathe(new float[][]{{1.24f, 8.2f}, {0.94f, 9.6f}, {0.52f, 11.0f}, {0.05f, 12.3f}}, n, 0, 360, RED, 1, 1, 0, 0, 0, false);
        for (float[] q : new float[][]{{1.62f, 1.55f, 1.95f}, {1.34f, 8.02f, 8.38f}}) b.cylinder(q[0], q[1], q[2], n, BRASS, null, BRASS);
        // ailerons
        for (int f = 0; f < 3; f++) {
            b.push().rotateY(f * 120 + 60);
            b.push().translate(0, 0, -0.13f);
            b.prism(new float[][]{{1.2f, 0.2f}, {3.1f, -0.9f}, {3.2f, 0.5f}, {2.5f, 2.2f}, {1.55f, 3.9f}}, 0.26f, RED, RED);
            b.pop();
            b.pop();
        }
        // hublot cercle de laiton, tuyere
        b.push().translate(0, 5.7f, 1.66f);
        b.decalZ(WINDOW, 0, 0, 0, 1.5f, 1.5f);
        b.pop();
        b.push().translate(0, -0.75f, 0);
        b.lathe(new float[][]{{1.0f, 0}, {0.72f, 0.5f}, {0.80f, 0.9f}}, 12, 0, 360, BRASS, 1, 1, 0, 0, 0, false);
        b.pop();
        b.pop();
        return b.build();
    }

    // =================================================================== graphe
    private static float gx(float sec, float xMax) {
        return GX0 + (GX1 - GX0) * Math.min(1f, sec / xMax);
    }

    private static float gy(double m, double yMax) {
        return GY0 + (GY1 - GY0) * (float) Math.min(1.0, (m - 1.0) / (yMax - 1.0));
    }

    /** Etiquette d'une graduation : 1.5x, 24x, 1250x, 30kx. */
    static String axis(double mv) {
        String s = AXES.get(mv);
        if (s != null) return s;
        if (AXES.size() > 256) AXES.clear();
        AXES.put(mv, s = faireAxe(mv));
        return s;
    }

    /** Graduations deja ecrites : les memes a chaque image. */
    private static final java.util.Map<Double, String> AXES = new java.util.concurrent.ConcurrentHashMap<>();

    private static String faireAxe(double mv) {
        if (mv < 10) return String.format(Locale.ROOT, "%.1fx", mv);
        if (mv < 10_000) return String.format(Locale.ROOT, "%.0fx", mv);
        return String.format(Locale.ROOT, "%.0fkx", mv / 1000);
    }

    // =================================================================== rendu
    @Override
    protected void body(Pose p, DrawList out) {
        out.solid(p, body, 0);
    }

    @Override
    protected void animate(Scene s, CrashView v, Pose p, DrawList out) {
        boolean flying = v.phase == RoundView.RUNNING && !v.crashed;
        boolean boom = (v.phase == RoundView.RUNNING && v.crashed) || v.phase == RoundView.RESULT;
        // ecran cathodique : il scintille, et saute a l'explosion
        float flicker = s.item ? 1 : 0.92f + 0.08f * (float) Math.sin(s.time * 3.1f) * (float) Math.sin(s.time * 0.7f);
        if (boom && v.sinceCrash < 14) flicker *= Ease.hash((int) (s.time * 2)) > 0.5f ? 1.25f : 0.5f;
        out.solid(p, screenGlow, 0.7f * flicker);
        out.solid(p, panelGlow, 0.35f);
        float lampK = s.item ? 1 : Ease.hash((int) (s.time / 3) + (int) (s.seed * 100)) > 0.95f ? 0.35f : 0.92f + 0.08f * (float) Math.sin(s.time * 1.1f);
        out.solid(p, bulb, lampK);
        out.solid(p, signGlow, 0.85f * lampK);
        out.additive(p, garland, 0xFFE2A0, s.item ? 0.7f : 0.55f + 0.35f * s.pulse(0.07f));
        if (!s.item) out.billboard(p, Sprite.HALO, LAMP[0], LAMP[1], LAMP[2] + 0.9f, 2.6f, 0, 0xFFC880, 0.3f * lampK);
        // ---- gyrophare : ambre pendant les mises, vert en vol, rouge qui clignote a l'explosion
        int beaconCol = boom ? RED_RGB : flying ? Ease.mix(PHOSPHOR, 0xFFE060, (float) Math.min(1, Math.log(v.multiplier()) / 2.3)) : v.phase == RoundView.BETTING ? AMBER : 0x6A5A2A;
        float beaconK = boom ? (((int) (s.time / 3)) % 2 == 0 ? 1f : 0.2f) : flying ? 0.9f : v.phase == RoundView.BETTING ? 0.55f + 0.35f * s.pulse(0.35f) : 0.25f;
        out.solidTinted(p, beacon, 0, 0.62f, 0.30f, 0.12f);
        out.additive(p, beacon, beaconCol, beaconK);
        if (!s.item && (flying || boom || v.phase == RoundView.BETTING)) {
            out.billboard(p, Sprite.HALO, BEACON[0], BEACON[1], BEACON[2], 3.2f, 0, beaconCol, 0.4f * beaconK);
            // faisceau tournant
            p.push().translate(BEACON[0], BEACON[1], BEACON[2]).rotY(s.time * (boom ? 22 : 12)).rotZ(90);
            out.quad(p, Sprite.BEAM, -1.2f, 0, 1.2f, 9f, beaconCol, 0.3f * beaconK);
            p.pop();
        }
        // ---- fusee sur le pas de tir / en vol
        float lift = 0;
        float shake = 0;
        float alpha = 1;
        if (!s.item && v.phase == RoundView.RUNNING && !v.crashed) {
            float sec = v.flight / 20f;
            lift = 22f * (float) Math.log(v.multiplier()) + Ease.inQuad(Math.min(1, v.flight / 20f)) * 2f;
            shake = (float) Math.sin(s.time * 2.3f) * 0.08f;
            if (sec < 0.001f) lift = 0;
        } else if (!s.item && boom) {
            alpha = 0;
        }
        if (!s.item && v.phase == RoundView.IDLE && v.sincePhase < 30 && v.crashes.length > 0) {
            // nouvelle fusee qui monte du pas de tir
            lift = -12 * (1 - Ease.outCubic(v.sincePhase / 30f));
        }
        if (alpha > 0) {
            p.push().translate(PX + shake, PAD_Y + 1.2f + Math.max(lift, -11f), PZ);
            out.solid(p, rocket, 0);
            if (!s.item && (flying || (v.phase == RoundView.BETTING && v.countdown < 1.5f))) {
                float fl = flying ? 1f + 0.15f * (float) Math.sin(s.time * 3.1f) : 0.5f;
                p.push().translate(0, -0.75f, 0).scale(fl, fl * (flying ? 1.2f : 0.6f), fl);
                out.additive(p, flame, ORANGE, 0.9f);
                p.pop();
            }
            p.pop();
        }
        if (s.item) {
            out.translucent(p, glass, 0xFFFFFF, 0.28f);
            return;
        }
        // ---- ecran : graphe, multiplicateur, messages (phosphore vert, trace ambre)
        double m = v.multiplier();
        float sec = v.flightSeconds();
        float xMax = Math.max(8f, sec * 1.15f);
        double yMax = Math.max(2.0, m * 1.2);
        // axes : graduations (etiquettes courtes, tenues dans la marge gauche de l'ecran)
        for (int k = 1; k <= 4; k++) {
            double mv = 1 + (yMax - 1) * k / 4;
            float y = gy(mv, yMax);
            p.push().translate((GX0 + GX1) / 2, y, SZ + 0.05f).scale(GX1 - GX0, 0.06f, 1);
            out.additive(p, dot, 0x2A6A34, 0.6f);
            p.pop();
            String label = axis(mv);
            out.text(p, label, GX0 - 0.6f, y, SZ + 0.06f, fit(label, 0.7f, GX0 - SX0 - 0.8f, false), 0x6AC870, 0.9f, DrawList.T_RIGHT);
        }
        if (v.phase == RoundView.RUNNING || v.phase == RoundView.RESULT) {
            int col = boom ? RED_RGB : AMBER;
            int n = 28;
            float px0 = gx(0, xMax), py0 = gy(1, yMax);
            for (int i = 1; i <= n; i++) {
                float ts = sec * i / n;
                double mm = Math.exp(v.growth * ts);
                float x1 = gx(ts, xMax), y1 = gy(mm, yMax);
                float len = (float) Math.hypot(x1 - px0, y1 - py0);
                float ang = (float) Math.toDegrees(Math.atan2(y1 - py0, x1 - px0));
                p.push().translate((px0 + x1) / 2, (py0 + y1) / 2, SZ + 0.08f).rotZ(ang).scale(len + 0.1f, 0.42f, 1);
                out.additive(p, dot, col, 1f);
                p.pop();
                px0 = x1;
                py0 = y1;
            }
            // fusee miniature a la pointe
            float tipAng = (float) Math.toDegrees(Math.atan2(gy(Math.exp(v.growth * sec), yMax) - gy(Math.exp(v.growth * sec * 0.95), yMax),
                    gx(sec, xMax) - gx(sec * 0.95f, xMax)));
            if (!boom) {
                p.push().translate(px0, py0, SZ + 0.9f).rotZ(tipAng - 90).rotY(s.time * 4);
                out.solid(p, rocketSmall, 0.3f);
                p.pop();
                out.billboard(p, Sprite.FLARE, px0, py0, SZ + 1.2f, 1.6f, s.time * 5, AMBER, 0.9f);
            } else {
                float k = Math.min(1f, v.sinceCrash / 40f);
                out.billboard(p, Sprite.SHOCK, px0, py0, SZ + 1.2f, 3 + 10 * k, 0, RED_RGB, 1 - k);
                out.billboard(p, Sprite.FLARE, px0, py0, SZ + 1.3f, 5 * (1 - k), s.time * 3, 0xFFC040, 1 - k);
            }
        }
        // multiplicateur geant / messages
        float cx = (GX0 + GX1) / 2, cy = (GY0 + GY1) / 2 + 3;
        if (v.phase == RoundView.BETTING) {
            out.text(p, I18n.get("heralizcasino.fusee.mise_a_feu"), cx, cy + 2.6f, SZ + 0.1f, 1.6f, PALE, 1f, DrawList.T_CENTER | DrawList.T_BOLD);
            String c = String.format(Locale.ROOT, "%.1f s", Math.max(0, v.countdown));
            out.text(p, c, cx, cy - 1.8f, SZ + 0.1f, 4.2f, v.countdown < 3 ? RED_RGB : AMBER, 1f, DrawList.T_CENTER | DrawList.T_BOLD);
        } else if (v.phase == RoundView.IDLE) {
            out.text(p, I18n.get("heralizcasino.fusee.titre"), cx, cy + 1.5f, SZ + 0.1f, 3.4f, AMBER, 1f, DrawList.T_CENTER | DrawList.T_BOLD);
            out.text(p, I18n.get("heralizcasino.fusee.misez"), cx, cy - 2.5f, SZ + 0.1f, 1.1f, PALE, 0.9f, DrawList.T_CENTER);
        } else {
            String mt = String.format(Locale.ROOT, "%.2fx", m);
            int col = boom ? RED_RGB : Ease.mix(PALE, PHOSPHOR, (float) Math.min(1, Math.log(m) / 2));
            float pulse = flying ? 1 + 0.03f * (float) Math.sin(s.time * 0.9f) : 1;
            out.text(p, mt, cx, cy, SZ + 0.12f, fit(mt, 5.2f * pulse, 26f, true), col, 1f, DrawList.T_CENTER | DrawList.T_BOLD | DrawList.T_OUTLINE, 0x030A04);
            if (boom) out.text(p, I18n.get("heralizcasino.fusee.crash"), cx, cy + 5.6f, SZ + 0.12f, 2.2f, RED_RGB, 1f, DrawList.T_CENTER | DrawList.T_BOLD);
            else if (v.inPlay > 0) out.text(p, I18n.get("heralizcasino.fusee.en_vol", String.valueOf(v.inPlay), fmt(v.totalInPlay)), cx, cy - 5.5f, SZ + 0.1f, 1f, PALE, 0.9f, DrawList.T_CENTER);
            if (v.myCash > 0) {
                String me = I18n.get("heralizcasino.fusee.encaisse", String.format(Locale.ROOT, "%.2f", v.myCash / 100.0));
                out.text(p, me, cx, cy - 7.4f, SZ + 0.1f, 1.2f, GOLD_RGB, 1f, DrawList.T_CENTER | DrawList.T_BOLD);
            }
        }
        // historique
        for (int i = 0; i < Math.min(10, v.crashes.length); i++) {
            double c = v.crashes[i] / 100.0;
            int col = c < 1.5 ? RED_RGB : c < 2 ? AMBER : c < 10 ? PHOSPHOR : GOLD_RGB;
            out.text(p, String.format(Locale.ROOT, "%.2fx", c), GX0 + 1.6f + i * 3.7f, SY0 + 1.2f, SZ + 0.1f, 0.8f, col, i == 0 ? 1f : 0.75f, DrawList.T_CENTER | DrawList.T_BOLD);
        }
        out.translucent(p, glass, 0xFFFFFF, 0.28f);
    }

    @Override
    public boolean zoomable() {
        return true;
    }

    /** Zoom du joueur : l'ecran du graphe en entier. */
    @Override
    public float[] screenRect(CrashView v, Scene s) {
        return new float[]{SX0, SY0, SX1, SY1, SZ};
    }

    // =================================================================== camera
    @Override
    public void camera(CrashView v, Scene s, int mode, Shot out) {
        if (mode == CAM_MENU) {
            out.set(8, 26, 54, 8, 24, -6, 56);
        } else {
            // pendant le vol, la camera s'approche doucement de l'ecran
            float k = Ease.inOutSine(Math.min(1f, Math.max(0, v.flight) / 160f));
            out.set(8, 26 - k, 54 - 10 * k, 8, 24.5f, -6, 56 - 4 * k);
        }
    }

    // =================================================================== sons et particules
    @Override
    public void tickFx(Scene s, CrashView v, FxSink fx, Random r) {
        if (r.nextInt(240) == 0) fx.particle(FxSink.SPARK, SX1 + 1.2f, 12 + r.nextFloat() * 20, -9f, 0.05f, 0.04f, 0.08f, 0xFFE0A0, 0.45f, 9);
        if (v.phase == RoundView.BETTING && v.countdown <= 5 && v.countdown > 0 && Math.abs(v.countdown - Math.round(v.countdown)) < 0.026f) {
            fx.sound(Snd.COUNTDOWN, PX, 20, 0, 0.7f, v.countdown <= 1.05f ? 1.6f : 1.2f);
        }
        if (v.phase == RoundView.RUNNING && !v.crashed) {
            float lift = 22f * (float) Math.log(v.multiplier());
            float y = PAD_Y + 1.2f + lift;
            if (v.flight < 1) {
                fx.sound(Snd.ROCKET_LAUNCH, PX, PAD_Y + 2, PZ, 1f, 1f);
                for (int i = 0; i < 40; i++) {
                    double a = r.nextDouble() * Math.PI * 2;
                    fx.particle(FxSink.SMOKE, PX + (float) Math.cos(a) * 2, PAD_Y + 0.5f, PZ + (float) Math.sin(a) * 2,
                            (float) Math.cos(a) * 0.6f, 0.05f + r.nextFloat() * 0.1f, (float) Math.sin(a) * 0.6f, 0xB8B0A4, 4f + r.nextFloat() * 3, 50 + r.nextInt(30));
                }
            }
            if (((int) v.flight) % 12 == 0) fx.sound(Snd.ROCKET_ENGINE, PX, Math.min(y, 40), PZ, 0.5f, 0.9f + r.nextFloat() * 0.2f);
            if (y < 70) {
                fx.particle(FxSink.FLAME, PX + rnd(r, 0.4f), y - 1f, PZ + rnd(r, 0.4f), rnd(r, 0.05f), -0.6f, rnd(r, 0.05f), ORANGE, 1.6f, 10);
                fx.particle(FxSink.SMOKE, PX + rnd(r, 0.6f), y - 2.5f, PZ + rnd(r, 0.6f), rnd(r, 0.1f), -0.2f, rnd(r, 0.1f), 0x8A847A, 2.6f, 40);
            }
            if (((int) v.flight) % 20 == 0 && v.multiplier() >= 2) fx.sound(Snd.SPARKLE, PX, 30, SZ + 2, 0.4f, 1f + (float) Math.min(1, Math.log(v.multiplier()) / 3));
        }
        if (v.phase == RoundView.RUNNING && v.crashed && v.sinceCrash < 1) {
            fx.sound(Snd.EXPLOSION, PX, 30, 0, 1f, 1f);
            burst(fx, r, PX, 25, SZ + 2, RED_RGB, ORANGE, 60, 2.2f, 2f);
            for (int i = 0; i < 20; i++) {
                fx.particle(FxSink.SMOKE, PX + rnd(r, 6), 20 + rnd(r, 8), SZ + 3, rnd(r, 0.3f), 0.1f, 0.2f, 0x4A4A4A, 5f, 60);
            }
            // debris de tole qui retombent sur la dalle
            for (int i = 0; i < 10; i++) {
                fx.particle(FxSink.SHARD, PX + rnd(r, 4), 24 + rnd(r, 6), SZ + 4, rnd(r, 0.5f), 0.2f + r.nextFloat() * 0.3f, 0.2f + r.nextFloat() * 0.3f, 0x8A4A2A, 0.8f, 46);
            }
        }
    }

    // =================================================================== vues
    @Override
    public CrashView newView() {
        CrashView v = new CrashView();
        v.crashes = new long[]{112, 345, 101, 1890, 223, 150, 740, 120, 260, 105};
        return v;
    }

    @Override
    public CrashView demoView(float t) {
        CrashView v = newView();
        v.inPlay = 4;
        v.totalInPlay = 3250;
        double crash = 3.47;
        long crashTick = (long) Math.ceil(Math.log(crash) / v.growth * 20);
        if (t < 40) {
            v.phase = RoundView.BETTING;
            v.countdown = (40 - t) / 20f;
        } else if (t < 40 + crashTick) {
            v.phase = RoundView.RUNNING;
            v.flight = t - 40;
            v.sincePhase = t - 40;
            if (t - 40 > 150) v.myCash = 215;
        } else {
            v.phase = RoundView.RUNNING;
            v.crashed = true;
            v.crashShown = 347;
            v.flight = crashTick;
            v.sinceCrash = t - 40 - crashTick;
            v.myCash = 215;
        }
        return v;
    }

    @Override
    public int demoLength() {
        return 400;
    }
}
