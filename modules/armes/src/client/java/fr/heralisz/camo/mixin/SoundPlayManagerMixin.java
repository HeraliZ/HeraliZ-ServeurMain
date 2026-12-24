package fr.heralisz.camo.mixin;

import com.tacz.guns.client.resource.GunDisplayInstance;
import com.tacz.guns.client.sound.SoundPlayManager;
import fr.heralisz.camo.client.GivreClient;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Le son d'inspection marque le vrai début d'une inspection (TaCZ l'a acceptée) : le Givre Vivant y bascule (22/11, GivreClient). */
@Mixin(value = SoundPlayManager.class, remap = false)
public abstract class SoundPlayManagerMixin {
   @Inject(method = "playInspectSound", at = @At("HEAD"))
   private static void heralisz$inspection(LivingEntity entity, GunDisplayInstance display, boolean noAmmo, CallbackInfo ci) {
      GivreClient.inspection(entity);
   }
}
