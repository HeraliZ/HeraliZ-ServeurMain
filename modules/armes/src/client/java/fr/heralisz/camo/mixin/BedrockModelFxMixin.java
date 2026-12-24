package fr.heralisz.camo.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.tacz.guns.client.model.BedrockAmmoModel;
import com.tacz.guns.client.model.bedrock.BedrockModel;
import com.tacz.guns.client.model.bedrock.BedrockPart;
import fr.heralisz.camo.client.CamoFx;
import fr.heralisz.camo.client.IconesArmes;
import fr.heralisz.camo.client.maillage.Maillages;
import fr.heralisz.camo.decor.client.DecorRender;
import java.util.Collections;
import java.util.Iterator;
import java.util.List;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.world.item.ItemDisplayContext;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Dessin d'un modèle TaCZ : par le maillage gardé quand c'est possible ({@link Maillages}, 24/12), sinon par TaCZ ; effets 3D des
 * camos (CamoFx) : relevé de l'arme au moment de son dessin, puis dessin des effets juste après.
 */
@Mixin(value = BedrockModel.class, remap = false)
public abstract class BedrockModelFxMixin {
   private static final String RENDER =
      "render(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/world/item/ItemDisplayContext;Lnet/minecraft/client/renderer/RenderType;IIFFFF)V";

   /** Ce dessin-ci se fait par le maillage gardé : TaCZ n'envoie aucun sommet. */
   @Unique
   private boolean heralisz$garde;

   @Inject(method = RENDER, at = @At("HEAD"))
   private void heralisz$fxContext(PoseStack pose, ItemDisplayContext ctx, RenderType type, int light, int overlay, float r, float g, float b, float a,
                                   CallbackInfo ci) {
      CamoFx.context(ctx, light, pose.last().pose());
      DecorRender.etranger((Object) this instanceof BedrockAmmoModel);
   }

   @Redirect(method = RENDER, at = @At(value = "INVOKE", remap = true,
      target = "Lnet/minecraft/client/renderer/MultiBufferSource$BufferSource;getBuffer(Lnet/minecraft/client/renderer/RenderType;)Lcom/mojang/blaze3d/vertex/VertexConsumer;"))
   private VertexConsumer heralisz$fxBuffer(MultiBufferSource.BufferSource source, RenderType type, PoseStack pose, ItemDisplayContext ctx, RenderType rendu,
                                            int light, int overlay, float r, float g, float b, float a) {
      this.heralisz$garde = false;
      // cadrage d'une icône 3D d'inventaire : les sommets sont relevés, rien n'est dessiné
      VertexConsumer cadre = IconesArmes.cadre();
      if (cadre != null) return cadre;
      VertexConsumer garde = Maillages.commencer((BedrockModel) (Object) this, source, type, pose, ctx, light, overlay, r, g, b, a);
      if (garde != null) {
         this.heralisz$garde = true;
         CamoFx.garde(type);
         return garde;
      }
      return CamoFx.begin(source.getBuffer(type), type);
   }

   /** Pièces du modèle : aucune s'il est gardé ({@link Maillages#commencer} les a déjà parcourues). */
   @Redirect(method = RENDER, at = @At(value = "INVOKE", target = "Ljava/util/List;iterator()Ljava/util/Iterator;", ordinal = 0))
   private Iterator<BedrockPart> heralisz$pieces(List<BedrockPart> pieces) {
      return this.heralisz$garde ? Collections.emptyIterator() : pieces.iterator();
   }

   @Redirect(method = RENDER, at = @At(value = "INVOKE", remap = true,
      target = "Lnet/minecraft/client/renderer/MultiBufferSource$BufferSource;endBatch(Lnet/minecraft/client/renderer/RenderType;)V"))
   private void heralisz$envoi(MultiBufferSource.BufferSource source, RenderType type, PoseStack pose, ItemDisplayContext ctx, RenderType rendu,
                               int light, int overlay, float r, float g, float b, float a) {
      if (this.heralisz$garde) {
         this.heralisz$garde = false;
         Maillages.envoyer((BedrockModel) (Object) this, source, type, pose, ctx, light, overlay, r, g, b, a);
      } else {
         source.endBatch(type);
      }
   }

   @Inject(method = RENDER, at = @At(value = "INVOKE",
      target = "Lcom/tacz/guns/compat/oculus/OculusCompat;endBatch(Lnet/minecraft/client/renderer/MultiBufferSource$BufferSource;)Z"))
   private void heralisz$fxFreeze(CallbackInfo ci) {
      if (IconesArmes.cadre() == null) {
         CamoFx.freeze();
      }
   }

   @Inject(method = RENDER, at = @At("TAIL"))
   private void heralisz$fxDraw(CallbackInfo ci) {
      DecorRender.etranger(false);
      if (IconesArmes.cadre() == null) {
         CamoFx.end();
      }
   }
}
