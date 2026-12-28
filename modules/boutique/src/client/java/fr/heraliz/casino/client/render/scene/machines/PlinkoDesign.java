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
import fr.heraliz.casino.game.plinko.PlinkoGame;

import java.util.Locale;
import java.util.Random;

import static fr.heraliz.casino.client.render.mesh.MeshBuilder.p;
import static fr.heraliz.casino.client.render.mesh.MeshBuilder.v;

/**
 * Plinko du casino du bunker : un grand meuble d'acajou verni et de laiton. Plateau de laque bleu nuit au soleil d'or, 12
 * rangees de clous de laiton, entonnoir dore, 13 bacs emailles selon leur multiplicateur, vitre propre, enseigne rouge et or
 * bordee d'ampoules, deux tubes lumineux de chaque cote. Les billes d'acier rebondissent de clou en clou
 * (les clous touches s'allument) et tombent dans les bacs, qui sautillent a l'arrivee.
 */
public final class PlinkoDesign extends MachineDesign<PlinkoView> {
    // ---- atlas : partage avec modules/boutique/outils/bornes/atlas_plinko.py
    public static final int[] R_BOARD = {0, 0, 640, 704};
    public static final int[] R_SIGN = {0, 704, 640, 112};
    public static final int[] R_PANEL = {0, 816, 640, 160};
    public static final int[] R_WOOD = {640, 0, 256, 192};
    public static final int[] R_BRASS = {896, 0, 128, 128};
    public static final int[] R_NEON = {640, 192, 256, 64};
    /** Tete de clou (image ronde detouree). */
    public static final int[] R_PEG = {896, 128, 64, 64};
    public static final int[] R_BALL = {960, 128, 64, 64};
    public static final int[] R_CAN = {640, 256, 128, 128};
    public static final int[] R_DARK = {768, 256, 64, 64};
    public static final int[] R_BULB = {832, 256, 64, 64};
    public static final int[] R_LAMP = {896, 256, 64, 64};
    /** Jonc de laiton (le long de u). */
    public static final int[] R_STRIP = {640, 384, 256, 16};
    public static final int[] R_GLASS = {640, 400, 128, 160};

    private static final Mat BOARD = Mats.fit(R_BOARD), SIGN = Mats.fit(R_SIGN), PANEL = Mats.fit(R_PANEL), WOOD = Mats.tri(R_WOOD, 24);
    private static final Mat BRASS = Mats.tri(R_BRASS, 6), NEON = Mats.fit(R_NEON), PEG = Mats.fit(R_PEG), BALL = Mats.tri(R_BALL, 4), CAN = Mats.fit(R_CAN);
    private static final Mat DARK = Mats.tri(R_DARK, 8), BULB = Mats.fit(R_BULB), AMPOULE = Mats.fit(R_LAMP), STRIP = Mats.fit(R_STRIP), GLASS = Mats.fit(R_GLASS);

    static final int ROWS = PlinkoGame.ROWS;
    static final float CX = 8f, DX = 2.8f, DY = 2.7f, ROW0_Y = 51.6f;
    static final float BACK_Z = 6.2f, BALL_Z = 7.9f, GLASS_Z = 10.4f, BALL_R = 0.78f, PEG_R = 0.36f;
    static final float BX0 = -12.6f, BX1 = 28.6f, BY0 = 13.6f, BY1 = 57.6f;
    static final float BUCKET_Y = ROW0_Y - ROWS * DY - 1.0f;
    /** Lampe de l'enseigne. */
    static final float[] LAMP = {8, BY1 + 10.2f, 9.4f};
    static final int PINK = 0xFF4FD8, CYAN = 0x5FE3FF, GOLD_RGB = 0xFFD36A, AMBER = 0xFFB040, TUBE = 0xD8FFD0, STEEL = 0xB8D0E8;

    private Mesh body = Mesh.EMPTY, signGlow = Mesh.EMPTY, tubeL = Mesh.EMPTY, tubeR = Mesh.EMPTY, glass = Mesh.EMPTY, ball = Mesh.EMPTY, ballGlow = Mesh.EMPTY;
    private Mesh bucket = Mesh.EMPTY, bucketGlow = Mesh.EMPTY, pegGlow = Mesh.EMPTY, bulb = Mesh.EMPTY, garland = Mesh.EMPTY;

    public PlinkoDesign() {
        super("plinko", PINK, CYAN);
        labelY = 68;
        itemScale = 0.22f;
    }

    static float pegX(int row, int k) {
        return CX + (k - (row + 2) / 2f) * DX;
    }

    static float rowY(float row) {
        return ROW0_Y - row * DY;
    }

    @Override
    protected void build() {
        MeshBuilder b = new MeshBuilder();
        float[] nz = v(0, 0, 1);
        int face = MeshBuilder.SKIP_NZ | MeshBuilder.SKIP_NY;
        // ---- meuble : plinthe, caisse d'acajou a la facade gravee, tablette filetee de laiton
        b.bevelBox(-14.4f, 0, 3.4f, 30.4f, 1.3f, 13.6f, 0.2f, WOOD, null, face);
        BorneRig.flancs(b, WOOD, -13.4f, 1.3f, 3.8f, 29.4f, 12.6f, 12.9f);
        b.face(PANEL, nz, p(-13.4f, 1.3f, 12.9f), p(29.4f, 1.3f, 12.9f), p(29.4f, 12.6f, 12.9f), p(-13.4f, 12.6f, 12.9f));
        BorneRig.filet(b, -14.45f, 0.95f, 13.2f, 30.45f, 1.25f, 13.66f, 0, STRIP);
        b.bevelBox(-14.9f, 12.6f, 3.4f, 30.9f, BY0, 14.0f, 0.2f, WOOD, null, MeshBuilder.SKIP_NZ);
        BorneRig.filet(b, -14.95f, 12.85f, 13.6f, 30.95f, 13.35f, 14.08f, 0, STRIP);
        // ---- panneau du jeu : plateau laque, deux montants d'acajou, corniche
        b.face(BOARD, nz, p(-13.5f, 13.9f, BACK_Z), p(29.5f, 13.9f, BACK_Z), p(29.5f, 58.5f, BACK_Z), p(-13.5f, 58.5f, BACK_Z));
        for (int sd = -1; sd <= 1; sd += 2) {
            float x0 = sd < 0 ? BX0 - 2.0f : BX1, x1 = x0 + 2.0f, zf = GLASS_Z + 0.55f;
            BorneRig.montantBois(b, WOOD, x0, BY0, 3.6f, x1, BY1 + 1.2f, zf);
            float xi = sd < 0 ? x1 - 0.32f : x0;
            BorneRig.filet(b, xi, BY0, zf - 0.1f, xi + 0.32f, BY1 + 1.2f, zf + 0.12f, 1, STRIP);
        }
        b.bevelBox(BX0 - 2.7f, BY1 + 1.2f, 3.4f, BX1 + 2.7f, BY1 + 3.2f, GLASS_Z + 1.3f, 0.22f, WOOD, null, MeshBuilder.SKIP_NZ);
        BorneRig.filet(b, BX0 - 2.75f, BY1 + 1.35f, GLASS_Z + 1.0f, BX1 + 2.75f, BY1 + 1.75f, GLASS_Z + 1.42f, 0, STRIP);
        BorneRig.dos(b, DARK, -14.4f, 0, 30.4f, 13.4f, 3.42f);
        BorneRig.dos(b, DARK, BX0 - 2.6f, 13.4f, BX1 + 2.6f, BY1 + 3.1f, 3.42f);
        // ---- clous de laiton : une tige a cinq pans et une tete ronde
        float zt = GLASS_Z - 0.2f, rt = PEG_R * 1.55f;
        for (int r = 0; r < ROWS; r++) {
            for (int k = 0; k < r + 3; k++) {
                float x = pegX(r, k), y = rowY(r);
                b.push().translate(x, y, BACK_Z).rotateX(90);
                b.cylinder(PEG_R * 0.9f, 0, GLASS_Z - BACK_Z - 0.22f, 5, BRASS, null, null);
                b.pop();
                b.face(PEG, nz, p(x - rt, y - rt, zt), p(x + rt, y - rt, zt), p(x + rt, y + rt, zt), p(x - rt, y + rt, zt));
            }
        }
        // ---- entonnoir : deux volets dores au-dessus du premier clou
        for (int sd = -1; sd <= 1; sd += 2) {
            float x0 = CX + sd * 1.5f, x1 = CX + sd * 7f;
            float ya = ROW0_Y + 2.4f, yb = ROW0_Y + 5.4f;
            float len = (float) Math.hypot(x1 - x0, yb - ya);
            float ang = (float) Math.toDegrees(Math.atan2(yb - ya, x1 - x0));
            b.push().translate((x0 + x1) / 2, (ya + yb) / 2, (BACK_Z + GLASS_Z) / 2).rotateZ(ang);
            b.bevelBox(-len / 2, -0.24f, -(GLASS_Z - BACK_Z) / 2, len / 2, 0.24f, (GLASS_Z - BACK_Z) / 2, 0.08f, BRASS, null, MeshBuilder.SKIP_NZ);
            b.pop();
        }
        // ---- separations des bacs
        for (int i = 0; i <= ROWS + 1; i++) {
            float x = CX + (i - (ROWS + 1) / 2f) * DX;
            b.box6(x - 0.12f, BUCKET_Y - 2.4f, BACK_Z, x + 0.12f, BUCKET_Y + 1.3f, GLASS_Z - 0.05f, BRASS, BRASS, null, BRASS, null, BRASS);
        }
        b.box6(CX - (ROWS + 1) / 2f * DX - 0.2f, BUCKET_Y - 2.9f, BACK_Z, CX + (ROWS + 1) / 2f * DX + 0.2f, BUCKET_Y - 2.4f, GLASS_Z - 0.05f, WOOD, WOOD, null, WOOD, null, STRIP);
        // ---- enseigne, rampe d'ampoules sur la corniche, lampe a col de laiton, supports des tubes lumineux
        b.bevelBox(BX0 + 4, BY1 + 3.2f, 6.2f, BX1 - 4, BY1 + 9.0f, 8.2f, 0.16f, BRASS, new Mat[]{null, null, null, null, null, SIGN}, MeshBuilder.SKIP_NY);
        MeshBuilder bulbs = new MeshBuilder();
        for (int i = 0; i < 19; i++) {
            float x = BX0 - 1.3f + (BX1 - BX0 + 2.6f) * i / 18f, y = BY1 + 2.42f, z = GLASS_Z + 1.33f, q = 0.62f;
            b.face(AMPOULE, nz, p(x - q, y - q, z), p(x + q, y - q, z), p(x + q, y + q, z), p(x - q, y + q, z));
            bulbs.face(AMPOULE, nz, p(x - q, y - q, z + 0.02f), p(x + q, y - q, z + 0.02f), p(x + q, y + q, z + 0.02f), p(x - q, y + q, z + 0.02f));
        }
        garland = bulbs.build();
        b.box6(LAMP[0] - 0.16f, BY1 + 8.9f, 6.9f, LAMP[0] + 0.16f, LAMP[1] + 1.35f, 7.2f, BRASS, BRASS, null, BRASS, BRASS, BRASS);
        b.box6(LAMP[0] - 0.14f, LAMP[1] + 1.05f, 7.0f, LAMP[0] + 0.14f, LAMP[1] + 1.33f, LAMP[2] + 0.1f, BRASS, BRASS, BRASS, BRASS, null, BRASS);
        b.push().translate(LAMP[0], LAMP[1], LAMP[2]);
        b.lathe(new float[][]{{1.25f, -0.25f}, {0.95f, 0.55f}, {0.30f, 1.05f}, {0.06f, 1.12f}}, 12, 0, 360, BRASS, 1, 1, 0, 0, 0, false);
        b.pop();
        for (float x : new float[]{BX0 - 0.8f, BX1 + 0.8f}) {
            float z = GLASS_Z + 1.35f;
            for (float y : new float[]{BY0 + 5.4f, BY1 - 5.6f}) {
                b.push().translate(x, y, z);
                b.cylinder(0.62f, 0, 1.3f, 8, BRASS, BRASS, BRASS);
                b.pop();
                b.box6(x - 0.3f, y + 0.3f, GLASS_Z + 0.4f, x + 0.3f, y + 1.0f, z - 0.3f, BRASS, BRASS, BRASS, BRASS, null, null);
            }
        }
        Occlusion.bake(b, 0.45f, 3.5f, 0.4f, 0f);
        body = b.build();

        MeshBuilder sg = new MeshBuilder();
        sg.push().translate(CX, BY1 + 6.1f, 8.215f);
        sg.decalZ(SIGN, 0, 0, 0, BX1 - BX0 - 8.32f, 5.48f);
        sg.pop();
        signGlow = sg.build();
        MeshBuilder bu = new MeshBuilder();
        bu.push().translate(LAMP[0], LAMP[1], LAMP[2]);
        bu.sphere(0.52f, 8, 5, BULB);
        bu.pop();
        bulb = bu.build();

        // tubes fluorescents verticaux, de part et d'autre du panneau
        tubeL = tube(BX0 - 0.8f);
        tubeR = tube(BX1 + 0.8f);

        MeshBuilder gl = new MeshBuilder();
        gl.face(GLASS, v(0, 0, 1), p(BX0, BY0, GLASS_Z), p(BX1, BY0, GLASS_Z), p(BX1, BY1 + 1.2f, GLASS_Z), p(BX0, BY1 + 1.2f, GLASS_Z));
        glass = gl.build();

        MeshBuilder bl = new MeshBuilder();
        bl.sphere(BALL_R, seg(14), seg(9), BALL);
        ball = bl.build();
        MeshBuilder bg = new MeshBuilder();
        bg.sphere(BALL_R * 1.5f, seg(12), seg(7), NEON);
        ballGlow = bg.build();

        // bac emaille (origine : centre du bord superieur, face +Z) : face bombee dans l'image, flancs, dessus
        MeshBuilder bk = new MeshBuilder();
        float bx = DX / 2 - 0.17f;
        bk.box6(-bx, -2.35f, BACK_Z + 0.05f, bx, 0.02f, GLASS_Z - 0.1f, CAN, CAN, null, CAN, null, CAN);
        bucket = bk.build();
        MeshBuilder bkg = new MeshBuilder();
        bkg.face(NEON, v(0, 0, 1), p(-DX / 2 + 0.2f, -2.3f, GLASS_Z - 0.08f), p(DX / 2 - 0.2f, -2.3f, GLASS_Z - 0.08f),
                p(DX / 2 - 0.2f, 0f, GLASS_Z - 0.08f), p(-DX / 2 + 0.2f, 0f, GLASS_Z - 0.08f));
        bucketGlow = bkg.build();

        MeshBuilder pgl = new MeshBuilder();
        pgl.push().rotateX(90);
        pgl.cylinder(PEG_R * 2.2f, 0.2f, GLASS_Z - BACK_Z, seg(10), NEON, null, NEON);
        pgl.pop();
        pegGlow = pgl.build();
    }

    private Mesh tube(float x) {
        MeshBuilder n = new MeshBuilder();
        float z = GLASS_Z + 1.4f;
        n.tube(new float[][]{p(x, BY0 + 6.6f, z), p(x, BY1 - 5.6f, z)}, new float[]{0.2f, 0.2f}, seg(8), NEON, true, true, 0, true);
        return n.build();
    }

    /** Couleur d'une boite selon son multiplicateur (peinture passee). */
    static int bucketColor(double m) {
        if (m >= 10) return 0xE23A34;
        if (m >= 3) return 0xE8772E;
        if (m >= 1.5) return 0xE0A42E;
        if (m >= 1) return 0xD8C24A;
        if (m >= 0.5) return 0x6E9CC0;
        return 0x56628A;
    }

    /** Etiquette compacte d'un multiplicateur : 80, 16, 1.5, 0.7... */
    static String label(double m) {
        String s = LABELS.get(m);
        if (s != null) return s;
        if (LABELS.size() > 256) LABELS.clear();
        LABELS.put(m, s = faireLabel(m));
        return s;
    }

    /** Etiquettes deja ecrites : les memes a chaque image. */
    private static final java.util.Map<Double, String> LABELS = new java.util.concurrent.ConcurrentHashMap<>();

    private static String faireLabel(double m) {
        if (m >= 10) return String.valueOf(Math.round(m));
        String s = String.format(Locale.ROOT, "%.1f", m);
        return s.endsWith(".0") ? s.substring(0, s.length() - 2) : s;
    }

    /** Eclat d'un tube fluorescent fatigue : il tient, puis papillote de temps en temps (le gauche surtout). */
    private static float tubeLight(Scene s, int which) {
        float t = s.time + which * 37 + s.seed * 900;
        int c = (int) Math.floor(t / (which == 0 ? 70 : 190));
        float start = c * (which == 0 ? 70 : 190) + Ease.hash(c * 13 + which) * 40, len = which == 0 ? 16 : 7;
        if (t >= start && t < start + len) return Ease.hash((int) (t * 1.7f) + c) > 0.45f ? 0.95f : 0.12f;
        return 0.86f + 0.06f * (float) Math.sin(s.time * 2.3f + which);
    }

    // =================================================================== rendu
    @Override
    protected void body(Pose p, DrawList out) {
        out.solid(p, body, 0);
    }

    @Override
    protected void animate(Scene s, PlinkoView v, Pose p, DrawList out) {
        float lampK = s.item ? 1 : Ease.hash((int) (s.time / 3) + (int) (s.seed * 100)) > 0.95f ? 0.35f : 0.92f + 0.08f * (float) Math.sin(s.time * 1.1f);
        out.solid(p, bulb, lampK);
        out.solid(p, signGlow, 0.85f * lampK);
        out.additive(p, garland, 0xFFE2A0, s.item ? 0.7f : 0.55f + 0.35f * s.pulse(0.07f));
        if (!s.item) out.billboard(p, Sprite.HALO, LAMP[0], LAMP[1], LAMP[2], 2.8f, 0, 0xFFC880, 0.3f * lampK);
        // ---- tubes fluorescents : blanc verdatre, le gauche papillote
        float kl = s.item ? 0.9f : tubeLight(s, 0), kr = s.item ? 0.9f : tubeLight(s, 1);
        out.solidTinted(p, tubeL, 0, 0.5f, 0.56f, 0.5f);
        out.additive(p, tubeL, TUBE, 0.55f * kl);
        out.solidTinted(p, tubeR, 0, 0.5f, 0.56f, 0.5f);
        out.additive(p, tubeR, TUBE, 0.55f * kr);
        if (!s.item) {
            for (int k = 0; k < 3; k++) {
                float y = BY0 + 10 + k * 13;
                out.billboard(p, Sprite.HALO, BX0 - 0.8f, y, GLASS_Z + 1.7f, 3.4f, 0, TUBE, 0.13f * kl);
                out.billboard(p, Sprite.HALO, BX1 + 0.8f, y, GLASS_Z + 1.7f, 3.4f, 0, TUBE, 0.13f * kr);
            }
        }
        // ---- boites : couleur selon le multiplicateur, rebond a l'arrivee d'une bille
        float[] bump = new float[ROWS + 1];
        float[] flash = new float[ROWS + 1];
        for (int i = 0; i < v.count; i++) {
            float land = v.t[i] - (PlinkoGame.DURATION - PlinkoGame.LAND / 2f);
            if (land >= 0 && land < 20) {
                int bk = PlinkoGame.bucket(v.path[i]);
                bump[bk] = Math.max(bump[bk], Ease.spring(land, 0.9f, 0.25f));
                flash[bk] = Math.max(flash[bk], 1 - land / 20f);
            }
        }
        for (int i = 0; i <= ROWS; i++) {
            double m = v.multipliers[i];
            int c = bucketColor(m);
            float x = CX + (i - ROWS / 2f) * DX;
            p.push().translate(x, BUCKET_Y - bump[i] * 0.8f, 0);
            out.solidTinted(p, bucket, 0, ((c >> 16) & 255) / 255f, ((c >> 8) & 255) / 255f, (c & 255) / 255f);
            out.additive(p, bucketGlow, c, 0.06f + 0.85f * flash[i]);
            if (!s.item) {
                String lab = label(m);
                out.text(p, lab, 0, -1.15f, GLASS_Z + 0.02f, fit(lab, 1.05f, DX - 0.55f, true), 0xF4EEDC, 1f, DrawList.T_CENTER | DrawList.T_BOLD | DrawList.T_OUTLINE, 0x14100A);
            }
            p.pop();
        }
        if (s.item) {
            out.translucent(p, glass, 0xFFFFFF, 0.32f);
            return;
        }
        // ---- billes d'acier
        float[] pos = new float[3];
        for (int i = 0; i < v.count; i++) {
            float t = v.t[i];
            if (t < 0 || t > PlinkoGame.DURATION + 10) continue;
            PlinkoGame.position(v.path[i], Math.min(t, PlinkoGame.DURATION), pos);
            float x = CX + pos[0] * DX, y = rowY(pos[1]) + BALL_R + PEG_R;
            int col = v.mine[i] ? GOLD_RGB : STEEL;
            float fade = t > PlinkoGame.DURATION ? 1 - (t - PlinkoGame.DURATION) / 10f : 1;
            p.push().translate(x, y, BALL_Z).rotZ(-pos[2]);
            out.solidTinted(p, ball, 0.35f, 1f, v.mine[i] ? 0.86f : 1f, v.mine[i] ? 0.5f : 1f);
            out.additive(p, ballGlow, col, (v.mine[i] ? 0.4f : 0.22f) * fade);
            p.pop();
            // boulon touche : il s'allume un court instant
            float tt = t - PlinkoGame.DROP;
            if (tt >= 0 && tt < ROWS * PlinkoGame.PER_ROW + 4) {
                int row = (int) (tt / PlinkoGame.PER_ROW);
                float since = tt - row * PlinkoGame.PER_ROW;
                if (row < ROWS && since < 4) {
                    float px = 0;
                    for (int r = 0; r < row; r++) px += ((v.path[i] >> r) & 1) != 0 ? 0.5f : -0.5f;
                    p.push().translate(CX + px * DX, rowY(row), BACK_Z);
                    out.additive(p, pegGlow, v.mine[i] ? GOLD_RGB : AMBER, 0.8f * (1 - since / 4f));
                    p.pop();
                }
            }
        }
        out.translucent(p, glass, 0xFFFFFF, 0.32f);
    }

    // =================================================================== camera
    @Override
    public void camera(PlinkoView v, Scene s, int mode, Shot out) {
        out.set(CX, 33, 64, CX, 29, 8, 58);
    }

    // =================================================================== sons et particules
    @Override
    public void tickFx(Scene s, PlinkoView v, FxSink fx, Random r) {
        // le tube de gauche gresille quand il papillote
        if (tubeLight(s, 0) < 0.3f && r.nextInt(3) == 0) {
            fx.particle(FxSink.SPARK, BX0 - 0.8f, BY1 - 6f, GLASS_Z + 1.6f, rnd(r, 0.05f), -0.04f, 0.05f, 0xE8FFE0, 0.4f, 8);
        }
        for (int i = 0; i < v.count; i++) {
            float t = v.t[i];
            if (at(t, 0)) fx.sound(Snd.WHOOSH, CX, ROW0_Y + 5, 10, 0.25f, 1.8f);
            float tt = t - PlinkoGame.DROP;
            if (tt >= 0 && tt < ROWS * PlinkoGame.PER_ROW && Math.abs(tt % PlinkoGame.PER_ROW) < 1f) {
                int row = (int) (tt / PlinkoGame.PER_ROW);
                float px = 0;
                for (int k = 0; k < row; k++) px += ((v.path[i] >> k) & 1) != 0 ? 0.5f : -0.5f;
                fx.sound(Snd.PEG, CX + px * DX, rowY(row), 10, 0.35f, 1.0f + row * 0.04f + r.nextFloat() * 0.1f);
            }
            float land = t - (PlinkoGame.DURATION - PlinkoGame.LAND / 2f);
            if (land >= 0 && land < 1) {
                int bk = PlinkoGame.bucket(v.path[i]);
                double m = v.multipliers[bk];
                float x = CX + (bk - ROWS / 2f) * DX;
                fx.sound(Snd.BUCKET, x, BUCKET_Y, 10, 0.7f, m >= 1 ? 1.3f : 0.7f);
                if (m >= 1) {
                    fx.sound(m >= 10 ? Snd.WIN_BIG : Snd.COINS, x, BUCKET_Y, 10, m >= 10 ? 1f : 0.5f, 1.1f);
                    burst(fx, r, x, BUCKET_Y + 0.5f, GLASS_Z + 0.5f, bucketColor(m), 0xFFFFFF, m >= 10 ? 30 : 8, 0.9f, 0.9f);
                }
            }
        }
    }

    // =================================================================== vues
    @Override
    public PlinkoView newView() {
        return new PlinkoView();
    }

    @Override
    public PlinkoView demoView(float t) {
        PlinkoView v = newView();
        Random r = new Random(9);
        for (int i = 0; i < 12; i++) {
            v.path[i] = i == 5 ? 0 : r.nextInt(1 << ROWS);
            v.t[i] = t - i * 7;
            v.mine[i] = i % 3 == 0;
        }
        v.count = 12;
        return v;
    }

    @Override
    public int demoLength() {
        return 160;
    }
}
