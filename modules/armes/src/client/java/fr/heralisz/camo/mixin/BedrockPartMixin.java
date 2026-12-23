package fr.heralisz.camo.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import com.tacz.guns.client.model.bedrock.BedrockPart;
import fr.heralisz.camo.decor.client.DecorRender;
import net.minecraft.world.item.ItemDisplayContext;
import org.joml.Quaternionf;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Pièces des modèles TaCZ : relève la matrice et les cubes de chaque pièce dessinée (stickers, StatTrack), et pose chaque pièce
 * sans calcul inutile. Une arme compte 100 à 700 pièces, posées à chaque image et pour chaque arme visible.
 */
@Mixin(value = BedrockPart.class, remap = false)
public abstract class BedrockPartMixin {
   @Shadow public float x, y, z, xRot, yRot, zRot, offsetX, offsetY, offsetZ, xScale, yScale, zScale;
   @Shadow public Quaternionf additionalQuaternion;
   /** Rotation réutilisée : les modèles ne se dessinent que sur le fil d'affichage. */
   @Unique
   private static final Quaternionf HERALISZ$ROTATION = new Quaternionf();

   /**
    * Même pose que TaCZ (déplacement, puis rotations Z, Y, X, puis rotation et échelle ajoutées par les animations), sans créer
    * un quaternion par axe ni multiplier par une rotation nulle et une échelle de 1 : c'est le cas de presque toutes les pièces.
    * @author HeraliZ
    * @reason TaCZ crée jusqu'à 3 quaternions par pièce et recalcule 2 fois ses matrices pour rien
    */
   @Overwrite
   public void translateAndRotateAndScale(PoseStack poseStack) {
      poseStack.translate(this.offsetX + this.x / 16.0F, this.offsetY + this.y / 16.0F, this.offsetZ + this.z / 16.0F);
      if (this.zRot != 0.0F || this.yRot != 0.0F || this.xRot != 0.0F) {
         poseStack.mulPose(HERALISZ$ROTATION.rotationZYX(this.zRot, this.yRot, this.xRot));
      }
      Quaternionf q = this.additionalQuaternion;
      if (q.x != 0.0F || q.y != 0.0F || q.z != 0.0F || q.w != 1.0F) {
         poseStack.mulPose(q);
      }
      if (this.xScale != 1.0F || this.yScale != 1.0F || this.zScale != 1.0F) {
         poseStack.scale(this.xScale, this.yScale, this.zScale);
      }
   }

   @Inject(method = "render(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/world/item/ItemDisplayContext;Lcom/mojang/blaze3d/vertex/VertexConsumer;IIFFFF)V",
      at = @At(value = "INVOKE",
         target = "Lcom/tacz/guns/client/model/bedrock/BedrockPart;compile(Lcom/mojang/blaze3d/vertex/PoseStack$Pose;Lcom/mojang/blaze3d/vertex/VertexConsumer;IIFFFF)V"))
   private void heralisz$decorPart(PoseStack poseStack, ItemDisplayContext ctx, VertexConsumer consumer, int light, int overlay, float r, float g, float b, float a,
                                   CallbackInfo ci) {
      DecorRender.onPart((BedrockPart) (Object) this, poseStack);
   }

   @Inject(method = "render(Lcom/mojang/blaze3d/vertex/PoseStack;Lnet/minecraft/world/item/ItemDisplayContext;Lcom/mojang/blaze3d/vertex/VertexConsumer;IIFFFF)V",
      at = @At("RETURN"))
   private void heralisz$decorPartEnd(PoseStack poseStack, ItemDisplayContext ctx, VertexConsumer consumer, int light, int overlay, float r, float g, float b, float a,
                                      CallbackInfo ci) {
      DecorRender.onPartEnd((BedrockPart) (Object) this);
   }
}
