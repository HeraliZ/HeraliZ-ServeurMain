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
import fr.heraliz.casino.client.render.scene.Sprite;

import java.util.Random;
import net.minecraft.client.resources.language.I18n;

import static fr.heraliz.casino.client.render.mesh.MeshBuilder.p;
import static fr.heraliz.casino.client.render.mesh.MeshBuilder.v;

/**
 * Tableaux du casino du bunker (gagnants, perdants, parieurs) : un grand afficheur de salle de jeu, socle d'acajou verni au
 * podium d'or, d'argent et de bronze, cadre d'email noir filete de laiton, tubes lumineux de chaque cote, rampe d'ampoules et
 * fronton cintre au medaillon (couronne, crane ou jetons). L'ecran montre le classement et le record, a la couleur du tableau ;
 * il "glitche" toutes les cinq secondes environ : lignes decalees, couleurs qui se separent, neige, bande noire.
 */
public final class BoardDesign extends MachineDesign<BoardView> {
    // ---- atlas de 1024 x 512, en vrais pixels : partage avec modules/boutique/outils/bornes/atlas_tableaux.py
    public static final int[] R_SCREEN = {0, 0, 384, 256};
    public static final int[] R_NOISE = {384, 0, 128, 128};
    public static final int[] R_GLASS = {384, 128, 128, 128};
    public static final int[] R_FRONT = {512, 0, 512, 176};
    /** Mise en page lumineuse de l'ecran, en gris (teintee selon le tableau). */
    public static final int[] R_LAYOUT = {0, 256, 384, 256};
    public static final int[] R_ARCH = {512, 176, 512, 112};
    /** Medaillons (images rondes detourees) : gagnants, perdants, parieurs. */
    public static final int[][] R_EMBLEM = {{384, 256, 128, 128}, {384, 384, 128, 128}, {512, 384, 128, 128}};
    public static final int[] R_WOOD = {640, 288, 192, 128};
    public static final int[] R_BRASS = {832, 288, 128, 128};
    public static final int[] R_BLACK = {960, 288, 64, 64};
    public static final int[] R_DARK = {960, 352, 64, 64};
    public static final int[] R_LED = {640, 416, 64, 64};
    public static final int[] R_LAMP = {704, 416, 64, 64};
    /** Jonc de laiton (le long de u) ; tube de verre (le tour visible en u). */
    public static final int[] R_STRIP = {768, 416, 256, 16};
    public static final int[] R_TUBE = {512, 288, 128, 64};

    static final Mat SCREEN = fit(R_SCREEN), NOISE = fit(R_NOISE), GLASS = fit(R_GLASS), FRONT = fit(R_FRONT), LAYOUT = fit(R_LAYOUT), ARCH = fit(R_ARCH);
    static final Mat WOOD = tri(R_WOOD, 24), BRASS = tri(R_BRASS, 6), BLACK = tri(R_BLACK, 10), DARK = tri(R_DARK, 6), LED = fit(R_LED), AMPOULE = fit(R_LAMP);
    static final Mat STRIP = fit(R_STRIP), TUBE = fit(R_TUBE);

    /** L'image fait deux fois moins de haut que de large : les hauteurs comptent double (Mat est en 1024es de l'image). */
    private static Mat fit(int[] r) {
        return Mat.fit(r[0], r[1] * 2, r[2], r[3] * 2);
    }

    private static Mat tri(int[] r, float world) {
        return Mat.tri(r[0], r[1] * 2, r[2], r[3] * 2, world);
    }

    /** Ecran (px) : zone utile et profondeur. */
    static final float SX0 = -5.6f, SX1 = 21.6f, SY0 = 16.8f, SY1 = 35.2f, SZ = 12.1f, FZ = 12.6f;
    static final int GREEN = 0x9CFF3A, GOLD = 0xFFD36A, SILVER = 0xD8DCE0, BRONZE = 0xE0985A, DIM = 0x6A8A5A, RED = 0xFF4A3A;
    /** Couleurs des ecrans des perdants et des parieurs. */
    static final int LOSS = 0xFF5A4A, BET = 0xFFC040;
    /** Periode moyenne entre deux glitchs (ticks). */
    static final int PERIOD = 100;

    private Mesh body = Mesh.EMPTY, screenBg = Mesh.EMPTY, layout = Mesh.EMPTY, glass = Mesh.EMPTY, led = Mesh.EMPTY, band = Mesh.EMPTY, sweep = Mesh.EMPTY, tubes = Mesh.EMPTY, garland = Mesh.EMPTY;

    /** 0 gagnants, 1 perdants, 2 parieurs (pour l'apercu et l'inventaire). */
    private final int kind;

    public BoardDesign() {
        this(0);
    }

    public BoardDesign(int kind) {
        super("tableau_gagnants", kind == 1 ? LOSS : kind == 2 ? BET : GREEN, RED);
        this.kind = kind;
        labelY = 44;
        itemScale = 0.3f;
    }

    // =================================================================== construction
    @Override
    protected void build() {
        MeshBuilder b = new MeshBuilder();
        float[] nz = v(0, 0, 1);
        int cache = MeshBuilder.SKIP_NZ | MeshBuilder.SKIP_NY;
        // ---- socle : plinthe, caisse d'acajou a la facade gravee, tablette filetee de laiton
        b.bevelBox(-9, 0, 5.0f, 25, 1.2f, 12.6f, 0.16f, WOOD, null, cache);
        BorneRig.flancs(b, WOOD, -8.4f, 1.2f, 5.2f, 24.4f, 13.4f, 12.1f);
        b.face(FRONT, nz, p(-8.4f, 1.2f, 12.1f), p(24.4f, 1.2f, 12.1f), p(24.4f, 13.4f, 12.1f), p(-8.4f, 13.4f, 12.1f));
        b.bevelBox(-9, 13.4f, 5.0f, 25, 14.2f, 12.8f, 0.16f, WOOD, null, MeshBuilder.SKIP_NZ);
        BorneRig.filet(b, -9.05f, 0.9f, 12.3f, 25.05f, 1.18f, 12.66f, 0, STRIP);
        BorneRig.filet(b, -9.05f, 13.62f, 12.5f, 25.05f, 13.98f, 12.88f, 0, STRIP);
        // ---- afficheur : caisse d'acajou, cadre d'email noir autour de l'ecran, filet de laiton
        float z = FZ - 0.2f, f = 1.0f, e = 0.22f, zl = FZ + 0.13f;
        BorneRig.flancs(b, WOOD, -8.4f, 14.2f, 5.4f, 24.4f, 38.2f, z);
        b.face(WOOD, nz, p(-8.4f, 14.2f, z), p(24.4f, 14.2f, z), p(24.4f, SY0 - f, z), p(-8.4f, SY0 - f, z));
        b.face(WOOD, nz, p(-8.4f, SY1 + f, z), p(24.4f, SY1 + f, z), p(24.4f, 38.2f, z), p(-8.4f, 38.2f, z));
        b.face(WOOD, nz, p(-8.4f, SY0 - f, z), p(SX0 - f, SY0 - f, z), p(SX0 - f, SY1 + f, z), p(-8.4f, SY1 + f, z));
        b.face(WOOD, nz, p(SX1 + f, SY0 - f, z), p(24.4f, SY0 - f, z), p(24.4f, SY1 + f, z), p(SX1 + f, SY1 + f, z));
        b.bevelBox(SX0 - f, SY1, SZ - 0.1f, SX1 + f, SY1 + f, FZ + 0.12f, 0.2f, BLACK, null, MeshBuilder.SKIP_NZ);
        b.bevelBox(SX0 - f, SY0 - f, SZ - 0.1f, SX1 + f, SY0, FZ + 0.12f, 0.2f, BLACK, null, MeshBuilder.SKIP_NZ);
        b.bevelBox(SX0 - f, SY0, SZ - 0.1f, SX0, SY1, FZ + 0.12f, 0.2f, BLACK, null, MeshBuilder.SKIP_NZ);
        b.bevelBox(SX1, SY0, SZ - 0.1f, SX1 + f, SY1, FZ + 0.12f, 0.2f, BLACK, null, MeshBuilder.SKIP_NZ);
        BorneRig.ruban(b, STRIP, nz, p(SX0 - e, SY0 - e, zl), p(SX1 + e, SY0 - e, zl), p(SX1 + e, SY0, zl), p(SX0 - e, SY0, zl));
        BorneRig.ruban(b, STRIP, nz, p(SX0 - e, SY1, zl), p(SX1 + e, SY1, zl), p(SX1 + e, SY1 + e, zl), p(SX0 - e, SY1 + e, zl));
        BorneRig.ruban(b, STRIP, nz, p(SX0, SY0, zl), p(SX0, SY1, zl), p(SX0 - e, SY1, zl), p(SX0 - e, SY0, zl));
        BorneRig.ruban(b, STRIP, nz, p(SX1 + e, SY0, zl), p(SX1 + e, SY1, zl), p(SX1, SY1, zl), p(SX1, SY0, zl));
        BorneRig.dos(b, BLACK, -8.95f, 0, 24.95f, 39.3f, 5.02f);
        // ---- tubes lumineux dans leurs douilles de laiton (la couleur du tableau est ajoutee par-dessus)
        MeshBuilder tb = new MeshBuilder();
        for (float x : new float[]{-7.5f, 23.5f}) {
            BorneRig.tube(b, x, z, 0.46f, 16.6f, 35.4f, 5, 1, TUBE);
            BorneRig.tube(tb, x, z, 0.50f, 16.6f, 35.4f, 5, 1, LED);
            for (float y : new float[]{15.8f, 35.4f}) b.box6(x - 0.6f, y, z - 0.1f, x + 0.6f, y + 0.8f, z + 0.66f, BRASS, BRASS, BRASS, BRASS, null, BRASS);
        }
        tubes = tb.build();
        // ---- boutons de laiton sous l'ecran
        for (int k = 0; k < 3; k++) {
            b.push().translate(14.5f + k * 1.8f, 15.0f, z).rotateX(90);
            b.cylinder(0.42f, 0, 0.35f, 8, BRASS, null, BRASS);
            b.pop();
        }
        b.push().translate(11.5f, 15.0f, z).rotateX(90);
        b.cylinder(0.46f, 0, 0.12f, 10, BRASS, null, BRASS);
        b.pop();
        // ---- rampe d'ampoules, corniche, fronton cintre et son medaillon
        MeshBuilder bulbs = new MeshBuilder();
        for (int i = 0; i < 17; i++) {
            float x = -7.2f + 30.4f * i / 16f, y = 37.2f, q = 0.52f, za = z + 0.04f, zb = z + 0.06f;
            b.face(AMPOULE, nz, p(x - q, y - q, za), p(x + q, y - q, za), p(x + q, y + q, za), p(x - q, y + q, za));
            bulbs.face(AMPOULE, nz, p(x - q, y - q, zb), p(x + q, y - q, zb), p(x + q, y + q, zb), p(x - q, y + q, zb));
        }
        garland = bulbs.build();
        b.bevelBox(-9.3f, 38.2f, 5.0f, 25.3f, 39.4f, 13.2f, 0.2f, WOOD, null, MeshBuilder.SKIP_NZ);
        BorneRig.filet(b, -9.35f, 38.4f, 12.9f, 25.35f, 38.76f, 13.28f, 0, STRIP);
        int n = 10;
        float[][] arc = new float[n + 1][];
        for (int i = 0; i <= n; i++) {
            float x = 20 - 24f * i / n, d = (x - 8) / 12f;
            arc[i] = new float[]{x, 39.4f + 1.1f + 3.5f * (float) Math.sqrt(Math.max(0, 1 - d * d * 0.98f))};
        }
        float[][] arche = new float[n + 3][];
        arche[0] = new float[]{-4, 39.4f};
        arche[1] = new float[]{20, 39.4f};
        System.arraycopy(arc, 0, arche, 2, n + 1);
        b.push().translate(0, 0, 8.6f);
        b.prism(arche, 3f, ARCH, WOOD);
        b.pop();
        for (int i = 0; i < n; i++) {
            float[] g = arc[i], d = arc[i + 1];
            BorneRig.ruban(b, STRIP, nz, p(d[0], d[1] - 0.36f, 11.66f), p(g[0], g[1] - 0.36f, 11.66f), p(g[0], g[1], 11.66f), p(d[0], d[1], 11.66f));
        }
        b.push().translate(8, 41.7f, 11.6f).rotateX(90);
        b.cylinder(2.5f, 0, 0.4f, 18, BRASS, null, null);
        b.pop();
        b.push().translate(8, 41.7f, 12.02f);
        b.decalZ(fit(R_EMBLEM[kind]), 0, 0, 0, 5.2f, 5.2f);
        b.pop();
        Occlusion.bake(b, 0.4f, 3f, 0.45f, 0f);
        body = b.build();

        MeshBuilder sb = new MeshBuilder();
        sb.face(SCREEN, nz, p(SX0, SY0, SZ), p(SX1, SY0, SZ), p(SX1, SY1, SZ), p(SX0, SY1, SZ));
        screenBg = sb.build();
        MeshBuilder ly = new MeshBuilder();
        ly.face(LAYOUT, nz, p(SX0, SY0, SZ + 0.04f), p(SX1, SY0, SZ + 0.04f), p(SX1, SY1, SZ + 0.04f), p(SX0, SY1, SZ + 0.04f));
        layout = ly.build();
        MeshBuilder gl = new MeshBuilder();
        gl.face(GLASS, nz, p(SX0, SY0, SZ + 0.35f), p(SX1, SY0, SZ + 0.35f), p(SX1, SY1, SZ + 0.35f), p(SX0, SY1, SZ + 0.35f));
        glass = gl.build();
        MeshBuilder ld = new MeshBuilder();
        ld.push().translate(11.5f, 15.0f, z + 0.05f).rotateX(90);
        ld.cylinder(0.3f, 0, 0.2f, 8, LED, null, LED);
        ld.pop();
        led = ld.build();
        MeshBuilder bd = new MeshBuilder();
        bd.face(DARK, nz, p(SX0, -0.6f, 0), p(SX1, -0.6f, 0), p(SX1, 0.6f, 0), p(SX0, 0.6f, 0));
        band = bd.build();
        MeshBuilder sw = new MeshBuilder();
        sw.face(LED, nz, p(SX0, -0.6f, 0), p(SX1, -0.6f, 0), p(SX1, 0.6f, 0), p(SX0, 0.6f, 0));
        sweep = sw.build();
    }

    // =================================================================== glitch
    /** Intensite du glitch en cours (0 = ecran stable) ; cycle = numero du glitch (graine des effets). */
    static float glitch(Scene s, int[] cycle) {
        float t = s.time + s.seed * 1000;
        int c = (int) Math.floor(t / PERIOD);
        float start = c * PERIOD + Ease.hash(c * 31 + 7) * 40, len = 6 + Ease.hash(c * 17 + 3) * 8;
        if (cycle != null) cycle[0] = c;
        if (t < start || t > start + len) return 0;
        return Ease.bell(t, start - 1, start + len + 1) * (0.7f + 0.3f * Ease.hash((int) t * 13 + c));
    }

    // =================================================================== rendu
    @Override
    protected void body(Pose p, DrawList out) {
        out.solid(p, body, 0);
    }

    @Override
    protected void animate(Scene s, BoardView v, Pose p, DrawList out) {
        int[] cyc = new int[1];
        float g = s.item ? 0 : glitch(s, cyc);
        int tick = (int) s.time;
        int theme = theme(s.item ? kind : v.kind);
        // voyant qui clignote
        boolean rec = ((int) (s.time / 12)) % 2 == 0;
        out.additive(p, led, RED, rec ? 1 : 0.25f);
        if (rec && !s.item) out.billboard(p, Sprite.HALO, 11.5f, 15.0f, FZ + 0.3f, 1.4f, 0, RED, 0.35f);
        // ampoules et tubes a la couleur du tableau
        out.additive(p, garland, 0xFFE2A0, s.item ? 0.7f : 0.55f + 0.35f * s.pulse(0.07f));
        out.additive(p, tubes, theme, s.item ? 0.8f : (0.72f + 0.14f * s.pulse(0.05f)) * (1 - 0.5f * g));
        // fond de l'ecran : scintille, plonge dans le noir pendant les glitchs
        float flicker = 0.9f + 0.1f * (float) Math.sin(s.time * 3.1f) * (float) Math.sin(s.time * 0.7f);
        out.solid(p, screenBg, (0.75f - 0.45f * g) * flicker);
        out.additive(p, layout, theme, (0.85f - 0.5f * g) * flicker);
        if (!s.item) {
            content(s, v, p, out, g, cyc[0], tick);
            // barre lumineuse qui descend lentement (balayage)
            float roll = (s.time * 0.35f + s.seed * 50) % (SY1 - SY0 + 6);
            float y = SY1 + 3 - roll;
            if (y > SY0 && y < SY1) {
                p.push().translate(0, y, SZ + 0.12f);
                out.additive(p, sweep, theme, 0.05f);
                p.pop();
            }
            // neige et bande noire pendant le glitch
            if (g > 0.02f) {
                MeshBuilder nb = new MeshBuilder();
                float u0 = Ease.hash(tick * 7 + 1) * 0.5f, v0 = Ease.hash(tick * 11 + 2) * 0.5f;
                Mat m = NOISE.sub(u0, v0, u0 + 0.5f, v0 + 0.5f);
                nb.face(m, v(0, 0, 1), p(SX0, SY0, SZ + 0.2f), p(SX1, SY0, SZ + 0.2f), p(SX1, SY1, SZ + 0.2f), p(SX0, SY1, SZ + 0.2f));
                out.additive(p, nb.buildDynamic(), 0xE4ECF4, 0.50f * g);
                float by = SY0 + Ease.hash(tick * 3 + cyc[0]) * (SY1 - SY0);
                float bh = 0.8f + Ease.hash(tick * 5 + 9) * 2.5f;
                p.push().translate(0, by, SZ + 0.25f).scale(1, bh, 1);
                out.solid(p, band, 0);
                p.pop();
            }
        }
        out.translucent(p, glass, 0xFFFFFF, 0.5f);
    }

    /** Couleur d'un tableau : 0 gagnants, 1 perdants, 2 parieurs. */
    private static int theme(int k) {
        return k == 1 ? LOSS : k == 2 ? BET : GREEN;
    }

    /** Texte du classement, avec decalages et aberration chromatique pendant le glitch. */
    private void content(Scene s, BoardView v, Pose p, DrawList out, float g, int cycle, int tick) {
        float z = SZ + 0.15f;
        float shiftY = g > 0 ? (Ease.hash(tick * 19 + cycle) - 0.5f) * 1.6f * g : 0;
        String[] kinds = {"gagnants", "perdants", "parieurs"};
        int k = Math.max(0, Math.min(2, v.kind));
        String title = I18n.get("heralizcasino.tableau.top_" + kinds[k]), sub = I18n.get("heralizcasino.tableau.sous_" + kinds[k]);
        int theme = theme(k);
        row(p, out, title, 8, SY1 - 1.9f + shiftY, z, 1.6f, theme, DrawList.T_CENTER | DrawList.T_BOLD, g, 0, tick, cycle);
        row(p, out, sub, 8, SY1 - 3.5f + shiftY, z, 0.6f, Ease.mix(theme, 0x6A7076, 0.55f), DrawList.T_CENTER, g, 1, tick, cycle);
        int n = Math.min(v.names.length, Math.min(v.values.length, 8));
        if (n == 0) {
            row(p, out, I18n.get("heralizcasino.tableau.vide_" + kinds[k]), 8, (SY0 + SY1) / 2 + shiftY, z, 0.95f, theme, DrawList.T_CENTER, g, 2, tick, cycle);
        }
        for (int i = 0; i < n; i++) {
            float y = SY1 - 5.4f - i * 1.45f + shiftY;
            int col = i == 0 ? GOLD : i == 1 ? SILVER : i == 2 ? BRONZE : theme;
            row(p, out, (i + 1) + ".", SX0 + 1.8f, y, z, 0.95f, col, DrawList.T_RIGHT, g, 3 + i, tick, cycle);
            String name = v.names[i];
            row(p, out, name, SX0 + 2.3f, y, z, fit(name, 0.95f, k == 0 ? 10f : 13f, false), col, 0, g, 3 + i, tick, cycle);
            String amount = (k == 0 ? "+" : k == 1 ? "-" : "") + fmt(v.values[i]);
            row(p, out, amount, SX1 - 0.8f, y, z, 0.95f, k == 1 ? LOSS : col, DrawList.T_RIGHT, g, 3 + i, tick, cycle);
            // machine du plus gros gain, en petit
            if (k == 0 && i < v.machines.length && !v.machines[i].isEmpty()) {
                String m = v.machines[i];
                row(p, out, m, SX1 - 6.8f, y - 0.1f, z, fit(m, 0.55f, 5.4f, false), DIM, DrawList.T_RIGHT, g, 3 + i, tick, cycle);
            }
        }
        if (v.recordAmount > 0) {
            String rec = I18n.get("heralizcasino.tableau.record", v.recordName, fmt(v.recordAmount)) + (v.recordMachine.isEmpty() ? "" : " (" + v.recordMachine + ")");
            row(p, out, rec, 8, SY0 + 0.9f + shiftY, z, fit(rec, 0.7f, SX1 - SX0 - 1.2f, false), GOLD, DrawList.T_CENTER, g, 12, tick, cycle);
        }
    }

    /** Une ligne de texte ; pendant le glitch, decalage horizontal et doubles rouge / cyan. */
    private static void row(Pose p, DrawList out, String txt, float x, float y, float z, float size, int col, int flags, float g, int line, int tick, int cycle) {
        if (g <= 0.02f) {
            out.text(p, txt, x, y, z, size, col, 0.95f, flags);
            return;
        }
        float h = Ease.hash(line * 97 + tick * 13 + cycle * 7);
        if (h > 0.85f) return;
        float dx = (Ease.hash(line * 53 + tick * 29) - 0.5f) * 4f * g;
        out.text(p, txt, x + dx - 0.3f * g, y, z - 0.01f, size, 0xFF2A2A, 0.6f * g, flags);
        out.text(p, txt, x + dx + 0.3f * g, y, z - 0.01f, size, 0x2AE8FF, 0.6f * g, flags);
        out.text(p, txt, x + dx, y, z, size, col, 0.9f, flags);
    }

    // =================================================================== particules
    /** Etincelles au debut de chaque glitch (sans bruit : le glitch reste purement visuel). */
    @Override
    public void tickFx(Scene s, BoardView v, FxSink fx, Random r) {
        int[] cyc = new int[1];
        float g = glitch(s, cyc);
        Scene prev = new Scene().set(s.tick - 1, 0);
        prev.seed = s.seed;
        if (g > 0 && glitch(prev, null) <= 0) {
            for (int i = 0; i < 4; i++) fx.particle(FxSink.SPARK, SX1 + 0.5f, 15 + rnd(r, 1), FZ + 0.3f, rnd(r, 0.05f), 0.08f, 0.05f, 0xFFE0A0, 0.4f, 10);
        }
    }

    // =================================================================== camera
    @Override
    public void camera(BoardView v, Scene s, int mode, Shot out) {
        out.set(8, 27, 42, 8, 26, 10, 50);
    }

    // =================================================================== vues
    @Override
    public BoardView newView() {
        BoardView v = new BoardView();
        v.kind = kind;
        return v;
    }

    @Override
    public BoardView demoView(float t) {
        BoardView v = newView();
        v.names = new String[]{"Renard", "Corbeau", "Loup gris", "Faucon", "Blaireau", "Lynx", "Hibou", "Grizzly"};
        v.values = new long[]{1_254_300, 820_500, 412_000, 205_800, 98_450, 51_200, 12_300, 4_050};
        v.machines = new String[]{"Rotten", "Olympe", "Loup", "Roulette", "Crash", "Plinko", "Mines", "Course"};
        v.recordName = "Renard";
        v.recordAmount = 500_000;
        v.recordMachine = "Rotten";
        return v;
    }

    @Override
    public int demoLength() {
        return PERIOD * 2;
    }
}
