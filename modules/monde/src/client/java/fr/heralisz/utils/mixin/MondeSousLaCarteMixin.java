package fr.heralisz.utils.mixin;

import com.mojang.blaze3d.vertex.PoseStack;
import fr.heraliz.carte.client.EcranCarte;
import net.minecraft.client.renderer.GameRenderer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Carte du monde ouverte (26/12) : elle couvre tout l'écran, le monde derrière elle était dessiné en entier pour rien à chaque image. Il ne l'est plus que
 * cinq fois par seconde ({@link EcranCarte#cacheLeMonde}) : la caméra suit (sons, voix) et les morceaux de carte continuent de se construire en marchant.
 */
@Mixin(GameRenderer.class)
public abstract class MondeSousLaCarteMixin {
    @Inject(method = "renderLevel", at = @At("HEAD"), cancellable = true)
    private void heraliz$sousLaCarte(float partiel, long limite, PoseStack pose, CallbackInfo ci) {
        if (EcranCarte.cacheLeMonde()) ci.cancel();
    }
}
