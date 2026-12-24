package fr.heralisz.utils.deco;

import fr.heralisz.utils.HeraliszUtils;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Corps de décor enregistré avant le 24/12 : une seule propriété « forme » (numéro de 0 à 2 820), au lieu de trois petites
 * ({@link CorpsBlock}). Minecraft laisse de côté, sans rien dire, une propriété qu'il ne connaît pas : chaque corps prendrait
 * la forme 0, une collision invisible au mauvais endroit. L'état est donc réécrit avant d'être décodé.
 * <ul>
 *     <li>{@link #troncon} : les palettes d'un tronçon lu sur le disque ({@code ancien.CorpsTronconMixin}) ;</li>
 *     <li>{@link #etat} : un état lu seul, structures comprises ({@code ancien.CorpsEtatMixin}).</li>
 * </ul>
 * Le tronçon est ensuite enregistré avec la nouvelle écriture, comme d'habitude. À garder quand même : les tronçons jamais
 * revisités et les sauvegardes restent à l'ancienne.
 */
public final class CorpsAncien {
    private static final String BLOC = "heralisz_utils:corps";
    private static final String FORME = "forme";
    private static boolean dit;

    private CorpsAncien() {
    }

    /** Sans ce bloc (presque toujours) : les noms des palettes sont comparés, rien n'est alloué. */
    public static void troncon(CompoundTag troncon) {
        if (!(troncon.get("sections") instanceof ListTag sections)) {
            return;
        }
        for (int i = 0; i < sections.size(); i++) {
            if (sections.get(i) instanceof CompoundTag section && section.get("block_states") instanceof CompoundTag blocs
                    && blocs.get("palette") instanceof ListTag palette) {
                for (int j = 0; j < palette.size(); j++) {
                    if (palette.get(j) instanceof CompoundTag e) {
                        etat(e);
                    }
                }
            }
        }
    }

    /** État écrit {Name, Properties} ; un autre bloc, ou un corps déjà écrit comme aujourd'hui, n'est pas touché. */
    public static void etat(CompoundTag etat) {
        Tag nom = etat.get("Name");
        if (nom == null || !BLOC.equals(nom.getAsString()) || !(etat.get("Properties") instanceof CompoundTag p) || !p.contains(FORME)) {
            return;
        }
        int numero;
        try {
            numero = Integer.parseInt(p.getString(FORME));
        } catch (NumberFormatException illisible) {
            numero = 0;
        }
        BlockState s = CorpsBlock.avecForme(DecoBlocks.CORPS.get().defaultBlockState(), numero)
                .setValue(CorpsBlock.WATERLOGGED, "true".equals(p.getString("waterlogged")));
        etat.put("Properties", NbtUtils.writeBlockState(s).getCompound("Properties"));
        if (!dit) {
            dit = true;
            HeraliszUtils.LOG.info("[utils] corps de décor à l'ancienne écriture (forme={}) converti à la lecture ; message unique", numero);
        }
    }
}
