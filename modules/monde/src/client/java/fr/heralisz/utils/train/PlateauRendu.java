package fr.heralisz.utils.train;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;
import org.joml.Matrix4f;

/**
 * Plateau de la cinématique (rien que chez le client) : la vraie rame du train (modèles de ModeleTrain : voiture de
 * queue, voiture du joueur, locomotive) posée sur un plateau loin de tout, un tunnel sans fin qui défile autour d'elle
 * (sections de 48 blocs, lampes qui passent), puis le terminus : le tunnel débouche dans une grotte où la voie finit
 * contre un heurtoir. Décors sculptés et peints par outils/cine_decor (cine/gare, tunnel, terminus, ciel), lumière cuite ; le
 * programme « cine » (CineLumiere) y ajoute les lampes de la scène, le contre-jour et la brume.
 * Repère : x le long de la voie (vers l'avant), y vers le haut (0 = dessus du rail), z en travers (vers la droite).
 */
@OnlyIn(Dist.CLIENT)
public final class PlateauRendu {
    // ---------------------------------------------------------------------------------------------- état (cinématique)
    public static boolean visible;
    /** Origine du plateau : dessus du rail, milieu de la voiture du joueur. */
    public static double ox, oy, oz;
    /** Mètres de tunnel parcourus (défilement) et position du train le long de x (plan large), avec les valeurs du tick
     *  précédent : le rendu interpole à l'image (fluide à n'importe quelle cadence). */
    public static double parcours, parcoursAvant, train, trainAvant;
    /** 0 : la rame file dans le tunnel sans fin ; 1 : plan large du terminus (décor fixe, la rame arrive). */
    public static int mode;
    /** Lumière (bloc, 0..15) de l'intérieur des voitures et de la caisse ; ouverture des portes de la voiture du
     *  joueur (cloison avant, intercirculation avant) ; phares (0..1) ; la loco disparaît dans le flash du choc. */
    public static float dedans = 11f, dehors = 3f, porteCloison, porteBout, phares = 1f;
    public static boolean locoVisible = true;
    public static final double LOCO = 22.1, QUEUE = -23.6;          // centres de la loco et de la voiture de queue
    /** Véhicule de tête de la cinématique : la motrice voyageurs (porte à l'arrière, salle, cabine de conduite à l'avant ;
     *  centre à TETE) ; ses portes (arrière 101, vestibule arrière 105, cabine 104) et sa lumière intérieure propre (les
     *  plafonniers de la salle grésillent). */
    public static final String TETE_MODELE = "automotrice";
    public static final double TETE = 23.6;
    public static float porteArriereTete, porteVestTete, porteCabine, dedansTete = 9f;
    /** Portes latérales de la voiture du joueur (0 avant gauche, 1 avant droite, 2 arrière gauche, 3 arrière droite) ;
     *  fauteuil pivotant du conducteur (degrés, groupe « fauteuil » de la motrice, porte 200 = pivot). */
    public static final float[] portesLaterales = new float[4], portesLaterales_queue = new float[4];
    /** Portes intérieures de la voiture de queue (100 intercirculation avant, 104 et 105 cloisons) et de celle du joueur
     *  (101 intercirculation arrière, 105 cloison arrière ; 100 et 104 : porteBout et porteCloison). */
    public static float porteAvQueue, cloisonAvQueue, cloisonArQueue, porteArJoueur, cloisonArJoueur;
    public static float fauteuil;
    /** Déraillement et choc (plan large) : pour la voiture de queue (0), celle du joueur (1) et la motrice (2) : décalage
     *  (x, y, z), lacet, roulis, tangage (degrés, autour du milieu de la caisse au niveau du rail) ; valeurs du tick
     *  précédent pour l'interpolation. */
    public static final float[][] rame = new float[3][6], rameO = new float[3][6];

    public static void rameFixe() {
        for (int i = 0; i < 3; i++) {
            java.util.Arrays.fill(rame[i], 0f);
            java.util.Arrays.fill(rameO[i], 0f);
        }
    }

    public static void rameTick() {
        for (int i = 0; i < 3; i++) System.arraycopy(rame[i], 0, rameO[i], 0, 6);
    }

    private static Matrix4f placer(Matrix4f base, double x, int i, float partial) {
        float[] a = rame[i], o = rameO[i];
        float[] v = new float[6];
        for (int k = 0; k < 6; k++) v[k] = o[k] + (a[k] - o[k]) * partial;
        return new Matrix4f(base).translate((float) x + v[0], v[1], v[2]).rotateY((float) Math.toRadians(-v[3]))
                .rotateX((float) Math.toRadians(v[4])).rotateZ((float) Math.toRadians(v[5]));
    }
    public static final double PORTAIL = 200, HEURTOIR = 52;         // terminus : sortie du tunnel ; heurtoir (après)
    public static final float SECTION = 48f;
    static final float SOL = -0.72f, TL = 4.3f, TH = 4.9f, TV = 7.2f;   // sol du tunnel, demi-largeur, piédroits, voûte

    /** Gare de la scène d'ouverture (mode 2) : quai à droite de x -110 à 41, entrée du tunnel en x 45. */
    public static final double GARE_QUAI0 = -110, GARE_QUAI1 = 41, GARE_TUNNEL = 45;
    public static final float QUAI = Reseau.PLANCHER - 0.06f;
    /** Décors de la cinématique, rendus à la carte graphique à la fin. */
    private static final String[] DECORS = {"cine/gare", "cine/tunnel", "cine/terminus", "cine/ciel"};
    /** Lampes du quai allumées : x, y, z (outils/cine_decor/decor.py) ; elles éclairent le train et les acteurs. */
    public static final float[][] LAMPES_GARE = {{-94, 4.06f, 7.6f}, {-84, 4.06f, 7.6f}, {-77.5f, 2.2f, 7.7f}, {-68, 4.12f, 5.2f}, {-62, 4.12f, 5.2f}, {-50, 4.12f, 5.2f}, {-44, 4.12f, 5.2f},
            {-38, 4.12f, 5.2f}, {-20, 4.12f, 5.2f}, {-14, 4.12f, 5.2f}, {-8, 4.12f, 5.2f}, {4, 4.12f, 5.2f}, {16, 4.12f, 5.2f}, {22, 4.12f, 5.2f}, {31, 4.06f, 7.6f}};
    /** Lampes de la grotte : place de l'ampoule. */
    public static final float[][] LAMPES_GROTTE = {{5, 4.5f, -6.8f}, {15, 5.3f, 9.2f}, {25, 5.1f, -9.0f}, {34, 5.7f, 9.8f}, {44, 4.5f, -8.2f}, {53, 4.3f, 7.0f}};

    private PlateauRendu() {}

    /** Rechargement des ressources, fin de la cinématique : décors rendus (images comprises). */
    public static void vider() {
        for (String d : DECORS) ModeleTrain.oublier(d);
    }

    // ---------------------------------------------------------------------------------------------- rendu
    /** Dessin en cours : regard, projection, programme ; cine : programme « cine » (places comptées depuis la caméra, axes du
     *  monde, lampes de la scène), sinon « train » (l'épave du refuge, à la lumière du monde). */
    private static Matrix4f vue, projection;
    private static ShaderInstance prog;
    private static boolean cine;
    /** Lumière intérieure 1,0 dans le programme « cine ». */
    private static final float PLEIN = 11f;

    /** Appelé deux fois par image (TrainClient) : opaque après les entités, vitres et phares après le translucide. */
    public static void dessiner(Matrix4f pose, Matrix4f proj, Vec3 cam, float partial, boolean vitres) {
        if (!visible || !fr.heralisz.utils.cine.CineLumiere.pret()) return;
        if (!vitres) fr.heralisz.utils.cine.CineLumiere.preparer(cam, ox, oy, oz, partial);
        ShaderInstance sh = fr.heralisz.utils.cine.CineLumiere.decorPret();
        double p = parcoursAvant + (parcours - parcoursAvant) * partial;
        double xt = trainAvant + (train - trainAvant) * partial;
        vue = pose;
        projection = proj;
        prog = sh;
        cine = true;
        RenderSystem.setShader(() -> sh);
        RenderSystem.enableDepthTest();
        if (vitres) {
            RenderSystem.enableBlend();
            RenderSystem.defaultBlendFunc();
            RenderSystem.depthMask(false);
            RenderSystem.disableCull();
        } else {
            RenderSystem.disableBlend();
            RenderSystem.depthMask(true);
            RenderSystem.enableCull();
        }
        Matrix4f base = new Matrix4f().translate((float) (ox - cam.x), (float) (oy - cam.y), (float) (oz - cam.z));
        // la rame : voiture de queue, voiture du joueur (portes animées), motrice (portes animées, sa propre lumière)
        Matrix4f mq = placer(base, xt + QUEUE, 0, partial);
        Matrix4f mv = placer(base, xt, 1, partial);
        vehicule("voiture_a", false, mq, vitres, true, true, false, new float[]{porteAvQueue, 0, 0, 0, cloisonAvQueue, cloisonArQueue}, p);
        vehicule("voiture_b", false, mv, vitres, false, false, true, new float[]{porteBout, porteArJoueur, 0, 0, porteCloison, cloisonArJoueur}, p);
        if (locoVisible) {
            Matrix4f ml = placer(base, xt + TETE, 2, partial);
            float d = dedans;
            dedans = dedansTete;
            vehicule(TETE_MODELE, false, ml, vitres, false, false, false, new float[]{0, porteArriereTete, 0, 0, porteCabine, porteVestTete}, p);
            dedans = d;
            if (!vitres && ecartTete() < 0.02f) soufflet(new Matrix4f(base).translate((float) (xt + TETE), 0f, 0f));
        }
        if (!vitres && ecart(0) < 0.02f) soufflet(mv);
        if (!vitres) decor(base, cam, p);                                  // après la rame : ce qu'elle cache n'est pas peint
        VertexBuffer.unbind();
        RenderSystem.setShaderColor(1f, 1f, 1f, 1f);
        RenderSystem.defaultBlendFunc();
        RenderSystem.enableCull();
        RenderSystem.depthMask(true);
        RenderSystem.disableBlend();
    }

    /** Un groupe, le modèle placé par m. */
    private static void tracer(ModeleTrain.Groupe g, Matrix4f m) {
        ModeleTrain.lier(g.texture);
        g.vbo.bind();
        tracer(g.vbo, m);
    }

    private static void tracer(VertexBuffer v, Matrix4f m) {
        if (cine) {
            prog.safeGetUniform("Place").set(m);
            v.drawWithShader(vue, projection, prog);
        } else {
            v.drawWithShader(new Matrix4f(vue).mul(m), projection, prog);
        }
    }

    /** Lumière d'un groupe selon sa nature, pour le programme en service. */
    private static void eclairer(int nature) {
        if (!cine) {
            var lum = prog.safeGetUniform("Lumiere");
            switch (nature) {
                case ModeleTrain.INTERIEUR -> lum.set(dedans, 0f);
                case ModeleTrain.LUMIERE, ModeleTrain.FAISCEAU -> lum.set(15f, 15f);
                case ModeleTrain.VERRE -> lum.set(Math.max(3f, Math.min(dehors, 9f)), 0f);
                default -> lum.set(dehors, 0f);
            }
            return;
        }
        var e = prog.safeGetUniform("Eclat");
        prog.safeGetUniform("Regle").set(8f, 1f);
        switch (nature) {                                                   // lumière cuite, ambiance, lampes, lumière propre
            case ModeleTrain.INTERIEUR -> e.set(dedans / PLEIN, 0.25f, 1f, 0f);
            case ModeleTrain.LUMIERE -> e.set(0f, 0f, 0f, 0.4f + 2.2f * dedans / PLEIN);
            case ModeleTrain.FAISCEAU -> e.set(0f, 0f, 0f, 1f);
            case ModeleTrain.VERRE -> e.set(0.02f, 1f, 1f, 0f);
            default -> e.set(0.02f, 1f, 1f, 0f);
        }
    }

    /** Un véhicule : tous ses groupes (portes ouvertes de portes[n], n = numéro - 100), ses bogies et ses essieux qui
     *  tournent d'après le parcours. */
    private static void vehicule(String modele, boolean loco, Matrix4f m, boolean vitres, boolean feux, boolean soufAv, boolean soufAr,
                                 float[] portes, double p) {
        ModeleTrain mt = ModeleTrain.get(modele);
        for (ModeleTrain.Groupe g : mt.groupes) {
            if (g.nature == ModeleTrain.FAISCEAU) {                        // phares : cônes additifs dans le noir
                if (vitres && phares > 0.02f) {
                    RenderSystem.blendFunc(GlStateManager.SourceFactor.SRC_ALPHA, GlStateManager.DestFactor.ONE);
                    RenderSystem.setShaderColor(1f, 1f, 1f, phares);
                    eclairer(g.nature);
                    tracer(g, m);
                    RenderSystem.setShaderColor(1f, 1f, 1f, 1f);
                    RenderSystem.defaultBlendFunc();
                }
                continue;
            }
            boolean verre = g.nature == ModeleTrain.VERRE;
            if (verre != vitres) continue;
            if (g.nom.equals("feux") && !feux) continue;
            if (g.nom.equals("soufflet_av") && !soufAv) continue;
            if (g.nom.equals("soufflet_ar") && !soufAr) continue;
            eclairer(g.nom.equals("taches") ? ModeleTrain.INTERIEUR : g.nature);
            Matrix4f mg = m;
            if (g.porte >= 100 && g.porte < 200 && portes != null && g.porte - 100 < portes.length) {
                float o = Voyageurs.lisse(portes[g.porte - 100]);
                if (o > 0) mg = new Matrix4f(m).translate(g.gx * o, g.gy * o, g.gz * o);
            } else if (g.porte >= 0 && g.porte < 4 && visible && portes != null && (modele.equals("voiture_b") || modele.equals("voiture_a"))) {
                float o = Voyageurs.lisse((modele.equals("voiture_a") ? portesLaterales_queue : portesLaterales)[g.porte]);
                if (o > 0) mg = new Matrix4f(m).translate(g.gx * o, g.gy * o, g.gz * o);   // portes latérales (la gare)
            } else if (g.porte == 200 && fauteuil != 0f) {                         // fauteuil pivotant (glissement = axe)
                mg = new Matrix4f(m).translate(g.gx, g.gy, g.gz).rotateY((float) Math.toRadians(fauteuil)).translate(-g.gx, -g.gy, -g.gz);
            }
            boolean seule = g.nom.equals("lettres") || g.nom.equals("taches");      // peintes sur la caisse : jamais vues par derrière
            if (seule) RenderSystem.enableCull();
            tracer(g, mg);
            if (seule) RenderSystem.disableCull();
        }
        if (vitres || sansRoues) return;
        eclairer(ModeleTrain.OPAQUE);
        ModeleTrain bogie = ModeleTrain.get(loco ? "bogie_loco" : "bogie_voiture"), essieu = ModeleTrain.get("essieu");
        float angle = (float) (p / RameRendu.R_ROUE);
        double[] ecarts = loco ? new double[]{-1.9, 0, 1.9} : new double[]{-1.25, 1.25};
        for (double bx : loco ? new double[]{6.4, -6.4} : new double[]{8.0, -8.0}) {
            Matrix4f mb = new Matrix4f(m).translate((float) bx, 0f, 0f);
            for (ModeleTrain.Groupe g : bogie.groupes) tracer(g, mb);
            for (double ex : ecarts) {
                Matrix4f me = new Matrix4f(mb).translate((float) ex, RameRendu.R_ROUE, 0f).rotateZ(-angle);
                for (ModeleTrain.Groupe g : essieu.groupes) tracer(g, me);
            }
        }
    }

    /** Les soufflets ne suivent pas une rame disloquée : on les retire dès que deux caisses voisines s'écartent. */
    private static float ecart(int i) {
        float s = 0;
        for (int k = 0; k < 6; k++) s += Math.abs(rame[i][k] - rame[i + 1][k]);
        return s;
    }

    private static float ecartTete() {
        return ecart(1);
    }

    private static final ResourceLocation TEX_SOUFFLET = new ResourceLocation(fr.heralisz.utils.HeraliszUtils.MODID, "textures/train/soufflet.png");
    private static VertexBuffer vboSoufflet;

    /** Soufflet fixe entre la voiture du joueur et celle de queue (rame en ligne droite). */
    private static void soufflet(Matrix4f mv) {
        if (vboSoufflet == null) {
            BufferBuilder b = new BufferBuilder(1024);
            b.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX_COLOR_NORMAL);
            float x0 = (float) (QUEUE + Voyageurs.VL + 0.14), x1 = -(Voyageurs.VL + 0.14f), w = 1.12f;
            float y0 = Reseau.PLANCHER - 0.16f, y1 = Reseau.PLANCHER + 2.6f + 0.34f, L = (x1 - x0) * 2f;
            float[][] f = {{x0, y0, -w, 0, 1}, {x0, y1, -w, 0, 0}, {x1, y1, -w, L, 0}, {x1, y0, -w, L, 1},
                    {x0, y0, w, 0, 1}, {x1, y0, w, L, 1}, {x1, y1, w, L, 0}, {x0, y1, w, 0, 0},
                    {x0, y1, -w, 0, 0}, {x0, y1, w, 0, 1}, {x1, y1, w, L, 1}, {x1, y1, -w, L, 0},
                    {x0, Reseau.PLANCHER - 0.01f, -w, 0, 1}, {x1, Reseau.PLANCHER - 0.01f, -w, L, 1},
                    {x1, Reseau.PLANCHER - 0.01f, w, L, 0.98f}, {x0, Reseau.PLANCHER - 0.01f, w, 0, 0.98f}};
            for (float[] s : f) b.vertex(s[0], s[1], s[2]).uv(s[3], s[4]).color(255, 255, 255, 255).normal(0, 1, 0).endVertex();
            vboSoufflet = new VertexBuffer(VertexBuffer.Usage.STATIC);
            vboSoufflet.bind();
            vboSoufflet.upload(b.end());
        }
        prog.safeGetUniform("Eclat").set(0.45f * Math.max(dedans, 5f) / PLEIN, 0.5f, 1f, 0f);
        RenderSystem.disableCull();
        ModeleTrain.lier(TEX_SOUFFLET);
        vboSoufflet.bind();
        tracer(vboSoufflet, mv);
        RenderSystem.enableCull();
    }

    // ---------------------------------------------------------------------------------------------- épave du refuge
    /** Épave du train de la cinématique (CineDecor : réglée sur le serveur par /cinematique epave, sinon celle du refuge
     *  du jar) : chaque pièce = modèle, position (x, y, z de l'origine : dessus du rail, milieu), lacet et roulis (degrés). */
    private record Piece(String modele, boolean loco, double x, double y, double z, float lacet, float roulis) {}

    private static java.util.List<Piece> epave = java.util.List.of();
    /** Épave : les caisses couchées sont dessinées sans bogies ni essieux (arrachés au crash, ils traînent à côté) ;
     *  accrochés à une caisse sur le flanc, ils dépassaient en l'air ou dans la roche. */
    private static boolean sansRoues;
    private static java.util.List<fr.heralisz.utils.cine.CineDecor.Piece> source;

    private static java.util.List<Piece> epave() {
        var ep = fr.heralisz.utils.cine.CineDecor.client().epave();
        if (ep != source) {
            source = ep;
            java.util.List<Piece> l = new java.util.ArrayList<>();
            for (var p : ep) {
                String m = p.modele();
                l.add(new Piece(m, m.equals("loco") || m.equals("bogie_loco"), p.x(), p.y(), p.z(), p.lacet(), p.roulis()));
            }
            epave = l;
            FEUX.clear();
        }
        return epave;
    }

    /** Feux de l'épave (x, y, z du monde, taille) : posés le long des caisses couchées, un par caisse et un entre elles. */
    private static final java.util.List<double[]> FEUX = new java.util.ArrayList<>();
    /** Modèles et images que seule l'épave emploie : rendus en quittant le refuge. */
    private static final String[] SEULE = {"epave_voiture", "epave_motrice", "epave_voiture_loin", "epave_motrice_loin", TETE_MODELE};
    private static boolean epaveChargee;

    /** Le modèle déformé d'une caisse accidentée. */
    private static String casse(String m) {
        return switch (m) {
            case "voiture_a", "voiture_b", "voiture_c", "fourgon" -> "epave_voiture";
            case "automotrice", "loco" -> "epave_motrice";
            default -> m;
        };
    }

    /** Les feux de l'épave (vides loin d'elle) : la cinématique et {@link TrainClient} y font monter flammes et fumée. */
    public static java.util.List<double[]> feux() {
        return FEUX;
    }

    /** L'épave est-elle à moins de d blocs, dans ce monde ? */
    public static boolean epavePres(net.minecraft.world.level.Level l, Vec3 cam, double d) {
        if (l == null || epave().isEmpty() || !fr.heralisz.utils.cine.CineDecor.client().dans(l)) return false;
        Piece p = epave.get(0);
        return Math.abs(p.x - cam.x) + Math.abs(p.z - cam.z) < d && Math.abs(p.y - cam.y) < 80;
    }

    /** L'épave couchée du refuge, dessinée pour tout le monde à moins de 160 blocs : lumière du monde à sa place, et trois feux. */
    public static void dessinerEpave(Matrix4f pose, Matrix4f proj, Vec3 cam, float partial, boolean vitres) {
        var l = Minecraft.getInstance().level;
        ShaderInstance sh = TrainClient.shEpave;
        if (l == null || sh == null) return;
        if (!epavePres(l, cam, 160)) {
            if (epaveChargee && !visible && !fr.heralisz.utils.cine.CineDecor.client().dans(l)) {   // il a quitté le refuge
                epaveChargee = false;
                FEUX.clear();
                for (String m : SEULE) ModeleTrain.oublier(m);
            }
            return;
        }
        epaveChargee = true;
        if (vitres) return;                                                      // plus une vitre entière
        if (FEUX.isEmpty()) poserFeux();
        vue = pose;
        projection = proj;
        prog = sh;
        cine = false;
        RenderSystem.setShader(() -> sh);
        Minecraft.getInstance().gameRenderer.lightTexture().turnOnLightLayer();
        RenderSystem.enableDepthTest();
        RenderSystem.disableBlend();
        RenderSystem.depthMask(true);
        RenderSystem.enableCull();
        double temps = l.getGameTime() % 24000 + partial;
        for (int i = 0; i < 3; i++) {
            if (i < FEUX.size()) {                                               // la lumière des flammes vacille
                double[] f = FEUX.get(i);
                float k = (float) (2.3 * f[3] * (0.82 + 0.12 * Math.sin(temps * 0.71 + i * 2.1) + 0.10 * Math.sin(temps * 1.93 + i)));
                org.joml.Vector3f v = pose.transformPosition(new org.joml.Vector3f((float) (f[0] - cam.x), (float) (f[1] + 0.9 - cam.y), (float) (f[2] - cam.z)));
                sh.safeGetUniform("Feu" + i).set(v.x, v.y, v.z, k);
            } else {
                sh.safeGetUniform("Feu" + i).set(0f, 0f, 0f, 0f);
            }
        }
        float sDedans = dedans, sDehors = dehors, sPhares = phares;
        for (Piece pc : epave) {
            var bp = net.minecraft.core.BlockPos.containing(pc.x, pc.y + 1.5, pc.z);
            // lumière du monde à sa place : blocs ou ciel (de jour en plein air, l'épave n'est pas noire)
            int ciel = l.getBrightness(net.minecraft.world.level.LightLayer.SKY, bp) - l.getSkyDarken();
            dehors = Math.max(Math.max(l.getBrightness(net.minecraft.world.level.LightLayer.BLOCK, bp), ciel), 4);
            dedans = Math.max(dehors - 1, 3);
            phares = 0f;
            Matrix4f m = new Matrix4f().translate((float) (pc.x - cam.x), (float) (pc.y - cam.y), (float) (pc.z - cam.z))
                    .rotateY((float) Math.toRadians(-pc.lacet)).rotateX((float) Math.toRadians(pc.roulis));
            sansRoues = true;
            String nom = casse(pc.modele);
            double ex = pc.x - cam.x, ey = pc.y - cam.y, ez = pc.z - cam.z;
            if (!nom.equals(pc.modele) && ex * ex + ey * ey + ez * ez > RameRendu.LOIN * RameRendu.LOIN) nom += "_loin";       // 26/12 : moins de 600 faces au-delà de 48 blocs
            vehicule(nom, pc.loco, m, false, false, false, false, null, 0);
            sansRoues = false;
        }
        dedans = sDedans;
        dehors = sDehors;
        phares = sPhares;
        VertexBuffer.unbind();
        Minecraft.getInstance().gameRenderer.lightTexture().turnOffLightLayer();
        RenderSystem.setShaderColor(1f, 1f, 1f, 1f);
    }

    /** Les feux : deux contre la voiture (son bout enfoncé, et l'autre, face au réveil), un devant le nez de la motrice. */
    private static void poserFeux() {
        double y = fr.heralisz.utils.cine.CineDecor.client().reveil().y;
        for (Piece p : epave) {
            String m = casse(p.modele);
            if (m.equals(p.modele)) continue;
            double a = Math.toRadians(p.lacet);
            for (double d : m.equals("epave_motrice") ? new double[]{8.2} : new double[]{9.6, -6.0}) {
                if (FEUX.size() < 3) FEUX.add(new double[]{p.x + Math.cos(a) * d, y, p.z + Math.sin(a) * d, d > 9 ? 0.75 : 1.0});
            }
        }
    }

    /** Un décor : tous ses groupes ; propre : éclat de ses ampoules. */
    private static void decor(String nom, Matrix4f m, float propre) {
        var e = prog.safeGetUniform("Eclat");
        prog.safeGetUniform("Regle").set((float) fr.heralisz.utils.cine.CineLumiere.mobiles(), 1f);
        for (ModeleTrain.Groupe g : ModeleTrain.get(nom).groupes) {
            if (g.nature == ModeleTrain.LUMIERE) e.set(0f, 0f, 0f, propre);
            else e.set(1f, 0.3f, 1f, 0f);
            tracer(g, m);
        }
    }

    private static void decor(Matrix4f base, Vec3 cam, double p) {
        if (mode == 0) {                                                    // le tunnel sans fin : les sections devant et derrière
            double dec = -(p % SECTION);
            for (int k = -2; k <= 2; k++) decor("cine/tunnel", new Matrix4f(base).translate((float) (dec + k * SECTION), 0f, 0f), 3f);
        } else if (mode == 2) {                                             // la gare, de nuit ; le ciel suit la caméra
            decor("cine/gare", base, 3f);
            for (int k = 0; k <= 1; k++) decor("cine/tunnel", new Matrix4f(base).translate((float) (GARE_TUNNEL + k * SECTION), 0f, 0f), 3f);
            prog.safeGetUniform("Regle").set(0f, 0.18f);
            prog.safeGetUniform("Eclat").set(0f, 0f, 0f, 1f);
            Matrix4f m = new Matrix4f().translate(0f, (float) (oy - cam.y), 0f);
            RenderSystem.disableCull();
            for (ModeleTrain.Groupe g : ModeleTrain.get("cine/ciel").groupes) tracer(g, m);
            RenderSystem.enableCull();
        } else {
            for (int k = 1; k <= 3; k++) decor("cine/tunnel", new Matrix4f(base).translate((float) (PORTAIL - k * SECTION), 0f, 0f), 3f);
            decor("cine/terminus", new Matrix4f(base).translate((float) PORTAIL, 0f, 0f), 3f);
        }
    }

    /** Lumière passante des lampes du tunnel pour un point de la rame (0..1) : l'intérieur s'éclaire quand une lampe
     *  passe devant les fenêtres. */
    public static float lampeProche(double xRame) {
        double best = 99;
        for (double lx : LAMPES_X) {
            double d = Math.abs(((xRame + parcours - lx) % SECTION + SECTION * 1.5) % SECTION - SECTION / 2);
            best = Math.min(best, d);
        }
        return (float) Math.max(0, 1 - best / 4.5);
    }

    /** Lampes de paroi du tunnel, dans une section (outils/cine_decor/decor.py), à gauche puis à droite. */
    private static final double[] LAMPES_X = {6, 18, 30, 42};

    /** Place le long du train de la i-ième lampe du tunnel devant (i >= 0) ou derrière (i < 0) l'abscisse x (mode 0) ; son côté dans cote[0]. */
    public static double lampeTunnel(double x, int i, float[] cote) {
        double u = (x + parcours - 6.0) / 12.0;
        long n = (long) Math.floor(u) + 1 + i;
        cote[0] = Math.floorMod(n, 2L) == 0 ? -1f : 1f;
        return n * 12.0 + 6.0 - parcours;
    }

    /** Avant la cinématique : les décors et tous les modèles de la rame avec leurs images (mipmaps comprises) ; sinon ils se
     *  chargent au moment où ils apparaissent, et l'image saute. */
    public static void precharger() {
        for (String d : DECORS) charger(d);
        for (String nom : new String[]{"voiture_a", "voiture_b", TETE_MODELE, "bogie_voiture", "essieu"}) charger(nom);
        ModeleTrain.lier(TEX_SOUFFLET);
        VertexBuffer.unbind();
    }

    private static void charger(String nom) {
        for (ModeleTrain.Groupe g : ModeleTrain.get(nom).groupes) ModeleTrain.lier(g.texture);
    }
}
