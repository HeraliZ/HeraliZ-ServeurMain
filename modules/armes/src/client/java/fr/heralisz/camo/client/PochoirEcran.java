package fr.heralisz.camo.client;

import com.mojang.blaze3d.pipeline.RenderTarget;
import fr.heralisz.camo.HeraliszCamo;
import net.minecraft.client.Minecraft;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Pochoir de l'écran (découpe des lunettes et des viseurs de TaCZ) ajouté dès l'entrée dans le monde. TaCZ l'ajoute au premier
 * viseur dessiné (RenderHelper.enableItemEntityStencilTest), en plein milieu de l'image : l'écran du jeu est alors refait à
 * neuf et tout ce qui était déjà dessiné est perdu, soit une image noire, une fois par partie, au premier viseur vu. Ici, c'est
 * fait à la fin d'un tick, avant que l'image suivante ne commence ; ensuite plus rien (le jeu garde le pochoir).
 */
@Mod.EventBusSubscriber(modid = HeraliszCamo.MODID, value = Dist.CLIENT)
public final class PochoirEcran {
   private PochoirEcran() {}

   @SubscribeEvent
   public static void onClientTick(TickEvent.ClientTickEvent event) {
      if (event.phase != TickEvent.Phase.END) return;
      Minecraft mc = Minecraft.getInstance();
      if (mc.level == null) return;
      RenderTarget ecran = mc.getMainRenderTarget();
      if (!ecran.isStencilEnabled()) ecran.enableStencil();
   }
}
