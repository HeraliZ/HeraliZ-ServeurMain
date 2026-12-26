package fr.heraliz.evenements.client.cargo;

import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import fr.heraliz.evenements.HeralizEvenements;
import fr.heraliz.evenements.cargo.CargoMod;
import fr.heraliz.evenements.cargo.Trajet;
import fr.heraliz.evenements.pont.Partie;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.RegisterGuiOverlaysEvent;
import net.minecraftforge.client.event.RegisterShadersEvent;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.IEventBus;

/** Partie joueur du cargo : dessin, horloge, sons, comptes à rebours. Appelée une fois au démarrage du jeu, chez le joueur seulement. */
public final class PartieCargo implements Partie {
    @Override
    public void init(IEventBus bus) {
        CargoMod.reception = CargoClient::recevoir;
        bus.addListener(PartieCargo::programmes);
        bus.addListener((RegisterGuiOverlaysEvent e) -> e.registerAboveAll("cargo", HudCargo::rendre));
        MinecraftForge.EVENT_BUS.addListener(PartieCargo::tick);
        MinecraftForge.EVENT_BUS.addListener(PartieCargo::dessin);
        MinecraftForge.EVENT_BUS.addListener((ClientPlayerNetworkEvent.LoggingOut e) -> CargoClient.deconnexion());
        CarteCargo.brancher();
    }

    private static void programmes(RegisterShadersEvent e) {
        try {
            e.registerShader(new ShaderInstance(e.getResourceProvider(), new ResourceLocation(HeralizEvenements.MODID, "cargo"), DefaultVertexFormat.BLOCK), s -> CargoRendu.programme = s);
            e.registerShader(new ShaderInstance(e.getResourceProvider(), new ResourceLocation(HeralizEvenements.MODID, "cargo_voile"), DefaultVertexFormat.BLOCK), s -> CargoRendu.programmeVoile = s);
        } catch (Exception ex) {
            CargoRendu.programme = CargoRendu.programmeVoile = null;
            HeralizEvenements.LOG.error("[cargo] programme de dessin illisible : le cargo ne sera pas dessine", ex);
        }
    }

    private static void tick(TickEvent.ClientTickEvent e) {
        if (e.phase == TickEvent.Phase.START) CargoClient.tick();
    }

    private static void dessin(RenderLevelStageEvent e) {
        if (CargoClient.trajet() == null) return;
        ModeleCargo m = CargoClient.modele();
        if (m == null) return;
        try {
            if (e.getStage() == RenderLevelStageEvent.Stage.AFTER_SKY) {
                m.avancer();
                CargoRendu.plein(e.getPoseStack(), e.getProjectionMatrix(), e.getCamera(), e.getFrustum(), e.getPartialTick());
            } else if (e.getStage() == RenderLevelStageEvent.Stage.AFTER_ENTITIES) {
                CargoRendu.trous(e.getPoseStack(), e.getProjectionMatrix());
            } else if (e.getStage() == RenderLevelStageEvent.Stage.AFTER_TRANSLUCENT_BLOCKS) {
                CargoRendu.vitres(e.getPoseStack(), e.getProjectionMatrix());
                Trajet t = CargoClient.trajet();
                if (t != null && CargoClient.visible() && m.pret()) Sillage.dessiner(e.getPoseStack(), e.getCamera(), t, CargoClient.temps(e.getPartialTick()), CargoRendu.distance);
            }
        } catch (RuntimeException ex) {
            CargoClient.panne(ex);
        }
    }
}
