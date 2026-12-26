package fr.heraliz.casino.client.render.scene.machines;

import fr.heraliz.casino.client.render.mesh.Mat;
import fr.heraliz.casino.client.render.mesh.Mesh;
import fr.heraliz.casino.client.render.mesh.MeshBuilder;
import fr.heraliz.casino.client.render.mesh.Occlusion;
import fr.heraliz.casino.client.render.scene.DrawList;
import fr.heraliz.casino.client.render.scene.Ease;
import fr.heraliz.casino.client.render.scene.MachineDesign;
import fr.heraliz.casino.client.render.scene.Pose;
import fr.heraliz.casino.client.render.scene.Scene;
import fr.heraliz.casino.client.render.scene.Sprite;

import static fr.heraliz.casino.client.render.mesh.MeshBuilder.p;
import static fr.heraliz.casino.client.render.mesh.MeshBuilder.v;

/**
 * Distributeur de capsules (« ATM », 27/10, demande du proprietaire ; refait le 24/12 avec le reste du casino) : caisson laque
 * bleu nuit a joncs de laiton, facade d'inox brosse, ecran vert sous une visiere, quatre boutons de chaque cote ; console avec
 * le clavier et, a droite, l'entonnoir de depot ; bouche de retrait et son bac de laiton ; porte de service en bas ; caisson
 * lumineux « ATM » sur le dessus. Un bloc de large, deux de haut.
 * <p>Textures : moitie basse de l'atlas du guichet (outils/tables/guichet.py). L'ecran montre le solde du compte de capsules
 * du joueur qui regarde (chacun voit le sien).
 */
public final class AtmDesign extends MachineDesign<AtmView> {
    // ---- atlas du guichet, moitie basse
    static final int[] R_PAINT = {0, 512, 256, 256}, R_FASCIA = {256, 512, 256, 256}, R_SCREEN = {512, 512, 256, 192};
    static final int[] R_KEYPAD = {768, 512, 128, 128}, R_DARK = {896, 512, 128, 128}, R_IN = {768, 640, 128, 64}, R_OUT = {896, 640, 128, 64};
    static final int[] R_CAP10 = {512, 704, 64, 64}, R_CAP5 = {576, 704, 64, 64}, R_CAP1 = {640, 704, 64, 64}, R_CRIMP = {704, 704, 64, 64};
    static final int[] R_SIGN = {0, 768, 512, 128}, R_SIDE = {512, 768, 512, 128}, R_LED = {0, 896, 64, 64}, R_GLASS = {64, 896, 128, 128};
    // ---- atlas du guichet, moitie haute (memes zones que CashierDesign)
    static final int[] R_LAITON = {0, 256, 128, 128}, R_TUBE = {128, 256, 128, 128}, R_ACIER = {256, 256, 128, 128}, R_PLINTHE = {384, 256, 128, 128};

    private static Mat tri(int[] r, float world) {
        return Mat.tri(r[0], r[1], r[2], r[3], world);
    }

    private static Mat fit(int[] r) {
        return Mat.fit(r[0], r[1], r[2], r[3]);
    }

    private static final Mat PAINT = tri(R_PAINT, 16), FASCIA = tri(R_FASCIA, 12), SCREEN = fit(R_SCREEN), KEYPAD = fit(R_KEYPAD);
    private static final Mat DARK = tri(R_DARK, 6), IN = fit(R_IN), OUT = fit(R_OUT), CRIMP = tri(R_CRIMP, 2), SIGN = fit(R_SIGN);
    private static final Mat SIDE = fit(R_SIDE), LED = fit(R_LED), GLASS = fit(R_GLASS);
    private static final Mat LAITON = tri(R_LAITON, 6), TUBE = tri(R_TUBE, 6), ACIER = tri(R_ACIER, 8), PLINTHE = tri(R_PLINTHE, 12);
    private static final Mat[] CAPS = {fit(R_CAP1), fit(R_CAP5), fit(R_CAP10)};

    /** Caisson : flancs, arriere, facade du bas, haut du bas de caisse (console), facade du haut, haut. */
    static final float X0 = 1.4f, X1 = 12.2f, CX = (X0 + X1) / 2, Z0 = 3.0f, ZF = 12.6f, CON_Y0 = 15.0f, CON_Y1 = 16.6f, CON_Z1 = ZF + 2.8f;
    static final float UP_Y1 = 27.4f, UP_ZF = 11.4f;
    /** Ecran : centre, inclinaison vers le haut (degres), demi-largeur et demi-hauteur de l'image (4:3). */
    static final float SCR_Y = 22.0f, SCR_TILT = -8f, SCR_W = 3.6f, SCR_H = 2.7f;
    /** Bouche de retrait et son bac ; entonnoir de depot. */
    static final float MOUTH_X0 = CX - 3.0f, MOUTH_X1 = CX + 3.0f, MOUTH_Y0 = 9.0f, MOUTH_Y1 = 11.0f, TRAY_Y = 8.3f;
    static final float[] FUNNEL = {10.5f, CON_Y1 + 0.4f, 13.6f};
    /** Clavier (centre x, z ; hauteur ; inclinaison vers le joueur) : ses quatre rangees se voient sous la facade de l'ecran. */
    static final float[] KEY = {4.6f, 13.15f};
    static final float KEY_Y = CON_Y1 + 0.38f, KEY_INCL = 10;
    static final float[] SIGN_C = {CX, 29.8f, 9.45f};
    static final float[] LED_C = {11.5f, 15.8f, CON_Z1 + 0.10f};
    static final int SCREEN_RGB = 0x6CFF9A, SIGN_RGB = 0x5A9BFF, GOLD_RGB = 0xFFD36A;

    private Mesh body = Mesh.EMPTY, lit = Mesh.EMPTY, glass = Mesh.EMPTY;
    private final Mesh[] caps = new Mesh[3];

    public AtmDesign() {
        super("atm", "caisse", SCREEN_RGB, GOLD_RGB);
        labelY = 36;
        itemScale = 0.4f;
    }

    @Override
    protected void build() {
        MeshBuilder b = new MeshBuilder();
        // ---- socle et caisson du bas (laque bleu nuit), joncs de laiton
        b.bevelBox(X0 - 0.5f, 0, Z0 - 0.4f, X1 + 0.5f, 1.6f, ZF + 0.6f, 0.2f, PLINTHE, null, MeshBuilder.SKIP_NY);
        b.bevelBox(X0, 1.5f, Z0, X1, CON_Y0, ZF, 0.35f, PAINT);
        ceinture(b, X0, Z0, X1, ZF, 1.6f, 0.28f);
        ceinture(b, X0, Z0, X1, ZF, CON_Y0 - 0.3f, 0.3f);
        // porte de service : filet de laiton, serrure
        cadre(b, X0 + 0.9f, 2.7f, X1 - 0.9f, 6.5f, ZF + 0.03f, 0.13f);
        b.push().translate(X1 - 1.9f, 4.6f, ZF).rotateX(90);
        b.cylinder(0.36f, 0, 0.14f, 12, LAITON, null, LAITON);
        b.cylinder(0.12f, 0.14f, 0.16f, 6, DARK, null, DARK);
        b.pop();
        // ---- facade de la bouche de retrait (inox), bouche noire, levre et bac de laiton
        b.bevelBox(X0 + 0.7f, 7.0f, ZF - 0.05f, X1 - 0.7f, CON_Y0 - 0.45f, ZF + 0.3f, 0.12f, FASCIA);
        b.bevelBox(MOUTH_X0, MOUTH_Y0, ZF + 0.18f, MOUTH_X1, MOUTH_Y1, ZF + 0.33f, 0.04f, DARK);
        b.bevelBox(MOUTH_X0 - 0.35f, MOUTH_Y1, ZF + 0.25f, MOUTH_X1 + 0.35f, MOUTH_Y1 + 0.4f, ZF + 0.75f, 0.1f, LAITON);
        b.bevelBox(MOUTH_X0 - 0.35f, MOUTH_Y0 - 0.4f, ZF + 0.25f, MOUTH_X1 + 0.35f, MOUTH_Y0, ZF + 0.6f, 0.06f, LAITON);
        tray(b);
        b.push().translate(CX, 12.75f, ZF + 0.32f);
        b.decalZ(OUT, 0, 0, 0, 4.0f, 2.0f);
        b.pop();
        // ---- console : clavier a gauche, entonnoir de depot a droite
        b.bevelBox(X0 - 0.2f, CON_Y0, Z0 + 0.5f, X1 + 0.2f, CON_Y1, CON_Z1, 0.3f, FASCIA);
        b.push().translate(KEY[0], KEY_Y, KEY[1]).rotateX(KEY_INCL);
        b.bevelBox(-2.0f, -1.2f, -2.0f, 2.0f, 0.05f, 1.9f, 0.05f, FASCIA, null, MeshBuilder.SKIP_NY);
        b.bevelBox(-2.1f, 0.02f, -2.1f, 2.1f, 0.3f, 2.1f, 0.12f, LAITON);
        b.bevelBox(-1.75f, 0.3f, -1.75f, 1.75f, 0.42f, 1.75f, 0.03f, DARK);
        b.pop();
        Salon.tournee(b, FUNNEL[0], FUNNEL[2], new float[][]{{0.95f, CON_Y1}, {0.9f, CON_Y1 + 0.2f}, {0.55f, FUNNEL[1]}, {0.6f, FUNNEL[1] + 0.25f}, {1.3f, FUNNEL[1] + 0.84f}, {1.45f, FUNNEL[1] + 0.93f},
                {1.43f, FUNNEL[1] + 1.05f}, {1.3f, FUNNEL[1] + 1.02f}}, 18, TUBE, 2, 0.1f, 0.9f, true);
        Salon.tournee(b, FUNNEL[0], FUNNEL[2], new float[][]{{1.3f, FUNNEL[1] + 1.02f}, {1.2f, FUNNEL[1] + 0.86f}, {0.48f, FUNNEL[1] + 0.3f}, {0.4f, FUNNEL[1] + 0.03f}}, 18, DARK, 2, 0, 1, true);
        b.push().translate(9.65f, 15.8f, CON_Z1 + 0.02f);
        b.decalZ(IN, 0, 0, 0, 2.7f, 1.35f);
        b.pop();
        b.bevelBox(LED_C[0] - 0.42f, LED_C[1] - 0.42f, CON_Z1 - 0.1f, LED_C[0] + 0.42f, LED_C[1] + 0.42f, CON_Z1 + 0.07f, 0.06f, DARK);
        // ---- caisson du haut : ecran sous sa visiere, quatre boutons de chaque cote
        b.bevelBox(X0, CON_Y1, Z0, X1, UP_Y1, UP_ZF, 0.35f, PAINT);
        ceinture(b, X0, Z0, X1, UP_ZF, UP_Y1 - 0.75f, 0.3f);
        b.push().translate(CX, SCR_Y, UP_ZF).rotateX(SCR_TILT);
        b.bevelBox(-4.9f, -4.0f, -0.2f, 4.9f, 4.0f, 0.6f, 0.15f, FASCIA);
        b.bevelBox(-SCR_W - 0.4f, -SCR_H - 0.4f, 0.5f, SCR_W + 0.4f, SCR_H + 0.4f, 0.66f, 0.05f, LAITON, new Mat[]{null, null, null, null, null, DARK}, MeshBuilder.SKIP_NZ);
        for (int s = -1; s <= 1; s += 2) {
            for (int k = 0; k < 4; k++) {
                float y = -2.3f + k * 1.5f, x = s * 4.45f;
                b.bevelBox(x - 0.28f, y - 0.4f, 0.55f, x + 0.28f, y + 0.4f, 0.85f, 0.1f, LAITON, null, MeshBuilder.SKIP_NZ);
            }
            // joues de la visiere
            b.bevelBox(s > 0 ? 4.8f : -5.2f, -3.4f, 0.4f, s > 0 ? 5.2f : -4.8f, 4.3f, 2.6f, 0.1f, PAINT);
        }
        b.bevelBox(-5.212f, 4.0f, 0.4f, 5.212f, 4.45f, 2.85f, 0.12f, PAINT);
        b.box6(-5.22f, 4.0f, 2.85f, 5.22f, 4.18f, 2.9f, LAITON, LAITON, LAITON, LAITON, null, LAITON);
        b.pop();
        // « CAPSULES » dore sur le flanc droit
        b.push().translate(X1 + 0.03f, 23.6f, 7.2f).rotateY(90);
        b.decalZ(SIDE, 0, 0, 0, 6.4f, 1.6f);
        b.pop();
        // ---- caisson lumineux sur le dessus, sur deux equerres
        for (float x : new float[]{2.4f, 11.2f}) b.box6(x - 0.3f, UP_Y1, 6.4f, x + 0.3f, 28.1f, 8.6f, LAITON, LAITON, null, null, LAITON, LAITON);
        b.bevelBox(0.6f, 27.95f, 5.4f, 13.0f, 31.65f, 9.4f, 0.25f, LAITON, new Mat[]{null, null, null, null, null, DARK}, 0);
        Occlusion.bake(b, 0.5f, 3.5f, 0.4f, 0f);
        body = b.build();

        // ---- ce qui brille : ecran, caisson, clavier retroeclaire, voyant du depot
        MeshBuilder l = new MeshBuilder();
        l.push().translate(CX, SCR_Y, UP_ZF).rotateX(SCR_TILT);
        l.face(SCREEN, v(0, 0, 1), p(-SCR_W, -SCR_H, 0.69f), p(SCR_W, -SCR_H, 0.69f), p(SCR_W, SCR_H, 0.69f), p(-SCR_W, SCR_H, 0.69f));
        l.pop();
        l.push().translate(SIGN_C[0], SIGN_C[1], SIGN_C[2]);
        l.decalZ(SIGN, 0, 0, 0, 11.9f, 3.2f);
        l.pop();
        l.push().translate(KEY[0], KEY_Y, KEY[1]).rotateX(KEY_INCL);
        l.face(KEYPAD, v(0, 1, 0), p(-1.7f, 0.43f, 1.7f), p(1.7f, 0.43f, 1.7f), p(1.7f, 0.43f, -1.7f), p(-1.7f, 0.43f, -1.7f));
        l.pop();
        l.push().translate(LED_C[0], LED_C[1], LED_C[2]);
        l.decalZ(LED, 0, 0, 0, 0.6f, 0.6f);
        l.pop();
        lit = l.build();
        MeshBuilder g = new MeshBuilder();
        g.push().translate(CX, SCR_Y, UP_ZF).rotateX(SCR_TILT);
        g.face(GLASS, v(0, 0, 1), p(-SCR_W - 0.1f, -SCR_H - 0.1f, 0.78f), p(SCR_W + 0.1f, -SCR_H - 0.1f, 0.78f), p(SCR_W + 0.1f, SCR_H + 0.1f, 0.78f),
                p(-SCR_W - 0.1f, SCR_H + 0.1f, 0.78f));
        g.pop();
        glass = g.build();
        // une capsule de chaque valeur (1, 5, 10), posee sur y = 0
        for (int k = 0; k < 3; k++) {
            MeshBuilder c = new MeshBuilder();
            c.cylinder(0.55f, 0, 0.26f, 14, CRIMP, CRIMP, CAPS[k]);
            caps[k] = c.build();
        }
    }

    /** Jonc de laiton tout autour d'un caisson, de y a y + h. */
    private static void ceinture(MeshBuilder b, float x0, float z0, float x1, float z1, float y, float h) {
        b.box6(x0 - 0.09f, y, z0 - 0.09f, x1 + 0.09f, y + h, z1 + 0.09f, LAITON, LAITON, LAITON, LAITON, LAITON, LAITON);
    }

    /** Filet de laiton rectangulaire sur une facade (z). */
    private static void cadre(MeshBuilder b, float x0, float y0, float x1, float y1, float z, float w) {
        for (float y : new float[]{y0, y1 - w}) b.box6(x0, y, z - 0.06f, x1, y + w, z, LAITON, LAITON, LAITON, LAITON, null, LAITON);
        for (float x : new float[]{x0, x1 - w}) b.box6(x, y0 + w, z - 0.06f, x + w, y1 - w, z, LAITON, LAITON, null, null, null, LAITON);
    }

    /** Bac de retrait (fond, rebords), devant la bouche. */
    private static void tray(MeshBuilder b) {
        float x0 = MOUTH_X0 + 0.2f, x1 = MOUTH_X1 - 0.2f, z0 = ZF + 0.2f, z1 = ZF + 2.7f, y = TRAY_Y;
        b.box6(x0, y, z0, x1, y + 0.18f, z1 - 0.05f, null, null, LAITON, DARK, null, null);
        b.bevelBox(x0 - 0.188f, y, z0, x0, y + 0.85f, z1 - 0.03f, 0.06f, LAITON);
        b.bevelBox(x1, y, z0, x1 + 0.188f, y + 0.85f, z1 - 0.03f, 0.06f, LAITON);
        b.bevelBox(x0 - 0.2f, y, z1 - 0.2f, x1 + 0.2f, y + 0.6f, z1, 0.06f, LAITON);
        b.bevelBox(x0 - 0.15f, y - 0.9f, z0, x1 + 0.15f, y, z0 + 0.5f, 0.06f, ACIER);
    }

    // =================================================================== rendu
    @Override
    protected void body(Pose p, DrawList out) {
        out.solid(p, body, 0);
    }

    @Override
    protected void animate(Scene s, AtmView v, Pose p, DrawList out) {
        // ecran et caisson : une legere respiration, un grésillement de temps en temps
        float k = s.item ? 1 : Ease.hash((int) (s.time / 4) + (int) (s.seed * 100)) > 0.96f ? 0.55f : 0.92f + 0.08f * (float) Math.sin(s.time * 0.9f);
        out.solid(p, lit, k);
        out.translucent(p, glass, 0xFFFFFF, 0.9f);
        if (!s.item) solde(v, p, out, k);
        float t = s.item ? -1 : s.since(v.lastTx);
        if (t >= 0 && t < 80) {
            if (v.lastTxType == AtmView.DEPOT) {
                // capsules qui tombent dans l'entonnoir, en tournoyant
                for (int i = 0; i < 6; i++) {
                    float u = (t - i * 3) / 14f;
                    if (u < 0 || u > 1) continue;
                    float y = FUNNEL[1] + 5.0f - 4.4f * u * u, dx = (float) Math.sin(i * 2.1f) * 0.9f * (1 - u), dz = (float) Math.cos(i * 1.7f) * 0.7f * (1 - u);
                    capsule(p, out, i % 3, FUNNEL[0] + dx, y, FUNNEL[2] + dz, t * 40 + i * 50, 70 + i * 13);
                }
            } else {
                // capsules qui sortent de la bouche et s'empilent dans le bac
                int n = (int) Math.min(12, Math.max(1, v.lastTxAmount / 50));
                for (int i = 0; i < n; i++) {
                    float u = Math.min(1, Math.max(0, (t - 4 - i * 2.5f) / 8f));
                    if (u <= 0) continue;
                    float tx = MOUTH_X0 + 1.0f + (i % 5) * 1.0f, tz = ZF + 0.9f + (i / 5) * 0.75f, ty = TRAY_Y + 0.18f + (i / 10) * 0.27f;
                    float x = CX + (tx - CX) * u, y = MOUTH_Y0 + 0.6f + (ty - MOUTH_Y0 - 0.6f) * Ease.inOutSine(u), z = ZF + 0.3f + (tz - ZF - 0.3f) * u;
                    capsule(p, out, (2 - i % 3), x, y, z, u < 1 ? t * 30 + i * 40 : (i * 37) % 360, u < 1 ? 50 : (i % 2) * 8);
                }
            }
        }
        if (s.item) return;
        out.billboard(p, Sprite.HALO, SIGN_C[0], SIGN_C[1], SIGN_C[2] + 1.2f, 7.5f, 0, SIGN_RGB, 0.22f * k);
        out.billboard(p, Sprite.HALO, CX, SCR_Y, UP_ZF + 2.0f, 5.0f, 0, SCREEN_RGB, 0.14f * k);
        out.billboard(p, Sprite.HALO, LED_C[0], LED_C[1], LED_C[2] + 0.3f, 0.9f, 0, 0x60FF90, 0.5f);
    }

    /** Solde du joueur a droite de la capsule de l'ecran (place laissee libre par outils/tables/guichet.py). */
    private static void solde(AtmView v, Pose p, DrawList out, float k) {
        String txt = v.solde < 0 ? "- - -" : fmt(v.solde);
        p.push().translate(CX, SCR_Y, UP_ZF).rotX(SCR_TILT);
        out.text(p, txt, -1.72f, 0.6f, 0.72f, fit(txt, 1.05f, 4.7f, true), 0x7CFFA8, 0.95f * k, DrawList.T_BOLD);
        p.pop();
    }

    /** Une capsule (k : 0 = 1, 1 = 5, 2 = 10), tournee de yaw puis penchee de tilt. */
    private void capsule(Pose p, DrawList out, int k, float x, float y, float z, float yaw, float tilt) {
        p.push().translate(x, y, z).rotY(yaw).rotX(tilt);
        out.solid(p, caps[k], 0);
        p.pop();
    }

    // =================================================================== camera et vues
    @Override
    public void camera(AtmView v, Scene s, int mode, Shot out) {
        out.set(CX, 24, 34, CX, 20, 8, 50);
    }

    @Override
    public AtmView newView() {
        return new AtmView();
    }

    /** Demonstration : un depot au tick 10, un retrait de 600 capsules au tick 90. */
    @Override
    public AtmView demoView(float t) {
        AtmView v = newView();
        boolean retrait = t >= 80;
        v.lastTx = DEMO_START + (retrait ? 90 : 10);
        v.lastTxType = retrait ? AtmView.RETRAIT : AtmView.DEPOT;
        v.lastTxAmount = 600;
        v.solde = 12450;
        return v;
    }

    @Override
    public int demoLength() {
        return 170;
    }
}
