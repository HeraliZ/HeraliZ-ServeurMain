package fr.heraliz.decors.client;

import fr.heraliz.decors.BlocsCouches;
import fr.heraliz.decors.HeralizDecors;
import net.minecraft.world.level.GrassColor;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RegisterColorHandlersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Vert de la couche d'herbe dans l'inventaire (dans le monde : la teinte du biome, avec celle de l'herbe, AmbianceClient). */
@Mod.EventBusSubscriber(modid = HeralizDecors.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class CouchesClient {
    private CouchesClient() {}

    @SubscribeEvent
    public static void objets(RegisterColorHandlersEvent.Item e) {
        e.register((pile, i) -> GrassColor.get(0.5, 1.0), BlocsCouches.HERBE.get(), BlocsCouches.TOUFFE.get());
    }
}
