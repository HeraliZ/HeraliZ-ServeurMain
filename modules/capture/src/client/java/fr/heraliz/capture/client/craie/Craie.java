package fr.heraliz.capture.client.craie;

import net.minecraft.client.Minecraft;
import net.minecraftforge.client.event.RenderGuiOverlayEvent;
import net.minecraftforge.client.gui.overlay.ForgeGui;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.eventbus.api.EventPriority;

/**
 * L'ancienne barre d'objets et les anciennes jauges à la craie (24/12, avant le choix du propriétaire), dessinées à la place des nouvelles dans la même partie :
 * étape « basculer » avec « craie ». Seulement pour comparer la fluidité ; HeraliZ Capture n'est jamais livré.
 */
public final class Craie {
    private static boolean active;
    private static HotbarOverlay barre;
    private static Jauges jauges;

    private Craie() {
    }

    public static void activer(boolean oui) {
        if (oui && barre == null) {
            barre = new HotbarOverlay();
            jauges = new Jauges();
            MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, Craie::remplacer);
        }
        active = oui;
    }

    private static void remplacer(RenderGuiOverlayEvent.Pre e) {
        if (!active || !e.getOverlay().id().getNamespace().equals("dayzhotbar") || !(Minecraft.getInstance().gui instanceof ForgeGui gui)) return;
        int l = e.getWindow().getGuiScaledWidth(), h = e.getWindow().getGuiScaledHeight();
        if (e.getOverlay().id().getPath().equals("hotbar")) {
            barre.requestFrame();
            barre.render(gui, e.getGuiGraphics(), e.getPartialTick(), l, h);
        } else {
            jauges.demander(gui);
            jauges.render(gui, e.getGuiGraphics(), e.getPartialTick(), l, h);
        }
        e.setCanceled(true);
    }
}
