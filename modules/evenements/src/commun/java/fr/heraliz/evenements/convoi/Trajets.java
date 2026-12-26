package fr.heraliz.evenements.convoi;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import fr.heraliz.evenements.HeralizEvenements;
import net.minecraft.util.Mth;

import java.io.InputStream;
import java.io.InputStreamReader;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.List;

/**
 * Trajets du convoi militaire (26/12), calculés d'avance sur les vraies chaussées de l'île par
 * {@code modules/evenements/outils/convoi/trajets.py} ({@code heraliz_evenements/trajets.json}, dans le jar des deux côtés) :
 * file de droite, à l'écart des épaves, endroits où l'on peut s'arrêter (jamais sur une voie ferrée, un pont ou une porte de
 * ville), passages à niveau. Un point tous les quatre mètres, courbe lisse entre eux. Tout se calcule de la même façon chez le
 * joueur et sur le serveur : ils n'échangent que l'heure et la vitesse ({@link Allure}).
 */
public final class Trajets {
    private Trajets() {
    }

    /** Réseau de la carte pour lequel ces trajets sont faits (nom annoncé par le train) ; "" : fichier absent. */
    private static String reseau = "";
    private static List<Trajet> tous = List.of();
    private static boolean lu;

    public static synchronized List<Trajet> tous() {
        if (!lu) lire();
        return tous;
    }

    public static synchronized String reseau() {
        if (!lu) lire();
        return reseau;
    }

    private static void lire() {
        lu = true;
        try (InputStream in = Trajets.class.getResourceAsStream("/heraliz_evenements/trajets.json")) {
            if (in == null) throw new IllegalStateException("fichier absent du jar");
            JsonObject o = JsonParser.parseReader(new InputStreamReader(in, StandardCharsets.UTF_8)).getAsJsonObject();
            List<Trajet> l = new ArrayList<>();
            for (var e : o.getAsJsonArray("trajets")) l.add(new Trajet(l.size(), e.getAsJsonObject()));
            reseau = o.get("reseau").getAsString();
            tous = List.copyOf(l);
        } catch (Exception e) {
            HeralizEvenements.LOG.error("[evenements] trajets du convoi illisibles : aucun convoi", e);
        }
    }

    /** Place d'un véhicule : milieu entre ses essieux au ras de la route, cap et pente en radians, braquage des roues avant. */
    public static final class Place {
        public double x, y, z, cap, pente, braquage, s;

        /** Lacet de Minecraft (degrés) de l'avant du véhicule. */
        public float lacet() {
            return (float) Math.toDegrees(cap) - 90f;
        }

        /** Point du véhicule (x vers l'avant, y en haut, z à sa droite ; blocs) dans le monde : o = x, y, z. */
        public void versMonde(double lx, double ly, double lz, double[] o) {
            double cp = Math.cos(pente), sp = Math.sin(pente), cc = Math.cos(cap), sc = Math.sin(cap);
            double a = lx * cp - ly * sp, h = lx * sp + ly * cp;
            o[0] = x + a * cc - lz * sc;
            o[1] = y + h;
            o[2] = z + a * sc + lz * cc;
        }

        public void versLocal(double mx, double my, double mz, double[] o) {
            double cp = Math.cos(pente), sp = Math.sin(pente), cc = Math.cos(cap), sc = Math.sin(cap);
            double dx = mx - x, dy = my - y, dz = mz - z, a = dx * cc + dz * sc;
            o[0] = a * cp + dy * sp;
            o[1] = -a * sp + dy * cp;
            o[2] = -dx * sc + dz * cc;
        }

        public void copier(Place p) {
            x = p.x;
            y = p.y;
            z = p.z;
            cap = p.cap;
            pente = p.pente;
            braquage = p.braquage;
            s = p.s;
        }
    }

    public static final class Trajet {
        public final int rang;
        public final String nom;
        private final int n;
        private final float[] px, py, pz;
        private final double pas;
        public final double longueur;
        /** Où l'on peut s'arrêter : débuts et fins, deux par deux, en mètres du départ (premier véhicule). */
        private final int[] arrets;
        /** Passages à niveau, en mètres du départ. */
        public final int[] rails;
        /**
         * Allure : dans un virage serré le convoi ralentit. {@code temps[i]} : mètres « à pleine allure » parcourus au point i ;
         * le mouvement se compte dans cette longueur-là, puis revient en mètres ({@link #metres}).
         */
        private final double[] temps;

        Trajet(int rang, JsonObject o) {
            this.rang = rang;
            this.nom = o.get("nom").getAsString();
            JsonArray p = o.getAsJsonArray("p");
            n = p.size() / 3;
            px = new float[n];
            py = new float[n];
            pz = new float[n];
            int a = 0, b = 0, c = 0;
            for (int i = 0; i < n; i++) {
                a += p.get(3 * i).getAsInt();
                b += p.get(3 * i + 1).getAsInt();
                c += p.get(3 * i + 2).getAsInt();
                px[i] = a / 100f;
                py[i] = b / 100f;
                pz[i] = c / 100f;
            }
            double l = 0;
            for (int i = 1; i < n; i++) l += Math.hypot(px[i] - px[i - 1], pz[i] - pz[i - 1]);
            longueur = l;
            pas = l / (n - 1);
            arrets = entiers(o.getAsJsonArray("ok"));
            rails = entiers(o.getAsJsonArray("rail"));
            // virages : vitesse gardée sous une accélération de côté raisonnable, lissée sur 5 points
            double[] f = new double[n];
            for (int i = 0; i < n; i++) {
                int i0 = Math.max(0, i - 1), i1 = Math.min(n - 1, i + 1);
                double ax = px[i] - px[i0], az = pz[i] - pz[i0], bx = px[i1] - px[i], bz = pz[i1] - pz[i];
                double la = Math.sqrt(ax * ax + az * az), lb = Math.sqrt(bx * bx + bz * bz);
                double sin = la < 0.01 || lb < 0.01 ? 0 : Math.abs(ax * bz - az * bx) / (la * lb);
                double courbure = sin / Math.max(0.5, (la + lb) / 2);
                f[i] = Mth.clamp(Math.sqrt(2.6 / Math.max(courbure, 1e-4)) / 9.0, 0.42, 1.0);
            }
            temps = new double[n];
            double avant = 0;
            for (int i = 0; i < n; i++) {
                double m = 1;
                for (int k = -2; k <= 2; k++) m = Math.min(m, f[Mth.clamp(i + k, 0, n - 1)] + 0.12 * Math.abs(k));
                if (i > 0) temps[i] = temps[i - 1] + pas * 2 / (m + avant);
                avant = m;
            }
        }

        private static int[] entiers(JsonArray a) {
            int[] r = new int[a.size()];
            for (int i = 0; i < r.length; i++) r[i] = a.get(i).getAsInt();
            return r;
        }

        /** Mètres « à pleine allure » du début à l'abscisse s (mètres). */
        public double allure(double s) {
            double u = Mth.clamp(s / pas, 0, n - 1);
            int i = Math.min(n - 2, (int) u);
            double h = temps[i] + (temps[i + 1] - temps[i]) * (u - i);
            return s < 0 ? s : s > longueur ? temps[n - 1] + s - longueur : h;
        }

        /** L'inverse d'{@link #allure} : abscisse en mètres. */
        public double metres(double h) {
            if (h <= 0) return h;
            if (h >= temps[n - 1]) return longueur + h - temps[n - 1];
            int a = 0, b = n - 1;
            while (b - a > 1) {
                int m = (a + b) >>> 1;
                if (temps[m] <= h) a = m;
                else b = m;
            }
            return (a + (h - temps[a]) / (temps[b] - temps[a])) * pas;
        }

        /** Point de la courbe à l'abscisse s : o = x, y, z (prolongé tout droit au-delà des bouts). */
        public void point(double s, double[] o) {
            double u = s / pas;
            if (u < 0 || u > n - 1) {
                int a = u < 0 ? 0 : n - 1, b = u < 0 ? 1 : n - 2;
                double d = u < 0 ? -u : u - (n - 1);
                o[0] = px[a] + (px[a] - px[b]) * d;
                o[1] = py[a];
                o[2] = pz[a] + (pz[a] - pz[b]) * d;
                return;
            }
            int i = Math.min(n - 2, (int) u);
            double f = u - i, g = f * f, h = g * f;
            int a = Math.max(0, i - 1), d = Math.min(n - 1, i + 2);
            double ca = 0.5 * (-f + 2 * g - h), cb = 0.5 * (2 - 5 * g + 3 * h), cc = 0.5 * (f + 4 * g - 3 * h), cd = 0.5 * (h - g);
            o[0] = ca * px[a] + cb * px[i] + cc * px[i + 1] + cd * px[d];
            o[1] = ca * py[a] + cb * py[i] + cc * py[i + 1] + cd * py[d];
            o[2] = ca * pz[a] + cb * pz[i] + cc * pz[i + 1] + cd * pz[d];
        }

        /**
         * Place d'un véhicule dont le milieu est à l'abscisse s ; {@code empattement} : distance entre les essieux porteurs.
         * {@code t} : tableau de travail de trois nombres.
         */
        public void placer(double s, double empattement, Place p, double[] t) {
            point(s + empattement / 2, t);
            double ax = t[0], ay = t[1], az = t[2];
            point(s - empattement / 2, t);
            double bx = t[0], by = t[1], bz = t[2], dx = ax - bx, dz = az - bz;
            p.x = (ax + bx) / 2;
            p.y = (ay + by) / 2;
            p.z = (az + bz) / 2;
            p.cap = Math.atan2(dz, dx);
            p.pente = Math.atan2(ay - by, Math.sqrt(dx * dx + dz * dz));
            p.s = s;
            point(s + empattement / 2 + 1.2, t);
            double b = Math.atan2(t[2] - az, t[0] - ax) - p.cap;
            while (b > Math.PI) b -= 2 * Math.PI;
            while (b < -Math.PI) b += 2 * Math.PI;
            p.braquage = Mth.clamp(b, -0.6, 0.6);
        }

        /**
         * Premier endroit permis pour s'arrêter, à partir de l'abscisse s ; -1 : aucun avant la fin. Intervalle court (villes,
         * montagne) ou long (bas-côté de campagne).
         */
        public double arretApres(double s) {
            for (int i = 0; i + 1 < arrets.length; i += 2) {
                if (arrets[i + 1] < s) continue;
                return Math.max(s, arrets[i]);
            }
            return -1;
        }

        public boolean arretPermis(double s) {
            double a = arretApres(s);
            return a >= 0 && a - s < 0.5;
        }
    }
}
