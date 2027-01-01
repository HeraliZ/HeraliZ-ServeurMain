package fr.heraliz.crac.terrains;

import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;

/** Clic droit sur un bloc d'un terrain de clan : décidé par la partie serveur, branchée au démarrage. */
public interface UtiliserTerrain {
    void utiliser(ServerPlayer p, BlockPos pos);

    /** Rien tant que la partie serveur n'est pas là. */
    Branche MOTEUR = new Branche();

    final class Branche {
        private volatile UtiliserTerrain vrai = (p, pos) -> {
        };

        public void brancher(UtiliserTerrain u) {
            this.vrai = u;
        }

        public void utiliser(ServerPlayer p, BlockPos pos) {
            this.vrai.utiliser(p, pos);
        }
    }
}
