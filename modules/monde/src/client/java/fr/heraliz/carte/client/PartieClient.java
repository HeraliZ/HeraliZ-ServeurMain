package fr.heraliz.carte.client;

import com.mojang.blaze3d.platform.InputConstants;
import fr.heraliz.carte.CarteNet;
import fr.heralisz.utils.pont.Partie;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.Minecraft;
import net.minecraft.server.packs.resources.ResourceManagerReloadListener;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.RegisterClientReloadListenersEvent;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.client.settings.KeyConflictContext;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.level.ChunkEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import org.lwjgl.glfw.GLFW;

/**
 * Partie client de heraliz_carte : la touche de la carte (M par défaut ; heraliz_interface la pose sur la touche marquée
 * « M » du clavier du joueur, sans doublon), l'ouverture de l'écran, les lieux et les calques reçus du serveur. Rien du fond
 * n'est chargé tant que la carte est fermée (24/12, {@link Fond}).
 */
public final class PartieClient implements Partie {
    public static final String CATEGORIE = "key.categories.heraliz_carte";
    public static final KeyMapping TOUCHE = new KeyMapping("key.heraliz_carte.ouvrir", KeyConflictContext.IN_GAME,
            InputConstants.Type.KEYSYM, GLFW.GLFW_KEY_M, CATEGORIE);

    @Override
    public void init(IEventBus busMod) {
        busMod.addListener((RegisterKeyMappingsEvent e) -> e.register(TOUCHE));
        busMod.addListener((RegisterClientReloadListenersEvent e) ->
                e.registerReloadListener((ResourceManagerReloadListener) rm -> Fond.oublier()));
        CarteNet.RECEPTION_CLIENT.brancher(m -> {
            if (m instanceof CarteNet.LieuxS2C l) LieuxClient.recevoir(l);
            else if (m instanceof CarteNet.BaseS2C b) BaseClient.recevoir(b);
            else if (m instanceof CarteNet.CalquesS2C c) CalquesClient.recevoir(c);
        });
        MinecraftForge.EVENT_BUS.addListener(PartieClient::tick);
        MinecraftForge.EVENT_BUS.addListener((ChunkEvent.Load e) -> {
            if (e.getLevel().isClientSide()) EcranCarte.morceauArrive();
        });
        MinecraftForge.EVENT_BUS.addListener((ClientPlayerNetworkEvent.LoggingOut e) -> {
            LieuxClient.vider();
            BaseClient.vider();
            CalquesClient.vider();
            Sources.vider();
            Fond.oublier();
        });
    }

    private static void tick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.player == null || mc.level == null) return;
        while (TOUCHE.consumeClick()) {
            if (mc.screen == null) mc.setScreen(new EcranCarte());
        }
    }
}
