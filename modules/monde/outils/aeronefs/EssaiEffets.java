import fr.heraliz.airstrike.client.fx.Nuee;
import fr.heraliz.airstrike.client.fx.Recettes;

import java.io.BufferedOutputStream;
import java.io.DataOutputStream;
import java.io.FileOutputStream;

/**
 * Aperçu des effets hors du jeu : fait vivre la vraie {@link Nuee} du mod avec les vraies recettes et écrit les sommets de quelques images, que
 * effets_apercu.py peint ensuite.   java EssaiEffets <recette> <sortie> <caméra x y z> <cible x y z> <tick>...
 */
public class EssaiEffets {
    public static void main(String[] a) throws Exception {
        String quoi = a[0];
        double cx = Double.parseDouble(a[2]), cy = Double.parseDouble(a[3]), cz = Double.parseDouble(a[4]);
        double dx = Double.parseDouble(a[5]) - cx, dy = Double.parseDouble(a[6]) - cy, dz = Double.parseDouble(a[7]) - cz, l = Math.sqrt(dx * dx + dy * dy + dz * dz);
        float ax = (float) (dx / l), ay = (float) (dy / l), az = (float) (dz / l);
        float h = (float) Math.sqrt(ax * ax + az * az), lx = az / h, lz = -ax / h;            // gauche
        float hx = ay * lz, hy = az * lx - ax * lz, hz = -ay * lx;                             // haut = regard x gauche
        Nuee n = new Nuee();
        Nuee.Decor d = new Nuee.Decor() {
            public float sol(double x, double y, double z) { return 0f; }
            public int lumiere(double x, double y, double z) { return 15; }
        };
        int terre = 0x7A6246;
        long t0 = 0;
        int fin = 0, max = 0;
        for (int i = 8; i < a.length; i++) fin = Math.max(fin, Integer.parseInt(a[i]));
        long ns = 0, nsd = 0;
        int k = 8, images = 0;
        try (DataOutputStream o = new DataOutputStream(new BufferedOutputStream(new FileOutputStream(a[1]), 1 << 20))) {
            for (int t = 0; t <= fin; t++) {
                if (t == 0) depart(quoi, n, terre);
                if (quoi.equals("feu")) feu(n, t);
                if (quoi.equals("fin")) fin(n, t, terre);
                long q = System.nanoTime();
                n.tick(d);
                ns += System.nanoTime() - q;
                max = Math.max(max, n.nombre());
                for (int i = 8; i < a.length; i++) {
                    if (Integer.parseInt(a[i]) != t) continue;
                    java.util.ArrayList<float[]> v = new java.util.ArrayList<>();
                    q = System.nanoTime();
                    n.dessiner(cx, cy, cz, ax, ay, az, lx, 0f, lz, hx, hy, hz, 0.5f, (x, y, z, r, g, b, al, u, w, bl, ci, ch, us, pe) -> v.add(new float[]{x, y, z, r, g, b, al, u, w, ch, us, pe}));
                    nsd += System.nanoTime() - q;
                    images++;
                    o.writeInt(t);
                    o.writeInt(v.size());
                    for (float[] f : v) for (float c : f) o.writeFloat(c);
                }
            }
        }
        System.out.printf("%s : %d particules au plus, %.0f us par tick, %.0f us par image%n", quoi, max, ns / 1000.0 / (fin + 1), nsd / 1000.0 / Math.max(1, images));
    }

    static void depart(String quoi, Nuee n, int terre) {
        switch (quoi) {
            case "ecrasement" -> Recettes.ecrasement(n, 0, 0, 0, 0, -1, 1f, terre, true);
            case "bombe" -> Recettes.explosion(n, 0, 0, 0, 1f, 1f, terre, true);
            case "guidee" -> Recettes.explosion(n, 0, 0, 0, 2.1f, 1f, terre, true);
            case "petite" -> Recettes.explosion(n, 0, 0, 0, 0.5f, 1f, terre, true);
            case "napalm" -> Recettes.napalm(n, 0, 0, 0, 1f, true);
            case "obus" -> { for (int i = 0; i < 9; i++) Recettes.obus(n, i * 2 - 8, 0, n.g(), 1f, terre, true); }
            default -> { }
        }
    }

    /** Neuf ticks de glissade, l'explosion, puis le feu de l'épave (comme HelicoEffets et Nuages). */
    static void fin(Nuee n, int t, int terre) {
        if (t < 9) {
            double w = t / 9.0, f = 2 * w - w * w;
            Recettes.labour(n, 0, 0, 4 * (1 - f) - 3.4, 0, -1, 1f, terre);
            if (t == 0) Recettes.caisse(n, 0, 0, 4, 1f, terre);
            return;
        }
        if (t == 9) Recettes.ecrasement(n, 0, 0, 0, 0, -1, 1f, terre, true);
        double[][] f = {{-0.8, 2.6, 0.9, 1.1}, {0.9, 2.5, 0.9, 1.35}, {0.15, 1.7, 4.3, 1.0}, {3.3, 0.8, 6.4, 0.6}};
        for (int i = 0; i < 4; i++) {
            if (n.r() < 0.85f) Recettes.flamme(n, f[i][0] + n.g() * 0.35, f[i][1] - 0.35, f[i][2] + n.g() * 0.45, (1.3f + 0.9f * n.r()) * (float) f[i][3], true);
            if ((t + i * 3) % 7 == 0) Recettes.fumeeDeFeu(n, f[i][0], f[i][1] + 0.9, f[i][2], 1.5f * (float) f[i][3], 0.9f, 130);
        }
        for (int i = 0; i < 2 + (t & 1); i++) {
            double a = n.r() * Math.PI * 2, d = 5.7 * Math.sqrt(n.r());
            Recettes.flamme(n, Math.cos(a) * d, -0.05, Math.sin(a) * d, (1.3f + 1.4f * n.r()) * (1.3f - 0.6f * (float) (d / 6)), true);
        }
        if (n.r() < 0.32f) Recettes.fumeeDeFeu(n, n.g() * 2, 1.2, n.g() * 2, 1.9f, 0.85f, 120);
        if (t % 2 == 0) Recettes.fumeeDeFeu(n, n.g() * 0.5, 1.6, n.g() * 0.5, 2.3f, 0.35f, 190);
    }

    static void feu(Nuee n, int t) {
        for (int i = 0; i < 2; i++) Recettes.flamme(n, n.g() * 1.2, 0.2, n.g() * 1.2, 1.2f + n.r() * 1.4f, true);
        if (t % 2 == 0) Recettes.fumeeDeFeu(n, n.g() * 0.6, 1.8, n.g() * 0.6, 2.2f, 0.9f, 150);
    }
}
