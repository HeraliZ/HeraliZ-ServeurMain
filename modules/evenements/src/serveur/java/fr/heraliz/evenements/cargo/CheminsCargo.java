package fr.heraliz.evenements.cargo;

import fr.heraliz.evenements.soldats.Chemins;
import it.unimi.dsi.fastutil.longs.Long2IntOpenHashMap;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Collections;
import java.util.List;
import java.util.PriorityQueue;

/**
 * Les chemins des gardes à bord : tous les endroits où un homme se tient debout (un par case et par étage), reliés quand on y passe tout droit. Calculé une fois à partir de la grille du
 * navire, en partant du pont, en arrière-plan, puis gardé : le navire est toujours le même.
 */
final class CheminsCargo implements Chemins {
    /** Un point par partie du navire : certaines ne se rejoignent que par une échelle, et les soldats n'y grimpent pas. */
    private static final double[][] DEPARTS = {{-22.5, 6, 7.5}, {38.5, 9, 2.5}, {-49.5, 6, 2.5}, {-39.5, 6, 0}, {-39.5, 9.5, 0}, {-39.5, 13, 0}, {-29.5, 16.5, 0}, {-22.5, -5, 1.5},
            {30.5, -5, .5}, {1.5, -5, .5}, {-49.5, 1, 2}};
    private static volatile CheminsCargo unique;
    private final SupportCargo s;
    private final double[] x, y, z;
    private final int[][] voisins;
    private final Long2IntOpenHashMap parCase;

    /** Prépare le graphe (quelques dizaines de ms, hors du fil du serveur). */
    static void preparer(Coque c) {
        if (unique != null) return;
        Thread t = new Thread(() -> unique = new CheminsCargo(new SupportCargo(new CargoAncre(0, 0, 0), c)), "HeraliZ cargo chemins");
        t.setDaemon(true);
        t.setPriority(Thread.MIN_PRIORITY);
        t.start();
    }

    /** Les chemins, ou null tant qu'ils ne sont pas prêts. */
    static CheminsCargo get() {
        return unique;
    }

    private static long cle(int i, int j, int k) {
        return (long) (i + 512) << 40 | (long) (j + 512) << 20 | k + 512;
    }

    private CheminsCargo(SupportCargo s) {
        this.s = s;
        List<double[]> noeuds = new ArrayList<>();
        List<List<Integer>> v = new ArrayList<>();
        Long2IntOpenHashMap m = new Long2IntOpenHashMap();
        m.defaultReturnValue(-1);
        ArrayDeque<Integer> file = new ArrayDeque<>();
        for (double[] d : DEPARTS) {
            double h = s.sol(d[0], d[1], d[2]);
            if (Double.isNaN(h)) continue;
            long k = cle((int) Math.floor(d[0]), (int) Math.floor(h * 2 + 1e-6), (int) Math.floor(d[2]));
            if (m.containsKey(k)) continue;
            m.put(k, noeuds.size());
            file.add(noeuds.size());
            noeuds.add(new double[]{d[0], h, d[2]});
            v.add(new ArrayList<>());
        }
        while (!file.isEmpty() && noeuds.size() < 12_000) {
            int a = file.poll();
            double[] p = noeuds.get(a);
            for (int dx = -1; dx <= 1; dx++) {
                for (int dz = -1; dz <= 1; dz++) {
                    if (dx == 0 && dz == 0) continue;
                    double qx = p[0] + dx, qz = p[2] + dz, h = arriver(p, qx, qz);
                    if (Double.isNaN(h)) continue;
                    long k = cle((int) Math.floor(qx), (int) Math.floor(h * 2 + 1e-6), (int) Math.floor(qz));
                    int b = m.get(k);
                    if (b < 0) {
                        b = noeuds.size();
                        m.put(k, b);
                        noeuds.add(new double[]{qx, h, qz});
                        v.add(new ArrayList<>());
                        file.add(b);
                    }
                    v.get(a).add(b);
                }
            }
        }
        int n = noeuds.size();
        x = new double[n];
        y = new double[n];
        z = new double[n];
        voisins = new int[n][];
        for (int i = 0; i < n; i++) {
            x[i] = noeuds.get(i)[0];
            y[i] = noeuds.get(i)[1];
            z[i] = noeuds.get(i)[2];
            voisins[i] = v.get(i).stream().mapToInt(Integer::intValue).toArray();
        }
        parCase = m;
    }

    /** Hauteur du sol en marchant tout droit de p à (qx, qz), NaN si on n'y arrive pas. */
    private double arriver(double[] p, double qx, double qz) {
        double yy = p[1];
        for (int i = 1; i <= 4; i++) {
            double h = s.sol(p[0] + (qx - p[0]) * i / 4, yy, p[2] + (qz - p[2]) * i / 4);
            if (Double.isNaN(h) || Math.abs(h - yy) > .62) return Double.NaN;
            yy = h;
        }
        return s.passe(p[0], p[1], p[2], qx, yy, qz) ? yy : Double.NaN;
    }

    int taille() {
        return x.length;
    }

    private int proche(Vec3 p) {
        int m = -1;
        double d = 9;
        int i0 = (int) Math.floor(p.x), j0 = (int) Math.floor(p.y * 2), k0 = (int) Math.floor(p.z);
        for (int j = j0 - 3; j <= j0 + 3; j++) {
            for (int i = i0 - 1; i <= i0 + 1; i++) {
                for (int k = k0 - 1; k <= k0 + 1; k++) {
                    int n = parCase.get(cle(i, j, k));
                    if (n < 0) continue;
                    double e = (x[n] - p.x) * (x[n] - p.x) + (y[n] - p.y) * (y[n] - p.y) * 2 + (z[n] - p.z) * (z[n] - p.z);
                    if (e < d) {
                        d = e;
                        m = n;
                    }
                }
            }
        }
        return m;
    }

    @Override
    public List<Vec3> trajet(Vec3 de, Vec3 vers) {
        int a = proche(de), b = proche(vers);
        if (a < 0 || b < 0) return List.of();
        int n = x.length;
        double[] g = new double[n];
        int[] avant = new int[n];
        Arrays.fill(g, Double.MAX_VALUE);
        Arrays.fill(avant, -1);
        record Pas(double cout, int noeud) {
        }
        PriorityQueue<Pas> q = new PriorityQueue<>((u, w) -> Double.compare(u.cout, w.cout));
        g[a] = 0;
        q.add(new Pas(0, a));
        while (!q.isEmpty()) {
            Pas p = q.poll();
            if (p.noeud == b) break;
            for (int w : voisins[p.noeud]) {
                double c = g[p.noeud] + Math.hypot(x[w] - x[p.noeud], z[w] - z[p.noeud]) + Math.abs(y[w] - y[p.noeud]) * .5;
                if (c < g[w] - 1e-9) {
                    g[w] = c;
                    avant[w] = p.noeud;
                    q.add(new Pas(c + Math.hypot(x[w] - x[b], z[w] - z[b]) + Math.abs(y[w] - y[b]), w));
                }
            }
        }
        if (a != b && avant[b] < 0) return List.of();
        List<Vec3> l = new ArrayList<>();
        for (int i = b; i >= 0; i = avant[i]) l.add(new Vec3(x[i], y[i], z[i]));
        Collections.reverse(l);
        // points inutiles retirés : on ne garde que les tournants
        List<Vec3> r = new ArrayList<>();
        Vec3 ici = l.get(0);
        for (int i = 1; i < l.size(); i++) {
            Vec3 p = l.get(i);
            if (i + 1 < l.size() && s.passe(ici.x, ici.y, ici.z, l.get(i + 1).x, l.get(i + 1).y, l.get(i + 1).z)) continue;
            r.add(p);
            ici = p;
        }
        if (r.isEmpty() || r.get(r.size() - 1).distanceToSqr(vers) > .04) r.add(vers);
        return r;
    }
}
