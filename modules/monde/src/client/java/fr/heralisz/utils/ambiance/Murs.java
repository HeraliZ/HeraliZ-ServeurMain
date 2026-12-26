package fr.heralisz.utils.ambiance;

import java.util.Arrays;
import java.util.concurrent.locks.LockSupport;

/**
 * Ce que des murs pleins cachent à coup sûr (26/12, images par seconde). En ville, trois quarts de ce qui part à la carte graphique est derrière des immeubles. Le calcul,
 * fait en arrière-plan ({@link Caches}) : l'espace autour de l'œil est partagé en 6 × {@link #CASES} × {@link #CASES} cônes étroits ; un cône est bouché quand une couche
 * de cubes pleins couvre toute sa largeur, élargie de {@link #MARGE} blocs de chaque côté. Un morceau de carte est caché quand tous les cônes qui le touchent sont bouchés
 * avant lui. Grâce à la marge, c'est vrai pour TOUT œil à moins de {@link #MARGE} blocs de celui du calcul (sur chaque axe) : le résultat reste juste pendant qu'on avance.
 * <p>
 * En cas de doute (hors de la zone connue, cône trop large, bloc qui n'est pas un cube plein), rien n'est caché. Aucune classe de Minecraft ici : le même calcul est essayé
 * hors du jeu contre l'image complète.
 */
public final class Murs {
    // ------------------------------------------------------------------------------------------------------- RÉGLAGES
    /** Cônes par côté de chaque face du cube autour de l'œil. */
    static final int CASES = 48;
    /** Écart permis entre l'œil et le point du calcul, en blocs, sur chaque axe. */
    public static final double MARGE = 0.6;
    /** Le calcul s'arrête un instant après chaque milliseconde de travail (nanosecondes) : sur un PC à deux cœurs, le fil qui dessine n'attend jamais plus que cela. */
    private static final long ELAN = 1_000_000L, PAUSE = 300_000L;
    /** Distance la plus courte entre l'œil et un cube plein pour croire le calcul. */
    static final double RECUL = 0.16;
    /** Murs cherchés jusqu'à cette distance ; cônes plus larges que cela : jamais bouchés. */
    static final int PORTEE = 88, LARGEUR = 7;
    // ----------------------------------------------------------------------------------------------------------------

    /** Zone connue : LARGE × LARGE morceaux de carte de 16 blocs, l'œil dans celui du milieu, sur HAUT étages. */
    public static final int LARGE = 15, HAUT = 24;
    /** Un modèle dépasse de son morceau de carte d'un bloc au plus (la même marge qu'Embeddium pour le bord de l'image). */
    private static final double DEBORD = 1.125;
    /** Plus près que cela, un morceau n'est jamais caché. */
    static final double PRES = 32;

    /** Par morceau : un bit par cube plein, rangées d'est en ouest, puis nord-sud, puis de bas en haut (quatre rangées par nombre) ; null : rien de plein, ou inconnu. */
    private final long[][] morceaux;
    /** Par cône : la plus grande distance, le long de l'axe de la face, du mur qui le bouche ; infini : aucun. */
    private final float[] bouchons = new float[6 * CASES * CASES];
    private double ox, oy, oz;

    /** morceaux : LARGE × LARGE × HAUT, rangés par {@link #place} ; peut être rempli à nouveau entre deux calculs. */
    public Murs(long[][] morceaux) {
        this.morceaux = morceaux;
    }

    public static int place(int mx, int my, int mz) {
        return (my * LARGE + mz) * LARGE + mx;
    }

    /** Écrit un cube plein dans le masque d'un morceau (coordonnées de 0 à 15). */
    public static void ecrire(long[] masque, int x, int y, int z) {
        masque[y << 2 | z >> 2] |= 1L << ((z & 3) << 4 | x);
    }

    public static boolean lire(long[] masque, int x, int y, int z) {
        return (masque[y << 2 | z >> 2] >>> ((z & 3) << 4 | x) & 1) != 0;
    }

    private boolean plein(int x, int y, int z) {
        if (x < 0 || y < 0 || z < 0 || x >= LARGE * 16 || y >= HAUT * 16 || z >= LARGE * 16) return false;
        long[] m = morceaux[place(x >> 4, y >> 4, z >> 4)];
        return m != null && lire(m, x & 15, y & 15, z & 15);
    }

    /** Tous les blocs de cette boîte sont-ils pleins ? (une seule couche d'épaisseur sur un des axes) */
    private boolean pleins(int x0, int x1, int y0, int y1, int z0, int z1) {
        for (int y = y0; y <= y1; y++) {
            for (int z = z0; z <= z1; z++) {
                for (int x = x0; x <= x1; x++) if (!plein(x, y, z)) return false;
            }
        }
        return true;
    }

    private static int bas(double v) {
        return (int) Math.floor(v);
    }

    /** Une couche perpendiculaire à l'axe e (couche q), entre lo1 et hi1 sur l'axe a1, lo2 et hi2 sur l'axe a2 : pleine ? Trop large : non. */
    private boolean couche(int e, int q, int a1, double lo1, double hi1, double lo2, double hi2) {
        int m0 = bas(lo1), m1 = bas(hi1), n0 = bas(lo2), n1 = bas(hi2);
        return switch (e) {
            case 0 -> a1 == 1 ? pleins(q, q, m0, m1, n0, n1) : pleins(q, q, n0, n1, m0, m1);
            case 1 -> a1 == 0 ? pleins(m0, m1, q, q, n0, n1) : pleins(n0, n1, q, q, m0, m1);
            default -> a1 == 0 ? pleins(m0, m1, n0, n1, q, q) : pleins(n0, n1, m0, m1, q, q);
        };
    }

    private double axe(int a) {
        return a == 0 ? ox : a == 1 ? oy : oz;
    }

    private boolean bloc(int a, int p, int b, int q, int r) {
        // (a, b, le troisième) -> (x, y, z)
        int x = a == 0 ? p : b == 0 ? q : r, y = a == 1 ? p : b == 1 ? q : r, z = a == 2 ? p : b == 2 ? q : r;
        return plein(x, y, z);
    }

    /**
     * Cet œil est-il assez loin des murs ? Collé à un cube (moins de {@link #RECUL}), le plan de coupe de l'image passe au travers : on verrait ce qui est caché. Un joueur
     * debout, accroupi ou couché en est toujours plus loin ; une caméra penchée par un mod, peut-être pas.
     */
    public boolean libre(double x, double y, double z) {
        for (int k = 0; k < 8; k++) {
            if (plein(bas(x + ((k & 1) == 0 ? RECUL : -RECUL)), bas(y + ((k & 2) == 0 ? RECUL : -RECUL)), bas(z + ((k & 4) == 0 ? RECUL : -RECUL)))) return false;
        }
        return true;
    }

    private long reprise;

    /** Rend le cœur aux autres fils quand le calcul l'occupe depuis trop longtemps. */
    void souffler() {
        if (System.nanoTime() - reprise < ELAN) return;
        LockSupport.parkNanos(PAUSE);
        reprise = System.nanoTime();
    }

    /** Calcule les cônes vus d'un œil placé là (coordonnées dans la zone). Faux : l'œil est dans un cube plein, rien ne peut se dire. */
    public boolean calculer(double x, double y, double z) {
        ox = x;
        oy = y;
        oz = z;
        if (plein(bas(x), bas(y), bas(z))) return false;
        Arrays.fill(bouchons, Float.POSITIVE_INFINITY);
        double pas = 2.0 / CASES;
        reprise = System.nanoTime();
        for (int f = 0; f < 6; f++) {
            int a = f >> 1, b = (a + 1) % 3, c = (a + 2) % 3;
            for (int i = 0; i < CASES; i++) {
                souffler();
                for (int j = 0; j < CASES; j++) {
                    double u0 = -1 + i * pas, w0 = -1 + j * pas;
                    bouchons[(f * CASES + i) * CASES + j] = (float) (cone(a, (f & 1) == 0 ? 1 : -1, b, c, u0, u0 + pas, w0, w0 + pas) + 1e-3);
                }
            }
        }
        return true;
    }

    /** Distance du mur qui bouche ce cône : u entre u0 et u1 sur l'axe b, w entre w0 et w1 sur l'axe c, pour 1 le long de l'axe a (sens s). */
    private double cone(int a, int s, int b, int c, double u0, double u1, double w0, double w1) {
        final double e = MARGE;
        double oa = axe(a), ob = axe(b), oc = axe(c), um = (u0 + u1) / 2, wm = (w0 + w1) / 2, mieux = Double.POSITIVE_INFINITY;
        int k0 = bas(oa);
        for (int k = 1; k < PORTEE; k++) {                               // murs en face
            int q = k0 + s * k;
            double t = (q + 0.5 - oa) * s, ta = t - e, tb = t + e;
            if (ta <= 0.01) continue;
            if (!bloc(a, q, b, bas(ob + um * t), bas(oc + wm * t))) {
                if ((u1 - u0) * tb + 2 * e > LARGEUR) break;
                continue;
            }
            double lo = Math.min(u0 * ta, u0 * tb) - e, hi = Math.max(u1 * ta, u1 * tb) + e, lo2 = Math.min(w0 * ta, w0 * tb) - e, hi2 = Math.max(w1 * ta, w1 * tb) + e;
            if (hi - lo > LARGEUR || hi2 - lo2 > LARGEUR) break;
            if (couche(a, q, b, ob + lo, ob + hi, oc + lo2, oc + hi2)) {
                mieux = tb;
                break;
            }
        }
        mieux = Math.min(mieux, cote(a, s, oa, b, ob, u0, u1, c, oc, w0, w1, mieux));
        return Math.min(mieux, cote(a, s, oa, c, oc, w0, w1, b, ob, u0, u1, mieux));
    }

    /** Murs sur les côtés : couches perpendiculaires à l'axe d, là où le cône y va franchement (m entre m0 et m1, du même signe). */
    private double cote(int a, int s, double oa, int d, double od, double m0, double m1, int h, double oh, double n0, double n1, double limite) {
        if (m0 * m1 <= 0) return Double.POSITIVE_INFINITY;
        final double e = MARGE;
        int sg = m0 > 0 ? 1 : -1, e0 = bas(od);
        double r0 = Math.min(Math.abs(m0), Math.abs(m1)), r1 = Math.max(Math.abs(m0), Math.abs(m1)), rm = (r0 + r1) / 2, nm = (n0 + n1) / 2;
        for (int k = 1; k < PORTEE; k++) {
            int q = e0 + sg * k;
            double t = (q + 0.5 - od) * sg;
            if (t - e <= 0.01) continue;
            double za = (t - e) / r1, zb = (t + e) / r0, zm = t / rm;     // distances le long de l'axe de la face
            if (zb >= limite || zb > PORTEE || zb - za + 2 * e > LARGEUR) break;
            if (!bloc(d, q, a, bas(oa + s * zm), bas(oh + nm * zm))) continue;
            double lo = Math.min(s * za, s * zb) - e, hi = Math.max(s * za, s * zb) + e, lo2 = Math.min(n0 * za, n0 * zb) - e, hi2 = Math.max(n1 * za, n1 * zb) + e;
            if (hi2 - lo2 > LARGEUR) break;
            if (couche(d, q, a, oa + lo, oa + hi, oh + lo2, oh + hi2)) return zb;
        }
        return Double.POSITIVE_INFINITY;
    }

    /** Cette boîte (coordonnées dans la zone) est-elle cachée, pour tout œil à moins de {@link #MARGE} de celui du calcul ? */
    private boolean cache(double x0, double y0, double z0, double x1, double y1, double z1) {
        double e = MARGE, lx = x0 - ox - e, ly = y0 - oy - e, lz = z0 - oz - e, hx = x1 - ox + e, hy = y1 - oy + e, hz = z1 - oz + e;
        if (lx <= 0 && ly <= 0 && lz <= 0 && hx >= 0 && hy >= 0 && hz >= 0) return false;
        for (int f = 0; f < 6; f++) {
            int a = f >> 1;
            boolean plus = (f & 1) == 0;
            double la = a == 0 ? lx : a == 1 ? ly : lz, ha = a == 0 ? hx : a == 1 ? hy : hz, lb = a == 0 ? ly : a == 1 ? lz : lx, hb = a == 0 ? hy : a == 1 ? hz : hx;
            double lc = a == 0 ? lz : a == 1 ? lx : ly, hc = a == 0 ? hz : a == 1 ? hx : hy;
            if (!face(f, plus ? la : -ha, plus ? ha : -la, lb, hb, lc, hc)) return false;
        }
        return true;
    }

    /** Ce morceau de la zone est-il caché, tout ce qui en dépasse compris ? Jamais s'il est près de l'œil. */
    public boolean morceauCache(int mx, int my, int mz) {
        double x = mx * 16, y = my * 16, z = mz * 16, dx = Math.max(Math.max(x - ox, ox - x - 16), 0), dy = Math.max(Math.max(y - oy, oy - y - 16), 0), dz = Math.max(Math.max(z - oz, oz - z - 16), 0);
        if (dx * dx + dy * dy + dz * dz < (PRES + 2 * MARGE) * (PRES + 2 * MARGE)) return false;
        return cache(x - DEBORD, y - DEBORD, z - DEBORD, x + 16 + DEBORD, y + 16 + DEBORD, z + 16 + DEBORD);
    }

    /** Tous les cônes de cette face qui touchent la boîte sont-ils bouchés avant elle ? z : le long de l'axe de la face. */
    private boolean face(int f, double z0, double z1, double lb, double hb, double lc, double hc) {
        if (z1 <= 0) return true;
        z0 = Math.max(z0, 1e-3);
        double pas = 2.0 / CASES;
        // cônes que la boîte peut toucher : ses bords vus du plus près et du plus loin
        int i0 = Math.max(0, bas((Math.min(lb / z0, lb / z1) + 1) / pas) - 1), i1 = Math.min(CASES - 1, bas((Math.max(hb / z0, hb / z1) + 1) / pas) + 1);
        int j0 = Math.max(0, bas((Math.min(lc / z0, lc / z1) + 1) / pas) - 1), j1 = Math.min(CASES - 1, bas((Math.max(hc / z0, hc / z1) + 1) / pas) + 1);
        for (int i = i0; i <= i1; i++) {
            double u0 = -1 + i * pas, u1 = u0 + pas, za = z0, zb = z1;
            if (u1 <= 0 && lb > 0 || u0 >= 0 && hb < 0) continue;
            if (u1 > 0) za = Math.max(za, lb / u1);
            if (u0 < 0) za = Math.max(za, hb / u0);
            if (u0 > 0) zb = Math.min(zb, hb / u0);
            if (u1 < 0) zb = Math.min(zb, lb / u1);
            if (za > zb) continue;
            for (int j = j0; j <= j1; j++) {
                double w0 = -1 + j * pas, w1 = w0 + pas, zc = za, zd = zb;
                if (w1 <= 0 && lc > 0 || w0 >= 0 && hc < 0) continue;
                if (w1 > 0) zc = Math.max(zc, lc / w1);
                if (w0 < 0) zc = Math.max(zc, hc / w0);
                if (w0 > 0) zd = Math.min(zd, hc / w0);
                if (w1 < 0) zd = Math.min(zd, lc / w1);
                if (zc > zd) continue;
                if (bouchons[(f * CASES + i) * CASES + j] > zc) return false;
            }
        }
        return true;
    }
}
