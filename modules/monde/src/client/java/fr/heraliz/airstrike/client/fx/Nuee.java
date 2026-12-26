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
     * plafond de surface, et de près le même effacement que l'ancienne bouffée. Contrôle : outils/aeronefs/Opacite.java.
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
        int de = trier(m, cx, cy, cz, ax, ay, az, lx, ly, lz, hx, hy, hz, pt);
        int faites = 0;
        for (int k = de; k < m; k++) {
            int i = (int) ordre[k];
            if (i >= 0 && une(i, cx, cy, cz, lx, ly, lz, hx, hy, hz, pt, s)) faites++;
        }
        return faites;
    }

    /** Ouverture de la caméra (cases 0,0 et 1,1 de la matrice de projection) : ce que chaque bouffée couvre à l'écran. */
    public float ouvertureX = 0.80f, ouvertureY = 1.43f;
    private static final int GX = 32, GY = 18;
    /** Ce qui passe encore à travers la fumée déjà posée devant, par carreau de l'écran. */
    private final float[] clair = new float[GX * GY];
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
        float surface = 0f;
        for (int k = m - 1; k >= 0; k--) {
            int i = (int) ordre[k];
            fondue[i] = 1f;
            if (genre[i] != BOUFFEE) continue;
            float px = (float) (xo[i] + (x[i] - xo[i]) * pt - cx), py = (float) (yo[i] + (y[i] - yo[i]) * pt - cy), pz = (float) (zo[i] + (z[i] - zo[i]) * pt - cz);
            float d = px * ax + py * ay + pz * az, t = grandeur(i, pt), r = t * 0.46f;
            if (d < r + 0.05f) continue;                    // autour de l'œil : toujours dessinée
            float sx = -(px * lx + py * ly + pz * lz) / d * ouvertureX, sy = (px * hx + py * hy + pz * hz) / d * ouvertureY, rx = r / d * ouvertureX, ry = r / d * ouvertureY;
            if (sx - rx > 1f || sx + rx < -1f || sy - ry > 1f || sy + ry < -1f) {
                ordre[k] = -1L;
                continue;
            }
            int x0 = Math.max(0, (int) ((sx - rx + 1f) * 0.5f * GX)), x1 = Math.min(GX - 1, (int) ((sx + rx + 1f) * 0.5f * GX));
            int y0 = Math.max(0, (int) ((sy - ry + 1f) * 0.5f * GY)), y1 = Math.min(GY - 1, (int) ((sy + ry + 1f) * 0.5f * GY));
            float passe = 0f;
            for (int b = y0; b <= y1 && passe < 1f; b++) for (int a = x0; a <= x1; a++) passe = Math.max(passe, clair[b * GX + a]);
            // noir sur noir : derrière une fumée sombre presque opaque, une autre fumée sombre ne se voit pas
            boolean sombre = peinture[i] == FUMEE && (teinte[i] >> 8 & 255) < 0x50 && chaud[i] * Math.exp(-age[i] / froid[i]) < 0.15f;
            if (passe < (traine[i] == 2 ? 0.012f : sombre ? 0.20f : 0.05f)) {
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
            if (surface > SURFACE && traine[i] != 2) {
                // celles qu'on voit encore nettement restent, les autres s'effacent
                fondue[i] *= Math.max(Math.min(1f, Math.max(0f, (passe - 0.12f) / 0.35f)), 1f - (surface - SURFACE) / (SURFACE * 0.4f));
                if (fondue[i] <= 0f) {
                    ordre[k] = -1L;
                    continue;
                }
            }
            // son coeur, vraiment opaque, cache ce qui est derrière
            float age_ = age[i] + pt, u = age_ / vie[i], o = opaque[i] * Math.min(1f, age_ / entree[i]) * fondue[i] * visible, prof = d - t * 0.5f;
            if (u > sortie[i] || o < 0.5f || prof < t * 0.7f) continue;
            float qx = t * 0.20f / d * ouvertureX, qy = t * 0.20f / d * ouvertureY;
            int u0 = Math.max(0, (int) Math.ceil((sx - qx + 1f) * 0.5f * GX)), u1 = Math.min(GX, (int) ((sx + qx + 1f) * 0.5f * GX));
            int v0 = Math.max(0, (int) Math.ceil((sy - qy + 1f) * 0.5f * GY)), v1 = Math.min(GY, (int) ((sy + qy + 1f) * 0.5f * GY));
            for (int b = v0; b < v1; b++) for (int a = u0; a < u1; a++) clair[b * GX + a] *= 1f - o * 0.94f;
        }
        int de = 0;
        while (de < m && (int) ordre[de] < 0) de++;
        return de;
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
            if (d - t * 0.5f > loinCache) return false;
            if (d > LOIN && (teinte[i] >> 8 & 255) < 0x50) t *= 1f + 0.22f * Math.min(1f, (d - LOIN) / 20f);
            float pres = traine[i] == 2 ? (d - t * 0.5f * (0.35f + presDeLoeil)) / (t * 0.4f) : (d - t * (0.30f + presDeLoeil)) / (t * 0.75f);
            pres = pres < 0f ? 0f : Math.min(1f, pres);
            // à moins de trois blocs, une bouffée remplit l'écran sans rien montrer : elle fond
            if (traine[i] != 2) pres *= Math.max(0f, Math.min(1f, (d - 1.2f) / 1.8f));
            o *= pres * pres * (3f - 2f * pres) * visible;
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
        float r = (rvb >> 16 & 255) / 255f, v = (rvb >> 8 & 255) / 255f, b = (rvb & 255) / 255f, pe = p == FUMEE ? 0f : p == LUEUR ? 1f : -1f;
        int k = g == BOUFFEE ? (im < 8 ? im : im == I_HALO ? 8 : im == I_ETOILE ? 9 : -1) : g == DEBOUT ? (im == I_GERBE ? 18 : im >= I_FLAMME && im < I_FLAMME + 8 ? 10 + im - I_FLAMME : -1) : -1;
        if (k >= 0) {
            // octogone au plus près de l'image : trois quadrilatères
            float[] q = COINS[k];
            float mu = (u0 + u1) * 0.5f, mv = (v0 + v1) * 0.5f, du = (u1 - u0) * 0.5f, dv = (v0 - v1) * 0.5f;
            boolean fond = g == BOUFFEE && sol[i] > -1e8f;
            float bas = (float) (sol[i] - cy), haut = 1f / Math.min(t * 0.24f, traine[i] == 1 ? 0.6f : 9f);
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
