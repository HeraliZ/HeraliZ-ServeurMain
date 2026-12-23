package fr.heralisz.utils.serveur.mixin;

import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.ywzj.vehicle.network.message.ClientDecorationAction;
import org.ywzj.vehicle.network.message.ClientFigureBoxUpdate;
import org.ywzj.vehicle.network.message.ClientMachineMaxAction;
import org.ywzj.vehicle.network.message.ClientVehicleChangeDisplay;

/**
 * Messages de Limitless Vehicle refusés (23/12) : ceux des objets retirés du serveur (fr.heraliz.vehicules.ContenuRetire :
 * outil de modification, décorations, boîte à figurines, imprimante 3D). Le jeu HeraliZ ne les envoie jamais, mais le mod les
 * accepte de n'importe qui, sans regarder si le joueur a l'objet ni s'il est à côté : un jeu modifié pouvait rendre un
 * véhicule invisible pour tout le monde (apparence inconnue, gardée dans le monde), lui ajouter des décorations sans fin, ou
 * faire charger au serveur un morceau de carte très loin à chaque message (lecture d'un bloc à une position choisie).
 * <p>Sur les messages et non sur {@code AbstractVehicle} (voir {@link VehiculeMessageMixin}) ; remap = false : classes
 * d'ywzj ; require = 0 et config non obligatoire : si le mod change, rien ne plante.
 */
@Mixin(value = {ClientVehicleChangeDisplay.class, ClientDecorationAction.class, ClientFigureBoxUpdate.class,
        ClientMachineMaxAction.class}, remap = false)
public abstract class VehiculeMessagesRetiresMixin {
    @Inject(method = "onClientMessageReceived", at = @At("HEAD"), cancellable = true, require = 0)
    private static void heralizVehicules$refuse(CallbackInfo ci) {
        ci.cancel();
    }
}
