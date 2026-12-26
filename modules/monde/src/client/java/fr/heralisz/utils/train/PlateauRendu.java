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
 * Plateau de la cinématique (rien que chez le client) : la vraie rame du train (modèles de RameRendu : voiture de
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
        for (String d : DECORS) RameRendu.oublier(d);
    }

    // ---------------------------------------------------------------------------------------------- rendu
    /** Dessin en cours : regard, projection, programme « cine » (places comptées depuis la caméra, axes du monde, lampes de la scène). */
    private static Matrix4f vue, projection;
    private static ShaderInstance prog;
    /** Passe opaque en cours : les points vides d'une image trouée (feuillage, lambrequin) sont rejetés. */
    private static boolean plein;
    private static com.mojang.blaze3d.shaders.Uniform uPlace, uEclat, uDedans, uPleine, uRegle;
    private static final Matrix4f TMP = new Matrix4f(), PIECE = new Matrix4f(), ROUE = new Matrix4f();
    private static final org.joml.FrustumIntersection CHAMP = new org.joml.FrustumIntersection();
    private static final org.joml.Vector3f CAM = new org.joml.Vector3f();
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
        plein = !vitres;
        if (sh != prog) {
            prog = sh;
            uPlace = sh.getUniform("Place");
            uEclat = sh.getUniform("Eclat");
            uDedans = sh.getUniform("EclatDedans");
            uPleine = sh.getUniform("EclatPleine");
            uRegle = sh.getUniform("Regle");
        }
        sh.MODEL_VIEW_MATRIX.set(pose);
        sh.PROJECTION_MATRIX.set(proj);
        sh.COLOR_MODULATOR.set(1f, 1f, 1f, 1f);
        ModeleTrain.lier(TEX_SOUFFLET);
        sh.setSampler("Sampler0", RenderSystem.getShaderTexture(0));
        sh.apply();
        RameRendu.imageInconnue();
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
        // la rame, du véhicule le plus proche au plus lointain (vitres : l'inverse) : voiture de queue, voiture du joueur, motrice
        double ici = cam.x - ox - xt;
        int[] ordre = ici < QUEUE / 2 ? new int[]{0, 1, 2} : ici > TETE / 2 ? new int[]{2, 1, 0} : ici < 0 ? new int[]{1, 0, 2} : new int[]{1, 2, 0};
        for (int k = 0; k < 3; k++) {
            switch (ordre[vitres ? 2 - k : k]) {
                case 0 -> vehicule("voiture_a", placer(base, xt + QUEUE, 0, partial), vitres, true, true, false, new float[]{porteAvQueue, 0, 0, 0, cloisonAvQueue, cloisonArQueue},
                        portesLaterales_queue, dedans, p);
                case 1 -> vehicule("voiture_b", placer(base, xt, 1, partial), vitres, false, false, true, new float[]{porteBout, porteArJoueur, 0, 0, porteCloison, cloisonArJoueur},
                        portesLaterales, dedans, p);
                default -> {
                    if (locoVisible) vehicule(TETE_MODELE, placer(base, xt + TETE, 2, partial), vitres, false, false, false,
                            new float[]{0, porteArriereTete, 0, 0, porteCabine, porteVestTete}, null, dedansTete, p);
                }
            }
        }
        if (!vitres) {
            if (locoVisible && ecartTete() < 0.02f) soufflet(new Matrix4f(base).translate((float) (xt + TETE), 0f, 0f));
            if (ecart(0) < 0.02f) soufflet(placer(base, xt, 1, partial));
            decor(base, cam, p);                                            // après la rame : ce qu'elle cache n'est pas peint
        }
        prog.clear();
        RameRendu.imageInconnue();
        VertexBuffer.unbind();
        RenderSystem.defaultBlendFunc();
        RenderSystem.enableCull();
        RenderSystem.depthMask(true);
        RenderSystem.disableBlend();
    }

    /** Le modèle suivant, à sa place ; vrai s'il a une chance d'être vu (boîte : x de x0 à x1, y et z larges). */
    private static boolean poser(Matrix4f m, float x0, float x1, float y0, float y1, float z) {
        CHAMP.set(TMP.set(projection).mul(vue).mul(m), false);
        if (!CHAMP.testAab(x0, y0, -z, x1, y1, z)) return false;
        placeIci(m);
        TMP.set(m).invertAffine().getTranslation(CAM);                      // la caméra, dans le repère du modèle
        return true;
    }

    private static void placeIci(Matrix4f m) {
        uPlace.set(m);
        uPlace.upload();
    }

    /** Lumière des sommets selon ce qu'ils sont (RameMaille.lumiere) : lumière cuite, ambiance, lampes, lumière propre. */
    private static void eclats(float cuite, float ambiance, float dedans, float propre, float lampes, float brume, float doux) {
        uEclat.set(cuite, ambiance, 1f, 0f);
        uDedans.set(dedans, 0.25f, 1f, 0f);
        uPleine.set(0f, 0f, 0f, propre);
        uRegle.set(lampes, brume, doux, plein ? 2f : 1f);
        uEclat.upload();
        uDedans.upload();
        uPleine.upload();
        uRegle.upload();
    }

    private static void mailles(java.util.List<RameMaille> l) {
        for (int i = 0; i < l.size(); i++) {
            RameRendu.image(l.get(i).texture);
            l.get(i).dessiner(CHAMP, CAM.x, CAM.z);
        }
    }

    /** Un véhicule : caisse, intérieur, portes (interieures[n], n = numéro - 100 ; laterales), bogies et essieux qui tournent d'après le parcours. */
    private static void vehicule(String modele, Matrix4f m, boolean vitres, boolean feux, boolean soufAv, boolean soufAr, float[] interieures, float[] laterales, float clair, double p) {
        RameRendu.Caisse c = RameRendu.caisse(modele);
        boolean tete = modele.equals(TETE_MODELE);
        if (!poser(m, -12f, tete && vitres && phares > 0.02f ? 42f : 12f, -2.2f, 5.6f, tete && vitres ? 5.2f : 2.6f)) return;
        eclats(0.02f, 1f, clair / PLEIN, vitres ? 1f : 0.4f + 2.2f * clair / PLEIN, 8f, 1f, 0.42f);
        if (vitres) {
            RenderSystem.enableCull();
            seules(c, "taches");
            seules(c, "lettres");
            RenderSystem.disableCull();                                     // les vitres se voient des deux côtés
            RameRendu.image(c.image);
            if (c.vboVerres != null && c.baies[14] > 0) {
                c.vboVerres.lier();
                TamponTrain.faces(c.baies[0], c.baies[14]);
            }
            pieces(c.verres, c.vboVerres, m, false, false, false, interieures, laterales);
            if (phares > 0.02f) {                                           // phares : cônes additifs dans le noir
                RenderSystem.blendFunc(GlStateManager.SourceFactor.SRC_ALPHA, GlStateManager.DestFactor.ONE);
                force(phares);
                seules(c, "faisceau");
                force(1f);
                RenderSystem.defaultBlendFunc();
            }
            return;
        }
        boolean abord = Math.abs(CAM.x) < 11.6f && Math.abs(CAM.z) < 2.1f && CAM.y > 0.9f && CAM.y < 5f;
        if (abord) mailles(c.dedans);
        pieces(c.pieces, c.vboPieces, m, feux, soufAv, soufAr, interieures, laterales);
        mailles(c.dehors);
        if (!abord) mailles(c.dedans);
        if (abord) return;                                                  // de l'intérieur, ses roues ne se voient pas
        RameMaille bogie = une("bogie_voiture"), essieu = une("essieu");
        if (bogie == null || essieu == null) return;
        float angle = (float) (p / RameRendu.R_ROUE);
        double cote = CAM.z * 0.5;
        for (int b = -1; b <= 1; b += 2) {
            if (!CHAMP.testAab(b * 8f - 2.8f, -0.1f, -1.7f, b * 8f + 2.8f, 1.1f, 1.7f)) continue;
            placeIci(PIECE.set(m).translate(b * 8f, 0f, 0f));
            RameRendu.image(bogie.texture);
            bogie.dessinerCote(cote);
            for (int e = -1; e <= 1; e += 2) {
                placeIci(ROUE.set(PIECE).translate(e * 1.25f, RameRendu.R_ROUE, 0f).rotateZ(-angle));
                essieu.dessinerCote(cote);
            }
        }
    }

    private static RameMaille une(String modele) {
        java.util.List<RameMaille> l = RameRendu.caisse(modele).dehors;
        return l.isEmpty() ? null : l.get(0);
    }

    private static void force(float a) {
        prog.COLOR_MODULATOR.set(1f, 1f, 1f, a);
        prog.COLOR_MODULATOR.upload();
    }

    /** Une pièce de la passe des vitres, à sa place. */
    private static void seules(RameRendu.Caisse c, String nom) {
        for (RameRendu.Piece q : c.verres) {
            if (!q.nom().equals(nom)) continue;
            RameRendu.image(q.image());
            c.vboVerres.lier();
            TamponTrain.faces(q.a(), q.b());
        }
    }

    /** Ce qui bouge ou manque parfois : portes, fauteuil du conducteur, cadres des soufflets, feux de fin de convoi. */
    private static void pieces(java.util.List<RameRendu.Piece> l, TamponTrain vbo, Matrix4f m, boolean feux, boolean soufAv, boolean soufAr,
                               float[] interieures, float[] laterales) {
        if (vbo == null) return;
        vbo.lier();
        int a = 0, b = 0;
        ResourceLocation liee = null;
        for (RameRendu.Piece q : l) {
            String nom = q.nom();
            int porte = q.porte();
            if (nom.equals("faisceau") || nom.equals("lettres") || nom.equals("taches") || nom.equals("feux") && !feux || nom.equals("soufflet_av") && !soufAv
                    || nom.equals("soufflet_ar") && !soufAr) continue;
            float o = porte >= 100 && porte < 100 + interieures.length ? Voyageurs.lisse(interieures[porte - 100])
                    : porte >= 0 && porte < 4 && laterales != null ? Voyageurs.lisse(laterales[porte]) : 0f;
            boolean pivot = porte == 200 && fauteuil != 0f;                 // fauteuil pivotant (glissement = axe)
            boolean bouge = o > 0f || pivot;
            if (q.a() != b || bouge || !q.image().equals(liee)) {             // la motrice prend ses portes dans l'image des voitures
                TamponTrain.faces(a, b);
                a = q.a();
                RameRendu.image(liee = q.image());
            }
            b = q.b();
            if (!bouge) continue;
            a = b;
            PIECE.set(m).translate(pivot ? q.gx() : q.gx() * o, pivot ? q.gy() : q.gy() * o, pivot ? q.gz() : q.gz() * o);
            if (pivot) PIECE.rotateY((float) Math.toRadians(fauteuil)).translate(-q.gx(), -q.gy(), -q.gz());
            placeIci(PIECE);
            TamponTrain.faces(q.a(), q.b());
            placeIci(m);
        }
        TamponTrain.faces(a, b);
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
        if (!poser(mv, -13.5f, -10.5f, 0.5f, 4.6f, 1.4f)) return;
        eclats(0.45f * Math.max(dedans, 5f) / PLEIN, 0.5f, 0f, 0f, 8f, 1f, 0f);
        RenderSystem.disableCull();
        RameRendu.image(TEX_SOUFFLET);
        vboSoufflet.bind();
        TamponTrain.faces(0, 4);
        RenderSystem.enableCull();
    }

    // ---------------------------------------------------------------------------------------------- épave du refuge
    /** Épave du train de la cinématique (CineDecor : réglée sur le serveur par /cinematique epave, sinon celle du refuge
     *  du jar) : chaque pièce = modèle, position (x, y, z de l'origine : dessus du rail, milieu), lacet et roulis (degrés). */
    private record Piece(String modele, boolean loco, double x, double y, double z, float lacet, float roulis) {}

    private static java.util.List<Piece> epave = java.util.List.of();
    /** Interrupteur des essais (HeraliZ Capture) : ce que coûte l'épave. */
    static boolean epaveVisible = true;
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
    private static final String[] SEULE = {"epave_voiture", "epave_motrice", "epave_voiture_loin", "epave_motrice_loin"};
    private static boolean epaveChargee;

    /** L'épave et ses images, lues en arrière-plan : en arrivant au refuge, ou avant la fin de la cinématique. */
    public static void demanderEpave() {
        for (String m : SEULE) RameRendu.demander(m);
    }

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
                for (String m : SEULE) RameRendu.oublier(m);
                RameRendu.oublier(TETE_MODELE);
            }
            return;
        }
        if (!epaveChargee) demanderEpave();
        epaveChargee = true;
        if (vitres || !epaveVisible) return;                                     // plus une vitre entière
        if (FEUX.isEmpty()) poserFeux();
        vue = pose;
        projection = proj;
        Minecraft.getInstance().gameRenderer.lightTexture().turnOnLightLayer();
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
        ModeleTrain.lier(TEX_SOUFFLET);
        sh.setSampler("Sampler0", RenderSystem.getShaderTexture(0));
        sh.setSampler("Sampler2", RenderSystem.getShaderTexture(2));
        sh.PROJECTION_MATRIX.set(proj);
        sh.COLOR_MODULATOR.set(1f, 1f, 1f, 1f);
        sh.FOG_START.set(RenderSystem.getShaderFogStart());
        sh.FOG_END.set(RenderSystem.getShaderFogEnd());
        sh.FOG_COLOR.set(RenderSystem.getShaderFogColor());
        RenderSystem.setupShaderLights(sh);
        sh.apply();
        RameRendu.imageInconnue();
        RenderSystem.enableDepthTest();
        RenderSystem.depthFunc(org.lwjgl.opengl.GL11.GL_LEQUAL);
        RenderSystem.disableBlend();
        RenderSystem.depthMask(true);
        RenderSystem.enableCull();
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
            String nom = casse(pc.modele);
            double ex = pc.x - cam.x, ey = pc.y - cam.y, ez = pc.z - cam.z;
            boolean caisse = !nom.equals(pc.modele);
            if (caisse && ex * ex + ey * ey + ez * ez > RameRendu.LOIN * RameRendu.LOIN) nom += "_loin";
            caisseBrulee(nom, m, sh, ex * ex + ey * ey + ez * ez);
        }
        dedans = sDedans;
        dehors = sDehors;
        phares = sPhares;
        sh.clear();
        RameRendu.imageInconnue();
        VertexBuffer.unbind();
        Minecraft.getInstance().gameRenderer.lightTexture().turnOffLightLayer();
        RenderSystem.setShaderColor(1f, 1f, 1f, 1f);
    }

    /** Une pièce de l'épave (sans bogies ni essieux : arrachés au crash, ils traînent à côté), lumière du monde à sa place ; pas encore chargée, elle
     *  n'est dessinée que tout près. */
    private static void caisseBrulee(String nom, Matrix4f m, ShaderInstance sh, double d2) {
        CHAMP.set(TMP.set(projection).mul(vue).mul(m), false);
        if (!CHAMP.testAab(-13f, -3f, -4f, 13f, 7f, 4f) || d2 > RameRendu.LOIN * RameRendu.LOIN && !RameRendu.prete(nom)) return;
        TMP.set(m).invertAffine().getTranslation(CAM);
        sh.MODEL_VIEW_MATRIX.set(TMP.set(vue).mul(m));
        sh.MODEL_VIEW_MATRIX.upload();
        var tole = sh.getUniform("Lumiere");
        var interieur = sh.getUniform("LumiereDedans");
        tole.set(dehors, 0f);
        interieur.set(dedans, 0f);
        tole.upload();
        interieur.upload();
        mailles(RameRendu.caisse(nom).dehors);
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

    /** Un décor, posé à x : ses tranches dans le champ, de la plus proche à la plus lointaine. */
    private static void decor(String nom, Matrix4f base, double x, float x0, float x1) {
        PIECE.set(base).translate((float) x, 0f, 0f);
        if (poser(PIECE, x0, x1, -3f, 24f, 40f)) mailles(RameRendu.caisse(nom).dehors);
    }

    private static void decor(Matrix4f base, Vec3 cam, double p) {
        eclats(1f, 0.3f, 1f, 3f, fr.heralisz.utils.cine.CineLumiere.mobiles(), 1f, 0f);      // lumière cuite dans l'image ; seules les lampes qui bougent s'ajoutent
        if (mode == 0) {                                                    // le tunnel sans fin : les sections devant et derrière
            double dec = -(p % SECTION);
            for (int k = -2; k <= 2; k++) decor("cine/tunnel", base, dec + k * SECTION, 0f, SECTION);
        } else if (mode == 2) {                                             // la gare, de nuit ; le ciel suit la caméra
            decor("cine/gare", base, 0, -400f, 200f);
            for (int k = 0; k <= 1; k++) decor("cine/tunnel", base, GARE_TUNNEL + k * SECTION, 0f, SECTION);
            Matrix4f m = new Matrix4f().translate(0f, (float) (oy - cam.y), 0f);
            if (!poser(m, -2000f, 2000f, -2000f, 2000f, 2000f)) return;
            uEclat.set(0f, 0f, 0f, 1f);
            uPleine.set(0f, 0f, 0f, 1f);
            uRegle.set(0f, 0.18f, 0f, 2f);
            uEclat.upload();
            uPleine.upload();
            uRegle.upload();
            RenderSystem.disableCull();
            mailles(RameRendu.caisse("cine/ciel").dehors);
            RenderSystem.enableCull();
        } else {
            for (int k = 1; k <= 2; k++) decor("cine/tunnel", base, PORTAIL - k * SECTION, 0f, SECTION);
            decor("cine/terminus", base, PORTAIL, -10f, 90f);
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

    /** Ce que la cinématique affiche : décors, rame ; lus en arrière-plan dès qu'elle est annoncée, envoyés à la carte graphique pendant que l'écran est noir. */
    private static final String[] TOUT = {"cine/gare", "cine/tunnel", "cine/terminus", "cine/ciel", "voiture_a", "voiture_b", TETE_MODELE, "bogie_voiture", "essieu"};

    public static void demander() {
        for (String nom : TOUT) RameRendu.demander(nom);
        ModeleTrain.demander(TEX_SOUFFLET);
    }

    /** Tout est-il sur la carte graphique ? */
    public static boolean charge() {
        for (String nom : TOUT) if (!RameRendu.prete(nom)) return false;
        return ModeleTrain.prete(TEX_SOUFFLET);
    }
}
