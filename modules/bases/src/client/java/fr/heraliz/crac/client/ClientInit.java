package fr.heraliz.crac.client;

import fr.heraliz.crac.block.CoffreBlock;
import fr.heraliz.crac.block.entity.ClaimBlockEntity;
import fr.heraliz.crac.client.render.CoffreRendu;
import fr.heraliz.crac.client.ui.CoffreScreen;
import java.util.List;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.registries.RegistryObject;
import fr.heraliz.crac.client.render.C4Renderer;
import fr.heraliz.crac.client.render.CoeurClanRendu;
import fr.heraliz.crac.client.render.EcranArmoireRendu;
import fr.heraliz.crac.client.render.ExplosiveChargeRenderer;
import fr.heraliz.crac.client.ui.ClaimUpkeepScreen;
import fr.heraliz.crac.registry.ModBlockEntities;
import fr.heraliz.crac.registry.ModBlocks;
import fr.heraliz.crac.registry.ModEntities;
import fr.heraliz.crac.registry.ModMenus;
import fr.heraliz.crac.registry.ModParticles;
import net.minecraft.client.gui.screens.MenuScreens;
import net.minecraft.client.renderer.ItemBlockRenderTypes;
import net.minecraft.client.renderer.RenderType;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;
import net.minecraftforge.client.event.ModelEvent;
import net.minecraftforge.client.event.RegisterParticleProvidersEvent;
import net.minecraftforge.client.event.EntityRenderersEvent.RegisterRenderers;
import net.minecraftforge.client.event.RegisterColorHandlersEvent.Block;
import net.minecraftforge.client.event.RegisterColorHandlersEvent.Item;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod.EventBusSubscriber;
import net.minecraftforge.fml.common.Mod.EventBusSubscriber.Bus;

@OnlyIn(Dist.CLIENT)
@EventBusSubscriber(
    modid = "crac",
    value = {Dist.CLIENT},
    bus = Bus.MOD
)
public class ClientInit {
    public static void init() {
        // PlacableGhostRenderer subscribes itself (@EventBusSubscriber)
        MinecraftForge.EVENT_BUS.register(RaidBlockOverlay.class);
        ItemBlockRenderTypes.setRenderLayer(ModBlocks.METAL_CRATE.get(), RenderType.cutoutMipped());
        ItemBlockRenderTypes.setRenderLayer(ModBlocks.CLAIM_BLOCK.get(), RenderType.cutout());
        ItemBlockRenderTypes.setRenderLayer(ModBlocks.COEUR_CLAN.get(), RenderType.cutout());
        ItemBlockRenderTypes.setRenderLayer(ModBlocks.ECHELLE.get(), RenderType.cutout());
        for (var coffre : COFFRES) {
            ItemBlockRenderTypes.setRenderLayer(coffre.get(), RenderType.cutout());
        }
        MenuScreens.register(ModMenus.CLAIM_UPKEEP.get(), ClaimUpkeepScreen::new);
        MenuScreens.register(ModMenus.COFFRE.get(), CoffreScreen::new);
        MenuScreens.register(fr.heraliz.crac.terrains.MeubleMenu.TYPE.get(), fr.heraliz.crac.terrains.EcranMeuble::new);
    }

    /** Coffres par rareté (27/10). */
    private static final List<RegistryObject<CoffreBlock>> COFFRES = List.of(ModBlocks.MALLE_CHANTIER, ModBlocks.CASIER_METALLIQUE,
        ModBlocks.CAISSE_ARMES, ModBlocks.COFFRE_FORT);

    @SubscribeEvent
    public static void onRegisterBlockColors(Block event) {
        event.register(
            (state, level, pos, tintIndex) -> tintIndex == 0 && level != null && pos != null && level.getBlockEntity(pos) instanceof ClaimBlockEntity cbe
                ? cbe.getColor()
                : 16777215,
            ModBlocks.CLAIM_BLOCK.get()
        );
        // 24/12 (nouvelle île) : la couche de sol restée dans une case de base (StructureBlockEntity#sol) garde sa teinte
        // (l'herbe prend la couleur du lieu) ; les pièces elles-mêmes ne sont jamais teintées
        event.register(
            (state, level, pos, tintIndex) -> level != null && pos != null
                && level.getBlockEntity(pos) instanceof fr.heraliz.crac.build.world.StructureBlockEntity be && be.sol() != null
                ? net.minecraft.client.Minecraft.getInstance().getBlockColors().getColor(be.solVisible() != null ? be.solVisible() : be.sol(), level, pos, tintIndex)
                : -1,
            ModBlocks.STRUCTURE.get()
        );
    }

    @SubscribeEvent
    public static void onRegisterItemColors(Item event) {
        event.register((stack, tintIndex) -> 16777215, ModBlocks.CLAIM_BLOCK.get());
    }

    @SubscribeEvent
    public static void onRegisterParticles(RegisterParticleProvidersEvent event) {
        event.registerSpriteSet(ModParticles.SHEET_METAL_SPARK.get(), SparkParticle.Provider::new);
    }

    @SubscribeEvent
    public static void onRegisterRenderers(RegisterRenderers event) {
        event.registerEntityRenderer(ModEntities.C4.get(), C4Renderer::new);
        event.registerEntityRenderer(ModEntities.EXPLOSIVE_CHARGE.get(), ExplosiveChargeRenderer::new);
        event.registerBlockEntityRenderer(ModBlockEntities.CLAIM_BLOCK.get(), EcranArmoireRendu::new);
        event.registerBlockEntityRenderer(ModBlockEntities.COEUR_CLAN.get(), CoeurClanRendu::new);
        event.registerBlockEntityRenderer(ModBlockEntities.COFFRE.get(), CoffreRendu::new);
        // échelle de raid dessinée à sa vraie place, n'importe quel angle (pose libre, 05/11)
        event.registerBlockEntityRenderer(ModBlockEntities.ECHELLE.get(), fr.heraliz.crac.client.render.EchelleRendu::new);
    }

    /** Modèles dessinés à part (03/11 : plus ceux du cœur de clan, devenu un modèle fixe de bloc). */
    @SubscribeEvent
    public static void onRegisterModels(ModelEvent.RegisterAdditional event) {
        // pièces mobiles des coffres par rareté (couvercle, porte, volant), dessinées pendant l'ouverture
        for (ResourceLocation rl : CoffreRendu.modeles("malle_chantier", "casier_metallique", "caisse_armes", "coffre_fort")) {
            event.register(rl);
        }
    }
}
