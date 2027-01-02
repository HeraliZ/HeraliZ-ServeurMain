package fr.heraliz.crac.terrains;

import java.util.function.Consumer;
import net.minecraft.core.BlockPos;

/** Porte ou fenêtre d'un bâtiment en modèle 3D qui vient de changer chez le joueur : branché par {@code Interieurs}, rien sur le serveur. */
public final class OuvrantChange {
    static volatile Consumer<BlockPos> ICI = p -> {
    };

    private OuvrantChange() {
    }
}
