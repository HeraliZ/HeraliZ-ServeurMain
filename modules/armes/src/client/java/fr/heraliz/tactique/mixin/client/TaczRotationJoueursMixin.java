package fr.heraliz.tactique.mixin.client;

import com.tacz.guns.client.resource.GunDisplayInstance;
import com.tacz.guns.compat.playeranimator.PlayerAnimatorCompat;
import com.tacz.guns.compat.playeranimator.animation.AnimationManager;
import dev.kosmx.playerAnim.api.layered.ModifierLayer;
import dev.kosmx.playerAnim.minecraftApi.PlayerAnimationAccess;
import fr.heralisz.camo.client.maillage.Maillages;
import fr.heraliz.tactique.client.corps.FonduRotation;
import net.minecraft.client.player.AbstractClientPlayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * L'animation de rotation des joueurs armés n'est plus relancée à chaque image ({@link FonduRotation}, 24/12). Coupé avec le
 * dessin d'origine des armes ([affichage] dessin_armes = ORIGINE, ou /dessinarmes origine). Méthode propre à TaCZ :
 * remap = false ; sans effet si TaCZ change (require = 0).
 */
@Mixin(value = AnimationManager.class, remap = false)
public abstract class TaczRotationJoueursMixin {
   @Inject(method = "playRotationAnimation", at = @At("HEAD"), cancellable = true, require = 0)
   private static void heraliz$dejaLancee(AbstractClientPlayer joueur, GunDisplayInstance affichage, CallbackInfo ci) {
      if (!Maillages.origine() && PlayerAnimationAccess.getPlayerAssociatedData(joueur).get(PlayerAnimatorCompat.ROTATION_ANIMATION) instanceof ModifierLayer<?> couche
         && FonduRotation.inutile(couche, joueur.tickCount)) {
         ci.cancel();
      }
   }
}
