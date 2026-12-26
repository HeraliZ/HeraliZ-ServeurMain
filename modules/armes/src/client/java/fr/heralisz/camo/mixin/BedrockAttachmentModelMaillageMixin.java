package fr.heralisz.camo.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import com.tacz.guns.client.model.BedrockAttachmentModel;
import com.tacz.guns.client.model.bedrock.BedrockModel;
import com.tacz.guns.client.model.bedrock.BedrockPart;
import fr.heralisz.camo.client.maillage.Maillages;
import java.util.List;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.world.item.ItemDisplayContext;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Pièces de lunette que TaCZ dessine à part (corps, anneau, verre) : par la carte graphique aussi, dans le même état (pochoir). */
@Mixin(value = BedrockAttachmentModel.class, remap = false)
public abstract class BedrockAttachmentModelMaillageMixin {
   @Inject(method = "renderTempPart", at = @At("HEAD"), cancellable = true)
   private void heralisz$piece(PoseStack pile, ItemDisplayContext ctx, RenderType type, int lumiere, int superposition, List<BedrockPart> chemin, CallbackInfo ci) {
      if (Maillages.piece((BedrockModel) (Object) this, chemin, type, pile, ctx, lumiere, superposition)) {
         ci.cancel();
      }
   }
}
