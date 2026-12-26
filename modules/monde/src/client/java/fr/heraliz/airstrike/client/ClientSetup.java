package fr.heraliz.airstrike.client;

import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import fr.heraliz.airstrike.client.fx.NueeRendu;
import fr.heraliz.airstrike.client.gpu.Aeronef;
import fr.heraliz.airstrike.client.gpu.DemiEcran;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.client.event.RegisterShadersEvent;
import java.io.IOException;
import fr.heraliz.airstrike.AirstrikeMod;
import fr.heraliz.airstrike.client.hud.DesignatorHud;
import fr.heraliz.airstrike.client.model.ModModels;
import fr.heraliz.airstrike.client.particle.BigSmokeParticle;
import fr.heraliz.airstrike.client.particle.FireballParticle;
import fr.heraliz.airstrike.client.particle.ShockwaveParticle;
import fr.heraliz.airstrike.client.particle.SparkParticle;
import fr.heraliz.airstrike.client.render.HelicopterRenderer;
import fr.heraliz.airstrike.client.render.HelicopterWreckRenderer;
import fr.heraliz.airstrike.client.render.SupplyCrateRenderer;
import fr.heraliz.airstrike.registry.ModEntities;
import fr.heraliz.airstrike.registry.ModParticles;
import net.minecraft.client.renderer.entity.NoopRenderer;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.EntityRenderersEvent;
import net.minecraftforge.client.event.RegisterClientReloadListenersEvent;
import net.minecraftforge.client.event.RegisterGuiOverlaysEvent;
import net.minecraftforge.client.event.RegisterKeyMappingsEvent;
import net.minecraftforge.client.event.RegisterParticleProvidersEvent;
import net.minecraftforge.client.gui.overlay.VanillaGuiOverlay;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/** Mod bus client registrations. */
@Mod.EventBusSubscriber(modid = AirstrikeMod.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class ClientSetup {
    private ClientSetup() {
    }

    @SubscribeEvent
    public static void onRenderers(EntityRenderersEvent.RegisterRenderers event) {
        event.registerEntityRenderer(ModEntities.EFFECT_CLOUD.get(), NoopRenderer::new);
        event.registerEntityRenderer(ModEntities.SUPPLY_CRATE.get(), SupplyCrateRenderer::new);
        event.registerEntityRenderer(ModEntities.HELICOPTER.get(), HelicopterRenderer::new);
        event.registerEntityRenderer(ModEntities.HELICOPTER_WRECK.get(), HelicopterWreckRenderer::new);
    }

    @SubscribeEvent
    public static void onParticles(RegisterParticleProvidersEvent event) {
        event.registerSpriteSet(ModParticles.FIREBALL.get(), FireballParticle.Provider::new);
        event.registerSpriteSet(ModParticles.SPARK.get(), SparkParticle.Provider::new);
        event.registerSpriteSet(ModParticles.SHOCKWAVE.get(), ShockwaveParticle.Provider::new);
        event.registerSpriteSet(ModParticles.SMOKE.get(), BigSmokeParticle.Provider::new);
    }

    @SubscribeEvent
    public static void onKeys(RegisterKeyMappingsEvent event) {
        event.register(DesignatorClient.CYCLE_KEY);
    }

    @SubscribeEvent
    public static void onOverlays(RegisterGuiOverlaysEvent event) {
        event.registerBelow(VanillaGuiOverlay.HOTBAR.id(), "binoculars", DesignatorHud::render);
        event.registerAbove(VanillaGuiOverlay.HOTBAR.id(), "strike_toast", DesignatorHud::renderToast);
    }

    /** Programmes de dessin (26/12) : appareils, épaves et munitions ; particules. L'un manque : l'ancien dessin reprend sa place. */
    @SubscribeEvent
    public static void onShaders(RegisterShadersEvent event) {
        try {
            event.registerShader(new ShaderInstance(event.getResourceProvider(), new ResourceLocation(AirstrikeMod.MODID, "aeronef"), DefaultVertexFormat.POSITION_TEX_COLOR_NORMAL),
                    Aeronef::programme);
        } catch (IOException e) {
            Aeronef.programme(null);
            AirstrikeMod.LOGGER.error("Programme de dessin des appareils illisible : ancien dessin", e);
        }
        try {
            // le format déclaré ici donne sa place à chaque attribut (le fichier json n'y change rien) : le même que celui des sommets envoyés, sinon tout
            // est décalé sans aucune erreur (fumée blanche du 26/12). Contrôle : outils/aeronefs/effets_apercu.py lance le vrai programme
            event.registerShader(new ShaderInstance(event.getResourceProvider(), new ResourceLocation(AirstrikeMod.MODID, "nuee"), DefaultVertexFormat.NEW_ENTITY), NueeRendu::programme);
        } catch (IOException e) {
            NueeRendu.programme(null);
            AirstrikeMod.LOGGER.error("Programme de dessin des effets illisible : anciennes particules", e);
        }
        try {
            event.registerShader(new ShaderInstance(event.getResourceProvider(), new ResourceLocation(AirstrikeMod.MODID, "demi_profondeur"), DefaultVertexFormat.POSITION), s -> DemiEcran.programmes(s, null));
            event.registerShader(new ShaderInstance(event.getResourceProvider(), new ResourceLocation(AirstrikeMod.MODID, "demi_pose"), DefaultVertexFormat.POSITION), s -> DemiEcran.programmes(null, s));
        } catch (IOException e) {
            AirstrikeMod.LOGGER.error("Programmes de la fumée en demi-taille illisibles : dessin normal", e);
        }
    }

    @SubscribeEvent
    public static void onReloadListeners(RegisterClientReloadListenersEvent event) {
        event.registerReloadListener(new ModModels.Chargement());
    }
}
