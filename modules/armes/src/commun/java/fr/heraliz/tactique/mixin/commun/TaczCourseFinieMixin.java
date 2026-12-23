package fr.heraliz.tactique.mixin.commun;

import com.llamalad7.mixinextras.injector.ModifyExpressionValue;
import com.tacz.guns.entity.shooter.LivingEntityShoot;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;

/**
 * Tirer en courant (23/12) : un tir est refusé « en course » seulement si le joueur court encore. TaCZ le refusait aussi
 * pendant que son minuteur redescendait, tick par tick : un tir envoyé au bon moment mais arrivé quelques ms trop tôt
 * (réseau, phase des ticks) partait à blanc. Le temps pour relever l'arme est maintenant compté par le jeu du joueur
 * (client.tir.TirEnCourant), qui envoie toujours l'arrêt de la course avant le tir.
 * <p>
 * Cible : LivingEntityShoot.shoot(Supplier, Supplier, long, float, boolean) de TaCZ 1.1.8, seule lecture de sprintTimeS.
 * Noms de TaCZ : remap = false. require = 0 : si TaCZ change, sa règle reste.
 */
@Mixin(value = LivingEntityShoot.class, remap = false)
public abstract class TaczCourseFinieMixin {
   @Shadow
   @Final
   private LivingEntity shooter;

   @ModifyExpressionValue(
      method = "shoot(Ljava/util/function/Supplier;Ljava/util/function/Supplier;JFZ)Lcom/tacz/guns/api/entity/ShootResult;",
      at = @At(value = "FIELD", target = "Lcom/tacz/guns/entity/shooter/ShooterDataHolder;sprintTimeS:F"),
      require = 0,
      remap = false
   )
   private float heraliz$courseFinie(float reste) {
      return this.shooter.isSprinting() && !this.shooter.isCrouching() ? reste : 0.0F;
   }
}
