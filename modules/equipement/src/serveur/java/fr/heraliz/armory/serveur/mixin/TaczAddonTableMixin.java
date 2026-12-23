package fr.heraliz.armory.serveur.mixin;

import fr.heraliz.armory.compat.CoffresTable;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerPlayer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Table d'armurier (audit du 23/12) : les coffres d'une base ne servent qu'à ceux qui ont le droit de les ouvrir
 * ({@link CoffresTable}). {@code NearbyInventorySourceResolver.resolve} de TaCZ Addon est le seul endroit où les coffres
 * proches sont cherchés, pour la liste montrée au joueur comme pour la fabrication (vu dans taczaddon-1.1.8.1-hotfix6). Noms
 * de TaCZ Addon, non obfusqués ({@code remap = false}), cible par son nom ({@code @Pseudo}) ; {@code require = 0} et config
 * non obligatoire : si le mod change, rien ne plante (tous les coffres proches serviraient de nouveau). Serveur seulement.
 */
@Pseudo
@Mixin(targets = "com.mafuyu404.taczaddon.init.crafting.NearbyInventorySourceResolver", remap = false)
public abstract class TaczAddonTableMixin {
    @Inject(method = "resolve", at = @At("RETURN"), cancellable = true, remap = false, require = 0)
    private static void heraliz$coffresPermis(ServerPlayer joueur, BlockPos centre, int rayon, int hauteur,
                                              CallbackInfoReturnable<List<?>> cir) {
        List<?> coffres = cir.getReturnValue();
        List<?> permis = CoffresTable.permis(joueur, coffres);
        if (permis != coffres) cir.setReturnValue(permis);
    }
}
