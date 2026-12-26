package fr.heraliz.airstrike.client.mixin;

import fr.heraliz.airstrike.client.ImpactFx;
import net.minecraft.world.level.Explosion;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * 26/12 : une bombe passe par l'explosion de Minecraft (dégâts et recul), qui ajoutait chez chaque joueur ses ronds blancs plats et son bruit par-dessus
 * les nôtres. L'image et le bruit de Minecraft sont sautés pour nos impacts seulement ; le recul, appliqué à part, ne change pas, et aucune frappe ne casse
 * de bloc.
 */
@Mixin(Explosion.class)
public abstract class ExplosionFrappeMixin {
    @Shadow
    @Final
    private Level level;
    @Shadow
    @Final
    private double x;
    @Shadow
    @Final
    private double y;
    @Shadow
    @Final
    private double z;

    @Inject(method = "finalizeExplosion", at = @At("HEAD"), cancellable = true)
    private void heraliz$sansRondsBlancs(boolean particules, CallbackInfo ci) {
        if (level.isClientSide && ImpactFx.dessinee(level, x, y, z)) ci.cancel();
    }
}
