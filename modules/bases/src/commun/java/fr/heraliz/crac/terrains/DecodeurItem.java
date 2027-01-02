package fr.heraliz.crac.terrains;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;

/** Décodeur : posé sur le boîtier d'un bâtiment ennemi, il est consommé et retire {@link #points} à sa défense. */
public class DecodeurItem extends Item {
    public final int points;

    public DecodeurItem(int points) {
        super(new Properties().stacksTo(16));
        this.points = points;
    }

    @Override
    public void appendHoverText(ItemStack s, @Nullable Level l, List<Component> lignes, TooltipFlag f) {
        lignes.add(Component.translatable("crac.terrain.decodeur.points", this.points).withStyle(ChatFormatting.GRAY));
        lignes.add(Component.translatable("crac.terrain.decodeur.aide").withStyle(ChatFormatting.DARK_GRAY));
    }
}
