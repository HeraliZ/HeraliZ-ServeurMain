package fr.heraliz.tactique.mixin.client;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.tacz.guns.api.client.gameplay.IClientPlayerGunOperator;
import com.tacz.guns.api.entity.ShootResult;
import com.tacz.guns.client.input.ShootKey;
import fr.heraliz.tactique.client.tir.TirEnCourant;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;

/**
 * Tirer en courant (23/12, {@link TirEnCourant}) : un clic fait pendant que l'arme se relève n'est plus perdu. TaCZ
 * redemande le tir à chaque tick tant que la touche est enfoncée ; ici, la demande continue un court moment après un clic
 * trop bref, jusqu'à ce que le tir parte. Cible : ShootKey.autoShoot de TaCZ 1.1.8 (fin de chaque tick du joueur).
 * Noms de TaCZ (non obfusqués) : remap = false. require = 0 : si TaCZ change, la touche reste celle de TaCZ.
 */
@Mixin(value = ShootKey.class, remap = false)
public abstract class ShootKeyCourseMixin {
   @WrapOperation(
      method = "autoShoot(Lnet/minecraftforge/event/TickEvent$ClientTickEvent;)V",
      at = @At(value = "INVOKE", target = "Lcom/tacz/guns/api/client/gameplay/IClientPlayerGunOperator;chargeShoot(Z)Z"),
      require = 0,
      remap = false
   )
   private static boolean heraliz$clicGarde(IClientPlayerGunOperator tireur, boolean touche, Operation<Boolean> original) {
      return original.call(tireur, TirEnCourant.demande(touche));
   }

   @WrapOperation(
      method = "autoShoot(Lnet/minecraftforge/event/TickEvent$ClientTickEvent;)V",
      at = @At(value = "INVOKE", target = "Lcom/tacz/guns/api/client/gameplay/IClientPlayerGunOperator;shoot()Lcom/tacz/guns/api/entity/ShootResult;"),
      require = 0,
      remap = false
   )
   private static ShootResult heraliz$suivreLeTir(IClientPlayerGunOperator tireur, Operation<ShootResult> original) {
      TirEnCourant.avantLeTir();
      ShootResult r = original.call(tireur);
      TirEnCourant.resultat(r);
      return r;
   }
}
