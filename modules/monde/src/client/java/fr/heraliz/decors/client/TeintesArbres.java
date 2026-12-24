package fr.heraliz.decors.client;

import fr.heraliz.decors.Blocs;
import fr.heraliz.decors.HeralizDecors;
import fr.heraliz.decors.bloc.Arbre;
import net.minecraft.world.level.block.Block;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RegisterColorHandlersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.registries.RegistryObject;

/**
 * Arbres modelés : un ton de feuillage par arbre (trois par espèce), choisi d'après la place du pied quand un morceau de carte se construit, jamais à
 * chaque image. Dans les modèles, les faces de feuilles ont le tintindex 0 et le bois -1.
 */
@Mod.EventBusSubscriber(modid = HeralizDecors.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class TeintesArbres {
    private TeintesArbres() {}

    @SubscribeEvent
    public static void couleurs(RegisterColorHandlersEvent.Block e) {
        Block[] arbres = Blocs.BLOCS.getEntries().stream().map(RegistryObject::get).filter(b -> b instanceof Arbre).toArray(Block[]::new);
        e.register((s, l, p, t) -> t != 0 || p == null ? -1 : Arbre.ton(s, p), arbres);
    }
}
