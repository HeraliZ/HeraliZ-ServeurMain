package fr.heraliz.crac.bases;

import net.minecraft.server.level.ServerPlayer;

/** Terrains de clan (01/01) : écrit un joueur sur le disque tout de suite ({@link InventaireTuto#sauver}). */
public final class EcrireJoueur {
    private EcrireJoueur() {
    }

    public static boolean ecrire(ServerPlayer p) {
        return InventaireTuto.sauver(p);
    }
}
