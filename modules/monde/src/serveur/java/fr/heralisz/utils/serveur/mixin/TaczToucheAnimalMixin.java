package fr.heralisz.utils.serveur.mixin;

import com.tacz.guns.entity.EntityKineticBullet;
import fr.heralisz.utils.zombies.animaux.AnimalZombie;
import fr.heralisz.utils.zombies.animaux.DemembrementAnimaux;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Une balle de TaCZ touche aussi ce qui dépasse d'un animal zombie (28/12). TaCZ ne connaît que la boîte du jeu, carrée et droite : la
 * tête d'un cerf, d'une vache ou d'un loup, en avant du corps, en sort presque entière. Pour un animal zombie, le trajet de la balle est
 * d'abord comparé à ses douze boîtes (tête, museau, cou, tronc, pattes), tournées comme lui : si elle en touche une, c'est là qu'elle
 * frappe, « tête » seulement si c'est la tête. Sinon TaCZ décide comme pour toute autre créature, avec la boîte du jeu (plus large que
 * l'animal : il reste aussi facile à toucher qu'un zombie, même en pleine course), et {@link DemembrementAnimaux} prend le morceau le
 * plus proche du trajet. Pour toute autre cible, rien ne change.
 * <p>
 * Cible : EntityUtil.getHitResult(Projectile, Entity, Vec3, Vec3) de TaCZ 1.1.8 (noms de TaCZ : remap = false). require = 0 : si TaCZ
 * change cette méthode, rien ne plante, la balle ne touche plus que la boîte du jeu.
 */
@Mixin(targets = "com.tacz.guns.util.EntityUtil", remap = false)
public abstract class TaczToucheAnimalMixin {
    @Inject(method = "getHitResult(Lnet/minecraft/world/entity/projectile/Projectile;Lnet/minecraft/world/entity/Entity;Lnet/minecraft/world/phys/Vec3;Lnet/minecraft/world/phys/Vec3;)Lcom/tacz/guns/entity/EntityKineticBullet$EntityResult;",
            at = @At("HEAD"), cancellable = true, require = 0)
    private static void heraliszUtils$toucheAnimal(Projectile balle, Entity cible, Vec3 de, Vec3 a, CallbackInfoReturnable<EntityKineticBullet.EntityResult> cir) {
        if (!(cible instanceof AnimalZombie z)) return;
        Vec3 ou = DemembrementAnimaux.trajet(z, de, a);
        if (ou != null) cir.setReturnValue(new EntityKineticBullet.EntityResult(cible, ou, DemembrementAnimaux.tete));
    }
}
