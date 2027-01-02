package fr.heraliz.crac.bases;

import fr.heraliz.crac.terrains.Terrain;
import fr.heraliz.crac.terrains.TerrainsService;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

/** /rtp avec des terrains de clan (02/01) : l'arrivée, devant le portail d'un terrain libre tiré au hasard. */
final class VersTerrain {
    /** Terrains tirés par départ : le premier où l'on peut arriver ; les autres servent si une place est bouchée ou prise entre-temps. */
    private static final int TIRES = 3;
    /** Devant le portail (entrée au sud) : écart du milieu, puis blocs après le bord du terrain ; du milieu vers les côtés, puis plus loin. */
    private static final int[][] PLACES = {{0, 3}, {-2, 3}, {2, 3}, {0, 5}, {-3, 5}, {3, 5}, {0, 7}, {-5, 4}, {5, 4}};

    record Arrivee(Terrain terrain, Vec3 pos, float lacet) {
    }

    private VersTerrain() {
    }

    /** Terrains libres au hasard, leurs tronçons demandés en tâche de fond ; vide s'il n'en reste aucun. */
    static List<Terrain> tirer(ServerLevel level) {
        List<Terrain> l = TerrainsService.libres(level.getServer(), TIRES);
        for (Terrain t : l) {
            if (!Prechargement.pret(level, troncon(t), 1)) {
                Prechargement.precharger(level, troncon(t), 1);
            }
        }
        return l;
    }

    static boolean prets(ServerLevel level, List<Terrain> l) {
        for (Terrain t : l) {
            if (!Prechargement.pret(level, troncon(t), 1)) {
                return false;
            }
        }
        return true;
    }

    /** Le premier terrain encore libre dont l'entrée est chargée et dégagée ; null si aucun. */
    @Nullable
    static Arrivee arrivee(ServerLevel level, ServerPlayer p, List<Terrain> l) {
        for (Terrain t : l) {
            if (!TerrainsService.libre(level.getServer(), t) || !Prechargement.pret(level, troncon(t), 1)) {
                continue;
            }
            for (int[] c : PLACES) {
                BlockPos d = t.monde(Terrain.rayon() + c[0], 1, Terrain.cote() - 1 + c[1]);
                int y = level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, d.getX(), d.getZ());
                BlockPos pieds = new BlockPos(d.getX(), y, d.getZ());
                if (Math.abs(y - d.getY()) <= 6 && Points.libre(level, p, pieds)) {
                    return new Arrivee(t, Points.auSol(level, pieds), t.sens().getOpposite().toYRot());
                }
            }
        }
        return null;
    }

    private static ChunkPos troncon(Terrain t) {
        return new ChunkPos(t.monde(PLACES[0][0], 0, PLACES[0][1]));
    }
}
