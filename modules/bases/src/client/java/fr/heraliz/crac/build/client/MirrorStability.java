package fr.heraliz.crac.build.client;

import java.util.ArrayList;
import java.util.List;
import fr.heraliz.crac.build.logic.PieceIndex;
import fr.heraliz.crac.build.logic.Stability;
import fr.heraliz.crac.build.model.Building;
import fr.heraliz.crac.build.model.Piece;
import fr.heraliz.crac.build.world.ClientMirror;
import net.minecraft.Util;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;

/**
 * Block occupants carry no stability, so the ghost would take every mirrored piece as fully stable. This recomputes
 * it over the mirrored building the ghost would join, at most twice a second and only after the mirror changed.
 * HeraliZ (23/12, audit des lenteurs) : ce seul bâtiment (la règle de pose ne lit la stabilité que de lui) ; avant, toutes
 * les bases à portée de vue étaient refaites deux fois par seconde pendant la construction.
 */
@OnlyIn(Dist.CLIENT)
final class MirrorStability {
    private static final long MIN_GAP_MS = 500L;
    private static int seen = Integer.MIN_VALUE;
    private static long at;
    /** Bâtiment du dernier calcul. */
    private static long last;

    private MirrorStability() {
    }

    /** {@code building}: the building of the supports of the aimed key, 0 when it needs none (nothing to do). */
    static void refresh(Stability.Params params, long building) {
        int v = ClientMirror.version();
        long now = Util.getMillis();
        if (building == 0L || building == last && (v == seen || now - at < MIN_GAP_MS)) {
            return;
        }
        seen = v;
        at = now;
        last = building;
        PieceIndex view = ClientMirror.view();
        Building b = view.building(building);
        if (b == null) {
            return;
        }
        List<Piece> pieces = new ArrayList<>(b.pieces.size());
        for (long id : b.pieces) {
            Piece p = view.piece(id);
            if (p != null) {
                pieces.add(p);
            }
        }
        if (!pieces.isEmpty()) {
            Stability.recompute(view, pieces, params);
        }
    }
}
