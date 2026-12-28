package fr.heralisz.utils.serveur.mixin;

import com.tacz.guns.entity.EntityKineticBullet;
import com.tacz.guns.util.TacHitResult;
import fr.heralisz.utils.zombies.DemembrementServeur;
import fr.heralisz.utils.zombies.ZombieSurvie;
import fr.heralisz.utils.zombies.animaux.AnimalZombie;
import fr.heralisz.utils.zombies.animaux.DemembrementAnimaux;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Où une balle de TaCZ touche un zombie HeraliZ (28/12, démembrement). L'événement de TaCZ ({@code EntityHurtByGunEvent}) dit qui
 * est touché, pas où : le trajet de la balle n'existe qu'un cran plus tôt, dans cet appel, qui fabrique l'événement juste après.
 * On le note ici, {@link DemembrementServeur} le relit dans l'événement pour trouver le morceau. Même chose pour un animal zombie
 * ({@link DemembrementAnimaux}).
 * <p>
 * Cible : EntityKineticBullet.onHitEntity de TaCZ 1.1.8 (côté serveur) ; noms de TaCZ : remap = false. require = 0 : si TaCZ
 * change, rien ne plante, le morceau est tiré au sort dans la tête ou le torse d'après ce que dit TaCZ.
 */
@Mixin(value = EntityKineticBullet.class, remap = false)
public abstract class TaczImpactZombieMixin {
    @Inject(method = "onHitEntity(Lcom/tacz/guns/util/TacHitResult;Lnet/minecraft/world/phys/Vec3;Lnet/minecraft/world/phys/Vec3;)V",
            at = @At("HEAD"), require = 0)
    private void heraliszUtils$impactZombie(TacHitResult touche, Vec3 de, Vec3 a, CallbackInfo ci) {
        if (touche.getEntity() instanceof ZombieSurvie z) DemembrementServeur.impact(z, de, a);
        else if (touche.getEntity() instanceof AnimalZombie b) DemembrementAnimaux.impact(b, de, a);
    }
}
