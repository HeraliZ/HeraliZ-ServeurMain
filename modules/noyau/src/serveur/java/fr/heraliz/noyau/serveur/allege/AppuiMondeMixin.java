package fr.heraliz.noyau.serveur.allege;

import fr.heraliz.noyau.serveur.perf.Allege;
import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

import java.util.Optional;

/**
 * Changement de monde sans gel (23/12, audit avant l'ouverture). Minecraft retient le bloc sur lequel une entité est posée
 * ({@code mainSupportingBlockPos}) et ne l'oublie pas quand un joueur change de monde : au tick suivant,
 * {@code LivingEntity.baseTick} → {@code onChangedBlock} → {@code getOnPos} lit ce bloc aux coordonnées de l'ANCIEN monde
 * dans le NOUVEAU, où ce tronçon n'est jamais chargé. Le fil du serveur l'attendait derrière tous ceux de la vue du joueur :
 * 0,8 à 2,5 s de gel pour tout le monde à chaque retour au spawn (extraction, {@code /spawn}, fin de ClashWar ; 15 rapports
 * de blocage du 19/11 au 12/12, tous avec cette pile), alors que l'arrivée elle-même était prête.
 * <p>Ici : le bloc d'appui est oublié quand l'entité change de monde ; Minecraft le retrouve au premier déplacement, et lit
 * d'ici là le bloc sous les pieds (branche prévue par {@code getOnPos}). Rien d'autre ne change.</p>
 */
@Mixin(Entity.class)
public abstract class AppuiMondeMixin {
   @Shadow
   public Optional<BlockPos> mainSupportingBlockPos;

   @Inject(method = "setLevel", at = @At("HEAD"))
   private void heraliz$oublierAppui(Level monde, CallbackInfo ci) {
      Optional<BlockPos> appui = this.mainSupportingBlockPos;
      if (appui != null && appui.isPresent()) {
         this.mainSupportingBlockPos = Optional.empty();
         Allege.appuisOublies++;
      }
   }
}
