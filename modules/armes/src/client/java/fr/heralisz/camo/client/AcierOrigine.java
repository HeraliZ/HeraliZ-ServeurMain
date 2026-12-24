package fr.heralisz.camo.client;

import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexFormat;
import com.mojang.logging.LogUtils;
import fr.heralisz.camo.HeraliszCamo;
import fr.heralisz.camo.client.maillage.Maillages;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RegisterShadersEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import javax.annotation.Nullable;
import java.io.IOException;
import java.util.HashMap;
import java.util.Map;

/**
 * Acier d'origine de nos lames (Kukri et Katana) quand elles n'ont pas de skin : même dessin que l'« entity cutout » de Minecraft,
 * plus le ciel et les environs qui se mirent dans le métal (programme acier_origine, dans le jar). L'éclat de chaque point
 * est écrit dans la transparence de la texture (1,0 : mat ; 0,5 : poli) : aucune texture ni carte en plus.
 * <p>
 * Seulement pour l'arme que le joueur a en main, vue par ses yeux (MeleeCamo) : les autres joueurs, le sol et les cadres
 * gardent le dessin ordinaire. Coupé avec le dessin d'origine des armes ({@code [affichage] dessin_armes = "ORIGINE"} ou
 * {@code /dessinarmes origine}) ; sans le programme (il ne se fabrique pas sur cette machine), la lame est dessinée comme avant.
 */
@Mod.EventBusSubscriber(modid = HeraliszCamo.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class AcierOrigine extends RenderType {
   private static final Map<ResourceLocation, RenderType> TYPES = new HashMap<>();
   @Nullable
   private static ShaderInstance programme;

   private AcierOrigine(String name, VertexFormat format, VertexFormat.Mode mode, int size, boolean crumbling, boolean sort, Runnable setup, Runnable clear) {
      super(name, format, mode, size, crumbling, sort, setup, clear);
   }

   @SubscribeEvent
   public static void onRegisterShaders(RegisterShadersEvent event) {
      programme = null;
      try {
         event.registerShader(new ShaderInstance(event.getResourceProvider(), new ResourceLocation(HeraliszCamo.MODID, "acier_origine"), DefaultVertexFormat.NEW_ENTITY),
            s -> programme = s);
      } catch (IOException | RuntimeException e) {
         LogUtils.getLogger().error("Programme de l'acier d'origine indisponible : lames dessinées sans reflet", e);
      }
   }

   /** Rendu de la lame avec cette texture ; {@code origine} si le programme manque ou si le dessin d'origine est demandé. */
   static RenderType rendu(ResourceLocation texture, RenderType origine) {
      if (programme == null || Maillages.origine()) {
         return origine;
      }
      return TYPES.computeIfAbsent(texture, t -> create("heraliz_acier_origine", DefaultVertexFormat.NEW_ENTITY, VertexFormat.Mode.QUADS, 256, true, false,
         CompositeState.builder()
            .setShaderState(new ShaderStateShard(() -> programme))
            .setTextureState(new TextureStateShard(t, false, false))
            .setTransparencyState(NO_TRANSPARENCY)
            .setLightmapState(LIGHTMAP)
            .setOverlayState(OVERLAY)
            .createCompositeState(true)));
   }
}
