package fr.heraliz.tactique.mixin.commun;

import com.tacz.guns.entity.EntityKineticBullet;
import com.tacz.guns.network.NetworkHandler;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.projectile.Projectile;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * « Touché » et « tué » par balle : dits au tireur et à la victime, plus à toute la carte (23/12, réseau).
 * <p>
 * TaCZ envoie ces deux messages (ServerMessageGunHurt et ServerMessageGunKill) à TOUS les joueurs du monde pour chaque
 * balle qui touche une créature ou un joueur, même à l'autre bout de l'île. Or le jeu ne s'en sert que si le joueur est le
 * tireur (marque et son de touche, ClientHitMark) ou la victime (secousse de l'écran, PlayerHurtByGunEvent) ; chez les
 * autres, rien. Banc de 100 bots du 23/12 : 1 200 à 1 600 paquets par seconde, et cela grandit au carré du nombre de
 * joueurs. Un jeu modifié pouvait aussi y lire qui tire sur qui, et avec quelle arme, sur toute la carte.
 * <p>
 * Cible : les deux envois de EntityKineticBullet.onHitEntity de TaCZ 1.1.8 (côté serveur) ; noms de TaCZ : remap = false.
 * require = 0 : si TaCZ change, ces messages repartent à tout le monde, rien ne plante.
 */
@Mixin(value = EntityKineticBullet.class, remap = false)
public abstract class TaczToucheProcheMixin {
   @Redirect(
      method = "onHitEntity(Lcom/tacz/guns/util/TacHitResult;Lnet/minecraft/world/phys/Vec3;Lnet/minecraft/world/phys/Vec3;)V",
      at = @At(
         value = "INVOKE",
         target = "Lcom/tacz/guns/network/NetworkHandler;sendToDimension(Ljava/lang/Object;Lnet/minecraft/world/entity/Entity;)V"
      ),
      require = 0
   )
   private void heraliz$auxInteresses(Object message, Entity touche) {
      Entity tireur = ((Projectile) (Object) this).getOwner();
      if (tireur instanceof ServerPlayer joueur) {
         NetworkHandler.sendToClientPlayer(message, joueur);
      }
      if (touche != tireur && touche instanceof ServerPlayer victime) {
         NetworkHandler.sendToClientPlayer(message, victime);
      }
   }
}
