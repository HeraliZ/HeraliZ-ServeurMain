package fr.heraliz.capture.client.mixin;

import fr.heraliz.capture.client.Script;
import net.minecraft.network.chat.Component;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/** Écrit dans le journal du script chaque message montré au joueur : bandeaux à droite et barre d'action (Bandeaux du noyau). */
@Pseudo
@Mixin(targets = "fr.heraliz.noyau.client.Bandeaux", remap = false)
public abstract class BandeauMixin {
    @Inject(method = "ajouter(Ljava/lang/String;Ljava/lang/String;II)V", at = @At("HEAD"), remap = false)
    private static void heraliz$ajoute(String titre, String texte, int couleur, int secondes, CallbackInfo ci) {
        Script.bandeau("bandeau", titre + (texte == null || texte.isBlank() ? "" : " · " + texte));
    }

    @Inject(method = "remplacer(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;II)V", at = @At("HEAD"), remap = false)
    private static void heraliz$remplace(String cle, String titre, String texte, int couleur, int secondes, CallbackInfo ci) {
        Script.bandeau("bandeau", titre + (texte == null || texte.isBlank() ? "" : " · " + texte));
    }

    @Inject(method = "barre(Lnet/minecraft/network/chat/Component;)Z", at = @At("HEAD"), remap = false)
    private static void heraliz$barre(Component c, CallbackInfoReturnable<Boolean> ci) {
        Script.bandeau("barre", c.getString());
    }
}
