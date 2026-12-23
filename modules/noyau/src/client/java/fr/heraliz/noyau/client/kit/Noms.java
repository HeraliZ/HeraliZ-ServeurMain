package fr.heraliz.noyau.client.kit;

import net.minecraft.ChatFormatting;
import net.minecraft.world.item.ItemStack;

/**
 * Nom d'un objet pour nos écrans (23/12, vu en vrai jeu : « Couteau Skeleton | Boreal Forest » sortait en gris et en gras doublé
 * dans l'ouverture de caisse). Les skins de couteaux portent des codes « § » dans leur nom : ici, sans ces codes, la couleur
 * vient de la rareté et l'épaisseur de la police.
 */
public final class Noms {
    private Noms() {
    }

    public static String de(ItemStack pile) {
        String nom = ChatFormatting.stripFormatting(pile.getHoverName().getString());
        return nom == null ? "" : nom;
    }
}
