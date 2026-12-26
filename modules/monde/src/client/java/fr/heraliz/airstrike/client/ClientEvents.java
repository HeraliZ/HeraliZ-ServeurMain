package fr.heraliz.airstrike.client;

import fr.heraliz.airstrike.AirstrikeMod;
import fr.heraliz.airstrike.client.fx.Deafen;
import fr.heraliz.airstrike.client.fx.FxQuality;
import fr.heraliz.airstrike.client.fx.Morceaux;
import fr.heraliz.airstrike.client.fx.NueeRendu;
import fr.heraliz.airstrike.client.fx.Traces;
import fr.heraliz.airstrike.client.render.DesignatorHold;
import fr.heraliz.airstrike.client.render.HorlogeJumelles;
import fr.heraliz.airstrike.client.render.StrikeRenderer;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.ComputeFovModifierEvent;
import net.minecraftforge.client.event.InputEvent;
import net.minecraftforge.client.event.RenderGuiOverlayEvent;
import net.minecraftforge.client.event.RenderHandEvent;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.client.event.RenderPlayerEvent;
import net.minecraftforge.client.event.ViewportEvent;
import net.minecraftforge.client.gui.overlay.VanillaGuiOverlay;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Forge bus client hooks. */
@Mod.EventBusSubscriber(modid = AirstrikeMod.MODID, bus = Mod.EventBusSubscriber.Bus.FORGE, value = Dist.CLIENT)
public final class ClientEvents {
    private ClientEvents() {
    }

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (event.phase != TickEvent.Phase.END) return;
        HorlogeFrappes.tick();          // avant les frappes : leur heure de ce tick (avion et bombes sans à-coups)
        ClientStrikes.tick();
        HelicoClient.tick();
        DesignatorClient.tick();
        CameraShake.tick();
        CloudFog.tick();
        Morceaux.tick();
        NueeRendu.tick();               // après les effets de ce tick : tout avance ensemble
        Traces.tick();
        Deafen.tick();
        fr.heraliz.airstrike.particle.SmokeBudget.endTick();
        FxQuality.endTick();
    }

    @SubscribeEvent
    public static void onRenderTick(TickEvent.RenderTickEvent event) {
        if (event.phase == TickEvent.Phase.START) {
            // une seule heure par image pour l'animation des jumelles (recharge régulière, voir HorlogeJumelles)
            HorlogeJumelles.image();
            DesignatorClient.onRenderTickStart();
        }
    }

    @SubscribeEvent
    public static void onRenderLevel(RenderLevelStageEvent event) {
        RenderLevelStageEvent.Stage etape = event.getStage();
        if (etape == RenderLevelStageEvent.Stage.AFTER_CUTOUT_BLOCKS) {
            Traces.dessiner(event);
        } else if (etape == RenderLevelStageEvent.Stage.AFTER_ENTITIES) {
            StrikeRenderer.render(event);
            HelicoClient.rendre(event);
            Morceaux.dessiner(event);
        } else if (etape == RenderLevelStageEvent.Stage.AFTER_PARTICLES) {
            NueeRendu.dessiner(event);
        }
    }

    @SubscribeEvent
    public static void onFov(ComputeFovModifierEvent event) {
        if (DesignatorClient.isScoped()) event.setNewFovModifier(1.0f / DesignatorClient.zoom());
    }

    @SubscribeEvent
    public static void onCameraAngles(ViewportEvent.ComputeCameraAngles event) {
        CameraShake.apply(event);
    }

    @SubscribeEvent
    public static void onRenderFog(ViewportEvent.RenderFog event) {
        CloudFog.onRenderFog(event);
    }

    @SubscribeEvent
    public static void onFogColor(ViewportEvent.ComputeFogColor event) {
        CloudFog.onFogColor(event);
    }

    /** Low priority: a mod that takes over the hands first (revive animation...) keeps them. */
    @SubscribeEvent(priority = EventPriority.LOW)
    public static void onRenderHand(RenderHandEvent event) {
        DesignatorHold.onRenderHand(event);
    }

    @SubscribeEvent
    public static void onRenderPlayerPre(RenderPlayerEvent.Pre event) {
        DesignatorHold.endPlayer();
    }

    @SubscribeEvent
    public static void onRenderPlayerPost(RenderPlayerEvent.Post event) {
        DesignatorHold.endPlayer();
    }

    @SubscribeEvent
    public static void onOverlay(RenderGuiOverlayEvent.Pre event) {
        if (!DesignatorClient.isScoped()) return;
        if (event.getOverlay().id().equals(VanillaGuiOverlay.CROSSHAIR.id())) event.setCanceled(true);
    }

    @SubscribeEvent
    public static void onMouse(InputEvent.MouseButton.Pre event) {
        if (DesignatorClient.onMouseButton(event.getButton(), event.getAction())) event.setCanceled(true);
    }

    @SubscribeEvent
    public static void onScroll(InputEvent.MouseScrollingEvent event) {
        if (DesignatorClient.onScroll(event.getScrollDelta())) event.setCanceled(true);
    }

    @SubscribeEvent
    public static void onCommandes(net.minecraftforge.client.event.RegisterClientCommandsEvent event) {
        fr.heraliz.airstrike.client.fx.Reglage.commandes(event);
    }

    @SubscribeEvent
    public static void onLogout(ClientPlayerNetworkEvent.LoggingOut event) {
        ClientStrikes.clear();
        HorlogeFrappes.vider();
        HelicoClient.vider();
        HelicoCarte.vider();
        CloudFog.reset();
        NueeRendu.vider();
        NueeRendu.scene = -1;           // une cinématique coupée par une déconnexion
        Traces.vider();
        Morceaux.vider();
        Deafen.reset();
        fr.heraliz.airstrike.entity.EffectCloudEntity.resetClientCount();
    }
}
