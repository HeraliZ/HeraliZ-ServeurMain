package fr.heralisz.utils.routes;

import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import fr.heralisz.utils.HeraliszUtils;
import it.unimi.dsi.fastutil.ints.IntArrayList;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.CompletableFuture;
import net.minecraft.Util;

/**
 * Tracé des lignes, bordures et rives de la carte (assets/heralisz_utils/routes/ile.json, écrit par l'outil des routes de la
 * carte). Lu une seule fois, hors du fil du jeu, et rangé d'avance par carrés. Il ne vaut que pour la carte dont le monde
 * annonce le même réseau ferré : sur l'ancienne carte, rien n'est dessiné.
 */
final class RoutesFichier {
    static final byte BLANC = 0, JAUNE = 1, RIVE = 2, TROTTOIR = 3, CHAUSSEE = 4;

    /** Une bande : points du tracé (x, y de la chaussée, z), abscisse de chacun, réglages. */
    static final class Bande {
        final byte type;
        final float largeur, plein, creux;
        /** Demi-largeur de la route sous une ligne d'axe (0 : sans objet) ; ou bords de la route à vérifier : x, z, normale. */
        final float demi;
        final float[] temoins;
        final boolean blanche, fermee;
        final int matiere, n;
        final double longueur;
        /** Rive : surface de goudron à combler dans l'arrondi d'un carrefour. Chaussée : chant visible sur les côtés (campagne). */
        final boolean surface, jupe;
        private final float[] x, y, z;
        /** Chaussée seulement : hauteur du bord gauche et du bord droit par rapport à l'axe, et reste d'arrondi en travers (0 à 1). */
        private final float[] gauche, droite, rond;
        private final double[] s;

        Bande(JsonObject o) {
            type = (byte) "ljatc".indexOf(o.get("t").getAsString().charAt(0));
            largeur = o.get("l").getAsInt() / 100f;
            JsonArray d = o.has("d") ? o.getAsJsonArray("d") : null;
            plein = d == null ? 0 : d.get(0).getAsInt() / 100f;
            creux = d == null ? 0 : d.get(1).getAsInt() / 100f;
            blanche = o.has("r");
            matiere = o.has("m") ? o.get("m").getAsInt() : 0;
            demi = o.has("c") ? o.get("c").getAsInt() / 100f : 0;
            JsonArray v = o.has("v") ? o.getAsJsonArray("v") : null;
            temoins = v == null ? null : new float[v.size()];
            for (int i = 0; v != null && i < temoins.length; i++) temoins[i] = v.get(i).getAsInt() / 100f;
            surface = o.has("s");
            jupe = o.has("j");
            JsonArray p = o.getAsJsonArray("p");
            n = p.size() / 3;
            x = new float[n];
            y = new float[n];
            z = new float[n];
            s = new double[n];
            int a = 0, b = 0, c = 0;                                          // centimètres, chaque point par rapport au précédent
            for (int i = 0; i < n; i++) {
                a += p.get(3 * i).getAsInt();
                b += p.get(3 * i + 1).getAsInt();
                c += p.get(3 * i + 2).getAsInt();
                x[i] = a / 100f;
                y[i] = b / 100f;
                z[i] = c / 100f;
                if (i > 0) s[i] = s[i - 1] + Math.hypot(x[i] - x[i - 1], z[i] - z[i - 1]);
            }
            longueur = n == 0 ? 0 : s[n - 1];
            JsonArray q = o.has("q") ? o.getAsJsonArray("q") : null;
            gauche = q == null ? null : new float[n];
            droite = q == null ? null : new float[n];
            rond = q == null ? null : new float[n];
            for (int i = 0; q != null && i < n; i++) {
                gauche[i] = q.get(3 * i).getAsInt() / 100f;
                droite[i] = q.get(3 * i + 1).getAsInt() / 100f;
                rond[i] = q.get(3 * i + 2).getAsInt() / 100f;
            }
            fermee = n > 3 && Math.hypot(x[0] - x[n - 1], z[0] - z[n - 1]) < 0.05;
        }

        /** Point à l'abscisse v (mètres), prolongé tout droit au-delà des bouts (la normale y reste juste) : o = x, y, z, et pour une
         *  chaussée écart du bord gauche, écart du bord droit, reste d'arrondi. */
        void point(double v, double[] o) {
            if (fermee) v = v < 0 ? v + longueur : v > longueur ? v - longueur : v;
            int a = 0, b = n - 1;
            while (b - a > 1) {
                int m = (a + b) >>> 1;
                if (s[m] <= v) a = m;
                else b = m;
            }
            double f = (v - s[a]) / Math.max(1e-9, s[b] - s[a]);
            o[0] = x[a] + (x[b] - x[a]) * f;
            o[1] = y[a] + (y[b] - y[a]) * f;
            o[2] = z[a] + (z[b] - z[a]) * f;
            if (gauche == null) return;
            f = Math.max(0, Math.min(1, f));
            o[3] = gauche[a] + (gauche[b] - gauche[a]) * f;
            o[4] = droite[a] + (droite[b] - droite[a]) * f;
            o[5] = rond[a] + (rond[b] - rond[a]) * f;
        }
    }

    /** Ce qui tombe dans un carré : triplets (bande, premier mètre, dernier mètre exclu) et boîte englobante. */
    static final class Morceaux {
        int[] t = new int[24];
        int n;
        double x0 = 1e9, y0 = 1e9, z0 = 1e9, x1 = -1e9, y1 = -1e9, z1 = -1e9;

        void ajouter(int bande, int metre, double[] p) {
            if (n >= 3 && t[n - 3] == bande && t[n - 1] == metre) {
                t[n - 1] = metre + 1;
            } else {
                if (n + 3 > t.length) t = java.util.Arrays.copyOf(t, t.length * 2);
                t[n++] = bande;
                t[n++] = metre;
                t[n++] = metre + 1;
            }
            x0 = Math.min(x0, p[0]);
            y0 = Math.min(y0, p[1]);
            z0 = Math.min(z0, p[2]);
            x1 = Math.max(x1, p[0]);
            y1 = Math.max(y1, p[1]);
            z1 = Math.max(z1, p[2]);
        }
    }

    final String reseau;
    final Bande[] bandes;
    final Long2ObjectOpenHashMap<Morceaux> carres = new Long2ObjectOpenHashMap<>();

    static long cle(int cx, int cz) {
        return (long) cx << 32 | cz & 0xffffffffL;
    }

    private RoutesFichier(JsonObject o) {
        reseau = o.get("reseau").getAsString();
        JsonArray l = o.getAsJsonArray("bandes");
        bandes = new Bande[l.size()];
        double[] p = new double[6];
        for (int i = 0; i < bandes.length; i++) {
            Bande b = bandes[i] = new Bande(l.get(i).getAsJsonObject());
            if (b.n < 2) continue;
            for (int m = 0; m < b.longueur - 1e-3; m++) {
                b.point(Math.min(m + 0.5, b.longueur), p);
                long k = cle(Math.floorDiv((int) Math.floor(p[0]), RoutesRendu.CARRE), Math.floorDiv((int) Math.floor(p[2]), RoutesRendu.CARRE));
                carres.computeIfAbsent(k, q -> new Morceaux()).ajouter(i, m, p);
            }
        }
    }

    private static CompletableFuture<RoutesFichier> lecture;

    /** Le fichier du jar s'il correspond à ce réseau ferré, null sinon ou tant qu'il n'est pas lu. */
    static RoutesFichier pour(String reseau) {
        if (lecture == null) lecture = CompletableFuture.supplyAsync(RoutesFichier::lire, Util.backgroundExecutor());
        RoutesFichier f = lecture.isDone() && !lecture.isCompletedExceptionally() ? lecture.getNow(null) : null;
        return f != null && f.reseau.equals(reseau) ? f : null;
    }

    private static RoutesFichier lire() {
        try (InputStream in = RoutesFichier.class.getResourceAsStream("/assets/heralisz_utils/routes/ile.json")) {
            if (in == null) return null;
            try (Reader r = new InputStreamReader(in, StandardCharsets.UTF_8)) {
                RoutesFichier f = new RoutesFichier(JsonParser.parseReader(r).getAsJsonObject());
                HeraliszUtils.LOG.info("Lignes des routes : {} bandes, {} carrés", f.bandes.length, f.carres.size());
                return f;
            }
        } catch (Exception e) {
            HeraliszUtils.LOG.error("Lignes des routes illisibles : pas dessinées", e);
            return null;
        }
    }
}
