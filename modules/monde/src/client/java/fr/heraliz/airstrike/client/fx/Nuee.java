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

    /** Ce que les particules demandent au monde. */
    public interface Decor {
        /** Hauteur du sol sous ce point. */
        float sol(double x, double y, double z);

        /** Lumière à cet endroit : bloc * 16 + ciel. */
        int lumiere(double x, double y, double z);
    }

    /** Reçoit les sommets (quatre par particule), par rapport à la caméra. */
    public interface Sortie {
        void sommet(float x, float y, float z, float r, float g, float b, float a, float u, float v, int bloc, int ciel, float chaleur, float usure, float peinture);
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
        int faites = 0;
        for (int k = 0; k < m; k++) if (une((int) ordre[k], cx, cy, cz, lx, ly, lz, hx, hy, hz, pt, s)) faites++;
        return faites;
    }

    private float grandeur(int i, float pt) {
        float a = Math.max(0f, age[i] + pt);
        return t0[i] + (t1[i] - t0[i]) * (1f - (float) Math.exp(-a * hate[i]));
    }

    private boolean une(int i, double cx, double cy, double cz, float lx, float ly, float lz, float hx, float hy, float hz, float pt, Sortie s) {
        float a = age[i] + pt, u = a / vie[i];
        float px = (float) (xo[i] + (x[i] - xo[i]) * pt - cx), py = (float) (yo[i] + (y[i] - yo[i]) * pt - cy), pz = (float) (zo[i] + (z[i] - zo[i]) * pt - cz);
        float t = grandeur(i, pt), o = opaque[i] * Math.min(1f, a / entree[i]);
        // poussière et feu au ras du sol : l'image reste posée dessus, sans bord coupé net par le terrain
        if (genre[i] == BOUFFEE && sol[i] > -1e8f) py = Math.max(py, (float) (sol[i] - cy) + t * 0.33f);
        float fin = u <= sortie[i] ? 0f : (u - sortie[i]) / (1f - sortie[i]);
        byte p = peinture[i], g = genre[i];
        float usure = 0f, ch = chaud[i] > 0f ? chaud[i] * (float) Math.exp(-a / froid[i]) : 0f;
        if (p == FUMEE) {
            // la fumée s'effiloche par ses bords au lieu de pâlir d'un bloc
            usure = fin * 0.95f;
            o *= 1f - fin * fin * fin;
            float d = (float) Math.sqrt(px * px + py * py + pz * pz);
            if (d - t * 0.5f > loinCache) return false;
            float pres = (d - t * (0.30f + presDeLoeil)) / (t * 0.75f);
            pres = pres < 0f ? 0f : Math.min(1f, pres);
            o *= pres * pres * (3f - 2f * pres) * visible;
        } else {
            o *= 1f - fin;
        }
        if (o < 0.004f) return false;
        int im = image[i];
        if (im >= I_FLAMME && im < I_FLAMME + 8) im = I_FLAMME + ((im - I_FLAMME + (int) (a * 0.55f)) & 7);
        int[] c = CASES[im];
        float e = 0.5f / COTE, u0 = c[0] / (float) COTE + e, v0 = c[1] / (float) COTE + e, u1 = (c[0] + c[2]) / (float) COTE - e, v1 = (c[1] + c[3]) / (float) COTE - e;
        float dx, dy, dz, ex, ey, ez;   // demi-côtés de l'image : vers la droite, vers le haut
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
                float an = tour[i] + vtour[i] * (pt - 1f), co = (float) Math.cos(an) * h, si = (float) Math.sin(an) * h;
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
        s.sommet(px - dx + ex, py - dy + ey, pz - dz + ez, r, v, b, o, u0, v0, bloc, ciel, ch, usure, pe);
        s.sommet(px - dx - ex, py - dy - ey, pz - dz - ez, r, v, b, o, u0, v1, bloc, ciel, ch, usure, pe);
        s.sommet(px + dx - ex, py + dy - ey, pz + dz - ez, r, v, b, o, u1, v1, bloc, ciel, ch, usure, pe);
        s.sommet(px + dx + ex, py + dy + ey, pz + dz + ez, r, v, b, o, u1, v0, bloc, ciel, ch, usure, pe);
        return true;
    }
}
