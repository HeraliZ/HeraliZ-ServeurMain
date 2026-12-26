package fr.heraliz.evenements.cargo;

import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.ChunkPos;

/**
 * Tronçons du mouillage en cours : tant qu'ils sont réservés, le serveur ne les enregistre pas ({@code TronconsDuCargoMixin}). Réservés AVANT de poser la première case du navire, libérés
 * seulement quand la mer est revenue et contrôlée case par case. Rien de réservé : une comparaison par tronçon enregistré.
 */
public final class TronconsReserves {
    private TronconsReserves() {
    }

    /** Porté par le gestionnaire des tronçons quand la garde est en place (contrôlé avant chaque cargo : sans elle, il ne part pas). */
    public interface Gardien {
    }

    private static volatile LongOpenHashSet reserves;
    private static volatile ServerLevel niveau;
    /** Enregistrements refusés depuis la réservation (journal, essais). */
    static int refus;

    static boolean enPlace(ServerLevel l) {
        return l.getChunkSource().chunkMap instanceof Gardien;
    }

    static void reserver(ServerLevel l, long[] troncons) {
        refus = 0;
        niveau = l;
        reserves = new LongOpenHashSet(troncons);
    }

    static void liberer() {
        reserves = null;
        niveau = null;
    }

    public static boolean garde(ServerLevel l, ChunkPos p) {
        LongOpenHashSet r = reserves;
        if (r == null || l != niveau || !r.contains(p.toLong())) return false;
        refus++;
        return true;
    }
}
