package fr.heraliz.noyau.serveur.allege;

import java.util.UUID;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Un joueur qui court ne renvoie plus sa vitesse à tout le monde sans arrêt (23/12, réseau).
 * <p>
 * TaCZ redit « il court » à chaque tick à tout joueur en course (LivingEntityMixin.onTickServerSide :
 * {@code setSprinting(getProcessedSprintStatus(isSprinting()))}). Minecraft retire alors le bonus de course et remet le même :
 * la vitesse est marquée « changée » et part 10 fois par seconde (125 octets) au joueur lui-même et à tous ceux qui le
 * voient, tant qu'il court. Banc de 100 bots du 23/12 : 3 800 à 4 000 paquets par seconde, 14 % de tout ce que le serveur
 * envoie. En plus, ces paquets arrivent en retard d'un aller-retour : le joueur qui vient de s'arrêter recevait encore
 * « tu cours ».
 * <p>
 * Ici : si le joueur court déjà et que son bonus est en place, il n'y a rien à refaire. Le début et la fin de la course
 * partent comme avant, une seule fois. Côté serveur seulement ; mixin non obligatoire : s'il ne s'applique pas, on revient
 * au comportement d'avant.
 */
@Mixin(LivingEntity.class)
public abstract class CourseSansRenvoiMixin extends Entity {
   @Shadow
   @Final
   private static UUID SPEED_MODIFIER_SPRINTING_UUID;

   protected CourseSansRenvoiMixin(EntityType<?> type, Level niveau) {
      super(type, niveau);
   }

   @Inject(method = "setSprinting", at = @At("HEAD"), cancellable = true)
   private void heraliz$dejaEnCourse(boolean course, CallbackInfo ci) {
      if (!course || !this.isSprinting() || this.level().isClientSide) {
         return;
      }
      AttributeInstance vitesse = ((LivingEntity) (Object) this).getAttribute(Attributes.MOVEMENT_SPEED);
      if (vitesse != null && vitesse.getModifier(SPEED_MODIFIER_SPRINTING_UUID) != null) {
         ci.cancel();
      }
   }
}
