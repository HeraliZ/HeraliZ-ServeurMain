package fr.heralisz.utils.serveur.mixin;

import fr.heraliz.vehicules.RouesAuSol;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import org.ywzj.vehicle.vehicle.structure.VehicleCubeOBB;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;

/**
 * Points de contact d'un véhicule regardés à chaque tick (fr.heraliz.vehicules.RouesAuSol, 24/12). Limitless Vehicle place et lit les
 * 150 points de sa boîte à chaque tick, même pour un véhicule vide à l'arrêt : aucun pour un véhicule garé qui dort, et pour un véhicule
 * porté par ses roues, seulement ses flancs et le haut de ses deux bouts (le dessous est lu par les roues, l'avant par le chemin libre).
 * remap = false (noms d'ywzj), require = 0 et config non obligatoire : si ywzj change ces méthodes, rien ne plante.
 */
@Mixin(value = VehicleCubeOBB.class, remap = false)
public abstract class VehiculeContactsMixin implements RouesAuSol.Boite {
    @Shadow
    public HashMap<VehicleCubeOBB.CubeFace, List<VehicleCubeOBB.CubePoint>> cubePointsByFace;
    @Shadow
    public double height;
    @Shadow
    public double spaceY;
    @Unique
    private int heralizVehicules$lesquels;
    @Unique
    private List<VehicleCubeOBB.CubePoint> heralizVehicules$utiles;

    @Override
    public void heralizVehicules$contacts(int lesquels) {
        heralizVehicules$lesquels = lesquels;
    }

    @Inject(method = "cubePoints()Ljava/util/List;", at = @At("HEAD"), cancellable = true, require = 0)
    private void heralizVehicules$choisis(CallbackInfoReturnable<List<VehicleCubeOBB.CubePoint>> cir) {
        if (heralizVehicules$lesquels == AUCUN) cir.setReturnValue(List.of());
        else if (heralizVehicules$lesquels == PORTE) cir.setReturnValue(heralizVehicules$utiles());
    }

    /** Boîte refaite : ses points aussi. */
    @Inject(method = "initCubePoints()V", at = @At("HEAD"), require = 0)
    private void heralizVehicules$oublier(CallbackInfo ci) {
        heralizVehicules$utiles = null;
    }

    @Unique
    private List<VehicleCubeOBB.CubePoint> heralizVehicules$utiles() {
        List<VehicleCubeOBB.CubePoint> l = heralizVehicules$utiles;
        if (l == null) {
            l = new ArrayList<>();
            double sol = -height / 2.0 + 0.1, bas = -height / 2.0 + spaceY;
            for (VehicleCubeOBB.CubeFace f : VehicleCubeOBB.CubeFace.values()) {
                if (f == VehicleCubeOBB.CubeFace.BOTTOM || f == VehicleCubeOBB.CubeFace.TOP) continue;
                double min = f == VehicleCubeOBB.CubeFace.LEFT || f == VehicleCubeOBB.CubeFace.RIGHT ? sol : bas;
                for (VehicleCubeOBB.CubePoint p : cubePointsByFace.get(f)) if (p.obbLocalPos().y >= min) l.add(p);
            }
            heralizVehicules$utiles = l;
        }
        return l;
    }
}
