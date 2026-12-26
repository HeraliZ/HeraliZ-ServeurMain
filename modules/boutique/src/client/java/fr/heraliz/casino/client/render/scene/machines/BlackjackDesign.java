package fr.heraliz.casino.client.render.scene.machines;

import fr.heraliz.casino.client.render.mesh.Mat;
import fr.heraliz.casino.client.render.mesh.Mesh;
import fr.heraliz.casino.client.render.mesh.MeshBuilder;
import fr.heraliz.casino.client.render.mesh.Occlusion;
import fr.heraliz.casino.client.render.scene.DrawList;
import fr.heraliz.casino.client.render.scene.Ease;
import fr.heraliz.casino.client.render.scene.FxSink;
import fr.heraliz.casino.client.render.scene.Geo;
import fr.heraliz.casino.client.render.scene.MachineDesign;
import fr.heraliz.casino.client.render.scene.Pose;
import fr.heraliz.casino.client.render.scene.Scene;
import fr.heraliz.casino.registry.Snd;
import fr.heraliz.casino.client.render.scene.Sprite;
import fr.heraliz.casino.game.cards.BlackjackTable;
import fr.heraliz.casino.game.cards.Cards;

import java.util.Random;
import net.minecraft.client.resources.language.I18n;
import java.util.Locale;

import static fr.heraliz.casino.client.render.mesh.MeshBuilder.p;

/**
 * Table de blackjack du casino clandestin (24/12, refaite : feutre vert a filets dores, accoudoir de cuir capitonne a clous
 * de laiton, meuble d'acajou a panneaux en demi-lune, repose-pieds de laiton). Cote croupier : bac a jetons, sabot laque,
 * boite de defausse, plaque gravee et lampe d'atelier articulee. Les cartes 3D sortent du sabot en arc et se retournent ;
 * deux mains gantees de blanc flottent au-dessus de la table et accompagnent la distribution ; les jetons de la mise sont
 * ramasses ou payes au reglement.
 */
public final class BlackjackDesign extends MachineDesign<BlackjackView> {
    // ---- atlas : peint par outils/tables/blackjack.py (memes rectangles)
    public static final int[] R_FELT = {0, 0, 1024, 512};
    public static final int[] R_CARDS = {0, 512, 832, 384};
    public static final int[] R_CARD_BACK = {832, 512, 64, 96};
    public static final int[] R_SIGN = {896, 512, 128, 64};
    public static final int[] R_WHITE = {960, 576, 64, 64};
    public static final int[] R_EMAIL = {896, 640, 64, 64};
    public static final int[] R_DARK = {960, 640, 64, 64};
    public static final int[] R_SHOE = {896, 704, 128, 64};
    public static final int[] R_BULB = {832, 608, 64, 64};
    public static final int[] R_GLOVE = {832, 672, 64, 64};
    public static final int[] R_ACIER = {832, 736, 64, 64};
    public static final int[] R_PANNEAU = {896, 768, 128, 128};
    public static final int[] R_WOOD = {0, 896, 256, 128};
    public static final int[] R_CUIR = {256, 896, 256, 128};
    public static final int[] R_TUBE = {512, 896, 128, 128};
    public static final int[] R_LAITON = {640, 896, 128, 128};
    public static final int[] R_PLINTHE = {768, 896, 256, 128};

    private static final Mat FELT = Mats.fit(R_FELT), WOOD = Mats.tri(R_WOOD, 20), CUIR = Mats.tri(R_CUIR, 5), PANNEAU = Mats.tri(R_PANNEAU, 8);
    private static final Mat TUBE = Mats.tri(R_TUBE, 6), LAITON = Mats.tri(R_LAITON, 6), PLINTHE = Mats.tri(R_PLINTHE, 16), GLOVE = Mats.tri(R_GLOVE, 6);
    private static final Mat SHOE = Mats.tri(R_SHOE, 8), DARK = Mats.tri(R_DARK, 4), SIGN = Mats.fit(R_SIGN), BACK_CARD = Mats.fit(R_CARD_BACK);
    private static final Mat WHITE = Mats.fit(R_WHITE), BULB = Mats.fit(R_BULB), ACIER = Mats.tri(R_ACIER, 6), EMAIL = Mats.tri(R_EMAIL, 4);

    static final float TOP = 13.4f, BACK = -12.5f, TCX = 8f, RX = 22f, RZ = 26f;
    static final float CARD_W = 2.5f, CARD_H = 3.5f;
    static final float[] SHOE_MOUTH = {20.6f, TOP + 1.3f, -6.4f};
    /** Ampoule de la lampe d'atelier, au-dessus du coin gauche de la table, tournee vers le joueur. */
    static final float[] LAMP = {-5.2f, TOP + 11.4f, -7.4f};
    private static final float LAMPE_X = 0.62f, LAMPE_Z = 0.78f, LAMPE_PENCHE = 34;
    /** Plaque gravee : centre, au-dessus des piles de jetons. */
    private static final float PLAQUE_Y = TOP + 3.35f, PLAQUE_Z = BACK + 0.15f;
    static final int GOLD_RGB = 0xFFD36A, GREEN = 0x3DF5A0, CHALK = 0xEBCB84;

    private Mesh body = Mesh.EMPTY, signGlow = Mesh.EMPTY, glove = Mesh.EMPTY, gloveL = Mesh.EMPTY, bulb = Mesh.EMPTY;
    private CardMeshes cards;
    private ChipStacks chips;

    public BlackjackDesign() {
        super("blackjack", GREEN, GOLD_RGB);
        labelY = 25;
        itemScale = 0.26f;
    }

    /** Point du bord arrondi de la table (angle 0 = droite, pi/2 = face au joueur). */
    static float[] edge(double th, float grow) {
        return new float[]{TCX + (RX + grow) * (float) Math.cos(th), BACK + (RZ + grow) * (float) Math.sin(th)};
    }

    @Override
    protected void build() {
        MeshBuilder b = new MeshBuilder();
        // ---- bord arrondi, de droite a gauche en passant devant le joueur, en parts egales
        float[][] arc = new float[201][];
        for (int i = 0; i <= 200; i++) arc[i] = edge(Math.PI * i / 200, 0);
        int n = seg(24) * 2;
        float[][] bord = Salon.reparti(arc, n);
        // ---- plateau : chant d'acajou sous l'accoudoir, jonc de laiton, dos droit
        Salon.moulure(b, bord, new float[][]{{0.2f, TOP - 3.1f}, {1.12f, TOP - 2.9f}, {1.3f, TOP - 2.5f}, {1.3f, TOP - 0.1f}}, WOOD, 20, 0.92f, 0.55f, 1, false);
        Salon.moulure(b, bord, new float[][]{{1.28f, TOP - 2.42f}, {1.5f, TOP - 2.2f}, {1.28f, TOP - 1.98f}}, TUBE, -12, 0.58f, 1, 1, true);
        b.bevelBox(-14.6f, TOP - 3.1f, BACK - 0.6f, 30.6f, TOP + 0.12f, BACK, 0.12f, WOOD);
        // ---- meuble en demi-lune : socle d'acier peint, panneaux moulures, gorge sous le plateau
        float[][] meuble = new float[201][];
        for (int i = 0; i <= 200; i++) meuble[i] = edge(Math.PI * i / 200, -7.2f);
        int m = seg(21);
        meuble = Salon.reparti(meuble, m);
        float tour = Salon.longueurs(meuble)[m] / 7;
        int d0 = b.mark();
        Salon.moulure(b, meuble, new float[][]{{0.55f, 0}, {0.55f, 1.25f}, {0.3f, 1.55f}, {0, 1.55f}}, PLINTHE, 16, 1, 0, 1, false);
        Salon.moulure(b, meuble, new float[][]{{0, 1.5f}, {0, TOP - 3.6f}}, PANNEAU, tour, 1, 0, 1, false);
        Salon.moulure(b, meuble, new float[][]{{0, TOP - 3.7f}, {0.35f, TOP - 3.45f}, {0.95f, TOP - 2.95f}}, WOOD, 20, 0.4f, 0.2f, 1, true);
        // dos du meuble, cote croupier : quatre panneaux
        float xa = meuble[m][0], xb = meuble[0][0];
        for (int k = 0; k < 4; k++) {
            float x0 = xa + (xb - xa) * k / 4, x1 = xa + (xb - xa) * (k + 1) / 4;
            b.face(PANNEAU.asFit(), MeshBuilder.v(0, 0, -1), p(x1, 0, BACK), p(x0, 0, BACK), p(x0, TOP - 3, BACK), p(x1, TOP - 3, BACK));
        }
        Salon.degrade(b, d0, 0, 0.62f, TOP - 3);
        // ---- repose-pieds : tube de laiton sur cinq equerres
        float[][] pied = new float[101][];
        for (int i = 0; i <= 100; i++) pied[i] = edge(Math.toRadians(18 + 144 * i / 100.0), -4.1f);
        Salon.tube(b, Salon.auNiveau(Salon.reparti(pied, seg(32)), 2.7f), 0.42f, seg(8), TUBE, true);
        for (int k = 0; k < 5; k++) {
            double th = Math.toRadians(26 + 32 * k);
            float[] g = edge(th, -4.1f), q = edge(th, -7.1f);
            Salon.tube(b, new float[][]{p(g[0], 2.7f, g[1]), p(q[0], 2.7f, q[1])}, 0.24f, 6, TUBE, false);
        }
        // ---- accoudoir de cuir capitonne, jonc de laiton contre le feutre
        float[][] cuir = new float[201][];
        float[][] jonc = new float[201][];
        for (int i = 0; i <= 200; i++) {
            cuir[i] = edge(Math.PI * i / 200, 0.72f);
            jonc[i] = edge(Math.PI * i / 200, -0.5f);
        }
        Salon.accoudoir(b, cuir, TOP + 0.62f, 1.3f, 0.72f, 17, detail < 1 ? 2 : 3, seg(12), CUIR, true);
        Salon.tube(b, Salon.auNiveau(Salon.reparti(jonc, n), TOP + 0.12f), 0.17f, detail < 1 ? 4 : 6, TUBE, true);
        // ---- cote croupier : bac a jetons gaine de noir, separateurs de laiton
        b.bevelBox(0.6f, TOP, BACK + 0.35f, 15.4f, TOP + 0.5f, BACK + 3.25f, 0.12f, WOOD, new Mat[]{null, null, null, DARK, null, null}, MeshBuilder.SKIP_NY);
        for (int k = 0; k <= 8; k++) {
            float x = 8 + (k - 4) * 1.76f;
            b.box6(x - 0.06f, TOP + 0.5f, BACK + 0.55f, x + 0.06f, TOP + 0.95f, BACK + 3.05f, LAITON, LAITON, null, LAITON, null, LAITON);
        }
        // plaque gravee sur deux montants
        for (float x : new float[]{5.2f, 10.8f}) {
            b.push().translate(x, TOP, PLAQUE_Z - 0.1f);
            b.cylinder(0.14f, 0, PLAQUE_Y - TOP, 6, TUBE, null, null);
            b.pop();
        }
        b.push().translate(8, PLAQUE_Y, PLAQUE_Z).rotateX(-14);
        b.bevelBox(-4.1f, -1.0f, -0.16f, 4.1f, 1.0f, 0.16f, 0.07f, LAITON, new Mat[]{null, null, null, null, null, SIGN}, 0);
        b.pop();
        // sabot laque : flancs, dessus en pente, carte prete a sortir, filets de laiton
        b.push().translate(21.2f, TOP, -8.6f).rotateY(-20);
        float[][] sabot = {{-2.7f, 0}, {-2.7f, 2.75f}, {-2.4f, 3.0f}, {1.5f, 1.95f}, {2.35f, 1.0f}, {2.5f, 0}};
        b.extrudeProfileX(sabot, -1.65f, 1.65f, SHOE);
        b.profileCapX(sabot, -1.65f, false, SHOE);
        b.profileCapX(sabot, 1.65f, true, SHOE);
        float[] pente = {0, 0.745f, 0.667f};
        b.poly(new float[][]{p(-1.2f, 1.02f, 2.40f), p(1.2f, 1.02f, 2.40f), p(1.2f, 1.93f, 1.58f), p(-1.2f, 1.93f, 1.58f)},
                new float[][]{{BACK_CARD.u(0), BACK_CARD.v(1)}, {BACK_CARD.u(1), BACK_CARD.v(1)}, {BACK_CARD.u(1), BACK_CARD.v(0.62f)}, {BACK_CARD.u(0), BACK_CARD.v(0.62f)}}, null, pente);
        for (int k = -1; k <= 1; k += 2) {
            b.push().translate(k * 1.5f, 0, 0);
            b.extrudeProfileX(new float[][]{{-2.72f, 0}, {-2.72f, 2.77f}, {-2.4f, 3.04f}, {1.52f, 1.99f}, {2.39f, 1.02f}, {2.54f, 0}}, -0.16f, 0.16f, LAITON);
            b.pop();
        }
        b.box6(-1.2f, 0.12f, 2.4f, 1.2f, 0.95f, 2.52f, WHITE, WHITE, null, WHITE, null, WHITE);
        b.pop();
        // boite de defausse : cuvette laquee, cartes deja jouees
        b.push().translate(-5.3f, TOP, -8.8f).rotateY(8);
        b.bevelBox(-1.75f, 0, -2.25f, 1.75f, 0.3f, 2.25f, 0.08f, SHOE, null, MeshBuilder.SKIP_NY);
        for (int k = -1; k <= 1; k += 2) b.bevelBox(k * 1.62f - 0.13f, 0.3f, -2.2f, k * 1.62f + 0.13f, 1.9f, 0.9f, 0.05f, SHOE, null, MeshBuilder.SKIP_NY);
        b.bevelBox(-1.5f, 0.3f, -2.22f, 1.5f, 1.9f, -1.96f, 0.05f, SHOE, null, MeshBuilder.SKIP_NY);
        b.box6(-1.25f, 0.3f, -1.85f, 1.25f, 1.05f, 1.65f, WHITE, WHITE, null, BACK_CARD, null, WHITE);
        b.pop();
        // ---- lampe d'atelier articulee
        Salon.lampe(b, -11.2f, TOP, -10.2f, 9.6f, LAMP, LAMPE_X, LAMPE_Z, LAMPE_PENCHE, seg(16), ACIER, TUBE, EMAIL, LAITON);
        Occlusion.bake(b, 0.5f, 3.5f, 0.38f, 0f);
        // ---- feutre : pose apres l'ombrage (ses ombres sont peintes)
        float[] c = {8, TOP, BACK + 9};
        for (int i = 0; i < n; i++) {
            float[][] t = {c, p(bord[i][0], TOP, bord[i][1]), p(bord[i + 1][0], TOP, bord[i + 1][1])};
            float[][] uv = new float[3][];
            for (int k = 0; k < 3; k++) uv[k] = new float[]{FELT.u((t[k][0] - TCX + RX) / (2 * RX)), FELT.v((t[k][2] - BACK) / RZ)};
            b.poly(t, uv, null, MeshBuilder.v(0, 1, 0));
        }
        float[] g = bord[n], d = bord[0];
        b.poly(new float[][]{c, p(g[0], TOP, g[1]), p(d[0], TOP, d[1])}, new float[][]{{FELT.u(0.5f), FELT.v(9 / RZ)}, {FELT.u(0), FELT.v(0)}, {FELT.u(1), FELT.v(0)}}, null,
                MeshBuilder.v(0, 1, 0));
        body = b.build();

        MeshBuilder sg = new MeshBuilder();
        sg.push().translate(8, PLAQUE_Y, PLAQUE_Z).rotateX(-14).translate(0, 0, 0.17f);
        sg.decalZ(SIGN, 0, 0, 0, 8.0f, 1.9f);
        sg.pop();
        signGlow = sg.build();
        MeshBuilder bu = new MeshBuilder();
        Salon.lampeAllumee(bu, LAMP, LAMPE_X, LAMPE_Z, LAMPE_PENCHE, seg(12), BULB);
        bulb = bu.build();

        cards = new CardMeshes(R_CARDS, BACK_CARD, WHITE, CARD_W, CARD_H);
        chips = new ChipStacks(0.95f, 0.26f, seg(18));
        glove = glove(false);
        gloveL = glove(true);
    }

    /** Main gantee de blanc (paume vers le bas, doigts vers -Z), poignet de chemise, manche noire et bouton de laiton. */
    private Mesh glove(boolean left) {
        MeshBuilder b = new MeshBuilder();
        float sx = left ? -1 : 1;
        b.push().translate(0, 0, 0.1f);
        b.blob(1.02f, 0.42f, 1.12f, 0.78f, 0, 1, 1, seg(12), GLOVE);
        b.pop();
        for (int k = 0; k < 4; k++) {
            float x = (-0.72f + k * 0.48f) * sx, ecart = (k - 1.5f) * 0.10f * sx, len = k == 1 ? 1.62f : k == 2 ? 1.72f : k == 0 ? 1.28f : 1.48f;
            b.tube(new float[][]{p(x, 0.06f, -0.75f), p(x + ecart * 0.5f, 0.12f, -0.8f - len * 0.42f), p(x + ecart, -0.02f, -0.8f - len * 0.78f), p(x + ecart * 1.2f, -0.24f, -0.8f - len)},
                    new float[]{0.25f, 0.235f, 0.215f, 0.12f}, seg(7), GLOVE, false, true, 0, false);
        }
        b.tube(new float[][]{p(0.72f * sx, -0.02f, 0.45f), p(1.18f * sx, -0.06f, -0.12f), p(1.36f * sx, -0.16f, -0.72f), p(1.38f * sx, -0.26f, -1.05f)},
                new float[]{0.30f, 0.27f, 0.23f, 0.13f}, seg(7), GLOVE, false, true, 0, false);
        b.push().translate(0, 0.02f, 1.05f).rotateX(90).scale(1, 1, 0.78f);
        b.cylinder(0.80f, -0.25f, 0.42f, seg(12), GLOVE, null, GLOVE);
        b.cylinder(0.96f, 0.3f, 1.95f, seg(12), SHOE, DARK, SHOE);
        b.pop();
        b.push().translate(0.55f * sx, 0.62f, 1.75f);
        b.rivet(0.16f, 0.1f, LAITON);
        b.pop();
        return b.build();
    }

    // =================================================================== positions
    /** Position (x, z) de la carte i de la main h du joueur. */
    static float[] playerCard(BlackjackTable t, int h, int i) {
        float base = t.handCount == 1 ? 6.4f : (h == 0 ? 1.8f : 12.2f);
        return new float[]{base + i * 1.15f, 4.8f - i * 0.75f};
    }

    static float[] dealerCard(int i) {
        return new float[]{4.6f + i * 2.05f, -4.6f};
    }

    static float[] betPos(BlackjackTable t, int h) {
        float x = t.handCount == 1 ? 8f : (h == 0 ? 3.6f : 12.4f);
        return new float[]{x, 9.4f};
    }

    // =================================================================== rendu
    @Override
    protected void body(Pose p, DrawList out) {
        out.solid(p, body, 0);
        // jetons du bac (decor) : ils ne bougent jamais, ils sont figes avec le meuble
        for (int k = 0; k < 8; k++) chips.stackOf(p, out, 3 + (k * 5) % 6, KINDS[k], 8 + (k - 3.5f) * 1.76f, TOP + 0.5f, BACK + 1.8f);
    }

    /** Valeurs du bac a jetons, de gauche a droite. */
    private static final int[] KINDS = {0, 1, 2, 3, 4, 3, 2, 1};

    @Override
    protected void animate(Scene s, BlackjackView v, Pose p, DrawList out) {
        // lampe : elle vacille de temps en temps ; la plaque du croupier luit faiblement dessous
        float lampK = s.item ? 1 : Ease.hash((int) (s.time / 3) + (int) (s.seed * 100)) > 0.95f ? 0.35f : 0.92f + 0.08f * (float) Math.sin(s.time * 1.1f);
        out.solid(p, bulb, lampK);
        out.solid(p, signGlow, 0.3f * lampK);
        if (!s.item) out.billboard(p, Sprite.HALO, LAMP[0], LAMP[1], LAMP[2], 3.2f, 0, 0xFFC880, 0.32f * lampK);
        BlackjackTable t = v.table;
        long now = s.tick;
        float fnow = now + s.partial;
        float[] glovePos = null;
        if (!s.item) {
            double bp = t.rules().blackjackPays;
            String pays = Math.abs(bp - 1.5) < 0.01 ? I18n.get("heralizcasino.bj.contre", "3", "2") : Math.abs(bp - 1.2) < 0.01 ? I18n.get("heralizcasino.bj.contre", "6", "5")
                    : Math.abs(bp - 1.0) < 0.01 ? I18n.get("heralizcasino.bj.contre", "1", "1") : "x" + bp;
            flatText(p, out, I18n.get("heralizcasino.bj.paie", pays), 8f, -1.3f, 0.95f, CHALK, 22f, false);
            flatText(p, out, I18n.get(t.rules().dealerHitsSoft17 ? "screen.heralizcasino.bj.h17" : "screen.heralizcasino.bj.s17").toUpperCase(Locale.ROOT), 8f, 0.3f, 0.62f,
                    0xD9D2BE, 22f, false);
        }
        if (!s.item && t.phase != BlackjackTable.IDLE) {
            // ---- cartes du joueur
            for (int h = 0; h < t.handCount; h++) {
                for (int i = 0; i < t.handSize[h]; i++) {
                    float[] c = playerCard(t, h, i);
                    float[] gp = card(s, p, out, t.hands[h][i], t.handTicks[h][i], c[0], TOP + 0.09f + i * 0.06f, c[1], 8, false, Long.MIN_VALUE);
                    if (gp != null) glovePos = gp;
                }
            }
            // ---- cartes du croupier (carte cachee retournee au moment voulu)
            for (int i = 0; i < t.dealerSize; i++) {
                float[] c = dealerCard(i);
                int card = t.dealer[i];
                // (chaque carte un peu au-dessus de la precedente, comme chez le joueur : a plat, leurs bords scintillaient)
                float[] gp = card(s, p, out, card, t.dealerTicks[i], c[0], TOP + 0.09f + i * 0.06f, c[1], 8, i == 1, t.revealTick);
                if (gp != null) glovePos = gp;
            }
            // ---- mises (jetons) : ramassees ou payees au reglement
            boolean settled = now >= t.settleTick;
            for (int h = 0; h < t.handCount; h++) {
                float[] bp = betPos(t, h);
                long bet = t.bets[h];
                if (!settled) {
                    chips.amount(p, out, bet, bp[0], TOP + 0.1f, bp[1], 2.1f, 3);
                } else {
                    float k = Ease.inOutSine(Ease.range(fnow, t.settleTick, t.settleTick + 14));
                    int res = t.results[h];
                    if (res == BlackjackTable.R_LOSE || res == BlackjackTable.R_BUST) {
                        // la banque ramasse la mise
                        float x = Ease.lerp(bp[0], 8f, k), z = Ease.lerp(bp[1], BACK + 1.8f, k), y = TOP + 0.1f + 3f * Ease.bell(k, 0, 1);
                        if (k < 1) chips.amount(p, out, bet, x, y, z, 2.1f, 3);
                    } else {
                        chips.amount(p, out, bet, bp[0], TOP + 0.1f, bp[1], 2.1f, 3);
                        long gain = t.payouts[h] - bet;
                        if (gain > 0) {
                            float x = Ease.lerp(8f, bp[0] + 0.4f, k), z = Ease.lerp(BACK + 1.8f, bp[1] - 2.4f, k), y = TOP + 0.1f + 3f * Ease.bell(k, 0, 1);
                            chips.amount(p, out, gain, x, y, z, 2.1f, 3);
                        }
                    }
                }
            }
            // ---- totaux et resultats (a plat sur le tapis, a gauche des cartes)
            for (int h = 0; h < t.handCount; h++) {
                int landed = landedCount(t.hands[h], t.handTicks[h], t.handSize[h], now);
                if (landed == 0) continue;
                int total = Cards.total(t.hands[h], landed);
                float[] c = playerCard(t, h, 0);
                // toujours le total en chiffres, en rouge au-dessus de 21 : le resultat s'annonce en haut de l'ecran
                String txt = landed == 2 && total == 21 && t.handCount == 1 ? "BLACKJACK" : String.valueOf(total);
                int col = total > 21 ? 0xFF5A5A : (t.active == h && t.phase == BlackjackTable.PLAYER && t.handCount > 1 ? GOLD_RGB : 0xFFFFFF);
                cote(p, out, txt, c[0] - 1.75f, c[1] - 0.2f, 1.1f, col, 3.7f);
                // mains partagees : l'annonce ne dit que la somme, chaque main garde son resultat
                if (settled && t.handCount > 1) {
                    String res = switch (t.results[h]) {
                        case BlackjackTable.R_WIN -> I18n.get("heralizcasino.bj.gagne");
                        case BlackjackTable.R_BLACKJACK -> "BLACKJACK !";
                        case BlackjackTable.R_PUSH -> I18n.get("heralizcasino.bj.egalite");
                        default -> I18n.get("heralizcasino.bj.perdu");
                    };
                    int rc = t.results[h] == BlackjackTable.R_WIN || t.results[h] == BlackjackTable.R_BLACKJACK ? GOLD_RGB
                            : t.results[h] == BlackjackTable.R_PUSH ? 0xCFE8FF : 0xFF6A6A;
                    cote(p, out, res, c[0] - 1.75f, c[1] + 1.45f, 1.1f, rc, t.handCount == 1 ? 9f : 3.7f);
                }
            }
            int dl = 0;
            for (int i = 0; i < t.dealerSize; i++) if (t.dealerTicks[i] <= now && (i != 1 || now >= t.revealTick + 3)) dl++;
            if (dl > 0) {
                int[] shown = new int[dl];
                int k = 0;
                for (int i = 0; i < t.dealerSize && k < dl; i++) if (t.dealerTicks[i] <= now && (i != 1 || now >= t.revealTick + 3)) shown[k++] = t.dealer[i];
                int total = Cards.total(shown, dl);
                cote(p, out, String.valueOf(total), 2.8f, -4.6f, 1.1f, total > 21 ? 0xFF5A5A : 0xCFE8FF, 7.5f);
            }
            if (settled && t.totalPayout() > t.totalBet()) {
                out.billboard(p, Sprite.FLARE, 8, TOP + 2, 7, 6f * (1 - Ease.range(fnow, t.settleTick + 20, t.settleTick + 60)), s.time * 2, GOLD_RGB, 0.3f);
            }
        }
        // ---- gants du croupier : modeles doigts vers -Z, retournes pour que les doigts pointent vers le joueur (et
        // un peu vers le milieu de la table) ; celui de droite suit la carte distribuee
        float bob = (float) Math.sin(s.time * 0.08f) * 0.3f;
        float[] rest = {16.5f, TOP + 3.2f + bob, -7.5f};
        float[] g = glovePos != null ? glovePos : rest;
        p.push().translate(g[0], g[1], g[2]).rotY(glovePos != null ? 155 : 165).rotX(glovePos != null ? -8 : 0);
        out.solid(p, glove, 0);
        p.pop();
        p.push().translate(-0.5f, TOP + 3.0f - bob, -7.8f).rotY(195);
        out.solid(p, gloveL, 0);
        p.pop();
    }

    /** Nombre de cartes deja posees. */
    static int landedCount(int[] hand, long[] ticks, int n, long now) {
        int k = 0;
        for (int i = 0; i < n; i++) if (ticks[i] <= now) k++;
        return k;
    }

    /** Total ou resultat d'une main, a plat a gauche de ses cartes : il finit en x (jamais sur les cartes, quelle que soit la langue). */
    private static void cote(Pose p, DrawList out, String s, float x, float z, float size, int rgb, float maxW) {
        p.push().translate(x, TOP + 0.12f, z).rotX(-90);
        out.text(p, s, 0, 0, 0, fit(s, size, maxW, true), rgb, 1f, DrawList.T_RIGHT | DrawList.T_BOLD | DrawList.T_OUTLINE, 0x05140C);
        p.pop();
    }

    /** Texte a plat sur le tapis, lisible depuis la place du joueur. */

    private static void flatText(Pose p, DrawList out, String s, float x, float z, float size, int rgb, float maxW, boolean outline) {
        p.push().translate(x, TOP + 0.12f, z).rotX(-90);
        out.text(p, s, 0, 0, 0, fit(s, size, maxW, true), rgb, 1f, DrawList.T_CENTER | DrawList.T_BOLD | (outline ? DrawList.T_OUTLINE : 0), 0x05140C);
        p.pop();
    }

    /**
     * Dessine une carte distribuee : vol depuis le sabot pendant "flight" ticks avant "land", retournement a
     * "reveal" pour la carte cachee.
     * @return position du gant qui l'accompagne si la carte est en vol, sinon null
     */
    private float[] card(Scene s, Pose p, DrawList out, int card, long land, float x, float y, float z, int flight, boolean hole, long reveal) {
        float t = s.since(land);
        if (t < -flight) return null;
        float[] glovePos = null;
        float px = x, py = y, pz = z, flip = 0, yaw = 0;
        if (t < 0) {
            float e = Ease.outCubic((t + flight) / flight);
            px = Ease.lerp(SHOE_MOUTH[0], x, e);
            pz = Ease.lerp(SHOE_MOUTH[2], z, e);
            py = Ease.lerp(SHOE_MOUTH[1], y, e) + 2.2f * (float) Math.sin(Math.PI * e);
            flip = hole ? 180 : 180 * (1 - e);
            yaw = 25 * (1 - e);
            glovePos = new float[]{px + 0.8f, py + 1.4f, pz + 1.2f};
        } else if (hole) {
            float r = s.since(reveal);
            flip = r < 0 ? 180 : 180 * (1 - Ease.inOutSine(Math.min(1, r / 6f)));
            if (r >= 0 && r < 6) py += 1.2f * Ease.bell(r, 0, 6);
        }
        p.push().translate(px, py, pz).rotY(yaw).rotZ(flip);
        out.solid(p, cards.get(card < 0 ? -1 : card), 0);
        p.pop();
        return glovePos;
    }

    // =================================================================== camera
    @Override
    public void camera(BlackjackView v, Scene s, int mode, Shot out) {
        // place du joueur : on voit ses cartes, celles du croupier et les totaux poses sur le tapis
        out.set(TCX, TOP + 22.5f, 30, TCX, TOP, -1, 52);
    }
    // =================================================================== sons et particules
    @Override
    public void tickFx(Scene s, BlackjackView v, FxSink fx, Random r) {
        BlackjackTable t = v.table;
        if (t.phase == BlackjackTable.IDLE) return;
        long now = s.tick;
        for (int h = 0; h < t.handCount; h++) {
            for (int i = 0; i < t.handSize[h]; i++) {
                if (t.handTicks[h][i] - 8 == now) fx.sound(Snd.CARD_DEAL, SHOE_MOUTH[0], SHOE_MOUTH[1], SHOE_MOUTH[2], 0.8f, 0.9f + r.nextFloat() * 0.2f);
                if (t.handTicks[h][i] == now) {
                    float[] c = playerCard(t, h, i);
                    fx.sound(Snd.CARD_FLIP, c[0], TOP, c[1], 0.6f, 1.1f);
                }
            }
        }
        for (int i = 0; i < t.dealerSize; i++) {
            if (t.dealerTicks[i] - 8 == now) fx.sound(Snd.CARD_DEAL, SHOE_MOUTH[0], SHOE_MOUTH[1], SHOE_MOUTH[2], 0.8f, 0.9f + r.nextFloat() * 0.2f);
        }
        if (t.revealTick == now) {
            float[] c = dealerCard(1);
            fx.sound(Snd.CARD_FLIP, c[0], TOP, c[1], 0.9f, 0.9f);
        }
        if (t.settleTick == now) {
            long pay = t.totalPayout(), bet = t.totalBet();
            if (pay > bet) {
                fx.sound(t.results[0] == BlackjackTable.R_BLACKJACK ? Snd.WIN_BIG : Snd.WIN_SMALL, 8, TOP + 2, 8, 1f, 1f);
                fx.sound(Snd.COINS, 8, TOP, 8, 0.8f, 1f);
                burst(fx, r, 8, TOP + 1.5f, 8, GOLD_RGB, GREEN, 22, 0.9f, 1.1f);
            } else if (pay == bet) {
                fx.sound(Snd.CHIP, 8, TOP, 8, 0.8f, 1f);
            } else {
                fx.sound(Snd.LOSE, 8, TOP, 8, 0.7f, 1f);
            }
        }
        if (t.settleTick + 4 == now) fx.sound(Snd.CHIP, 8, TOP, 4, 0.6f, 1.2f);
    }

    // =================================================================== vues
    @Override
    public BlackjackView newView() {
        return new BlackjackView();
    }

    @Override
    public BlackjackView demoView(float t) {
        BlackjackView v = new BlackjackView();
        BlackjackTable tb = v.table;
        // joueur 10 + 6, tire un 4 (20) et reste ; le croupier (6 + Dame) tire un 9 et saute
        int[] deck = {9, 18, 31, 50, 3, 21};
        final int[] k = {0};
        tb.start(100, DEMO_START, () -> deck[k[0]++ % deck.length]);
        tb.hit(DEMO_START + 45, () -> deck[k[0]++ % deck.length]);
        tb.stand(DEMO_START + 60, () -> deck[k[0]++ % deck.length]);
        return v;
    }

    @Override
    public int demoLength() {
        return 150;
    }
}
