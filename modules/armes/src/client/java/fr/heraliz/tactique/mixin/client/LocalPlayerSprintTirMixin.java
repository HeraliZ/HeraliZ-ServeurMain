package fr.heraliz.tactique.mixin.client;

import com.tacz.guns.api.item.IGun;
import com.tacz.guns.client.gameplay.LocalPlayerDataHolder;
import com.tacz.guns.client.gameplay.LocalPlayerSprint;
import fr.heraliz.tactique.client.couteaux.CouteauxClient;
import fr.heraliz.tactique.client.tir.TirEnCourant;
import net.minecraft.client.player.LocalPlayer;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Tirer en courant (23/12, {@link TirEnCourant}) :
 * <ul>
 *    <li>la course ne reprend pas entre deux clics. TaCZ la coupe seulement tant que la touche de tir est enfoncée
 *    ({@code stopSprint}, remis à faux à chaque tick par ShootKey) ; couteaux : inchangé ;</li>
 *    <li>viser coupe la course tout de suite. TaCZ attendait que le serveur renvoie « ce joueur vise » (un
 *    aller-retour), alors que le serveur coupe déjà la course dès qu'il reçoit la visée.</li>
 * </ul>
 * Noms de TaCZ (non obfusqués) : remap = false. require = 0 : si TaCZ change, la course reste celle de TaCZ.
 */
@Mixin(value = LocalPlayerSprint.class, remap = false)
public abstract class LocalPlayerSprintTirMixin {
   @Shadow
   public static boolean stopSprint;
   @Shadow
   @Final
   private LocalPlayerDataHolder data;
   @Shadow
   @Final
   private LocalPlayer player;

   @Inject(method = "getProcessedSprintStatus(Z)Z", at = @At("HEAD"), cancellable = true, require = 0)
   private void heraliz$pasDeCourse(boolean courir, CallbackInfoReturnable<Boolean> cir) {
      TirEnCourant.suivreToucheCourse();
      boolean apresUnTir = !CouteauxClient.couteauEnMain(this.player) && TirEnCourant.courseRetenue(stopSprint);
      if (apresUnTir || this.data.clientIsAiming && IGun.mainHandHoldGun(this.player)) {
         cir.setReturnValue(false);
      }
   }
}
