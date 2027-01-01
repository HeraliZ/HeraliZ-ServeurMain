package fr.heraliz.crac.terrains;

import java.util.List;
import net.minecraft.ChatFormatting;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;

/** Fusible : trouvé sur la carte, posé dans le boîtier d'un bâtiment du clan, où il renforce la défense. Toujours bon. */
public class FusibleItem extends Item {
    public final Article article;

    public FusibleItem(Article article) {
        super(new Properties().stacksTo(16));
        this.article = article;
    }

    @Override
    public void appendHoverText(ItemStack s, @Nullable Level l, List<Component> lignes, TooltipFlag f) {
        lignes.add(Component.translatable("crac.terrain.fusible.defense", this.article.niveau).withStyle(ChatFormatting.GRAY));
        lignes.add(Component.translatable("crac.terrain.fusible.aide").withStyle(ChatFormatting.DARK_GRAY));
    }
}
