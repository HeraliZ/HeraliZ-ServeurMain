package fr.heraliz.clashwar.moteur;

import fr.heraliz.clashwar.HeralizClashWar;
import net.minecraft.sounds.SoundEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

/**
 * Sons du moteur (generes par {@code tools/matchs/gen_sons_moteur.py}, aucun son extrait d'un jeu) : compte a rebours
 * (tic, depart), fil des eliminations, choix de classe. Ids {@code heraliz_clashwar:moteur_*} ; les annonces du
 * tournoi ont les leurs ({@code CwSons}).
 */
public final class MoteurSons {
    private MoteurSons() {
    }

    public static final DeferredRegister<SoundEvent> SONS = DeferredRegister.create(ForgeRegistries.SOUND_EVENTS, HeralizClashWar.MODID);

    public static final RegistryObject<SoundEvent> COMPTE = son("moteur_compte");
    public static final RegistryObject<SoundEvent> DEPART = son("moteur_depart");
    public static final RegistryObject<SoundEvent> ELIMINATION = son("moteur_elimination");
    public static final RegistryObject<SoundEvent> CHOIX = son("moteur_choix");

    private static RegistryObject<SoundEvent> son(String id) {
        return SONS.register(id, () -> SoundEvent.createVariableRangeEvent(HeralizClashWar.id(id)));
    }

    public static void enregistrer(IEventBus modBus) {
        SONS.register(modBus);
    }
}
