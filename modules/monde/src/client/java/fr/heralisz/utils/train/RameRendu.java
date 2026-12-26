package fr.heralisz.utils.train;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.shaders.Uniform;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import fr.heralisz.utils.HeraliszUtils;
import fr.heralisz.utils.mixin.CarteLumiereAccessor;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.FogRenderer;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.phys.Vec3;
import org.joml.FrustumIntersection;
import org.joml.Matrix4f;

/**
 * La rame : chaque véhicule posé sur ses deux bogies (Horaire.placer), ses bogies orientés chacun sur la voie, les essieux qui tournent d'autant que le
 * train avance, les portes du côté du quai qui coulissent à l'arrêt, les portes d'intercirculation qui s'ouvrent quand quelqu'un s'en approche (Voyageurs).
 * <p>
 * 26/12, fluidité (il coûtait 29 ms par image à quai, plus que tout le terrain) :
 * la rame opaque est dessinée AVANT le terrain, du véhicule le plus proche au plus lointain : ce qu'elle cache n'est plus peint ;
 * seules partent les tranches de voiture dans le champ et les faces tournées vers la caméra ({@link RameMaille}) ;
 * l'intérieur n'est dessiné qu'à moins de {@link #PRES} blocs, ou si un joueur est à bord ou sur le seuil d'une porte ({@link #OCCUPEE}) ; sinon une
 * image de cet intérieur est tendue derrière les baies (outils/train/leger.py), et ses bagages ne sont pas dessinés non plus ;
 * au-delà de {@link #LOIN} blocs, chaque véhicule vide prend une version de moins de 600 faces, bogies compris ;
 * un seul programme, sans rejet de points, les portes fermées et la caisse en un ou deux envois.
 */
public final class RameRendu {
    static final float R_ROUE = 0.46f;
    /** Distances (blocs) : intérieur dessiné en deçà ; version de loin au-delà (à bord, les autres voitures se voient à peine) ; bogies et roues en deçà. */
    static final double PRES = 18, LOIN = 48, LOIN_A_BORD = 24, ROUES = 40;
    /** Interrupteurs des essais (HeraliZ Capture) : la rame dessinée ou non ; avant le terrain ou après les entités, comme avant le 26/12. */
    static boolean visible = true, avantTerrain = true;
    /** Les deux lumières du soleil de Minecraft (Lighting.setupLevel), dans le repère du monde. */
    private static final double[] JOUR0 = {0.2 / 1.23693, 1 / 1.23693, -0.7 / 1.23693}, JOUR1 = {-0.2 / 1.23693, 1 / 1.23693, 0.7 / 1.23693};

    private RameRendu() {}

    // ------------------------------------------------------------------------------------------------- modèles

    /** Morceau d'un véhicule qui bouge ou qui n'est pas toujours là : porte (numéro), cadre de soufflet, feux de fin de convoi. */
    record Piece(String nom, ResourceLocation image, int porte, float gx, float gy, float gz, int a, int b) {}

    /** Un modèle : lu et rangé hors du fil d'affichage ({@link #lire}), puis envoyé à la carte graphique ({@link #envoyer}). */
    static final class Caisse {
        final List<RameMaille> dehors = new ArrayList<>(), dedans = new ArrayList<>();
        final List<Piece> pieces = new ArrayList<>(), verres = new ArrayList<>();
        ResourceLocation image;
        TamponTrain vboPieces, vboVerres;
        /** Vitres des baies (0..6 à gauche, 7..13 à droite : Blindage.fenetreDe) : première face de chacune, et la fin ; -1 : pas une voiture. */
        final int[] baies = new int[15];

        private List<TamponTrain> tampons() {
            List<TamponTrain> l = new ArrayList<>();
            for (RameMaille m : dehors) l.add(m.tampon);
            for (RameMaille m : dedans) l.add(m.tampon);
            if (vboPieces != null) l.add(vboPieces);
            if (vboVerres != null) l.add(vboVerres);
            return l;
        }

        /** Un tampon après l'autre, jusqu'à cette heure ; vrai quand tout est sur la carte. */
        private boolean envoyer(long fin) {
            for (TamponTrain t : tampons()) {
                if (t.envoye()) continue;
                if (System.nanoTime() >= fin) return false;
                t.envoyer();
            }
            return true;
        }

        void fermer() {
            for (TamponTrain t : tampons()) t.fermer();
        }

        boolean emploie(ResourceLocation tex) {
            for (RameMaille m : dehors) if (m.texture.equals(tex)) return true;
            for (RameMaille m : dedans) if (m.texture.equals(tex)) return true;
            return false;
        }
    }

    private static final Map<String, Caisse> CAISSES = new HashMap<>();
    /** Modèles en cours de lecture. */
    private static final Map<String, CompletableFuture<Caisse>> LECTURES = new java.util.LinkedHashMap<>();
    private static TamponTrain vboFond;
    private static final Map<String, int[]> FONDS = new HashMap<>();
    private static final ResourceLocation TEX_FOND = image("fond"), TEX_SOUFFLET = image("soufflet");

    private static ResourceLocation image(String nom) {
        return new ResourceLocation(HeraliszUtils.MODID, "textures/train/" + nom + ".png");
    }

    /** À part : ce qui bouge ou manque parfois. */
    private static boolean aPart(RameMaille.Groupe g) {
        return g.porte() >= 0 || g.nom().startsWith("soufflet") || g.nom().equals("feux");
    }

    /** Ce modèle, tout de suite (lu sur place s'il n'a pas été demandé d'avance : {@link #demander}). */
    static Caisse caisse(String nom) {
        Caisse c = CAISSES.get(nom);
        if (c != null) return c;
        CompletableFuture<Caisse> f = LECTURES.remove(nom);
        c = f != null ? f.join() : lire(nom);
        c.envoyer(Long.MAX_VALUE);
        CAISSES.put(nom, c);
        return c;
    }

    /** Fait lire ce modèle, puis ses images, en arrière-plan. */
    static void demander(String nom) {
        if (!CAISSES.containsKey(nom)) LECTURES.computeIfAbsent(nom, n -> CompletableFuture.supplyAsync(() -> {
            try {
                return lire(n);
            } catch (RuntimeException ex) {
                HeraliszUtils.LOG.error("Modèle de train illisible : {}", n, ex);
                return new Caisse();
            }
        }, net.minecraft.Util.backgroundExecutor()));
    }

    /** Le modèle et toutes ses images sont-ils sur la carte graphique ? */
    static boolean prete(String nom) {
        Caisse c = CAISSES.get(nom);
        if (c == null) return false;
        for (RameMaille m : c.dehors) if (!ModeleTrain.prete(m.texture)) return false;
        for (RameMaille m : c.dedans) if (!ModeleTrain.prete(m.texture)) return false;
        return true;
    }

    /** À chaque image du jeu : une part de ce qui a été lu part à la carte graphique, 1,2 ms au plus. */
    static void avancer() {
        if (LECTURES.isEmpty() && !ModeleTrain.enCours()) return;
        long fin = System.nanoTime() + 1_200_000L;
        for (var it = LECTURES.entrySet().iterator(); it.hasNext() && System.nanoTime() < fin; ) {
            var e = it.next();
            if (!e.getValue().isDone()) continue;
            Caisse c = e.getValue().join();
            if (!c.envoyer(fin)) return;
            it.remove();
            CAISSES.put(e.getKey(), c);
            for (RameMaille m : c.dehors) ModeleTrain.demander(m.texture);
            for (RameMaille m : c.dedans) ModeleTrain.demander(m.texture);
        }
        ModeleTrain.avancer(fin);
    }

    /** N'importe quel fil : le fichier lu, ses faces rangées. */
    private static Caisse lire(String nom) {
        Caisse c = new Caisse();
        List<RameMaille.Groupe> tous = RameMaille.lire(nom);
        java.util.Arrays.fill(c.baies, -1);
        if (tous.isEmpty()) return c;
        boolean voiture = nom.startsWith("voiture") && !nom.endsWith("_loin") || nom.equals("fourgon");
        boolean coupee = voiture || nom.equals(PlateauRendu.TETE_MODELE), decor = nom.indexOf('/') >= 0, epave = nom.startsWith("epave");
        Map<ResourceLocation, List<RameMaille.Groupe>> dehors = new java.util.LinkedHashMap<>(), dedans = new java.util.LinkedHashMap<>();
        for (RameMaille.Groupe g : tous) {
            if (aPart(g) || g.nature() == ModeleTrain.VERRE || g.nature() == ModeleTrain.FAISCEAU) continue;
            (coupee && g.nature() != ModeleTrain.OPAQUE ? dedans : dehors).computeIfAbsent(g.texture(), k -> new ArrayList<>()).add(g);
        }
        for (var l : dehors.values()) c.dehors.add(decor || epave ? RameMaille.decor(l, decor) : new RameMaille(l, false));
        if (decor) c.dehors.sort(java.util.Comparator.comparingDouble(m -> m.eloignement));
        for (var l : dedans.values()) c.dedans.add(new RameMaille(l, true));
        c.image = tous.get(0).texture();
        int total = 0;
        for (RameMaille.Groupe g : tous) total += g.faces();
        // pièces : portes de la caisse, soufflets, feux, puis portes des cloisons (dedans, dessinées avec l'intérieur)
        TamponTrain t = new TamponTrain(total);
        for (int passe = 0; passe < 3; passe++) {
            for (RameMaille.Groupe g : tous) {
                if (!aPart(g) || g.nature() == ModeleTrain.VERRE || (g.porte() >= 104 ? 2 : g.nom().equals("feux") ? 1 : 0) != passe) continue;
                int n = t.faces();
                for (int i = 0; i < g.faces(); i++) t.ajouter(g, i, RameMaille.lumiere(g), null);
                c.pieces.add(new Piece(g.nom(), g.texture(), g.porte(), g.gx(), g.gy(), g.gz(), n, t.faces()));
            }
        }
        if (t.faces() > 0) c.vboPieces = t;
        else t.fermer();
        // vitres : les baies une par une (une balle peut en casser une), puis le reste
        t = new TamponTrain(total);
        if (voiture) {
            for (int w = 0; w < 14; w++) {
                c.baies[w] = t.faces();
                for (RameMaille.Groupe g : tous) {
                    if (!g.nom().equals("verre")) continue;
                    for (int i = 0; i < g.faces(); i++) if (baie(g, i) == w) t.ajouter(g, i, 255, null);
                }
            }
            c.baies[14] = t.faces();
        }
        for (RameMaille.Groupe g : tous) {
            if (g.nature() != ModeleTrain.VERRE && g.nature() != ModeleTrain.FAISCEAU || voiture && g.nom().equals("verre")) continue;
            int n = t.faces();
            for (int i = 0; i < g.faces(); i++) t.ajouter(g, i, RameMaille.lumiere(g), null);
            c.verres.add(new Piece(g.nom(), g.texture(), g.porte(), g.gx(), g.gy(), g.gz(), n, t.faces()));
        }
        if (t.faces() > 0) c.vboVerres = t;
        else t.fermer();
        return c;
    }

    /** Baie d'une vitre d'après son milieu (côté, puis place) ; la plus proche si elle n'est en face d'aucune. */
    private static int baie(RameMaille.Groupe g, int i) {
        float x = 0, z = 0;
        for (int s = 0; s < 4; s++) {
            x += g.f(i, s, 0) / 4;
            z += g.f(i, s, 2) / 4;
        }
        int k = 0;
        for (int f = 1; f < Voyageurs.FEN_X.length; f++) if (Math.abs(x - Voyageurs.FEN_X[f]) < Math.abs(x - Voyageurs.FEN_X[k])) k = f;
        return z > 0 ? 7 + k : k;
    }

    /** Image de l'intérieur tendue derrière les baies de chaque voiture (seize faces). */
    private static void fonds() {
        if (vboFond != null) return;
        vboFond = new TamponTrain(64);
        for (RameMaille.Groupe g : RameMaille.lire("fond")) {
            int n = vboFond.faces();
            for (int i = 0; i < g.faces() && vboFond.faces() < 64; i++) vboFond.ajouter(g, i, 128, null);
            FONDS.put(g.nom(), new int[]{n, vboFond.faces()});
        }
        vboFond.envoyer();
    }

    /** Rend un modèle qui ne sert plus (cinématique, épave) : ses tampons, et ses images si aucun autre modèle ne les emploie. */
    static void oublier(String nom) {
        abandonner(LECTURES.remove(nom));
        Caisse c = CAISSES.remove(nom);
        if (c == null) return;
        c.fermer();
        java.util.Set<ResourceLocation> images = new java.util.HashSet<>();
        for (RameMaille m : c.dehors) images.add(m.texture);
        for (RameMaille m : c.dedans) images.add(m.texture);
        for (ResourceLocation i : images) {
            boolean sert = IMAGES.contains(i);
            for (Caisse a : CAISSES.values()) sert |= a.emploie(i);
            if (!sert) ModeleTrain.oublierImage(i);
        }
    }

    private static void abandonner(CompletableFuture<Caisse> f) {
        if (f != null) f.thenAccept(c -> Minecraft.getInstance().execute(c::fermer));
    }

    static void vider() {
        LECTURES.values().forEach(RameRendu::abandonner);
        LECTURES.clear();
        CAISSES.values().forEach(Caisse::fermer);
        CAISSES.clear();
        FONDS.clear();
        if (vboFond != null) vboFond.fermer();
        vboFond = null;
        nVus = 0;
        demandes = prets = false;
    }

    /** Images de la rame de l'île, gardées une fois lues. */
    private static final java.util.Set<ResourceLocation> IMAGES = java.util.Set.of(image("loco"), image("voiture"), image("bogie"), TEX_SOUFFLET, TEX_FOND);
    /** Fichiers des modèles de la rame : caisses, versions de loin, bogies, essieu. */
    private static final java.util.Set<String> FICHIERS = new java.util.LinkedHashSet<>(java.util.Arrays.asList(Horaire.MODELES));
    private static boolean demandes, prets;

    static {
        for (Horaire.Vehicule v : Horaire.RAME) {
            FICHIERS.add("bogie_" + v.modele);
            FICHIERS.add(v.modele + "_loin");
        }
        FICHIERS.add("essieu");
    }

    /** Dès l'arrivée sur la carte : tout est lu en arrière-plan, puis envoyé à la carte graphique petit à petit ({@link #avancer}). */
    static void prechauffer() {
        if (demandes) return;
        demandes = true;
        FICHIERS.forEach(RameRendu::demander);
        IMAGES.forEach(ModeleTrain::demander);
    }

    /** Des images sont relues (ressources rechargées, première demande). */
    static void imagesARevoir() {
        prets = false;
    }

    /** Toute la rame est sur la carte graphique ? En attendant, un train à plus de {@link #LOIN} blocs n'est pas dessiné ; plus près, il l'est quand même. */
    private static boolean prets() {
        if (prets) return true;
        if (!demandes || !CAISSES.keySet().containsAll(FICHIERS)) return false;
        for (ResourceLocation i : IMAGES) if (!ModeleTrain.prete(i)) return false;
        fonds();
        return prets = true;
    }

    /** Ouverture (0..1) de chaque porte pour cet instant : portes latérales à quai (mouvement adouci au départ et à
     *  l'arrivée), portes intérieures animées dès qu'un voyageur approche (Voyageurs.animPorte). */
    static float porte(int vehicule, int porte, Horaire.Etat e, int coteQuai) {
        if (porte >= 100) return Voyageurs.animPorte(vehicule, porte - 100);
        int cote = porte % 2 == 0 ? -1 : 1;                 // portes paires à gauche, impaires à droite
        return cote == coteQuai ? (float) Horaire.portes(e) : 0f;
    }

    /** Vitre k (0..13) de la voiture veh cassée ? */
    private static boolean cassee(int veh, int k) {
        return TrainClient.vitresCassees.contains(Blindage.cle(veh, k >= 7 ? 1 : -1, k % 7));
    }

    // ------------------------------------------------------------------------------------------- véhicules de l'image

    /** Un véhicule dans le champ, calculé une fois pour les deux passes de l'image. */
    private static final class Vu {
        int veh, place, coteQuai;
        double d, cx, cy, cz;                               // caméra dans le repère du véhicule ; distance à sa caisse
        boolean loin, dedans, loco, caisseVue, abord;
        Horaire.Etat etat;
        final Matrix4f m = new Matrix4f();
        final FrustumIntersection champ = new FrustumIntersection();
        final float[] jour = new float[6], lum = new float[9];
    }

    private static final int TOTAL = Horaire.RAMES * Horaire.N;
    private static final Vu[] RESERVE = new Vu[TOTAL], VUS = new Vu[TOTAL];
    private static final Horaire.Placement[] POSES = new Horaire.Placement[TOTAL];
    private static final boolean[] POSE = new boolean[TOTAL], DEDANS = new boolean[TOTAL], VU = new boolean[TOTAL];
    private static int nVus;
    private static final Matrix4f TMP = new Matrix4f(), PIECE = new Matrix4f(), ROUE = new Matrix4f();
    private static final float[] PLEINE = new float[3];

    static {
        for (int i = 0; i < TOTAL; i++) {
            RESERVE[i] = new Vu();
            POSES[i] = new Horaire.Placement();
        }
    }

    /** L'intérieur de cette voiture est-il dessiné (bagages : seulement dans ce cas) ? */
    static boolean interieurVu(int veh) {
        return veh >= 0 && veh < TOTAL && DEDANS[veh];
    }

    /** Voitures occupées : un joueur à bord, ou debout dans l'encadrement d'une porte. Leur intérieur est toujours le vrai et leurs portes ouvertes se voient
     *  ouvertes, à toute distance : personne ne peut tirer caché derrière une image ou une porte peinte. */
    private static final boolean[] OCCUPEE = new boolean[TOTAL];
    private static long occupeeAu = Long.MIN_VALUE;

    /** Vingt fois par seconde au plus ; les places des véhicules de l'image viennent d'être calculées. */
    private static void occupees(ClientLevel lvl, Horaire h, float partial) {
        if (occupeeAu == lvl.getGameTime()) return;
        occupeeAu = lvl.getGameTime();
        java.util.Arrays.fill(OCCUPEE, false);
        List<Voyageur> l = Voyageurs.CLIENT;
        for (int i = 0; i < l.size(); i++) {
            Voyageur v = l.get(i);
            if (v.pv >= 0 && v.pv < TOTAL && v.isVehicle()) OCCUPEE[v.pv] = true;
        }
        for (int rame = 0; rame < Horaire.RAMES; rame++) {
            if (h.etatRame(TrainClient.temps(partial), rame).aQuai() < 0) continue;         // en marche, portes fermées : personne sur le seuil
            for (int veh = rame * Horaire.N; veh < (rame + 1) * Horaire.N; veh++) {
                if (!VU[veh] || OCCUPEE[veh] || !Voyageurs.voiture(veh)) continue;
                Horaire.Placement pl = POSES[veh];
                for (var j : lvl.players()) {
                    double dx = j.getX() - pl.x, dy = j.getY() - pl.y, dz = j.getZ() - pl.z;
                    if (dx * dx + dz * dz > 14 * 14 || Math.abs(dy) > 6) continue;
                    versLocal(dx, dy, dz, pl.cap, pl.pente, L);
                    if (Math.abs(L[0]) < 11.5 && Math.abs(L[2]) < 2.7) {
                        OCCUPEE[veh] = true;
                        break;
                    }
                }
            }
        }
    }

    /** Couleur de la carte de lumière pour ce couple bloc et ciel (0..15), comme si le programme la lisait. */
    private static void lumiere(NativeImage carte, float bloc, float ciel, float[] out, int o) {
        float u = Mth.clamp(bloc - 0.5f, 0f, 15f), v = Mth.clamp(ciel - 0.5f, 0f, 15f);
        int x = (int) u, y = (int) v, x1 = Math.min(15, x + 1), y1 = Math.min(15, y + 1);
        float fx = u - x, fy = v - y;
        int a = carte.getPixelRGBA(x, y), b = carte.getPixelRGBA(x1, y), c = carte.getPixelRGBA(x, y1), d = carte.getPixelRGBA(x1, y1);
        for (int k = 0; k < 3; k++) {
            int s = 8 * k;
            out[o + k] = Mth.lerp(fy, Mth.lerp(fx, a >> s & 255, b >> s & 255), Mth.lerp(fx, c >> s & 255, d >> s & 255)) / 255f;
        }
    }

    private static NativeImage carte() {
        return ((CarteLumiereAccessor) Minecraft.getInstance().gameRenderer.lightTexture()).heraliz$points();
    }

    /** Direction du monde dans le repère du véhicule (comme Voyageurs.versLocal). */
    private static void versLocal(double x, double y, double z, double cap, double pente, double[] out) {
        double cc = Math.cos(cap), sc = Math.sin(cap), cp = Math.cos(pente), sp = Math.sin(pente), a = x * cc + z * sc;
        out[0] = a * cp + y * sp;
        out[1] = -a * sp + y * cp;
        out[2] = -x * sc + z * cc;
    }

    private static final double[] L = new double[3];

    /** Les véhicules à portée et dans le champ, du plus proche au plus lointain. */
    private static void preparer(Matrix4f pose, Matrix4f proj, Vec3 cam, float partial, Horaire h, ClientLevel lvl) {
        nVus = 0;
        boolean aBord = false, prets = prets();
        double portee = Minecraft.getInstance().options.getEffectiveRenderDistance() * 16.0 + 32;
        NativeImage carte = carte();
        lumiere(carte, 15, 15, PLEINE, 0);
        for (int rame = 0; rame < Horaire.RAMES; rame++) {
            Horaire.Etat e = h.etatRame(TrainClient.temps(partial), rame);
            int coteQuai = e.aQuai() >= 0 ? h.reseau.gares[e.aQuai()].cote() : 0;
            for (int i = 0; i < Horaire.N; i++) {
                int veh = rame * Horaire.N + i;
                POSE[veh] = DEDANS[veh] = VU[veh] = false;
                Horaire.Placement pl = POSES[veh];
                h.placer(veh, e.s(), pl);
                double dx = pl.x - cam.x, dy = pl.y - cam.y, dz = pl.z - cam.z;
                if (dx * dx + dy * dy + dz * dz > portee * portee) continue;
                POSE[veh] = true;
                Vu v = RESERVE[nVus];
                v.m.set(pose).translate((float) dx, (float) dy, (float) dz).rotateY((float) -pl.cap).rotateZ((float) pl.pente);
                v.champ.set(TMP.set(proj).mul(v.m), false);
                v.loco = Horaire.RAME[i] == Horaire.Vehicule.LOCO;
                v.caisseVue = v.champ.testAab(-11.8f, -0.2f, -2.5f, 11.8f, 5.4f, 2.5f);
                if (!v.caisseVue && !v.loco) continue;                      // la loco : ses phares portent loin devant elle
                v.veh = veh;
                v.place = i;
                v.etat = e;
                v.coteQuai = coteQuai;
                versLocal(-dx, -dy, -dz, pl.cap, pl.pente, L);
                v.cx = L[0];
                v.cy = L[1];
                v.cz = L[2];
                double ex = Math.max(0, Math.abs(v.cx) - 11.1), ey = Math.max(0, Math.max(v.cy - 5, -v.cy)), ez = Math.max(0, Math.abs(v.cz) - 2.15);
                v.d = Math.sqrt(ex * ex + ey * ey + ez * ez);
                if (!prets && v.d > LOIN) continue;                         // pas encore chargé : il apparaîtra dans quelques images
                v.abord = !v.loco && v.d < 0.5 && v.cy > 0.9 && Math.abs(v.cz) < 2.1;
                aBord |= v.abord;
                versLocal(JOUR0[0], JOUR0[1], JOUR0[2], pl.cap, pl.pente, L);
                for (int k = 0; k < 3; k++) v.jour[k] = (float) L[k];
                versLocal(JOUR1[0], JOUR1[1], JOUR1[2], pl.cap, pl.pente, L);
                for (int k = 0; k < 3; k++) v.jour[3 + k] = (float) L[k];
                BlockPos lp = BlockPos.containing(pl.x, pl.y + 2.2, pl.z);
                int bloc = lvl.getBrightness(LightLayer.BLOCK, lp), ciel = lvl.getBrightness(LightLayer.SKY, lp);
                lumiere(carte, bloc, ciel, v.lum, 0);
                lumiere(carte, Math.max(bloc, 12), ciel, v.lum, 3);
                System.arraycopy(PLEINE, 0, v.lum, 6, 3);
                VU[veh] = true;
                int k = nVus++;                                             // rangé à sa place : le plus proche d'abord
                for (; k > 0 && VUS[k - 1].d > v.d; k--) VUS[k] = VUS[k - 1];
                VUS[k] = v;
            }
        }
        if (nVus > 0) occupees(lvl, h, partial);
        for (int k = 0; k < nVus; k++) {
            Vu v = VUS[k];
            boolean occupee = !v.loco && OCCUPEE[v.veh];
            v.loin = !occupee && v.d > (aBord ? LOIN_A_BORD : LOIN);
            v.dedans = !v.loco && (occupee || v.d < PRES);
            DEDANS[v.veh] = v.dedans;
        }
        aBordIci = aBord;
    }

    private static boolean aBordIci;

    // ------------------------------------------------------------------------------------------------- dessin

    private static ShaderInstance programme;
    private static Uniform uModele, uJour0, uJour1, uDehors, uDedans, uPleine;

    /** Le programme et tout ce qui ne change pas pendant la passe ; faux s'il manque. */
    private static boolean programme(Matrix4f proj, float force) {
        ShaderInstance sh = TrainClient.shTrain;
        if (sh == null) return false;
        if (sh != programme) {
            programme = sh;
            uModele = sh.MODEL_VIEW_MATRIX;
            uJour0 = sh.getUniform("Jour0");
            uJour1 = sh.getUniform("Jour1");
            uDehors = sh.getUniform("LumDehors");
            uDedans = sh.getUniform("LumDedans");
            uPleine = sh.getUniform("LumPleine");
        }
        float debut = RenderSystem.getShaderFogStart(), fin = RenderSystem.getShaderFogEnd();
        sh.safeGetUniform("Brume").set(debut, 1f / Math.max(0.01f, fin - debut));
        sh.PROJECTION_MATRIX.set(proj);
        sh.FOG_COLOR.set(RenderSystem.getShaderFogColor());
        sh.COLOR_MODULATOR.set(1f, 1f, 1f, force);
        ModeleTrain.lier(TEX_SOUFFLET);
        sh.setSampler("Sampler0", RenderSystem.getShaderTexture(0));
        sh.apply();
        image = null;
        return true;
    }

    private static ResourceLocation image;

    /** Un autre programme prend la suite : l'image liée n'est plus sûre. */
    static void imageInconnue() {
        image = null;
    }

    static void image(ResourceLocation tex) {
        if (tex == null || tex.equals(image)) return;
        image = tex;
        RenderSystem.activeTexture(org.lwjgl.opengl.GL13.GL_TEXTURE0);
        ModeleTrain.lier(tex);
        RenderSystem.bindTexture(RenderSystem.getShaderTexture(0));
    }

    private static void modele(Matrix4f m) {
        uModele.set(m);
        uModele.upload();
    }

    private static void eclairer(float[] jour, float[] lum) {
        uJour0.set(jour[0], jour[1], jour[2]);
        uJour1.set(jour[3], jour[4], jour[5]);
        uDehors.set(lum[0], lum[1], lum[2]);
        uDedans.set(lum[3], lum[4], lum[5]);
        uPleine.set(lum[6], lum[7], lum[8]);
        uJour0.upload();
        uJour1.upload();
        uDehors.upload();
        uDedans.upload();
        uPleine.upload();
    }

    /** Place d'une porte ouverte de o (0..1), dans {@link #PIECE}. */
    private static Matrix4f ouverte(Matrix4f m, Piece p, float o) {
        PIECE.set(m);
        if (p.porte < 100) {                                                // porte latérale louvoyante : sort de 7 cm puis glisse
            float sort = Voyageurs.lisse(o / 0.22f), glisse = Voyageurs.lisse((o - 0.22f) / 0.78f), cote = p.porte % 2 == 0 ? -1f : 1f;
            return PIECE.translate(p.gx * glisse, p.gy * glisse, p.gz * glisse + cote * 0.07f * sort);
        }
        return PIECE.translate(p.gx * o, p.gy * o, p.gz * o);
    }

    /** Portes, soufflets, feux : ceux qui sont fermés partent d'un bloc avec leurs voisins. */
    private static void pieces(Vu v, List<Piece> l, TamponTrain vbo) {
        if (vbo == null || l.isEmpty()) return;
        vbo.lier();
        int a = 0, b = 0;
        for (int k = 0; k < l.size(); k++) {
            Piece p = l.get(k);
            if (p.porte < 0) {
                if (p.nom.equals("faisceau") || p.nom.equals("lettres") || p.nom.equals("taches")) continue;     // dessinés à part
                if (p.nom.equals("feux") && v.place != Horaire.N - 1) continue;                       // feux de fin de convoi
                if (p.nom.equals("soufflet_av") && !Voyageurs.voiture(v.veh - 1)) continue;           // pas de soufflet contre la loco
                if (p.nom.equals("soufflet_ar") && !Voyageurs.voiture(v.veh + 1)) continue;           // ni au bout du train
                if (v.loin) continue;
            } else if (v.loin || !v.dedans && (p.porte >= 104 || p.porte < 4 && (p.porte % 2 == 0 ? v.cz > 0 : v.cz < 0))) {
                continue;                                                   // cachée par l'image de l'intérieur
            }
            float o = p.porte < 0 ? 0f : porte(v.veh, p.porte, v.etat, v.coteQuai);
            if (p.a != b || o > 0f || !p.image.equals(image)) {               // les faces d'avant partent avant de changer d'image ou de place
                TamponTrain.faces(a, b);
                a = p.a;
                image(p.image);
            }
            b = p.b;
            if (o <= 0f) continue;
            a = b;
            modele(ouverte(v.m, p, o));
            TamponTrain.faces(p.a, p.b);
            modele(v.m);
        }
        TamponTrain.faces(a, b);
    }

    /** Minecraft ne règle la brume du terrain qu'après le ciel, juste avant le terrain : à ce moment, elle est encore celle du ciel. */
    static void brumeDuTerrain(Camera camera, ClientLevel lvl, Vec3 cam, float partial) {
        Minecraft mc = Minecraft.getInstance();
        boolean epaisse = lvl.effects().isFoggyAt(Mth.floor(cam.x), Mth.floor(cam.y)) || mc.gui.getBossOverlay().shouldCreateWorldFog();
        FogRenderer.setupFog(camera, FogRenderer.FogMode.FOG_TERRAIN, Math.max(mc.gameRenderer.getRenderDistance(), 32f), epaisse, partial);
    }

    /** La rame opaque : après le ciel, avant le terrain (ou après les entités : {@link #avantTerrain}). */
    static void opaque(PoseStack ps, Matrix4f proj, Camera camera, float partial, boolean brume) {
        nVus = 0;
        java.util.Arrays.fill(DEDANS, false);
        Horaire h = Horaire.get();
        ClientLevel lvl = Minecraft.getInstance().level;
        if (!visible || h == null || lvl == null || TrainClient.shTrain == null) return;
        Vec3 cam = camera.getPosition();
        Voyageurs.animer();
        preparer(ps.last().pose(), proj, cam, partial, h, lvl);
        if (nVus == 0) return;
        if (brume) brumeDuTerrain(camera, lvl, cam, partial);
        if (!programme(proj, 1f)) return;
        RenderSystem.enableDepthTest();
        RenderSystem.depthFunc(org.lwjgl.opengl.GL11.GL_LEQUAL);
        RenderSystem.disableBlend();
        RenderSystem.depthMask(true);
        RenderSystem.enableCull();
        for (int passe = 0; passe < 2; passe++) {                           // à bord : l'intérieur d'abord (il cache tout) ; dehors : les caisses d'abord
            for (int k = 0; k < nVus; k++) {
                Vu v = VUS[k];
                if (!v.caisseVue) continue;
                boolean dedans = v.dedans && (passe == 0) == v.abord, dehors = passe == (v.abord ? 1 : 0);
                if (!dedans && !dehors) continue;
                eclairer(v.jour, v.lum);
                modele(v.m);
                Caisse c = caisse(Horaire.MODELES[v.place]);
                if (dedans) for (int i = 0; i < c.dedans.size(); i++) maille(c.dedans.get(i), v);
                if (dehors) {
                    pieces(v, c.pieces, c.vboPieces);
                    List<RameMaille> l = v.loin ? caisse(v.loco ? "loco_loin" : "voiture_loin").dehors : c.dehors;
                    for (int i = 0; i < l.size(); i++) maille(l.get(i), v);
                }
            }
        }
        for (int k = 0; k < nVus; k++) {
            Vu v = VUS[k];
            if (!aBordIci && v.caisseVue && v.d < ROUES) roues(ps.last().pose(), cam, v);
        }
        soufflets(ps.last().pose(), cam, lvl);
        fin();
    }

    private static void maille(RameMaille m, Vu v) {
        image(m.texture);
        m.dessiner(v.champ, v.cx, v.cz);
    }

    private static void fin() {
        programme.clear();
        VertexBuffer.unbind();
        image = null;
    }

    /** Bogies et essieux, chacun à sa place sur la voie ; les roues tournent d'autant que le train avance. */
    private static void roues(Matrix4f pose, Vec3 cam, Vu v) {
        Horaire.Placement pl = POSES[v.veh];
        double bx = Horaire.RAME[v.place].bogie;
        List<RameMaille> bogie = caisse("bogie_" + Horaire.RAME[v.place].modele).dehors, essieu = caisse("essieu").dehors;
        if (bogie.isEmpty() || essieu.isEmpty()) return;
        float angle = (float) (pl.s / R_ROUE);
        boolean lie = false;
        for (int avant = 0; avant < 2; avant++) {
            float x = (float) (avant == 0 ? bx : -bx);
            if (!v.champ.testAab(x - 2.8f, -0.1f, -1.7f, x + 2.8f, 1.1f, 1.7f)) continue;
            if (!lie) eclairer(v.jour, v.lum);
            lie = true;
            double[] b = avant == 0 ? pl.bogieAvant : pl.bogieArriere;
            PIECE.set(pose).translate((float) (b[0] - cam.x), (float) (b[1] - cam.y), (float) (b[2] - cam.z)).rotateY((float) -b[3]).rotateZ((float) pl.pente);
            modele(PIECE);
            image(bogie.get(0).texture);
            bogie.get(0).dessinerCote(v.cz * 0.5);
            int n = v.loco ? 3 : 2;
            for (int i = 0; i < n; i++) {
                modele(ROUE.set(PIECE).translate(v.loco ? (i - 1) * 1.9f : i * 2.5f - 1.25f, R_ROUE, 0f).rotateZ(-angle));
                essieu.get(0).dessinerCote(v.cz * 0.5);
            }
        }
    }

    private static BufferBuilder bbSoufflet;
    private static VertexBuffer vboSoufflet;
    /** Gabarit du soufflet (outils/train : SOUF_W, SOUF_Y0, SOUF_Y1) et bout du cadre fixé à chaque caisse. */
    private static final float SW = 1.12f, SY0 = Reseau.PLANCHER - 0.16f, SY1 = Reseau.PLANCHER + 2.6f + 0.34f, SX = Voyageurs.VL + 0.14f;

    private static void sommet(BufferBuilder bb, Vec3 p, Vec3 cam, float u, float v, float nx, float ny, float nz) {
        bb.vertex((float) (p.x - cam.x), (float) (p.y - cam.y), (float) (p.z - cam.z)).uv(u, v).color(255, 255, 255, 255).normal(nx, ny, nz).endVertex();
    }

    /** Soufflets entre deux voitures voisines : un tube de caoutchouc plissé (parois, toit) et la passerelle, tendus
     *  entre les cadres des deux caisses, recalculés à chaque image : fermés même en courbe, on ne voit plus dehors. */
    private static void soufflets(Matrix4f pose, Vec3 cam, ClientLevel lvl) {
        int n = 0, bloc = 0, ciel = 0;
        BufferBuilder bb = null;
        for (int veh = 0; veh + 1 < TOTAL; veh++) {
            if (!Voyageurs.voiture(veh) || !Voyageurs.voiture(veh + 1) || !(VU[veh] || VU[veh + 1])) continue;
            Horaire.Placement pa = POSES[veh], pb = POSES[veh + 1];
            if (!POSE[veh] || !POSE[veh + 1] || Math.abs(pa.x - cam.x) + Math.abs(pa.z - cam.z) > 160) continue;
            if (bb == null) {
                if (bbSoufflet == null) bbSoufflet = new BufferBuilder(8192);
                bb = bbSoufflet;
                bb.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX_COLOR_NORMAL);
            }
            Vec3 a00 = Voyageurs.versMonde(pa, -SX, SY0, -SW), a01 = Voyageurs.versMonde(pa, -SX, SY1, -SW);
            Vec3 a10 = Voyageurs.versMonde(pa, -SX, SY0, SW), a11 = Voyageurs.versMonde(pa, -SX, SY1, SW);
            Vec3 b00 = Voyageurs.versMonde(pb, SX, SY0, -SW), b01 = Voyageurs.versMonde(pb, SX, SY1, -SW);
            Vec3 b10 = Voyageurs.versMonde(pb, SX, SY0, SW), b11 = Voyageurs.versMonde(pb, SX, SY1, SW);
            BlockPos lp = BlockPos.containing(Voyageurs.versMonde(pa, -SX, 2.0, 0));
            bloc = Math.max(bloc, lvl.getBrightness(LightLayer.BLOCK, lp));
            ciel = Math.max(ciel, lvl.getBrightness(LightLayer.SKY, lp));
            float l = (float) a00.distanceTo(b00) * 2f;                              // plis : 2 par bloc
            // paroi gauche, paroi droite, toit (dessinés des deux côtés : face au voyageur et vus de dehors)
            sommet(bb, a00, cam, 0, 1, 0, 0, -1); sommet(bb, a01, cam, 0, 0, 0, 0, -1);
            sommet(bb, b01, cam, l, 0, 0, 0, -1); sommet(bb, b00, cam, l, 1, 0, 0, -1);
            sommet(bb, a10, cam, 0, 1, 0, 0, 1); sommet(bb, b10, cam, l, 1, 0, 0, 1);
            sommet(bb, b11, cam, l, 0, 0, 0, 1); sommet(bb, a11, cam, 0, 0, 0, 0, 1);
            sommet(bb, a01, cam, 0, 0, 0, 1, 0); sommet(bb, a11, cam, 0, 1, 0, 1, 0);
            sommet(bb, b11, cam, l, 1, 0, 1, 0); sommet(bb, b01, cam, l, 0, 0, 1, 0);
            // passerelle (tôle striée) au niveau du plancher, sous le tube
            Vec3 p00 = Voyageurs.versMonde(pa, -SX, Reseau.PLANCHER - 0.01, -SW), p10 = Voyageurs.versMonde(pa, -SX, Reseau.PLANCHER - 0.01, SW);
            Vec3 q00 = Voyageurs.versMonde(pb, SX, Reseau.PLANCHER - 0.01, -SW), q10 = Voyageurs.versMonde(pb, SX, Reseau.PLANCHER - 0.01, SW);
            sommet(bb, p00, cam, 0, 1, 0, 1, 0); sommet(bb, p10, cam, 0, 0.98f, 0, 1, 0);
            sommet(bb, q10, cam, l, 0.98f, 0, 1, 0); sommet(bb, q00, cam, l, 1, 0, 1, 0);
            sommet(bb, a00, cam, 0, 1, 0, -1, 0); sommet(bb, b00, cam, l, 1, 0, -1, 0);
            sommet(bb, b10, cam, l, 1, 0, -1, 0); sommet(bb, a10, cam, 0, 1, 0, -1, 0);
            n += 5;
        }
        if (n == 0) return;
        if (vboSoufflet == null) vboSoufflet = new VertexBuffer(VertexBuffer.Usage.DYNAMIC);
        lumiere(carte(), Math.max(bloc, 9), ciel, LUM_SOUFFLET, 0);
        eclairer(JOUR_MONDE, LUM_SOUFFLET);
        modele(pose);
        RenderSystem.disableCull();
        image(TEX_SOUFFLET);
        vboSoufflet.bind();
        vboSoufflet.upload(bb.end());
        TamponTrain.faces(0, n);
        RenderSystem.enableCull();
    }

    private static final float[] JOUR_MONDE = {(float) JOUR0[0], (float) JOUR0[1], (float) JOUR0[2], (float) JOUR1[0], (float) JOUR1[1], (float) JOUR1[2]}, LUM_SOUFFLET = new float[9];

    /** Vitres, lettres de la caisse, image de l'intérieur et phares : en fondu, après l'eau, du plus lointain au plus proche. */
    static void vitres(Matrix4f proj, float partial) {
        if (nVus == 0 || !programme(proj, 1f)) return;
        RenderSystem.enableDepthTest();
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        RenderSystem.depthMask(false);
        RenderSystem.disableCull();
        for (int k = nVus - 1; k >= 0; k--) {
            Vu v = VUS[k];
            Caisse c = caisse(Horaire.MODELES[v.place]);
            if (v.caisseVue) {
                eclairer(v.jour, v.lum);
                modele(v.m);
                if (!v.loco && !v.dedans) fonds();
                int[] fond = v.loco || v.dedans ? null : FONDS.get(Horaire.MODELES[v.place]);
                RenderSystem.enableCull();
                if (fond != null && vboFond != null) {
                    image(TEX_FOND);
                    vboFond.lier();
                    TamponTrain.faces(fond[0], fond[1]);
                }
                image(c.image);
                if (v.dedans) seule(c, "taches");
                seule(c, "lettres");
                RenderSystem.disableCull();                                 // les vitres se voient des deux côtés
                if (!v.loin && c.vboVerres != null && c.baies[14] > 0) {
                    c.vboVerres.lier();
                    int w0 = !v.dedans && v.cz > 0 ? 7 : 0, w1 = !v.dedans && v.cz <= 0 ? 7 : 14;       // celles d'en face : déjà dans l'image
                    if (!TrainClient.vitresCassees(v.veh)) {
                        TamponTrain.faces(c.baies[w0], c.baies[w1]);
                    } else {
                        for (int w = w0; w < w1; w++) if (!cassee(v.veh, w)) TamponTrain.faces(c.baies[w], c.baies[w + 1]);    // cassée par une balle : pas dessinée
                    }
                }
                pieces(v, c.verres, c.vboVerres);
            }
            if (v.loco) faisceau(v, c, partial);
        }
        fin();
        RenderSystem.depthMask(true);
        RenderSystem.disableBlend();
        RenderSystem.enableCull();
    }

    /** Une pièce de la passe des vitres, à sa place. */
    private static void seule(Caisse c, String nom) {
        for (Piece p : c.verres) {
            if (!p.nom.equals(nom)) continue;
            c.vboVerres.lier();
            image(p.image);
            TamponTrain.faces(p.a, p.b);
        }
    }

    /** Faisceau des phares : additif, d'autant plus visible qu'il fait sombre (nuit, tunnel). */
    private static void faisceau(Vu v, Caisse c, float partial) {
        ClientLevel lvl = Minecraft.getInstance().level;
        if (lvl == null || c.vboVerres == null || !v.champ.testAab(9.5f, -2f, -5.1f, 40f, 4.1f, 5.1f)) return;
        Horaire.Placement pl = POSES[v.veh];
        float jour = lvl.getSkyDarken(partial);                              // 1 en plein jour, ~0,2 la nuit
        int ciel = lvl.getBrightness(LightLayer.SKY, BlockPos.containing(pl.x, pl.y + 2.2, pl.z));
        float a = Math.max(0f, Math.min(1f, Math.max((1f - jour) * 1.25f, (15 - ciel) / 15f)));
        if (a < 0.05f) return;
        for (Piece p : c.verres) {
            if (!p.nom.equals("faisceau")) continue;
            RenderSystem.blendFunc(GlStateManager.SourceFactor.SRC_ALPHA, GlStateManager.DestFactor.ONE);
            programme.COLOR_MODULATOR.set(1f, 1f, 1f, a);
            programme.COLOR_MODULATOR.upload();
            eclairer(v.jour, v.lum);
            modele(v.m);
            image(c.image);
            c.vboVerres.lier();
            TamponTrain.faces(p.a, p.b);
            programme.COLOR_MODULATOR.set(1f, 1f, 1f, 1f);
            programme.COLOR_MODULATOR.upload();
            RenderSystem.defaultBlendFunc();
        }
    }
}
