package fr.heraliz.crac.terrains;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.ItemStack;

/** Inventaire d'un joueur qui échange des objets avec la sauvegarde de sa base. */
final class Joueurs {
    private Joueurs() {
    }

    /** Écrit le joueur sur le disque tout de suite. */
    static void ecrire(ServerPlayer p) {
        fr.heraliz.crac.bases.EcrireJoueur.ecrire(p);
    }

    /** Cet objet entre en entier dans l'inventaire. */
    static boolean place(ServerPlayer p, ItemStack s) {
        return p.getInventory().getFreeSlot() >= 0 || p.getInventory().getSlotWithRemainingSpace(s) >= 0;
    }
}
