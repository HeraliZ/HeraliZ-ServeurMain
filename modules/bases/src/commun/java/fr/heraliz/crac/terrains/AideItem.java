package fr.heraliz.crac.terrains;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;

/** Objet simple dont l'infobulle dit à quoi il sert : passe-partout, lingots. */
public class AideItem extends Item {
    private final String aide;

    public AideItem(int pile, String aide) {
        super(new Properties().stacksTo(pile));
        this.aide = aide;
    }

    @Override
    public void appendHoverText(ItemStack s, @Nullable Level l, List<Component> lignes, TooltipFlag f) {
        lignes.add(Component.translatable(this.aide).withStyle(ChatFormatting.DARK_GRAY));
    }
}
