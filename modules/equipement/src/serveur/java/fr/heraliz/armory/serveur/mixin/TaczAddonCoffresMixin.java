package fr.heraliz.armory.serveur.mixin;

import java.util.List;
import net.minecraft.server.level.ServerPlayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Accessoires d'armes : seulement ceux que le joueur porte (audit du 23/12). TaCZ Addon ({@code enableContainerReader},
 * rayon 3) laisse poser sur l'arme en main un accessoire rangé dans n'importe quel coffre, caisse ou largage à 3 blocs, à
 * travers les murs, sans ouvrir le coffre et sans rien vérifier (ni base, ni région, ni caisse d'un autre clan) :
 * {@code RefitExternalInstallService.handle}. Notre Atelier d'arme ne montre que l'inventaire, donc aucun joueur ne s'en
 * servait ; mais un jeu modifié (ou l'écran de TaCZ, repris quand l'atelier plante) voyait et prenait les accessoires des
 * coffres d'une base fermée. En plus, le serveur relisait les 146 blocs voisins toutes les 1,5 s pour chaque atelier ouvert.
 * <p>{@code RefitSourceResolver.resolveExternalSources} (seulement lu par la pose et par sa liste, vu dans
 * taczaddon-1.1.8.1-hotfix6) rend maintenant une liste vide. La Table d'armurier garde la lecture des coffres
 * proches : elle passe par {@code GunSmithCraftingSources}, autour de la table. Noms de TaCZ Addon, non obfusqués
 * ({@code remap = false}), cible par son nom ({@code @Pseudo}) ; {@code require = 0} et config non obligatoire : si le mod
 * change, rien ne plante (la pose depuis les coffres reviendrait). Serveur seulement.</p>
 */
@Pseudo
@Mixin(targets = "com.mafuyu404.taczaddon.common.RefitSourceResolver", remap = false)
public abstract class TaczAddonCoffresMixin {
    @Inject(method = "resolveExternalSources", at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private static void heraliz$accessoiresPortesSeulement(ServerPlayer joueur, CallbackInfoReturnable<List<?>> cir) {
        cir.setReturnValue(List.of());
    }
}
