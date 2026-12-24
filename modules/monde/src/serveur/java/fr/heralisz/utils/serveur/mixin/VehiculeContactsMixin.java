package fr.heralisz.utils.serveur.mixin;

import fr.heraliz.vehicules.RouesAuSol;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import org.ywzj.vehicle.vehicle.structure.VehicleCubeOBB;

import java.util.List;

/**
 * Véhicule garé qui dort (fr.heraliz.vehicules.RouesAuSol, 24/12) : aucun point de contact à regarder ce tick. Limitless Vehicle lit
 * un bloc par point de sa boîte (150 environ) à chaque tick, même pour un véhicule vide à l'arrêt.
 * remap = false (noms d'ywzj), require = 0 et config non obligatoire : si ywzj change cette méthode, rien ne plante.
 */
@Mixin(value = VehicleCubeOBB.class, remap = false)
public abstract class VehiculeContactsMixin implements RouesAuSol.Boite {
    @Unique
    private boolean heralizVehicules$dort;

    @Override
    public void heralizVehicules$dormir(boolean dort) {
        heralizVehicules$dort = dort;
    }

    @Inject(method = "cubePoints()Ljava/util/List;", at = @At("HEAD"), cancellable = true, require = 0)
    private void heralizVehicules$sansContact(CallbackInfoReturnable<List<VehicleCubeOBB.CubePoint>> cir) {
        if (heralizVehicules$dort) cir.setReturnValue(List.of());
    }
}
