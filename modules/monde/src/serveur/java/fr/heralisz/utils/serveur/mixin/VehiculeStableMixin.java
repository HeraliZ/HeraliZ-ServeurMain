package fr.heralisz.utils.serveur.mixin;

import fr.heraliz.vehicules.RouesAuSol;
import fr.heraliz.vehicules.Stabilite;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.ModifyVariable;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;
import org.ywzj.vehicle.vehicle.PhysicsEngine;
import org.ywzj.vehicle.vehicle.structure.VehicleCubeOBB;

import java.util.List;

/**
 * Véhicules à roues stables (fr.heraliz.vehicules.Stabilite) : trois points d'accroche sur le moteur physique de
 * Limitless Vehicle ({@code org.ywzj.vehicle.vehicle.PhysicsEngine}, appelé par le serveur seulement), noms d'ywzj
 * (remap = false) :
 * <ul>
 *   <li>{@code motionByImpact} (chocs) : reçoit les points de contact sans les obstacles bas, et sa vitesse vers le haut
 *   est plafonnée à la fin ;</li>
 *   <li>{@code rotAndFallByGravity} (bascule et chute) : pas jouée quand les roues portent le véhicule
 *   ({@link RouesAuSol} : hauteur et pente du vrai sol, 24/12) ; sinon accélération du tick adoucie et vitesse de bascule
 *   bornée avant le calcul.</li>
 * </ul>
 * et la flottaison ({@code motionByBuoyancy}) n'est calculée que dans l'eau.
 * require = 0 et config non obligatoire : si ywzj change ces méthodes, rien ne plante (la physique d'origine revient).
 */
@Mixin(value = PhysicsEngine.class, remap = false)
public abstract class VehiculeStableMixin implements RouesAuSol.Moteur {
    @Shadow
    private float submergedRatio;
    @Unique
    private float heralizVehicules$vitesseYAvant;
    @Unique
    private final RouesAuSol.Etat heralizVehicules$roues = new RouesAuSol.Etat();

    @Override
    public RouesAuSol.Etat heralizVehicules$roues() {
        return heralizVehicules$roues;
    }

    /** Sur ses roues et hors de l'eau : rien à flotter (le moteur lisait l'eau de 200 cases par tick, même garé). */
    @Inject(method = "motionByBuoyancy()Lnet/minecraft/world/phys/Vec3;", at = @At("HEAD"), cancellable = true, require = 0)
    private void heralizVehicules$auSec(CallbackInfoReturnable<Vec3> cir) {
        if (heralizVehicules$roues.porte && !((PhysicsEngine) (Object) this).vehicle.isInWater()) {
            submergedRatio = 0.0F;
            cir.setReturnValue(Vec3.ZERO);
        }
    }

    @ModifyVariable(method = "motionByImpact(Ljava/util/List;[Lorg/joml/Vector3f;)V", at = @At("HEAD"), argsOnly = true, require = 0)
    private List<VehicleCubeOBB.CubePoint> heralizVehicules$petitesMarches(List<VehicleCubeOBB.CubePoint> points) {
        PhysicsEngine moteur = (PhysicsEngine) (Object) this;
        return heralizVehicules$roues.porte ? RouesAuSol.murs(moteur, heralizVehicules$roues, points)
                : Stabilite.sansPetitesMarches(moteur, points);
    }

    @Inject(method = "motionByImpact(Ljava/util/List;[Lorg/joml/Vector3f;)V", at = @At("HEAD"), require = 0)
    private void heralizVehicules$avantChocs(List<VehicleCubeOBB.CubePoint> points, Vector3f[] axes, CallbackInfo ci) {
        heralizVehicules$vitesseYAvant = ((PhysicsEngine) (Object) this).velocity.y;
    }

    @Inject(method = "motionByImpact(Ljava/util/List;[Lorg/joml/Vector3f;)V", at = @At("RETURN"), require = 0)
    private void heralizVehicules$apresChocs(List<VehicleCubeOBB.CubePoint> points, Vector3f[] axes, CallbackInfo ci) {
        Stabilite.plafonnerMontee((PhysicsEngine) (Object) this, heralizVehicules$vitesseYAvant);
    }

    @Inject(method = "rotAndFallByGravity(Ljava/util/List;[Lorg/joml/Vector3f;Lorg/joml/Vector3f;)V", at = @At("HEAD"), cancellable = true, require = 0)
    private void heralizVehicules$avantBascule(List<VehicleCubeOBB.CubePoint> points, Vector3f[] axes, Vector3f force, CallbackInfo ci) {
        PhysicsEngine moteur = (PhysicsEngine) (Object) this;
        if (RouesAuSol.porter(moteur, heralizVehicules$roues, points)) ci.cancel();
        else Stabilite.adoucirBascule(moteur);
    }
}
