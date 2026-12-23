package fr.heraliz.tactique.mixin.client;

import com.tacz.guns.client.gameplay.LocalPlayerReload;
import fr.heraliz.tactique.client.tir.TirEnCourant;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Recharger en avançant (23/12, {@link TirEnCourant}) : avec la touche de course tenue, ou « Sprint en un appui », Minecraft
 * redemande la course à chaque tick et TaCZ annulait la recharge à chaque fois (LocalPlayerMixin.swapSprintStatus). Les
 * armes à chargeur l'ignorent ; les fusils à pompe rechargés cartouche par cartouche (M870, M870 tactique, Stakeout)
 * s'arrêtaient avant la première. Tirer (LocalPlayerMixin.shoot, l'autre appel) ou appuyer de nouveau sur la touche de
 * course annule toujours la recharge. Noms de TaCZ (non obfusqués) : remap = false. require = 0 : si TaCZ change, sa règle
 * reste.
 */
@Mixin(value = LocalPlayerReload.class, remap = false)
public abstract class LocalPlayerReloadCourseMixin {
   @Inject(method = "cancelReload()V", at = @At("HEAD"), cancellable = true, require = 0)
   private void heraliz$garderLaRecharge(CallbackInfo ci) {
      if (!TirEnCourant.annulationVoulue()) {
         ci.cancel();
      }
   }
}
