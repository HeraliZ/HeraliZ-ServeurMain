package fr.heraliz.airstrike.client.fx;

import java.util.Arrays;

/**
 * Toutes les particules des frappes et de l'hélicoptère (26/12) : fumée, feu, terre, étincelles, éclats, ondes. Un seul objet, des tableaux de
 * nombres gardés d'un bout à l'autre du jeu (rien d'alloué par particule, ni par tick, ni par image) et un seul dessin par image
 * ({@link NueeRendu}). Avant : un objet Java par particule, 150 pour une bombe, plus de 300 pour une grosse explosion, dessinés par le
 * moteur de Minecraft en plusieurs passes.
 * <p>Une bouffée chaude rougeoie par ses creux puis noircit en refroidissant : la boule de feu devient la fumée, sans image de plus. Une
 * particule peut attendre son tour (âge négatif) : les explosions en plusieurs temps sont posées d'un coup.</p>
 * <p>Aucun appel à Minecraft ici : l'aperçu hors du jeu ({@code modules/monde/outils/aeronefs/essai_effets.sh}) fait tourner cette même
 * classe.</p>
 */
public final class Nuee {
    /** Particules en vie ou en attente, au plus ; les fumées d'ambiance laissent la place aux explosions ({@link #RESERVE}). */
    public static final int MAX = 2600, RESERVE = 900;

    /** Genres : face à la caméra ; debout sur sa base ; étirée dans le sens du mouvement ; à plat ; morceau qui tournoie et retombe. */
    public static final byte BOUFFEE = 0, DEBOUT = 1, TRAIT = 2, PLAT = 3, ECLAT = 4;
    /** Façons de peindre : fumée éclairée (et chaude), lumière ajoutée, matière simple éclairée. */
    public static final byte FUMEE = 0, LUEUR = 1, MATIERE = 2;

    /** Cases de l'image (points : x, y, largeur, hauteur) : les mêmes que {@code modules/monde/outils/aeronefs/effets.py}. */
    public static final int I_BOUFFEE = 0, I_FLAMME = 8, I_GERBE = 16, I_BRULURE = 17, I_SILLON = 18, I_ANNEAU = 19, I_HALO = 20, I_ECLAT = 21, I_TRAIT = 29, I_ETOILE = 30, I_POUSSIERE = 31;
    static final int COTE = 1024;
    static final int[][] CASES = new int[32][];

    static {
        for (int i = 0; i < 8; i++) {
            CASES[I_BOUFFEE + i] = new int[]{256 * (i % 4), 256 * (i / 4), 256, 256};
            CASES[I_FLAMME + i] = new int[]{128 * i, 512, 128, 256};
            CASES[I_ECLAT + i] = new int[]{768 + 32 * i, 896, 32, 32};
        }
        CASES[I_GERBE] = new int[]{0, 768, 256, 256};
        CASES[I_BRULURE] = new int[]{256, 768, 256, 256};
        CASES[I_SILLON] = new int[]{512, 768, 256, 256};
        CASES[I_ANNEAU] = new int[]{768, 768, 128, 128};
        CASES[I_HALO] = new int[]{896, 768, 128, 128};
        CASES[I_TRAIT] = new int[]{768, 928, 128, 32};
        CASES[I_ETOILE] = new int[]{896, 928, 96, 96};
        CASES[I_POUSSIERE] = new int[]{768, 960, 64, 64};
    }

    /**
     * Contour de chaque image (huit bouffées, halo, étoile, huit flammes, gerbe) : jusqu'où elle va dans huit directions (droite, haut à droite, haut…), 1 = le bord du carré. Écrit d'après
     * nuee.png par effets.py (« contours »). Le cadre est à moitié vide (une flamme : aux trois quarts) : le dessiner en octogone, c'est
     * autant de points de moins à calculer.
     */
    private static final float[][] CONTOURS = {
            {0.860f, 0.675f, 0.766f, 0.836f, 0.759f, 0.714f, 0.868f, 0.913f},
            {0.813f, 0.769f, 0.751f, 0.720f, 0.712f, 0.819f, 0.696f, 0.604f},
            {0.751f, 0.802f, 0.798f, 0.791f, 0.813f, 0.847f, 0.751f, 0.836f},
            {0.946f, 0.758f, 0.665f, 0.482f, 0.704f, 0.825f, 0.798f, 0.869f},
            {0.837f, 0.869f, 0.798f, 0.863f, 0.618f, 0.642f, 0.845f, 0.874f},
            {0.712f, 0.808f, 0.735f, 0.869f, 0.860f, 0.825f, 0.860f, 0.747f},
            {0.852f, 0.802f, 0.665f, 0.808f, 0.852f, 0.825f, 0.712f, 0.802f},
            {0.626f, 0.703f, 0.696f, 0.659f, 0.704f, 0.869f, 0.891f, 0.753f},
            {0.767f, 0.765f, 0.767f, 0.765f, 0.767f, 0.765f, 0.767f, 0.765f},
            {0.877f, 0.888f, 0.731f, 0.844f, 0.877f, 0.888f, 0.731f, 0.844f},
            {0.736f, 0.116f, -0.159f, -0.027f, 0.642f, 0.961f, 0.982f, 1.000f},
            {0.783f, 0.332f, 0.326f, 0.221f, 0.720f, 0.995f, 0.982f, 1.006f},
            {0.845f, 0.669f, 0.795f, 0.536f, 0.767f, 1.006f, 0.982f, 1.006f},
            {0.908f, 0.834f, 1.000f, 0.774f, 0.767f, 1.006f, 0.990f, 1.022f},
            {0.877f, 0.851f, 1.000f, 0.878f, 0.814f, 1.182f, 0.927f, 1.155f},
            {0.689f, 0.967f, 0.896f, 0.542f, 0.814f, 0.978f, 0.685f, 0.912f},
            {0.392f, 0.878f, 0.951f, 0.619f, 0.814f, 0.696f, 0.365f, 0.481f},
            {0.189f, 0.376f, 0.521f, 0.481f, 0.314f, 0.105f, 0.005f, 0.083f},
            {0.704f, 0.952f, 1.000f, 1.162f, 0.649f, 0.847f, 1.000f, 0.830f}};
    /** Opacité basse (un point sur huit est en dessous) de chaque case des huit bouffées (16 x 16) puis des huit flammes (8 x 16), une lettre par case, a : 0, z : 1 (écrit par effets.py, {@code pleins}). */
    private static final String[] PLEIN = {
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaekulbaaaaaaaaactyzzzydaaaaaaaaryzzzzzyqaaaaaaakyzzzzzzzmaaaaaaqyzzzzzzzybaaaaakyzzzyzzzylaaaaaixzzyxyzzycaaaaaapyzzyzzzuaaaaaaadwyyzzzvdaaaaaaaaadltyyhaaaaaaaaaaaaaejbaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaabdroeaaaaaaaaadyzzzzxiaaaaaaaauzzzzzzuaaaaaaaaxzzzzzzzxaaaaaabyzzzzzzzyaaaaaafzzzzzzyyqaaaaaaiyzzzzxndaaaaaaalyzzzyubaaaaaaaacoyyypcaaaaaaaaaaaegpaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaafnebaaaaaaaaaistwyxlaaaaaaaagyzzzzzybaaaaaaauzzzzzzzqaaaaaaaxzzzzzzzzhaaaaaapzzzzzzzzwaaaaaaezzzzzzzzyaaaaaabxzzzzzzztaaaaaaalwxywsyyeaaaaaaacbabaabaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaalzztaaaaaaaaaaaaxzzxfaaaaaaaaaagyzzyywbaaaaaainxzzzzzzynaaaagzzzzzzzzzypaaaaozzzzzzzyraaaaaauzzzzzzzylaaaaaaoyzzzzzzyiaaaaaaaakxyyxweaaaaaaaaaaadaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaadaaaaaaaaaaahxxyyubaaaaaaaaauzzzzyyyaaaaaaaarzzzzzzyfaaaaaaacyzzzzzyaaaaaaaaayzzzzzydaaaaaaaavzzzzzzwaaaaaaaaszzzzzztaaaaaaaaoyzzzzyebaaaaaaacvyzyymaaaaaaaaaaabaabaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaagpjaainhaaaaaaajzzyyyyyydaaaaaatzzzzzzzytaaaaaayzzzzzzzzvaaaaacyzzzzzzzzwaaaaacxzzzzzzzzvaaaaaadyzzzzzzyhaaaaaaayzzzzzyvaaaaaaaayyyzzzpaaaaaaaaabdkyyubaaaaaaaaaaaalhaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaacaaaaaaaaaaaaaaiyyxywaaeaaaaaaaxzzzzzxtxoaaaaacyzzzzzzzyraaaaaezzzzzzzzzxcaaaamyzzzzzzzzxbaaaakyzzzzzzzybaaaaaaxzzzzzzyxaaaaaaagvyxxyyxjaaaaaaaaacaaabfaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaabjqfaaaaaaaaaaakyyzyqaaaaaaaaaavzzzzyiaaaaaaaaryzzzzzlaaaaaaapyzzzzzzmaaaaaaawzzzzzzzkaaaaaaapzzzzzzxcaaaaaaahzzzzzzqaaaaaaaajyzzzzzvaaaaaaaaaryzyzycaaaaaaaaaaaalwhaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaasaaaaaapzkaaaazzzzaaaaazzaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaazaaaaaafzaaaaazzzxaaaazzzzaaaazzzzeaaazzzzaaaaazzaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaazaaaaaazzaaaaaazzaaaaaczzaaaaazzzkaaaazzzzaaaazzzzuaaazzzzzaaazzzzaaaaazzaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaazaaaaaaazwaaaaaazzaaaaaazzcaaaaazzzzaaaazzzzaaaczzzzaaazzzzzaaazzzzzaaizzzzzaaazzzzaaaaazzaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaagaaaaaaazzaaaaaazzaaaaaazzjaaaaazzzaaaaezzzaaaazzzzaaazzzzzaaazzzzzaaazzzzzaazxzzzyaaaaacdaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaazaaaaaaazaaaaaaazaaaaaazaaaaaaezaaaaazzzaaaaazzzaaaaazzzaaaaazzzaaaayxzzzaaaaabhdaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaazzaaaaazzzaaaaazzzaaaaayzzaaaaaalwaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaazaaaaaaaiaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"};
    /** Même chose pour la résistance à l'usure (0 à 2,5) : ce qui s'effiloche en dernier. */
    private static final String[] TENUE = {
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaagqzrcaaaaaaaaadyyzzzzeaaaaaaaaswxxzzyxuaaaaaaamwxrrtvvxpaaaaaaszwqonpqvycaaaaakvtpmjkovzoaaaaahspnkjlrvycaaaaaamqmlkmvyuaaaaaaacqoommvvdaaaaaaaaadkoptgaaaaaaaaaaaaafkcaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaacfzwhaaaaaaaaaezwxzzzlaaaaaaaaxurvzzzyaaaaaaaaxsrwwuvyzaaaaaabusutyuuwxaaaaaahttqprtsrpaaaaaakwrpprtmdaaaaaaaouututrcaaaaaaaadouuwocaaaaaaaaaaafhsaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaivgdaaaaaaaaakwvzzzoaaaaaaaaizxvyzyzcaaaaaaayyvwyzzyuaaaaaaaxurrywtwziaaaaaaptqqutsuuxaaaaaaerosrppsuxaaaaaabqoqssrrvvaaaaaaajonpqquueaaaaaaacbacaacaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaabaaaaaaaaaaaaaapzzzaaaaaaaaaaaazzzzhaaaaaaaaaahzyzvxzbaaaaaakqyuttssyyraaaaiwvxusqqrttraaaartsvwsprtqaaaaaaxuuxyyttvkaaaaaantvxvwtstgaaaaaaaajvvtqreaaaaaaaaaaaeaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaagaaaaaaaaaaajzwzzycaaaaaaaaayyuzzzyzaaaaaaaatzxxzxxvgaaaaaaacvustuxvaaaaaaaaatrrsvsteaaaaaaaatrssqssvaaaaaaaartusqruvaaaaaaaaotvtsstebaaaaaaacswsvslaaaaaaaaaaabaacaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaajwmaamtkaaaaaaalzwwzzzzzeaaaaaawuuvzzyxxwaaaaaastvxxtsuzxaaaaadqqttuprxxyaaaaacqtsnoprwvwaaaaaadupllosuvhaaaaaaasromrtsqaaaaaaaarqqortmaaaaaaaaabditsraaaaaaaaaaaaanhaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaeaaaaaaaaaaaaaakzzyyzbagaaaaaaayxutuzzvwraaaaacvvpotzzzxuaaaaagrrqqzyyxxycaaaapssuyzztqrvbaaaamrrszywoorbaaaaaaqqyutuppraaaaaaafrxttqqqhaaaaaaaabcaaabfaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaacozhaaaaaaaaaaanzxxzuaaaaaaaaaaxvutwzkaaaaaaaavsqqstwoaaaaaaatvtruttwpaaaaaaaxtqpsuvvmaaaaaaaruqposttcaaaaaaajwrportoaaaaaaaalspoqtutaaaaaaaaappprvvcaaaaaaaaaaaalwiaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaazaaaaaazzsaaaazyyzaaaaazzaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaazaaaaaakxaaaaazrszaaaazmnzaaaazkkzhaaazjjzaaaaavuaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaayaaaaaasuaaaaaaooaaaaadkkaaaaazjjsaaaaziiwaaaasiipzaaamiilzaaapjimaaaaaxvaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaazaaaaaaaxwaaaaaassaaaaaarpdaaaaarozzaaaarmszaaadrjlsaaazqiimaaazliimaapqiiinaaaslijaaaaazuaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaalaaaaaaazzaaaaaazzaaaaaarrqaaaaallsaaaaijjvaaaatijzaaatjiizaaajiiizaaakiiiuaayxnlltaaaaaegaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaazaaaaaaazaaaaaaazaaaaaaqaaaaaaglaaaaazyjaaaaawnjaaaaamjiaaaaaljiaaaazxlkoaaaaabmeaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaazzaaaaazzzaaaaazyvaaaaazuuaaaaaasxaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
            "aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaazaaaaaaanaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa"};
    /** {@link #PLEIN} et {@link #TENUE} en nombres, prêts à lire (la case 0, au coin de l'image, est vide). */
    private static final float[][] OPAQUE = new float[8][256], SOLIDE = new float[8][256];

    static {
        for (int i = 0; i < 8; i++) {
            for (int k = 0; k < 256; k++) {
                OPAQUE[i][k] = (PLEIN[i].charAt(k) - 'a') * 0.04f;
                SOLIDE[i][k] = (TENUE[i].charAt(k) - 'a') * 0.1f;
            }
        }
    }

    /** Coins de l'octogone de chaque contour : x, y (−1 à 1) des huit sommets, dans l'ordre. */
    private static final float[][] COINS = new float[CONTOURS.length][16];

    static {
        for (int i = 0; i < CONTOURS.length; i++) {
            for (int k = 0; k < 8; k++) {
                double a = k * Math.PI / 4, b = a + Math.PI / 4, p = CONTOURS[i][k], q = CONTOURS[i][(k + 1) & 7], det = Math.sin(b - a);
                COINS[i][k * 2] = (float) Math.max(-1, Math.min(1, (p * Math.sin(b) - q * Math.sin(a)) / det));
                COINS[i][k * 2 + 1] = (float) Math.max(-1, Math.min(1, (q * Math.cos(a) - p * Math.cos(b)) / det));
            }
        }
    }

    /** Ce que les particules demandent au monde. */
    public interface Decor {
        /** Hauteur du sol sous ce point. */
        float sol(double x, double y, double z);

        /** Lumière à cet endroit : bloc * 16 + ciel. */
        int lumiere(double x, double y, double z);
    }

    /** Reçoit les sommets (quatre par particule), par rapport à la caméra. */
    public interface Sortie {
        void sommet(float x, float y, float z, float r, float g, float b, float a, float u, float v, int bloc, int ciel, float chaleur, float usure, float peinture, float co, float si);
    }

    private int n;
    private final float[] x = new float[MAX], y = new float[MAX], z = new float[MAX], xo = new float[MAX], yo = new float[MAX], zo = new float[MAX];
    private final float[] vx = new float[MAX], vy = new float[MAX], vz = new float[MAX];
    private final float[] frein = new float[MAX], poids = new float[MAX], vent = new float[MAX];
    private final float[] t0 = new float[MAX], t1 = new float[MAX], hate = new float[MAX], tour = new float[MAX], vtour = new float[MAX];
    private final float[] chaud = new float[MAX], froid = new float[MAX], opaque = new float[MAX], entree = new float[MAX], sortie = new float[MAX];
    private final float[] sol = new float[MAX], long_ = new float[MAX];
    private final int[] teinte = new int[MAX], age = new int[MAX], vie = new int[MAX], jour = new int[MAX];
    private final byte[] genre = new byte[MAX], peinture = new byte[MAX], image = new byte[MAX], traine = new byte[MAX];
    private final long[] ordre = new long[MAX];
    private long graine = 0x5DEECE66DL;
    private int tic;

    public int nombre() {
        return n;
    }

    public boolean vide() {
        return n == 0;
    }

    public void vider() {
        n = 0;
    }

    /** Hasard entre 0 et 1 (le sien : l'aperçu rejoue la même explosion). */
    public float r() {
        graine = graine * 6364136223846793005L + 1442695040888963407L;
        return (graine >>> 40) / (float) (1 << 24);
    }

    /** Hasard centré, à peu près gaussien, écart type 1. */
    public float g() {
        return (r() + r() + r() + r() - 2f) * 1.73f;
    }

    public void graine(long g) {
        graine = g;
    }

    // ------------------------------------------------------------------ naissance
    /** Une particule de plus ; rend son rang pour les réglages qui suivent, ou −1 s'il n'y a plus de place. {@code ambiance} : cède la place. */
    public int naitre(byte genre, int image, byte peinture, double px, double py, double pz, double wx, double wy, double wz, int vie, boolean ambiance) {
        if (n >= (ambiance ? MAX - RESERVE : MAX)) return -1;
        int i = n++;
        this.genre[i] = genre;
        this.image[i] = (byte) image;
        this.peinture[i] = peinture;
        x[i] = xo[i] = (float) px;
        y[i] = yo[i] = (float) py;
        z[i] = zo[i] = (float) pz;
        vx[i] = (float) wx;
        vy[i] = (float) wy;
        vz[i] = (float) wz;
        this.vie[i] = Math.max(1, vie);
        age[i] = 0;
        frein[i] = 1f;
        poids[i] = vent[i] = 0f;
        t0[i] = t1[i] = 1f;
        hate[i] = 0.1f;
        tour[i] = vtour[i] = 0f;
        chaud[i] = 0f;
        froid[i] = 10f;
        opaque[i] = 1f;
        entree[i] = 1f;
        sortie[i] = 0.5f;
        sol[i] = -1e9f;
        long_[i] = 1f;
        teinte[i] = 0xFFFFFF;
        jour[i] = 15;
        traine[i] = 0;
        return i;
    }

    /** Taille au départ et à la fin (blocs), et vitesse à laquelle elle grandit (part de l'écart rattrapée par tick). */
    public Nuee taille(int i, float a, float b, float hate) {
        if (i >= 0) {
            t0[i] = a;
            t1[i] = b;
            this.hate[i] = hate;
        }
        return this;
    }

    /** Vitesse gardée à chaque tick, chute (blocs par tick² ; négatif : monte), part du vent suivie. */
    public Nuee vol(int i, float frein, float poids, float vent) {
        if (i >= 0) {
            this.frein[i] = frein;
            this.poids[i] = poids;
            this.vent[i] = vent;
        }
        return this;
    }

    public Nuee couleur(int i, int rvb, float opaque) {
        if (i >= 0) {
            teinte[i] = rvb;
            this.opaque[i] = opaque;
        }
        return this;
    }

    /** Chaleur au départ (1 : jaune blanc) et ticks pour en perdre les deux tiers. */
    public Nuee chaleur(int i, float c, float froid) {
        if (i >= 0) {
            chaud[i] = c;
            this.froid[i] = froid;
        }
        return this;
    }

    /** Ticks d'apparition, et part de la vie où elle commence à s'effacer. */
    public Nuee fondu(int i, float entree, float sortie) {
        if (i >= 0) {
            this.entree[i] = Math.max(0.01f, entree);
            this.sortie[i] = sortie;
        }
        return this;
    }

    public Nuee tourne(int i, float angle, float vitesse) {
        if (i >= 0) {
            tour[i] = angle;
            vtour[i] = vitesse;
        }
        return this;
    }

    /** Attend tant de ticks avant d'apparaître. */
    public Nuee plusTard(int i, int ticks) {
        if (i >= 0) age[i] = -ticks;
        return this;
    }

    /** Longueur d'un trait en ticks de vol, ou largeur d'une particule debout pour une hauteur de 1. */
    public Nuee longueur(int i, float l) {
        if (i >= 0) long_[i] = l;
        return this;
    }

    /** Bouffée qui rampe : jamais plus bas que posée sur ce sol. */
    public Nuee auSol(int i, double hauteur) {
        if (i >= 0) sol[i] = (float) hauteur;
        return this;
    }

    /**
     * Écran de fumée et gaz : ils cachent des joueurs, rien ne doit les alléger. Pas de fondu au sol (les pieds restent cachés), jamais effacés par le
     * plafond de surface, et de près elles s'effacent d'un coup : à demi effacées, elles couvraient l'écran sans rien cacher. Contrôle : outils/aeronefs/Opacite.java.
     */
    public Nuee ecran(int i) {
        if (i >= 0) traine[i] = 2;
        return this;
    }

    /** Grande bouffée ou lueur qui traverse le sol : elle y fond doucement au lieu d'être coupée net. */
    public Nuee fondAuSol(int i, double hauteur) {
        if (i >= 0) {
            sol[i] = (float) hauteur;
            traine[i] = 1;
        }
        return this;
    }

    /** Sol sur lequel un éclat rebondit ; {@code traine} : fumée laissée derrière lui (0 : aucune, 1 : fumée, 2 : feu et fumée). */
    public Nuee pose(int i, float hauteur, int traine) {
        if (i >= 0) {
            sol[i] = hauteur;
            this.traine[i] = (byte) traine;
        }
        return this;
    }

    public Nuee lumiere(int i, int l) {
        if (i >= 0) jour[i] = l;
        return this;
    }

    // ------------------------------------------------------------------ vie
    public void tick(Decor d) {
        if (n == 0) return;
        tic++;
        float wx = 0.020f, wz = 0.011f;
        for (int i = n - 1; i >= 0; i--) {
            int a = ++age[i];
            if (a <= 0) continue;
            if (a >= vie[i]) {
                copier(--n, i);
                continue;
            }
            xo[i] = x[i];
            yo[i] = y[i];
            zo[i] = z[i];
            float f = frein[i], v = vent[i];
            vx[i] = vx[i] * f + wx * v * (1f - f);
            vy[i] = vy[i] * f - poids[i];
            vz[i] = vz[i] * f + wz * v * (1f - f);
            x[i] += vx[i];
            y[i] += vy[i];
            z[i] += vz[i];
            tour[i] += vtour[i];
            if (genre[i] == ECLAT) eclat(i, d);
            // lumière du monde relue de temps en temps, chacune à son tour
            if (d != null && (a == 1 || (a + i & 15) == 0) && peinture[i] != LUEUR) jour[i] = d.lumiere(x[i], y[i], z[i]);
        }
    }

    private void eclat(int i, Decor d) {
        if (y[i] < sol[i] && vy[i] < 0f) {
            if (d != null) sol[i] = d.sol(x[i], y[i] + 1.5, z[i]);
            if (y[i] < sol[i]) {
                y[i] = sol[i] + 0.03f;
                boolean fini = vy[i] > -0.16f;
                vy[i] = fini ? 0f : -vy[i] * 0.32f;
                vx[i] *= fini ? 0f : 0.55f;
                vz[i] *= fini ? 0f : 0.55f;
                vtour[i] *= fini ? 0f : 0.5f;
                if (fini) poids[i] = 0f;
            }
        }
        int t = traine[i];
        if (t == 0 || age[i] > vie[i] * 0.7f || vy[i] == 0f && (age[i] & 3) != 0) return;
        float force = 1f - age[i] / (vie[i] * 0.7f);
        for (int k = 0; k < 2; k++) {                  // deux bouffées par tick, un peu écartées : une traînée, pas un chapelet
            float q = (k + r()) * 0.5f, e = 0.10f + 0.12f * (1f - force);
            int j = naitre(BOUFFEE, I_BOUFFEE + (int) (r() * 8), FUMEE, xo[i] + (x[i] - xo[i]) * q + g() * e, yo[i] + (y[i] - yo[i]) * q + g() * e, zo[i] + (z[i] - zo[i]) * q + g() * e,
                    vx[i] * 0.12f + g() * 0.018f, 0.015f + g() * 0.01f, vz[i] * 0.12f + g() * 0.018f, 26 + (int) (r() * 40), true);
            taille(j, 0.35f + 0.55f * force * r(), 1.3f + (0.8f + 1.4f * r()) * force, 0.05f).vol(j, 0.93f, -0.0012f, 1.4f).couleur(j, 0x2C2723, (0.16f + 0.26f * r()) * (0.35f + 0.65f * force))
                    .fondu(j, 2f, 0.0f).tourne(j, r() * 6.28f, g() * 0.03f).lumiere(j, jour[i]);
            if (t == 2) chaleur(j, 1.05f * force, 3f + 3f * force);
        }
    }

    private void copier(int de, int vers) {
        if (de == vers) return;
        x[vers] = x[de];
        y[vers] = y[de];
        z[vers] = z[de];
        xo[vers] = xo[de];
        yo[vers] = yo[de];
        zo[vers] = zo[de];
        vx[vers] = vx[de];
        vy[vers] = vy[de];
        vz[vers] = vz[de];
        frein[vers] = frein[de];
        poids[vers] = poids[de];
        vent[vers] = vent[de];
        t0[vers] = t0[de];
        t1[vers] = t1[de];
        hate[vers] = hate[de];
        tour[vers] = tour[de];
        vtour[vers] = vtour[de];
        chaud[vers] = chaud[de];
        froid[vers] = froid[de];
        opaque[vers] = opaque[de];
        entree[vers] = entree[de];
        sortie[vers] = sortie[de];
        sol[vers] = sol[de];
        long_[vers] = long_[de];
        teinte[vers] = teinte[de];
        age[vers] = age[de];
        vie[vers] = vie[de];
        jour[vers] = jour[de];
        genre[vers] = genre[de];
        peinture[vers] = peinture[de];
        image[vers] = image[de];
        traine[vers] = traine[de];
    }

    // ------------------------------------------------------------------ dessin
    /** Fumée trop proche de l'œil : elle s'efface avant de remplir l'écran. Réglée par le brouillard des nuages ({@code CloudFog}). */
    public float visible = 1f, presDeLoeil = 0f, loinCache = Float.POSITIVE_INFINITY;

    /**
     * Écrit les sommets, de la plus lointaine à la plus proche. Caméra en (cx, cy, cz), regard (ax, ay, az), gauche (lx…) et haut (hx…) de
     * l'image, {@code pt} : fraction de tick. Rend le nombre de particules écrites.
     */
    public int dessiner(double cx, double cy, double cz, float ax, float ay, float az, float lx, float ly, float lz, float hx, float hy, float hz, float pt, Sortie s) {
        int m = 0;
        for (int i = 0; i < n; i++) {
            if (age[i] < 0) continue;
            float px = (float) (xo[i] + (x[i] - xo[i]) * pt - cx), py = (float) (yo[i] + (y[i] - yo[i]) * pt - cy), pz = (float) (zo[i] + (z[i] - zo[i]) * pt - cz);
            float d = px * ax + py * ay + pz * az, t = grandeur(i, pt);
            if (d < -t * 1.5f) continue;   // derrière l'œil
            float d2 = px * px + py * py + pz * pz;
            // les lueurs et la matière passent juste avant la fumée de la même place
            if (peinture[i] == LUEUR) d2 *= 0.98f;
            ordre[m++] = (long) (Integer.MAX_VALUE - Float.floatToRawIntBits(d2)) << 32 | i;
        }
        if (m == 0) return 0;
        Arrays.sort(ordre, 0, m);
        peint = peintEcran = 0f;
        bordG = bordB = 1f;
        bordD = bordH = -1f;
        vers = s;
        int de = trier(m, cx, cy, cz, ax, ay, az, lx, ly, lz, hx, hy, hz, pt);
        int faites = 0;
        for (int k = de; k < m; k++) {
            int i = (int) ordre[k];
            if (i >= 0 && une(i, cx, cy, cz, lx, ly, lz, hx, hy, hz, pt, suivre)) faites++;
        }
        dessinees = faites;
        return faites;
    }

    /** Ouverture de la caméra (cases 0,0 et 1,1 de la matrice de projection) : ce que chaque bouffée couvre à l'écran. */
    public float ouvertureX = 0.80f, ouvertureY = 1.43f;
    private static final int GX = 64, GY = 36;
    /** Ce qui passe encore à travers la fumée déjà posée devant, par carreau de l'écran. */
    private final float[] clair = new float[GX * GY];
    /** Par carreau : la plus grande profondeur déjà dessinée, puis celle de sa plaque ({@link #plaque}). */
    private final float[] fondDe = new float[GX * GY], bouche = new float[GX * GY];
    /** Par ligne : première et dernière colonne où l'on voit encore quelque chose. Le reste n'est plus parcouru. */
    private final int[] ouvreG = new int[GY], ouvreD = new int[GY];
    /**
     * Un carreau bouché ne cache que ce qui est PLUS LOIN que ce qui l'a bouché ({@link #bouche}, {@link #voile}) : les bouffées sont prises de la plus
     * proche à la plus lointaine de l'œil, mais une grande, sur le côté, peut passer devant un mur ou un joueur alors que son centre est loin. La jeter
     * laissait voir ce mur, en carrés (26/12). Par ligne : la plus grande de ces profondeurs.
     */
    private final float[] voile = new float[GX * GY], fondLigne = new float[GY];
    private static final float VU = 0.012f;
    /** Façon de peindre des écrans de fumée, du gaz et des fumées blanches : lumière étale (programme nuee). */
    private static final float DOUX = 0.3f;
    /** Un carreau est bouché quand il ne passe plus que cette part de ce qui est derrière. */
    private static final float BOUCHE = 0.05f, BOUCHE_ECRAN = 0.05f;
    /** Bouffée qui a bouché le carreau, si c'est un écran de fumée ou du gaz (−1 sinon) : une plaque de fumée pleine s'y pose, elle cache tout. */
    private final int[] plaque = new int[GX * GY];
    /**
     * Morceaux de bouffée encore visibles, quand une partie est cachée : quatre octets (colonne de début et de fin, ligne de début et de fin). La carte ne
     * reçoit que ceux-là : elle ne passe plus son temps à rejeter un à un les points cachés.
     */
    private int[] morceaux = new int[4096];
    private int nbMorceaux;
    private final int[] premier = new int[MAX];
    private final short[] combien = new short[MAX];
    private final float[] coupeA = new float[32], coupeB = new float[32];
    private float rx_, ry_, rz_, gx_, gy_, gz_, vx_, vy_, vz_;
    /** Surface de fumée au plus, en écrans : au-delà, les plus lointaines s'effacent (elles sont presque cachées). */
    private static final float SURFACE = 1.5f;
    private final float[] fondue = new float[MAX];
    private static final float LOIN = 55f;

    /**
     * De la plus proche à la plus lointaine : une bouffée hors de l'écran, ou entièrement derrière une fumée déjà opaque, n'est pas dessinée (rang mis à
     * −1). C'est là que part le temps d'une fumée épaisse : des dizaines de couches que personne ne voit. Rend le premier rang utile.
     */
    private int trier(int m, double cx, double cy, double cz, float ax, float ay, float az, float lx, float ly, float lz, float hx, float hy, float hz, float pt) {
        Arrays.fill(clair, 1f);
        Arrays.fill(fondDe, 0f);
        Arrays.fill(plaque, -1);
        Arrays.fill(bouche, 0f);
        Arrays.fill(voile, 0f);
        Arrays.fill(fondLigne, 0f);
        Arrays.fill(ouvreG, 0);
        Arrays.fill(ouvreD, GX - 1);
        rx_ = ax;
        ry_ = ay;
        rz_ = az;
        gx_ = lx;
        gy_ = ly;
        gz_ = lz;
        vx_ = hx;
        vy_ = hy;
        vz_ = hz;
        nbMorceaux = 0;
        float surface = 0f;
        for (int k = m - 1; k >= 0; k--) {
            int i = (int) ordre[k];
            fondue[i] = 1f;
            combien[i] = 0;
            float px = (float) (xo[i] + (x[i] - xo[i]) * pt - cx), py = (float) (yo[i] + (y[i] - yo[i]) * pt - cy), pz = (float) (zo[i] + (z[i] - zo[i]) * pt - cz);
            float t = grandeur(i, pt), r = t * 0.46f;
            if (genre[i] != BOUFFEE) {
                if (autre(i, px, py, pz, t * 0.5f)) ordre[k] = -1L;
                else if (image[i] >= I_FLAMME && image[i] < I_FLAMME + 8 && peinture[i] == FUMEE) flammer(i, px, py, pz, t, pt);
                continue;
            }
            if (sol[i] > -1e8f && traine[i] == 0) py = Math.max(py, (float) (sol[i] - cy) + t * 0.33f);
            float d = px * ax + py * ay + pz * az;
            if (d < 0.07f) {                                // tournée vers l'œil, donc à plat devant lui : derrière, on n'en voit rien
                if (d < 0.02f) ordre[k] = -1L;
                continue;
            }
            float sx = -(px * lx + py * ly + pz * lz) / d * ouvertureX, sy = (px * hx + py * hy + pz * hz) / d * ouvertureY, rx = r / d * ouvertureX, ry = r / d * ouvertureY;
            if (sx - rx > 1f || sx + rx < -1f || sy - ry > 1f || sy + ry < -1f) {
                ordre[k] = -1L;
                continue;
            }
            int x0 = Math.max(0, (int) ((sx - rx + 1f) * 0.5f * GX)), x1 = Math.min(GX - 1, (int) ((sx + rx + 1f) * 0.5f * GX));
            int y0 = Math.max(0, (int) ((sy - ry + 1f) * 0.5f * GY)), y1 = Math.min(GY - 1, (int) ((sy + ry + 1f) * 0.5f * GY));
            // noir sur noir : derrière une fumée sombre presque opaque, une autre fumée sombre ne se voit pas
            boolean sombre = peinture[i] == FUMEE && (teinte[i] >> 8 & 255) < 0x50 && chaud[i] * Math.exp(-age[i] / froid[i]) < 0.15f;
            float passe = 0f, vue = 0f, seuil = traine[i] == 2 ? VU : 0.03f;
            int vus = 0, tous = (x1 - x0 + 1) * (y1 - y0 + 1);
            for (int b = y0; b <= y1; b++) {
                boolean devant = d <= fondLigne[b];
                for (int c = b * GX + (devant ? x0 : Math.max(x0, ouvreG[b])), f = b * GX + (devant ? x1 : Math.min(x1, ouvreD[b])); c <= f; c++) {
                    float v = clair[c];
                    if (v < 0.20f && d <= (v < BOUCHE ? bouche[c] : voile[c])) v = 1f;      // devant ce qui bouche : on la voit
                    vue += v;
                    if (v > passe) passe = v;
                    if (v >= seuil) vus++;
                    if (d > fondDe[c]) fondDe[c] = d;
                }
            }
            vue /= tous;
            if (passe < (traine[i] == 2 ? VU : sombre ? 0.20f : 0.05f)) {
                ordre[k] = -1L;
                continue;
            }
            if (peinture[i] != FUMEE) continue;
            // au-delà de 60 blocs, une fumée noire sur deux s'efface et les autres grossissent un peu : même colonne, moitié moins de couches
            if (d > LOIN && (vie[i] & 1) == 1 && (teinte[i] >> 8 & 255) < 0x50) {
                fondue[i] = Math.max(0f, 1f - (d - LOIN) / 20f);
                if (fondue[i] <= 0f) {
                    ordre[k] = -1L;
                    continue;
                }
            }
            // surface vraiment à l'écran, d'après son contour (un peu moins de la moitié du carré)
            float w = Math.min(1f, sx + rx) - Math.max(-1f, sx - rx), h = Math.min(1f, sy + ry) - Math.max(-1f, sy - ry);
            surface += w * h * 0.25f * 0.62f;
            float vraie = w * h * 0.25f * 0.62f * vus / tous;
            if (surface > SURFACE && traine[i] != 2) {
                // celles qu'on voit encore nettement restent, les autres s'effacent
                fondue[i] *= Math.max(Math.min(1f, Math.max(0f, (vue - 0.10f) / 0.35f)), 1f - (surface - SURFACE) / (SURFACE * 0.4f));
                if (fondue[i] <= 0f) {
                    ordre[k] = -1L;
                    continue;
                }
            }
            // son coeur, vraiment opaque, cache ce qui est derrière
            float age_ = age[i] + pt, u = age_ / vie[i], o = opaque[i] * Math.min(1f, age_ / entree[i]) * fondue[i] * effacee(i, px, py, pz, t);
            if (image[i] >= I_BOUFFEE + 8) continue;
            // son bas fond au ras du sol, d'un sommet à l'autre : ni découpée, ni comptée comme opaque
            boolean basse = sol[i] > -1e8f && py - t * 0.5f - (float) (sol[i] - cy) < Math.min(t * 0.24f, traine[i] == 1 ? 0.6f : 9f);
            if (d < LOIN && !basse && tous >= 12 && (tous - vus) * 6 >= tous) decouper(i, x0, x1, y0, y1, seuil, vus, d);
            float use = 0f;
            if (u > sortie[i]) {                            // même usure que dans « une »
                float fin = (u - sortie[i]) / (1f - sortie[i]), bout = traine[i] == 2 ? fin : fin / 0.72f;
                if (bout >= 1f) continue;
                use = bout * (traine[i] == 2 ? 0.95f : 0.62f);
                o *= 1f - bout * bout * bout;
            }
            if (traine[i] == 2) o = grouper(i, o);
            if (o < 0.03f) continue;                        // pas dessinée (« une »)
            peint += vraie;
            if (traine[i] == 2) peintEcran += vraie;
            if (o > 0.3f && !basse) couvrir(i, sx, sy, d, t, o, use, pt);
        }
        int de = 0;
        while (de < m && (int) ordre[de] < 0) de++;
        return de;
    }

    /** Ce carreau ne laisse-t-il plus rien voir à la profondeur d ? */
    private boolean cache(int c, float seuil, float d) {
        return clair[c] < seuil && d > bouche[c];
    }

    /** Retient les rectangles de carreaux où cette bouffée se voit encore, si une bonne part est déjà bouchée. */
    private void decouper(int i, int x0, int x1, int y0, int y1, float seuil, int n, float d) {
        int debut = nbMorceaux;
        if (morceaux.length < debut + n) morceaux = Arrays.copyOf(morceaux, Math.max(morceaux.length * 2, debut + n));
        int avant = debut;                                  // premier morceau de la ligne précédente
        for (int b = y0; b <= y1; b++) {
            int ligne = nbMorceaux;
            boolean devant = d <= fondLigne[b];
            for (int a = devant ? x0 : Math.max(x0, ouvreG[b]), f = devant ? x1 : Math.min(x1, ouvreD[b]); a <= f; a++) {
                if (cache(b * GX + a, seuil, d)) continue;
                int de = a;
                while (a < f && !cache(b * GX + a + 1, seuil, d)) a++;
                // même largeur que juste au-dessous : le morceau s'allonge
                boolean suite = false;
                for (int k = avant; k < ligne && !suite; k++) {
                    int m = morceaux[k];
                    if ((m & 0xFF) == de && (m >> 8 & 0xFF) == a + 1 && (m >>> 24) == b) {
                        morceaux[k] = m & 0xFFFFFF | b + 1 << 24;
                        suite = true;
                    }
                }
                if (!suite) morceaux[nbMorceaux++] = de | a + 1 << 8 | b << 16 | b + 1 << 24;
            }
            if (nbMorceaux > ligne) avant = Math.max(debut, avant);
        }
        premier[i] = debut;
        combien[i] = (short) (nbMorceaux - debut);
    }

    /** L'octogone d'une bouffée, coupé à un rectangle de carreaux : rend le nombre de sommets, rangés dans coupeA et coupeB (repère de l'image). */
    private int couper(float[] q, int m, float h, float rc, float rs, float d, float g0, float h0) {
        // bornes du morceau, en blocs vers la gauche et vers le haut, depuis le centre de la bouffée
        float gMax = -((m & 0xFF) * 2f / GX - 1f) * d / ouvertureX - g0, gMin = -((m >> 8 & 0xFF) * 2f / GX - 1f) * d / ouvertureX - g0;
        float hMin = ((m >> 16 & 0xFF) * 2f / GY - 1f) * d / ouvertureY - h0, hMax = ((m >>> 24) * 2f / GY - 1f) * d / ouvertureY - h0;
        int n = 8, de = 0;
        for (int k = 0; k < 8; k++) {
            float a = q[k * 2], b = q[k * 2 + 1];
            coupeA[k] = (-a * rc + b * rs) * h;
            coupeB[k] = (a * rs + b * rc) * h;
        }
        for (int bord = 0; bord < 4 && n > 0; bord++) {
            int vers = de ^ 16, s = 0;
            float lim = bord == 0 ? gMin : bord == 1 ? -gMax : bord == 2 ? hMin : -hMax;
            for (int k = 0; k < n; k++) {
                int j = de + k, l = de + (k + 1) % n;
                float a0 = coupeA[j], b0 = coupeB[j], a1 = coupeA[l], b1 = coupeB[l];
                float u = (bord == 0 ? a0 : bord == 1 ? -a0 : bord == 2 ? b0 : -b0) - lim, v = (bord == 0 ? a1 : bord == 1 ? -a1 : bord == 2 ? b1 : -b1) - lim;
                if (u >= 0f) {
                    coupeA[vers + s] = a0;
                    coupeB[vers + s++] = b0;
                }
                if (u >= 0f != v >= 0f) {
                    float w = u / (u - v);
                    coupeA[vers + s] = a0 + (a1 - a0) * w;
                    coupeB[vers + s++] = b0 + (b1 - b0) * w;
                }
            }
            de = vers;
            n = s;
        }
        for (int k = 0; k < n; k++) {
            float g = coupeA[de + k], v = coupeB[de + k];
            coupeA[k] = (-g * rc + v * rs) / h;
            coupeB[k] = (g * rs + v * rc) / h;
        }
        return n;
    }

    /** Part gardée par une fumée proche de l'œil : elle s'efface avant de remplir l'écran. */
    private float effacee(int i, float px, float py, float pz, float t) {
        float d = (float) Math.sqrt(px * px + py * py + pz * pz);
        if (d - t * 0.5f > loinCache) return 0f;            // perdue dans le brouillard du nuage : ni dessinée, ni comptée comme cachant quoi que ce soit
        float pres = traine[i] == 2 ? (d - t * (0.30f + 0.5f * presDeLoeil)) / (t * 0.18f) : (d - t * (0.30f + presDeLoeil)) / (t * 0.75f);
        pres = pres < 0f ? 0f : Math.min(1f, pres);
        // à moins de trois blocs, une bouffée remplit l'écran sans rien montrer : elle fond
        if (traine[i] != 2) pres *= Math.max(0f, Math.min(1f, (d - 1.2f) / 1.8f));
        pres = pres * pres * (3f - 2f * pres);
        // presque effacée, elle couvrait encore la moitié de l'écran pour rien : elle finit de fondre plus tôt
        if (traine[i] != 2) pres = Math.max(0f, (pres - 0.20f) * 1.25f);
        return pres * visible;
    }

    /**
     * Caméra dans le nuage : ses bouffées deviennent légères (le brouillard fait le reste), et il en fallait beaucoup. Une sur deux reste, aussi opaque
     * à elle seule que les deux ensemble ; presque effacées, elles ne sont plus dessinées.
     */
    private float grouper(int i, float o) {
        if (visible > 0.98f) return o;
        float w = Math.min(1f, (1f - visible) * 2f), p = (vie[i] & 1) == 0 ? 1f - (float) Math.pow(1f - Math.min(0.98f, o), 1f + w) : o * (1f - w);
        return Math.max(0f, p - 0.08f * w) / (1f - 0.08f * w);
    }

    /** Une langue de feu est opaque : elle cache celles de derrière. Même calcul que {@link #couvrir}, sur son plan debout. */
    private void flammer(int i, float px, float py, float pz, float t, float pt) {
        float a = age[i] + pt, u = a / vie[i], h = t * 0.5f, o = opaque[i] * Math.min(1f, a / entree[i]) * effacee(i, px, py, pz, t);
        if (o < 0.6f || u > sortie[i]) return;
        String p = PLEIN[8 + Math.min(7, (int) (u * 8f))];
        float q = (float) Math.sqrt(px * px + pz * pz) + 1e-4f, w = h * long_[i] * ((i & 1) == 0 ? 1f : -1f), sg = Math.signum(w), inc = tour[i] * h;
        float dx = -pz / q * sg, dz = px / q * sg;               // vers la droite de l'image
        float mx = px + dx * inc, my = py + h * 0.96f, mz = pz + dz * inc, nx = -dz, nz = dx, mn = mx * nx + mz * nz;
        float d = mx * rx_ + my * ry_ + mz * rz_, r = h * 1.05f;
        if (d < r + 0.3f || Math.abs(ry_) > 0.8f) return;
        // carreau plus grand que deux cases de l'image : on ne sait pas ce qu'il y a entre ses coins
        if (d / Math.min(ouvertureX * GX, ouvertureY * GY) * 2f > Math.min(Math.abs(w) * 0.5f, h * 0.25f)) return;
        float sx = -(mx * gx_ + my * gy_ + mz * gz_) / d * ouvertureX, sy = (mx * vx_ + my * vy_ + mz * vz_) / d * ouvertureY;
        int x0 = Math.max(0, (int) Math.ceil((sx - r / d * ouvertureX + 1f) * 0.5f * GX)), x1 = Math.min(GX, (int) ((sx + r / d * ouvertureX + 1f) * 0.5f * GX));
        int y0 = Math.max(0, (int) Math.ceil((sy - r / d * ouvertureY + 1f) * 0.5f * GY)), y1 = Math.min(GY, (int) ((sy + r / d * ouvertureY + 1f) * 0.5f * GY));
        if (x1 <= x0 || y1 <= y0) return;
        float[] hh = haut_, bb = bas_;
        for (int y = y0; y <= y1; y++) {
            float v = (y * 2f / GY - 1f) / ouvertureY;
            for (int x = x0; x <= x1; x++) {
                // où ce rayon de l'œil traverse le plan de la flamme
                float g = -(x * 2f / GX - 1f) / ouvertureX, ax = rx_ + gx_ * g + vx_ * v, ay = ry_ + gy_ * g + vy_ * v, az = rz_ + gz_ * g + vz_ * v, s = mn / (ax * nx + az * nz);
                float b0 = (ay * s - my) / h, a0 = ((ax * s - mx) * dx + (az * s - mz) * dz - b0 * inc) / Math.abs(w);
                int c = (int) Math.floor((a0 + 1f) * 4f), l = (int) Math.floor((1f - b0) * 8f);
                bb[x] = s < 0f || c < 0 || l < 0 || c > 7 || l > 15 ? 0f : (p.charAt(l * 8 + c) - 'a') * 0.04f;
            }
            if (y > y0) fermer(hh, bb, x0, x1, y - 1, o, -1);
            float[] z = hh;
            hh = bb;
            bb = z;
        }
    }

    /** Une ligne de carreaux : chacun laisse passer ce que son coin le moins opaque laisse passer. {@code ecran} : bouffée d'un écran de fumée ou d'un gaz, −1 sinon. */
    private void fermer(float[] h, float[] b, int x0, int x1, int y, float o, int ecran) {
        x0 = Math.max(x0, ouvreG[y]);
        x1 = Math.min(x1, ouvreD[y] + 1);
        for (int x = x0; x < x1; x++) {
            int c = y * GX + x;
            clair[c] *= 1f - o * Math.min(Math.min(b[x], b[x + 1]), Math.min(h[x], h[x + 1]));
            if (clair[c] >= 0.20f) continue;
            float fond = fondDe[c] * 1.002f + 0.03f;
            if (voile[c] == 0f) voile[c] = fond;
            if (bouche[c] == 0f && clair[c] < BOUCHE) {
                bouche[c] = fond;
                fondLigne[y] = Math.max(fondLigne[y], fond);
            }
            if (ecran >= 0 && plaque[c] < 0 && clair[c] < BOUCHE_ECRAN) {
                plaque[c] = ecran;
                clair[c] = 0f;
            }
        }
        while (ouvreG[y] <= ouvreD[y] && clair[y * GX + ouvreG[y]] < VU) ouvreG[y]++;
        while (ouvreD[y] >= ouvreG[y] && clair[y * GX + ouvreD[y]] < VU) ouvreD[y]--;
    }

    /** Coins de carreaux d'une ligne, gardés pour la suivante. */
    private final float[] haut_ = new float[GX + 1], bas_ = new float[GX + 1];

    /** Ce que cette bouffée laisse passer dans chaque carreau, lu dans son image telle qu'elle est tournée. */
    private void couvrir(int i, float sx, float sy, float d, float t, float o, float use, float pt) {
        float qx = t * 0.40f / d * ouvertureX, qy = t * 0.40f / d * ouvertureY;
        int x0 = Math.max(0, (int) Math.ceil((sx - qx + 1f) * 0.5f * GX)), x1 = Math.min(GX, (int) ((sx + qx + 1f) * 0.5f * GX));
        int y0 = Math.max(0, (int) Math.ceil((sy - qy + 1f) * 0.5f * GY)), y1 = Math.min(GY, (int) ((sy + qy + 1f) * 0.5f * GY));
        // carreau plus grand que deux cases de l'image : on ne sait pas ce qu'il y a entre ses coins
        float cote = d / t / Math.min(ouvertureX * GX, ouvertureY * GY) * 32f;
        if (x1 <= x0 || y1 <= y0 || cote > 2.8f) return;
        float an = tour[i] + vtour[i] * (pt - 1f), k = d / t * 16f, co = (float) Math.cos(an) * k, si = (float) Math.sin(an) * k;
        float[] p = OPAQUE[image[i] - I_BOUFFEE], q = SOLIDE[image[i] - I_BOUFFEE];
        float reste = use > 0.004f ? 0.5f * (1f - use) - use / 0.34f : 10f, pas = 2f / GX / ouvertureX;
        float[] h = haut_, b = bas_;
        for (int y = y0; y <= y1; y++) {
            // coins de cette ligne utiles aux carreaux encore ouverts, au-dessous et au-dessus d'elle
            int g0 = GX, g1 = -1;
            for (int l = Math.max(y0, y - 1); l <= Math.min(y1 - 1, y); l++) {
                g0 = Math.min(g0, ouvreG[l]);
                g1 = Math.max(g1, ouvreD[l]);
            }
            int de = Math.max(x0, g0), a = Math.min(x1, g1 + 1);
            float v = (y * 2f / GY - 1f - sy) / ouvertureY, g = (sx - (de * 2f / GX - 1f)) / ouvertureX, c = 8f - g * co + v * si, l = 8f - g * si - v * co;
            for (int x = de; x <= a; x++) {
                int n = c >= 0f && l >= 0f && c < 16f && l < 16f ? (int) l * 16 + (int) c : 0;
                b[x] = p[n] == 0f ? 0f : p[n] * Math.max(0f, Math.min(1f, q[n] + reste));
                c += pas * co;
                l += pas * si;
            }
            if (y > y0) fermer(h, b, x0, x1, y - 1, o, traine[i] == 2 ? i : -1);
            float[] w = h;
            h = b;
            b = w;
        }
    }

    /** Flamme, gerbe, trait, éclat : caché en entier par la fumée devant lui ? Sinon, les carreaux qu'il touche gardent au moins sa profondeur. */
    private boolean autre(int i, float px, float py, float pz, float h) {
        float r = h * Math.max(1f, genre[i] == TRAIT ? 1f : long_[i]) + (genre[i] == TRAIT ? (float) Math.sqrt(vx[i] * vx[i] + vy[i] * vy[i] + vz[i] * vz[i]) * long_[i] * 0.5f : 0f);
        if (genre[i] == DEBOUT) py += h * 0.96f;
        float d = px * rx_ + py * ry_ + pz * rz_;
        if (d < r + 0.05f) return false;
        float sx = -(px * gx_ + py * gy_ + pz * gz_) / d * ouvertureX, sy = (px * vx_ + py * vy_ + pz * vz_) / d * ouvertureY, w = r / d * ouvertureX, e = r / d * ouvertureY;
        if (sx - w > 1f || sx + w < -1f || sy - e > 1f || sy + e < -1f) return genre[i] == DEBOUT;
        if (genre[i] == DEBOUT) {
            int x0 = Math.max(0, (int) ((sx - w + 1f) * 0.5f * GX)), x1 = Math.min(GX - 1, (int) ((sx + w + 1f) * 0.5f * GX));
            int y0 = Math.max(0, (int) ((sy - e + 1f) * 0.5f * GY)), y1 = Math.min(GY - 1, (int) ((sy + e + 1f) * 0.5f * GY));
            float passe = 0f;
            for (int b = y0; b <= y1 && passe < BOUCHE; b++) for (int a = x0; a <= x1; a++) passe = Math.max(passe, cache(b * GX + a, BOUCHE, d - r) ? 0f : 1f);
            if (passe < BOUCHE) return true;
        }
        // elle n'est pas tournée vers l'œil : son bout le plus lointain compte
        float fond = r;
        if (genre[i] == DEBOUT) {
            float q = (float) Math.sqrt(px * px + pz * pz) + 1e-4f;
            fond = (Math.abs(ry_) + Math.abs(pz * rx_ - px * rz_) / q * (long_[i] + Math.abs(tour[i]))) * h;
        }
        profonde(sx, sy, r / d, d + fond);
        return false;
    }

    /** Ce qui est dessiné ici, à la profondeur d : la plaque de ces carreaux se posera derrière. */
    private void profonde(float sx, float sy, float r, float d) {
        int x0 = Math.max(0, (int) ((sx - r * ouvertureX + 1f) * 0.5f * GX)), x1 = Math.min(GX - 1, (int) ((sx + r * ouvertureX + 1f) * 0.5f * GX));
        int y0 = Math.max(0, (int) ((sy - r * ouvertureY + 1f) * 0.5f * GY)), y1 = Math.min(GY - 1, (int) ((sy + r * ouvertureY + 1f) * 0.5f * GY));
        for (int b = y0; b <= y1; b++) for (int a = x0; a <= x1; a++) if (fondDe[b * GX + a] < d) fondDe[b * GX + a] = d;
    }

    /**
     * Après {@link #dessiner} : les plaques des écrans de fumée et du gaz, à dessiner d'abord, avec le programme de la nuée ET dans la profondeur. Pleines,
     * de la teinte de la fumée qui les couvre, on n'en voit que ce qui passe encore à travers elle ; derrière, plus rien n'est peint. Rend leur nombre.
     */
    public int plaques(Sortie s) {
        int faites = 0;
        for (int b = 0; b < GY; b++) {
            for (int a = 0; a < GX; a++) {
                int i = plaque[b * GX + a];
                if (i < 0) continue;
                float d = bouche[b * GX + a];
                int de = a;
                while (a + 1 < GX && plaque[b * GX + a + 1] >= 0 && Math.abs(bouche[b * GX + a + 1] - d) < d * 0.08f) d = Math.max(d, bouche[b * GX + ++a]);
                angle(s, i, d, de, b);
                angle(s, i, d, a + 1, b);
                angle(s, i, d, a + 1, b + 1);
                angle(s, i, d, de, b + 1);
                faites++;
            }
        }
        return faites;
    }

    /** Un coin de plaque : même place à l'écran que son carreau, même place dans le coeur plein de la sixième bouffée pour tout l'écran (pas de raccord). */
    private void angle(Sortie s, int i, float d, int a, int b) {
        float g = (a * 2f / GX - 1f) * -d / ouvertureX, h = (b * 2f / GY - 1f) * d / ouvertureY;
        int[] c = CASES[I_BOUFFEE + 5];
        float u = (c[0] + c[2] * (0.34f + 0.32f * a / GX)) / COTE, v = (c[1] + c[3] * (0.66f - 0.32f * b / GY)) / COTE;
        int rvb = teinte[i];
        s.sommet(rx_ * d + gx_ * g + vx_ * h, ry_ * d + gy_ * g + vy_ * h, rz_ * d + gz_ * g + vz_ * h, (rvb >> 16 & 255) / 255f, (rvb >> 8 & 255) / 255f, (rvb & 255) / 255f, 1f, u, v, jour[i] >> 4, jour[i] & 15, 0f, 0f, DOUX, 1f, 0f);
    }

    private int dessinees;
    /** Après {@link #dessiner} : écrans de fumée peints à peu près, dont ceux de l'écran de fumée et du gaz ; rectangle touché (−1 à 1). */
    public float peint, peintEcran, bordG, bordB, bordD, bordH;
    private Sortie vers;
    /** Passe chaque sommet à la vraie sortie, en notant jusqu'où il va à l'écran. */
    private final Sortie suivre = (x, y, z, r, g, b, a, u, v, bloc, ciel, chaleur, usure, peinture, co, si) -> {
        float d = x * rx_ + y * ry_ + z * rz_;
        if (d < 0.06f) {
            bordG = bordB = -1f;
            bordD = bordH = 1f;
        } else {
            float sx = -(x * gx_ + y * gy_ + z * gz_) / d * ouvertureX, sy = (x * vx_ + y * vy_ + z * vz_) / d * ouvertureY;
            if (sx < bordG) bordG = sx;
            if (sx > bordD) bordD = sx;
            if (sy < bordB) bordB = sy;
            if (sy > bordH) bordH = sy;
        }
        vers.sommet(x, y, z, r, g, b, a, u, v, bloc, ciel, chaleur, usure, peinture, co, si);
    };

    /** Ce que la dernière image a envoyé, en une ligne (essais seulement). */
    public String compte() {
        int coupees = 0, touches = 0, plaques = 0, minces = 0;
        for (int i = 0; i < n; i++) if (combien[i] > 0) coupees++;
        for (int c = 0; c < clair.length; c++) {
            if (plaque[c] >= 0) plaques++;
            if (plaque[c] >= 0 || clair[c] < 0.98f) touches++;
            if (plaque[c] < 0 && clair[c] < 0.30f) minces++;
        }
        return n + " particules, " + dessinees + " dessinées, " + coupees + " découpées en " + nbMorceaux + " morceaux ; carreaux de l'écran : " + clair.length + ", couverts " + touches
                + ", fond plein " + plaques + ", presque bouchés sans fond " + minces + " ; visible " + Math.round(visible * 100) + " %" + String.format(java.util.Locale.ROOT, " ; %.2f écrans estimés, dont %.2f de fumée d'écran", peint, peintEcran);
    }

    private float grandeur(int i, float pt) {
        float a = Math.max(0f, age[i] + pt);
        return t0[i] + (t1[i] - t0[i]) * (1f - (float) Math.exp(-a * hate[i]));
    }

    /** Les huit coins d'un octogone en trois quadrilatères. */
    private static final int[] ORDRE8 = {0, 1, 2, 3, 0, 3, 4, 7, 4, 5, 6, 7};

    private boolean une(int i, double cx, double cy, double cz, float lx, float ly, float lz, float hx, float hy, float hz, float pt, Sortie s) {
        float a = age[i] + pt, u = a / vie[i];
        float px = (float) (xo[i] + (x[i] - xo[i]) * pt - cx), py = (float) (yo[i] + (y[i] - yo[i]) * pt - cy), pz = (float) (zo[i] + (z[i] - zo[i]) * pt - cz);
        float t = grandeur(i, pt), o = opaque[i] * Math.min(1f, a / entree[i]) * fondue[i];
        // poussière et feu au ras du sol : l'image reste posée dessus, sans bord coupé net par le terrain
        if (genre[i] == BOUFFEE && sol[i] > -1e8f && traine[i] == 0) py = Math.max(py, (float) (sol[i] - cy) + t * 0.33f);
        float fin = u <= sortie[i] ? 0f : (u - sortie[i]) / (1f - sortie[i]);
        byte p = peinture[i], g = genre[i];
        float usure = 0f, ch = chaud[i] > 0f ? chaud[i] * (float) Math.exp(-a / froid[i]) : 0f;
        if (p == FUMEE) {
            // la fumée s'effiloche par ses bords au lieu de pâlir d'un bloc
            if (traine[i] == 2) {
                usure = fin * 0.95f;
                o *= 1f - fin * fin * fin;
            } else {
                // elle s'arrête quand il n'en reste que des miettes : les dernières coûtaient autant qu'une bouffée pleine sans se voir
                float w = fin / 0.72f;
                if (w >= 1f) return false;
                usure = w * 0.62f;
                o *= 1f - w * w * w;
            }
            float d = (float) Math.sqrt(px * px + py * py + pz * pz);
            if (d > LOIN && (teinte[i] >> 8 & 255) < 0x50) t *= 1f + 0.22f * Math.min(1f, (d - LOIN) / 20f);
            o *= effacee(i, px, py, pz, t);
            if (traine[i] == 2) o = grouper(i, o);
            if (o < 0.03f) return false;
        } else {
            o *= 1f - fin;
        }
        if (o < 0.004f) return false;
        int im = image[i];
        if (im >= I_FLAMME && im < I_FLAMME + 8) im = I_FLAMME + Math.min(7, (int) (u * 8f));      // une vie de flamme en huit images
        int[] c = CASES[im];
        float e = 0.5f / COTE, u0 = c[0] / (float) COTE + e, v0 = c[1] / (float) COTE + e, u1 = (c[0] + c[2]) / (float) COTE - e, v1 = (c[1] + c[3]) / (float) COTE - e;
        float dx, dy, dz, ex, ey, ez;   // demi-côtés de l'image : vers la droite, vers le haut
        float rc = 1f, rs = 0f;         // rotation de l'image à l'écran
        float h = t * 0.5f;
        switch (g) {
            case DEBOUT -> {
                // debout, tourné vers l'œil autour de la verticale ; posé sur sa base
                float q = (float) Math.sqrt(px * px + pz * pz) + 1e-4f;
                float w = h * long_[i] * ((i & 1) == 0 ? 1f : -1f);
                dx = pz / q * -w;
                dy = 0f;
                dz = px / q * w;
                float inc = tour[i];
                ex = dx / Math.max(1e-4f, Math.abs(w)) * inc * h;
                ey = h;
                ez = dz / Math.max(1e-4f, Math.abs(w)) * inc * h;
                px += ex;
                py += h * 0.96f;
                pz += ez;
            }
            case TRAIT -> {
                float wx = vx[i], wy = vy[i], wz = vz[i], v = (float) Math.sqrt(wx * wx + wy * wy + wz * wz);
                if (v < 1e-4f) {
                    wy = 1f;
                    v = 1f;
                }
                float l = Math.max(h, v * long_[i] * 0.5f);
                dx = wx / v * l;
                dy = wy / v * l;
                dz = wz / v * l;
                float nx = dy * pz - dz * py, ny = dz * px - dx * pz, nz = dx * py - dy * px, q = (float) Math.sqrt(nx * nx + ny * ny + nz * nz);
                if (q < 1e-6f) return false;
                ex = nx / q * h;
                ey = ny / q * h;
                ez = nz / q * h;
            }
            case PLAT -> {
                float co = (float) Math.cos(tour[i]) * h, si = (float) Math.sin(tour[i]) * h;
                dx = co;
                dy = 0f;
                dz = si;
                ex = si;
                ey = 0f;
                ez = -co;
            }
            default -> {
                float an = tour[i] + vtour[i] * (pt - 1f);
                rc = (float) Math.cos(an);
                rs = (float) Math.sin(an);
                float co = rc * h, si = rs * h;
                dx = -lx * co + hx * si;
                dy = -ly * co + hy * si;
                dz = -lz * co + hz * si;
                ex = lx * si + hx * co;
                ey = ly * si + hy * co;
                ez = lz * si + hz * co;
            }
        }
        int rvb = teinte[i], bloc = jour[i] >> 4, ciel = jour[i] & 15;
        float r = (rvb >> 16 & 255) / 255f, v = (rvb >> 8 & 255) / 255f, b = (rvb & 255) / 255f, pe = p == FUMEE ? traine[i] == 2 || (rvb >> 8 & 255) > 0xB0 ? DOUX : 0f : p == LUEUR ? 1f : -1f;
        int k = g == BOUFFEE ? (im < 8 ? im : im == I_HALO ? 8 : im == I_ETOILE ? 9 : -1) : g == DEBOUT ? (im == I_GERBE ? 18 : im >= I_FLAMME && im < I_FLAMME + 8 ? 10 + im - I_FLAMME : -1) : -1;
        if (k >= 0) {
            // octogone au plus près de l'image : trois quadrilatères
            float[] q = COINS[k];
            float mu = (u0 + u1) * 0.5f, mv = (v0 + v1) * 0.5f, du = (u1 - u0) * 0.5f, dv = (v0 - v1) * 0.5f;
            boolean fond = g == BOUFFEE && sol[i] > -1e8f;
            float bas = (float) (sol[i] - cy), haut = 1f / Math.min(t * 0.24f, traine[i] == 1 ? 0.6f : 9f);
            if (combien[i] > 0) {
                float d = px * rx_ + py * ry_ + pz * rz_, g0 = px * gx_ + py * gy_ + pz * gz_, h0 = px * vx_ + py * vy_ + pz * vz_;
                boolean fait = false;
                for (int m = premier[i], f = m + combien[i]; m < f; m++) {
                    int n8 = couper(q, morceaux[m], h, rc, rs, d, g0, h0);
                    for (int c4 = 1; c4 + 1 < n8; c4 += 2) {
                        for (int e4 = 0; e4 < 4; e4++) {
                            int j = e4 == 0 ? 0 : Math.min(n8 - 1, c4 + e4 - 1);
                            float a0 = coupeA[j], b0 = coupeB[j], yy = py + dy * a0 + ey * b0, oo = fond ? o * Math.max(0f, Math.min(1f, (yy - bas) * haut)) : o;
                            s.sommet(px + dx * a0 + ex * b0, yy, pz + dz * a0 + ez * b0, r, v, b, oo, mu + du * a0, mv + dv * b0, bloc, ciel, ch, usure, pe, rc, rs);
                        }
                        fait = true;
                    }
                }
                return fait;
            }
            for (int e8 = 0; e8 < 12; e8++) {
                int j = ORDRE8[e8] * 2;
                float a0 = q[j], b0 = q[j + 1];
                float yy = py + dy * a0 + ey * b0, oo = fond ? o * Math.max(0f, Math.min(1f, (yy - bas) * haut)) : o;
                s.sommet(px + dx * a0 + ex * b0, yy, pz + dz * a0 + ez * b0, r, v, b, oo, mu + du * a0, mv + dv * b0, bloc, ciel, ch, usure, pe, rc, rs);
            }
            return true;
        }
        s.sommet(px - dx + ex, py - dy + ey, pz - dz + ez, r, v, b, o, u0, v0, bloc, ciel, ch, usure, pe, rc, rs);
        s.sommet(px - dx - ex, py - dy - ey, pz - dz - ez, r, v, b, o, u0, v1, bloc, ciel, ch, usure, pe, rc, rs);
        s.sommet(px + dx - ex, py + dy - ey, pz + dz - ez, r, v, b, o, u1, v1, bloc, ciel, ch, usure, pe, rc, rs);
        s.sommet(px + dx + ex, py + dy + ey, pz + dz + ez, r, v, b, o, u1, v0, bloc, ciel, ch, usure, pe, rc, rs);
        return true;
    }
}
