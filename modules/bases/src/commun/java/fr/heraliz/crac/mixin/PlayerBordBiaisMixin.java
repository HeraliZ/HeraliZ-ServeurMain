package fr.heraliz.crac.mixin;

import fr.heraliz.crac.build.world.GlisseMonde;
import net.minecraft.world.entity.MoverType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * HeraliZ (24/12) : accroupi au bord d'une fondation ou d'un plancher en biais, un joueur suit ce bord comme un bord droit au lieu
 * de s'y arrêter ({@link fr.heraliz.crac.build.geom.GlisseBiais#retenir}). Il ne tombe pas plus qu'avant.
 */
@Mixin(Player.class)
public abstract class PlayerBordBiaisMixin {
    @Unique
    private Vec3 crac$pasVoulu;

    @Inject(method = "maybeBackOffFromEdge", at = @At("HEAD"))
    private void crac$pasVoulu(Vec3 voulu, MoverType type, CallbackInfoReturnable<Vec3> cir) {
        this.crac$pasVoulu = voulu;
    }

    @Inject(method = "maybeBackOffFromEdge", at = @At("RETURN"), cancellable = true)
    private void crac$suivreLeBord(Vec3 pas, MoverType type, CallbackInfoReturnable<Vec3> cir) {
        Vec3 voulu = this.crac$pasVoulu, obtenu = cir.getReturnValue();
        this.crac$pasVoulu = null;
        if (voulu == null || voulu.x == obtenu.x && voulu.z == obtenu.z) {
            return;   // rien de retenu
        }
        Vec3 v = GlisseMonde.retenir((Player) (Object) this, voulu, obtenu);
        if (v != null) {
            cir.setReturnValue(v);
        }
    }
}
