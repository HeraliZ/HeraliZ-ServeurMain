package fr.heraliz.armory.client;

import com.tacz.guns.api.event.common.GunFireEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.fml.LogicalSide;

/**
 * Tirs TaCZ vus par le jeu du joueur (les siens et ceux des autres) : ils eblouissent un instant ses lunettes de vision
 * nocturne. Classe a part, chargee seulement si TaCZ est la (PartieClient).
 */
final class TirsNocturnes {
    private TirsNocturnes() {
    }

    static void brancher() {
        MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, false, GunFireEvent.class, e -> {
            if (e.getLogicalSide() == LogicalSide.CLIENT) VueNocturne.tir(e.getShooter());
        });
    }
}
