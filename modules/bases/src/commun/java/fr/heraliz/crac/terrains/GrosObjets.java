package fr.heraliz.crac.terrains;

import net.minecraft.core.registries.Registries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.tags.TagKey;
import net.minecraft.world.item.ArmorItem;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

/** Ce que prennent les étagères et les armoires sécurisées : armes, sacs, armures ; liste {@code crac:gros_objets}. */
public final class GrosObjets {
    public static final TagKey<Item> LISTE = TagKey.create(Registries.ITEM, new ResourceLocation("crac", "gros_objets"));

    private GrosObjets() {
    }

    public static boolean est(ItemStack s) {
        return s.getItem() instanceof ArmorItem || s.is(LISTE);
    }
}
