package fr.heraliz.evenements;

import fr.heraliz.evenements.convoi.VehiculeConvoi;
import fr.heraliz.evenements.pont.UsineEntite;
import fr.heraliz.evenements.soldats.Soldat;
import fr.heraliz.evenements.soldats.SoldatMort;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraftforge.event.entity.EntityAttributeCreationEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

/**
 * Entités des événements (26/12). Identifiants FIGÉS (CLAUDE.md, règle 8) : {@code heraliz_evenements:soldat},
 * {@code heraliz_evenements:soldat_mort}, {@code heraliz_evenements:vehicule_convoi}. Aucune n'est enregistrée avec la carte.
 */
public final class Entites {
    private Entites() {
    }

    private static final DeferredRegister<EntityType<?>> ENTITES = DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, HeralizEvenements.MODID);

    /** Usines : la version serveur est branchée par la partie serveur (docs/METHODE_CLIENT_SERVEUR.md §5.1). */
    public static final UsineEntite<Soldat> SOLDAT_USINE = new UsineEntite<>(Soldat::new);
    public static final UsineEntite<SoldatMort> SOLDAT_MORT_USINE = new UsineEntite<>(SoldatMort::new);
    public static final UsineEntite<VehiculeConvoi> VEHICULE_USINE = new UsineEntite<>(VehiculeConvoi::new);

    public static final RegistryObject<EntityType<Soldat>> SOLDAT = ENTITES.register("soldat",
            () -> EntityType.Builder.<Soldat>of(SOLDAT_USINE, MobCategory.MISC).sized(0.6f, 1.8f).clientTrackingRange(8).updateInterval(2)
                    .noSave().noSummon().build("soldat"));

    public static final RegistryObject<EntityType<SoldatMort>> SOLDAT_MORT = ENTITES.register("soldat_mort",
            () -> EntityType.Builder.<SoldatMort>of(SOLDAT_MORT_USINE, MobCategory.MISC).sized(1.6f, 0.45f).clientTrackingRange(6).updateInterval(40)
                    .setShouldReceiveVelocityUpdates(false).fireImmune().noSave().noSummon().build("soldat_mort"));

    /** Sa place se calcule des deux côtés : le jeu n'en envoie presque jamais. */
    public static final RegistryObject<EntityType<VehiculeConvoi>> VEHICULE = ENTITES.register("vehicule_convoi",
            () -> EntityType.Builder.<VehiculeConvoi>of(VEHICULE_USINE, MobCategory.MISC).sized(2.4f, 2.2f).clientTrackingRange(8).updateInterval(200)
                    .setShouldReceiveVelocityUpdates(false).fireImmune().noSave().noSummon().build("vehicule_convoi"));

    static void enregistrer(IEventBus bus) {
        ENTITES.register(bus);
        bus.addListener((EntityAttributeCreationEvent e) -> e.put(SOLDAT.get(), Soldat.attributs().build()));
    }
}
