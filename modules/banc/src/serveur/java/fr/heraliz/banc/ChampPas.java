package fr.heraliz.banc;

import it.unimi.dsi.fastutil.longs.Long2IntOpenHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.Arrays;

/**
 * Le juge de {@link EssaiZombies} (26/12) : où un corps de zombie tient debout autour d'un point, et combien de pas il faut
 * pour rejoindre une place, avec les VRAIES formes des blocs (couches de sol, meubles, clôtures, escaliers). Rien à voir avec
 * la recherche de chemin de Minecraft : elle est jugée avec ça. Une montée d'un bloc au plus (un saut), une chute de trois au
 * plus. Calculé hors mesure, une fois par lieu ; les distances sont refaites quand le joueur bouge.
 */
final class ChampPas {
    /** Hors d'atteinte. */
    static final float LOIN = Float.MAX_VALUE;
    private static final double SAUT = 1.2, CHUTE = 3.05, DEMI = 0.3, HAUTEUR = 1.95;

    private final ServerLevel lv;
    private final BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
    /** Case (BlockPos.asLong) -> numéro. */
    private final Long2IntOpenHashMap numero = new Long2IntOpenHashMap();
    int n;
    int[] cx = new int[4096], cy = new int[4096], cz = new int[4096];
    double[] pieds = new double[4096];
    boolean[] eau = new boolean[4096];
    /** Pour chaque case b : les cases a d'où l'on peut passer en b ; {@code symetrique} : dans les deux sens. */
    private int[][] depuis;
    private float[][] prix;
    private boolean[][] symetrique;
    /** Pas jusqu'à la place visée, par case. */
    float[] pas = new float[0];

    ChampPas(ServerLevel lv, int x0, int z0, int rayon, int yBas, int yHaut) {
        this.lv = lv;
        numero.defaultReturnValue(-1);
        for (int x = x0 - rayon; x <= x0 + rayon; x++) {
            for (int z = z0 - rayon; z <= z0 + rayon; z++) {
                if (lv.getChunkSource().getChunkNow(x >> 4, z >> 4) == null) continue;
                for (int y = yBas; y <= yHaut; y++) debout(x, y, z);
            }
        }
        lier();
    }

    /** Dessus de la forme au milieu de la case (−1 : rien là). */
    private double dessus(BlockState s, BlockPos p) {
        VoxelShape f = s.getCollisionShape(lv, p, CollisionContext.empty());
        if (f.isEmpty()) return -1;
        double h = f.max(Direction.Axis.Y, 0.5, 0.5);
        return h == Double.NEGATIVE_INFINITY ? -1 : h;
    }

    private void debout(int x, int y, int z) {
        BlockState s = lv.getBlockState(m.set(x, y, z));
        double h = dessus(s, m);
        boolean mouille = !s.getFluidState().isEmpty();
        double fy;
        if (h >= 1.0) return;
        if (h > 0) {
            fy = y + h;
        } else {
            BlockState b = lv.getBlockState(m.set(x, y - 1, z));
            double hb = dessus(b, m);
            if (hb >= 1.0 && hb < 1.05) fy = y;
            else if (hb >= 1.05) fy = y - 1 + hb;                                      // clôture : 1,5 bloc
            else if (mouille && lv.getBlockState(m.set(x, y + 1, z)).getFluidState().isEmpty()) fy = y + 0.4;   // il nage
            else return;
        }
        if (fy >= y + 1 || !libre(x + 0.5, fy, z + 0.5, 0)) return;
        if (n == cx.length) {
            int t = n * 2;
            cx = Arrays.copyOf(cx, t);
            cy = Arrays.copyOf(cy, t);
            cz = Arrays.copyOf(cz, t);
            pieds = Arrays.copyOf(pieds, t);
            eau = Arrays.copyOf(eau, t);
        }
        cx[n] = x;
        cy[n] = y;
        cz[n] = z;
        pieds[n] = fy;
        eau[n] = mouille;
        numero.put(BlockPos.asLong(x, y, z), n++);
    }

    /** Un corps de zombie tient-il ici, {@code plus} blocs plus haut compris ? */
    private boolean libre(double x, double y, double z, double plus) {
        AABB b = new AABB(x - DEMI, y + 0.002, z - DEMI, x + DEMI, y + HAUTEUR + plus, z + DEMI);
        return !lv.getBlockCollisions(null, b).iterator().hasNext();
    }

    private void lier() {
        depuis = new int[n][];
        prix = new float[n][];
        symetrique = new boolean[n][];
        int[] da = new int[32];
        float[] dp = new float[32];
        boolean[] ds = new boolean[32];
        for (int b = 0; b < n; b++) {
            int k = 0;
            for (int dx = -1; dx <= 1; dx++) {
                for (int dz = -1; dz <= 1; dz++) {
                    if (dx == 0 && dz == 0) continue;
                    for (int dy = -2; dy <= 4 && k < 32; dy++) {
                        int a = numero.get(BlockPos.asLong(cx[b] + dx, cy[b] + dy, cz[b] + dz));
                        if (a < 0) continue;
                        double monte = pieds[b] - pieds[a];
                        if (monte > SAUT || -monte > CHUTE) continue;
                        // la place pour sauter au-dessus du départ, ou pour tomber au-dessus de l'arrivée
                        if (monte > 0.6 && !libre(cx[a] + 0.5, pieds[a], cz[a] + 0.5, monte)) continue;
                        if (monte < -0.6 && !libre(cx[b] + 0.5, pieds[b], cz[b] + 0.5, -monte)) continue;
                        if (dx != 0 && dz != 0 && !(coin(cx[b] + dx, cz[b], a, b) && coin(cx[b], cz[b] + dz, a, b))) continue;
                        da[k] = a;
                        dp[k] = (dx != 0 && dz != 0 ? 1.4142f : 1f) + (Math.abs(monte) > 0.6 ? 0.5f : 0f) + (eau[b] ? 1f : 0f);
                        ds[k++] = Math.abs(monte) <= 1.1;
                    }
                }
            }
            depuis[b] = Arrays.copyOf(da, k);
            prix[b] = Arrays.copyOf(dp, k);
            symetrique[b] = Arrays.copyOf(ds, k);
        }
    }

    /** En biais : la case du coin laisse passer (on y tient, à une marche près d'un des deux bouts). */
    private boolean coin(int x, int z, int a, int b) {
        for (int y = Math.min(cy[a], cy[b]) - 1; y <= Math.max(cy[a], cy[b]) + 1; y++) {
            int c = numero.get(BlockPos.asLong(x, y, z));
            if (c >= 0 && Math.min(Math.abs(pieds[c] - pieds[a]), Math.abs(pieds[c] - pieds[b])) <= 0.6) return true;
        }
        return false;
    }

    /** Case où l'on tient la plus proche de ce point (à {@code max} blocs au plus), −1 sinon. */
    int proche(double x, double y, double z, double max) {
        int best = -1;
        double d = max * max;
        for (int i = 0; i < n; i++) {
            double dx = cx[i] + 0.5 - x, dy = (pieds[i] - y) * 1.5, dz = cz[i] + 0.5 - z, q = dx * dx + dy * dy + dz * dz;
            if (q < d) {
                d = q;
                best = i;
            }
        }
        return best;
    }

    /** Case de ce corps : la sienne, ou la voisine d'où il est le plus près d'arriver. −1 : nulle part. */
    int de(double x, double y, double z) {
        int bx = Mth.floor(x), bz = Mth.floor(z), by = Mth.floor(y + 0.05), best = -1;
        for (int dy = 0; dy <= 2; dy++) {
            int c = numero.get(BlockPos.asLong(bx, by - dy, bz));
            if (c >= 0) return c;
        }
        float d = LOIN;
        for (int dx = -1; dx <= 1; dx++) {
            for (int dz = -1; dz <= 1; dz++) {
                for (int dy = -1; dy <= 1; dy++) {
                    int c = numero.get(BlockPos.asLong(bx + dx, by + dy, bz + dz));
                    if (c >= 0 && pas.length > c && pas[c] < d) {
                        d = pas[c];
                        best = c;
                    }
                }
            }
        }
        return best;
    }

    /** Pas de toutes les cases jusqu'à {@code but}. */
    void viser(int but) {
        pas = distances(but, false);
    }

    /** {@code aller} : seulement les pas qui se font dans les deux sens (trajet d'un joueur qui court). */
    float[] distances(int but, boolean aller) {
        float[] d = new float[n];
        Arrays.fill(d, LOIN);
        if (but < 0) return d;
        // tas binaire de paires (distance, case) rangées dans un long : la distance en vingtièmes de bloc, puis la case
        java.util.PriorityQueue<Long> tas = new java.util.PriorityQueue<>();
        d[but] = 0;
        tas.add((long) but);
        while (!tas.isEmpty()) {
            long t = tas.poll();
            int b = (int) (t & 0xFFFFFFFFL);
            if ((t >>> 32) > (long) (d[b] * 20) + 1) continue;
            for (int k = 0; k < depuis[b].length; k++) {
                if (aller && !symetrique[b][k]) continue;
                int a = depuis[b][k];
                float q = d[b] + prix[b][k];
                if (q < d[a] - 1.0E-3f) {
                    d[a] = q;
                    tas.add(((long) (q * 20) << 32) | a);
                }
            }
        }
        return d;
    }

    /** Un trajet de {@code de} vers le but de {@code d} (pas dans les deux sens), cases à la suite. */
    int[] trajet(int de, float[] d) {
        int[] t = new int[512];
        int k = 0, c = de;
        while (c >= 0 && k < t.length) {
            t[k++] = c;
            if (d[c] == 0) break;
            int s = -1;
            float best = d[c];
            // un pas a -> b est rangé chez b ; dans les deux sens, b est donc aussi parmi les voisins de a
            for (int i = 0; i < depuis[c].length; i++) {
                int v = depuis[c][i];
                if (symetrique[c][i] && d[v] < best) {
                    best = d[v];
                    s = v;
                }
            }
            c = s;
        }
        return Arrays.copyOf(t, k);
    }
}
