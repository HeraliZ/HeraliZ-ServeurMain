package fr.heraliz.capture.client.mixin;

import fr.heraliz.capture.client.Verifier;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Étape « verifier » : routes et voies lisses refont un carré à chaque dessin quand sa lumière a changé. Entre deux dessins d'une même image, elles attendent, comme la
 * carte ({@link CarteFigeeMixin}) : sinon une bordure plus sombre passe pour une erreur ({@link Verifier}).
 */
@Pseudo
@Mixin(targets = {"fr.heralisz.utils.routes.RoutesRendu", "fr.heralisz.utils.train.VoieRendu"}, remap = false)
public abstract class RoutesFigeesMixin {
    @Inject(method = "charge", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private static void heraliz$attendre(CallbackInfoReturnable<Boolean> cir) {
        if (Verifier.routesFigees()) cir.setReturnValue(false);
    }

    /** Un carré ou un tronçon est refait : nouvelle version. */
    @Inject(method = "construire", at = @At("HEAD"), remap = false, require = 0)
    private static void heraliz$compter(CallbackInfo ci) {
        Verifier.routes++;
    }
}
