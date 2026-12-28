package fr.heralisz.utils.client;

import fr.heralisz.utils.HeraliszUtils;
import java.lang.reflect.Field;
import java.util.Set;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.gui.screens.inventory.CreativeModeInventoryScreen;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.CreativeModeTab;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ScreenEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.util.ObfuscationReflectionHelper;
import net.minecraftforge.registries.ForgeRegistries;

/**
 * Onglet créatif « HeraliZ » (meubles cfm) sans cubes violet et noir (28/12). Le mod des meubles remplit cet onglet lui-même, d'après ses filtres
 * ({@code CreativeScreenEvents.updateItems}) : il ne passe pas par l'événement de Forge où {@link HeraliszUtils} cache les meubles jamais posés, et
 * montrait donc les 1 297 meubles dont les images ne sont plus livrées ({@code outils/jars_inutiles.py}). La liste est retriée ici chaque fois
 * qu'il vient de la refaire (onglet ouvert, filtre cliqué).
 */
@Mod.EventBusSubscriber(modid = HeraliszUtils.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
public final class OngletMeubles {
    private static CreativeModeTab dernier;
    private static boolean notre;
    /** Nombre d'objets après notre dernier tri : un autre nombre veut dire que la liste a été refaite. */
    private static int tries = -1;

    private OngletMeubles() {
    }

    @SubscribeEvent
    public static void rendu(ScreenEvent.Render.Pre e) {
        if (!(e.getScreen() instanceof CreativeModeInventoryScreen s)) return;
        CreativeModeTab t = ObfuscationReflectionHelper.getPrivateValue(CreativeModeInventoryScreen.class, null, "f_98507_");
        if (t != dernier) {
            dernier = t;
            tries = -1;
            ResourceLocation id = t == null ? null : BuiltInRegistries.CREATIVE_MODE_TAB.getKey(t);
            notre = id != null && "cfm".equals(id.getNamespace());
            if (notre) icones(s);
        }
        CreativeModeInventoryScreen.ItemPickerMenu menu = s.getMenu();
        if (!notre || menu.items.size() == tries) return;
        Set<String> gardes = HeraliszUtils.meublesGardes();
        if (!gardes.isEmpty() && menu.items.removeIf(o -> inutile(o, gardes))) {
            ObfuscationReflectionHelper.setPrivateValue(CreativeModeInventoryScreen.class, s, 0f, "f_98508_");
            menu.scrollTo(0f);
        }
        tries = menu.items.size();
    }

    /** Boutons des filtres dont l'icône est un meuble sans image (la fontaine des extérieurs) : un meuble gardé à la place. */
    private static void icones(CreativeModeInventoryScreen s) {
        Set<String> gardes = HeraliszUtils.meublesGardes();
        Item autre = ForgeRegistries.ITEMS.getValue(new ResourceLocation("cfm", "halloween_scarecrow"));
        if (gardes.isEmpty() || autre == null || autre == Items.AIR) return;
        for (GuiEventListener b : s.children()) {
            if (!b.getClass().getName().equals("com.mrcrayfish.furniture.client.gui.widget.button.TagButton")) continue;
            try {
                Field f = b.getClass().getDeclaredField("stack");
                f.setAccessible(true);
                if (inutile((ItemStack) f.get(b), gardes)) f.set(b, new ItemStack(autre));
            } catch (ReflectiveOperationException | RuntimeException ex) {
                return;                                                  // autre version du mod : l'icône d'origine reste
            }
        }
    }

    private static boolean inutile(ItemStack o, Set<String> gardes) {
        ResourceLocation id = ForgeRegistries.ITEMS.getKey(o.getItem());
        return id != null && "cfm".equals(id.getNamespace()) && !gardes.contains(id.getPath());
    }
}
