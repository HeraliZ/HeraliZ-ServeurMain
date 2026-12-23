package fr.heraliz.crac.serveur.mixin;

import net.minecraft.network.protocol.game.ServerboundMovePlayerPacket;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.network.ServerGamePacketListenerImpl;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.phys.AABB;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * HeraliZ (24/12) : s'accroupir ou se relever en avançant sous un plafond bas (marche d'escalier, plancher sur demi-murs,
 * fenêtre) ramenait parfois le joueur en arrière. Son jeu le garde accroupi, puisqu'il ne tient pas debout là où il arrive ; le
 * serveur, qui ne connaissait encore que la place d'avant, l'avait déjà relevé (ou pas encore baissé), et le refusait à la
 * nouvelle. Ici, un joueur qui appuie sur « accroupi », ou qui l'était il y a moins d'une demi-seconde, et qui arrive là où il ne
 * tient qu'accroupi, l'est avant que son pas soit jugé. Rien d'autre n'est permis de plus : n'importe qui peut s'accroupir.
 */
@Mixin(ServerGamePacketListenerImpl.class)
public abstract class ReleveSousPlafondMixin {
    /** Dernier tick (du joueur) où il était accroupi au moment d'un pas. */
    @Unique
    private int crac$accroupi = -100;

    @Inject(method = "handleMovePlayer", at = @At(value = "INVOKE",
        target = "Lnet/minecraft/server/level/ServerPlayer;move(Lnet/minecraft/world/entity/MoverType;Lnet/minecraft/world/phys/Vec3;)V"))
    private void crac$resteAccroupi(ServerboundMovePlayerPacket packet, CallbackInfo ci) {
        ServerPlayer p = ((ServerGamePacketListenerImpl) (Object) this).player;
        Pose pose = p.getPose();
        if (pose == Pose.CROUCHING) {
            this.crac$accroupi = p.tickCount;
            return;
        }
        if (pose != Pose.STANDING || !p.isShiftKeyDown() && p.tickCount - this.crac$accroupi > 10 || p.isPassenger()) {
            return;
        }
        double x = packet.getX(p.getX()), y = packet.getY(p.getY()), z = packet.getZ(p.getZ());
        AABB debout = p.getDimensions(Pose.STANDING).makeBoundingBox(x, y, z).deflate(1.0E-5);
        if (!p.level().noCollision(p, debout) && p.level().noCollision(p, p.getDimensions(Pose.CROUCHING).makeBoundingBox(x, y, z).deflate(1.0E-5))) {
            p.setPose(Pose.CROUCHING);
        }
    }
}
