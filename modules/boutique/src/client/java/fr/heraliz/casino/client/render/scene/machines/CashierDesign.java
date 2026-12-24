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

import java.util.Random;
import net.minecraft.client.resources.language.I18n;

import static fr.heraliz.casino.client.render.mesh.MeshBuilder.p;
import static fr.heraliz.casino.client.render.mesh.MeshBuilder.v;

/**
 * Guichet de change du casino clandestin (24/12, refait), comme la cage d'un caissier d'autrefois : comptoir d'acajou à
 * panneaux et plaque « GUICHET » gravée, plateau de marbre vert ourlé de bois et de laiton. Au-dessus, quatre piliers, une
 * corniche et des barreaux de laiton ; au milieu, une vitre et, dessous, le passe-monnaie : un bac qui coulisse vers le joueur
 * à chaque échange. Derrière : coffret-caisse vert, balance pour peser le loot, coffre-fort, lampe. Enseigne émaillée
 * « CHANGE » éclairée par deux lampes d'atelier.
 */
public final class CashierDesign extends MachineDesign<CashierView> {
    // ---- atlas partagé avec le distributeur : peint par outils/tables/guichet.py (mêmes rectangles ; ici la moitié haute)
    public static final int[] R_SIGN = {0, 0, 512, 128};
    public static final int[] R_PLAQUE = {512, 0, 512, 128};
    public static final int[] R_PANNEAU = {0, 128, 128, 128};
    public static final int[] R_WOOD = {128, 128, 256, 128};
    public static final int[] R_VERTLAQUE = {384, 128, 128, 128};
    public static final int[] R_MARBRE = {512, 128, 256, 256};
    public static final int[] R_COFFRE = {768, 128, 256, 256};
    public static final int[] R_LAITON = {0, 256, 128, 128};
    public static final int[] R_TUBE = {128, 256, 128, 128};
    public static final int[] R_ACIER = {256, 256, 128, 128};
    public static final int[] R_PLINTHE = {384, 256, 128, 128};
    public static final int[] R_PLEXI = {0, 384, 256, 128};
    public static final int[] R_SLATE = {256, 384, 256, 128};
    public static final int[] R_DARK = {512, 384, 64, 64};
    public static final int[] R_BULB = {576, 384, 64, 64};
    public static final int[] R_EMAIL = {640, 384, 64, 64};

    private static final Mat SIGN = Mats.fit(R_SIGN), PLAQUE = Mats.fit(R_PLAQUE), PANNEAU = Mats.fit(R_PANNEAU), WOOD = Mats.tri(R_WOOD, 20);
    private static final Mat VERT = Mats.tri(R_VERTLAQUE, 8), MARBRE = Mats.tri(R_MARBRE, 14), COFFRE = Mats.fit(R_COFFRE), LAITON = Mats.tri(R_LAITON, 6);
    private static final Mat TUBE = Mats.tri(R_TUBE, 6), ACIER = Mats.tri(R_ACIER, 8), PLINTHE = Mats.tri(R_PLINTHE, 12), PLEXI = Mats.fit(R_PLEXI);
    private static final Mat SLATE = Mats.fit(R_SLATE), DARK = Mats.tri(R_DARK, 6), BULB = Mats.fit(R_BULB), EMAIL = Mats.tri(R_EMAIL, 4);

    /** Plateau du comptoir, plan de la cloison. */
    static final float TOP = 14f, PZ = 9.6f;
    /** Vitre (entre deux tubes) et passe-monnaie dessous. */
    static final float WX0 = -1.5f, WX1 = 17.5f, WY0 = 17.8f, WY1 = 29.4f, SLOT0 = 4.2f, SLOT1 = 11.8f, SLOT_Y = 16.8f;
    /** Coffre-caisse (charniere a l'arriere) et lampes. */
    static final float[] BOX = {11.6f, TOP, 4.4f};
    static final float[][] SIGN_LAMPS = {{1.8f, 37.4f, PZ + 1.9f}, {14.2f, 37.4f, PZ + 1.9f}};
    static final float[] ROOM_LAMP = {6.0f, 26.6f, 4.6f};
    private static final float LAMPE_PENCHE = 18;
    static final int GOLD_RGB = 0xFFD36A, GREEN = 0x3DF5A0, CHALK = 0xE8E4D8;

    private Mesh body = Mesh.EMPTY, signFace = Mesh.EMPTY, glass = Mesh.EMPTY, tray = Mesh.EMPTY, lid = Mesh.EMPTY, bulbs = Mesh.EMPTY, roomBulb = Mesh.EMPTY;
    private ChipStacks chips;

    public CashierDesign() {
        super("caisse", GOLD_RGB, GREEN);
        labelY = 44;
        itemScale = 0.25f;
    }

    @Override
    protected void build() {
        MeshBuilder b = new MeshBuilder();
        // ---- comptoir : meuble d'acajou à panneaux, plaque gravée, plateau de marbre ourlé de bois, jonc de laiton
        Salon.meuble(b, -13.8f, 2.0f, 29.8f, 13.4f, TOP - 1.4f, 6, 2, PANNEAU, PLINTHE, WOOD);
        b.push().translate(8, 7.0f, 13.5f);
        b.bevelBox(-7.7f, -1.8f, -0.12f, 7.7f, 1.8f, 0.14f, 0.07f, LAITON, new Mat[]{null, null, null, null, null, PLAQUE}, MeshBuilder.SKIP_NZ);
        b.pop();
        float[][] tour = Salon.boucle(-15.4f, 0.8f, 31.4f, 15.4f, 1.6f, detail < 1 ? 2 : 4);
        float perim = Salon.longueurs(tour)[tour.length - 1], pas = perim / Math.round(perim / 20f);
        float[][] chant = Salon.decoupe(tour, pas);
        Salon.moulure(b, chant, new float[][]{{-1.0f, TOP - 1.4f}, {-0.05f, TOP - 1.3f}, {0.1f, TOP - 1.1f}, {0.1f, TOP - 0.1f}, {-0.05f, TOP + 0.05f}, {-0.6f, TOP + 0.05f}}, WOOD, pas, 0.92f, 0.55f, 1, false);
        Salon.moulure(b, chant, new float[][]{{0.09f, TOP - 0.88f}, {0.29f, TOP - 0.65f}, {0.09f, TOP - 0.42f}}, LAITON, pas, 0.2f, 0.8f, 1, true);
        Salon.dessus(b, -15.0f, 1.2f, 31.0f, 15.0f, TOP, 7, MARBRE);
        Salon.reposePieds(b, -12.8f, 28.8f, 13.4f, 1.9f, 3, seg(8), TUBE);
        // ---- cloison : quatre piliers d'acajou à base et chapiteau de laiton, corniche, barreaux de part et d'autre de la vitre
        float[] posts = {-14.0f, WX0 - 0.3f, WX1 + 0.3f, 30.0f};
        for (float x : posts) {
            b.bevelBox(x - 0.75f, TOP, PZ - 0.75f, x + 0.75f, 29.7f, PZ + 0.75f, 0.16f, WOOD, null, MeshBuilder.SKIP_NY | MeshBuilder.SKIP_PY);
            for (float y : new float[]{TOP, 28.7f}) b.box6(x - 0.95f, y, PZ - 0.95f, x + 0.95f, y + 0.8f, PZ + 0.95f, LAITON, LAITON, LAITON, LAITON, LAITON, LAITON);
        }
        b.bevelBox(-15.6f, 29.5f, PZ - 1.05f, 31.6f, 30.9f, PZ + 1.05f, 0.15f, WOOD);
        b.box6(-15.75f, 30.9f, PZ - 1.2f, 31.75f, 31.2f, PZ + 1.2f, LAITON, LAITON, LAITON, LAITON, LAITON, LAITON);
        b.box6(-15.63f, 29.75f, PZ + 1.05f, 31.63f, 29.9f, PZ + 1.09f, null, null, LAITON, LAITON, null, LAITON);
        for (float[] trav : new float[][]{{posts[0], posts[1]}, {posts[2], posts[3]}}) {
            for (int k = 1; k < 8; k++) {
                float x = trav[0] + (trav[1] - trav[0]) * k / 8f;
                Salon.tube(b, new float[][]{p(x, TOP, PZ), p(x, 29.6f, PZ)}, 0.16f, 6, TUBE, false);
            }
            for (float y : new float[]{17.4f, 26.4f}) Salon.tube(b, new float[][]{p(trav[0], y, PZ), p(trav[1], y, PZ)}, 0.22f, 6, TUBE, false);
        }
        // ---- encadrement de la vitre et du passe-monnaie : laiton, panneaux d'acajou de chaque côté du bac
        b.bevelBox(WX0 + 0.4f, WY0 - 0.5f, PZ - 0.4f, WX1 - 0.4f, WY0, PZ + 0.4f, 0.08f, LAITON);
        b.bevelBox(WX0 + 0.4f, WY1 - 0.35f, PZ - 0.4f, WX1 - 0.4f, WY1 + 0.15f, PZ + 0.4f, 0.08f, LAITON);
        for (float x : new float[]{WX0 + 0.45f, WX1 - 0.85f}) b.box6(x, WY0, PZ - 0.35f, x + 0.4f, WY1 - 0.35f, PZ + 0.35f, LAITON, LAITON, null, null, LAITON, LAITON);
        b.bevelBox(WX0 + 0.4f, TOP, PZ - 0.3f, SLOT0 - 0.4f, WY0 - 0.5f, PZ + 0.3f, 0.06f, WOOD);
        b.bevelBox(SLOT1 + 0.4f, TOP, PZ - 0.3f, WX1 - 0.4f, WY0 - 0.5f, PZ + 0.3f, 0.06f, WOOD);
        b.bevelBox(SLOT0 - 0.4f, SLOT_Y, PZ - 0.34f, SLOT1 + 0.4f, WY0 - 0.5f, PZ + 0.34f, 0.06f, LAITON);
        for (float x : new float[]{SLOT0 - 0.4f, SLOT1}) b.box6(x, TOP, PZ - 3.4f, x + 0.4f, TOP + 0.35f, PZ + 3.6f, LAITON, LAITON, null, LAITON, LAITON, LAITON);
        // hygiaphone : anneau de laiton au milieu de la vitre
        b.push().translate(8, 21.6f, PZ);
        b.torusXY(1.35f, 0.16f, seg(18), 4, LAITON);
        b.torusXY(0.75f, 0.09f, seg(14), 4, LAITON);
        b.pop();
        // ---- enseigne émaillée dans son cadre de laiton, sur deux pieds ; deux lampes d'atelier la surplombent
        for (float x : new float[]{1.6f, 14.4f}) b.box6(x - 0.35f, 31.2f, PZ - 0.25f, x + 0.35f, 31.7f, PZ + 0.25f, LAITON, LAITON, null, null, LAITON, LAITON);
        b.bevelBox(-0.75f, 31.45f, PZ - 0.35f, 16.75f, 36.75f, PZ + 0.3f, 0.1f, LAITON, new Mat[]{null, null, null, null, null, DARK}, 0);
        for (float[] l : SIGN_LAMPS) {
            float[] tete = p(l[0], l[1] + 1.15f, l[2] - 0.3f);
            Salon.tube(b, new float[][]{p(l[0], 36.6f, PZ - 0.1f), p(l[0], 38.1f, PZ + 0.1f), p(l[0], 38.95f, PZ + 0.8f), tete}, 0.14f, 6, TUBE, false);
            Salon.reflecteur(b, l, 0, 1, LAMPE_PENCHE, seg(14), EMAIL);
        }
        // ---- côté du changeur : coffret-caisse, balance, coffre-fort, lampe suspendue
        b.push().translate(BOX[0], BOX[1], BOX[2]);
        b.bevelBox(-3.0f, 0, -1.9f, 3.0f, 2.0f, 1.9f, 0.18f, VERT, null, MeshBuilder.SKIP_NY);
        b.box6(-3.03f, 1.45f, -1.93f, 3.03f, 1.6f, 1.93f, LAITON, LAITON, null, null, LAITON, LAITON);
        b.bevelBox(-2.7f, 1.9f, -1.6f, 2.7f, 2.02f, 1.6f, 0.02f, DARK);
        b.bevelBox(-0.5f, 0.6f, 1.88f, 0.5f, 1.25f, 2.05f, 0.04f, LAITON);
        b.pop();
        scale(b, -6.4f, TOP, 4.6f);
        b.bevelBox(20.4f, TOP, 2.0f, 28.8f, TOP + 8.4f, 7.4f, 0.3f, PLINTHE, new Mat[]{null, null, null, null, null, COFFRE}, MeshBuilder.SKIP_NY);
        Salon.tube(b, new float[][]{p(ROOM_LAMP[0], 29.6f, PZ - 0.6f), p(ROOM_LAMP[0], 28.6f, ROOM_LAMP[2] + 0.6f), p(ROOM_LAMP[0], ROOM_LAMP[1] + 1.2f, ROOM_LAMP[2])}, 0.12f, 6, TUBE, false);
        Salon.reflecteur(b, ROOM_LAMP, 0, 1, 12, seg(14), EMAIL);
        // ---- ardoise des taux accrochée aux barreaux, côté client ; sonnette de comptoir
        b.bevelBox(-13.4f, 19.4f, PZ + 0.3f, -3.0f, 28.4f, PZ + 0.75f, 0.12f, WOOD, new Mat[]{null, null, null, null, null, SLATE}, 0);
        b.push().translate(21.5f, TOP, 13.0f);
        b.cylinder(0.95f, 0, 0.28f, seg(14), DARK, null, DARK);
        Salon.tournee(b, 0, 0, new float[][]{{0.74f, 0.28f}, {0.72f, 0.48f}, {0.52f, 0.80f}, {0.22f, 0.97f}, {0, 1.0f}}, seg(14), TUBE, 2, 0.1f, 0.9f, true);
        b.cylinder(0.11f, 0.95f, 1.28f, 6, LAITON, null, LAITON);
        b.pop();
        Occlusion.bake(b, 0.5f, 3.5f, 0.4f, 0f);
        body = b.build();

        MeshBuilder sg = new MeshBuilder();
        sg.push().translate(8, 34.1f, PZ + 0.31f);
        sg.decalZ(SIGN, 0, 0, 0, 17.3f, 5.1f);
        sg.pop();
        signFace = sg.build();
        MeshBuilder gl = new MeshBuilder();
        gl.face(PLEXI, v(0, 0, 1), p(WX0 + 0.3f, WY0, PZ), p(WX1 - 0.3f, WY0, PZ), p(WX1 - 0.3f, WY1, PZ), p(WX0 + 0.3f, WY1, PZ));
        glass = gl.build();
        // bac du passe-monnaie (repere : centre du bac, fond en y = 0) : laiton, fond de feutre noir
        MeshBuilder t = new MeshBuilder();
        float tw = (SLOT1 - SLOT0 - 0.3f) / 2, td = 2.2f;
        t.box6(-tw, 0, -td, tw, 0.1f, td, LAITON, LAITON, null, DARK, null, LAITON);
        t.bevelBox(-tw + 0.012f, 0.1f, -td + 0.03f, -tw + 0.2f, 0.75f, td - 0.03f, 0.05f, LAITON);
        t.bevelBox(tw - 0.2f, 0.1f, -td + 0.03f, tw - 0.012f, 0.75f, td - 0.03f, 0.05f, LAITON);
        t.bevelBox(-tw, 0.1f, -td, tw, 0.75f, -td + 0.2f, 0.05f, LAITON);
        t.bevelBox(-tw, 0.1f, td - 0.2f, tw, 0.42f, td, 0.05f, LAITON);
        tray = t.build();
        MeshBuilder ld = new MeshBuilder();
        ld.bevelBox(-3.05f, 0, 0, 3.05f, 0.35f, 3.9f, 0.1f, VERT);
        ld.bevelBox(-0.6f, -0.15f, 3.75f, 0.6f, 0.25f, 4.05f, 0.04f, LAITON);
        lid = ld.build();
        MeshBuilder bl = new MeshBuilder();
        for (float[] l : SIGN_LAMPS) Salon.lampeAllumee(bl, l, 0, 1, LAMPE_PENCHE, seg(12), BULB);
        bulbs = bl.build();
        MeshBuilder rb = new MeshBuilder();
        Salon.lampeAllumee(rb, ROOM_LAMP, 0, 1, 12, seg(12), BULB);
        roomBulb = rb.build();
        chips = new ChipStacks(0.75f, 0.22f, seg(16));
    }

    /** Balance a plateaux (pour peser le loot) posee sur le comptoir. */
    private static void scale(MeshBuilder b, float x, float y, float z) {
        b.push().translate(x, y, z);
        b.bevelBox(-2.4f, 0, -0.9f, 2.4f, 0.5f, 0.9f, 0.12f, WOOD);
        Salon.tournee(b, 0, 0, new float[][]{{0.55f, 0.5f}, {0.32f, 0.8f}, {0.16f, 1.1f}, {0.16f, 3.5f}, {0.3f, 3.7f}, {0, 4.0f}}, 8, TUBE, 2, 0.1f, 0.9f, true);
        b.push().translate(0, 3.6f, 0).rotateZ(4);
        b.bevelBox(-2.8f, -0.1f, -0.1f, 2.8f, 0.1f, 0.1f, 0.03f, LAITON);
        for (int s = -1; s <= 1; s += 2) {
            b.push().translate(s * 2.6f, 0, 0);
            for (int k = 0; k < 3; k++) {
                double a = Math.PI * 2 * k / 3;
                Salon.tube(b, new float[][]{p(0, 0, 0), p((float) Math.cos(a) * 1.15f, -1.45f, (float) Math.sin(a) * 1.15f)}, 0.035f, 3, LAITON, false);
            }
            Salon.tournee(b, 0, 0, new float[][]{{1.25f, -1.42f}, {1.05f, -1.62f}, {0, -1.72f}}, 12, LAITON, 4, 0.2f, 0.8f, true);
            b.pop();
        }
        b.pop();
        b.pop();
    }

    // =================================================================== rendu
    @Override
    protected void body(Pose p, DrawList out) {
        out.solid(p, body, 0);
    }

    @Override
    protected void animate(Scene s, CashierView v, Pose p, DrawList out) {
        float t = s.item ? -1 : s.since(v.lastTx);
        boolean tx = t >= 0 && t < 70;
        // lampes de l'enseigne : elles gresillent, s'allument franchement a chaque echange
        float k = s.item ? 1 : Ease.hash((int) (s.time / 3) + (int) (s.seed * 100)) > 0.94f ? 0.3f : 0.9f + 0.1f * (float) Math.sin(s.time * 1.3f);
        if (tx && t < 20) k = ((int) (t / 3)) % 2 == 0 ? 1.2f : 0.5f;
        out.solid(p, bulbs, Math.min(1f, k));
        out.solid(p, signFace, 0.55f * k);
        out.solid(p, roomBulb, 0.85f);
        if (!s.item) {
            for (float[] l : SIGN_LAMPS) out.billboard(p, Sprite.HALO, l[0], l[1], l[2], 2.6f, 0, 0xFFC880, 0.35f * k);
            out.billboard(p, Sprite.HALO, ROOM_LAMP[0], ROOM_LAMP[1], ROOM_LAMP[2], 3.0f, 0, 0xFFC880, 0.3f);
        }
        // piles de jetons derriere la vitre (la reserve du changeur)
        for (int i = 0; i < 5; i++) {
            chips.stackOf(p, out, 3 + (i * 3) % 7, i, 2.0f + i * 1.45f, TOP, 3.3f + (i % 2) * 1.6f);
        }
        // coffre-caisse : le couvercle se souleve pendant l'echange, une pile de pieces dedans
        float open = tx ? Ease.outBack(Math.min(1f, t / 7f), 1.4f) * (1 - Ease.inCubic(Ease.range(t, 48, 62))) : 0;
        p.push().translate(BOX[0], BOX[1] + 2.0f, BOX[2] - 1.95f).rotX(-72 * open);
        out.solid(p, lid, 0);
        p.pop();
        if (open > 0.05f) {
            for (int i = 0; i < 4; i++) chips.stackOf(p, out, 3 + i, (int) ((v.lastTxAmount + i) % 5), BOX[0] - 2.0f + i * 1.35f, BOX[1] + 0.3f, BOX[2]);
        }
        // passe-monnaie : le bac sort vers le joueur avec la monnaie, puis rentre
        float slide = tx ? Ease.inOutSine(Ease.range(t, 6, 18)) * (1 - Ease.inOutSine(Ease.range(t, 50, 64))) : 0;
        float tz = PZ + 0.2f + slide * 3.4f;
        p.push().translate((SLOT0 + SLOT1) / 2, TOP + 0.36f, tz);
        out.solid(p, tray, 0);
        if (tx && t > 4 && t < 60) chips.amount(p, out, v.lastTxAmount, 0, 0.12f, 0, 1.6f, 3);
        p.pop();
        if (s.item) return;
        if (tx && t > 10 && t < 58) {
            String amt = (v.lastTxType == 0 ? "+" : "-") + fmt(v.lastTxAmount);
            float a = Ease.range(t, 10, 16) * (1 - Ease.range(t, 50, 58));
            out.text(p, amt, (SLOT0 + SLOT1) / 2, TOP + 2.6f, tz, fit(amt, 1.0f, 8f, true), v.lastTxType == 0 ? GOLD_RGB : 0xFF8A6A, a,
                    DrawList.T_CENTER | DrawList.T_BOLD | DrawList.T_BILLBOARD | DrawList.T_OUTLINE, 0x140C04);
        }
        out.translucent(p, glass, 0xFFFFFF, 0.75f);
        // ardoise des taux, ecrite a la craie
        float bx = -8.2f, bz = PZ + 0.78f;
        out.text(p, I18n.get("heralizcasino.caisse.taux"), bx, 27.12f, bz, 0.66f, CHALK, 0.95f, DrawList.T_CENTER | DrawList.T_BOLD);
        for (int i = 0; i < Math.min(7, v.rates.length); i++) {
            String line = v.rates[i];
            out.text(p, line, bx, 25.88f - i * 0.94f, bz, fit(line, 0.52f, 9.2f, false), CHALK, 0.9f, DrawList.T_CENTER);
        }
        if (tx && t < 30) out.billboard(p, Sprite.GLINT, (SLOT0 + SLOT1) / 2, TOP + 1.2f, tz, 2.2f * (1 - t / 30f), s.time * 4, GOLD_RGB, 0.6f);
    }

    // =================================================================== camera
    @Override
    public void camera(CashierView v, Scene s, int mode, Shot out) {
        out.set(8, 24, 42, 6, 21, 8, 54);
    }

    // =================================================================== sons et particules
    @Override
    public void tickFx(Scene s, CashierView v, FxSink fx, Random r) {
        float t = s.since(v.lastTx);
        if (t >= 0 && t <= 70) {
            if (at(t, 0)) {
                fx.sound(Snd.BELL, 21.5f, TOP + 1, 13, 0.6f, 1.6f);
                fx.sound(Snd.SAFE, BOX[0], BOX[1] + 2, BOX[2], 0.45f, 1.4f);
            }
            if (at(t, 7)) fx.sound(Snd.LEVER, 8, TOP + 0.5f, PZ, 0.35f, 1.6f);
            if (at(t, 16)) fx.sound(Snd.COINS, 8, TOP + 1, PZ + 3.4f, 1f, 1f);
            if (at(t, 60)) fx.sound(Snd.LEVER, 8, TOP + 0.5f, PZ, 0.3f, 1.3f);
            if (t > 14 && t < 26 && ((int) t) % 3 == 0) {
                fx.particle(FxSink.SPARK, 8 + rnd(r, 2.5f), TOP + 0.8f, PZ + 3.4f + rnd(r, 1.2f), rnd(r, 0.05f), 0.15f, rnd(r, 0.05f), GOLD_RGB, 0.7f, 14);
            }
        }
        // l'ampoule qui gresille
        if (r.nextInt(500) == 0) fx.particle(FxSink.SPARK, SIGN_LAMPS[1][0], SIGN_LAMPS[1][1], SIGN_LAMPS[1][2], rnd(r, 0.04f), 0.04f, rnd(r, 0.04f), 0xFFE0A0, 0.3f, 8);
    }

    // =================================================================== vues
    @Override
    public CashierView newView() {
        return new CashierView();
    }

    @Override
    public CashierView demoView(float t) {
        CashierView v = newView();
        v.lastTx = DEMO_START + 10;
        v.lastTxAmount = 250;
        return v;
    }

    @Override
    public int demoLength() {
        return 80;
    }
}
