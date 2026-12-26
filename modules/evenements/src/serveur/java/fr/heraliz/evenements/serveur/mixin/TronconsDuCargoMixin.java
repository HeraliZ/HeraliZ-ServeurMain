package fr.heraliz.evenements.serveur.mixin;

import fr.heraliz.evenements.cargo.TronconsReserves;
import net.minecraft.server.level.ChunkMap;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.chunk.ChunkAccess;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Un tronçon où le cargo est à l'ancre n'est jamais enregistré : ses fichiers gardent la mer d'avant, quoi qu'il arrive au serveur ({@link TronconsReserves}). Seul point de passage de
 * tous les enregistrements de tronçons (sauvegarde automatique, {@code save-all}, déchargement, arrêt). Coupé avant toute écriture : les gardes du noyau sur l'écriture
 * ({@code TronconEnAttenteMixin}, {@code TronconEntierMixin}) ne voient rien passer.
 */
@Mixin(ChunkMap.class)
public abstract class TronconsDuCargoMixin implements TronconsReserves.Gardien {
    @Shadow
    @Final
    ServerLevel level;

    @Inject(method = "save(Lnet/minecraft/world/level/chunk/ChunkAccess;)Z", at = @At("HEAD"), cancellable = true)
    private void heraliz$cargoAAncre(ChunkAccess troncon, CallbackInfoReturnable<Boolean> r) {
        if (TronconsReserves.garde(this.level, troncon.getPos())) r.setReturnValue(false);
    }
}
