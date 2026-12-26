package fr.heraliz.vehicules.client;

import fr.heralisz.utils.pont.Partie;
import net.minecraftforge.eventbus.api.IEventBus;

/**
 * Partie client de heraliz_vehicules (jar fusionné HeraliZ Utils) : touches, caméra, tableau de bord ({@link TableauDeBord}), plus
 * d'affichage des dégâts faits à un véhicule ({@link IndicateurDegats}), sortie avec la touche S'accroupir ({@link SortieAccroupi}).
 */
public final class PartieClient implements Partie {
    @Override
    public void init(IEventBus busMod) {
        ClientVehicules.init(busMod);
        IndicateurDegats.init();
        SortieAccroupi.init();
        RouesSurRoute.init();       // 24/12 : les pneus sur la chaussée lisse, plus dedans
        PageVide.init();
        BarreVieVehicules.init();   // 27/11 : petite barre de vie au-dessus des véhicules abîmés
        TableauDeBord.init(busMod); // 24/12 : notre tableau de bord à la place de l'affichage vert du moteur
        // 27/11 : écran du coffre des véhicules (menu heraliz_vehicules:coffre)
        busMod.addListener((net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent e) -> e.enqueueWork(() ->
                net.minecraft.client.gui.screens.MenuScreens.register(fr.heraliz.vehicules.menu.MenusVehicules.COFFRE.get(),
                        EcranCoffreVehicule::new)));
    }
}
