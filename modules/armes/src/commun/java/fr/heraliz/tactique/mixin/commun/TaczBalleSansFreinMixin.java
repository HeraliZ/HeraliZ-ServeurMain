package fr.heraliz.tactique.mixin.commun;

import com.tacz.guns.entity.EntityKineticBullet;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import org.apache.commons.lang3.tuple.Pair;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Balle sans recul : elle ne freine plus le joueur touché (23/12, « le PvP ultra fluide »).
 * <p>
 * À chaque dégât, Minecraft renvoie sa vitesse à la victime ({@code markHurt}). Pour un joueur, le serveur ne connaît que
 * la vitesse verticale d'il y a un aller-retour, et presque aucune vitesse horizontale : chaque balle, même sans recul
 * (109 de nos 129 armes), arrêtait net le coureur (0,34 bloc perdu au sol, environ 1,1 en l'air) et relançait son saut
 * (jusqu'à 1 bloc plus haut à 120 ms de ping). Ici, pour une balle dont l'arme n'a pas de recul, la marque posée par les
 * dégâts est retirée : aucune vitesse n'est renvoyée. Dégâts, son, écran rouge : inchangés. Les armes qui repoussent
 * (fusils à pompe, M82...) repoussent comme avant, les explosions aussi, et les créatures ne sont pas concernées.
 * <p>
 * Cible : EntityKineticBullet.tacAttackEntity de TaCZ 1.1.8 (les deux parts de dégâts d'une balle, côté serveur). Noms de
 * TaCZ : remap = false. require = 0 : si TaCZ change, les balles freinent comme avant, rien ne plante.
 */
@Mixin(value = EntityKineticBullet.class, remap = false)
public abstract class TaczBalleSansFreinMixin {
   @Shadow
   private float knockback;
   /** Vitesse déjà à renvoyer avant cette balle (explosion, plongeon du même tick) : gardée. */
   @Unique
   private boolean heraliz$aRenvoyer;

   @Inject(method = "tacAttackEntity", at = @At("HEAD"), require = 0)
   private void heraliz$avantDegats(EntityKineticBullet.MaybeMultipartEntity cible, float degats,
                                    Pair<DamageSource, DamageSource> sources, CallbackInfo ci) {
      this.heraliz$aRenvoyer = cible.core().hurtMarked;
   }

   @Inject(method = "tacAttackEntity", at = @At("RETURN"), require = 0)
   private void heraliz$apresDegats(EntityKineticBullet.MaybeMultipartEntity cible, float degats,
                                    Pair<DamageSource, DamageSource> sources, CallbackInfo ci) {
      if (this.knockback <= 0.0F && cible.core() instanceof ServerPlayer joueur) {
         joueur.hurtMarked = this.heraliz$aRenvoyer;
      }
   }
}
