package com.caracrea.client;

import com.caracrea.CaraCreaConfig;
import com.caracrea.client.voice.VoiceClient;
import com.caracrea.voice.VoiceActivity;
import net.minecraft.client.Minecraft;
import net.minecraft.client.model.PlayerModel;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.client.event.RenderPlayerEvent;
import net.minecraftforge.client.event.sound.SoundEngineLoadEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.IEventBus;

/**
 * Client wiring: the 3D body, the voice keys, per-tick animation, cleanup on disconnect. Plus de touche pour le
 * créateur de personnage : il s'ouvre par {@code /perso} (et tout seul à la première connexion).
 */
public final class CaraCreaClient {
    private CaraCreaClient() {
    }

    public static void init(IEventBus modBus) {
        modBus.addListener(CaraCreaClient::registerKeys);
        modBus.addListener(CaraCreaClient::addLayers);
        modBus.addListener(com.caracrea.client.voice.VoiceHud::registerOverlay);
        modBus.addListener(CaraCreaClient::soundReloaded);
        MinecraftForge.EVENT_BUS.addListener(com.caracrea.client.voice.VoiceHud::renderIcons);
        com.caracrea.client.voice.NameRules.connect();
        MinecraftForge.EVENT_BUS.addListener(CaraCreaClient::clientTick);
        MinecraftForge.EVENT_BUS.addListener(CaraCreaClient::loggingOut);
        MinecraftForge.EVENT_BUS.addListener(CaraCreaClient::hideCubicBody);
        com.caracrea.perso2.Perso2.journal = com.caracrea.CaraCrea.LOGGER::warn;
        com.caracrea.perso2.Perso2.preparer();
        VoiceActivity.localPlayer = () -> {
            var player = Minecraft.getInstance().player;
            return player == null ? null : player.getUUID();
        };
    }

    private static void registerKeys(RegisterKeyMappingsEvent event) {
        VoiceClient.keys().forEach(event::register);
    }

    /** The game opened its sound again (headset unplugged or plugged back in): the voices follow. */
    private static void soundReloaded(SoundEngineLoadEvent event) {
        VoiceClient.soundReloaded();
    }

    /** Adds the 3D body layer to both player renderers (wide and slim arms). */
    private static void addLayers(EntityRenderersEvent.AddLayers event) {
        for (String skin : event.getSkins()) {
            if (event.getSkin(skin) instanceof PlayerRenderer renderer) {
                renderer.addLayer(new DetailLayer(renderer, new DetailModel()));
            }
        }
    }

    /**
     * The vanilla cubes and outer layers are hidden so the 3D body (head,
     * arms and hands included, in high definition) takes their place. The
     * vanilla renderer makes the parts visible again before every render, so
     * other uses of the model are unaffected: the arms seen in first person
     * stay the vanilla arms, drawn with the painted skin.
     */
    private static void hideCubicBody(RenderPlayerEvent.Pre event) {
        if (!CaraCreaConfig.CLIENT.detailedBody.get() || event.getEntity().isSpectator()) {
            return;
        }
        PlayerModel<AbstractClientPlayer> model = event.getRenderer().getModel();
        model.head.visible = false;
        model.hat.visible = false;
        model.body.visible = false;
        model.jacket.visible = false;
        model.rightArm.visible = false;
        model.leftArm.visible = false;
        model.rightSleeve.visible = false;
        model.leftSleeve.visible = false;
        model.rightLeg.visible = false;
        model.leftLeg.visible = false;
        model.rightPants.visible = false;
        model.leftPants.visible = false;
    }

    private static void clientTick(TickEvent.ClientTickEvent event) {
        if (event.phase != TickEvent.Phase.END) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        VoiceClient.tick();
        if (mc.level != null) {
            FaceAnimator.tick();
        }
    }

    private static void loggingOut(ClientPlayerNetworkEvent.LoggingOut event) {
        FaceAnimator.clear();
        CompositeSkins.clear();
        ClientAppearances.clear();
        VoiceActivity.clear();
        VoiceClient.disconnect();
    }
}
