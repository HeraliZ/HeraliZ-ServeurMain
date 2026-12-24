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
import fr.heraliz.casino.game.race.RaceGame;
import fr.heraliz.casino.game.race.RaceRules;

import java.util.Locale;
import java.util.Random;
import net.minecraft.client.resources.language.I18n;

import static fr.heraliz.casino.client.render.mesh.MeshBuilder.p;

/**
 * Course de chevaux du casino clandestin (24/12, refaite) : un grand jeu de petits chevaux. Meuble d'acajou a panneaux, gazon
 * tondu en bandes dans son cadre de laiton, cinq couloirs separes de lices blanches, stalles de depart, damier d'arrivee sous
 * son portique, tableau des cotes a ecran noir sous une enseigne emaillee, bandeau de mise a la couleur de chaque cheval. Les
 * chevaux et leurs jockeys galopent pattes animees ; le vainqueur est designe par le serveur et la course est rejouee a
 * l'identique chez tous.
 */
public final class RaceDesign extends MachineDesign<RaceView> {
    // ---- atlas : peint par outils/tables/course.py (memes rectangles ; numeros des couloirs et des cases peints dedans)
    public static final int[] R_TURF = {0, 0, 1024, 448};
    public static final int[] R_LEDGE = {0, 448, 1024, 80};
    public static final int[] R_SIGN = {0, 528, 512, 64};
    public static final int[] R_SCREEN = {512, 528, 256, 128};
    public static final int[] R_PANNEAU = {768, 528, 128, 128};
    public static final int[] R_HORSE = {896, 528, 128, 128};
    public static final int[] R_WOOD = {0, 592, 256, 128};
    public static final int[] R_PLINTHE = {256, 592, 256, 64};
    public static final int[] R_LAITON = {0, 720, 128, 128};
    public static final int[] R_TUBE = {128, 720, 128, 128};
    public static final int[] R_WHITE = {256, 656, 128, 128};
    public static final int[] R_CHECK = {384, 656, 128, 128};
    public static final int[] R_SILK = {640, 656, 64, 64};
    public static final int[] R_MANE = {704, 656, 64, 64};
    public static final int[] R_BULB = {640, 720, 64, 64};
    public static final int[] R_EMAIL = {704, 720, 64, 64};
    public static final int[] R_PEAU = {768, 656, 64, 64};
    public static final int[] R_DARK = {832, 656, 64, 64};
    public static final int[] R_BOTTE = {768, 720, 64, 64};

    private static final Mat TURF = Mats.fit(R_TURF), LEDGE = Mats.fit(R_LEDGE), SIGN = Mats.fit(R_SIGN), SCREEN = Mats.fit(R_SCREEN), PANNEAU = Mats.fit(R_PANNEAU);
    private static final Mat WOOD = Mats.tri(R_WOOD, 20), PLINTHE = Mats.tri(R_PLINTHE, 16), LAITON = Mats.tri(R_LAITON, 6), TUBE = Mats.tri(R_TUBE, 6);
    private static final Mat WHITE = Mats.tri(R_WHITE, 8), CHECK = Mats.tri(R_CHECK, 2), HORSE = Mats.tri(R_HORSE, 6), MANE = Mats.tri(R_MANE, 4);
    private static final Mat SILK = Mats.tri(R_SILK, 4), BULB = Mats.fit(R_BULB), EMAIL = Mats.tri(R_EMAIL, 4), PEAU = Mats.tri(R_PEAU, 4), DARK = Mats.tri(R_DARK, 8);
    private static final Mat BOTTE = Mats.tri(R_BOTTE, 4);

    public static final float TOP = 12f, START_X = -9.5f, FINISH_X = 26f, LANE0_Z = -6.2f, LANE = 3.6f;
    /** Piste de gazon (px) et bandeau de mise : reperes partages avec outils/tables/course.py. */
    public static final float TURF_X0 = -12.8f, TURF_X1 = 28.8f, LEDGE_X0 = -13f, LEDGE_X1 = 29f, LEDGE_Z0 = 11.2f, LEDGE_Z1 = 14.4f;
    static final int N = RaceRules.HORSES, GOLD_RGB = 0xFFD36A, GREEN = 0x7CFF6A, AMBER = 0xFFB040, PHOSPHOR = 0xC8F0B8;
    /** Robes des chevaux (bai, noir, gris, alezan, isabelle). */
    static final int[] COATS = {0x8E5C36, 0x403832, 0xBEB8AC, 0xA05A2A, 0xCCAC6C};
    /** Ampoule de la lampe d'atelier du tableau des cotes, tournee vers le joueur. */
    static final float[] LAMP = {-0.4f, TOP + 16.9f, -10.5f};
    private static final float LAMPE_X = 0.4f, LAMPE_Z = 0.92f, LAMPE_PENCHE = 32;

    private Mesh body = Mesh.EMPTY, signGlow = Mesh.EMPTY, horseBody = Mesh.EMPTY, leg = Mesh.EMPTY, jockey = Mesh.EMPTY, silks = Mesh.EMPTY, gate = Mesh.EMPTY;
    private Mesh bulb = Mesh.EMPTY, screenGlow = Mesh.EMPTY;
    private ChipStacks chips;

    /** Abscisse (px) du centre de la case de mise d'un cheval, sur le bandeau de devant. */
    public static float betX(int i) {
        return -9 + i * 8.2f;
    }

    public RaceDesign() {
        super("course", GREEN, GOLD_RGB);
        labelY = 42;
        itemScale = 0.25f;
    }

    public static float laneZ(int i) {
        return LANE0_Z + i * LANE;
    }

    @Override
    protected void build() {
        MeshBuilder b = new MeshBuilder();
        float zMin = laneZ(0) - LANE / 2, zMax = laneZ(N - 1) + LANE / 2;
        // ---- meuble d'acajou : cinq panneaux devant et derriere, trois sur les flancs, repose-pieds de laiton
        Salon.meuble(b, -12.6f, -10.4f, 28.6f, 12.4f, TOP - 1.5f, 5, 3, PANNEAU, PLINTHE, WOOD);
        Salon.reposePieds(b, -11.6f, 27.6f, 12.4f, 2.2f, 3, seg(8), TUBE);
        // ---- plateau : chant aux coins ronds, jonc de laiton, dessus d'acajou
        float[][] tour = Salon.boucle(-15f, -13f, 31f, 15f, 1.8f, detail < 1 ? 2 : 4);
        float perim = Salon.longueurs(tour)[tour.length - 1], pas = perim / Math.round(perim / 20f);
        float[][] chant = Salon.decoupe(tour, pas);
        Salon.moulure(b, chant, new float[][]{{-0.5f, TOP - 1.5f}, {-0.05f, TOP - 1.4f}, {0.05f, TOP - 1.25f}, {0.05f, TOP - 0.05f}, {-0.1f, TOP + 0.08f}, {-0.6f, TOP + 0.08f}}, WOOD, pas, 0.92f, 0.55f, 1, false);
        Salon.moulure(b, chant, new float[][]{{0.04f, TOP - 0.95f}, {0.24f, TOP - 0.72f}, {0.04f, TOP - 0.5f}}, TUBE, -pas, 0.58f, 1, 1, true);
        Salon.dessus(b, -14.6f, -12.6f, 30.6f, 14.6f, TOP, 10, WOOD);
        // cadre de laiton autour du gazon
        for (float z : new float[]{zMin - 0.14f, zMax + 0.14f}) b.box6(TURF_X0 - 0.28f, TOP, z - 0.14f, TURF_X1 + 0.28f, TOP + 0.16f, z + 0.14f, null, null, null, LAITON, LAITON, LAITON);
        for (float x : new float[]{TURF_X0 - 0.14f, TURF_X1 + 0.14f}) b.box6(x - 0.14f, TOP, zMin, x + 0.14f, TOP + 0.16f, zMax, LAITON, LAITON, null, LAITON, null, null);
        // lices entre les couloirs : barre blanche sur piquets de laiton
        for (int i = 0; i <= N; i++) {
            float z = laneZ(i) - LANE / 2;
            b.box6(START_X + 1.7f, TOP + 0.92f, z - 0.09f, TURF_X1, TOP + 1.1f, z + 0.09f, WHITE, WHITE, null, WHITE, WHITE, WHITE);
            for (int k = 0; k < 10; k++) {
                float x = START_X + 2.0f + k * 3.8f;
                b.push().translate(x, TOP, z).rotateY(45);
                b.cylinder(0.1f, 0, 0.92f, 4, LAITON, null, null);
                b.pop();
            }
        }
        // ligne d'arrivee : damier au sol et banderole a damier (carreaux entiers), portique de laiton
        for (float z = zMin; z < zMax - 0.01f; z += 2) {
            b.face(CHECK, MeshBuilder.v(0, 1, 0), p(FINISH_X - 0.5f, TOP + 0.04f, z + 2), p(FINISH_X + 0.5f, TOP + 0.04f, z + 2), p(FINISH_X + 0.5f, TOP + 0.04f, z), p(FINISH_X - 0.5f, TOP + 0.04f, z));
            b.box6(FINISH_X - 0.07f, TOP + 5.25f, z, FINISH_X + 0.07f, TOP + 6.75f, z + 2, CHECK, CHECK, CHECK, null, null, null);
        }
        for (float z : new float[]{zMax + 0.6f, zMin - 0.6f}) {
            b.push().translate(FINISH_X, TOP, z);
            b.cylinder(0.62f, 0, 0.22f, 10, LAITON, null, LAITON);
            b.pop();
            Salon.tube(b, new float[][]{p(FINISH_X, TOP + 0.2f, z), p(FINISH_X, TOP + 7.1f, z)}, 0.22f, seg(8), TUBE, false);
            b.push().translate(FINISH_X, TOP + 7.25f, z);
            b.sphere(0.42f, seg(10), seg(6), TUBE);
            b.pop();
        }
        Salon.tube(b, new float[][]{p(FINISH_X, TOP + 6.85f, zMin - 0.6f), p(FINISH_X, TOP + 6.85f, 1), p(FINISH_X, TOP + 6.85f, zMax + 0.6f)}, 0.14f, 6, TUBE, false);
        // ---- tableau des cotes (au fond) : cadre d'acajou, ecran noir cerne de laiton, enseigne emaillee, lampe d'atelier
        b.bevelBox(-2f, TOP, -12.9f, 22f, TOP + 11.9f, -11.75f, 0.2f, WOOD);
        for (int k = 0; k < 3; k++) {
            b.push().translate(2.1f + k * 7.9f, TOP + 5.95f, -12.93f).rotateY(180);
            b.decalZ(PANNEAU, 0, 0, 0, 7.7f, 11.2f);
            b.pop();
        }
        b.bevelBox(-1.7f, TOP + 1.5f, -11.8f, 21.7f, TOP + 11.7f, -11.62f, 0.08f, LAITON, new Mat[]{null, null, null, null, null, DARK}, MeshBuilder.SKIP_NZ);
        b.face(SCREEN, MeshBuilder.v(0, 0, 1), p(-1.4f, TOP + 1.8f, -11.6f), p(21.4f, TOP + 1.8f, -11.6f), p(21.4f, TOP + 11.4f, -11.6f), p(-1.4f, TOP + 11.4f, -11.6f));
        b.bevelBox(-2.5f, TOP + 11.8f, -13.1f, 22.5f, TOP + 14.9f, -11.4f, 0.12f, LAITON, new Mat[]{null, null, null, null, null, SIGN}, 0);
        float[] tete = p(LAMP[0] - LAMPE_X * 0.55f, LAMP[1] + 1.15f, LAMP[2] - LAMPE_Z * 0.55f);
        Salon.tube(b, new float[][]{p(-0.8f, TOP + 14.8f, -12.2f), p(-0.9f, LAMP[1] + 0.3f, -12.6f), p(-0.8f, LAMP[1] + 1.3f, -12.0f), tete}, 0.16f, 6, TUBE, false);
        Salon.reflecteur(b, LAMP, LAMPE_X, LAMPE_Z, LAMPE_PENCHE, seg(16), EMAIL);
        // ---- bandeau de mise (devant) : une case par cheval, a sa couleur
        b.bevelBox(LEDGE_X0, TOP, LEDGE_Z0, LEDGE_X1, TOP + 0.4f, LEDGE_Z1, 0.08f, LAITON, new Mat[]{null, null, null, LEDGE, null, null}, MeshBuilder.SKIP_NY);
        Occlusion.bake(b, 0.5f, 3f, 0.38f, 0f);
        // gazon : pose apres l'ombrage (ses ombres sont peintes)
        b.face(TURF, MeshBuilder.v(0, 1, 0), p(TURF_X0, TOP + 0.02f, zMax), p(TURF_X1, TOP + 0.02f, zMax), p(TURF_X1, TOP + 0.02f, zMin), p(TURF_X0, TOP + 0.02f, zMin));
        body = b.build();

        MeshBuilder sg = new MeshBuilder();
        sg.push().translate(10, TOP + 13.35f, -11.38f);
        sg.decalZ(SIGN, 0, 0, 0, 24.76f, 2.86f);
        sg.pop();
        signGlow = sg.build();
        MeshBuilder sc = new MeshBuilder();
        sc.push().translate(10, TOP + 6.6f, -11.58f);
        sc.decalZ(SCREEN, 0, 0, 0, 22.8f, 9.6f);
        sc.pop();
        screenGlow = sc.build();
        MeshBuilder bu = new MeshBuilder();
        Salon.lampeAllumee(bu, LAMP, LAMPE_X, LAMPE_Z, LAMPE_PENCHE, seg(12), BULB);
        bulb = bu.build();

        // stalles de depart : cloisons blanches basses, poteaux de laiton a boule, deux barres devant le poitrail des chevaux
        // (rien au-dessus : le joueur voit les chevaux et leurs jockeys)
        MeshBuilder g = new MeshBuilder();
        for (int i = 0; i <= N; i++) {
            float z = laneZ(i) - LANE / 2;
            g.box6(START_X - 1.5f, TOP + 0.05f, z - 0.1f, START_X + 1.7f, TOP + 1.5f, z + 0.1f, WHITE, WHITE, null, WHITE, WHITE, WHITE);
            Salon.tube(g, new float[][]{p(START_X + 1.75f, TOP, z), p(START_X + 1.75f, TOP + 2.3f, z)}, 0.15f, 6, TUBE, false);
            g.push().translate(START_X + 1.75f, TOP + 2.4f, z);
            g.sphere(0.24f, 6, 3, TUBE);
            g.pop();
        }
        for (float y : new float[]{1.05f, 1.75f}) Salon.tube(g, new float[][]{p(START_X + 1.75f, TOP + y, zMin), p(START_X + 1.75f, TOP + y, zMax)}, 0.09f, 5, TUBE, false);
        gate = g.build();

        // ---- cheval (repere : sol, face vers +X), sans les pattes ; blanc, teinte selon sa robe ; lumiere peinte sur le dos
        MeshBuilder h = new MeshBuilder();
        h.push().scale(1, 1, 0.84f);
        h.tube(new float[][]{p(-1.5f, 2.02f, 0), p(-1.34f, 2.16f, 0), p(-0.95f, 2.24f, 0), p(-0.25f, 2.12f, 0), p(0.4f, 2.08f, 0), p(0.92f, 2.16f, 0), p(1.24f, 2.26f, 0), p(1.4f, 2.32f, 0)},
                new float[]{0.24f, 0.48f, 0.61f, 0.57f, 0.58f, 0.60f, 0.46f, 0.22f}, seg(10), HORSE, true, true, 0, true);
        h.pop();
        h.push().scale(1, 1, 0.74f);
        h.tube(new float[][]{p(0.86f, 2.36f, 0), p(1.2f, 2.86f, 0), p(1.5f, 3.3f, 0), p(1.74f, 3.52f, 0), p(2.02f, 3.4f, 0), p(2.34f, 3.12f, 0), p(2.54f, 2.93f, 0), p(2.62f, 2.85f, 0)},
                new float[]{0.50f, 0.39f, 0.30f, 0.29f, 0.25f, 0.18f, 0.17f, 0.11f}, seg(7), HORSE, false, true, 0, true);
        h.pop();
        // (de loin, au-dela de 24 blocs : ni criniere, ni oreilles, ni bottes, ni yeux)
        boolean pres = detail >= 1;
        if (pres) h.tube(new float[][]{p(0.72f, 2.9f, 0), p(1.02f, 3.32f, 0), p(1.38f, 3.68f, 0), p(1.72f, 3.84f, 0)}, new float[]{0.08f, 0.13f, 0.12f, 0.06f}, 5, MANE, false, true, 0, false);
        for (int sd = -1; pres && sd <= 1; sd += 2) {
            h.push().translate(1.68f, 3.72f, sd * 0.13f).rotateX(sd * 12);
            h.spike(0.13f, 0.09f, 0.32f, HORSE);
            h.pop();
        }
        h.tube(new float[][]{p(-1.42f, 2.38f, 0), p(-1.78f, 2.2f, 0), p(-1.98f, 1.7f, 0), p(-2.05f, 1.05f, 0)}, new float[]{0.1f, 0.17f, 0.16f, 0.05f}, 6, MANE, false, true, 0, false);
        horseBody = h.build();
        MeshBuilder l = new MeshBuilder();
        l.tube(new float[][]{p(0, 0.15f, 0), p(0.04f, -0.42f, 0), p(-0.01f, -0.82f, 0), p(0.02f, -1.46f, 0)}, new float[]{0.24f, 0.155f, 0.115f, 0.085f}, 5, HORSE, false, false, 0, true);
        l.push().translate(0.03f, -1.65f, 0);
        l.cylinder(0.14f, 0, 0.22f, 6, MANE, null, MANE);
        l.pop();
        leg = l.build();
        // jockey : casaque, bras, toque et tapis de selle teintes a sa couleur ; culotte, bottes, visage et oeil du cheval
        MeshBuilder j = new MeshBuilder();
        j.push().scale(1, 1, 0.9f);
        j.tube(new float[][]{p(-0.1f, 2.98f, 0), p(0.32f, 3.2f, 0), p(0.74f, 3.46f, 0)}, new float[]{0.27f, 0.31f, 0.2f}, seg(8), SILK, true, true, 0, false);
        j.pop();
        for (int sd = -1; sd <= 1; sd += 2) {
            j.tube(new float[][]{p(0.64f, 3.42f, sd * 0.24f), p(0.95f, 3.02f, sd * 0.3f), p(1.28f, 3.06f, sd * 0.14f)}, new float[]{0.12f, 0.1f, 0.075f}, 5, SILK, false, true, 0, false);
        }
        j.push().translate(1.0f, 3.8f, 0).rotateZ(-14);
        j.sphereSection(0.28f, seg(8), 3, 0, 96, SILK);
        if (pres) {
            j.push().translate(0.24f, -0.02f, 0);
            j.box6(0, -0.03f, -0.17f, 0.18f, 0.02f, 0.17f, null, SILK, SILK, SILK, SILK, SILK);
            j.pop();
        }
        j.pop();
        j.box6(-0.46f, 1.8f, -0.535f, 0.44f, 2.74f, 0.535f, SILK, SILK, null, SILK, SILK, SILK);
        silks = j.build();
        MeshBuilder jk = new MeshBuilder();
        for (int sd = -1; sd <= 1; sd += 2) {
            jk.tube(new float[][]{p(-0.08f, 2.95f, sd * 0.2f), p(0.5f, 2.72f, sd * 0.52f), p(0.3f, 2.38f, sd * 0.6f)}, new float[]{0.17f, 0.14f, 0.11f}, 5, WHITE, false, false, 0, false);
            if (!pres) continue;
            jk.tube(new float[][]{p(0.32f, 2.42f, sd * 0.6f), p(0.12f, 1.92f, sd * 0.62f), p(0.4f, 1.84f, sd * 0.62f)}, new float[]{0.115f, 0.1f, 0.07f}, 5, BOTTE, false, true, 0, false);
            jk.box6(2.0f, 3.42f, sd * 0.17f - 0.02f, 2.09f, 3.5f, sd * 0.17f + 0.02f, null, null, null, null, sd < 0 ? DARK : null, sd > 0 ? DARK : null);
        }
        jk.push().translate(1.02f, 3.72f, 0);
        jk.sphere(0.21f, seg(7), 4, PEAU);
        jk.pop();
        jockey = jk.build();
        chips = new ChipStacks(0.7f, 0.2f, seg(16));
    }

    // =================================================================== rendu
    @Override
    protected void body(Pose p, DrawList out) {
        out.solid(p, body, 0);
    }

    @Override
    protected void animate(Scene s, RaceView v, Pose p, DrawList out) {
        // lampe : elle vacille de temps en temps ; l'ecran des cotes scintille, l'enseigne luit faiblement
        float lampK = s.item ? 1 : Ease.hash((int) (s.time / 3) + (int) (s.seed * 100)) > 0.95f ? 0.35f : 0.92f + 0.08f * (float) Math.sin(s.time * 1.1f);
        out.solid(p, bulb, lampK);
        out.solid(p, signGlow, 0.3f * lampK);
        out.solid(p, screenGlow, s.item ? 0.24f : 0.25f + 0.04f * (float) Math.sin(s.time * 2.3f));
        if (!s.item) out.billboard(p, Sprite.HALO, LAMP[0], LAMP[1], LAMP[2], 3f, 0, 0xFFC880, 0.3f * lampK);
        boolean racing = !s.item && v.phase == RoundView.RUNNING;
        boolean result = !s.item && v.phase == RoundView.RESULT && v.winner >= 0;
        // stalles : se levent au depart
        float gateUp = racing ? Ease.outCubic(Math.min(1f, v.sincePhase / 8f)) : (result ? 1 : 0);
        if (gateUp < 1) {
            p.push().translate(0, gateUp * 5f, 0);
            out.solid(p, gate, 0);
            p.pop();
        }
        for (int i = 0; i < N; i++) {
            float prog, speed;
            if (racing || result) {
                float t = result ? v.raceTicks + 30 + v.sincePhase : v.sincePhase;
                prog = RaceGame.progress(i, v.winner, v.seed, t, v.raceTicks);
                speed = (RaceGame.progress(i, v.winner, v.seed, t + 1, v.raceTicks) - prog) * (FINISH_X - START_X);
            } else {
                prog = 0;
                speed = 0;
            }
            float x = START_X + 0.2f + Math.min(prog, 1.12f) * (FINISH_X - START_X);
            float z = laneZ(i);
            float gallop = speed > 0.02f ? 1 : 0;
            float phase = (x * 0.9f + i * 1.3f);
            float bob = gallop * 0.25f * (float) Math.abs(Math.sin(phase * 1.6f));
            float idle = gallop == 0 ? 0.08f * (float) Math.sin(s.time * 0.1f + i) : 0;
            p.push().translate(x, TOP + bob, z).rotZ(gallop * 6f * (float) Math.sin(phase * 1.6f) + idle * 20);
            int coat = COATS[i % COATS.length];
            float cr = ((coat >> 16) & 255) / 255f, cg = ((coat >> 8) & 255) / 255f, cb = (coat & 255) / 255f;
            out.solidTinted(p, horseBody, 0, cr, cg, cb);
            // pattes : galop (avant et arriere en opposition)
            float[][] legs = {{0.95f, 0.3f, 0}, {0.95f, -0.3f, 0.5f}, {-0.95f, 0.3f, 0.25f}, {-0.95f, -0.3f, 0.75f}};
            for (float[] lg : legs) {
                float a = gallop * 38f * (float) Math.sin(phase * 1.6f + lg[2] * 6.28f);
                p.push().translate(lg[0], 1.65f, lg[1]).rotZ(a);
                out.solidTinted(p, leg, 0, cr, cg, cb);
                p.pop();
            }
            int c = RaceRules.COLORS[i];
            out.solidTinted(p, silks, 0, ((c >> 16) & 255) / 255f, ((c >> 8) & 255) / 255f, (c & 255) / 255f);
            out.solid(p, jockey, 0);
            p.pop();
            if (!s.item) {
                if (result && i == v.winner) {
                    out.billboard(p, Sprite.FLARE, x, TOP + 3, z, 4f + 1.5f * (float) Math.sin(s.time * 0.3f), s.time * 3, AMBER, 0.5f);
                    out.text(p, I18n.get("heralizcasino.course.premier"), x, TOP + 5.4f, z, 1.1f, AMBER, 1f, DrawList.T_CENTER | DrawList.T_BILLBOARD | DrawList.T_BOLD | DrawList.T_OUTLINE, 0x2A1A04);
                }
            }
        }
        if (s.item) return;
        // ---- tableau des cotes
        String title;
        int tc = AMBER;
        if (v.phase == RoundView.BETTING) {
            title = I18n.get("heralizcasino.course.depart", String.valueOf((int) Math.ceil(v.countdown)));
            tc = v.countdown < 5 ? 0xFF5A4A : AMBER;
        } else if (racing) {
            title = I18n.get("heralizcasino.course.partis");
            tc = PHOSPHOR;
        } else if (result) {
            title = I18n.get("heralizcasino.course.vainqueur", String.valueOf(v.winner + 1), RaceRules.NAMES[v.winner].toUpperCase(Locale.ROOT));
        } else {
            title = I18n.get("heralizcasino.course.prochaine");
        }
        out.text(p, title, 10, TOP + 10.4f, -11.55f, fit(title, 1.2f, 21f, true), tc, 1f, DrawList.T_CENTER | DrawList.T_BOLD);
        for (int i = 0; i < N; i++) {
            float y = TOP + 8.6f - i * 1.5f;
            int c = RaceRules.COLORS[i];
            boolean win = result && i == v.winner;
            out.text(p, (i + 1) + "  " + RaceRules.NAMES[i], -0.6f, y, -11.55f, 0.95f, win ? AMBER : c, 1f, DrawList.T_BOLD);
            out.text(p, String.format(Locale.ROOT, "x%.1f", v.odds[i]), 20.6f, y, -11.55f, 0.95f, win ? AMBER : PHOSPHOR, 1f, DrawList.T_RIGHT | DrawList.T_BOLD);
        }
        // ---- mises (jetons) sur le bandeau, par cheval (les numeros sont peints)
        for (int i = 0; i < N; i++) {
            float x = betX(i);
            if (v.totals[i] > 0) {
                boolean lost = result && i != v.winner;
                float k = lost ? Ease.inOutSine(Ease.range(v.sincePhase, 20, 40)) : 0;
                if (k < 1) chips.amount(p, out, v.totals[i], x, TOP + 0.42f + 2 * Ease.bell(k, 0, 1), 12.8f - 10 * k, 1.5f, 3);
            }
        }
    }

    // =================================================================== camera et zones cliquables
    @Override
    public void camera(RaceView v, Scene s, int mode, Shot out) {
        if (mode == CAM_MENU || v.winner < 0) {
            out.set(8, 38, 34, 8, 15, -2, 54);
            return;
        }
        if (v.phase == RoundView.RESULT) {
            out.set(FINISH_X - 7, TOP + 13, 22, FINISH_X - 1, TOP + 2.4f, 0, 50);
            return;
        }
        // travelling : la camera suit le cheval de tete
        float lead = START_X;
        for (int i = 0; i < N; i++) {
            float prog = RaceGame.progress(i, v.winner, v.seed, v.sincePhase, v.raceTicks);
            lead = Math.max(lead, START_X + 0.2f + Math.min(prog, 1.12f) * (FINISH_X - START_X));
        }
        lead = Math.min(lead, FINISH_X);
        // un peu plus haut que la piste : le titre du tableau reste entier en haut de la vue
        out.set(lead - 5, TOP + 14, 24, lead + 2, TOP + 2.4f, 0, 50);
    }

    @Override
    public void hotspots(RaceView v, Scene s, Hotspots out) {
        for (int i = 0; i < N; i++) {
            // ligne du tableau des cotes
            float y = TOP + 8.6f - i * 1.5f;
            out.add(i, -1.2f, y - 0.72f, -11.5f, 22.4f, 0, 0, 0, 1.44f, 0);
            // couloir du cheval
            out.flat(i, -12.8f, laneZ(i) - LANE / 2 + 0.15f, 28.8f, laneZ(i) + LANE / 2 - 0.15f, TOP + 0.1f);
            // case de mise sur le rebord
            float x = -9 + i * 8.2f;
            out.flat(i, x - 4, 11.4f, x + 4, 14.2f, TOP + 0.45f);
        }
    }
    // =================================================================== sons et particules
    @Override
    public void tickFx(Scene s, RaceView v, FxSink fx, Random r) {
        if (v.phase == RoundView.BETTING && v.countdown <= 5 && v.countdown > 0 && Math.abs(v.countdown - Math.round(v.countdown)) < 0.026f) {
            fx.sound(Snd.COUNTDOWN, 10, TOP + 8, -10, 0.6f, 1.2f);
        }
        if (v.phase == RoundView.RUNNING) {
            if (v.sincePhase < 1) fx.sound(Snd.RACE_START, START_X, TOP + 3, 0, 1f, 1f);
            if (((int) v.sincePhase) % 6 == 0 && v.sincePhase < v.raceTicks) fx.sound(Snd.GALLOP, 10, TOP + 1, 0, 0.6f, 0.9f + r.nextFloat() * 0.2f);
            for (int i = 0; i < N; i++) {
                if (r.nextInt(3) != 0) continue;
                float prog = RaceGame.progress(i, v.winner, v.seed, v.sincePhase, v.raceTicks);
                if (prog >= 1) continue;
                float x = START_X + prog * (FINISH_X - START_X);
                fx.particle(FxSink.SMOKE, x - 1.5f, TOP + 0.3f, laneZ(i) + rnd(r, 0.6f), -0.1f, 0.05f, 0, 0x9A7A4A, 1.2f, 18);
            }
            if (Math.abs(v.sincePhase - v.raceTicks) < 0.5f) {
                fx.sound(Snd.BELL, FINISH_X, TOP + 6, 0, 1f, 1f);
                burst(fx, r, FINISH_X, TOP + 6, laneZ(v.winner), GOLD_RGB, RaceRules.COLORS[v.winner], 30, 1.2f, 1.2f);
            }
        }
        if (v.phase == RoundView.RESULT && v.sincePhase < 1) {
            boolean mine = v.winner >= 0 && v.mine[v.winner] > 0;
            boolean bet = false;
            for (long m : v.mine) if (m > 0) bet = true;
            if (bet) fx.sound(mine ? Snd.WIN_BIG : Snd.LOSE, 10, TOP + 3, 5, 1f, 1f);
        }
        if (v.phase == RoundView.RESULT && v.sincePhase < 40 && r.nextInt(2) == 0 && v.winner >= 0) {
            fx.particle(FxSink.CONFETTI, FINISH_X + rnd(r, 3), TOP + 8, laneZ(v.winner) + rnd(r, 3), rnd(r, 0.2f), 0.2f, rnd(r, 0.2f),
                    r.nextBoolean() ? RaceRules.COLORS[v.winner] : GOLD_RGB, 1f, 50);
        }
    }

    // =================================================================== vues
    @Override
    public RaceView newView() {
        return new RaceView();
    }

    @Override
    public RaceView demoView(float t) {
        RaceView v = newView();
        v.winner = 2;
        v.seed = 777;
        v.totals[0] = 300;
        v.totals[2] = 1500;
        v.mine[2] = 500;
        if (t < 30) {
            v.phase = RoundView.BETTING;
            v.countdown = (30 - t) / 20f + 3;
        } else if (t < 30 + v.raceTicks + 30) {
            v.phase = RoundView.RUNNING;
            v.sincePhase = t - 30;
        } else {
            v.phase = RoundView.RESULT;
            v.sincePhase = t - 30 - v.raceTicks - 30;
        }
        return v;
    }

    @Override
    public int demoLength() {
        return 340;
    }
}
