package fr.heraliz.tactique.mixin.client;

import com.llamalad7.mixinextras.injector.wrapoperation.Operation;
import com.llamalad7.mixinextras.injector.wrapoperation.WrapOperation;
import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.client.gameplay.LocalPlayerShoot;
import fr.heraliz.tactique.client.tir.TirEnCourant;
import net.minecraft.client.player.LocalPlayer;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;

/**
 * Tirer en courant (23/12, {@link TirEnCourant}) : le temps pour relever l'arme après la course est compté chez le joueur.
 * TaCZ attendait la valeur renvoyée par le serveur : un aller-retour de plus à chaque fois et, juste après s'être remis à
 * courir, des tirs joués mais refusés (la valeur n'était pas encore arrivée). Noms de TaCZ (non obfusqués) : remap = false.
 * require = 0 : si TaCZ change, sa valeur reste utilisée.
 */
@Mixin(value = LocalPlayerShoot.class, remap = false)
public abstract class LocalPlayerShootCourseMixin {
   @Shadow
   @Final
   private LocalPlayer player;

   @WrapOperation(
      method = "shoot()Lcom/tacz/guns/api/entity/ShootResult;",
      at = @At(value = "INVOKE", target = "Lcom/tacz/guns/api/entity/IGunOperator;getSynSprintTime()F"),
      require = 0,
      remap = false
   )
   private float heraliz$resteDeCourse(IGunOperator tireur, Operation<Float> original) {
      return TirEnCourant.reste(this.player);
   }
}
