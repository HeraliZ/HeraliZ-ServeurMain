package fr.heralisz.camo.mixin;

import com.tacz.guns.client.model.BedrockAnimatedModel;
import com.tacz.guns.client.model.IFunctionalRenderer;
import com.tacz.guns.client.model.bedrock.BedrockPart;
import fr.heralisz.camo.client.maillage.Maillages;
import java.util.function.Function;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Une pièce reçoit un rendu spécial après coup : le maillage du modèle, qui a pu l'écarter, est refait. */
@Mixin(value = BedrockAnimatedModel.class, remap = false)
public abstract class BedrockAnimatedModelMaillageMixin {
   @Inject(method = "setFunctionalRenderer", at = @At("RETURN"))
   private void heralisz$refaire(String piece, Function<BedrockPart, IFunctionalRenderer> fonction, CallbackInfo ci) {
      ((Maillages.Porteur) this).heralisz$suivre(null);
   }
}
