package fr.heraliz.crac.build.logic;

import it.unimi.dsi.fastutil.longs.Long2IntOpenHashMap;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.PriorityQueue;
import fr.heraliz.crac.build.model.Piece;
import fr.heraliz.crac.build.model.PieceKey;

/**
 * Rust-like structural stability. Foundations are 100. A piece keeps part of the best of its supporters (HeraliZ, 23/12 :
 * elle se multiplie, comme dans Rust ; avant, chaque lien en retirait un nombre fixe): {@link Supports.Link#VERTICAL} keeps
 * {@code verticalKeep} %, {@link Supports.Link#CANTILEVER} {@code cantileverKeep} %, a piece standing directly on a surface
 * all of it. Below {@code minToPlace} (or with no path to a foundation) it is worth 0 and collapses.
 * <p>Le calcul se fait en centièmes de pour cent ({@link Piece#solidite}, 0 à 10 000) pour ne rien perdre en arrondis ;
 * {@link Piece#stability} est ce que le joueur lit.
 */
public final class Stability {
    public static final int MAX = 100;
    /** {@link #MAX} en centièmes de pour cent. */
    public static final int PLEINE = 100 * MAX;

    public record Params(int verticalKeep, int cantileverKeep, int minToPlace) {
        public Params {
            // jamais 100 : un lien qui garde tout ferait tenir deux planchers en l'air l'un par l'autre
            verticalKeep = Math.max(1, Math.min(99, verticalKeep));
            cantileverKeep = Math.max(1, Math.min(99, cantileverKeep));
        }

        public static final Params DEFAULT = new Params(86, 35, 5);

        /** Ce que garde (centièmes de pour cent) une pièce tenue par ce lien à une pièce qui vaut {@code solidite}. */
        public int apres(int solidite, Supports.Link link) {
            return switch (link) {
                case DIRECT -> solidite;
                case VERTICAL -> solidite * this.verticalKeep / 100;
                case CANTILEVER -> solidite * this.cantileverKeep / 100;
            };
        }

        /** Assez pour être posée et pour tenir. */
        public boolean tient(int solidite) {
            return solidite >= this.minToPlace * 100;
        }
    }

    private Stability() {
    }

    /** Ce que le joueur lit : le pour cent le plus proche, 1 au moins tant qu'il reste quelque chose. */
    public static int affichee(int solidite) {
        return solidite <= 0 ? 0 : Math.max(1, (solidite + 50) / 100);
    }

    /** Value (hundredths of a percent) a new piece would get, using the stored stability of existing pieces. */
    public static int estimate(StructureView view, PieceKey key, Params params) {
        if (Supports.isGrounded(key)) {
            return PLEINE;
        }
        int best = 0;
        for (Supports.Support s : Supports.of(view, key)) {
            best = Math.max(best, params.apres(s.piece().solidite, s.link()));
        }
        return best;
    }

    /**
     * Recompute stability of {@code pieces} (typically a whole building) and store it in {@link Piece#solidite} and
     * {@link Piece#stability}. Dijkstra from the foundations: a link never gives more than it takes, so cycles of floors
     * leaning on each other converge. A piece left under {@code minToPlace} is worth 0.
     */
    public static void recompute(StructureView view, Collection<Piece> pieces, Params params) {
        Long2ObjectOpenHashMap<List<long[]>> carried = new Long2ObjectOpenHashMap<>();
        Long2IntOpenHashMap value = new Long2IntOpenHashMap();
        PriorityQueue<long[]> queue = new PriorityQueue<>((a, b) -> Long.compare(b[1], a[1]));
        Supports.Link[] liens = Supports.Link.values();
        for (Piece p : pieces) {
            p.solidite = 0;
            p.stability = 0;
            if (Supports.isGrounded(p.key())) {
                value.put(p.id, PLEINE);
                queue.add(new long[]{p.id, PLEINE});
                continue;
            }
            for (Supports.Support s : Supports.of(view, p.key())) {
                carried.computeIfAbsent(s.piece().id, k -> new ArrayList<>()).add(new long[]{p.id, s.link().ordinal()});
            }
        }
        while (!queue.isEmpty()) {
            long[] top = queue.poll();
            long id = top[0];
            int v = (int) top[1];
            if (value.getOrDefault(id, -1) != v) continue;
            List<long[]> next = carried.get(id);
            if (next == null) continue;
            for (long[] e : next) {
                int nv = params.apres(v, liens[(int) e[1]]);
                if (nv > value.getOrDefault(e[0], 0)) {
                    value.put(e[0], nv);
                    queue.add(new long[]{e[0], nv});
                }
            }
        }
        for (Piece p : pieces) {
            int v = value.getOrDefault(p.id, 0);
            p.solidite = params.tient(v) ? v : 0;
            p.stability = affichee(p.solidite);
        }
    }

    /**
     * Recomputes {@code pieces} (a building after a removal) and returns those left without support: stability 0 and
     * not grounded. With {@code onlyCutOff}, a piece that had no support before the removal either stays up: entries the
     * store could not read may be what holds it.
     */
    public static List<Piece> recomputeFallen(StructureView view, Collection<Piece> pieces, Params params, boolean onlyCutOff) {
        Long2IntOpenHashMap before = new Long2IntOpenHashMap();
        if (onlyCutOff) {
            for (Piece p : pieces) {
                before.put(p.id, p.stability);
            }
        }
        recompute(view, pieces, params);
        List<Piece> fallen = new ArrayList<>();
        for (Piece p : pieces) {
            if (p.stability <= 0 && !Supports.isGrounded(p.key()) && (!onlyCutOff || before.get(p.id) > 0)) {
                fallen.add(p);
            }
        }
        return fallen;
    }
}
