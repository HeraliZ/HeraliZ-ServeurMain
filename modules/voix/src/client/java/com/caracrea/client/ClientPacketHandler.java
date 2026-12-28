package com.caracrea.client;

import com.caracrea.client.gui.CharacterCreatorScreen;
import com.caracrea.client.gui.CharacterCreatorScreen2;
import com.caracrea.client.voice.VoiceClient;
import com.caracrea.network.CaraCreaNetwork;
import com.caracrea.network.CaraCreaNetwork.Entry;
import com.caracrea.network.CaraCreaNetwork.OpenCreator;
import com.caracrea.network.CaraCreaNetwork.SyncAppearances;
import net.minecraft.client.Minecraft;

/** Client side of the packets (kept out of the network class so the server never loads client code). */
public final class ClientPacketHandler {
    private ClientPacketHandler() {
    }

    public static void sync(SyncAppearances packet) {
        for (Entry entry : packet.entries()) {
            ClientAppearances.put(entry.player(), entry.appearance());
        }
    }

    public static void voiceConfig(CaraCreaNetwork.VoiceConfig packet) {
        VoiceClient.configure(packet);
    }

    public static void roster(CaraCreaNetwork.VoiceRoster packet) {
        VoiceClient.roster(packet);
    }

    /** What changed in the roster (21/11). */
    public static void rosterDelta(CaraCreaNetwork.VoiceRosterDelta packet) {
        VoiceClient.rosterDelta(packet);
    }

    /** Network thread: a voice frame through the game connection (the UDP channel is blocked or not offered). */
    public static void voice(CaraCreaNetwork.VoiceDown packet) {
        VoiceClient.receiveTcp(packet);
    }

    /** {@code /voix}: the voice chat settings. */
    public static void openVoiceSettings(CaraCreaNetwork.OpenVoiceSettings packet) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player != null && !(mc.screen instanceof com.caracrea.client.gui.VoiceSettingsScreen)) {
            mc.setScreen(new com.caracrea.client.gui.VoiceSettingsScreen(null));
        }
    }

    /** The server closes the creator (the player became busy: match, downed, dead). */
    public static void closeCreator(CaraCreaNetwork.CloseCreator packet) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.screen instanceof CharacterCreatorScreen creator) {
            creator.forceClose();
        } else if (mc.screen instanceof CharacterCreatorScreen2 createur) {
            createur.forceClose();
        }
    }

    public static void openCreator(OpenCreator packet) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null) {
            return;
        }
        if (mc.screen instanceof CharacterCreatorScreen || mc.screen instanceof CharacterCreatorScreen2) {
            return;
        }
        // le créateur du 28/12 va avec le nouveau personnage ; l'ancien reste pour l'ancien personnage (réglage newCharacter, ou recette en panne)
        mc.setScreen(CompositeSkins.nouveau() ? new CharacterCreatorScreen2(ClientAppearances.resolve(mc.player.getUUID()), packet.firstTime())
                : new CharacterCreatorScreen(ClientAppearances.resolve(mc.player.getUUID()), packet.firstTime()));
    }
}
