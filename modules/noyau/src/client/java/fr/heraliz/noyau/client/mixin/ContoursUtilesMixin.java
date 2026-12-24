package fr.heraliz.noyau.client.mixin;

import com.mojang.blaze3d.pipeline.RenderTarget;
import fr.heraliz.noyau.client.ContoursUtiles;
import net.minecraft.client.renderer.LevelRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Voir {@link ContoursUtiles}. Tout ce qui dessine un contour demande d'abord l'image des contours ({@code entityTarget}) : si personne ne l'a demandée
 * pendant cette image, elle est vide. Facultatif : si ce guet ne marche pas (vérifié une fois en jeu), Minecraft fait comme avant.
 */
@Mixin(LevelRenderer.class)
public abstract class ContoursUtilesMixin {
    @Unique
    private boolean heraliz$demandee, heraliz$verifie, heraliz$guet;

    @Inject(method = "entityTarget", at = @At("HEAD"), require = 0)
    private void heraliz$demande(CallbackInfoReturnable<RenderTarget> ci) {
        heraliz$demandee = true;
    }

    @Inject(method = "doEntityOutline", at = @At("HEAD"), cancellable = true, require = 0)
    private void heraliz$recopie(CallbackInfo ci) {
        if (!heraliz$verifie) {
            heraliz$verifie = true;
            heraliz$demandee = false;
            ((LevelRenderer) (Object) this).entityTarget();
            heraliz$guet = heraliz$demandee;
            return;
        }
        if (heraliz$guet && !heraliz$demandee && ContoursUtiles.actifs) ci.cancel();
        heraliz$demandee = false;
    }
}
