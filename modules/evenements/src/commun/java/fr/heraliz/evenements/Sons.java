package fr.heraliz.evenements;

import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

/** Bruits des événements (26/12), écrits par {@code modules/evenements/outils/sons_convoi.py} (aucun enregistrement repris). */
public final class Sons {
    private Sons() {
    }

    private static final DeferredRegister<SoundEvent> SONS = DeferredRegister.create(ForgeRegistries.SOUND_EVENTS, HeralizEvenements.MODID);

    /** Moteur des véhicules, en boucle : de près, puis le grondement entendu de loin, avant de les voir. */
    public static final RegistryObject<SoundEvent> MOTEUR = son("moteur"), MOTEUR_LOIN = son("moteur_loin");
    /** Minigun qui monte en régime : l'avertissement du tireur lourd. */
    public static final RegistryObject<SoundEvent> MINIGUN_CHAUFFE = son("minigun_chauffe");
    public static final RegistryObject<SoundEvent> RECHARGE = son("recharge");
    /** Balle sur la tôle d'un véhicule ; freins à l'arrêt. */
    public static final RegistryObject<SoundEvent> TOLE = son("tole"), FREINS = son("freins");

    private static RegistryObject<SoundEvent> son(String nom) {
        return SONS.register(nom, () -> SoundEvent.createVariableRangeEvent(new ResourceLocation(HeralizEvenements.MODID, nom)));
    }

    static void enregistrer(IEventBus bus) {
        SONS.register(bus);
    }
}
