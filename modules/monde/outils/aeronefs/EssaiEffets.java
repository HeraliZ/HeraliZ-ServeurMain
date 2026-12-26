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
                frappe(quoi, n, t, terre);
                long q = System.nanoTime();
                n.tick(d);
                ns += System.nanoTime() - q;
                max = Math.max(max, n.nombre());
                for (int i = 8; i < a.length; i++) {
                    if (Integer.parseInt(a[i]) != t) continue;
                    java.util.ArrayList<float[]> v = new java.util.ArrayList<>();
                    q = System.nanoTime();
                    n.dessiner(cx, cy, cz, ax, ay, az, lx, 0f, lz, hx, hy, hz, 0.5f, (x, y, z, r, g, b, al, u, w, bl, ci, ch, us, pe, co, si) -> v.add(new float[]{x, y, z, r, g, b, al, u, w, ch, us, pe, co, si}));
                    nsd += System.nanoTime() - q;
                    images++;
                    o.writeInt(t);
                    o.writeInt(v.size());
                    for (float[] f : v) for (float c : f) o.writeFloat(c);
                    v.clear();
                    n.plaques((x, y, z, r, g, w, al, u, uu, bl, ci, ch, us, pe, co, si) -> v.add(new float[]{x, y, z, r, g, w, al, u, uu, ch, us, pe, co, si}));
                    o.writeInt(v.size());
                    for (float[] f : v) for (float c : f) o.writeFloat(c);
                }
            }
        }
        // temps d'une image, une fois le programme chaud
        long[] c = new long[600];
        for (int i = 0; i < c.length; i++) {
            long q = System.nanoTime();
            n.dessiner(cx, cy, cz, ax, ay, az, lx, 0f, lz, hx, hy, hz, 0.5f, (x, y, z, r, g, b, al, u, w, bl, ci, ch, us, pe, co, si) -> { });
            c[i] = System.nanoTime() - q;
        }
        java.util.Arrays.sort(c, 300, 600);
        System.out.printf("tri et sommets : %.0f us par image%n", c[450] / 1000.0);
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

    /** Frappes entières : tapis de bombes, grappe, napalm puis sa nappe, mitraillage, écran de fumée, gaz (comme ImpactFx et Nuages). */
    static void frappe(String quoi, Nuee n, int t, int terre) {
        switch (quoi) {
            case "tapis" -> { if (t % 3 == 0 && t < 24) Recettes.explosion(n, t / 3 * 5.5 - 19, 0, n.g() * 2, 1f, 1f, terre, true); }
            case "grappe" -> {
                if (t == 0) Recettes.ouverture(n, 0, 16, 0, 1f);
                if (t >= 14 && t < 34) Recettes.explosion(n, n.g() * 7, 0, n.g() * 7, 0.5f, 1f, terre, true);
            }
            case "nappe" -> {
                if (t % 4 == 0 && t < 16) Recettes.napalm(n, t / 4 * 7 - 10, 0, 0, 1f, true);
                for (int c = 0; c < 4; c++) {
                    if (t < c * 4 + 6) continue;
                    double x = c * 7 - 10;
                    for (int i = 0; i < 2 + (t & 1); i++) {
                        double a = n.r() * Math.PI * 2, d = 5.7 * Math.sqrt(n.r());
                        Recettes.flamme(n, x + Math.cos(a) * d, -0.05, Math.sin(a) * d, (1.3f + 1.4f * n.r()) * (1.3f - 0.6f * (float) (d / 6)), true);
                    }
                    if (n.r() < 0.30f) Recettes.fumeeDeFeu(n, x + n.g() * 2, 1.0, n.g() * 2, 1.15f, 0.9f, 50 + (int) (n.r() * 30));
                }
            }
            case "mitraille" -> { if (t < 26) for (int i = 0; i < 3; i++) Recettes.obus(n, t * 1.15 - 14 + n.r(), 0, n.g() * 1.1, 1f, terre, true); }
            case "ecran", "gaz" -> {
                boolean gaz = quoi.equals("gaz");
                for (int c = 0; c < 3; c++) {
                    double x = c * 9 - 9;
                    if (t == c * 5) Recettes.conteneur(n, x, 0, 0, 1f, terre);
                    if (t < c * 5) continue;
                    float r = gaz ? 7.5f * (0.45f + 0.55f * Math.min(1f, t / 120f)) : 5.9f, k = Math.min(1f, (t - c * 5) / (gaz ? 60f : 10f));
                    if (n.r() < (gaz ? 0.36f : 0.42f)) {
                        double a = n.r() * Math.PI * 2, d = r * Math.sqrt(n.r());
                        int gris = 0xC4 + (int) (n.r() * 0x24);
                        bouffee(n, x + Math.cos(a) * d, gaz ? 0.3 + n.r() * 1.2 : 0.6 + n.r() * 3.6, Math.sin(a) * d, gaz ? melange(0xA9B83E, 0x5C6140, 0.62f + n.r() * 0.38f) : gris << 16 | gris << 8 | gris + 6,
                                gaz ? 3.6f + n.r() * 3f : 4.2f + n.r() * 2.6f, gaz ? 150 + (int) (n.r() * 70) : 200 + (int) (n.r() * 80), gaz ? 0.003f : 0.01f, gaz ? 0.78f * k : 0.95f * k);
                    }
                    if (t % 3 == 0) bouffee(n, x, 0.3, 0, gaz ? 0x8E9364 : 0xF0F0F0, 1.4f, 45, 0.12f, 0.9f);
                }
            }
            default -> { }
        }
    }

    static int melange(int a, int b, float t) {
        int r = (int) ((a >> 16 & 255) + ((b >> 16 & 255) - (a >> 16 & 255)) * t), v = (int) ((a >> 8 & 255) + ((b >> 8 & 255) - (a >> 8 & 255)) * t);
        return r << 16 | v << 8 | (int) ((a & 255) + ((b & 255) - (a & 255)) * t);
    }

    /** La bouffée de NueeRendu. */
    static void bouffee(Nuee n, double x, double y, double z, int couleur, float taille, int vie, float monte, float opaque) {
        int i = n.naitre(Nuee.BOUFFEE, Nuee.I_BOUFFEE + (int) (n.r() * 8), Nuee.FUMEE, x, y, z, (n.r() - 0.5) * 0.03, 0, (n.r() - 0.5) * 0.03, vie, true);
        boolean ecran = taille > 2.5f;
        n.taille(i, taille * (ecran ? 0.80f : 1f), taille * (ecran ? 2.05f : 2.6f), 2.6f / vie).vol(i, 0.96f, -monte * 0.05f, 0.3f).couleur(i, couleur, opaque).fondu(i, Math.max(1f, vie * 0.08f), 0.5f).tourne(i, n.r() * 6.28f, n.g() * 0.006f);
        if (ecran) n.ecran(i);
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
            if (n.r() < 0.42f) Recettes.flamme(n, f[i][0] + n.g() * 0.35, f[i][1] - 0.35, f[i][2] + n.g() * 0.45, (1.3f + 0.9f * n.r()) * (float) f[i][3], true);
            if ((t + i) % 7 == 0) Recettes.fumeeDeFeu(n, f[i][0], f[i][1] + 0.7, f[i][2], 0.85f * (float) f[i][3], 0.95f, 40 + (int) (n.r() * 24));
        }
        for (int i = 0; i < (t % 5 == 0 ? 2 : 1); i++) {
            double a = n.r() * Math.PI * 2, d = 5.7 * Math.sqrt(n.r());
            Recettes.flamme(n, Math.cos(a) * d, -0.05, Math.sin(a) * d, (1.3f + 1.4f * n.r()) * (1.3f - 0.6f * (float) (d / 6)), true);
        }
        if (n.r() < 0.18f) Recettes.fumeeDeFeu(n, n.g() * 2, 1.0, n.g() * 2, 1.15f, 0.9f, 50 + (int) (n.r() * 30));
        if (t % 6 == 0) Recettes.fumeeDeFeu(n, n.g() * 0.35, 1.1, n.g() * 0.35, 2.8f, 0.35f, 170);
    }

    static void feu(Nuee n, int t) {
        for (int i = 0; i < 2; i++) Recettes.flamme(n, n.g() * 1.2, 0.2, n.g() * 1.2, 1.2f + n.r() * 1.4f, true);
        if (t % 2 == 0) Recettes.fumeeDeFeu(n, n.g() * 0.6, 1.8, n.g() * 0.6, 2.2f, 0.9f, 150);
    }
}
