package fr.heralisz.utils.zombies;

import fr.heralisz.utils.HeraliszUtils;
import fr.heralisz.utils.pont.UsineEntite;
import fr.heralisz.utils.zombies.animaux.AnimalZombie;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.MobCategory;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraftforge.event.entity.EntityAttributeCreationEvent;
import net.minecraftforge.eventbus.api.IEventBus;
import net.minecraftforge.registries.DeferredRegister;
import net.minecraftforge.registries.ForgeRegistries;
import net.minecraftforge.registries.RegistryObject;

/**
 * Zombies de la survie : le zombie de Minecraft (memes regles, IA, sons, vitesse) avec une tenue selon l'endroit. Depuis le 28/12 :
 * la famille de « L'Éventré » (28 tenues, os et côtes visibles, doigts fins, toujours en blocs), dont chaque morceau du corps peut
 * être creusé, mis à l'os ou arraché ({@link Morceaux}, {@link Corps}). Le serveur (serveur/zombies/SpawnZombiesServeur) remplace
 * les zombies de Minecraft qui apparaissent sur la carte par celui de l'endroit. Tenue = {@link ZombieSurvie#VARIANTE}.
 */
public final class ZombiesSurvie {
    private ZombiesSurvie() {
    }

    /**
     * Tenues. L'ordre ne change jamais (le numéro est gardé dans les mondes) : on ajoute à la fin.
     * <ul>
     * <li>les dix premières sont celles d'avant le 28/12 : un zombie déjà dans le monde les garde, et prend l'allure de la tenue
     * la plus proche de la nouvelle famille ({@link #visuel()}) ;</li>
     * <li>les 28 suivantes sont la famille du 28/12 (maquettes/zombies_28dec, écrites par modules/monde/outils/zombies_28dec).</li>
     * </ul>
     * {@link #famille()} : la tenue d'avant à laquelle une nouvelle se rattache. Le butin (HeraliZ Loot) et les quêtes du jour lisent
     * ce nom-là (« MILITAIRE », « VILLE_0 »...) par {@link ZombieSurvie#tenue()} : leurs fichiers ne changent pas.
     */
    public enum Tenue {
        VILLE_0, VILLE_1, VILLE_2, VILLE_3, VILLE_4, HAZMAT, ARCTIQUE, MILITAIRE, PRISONNIER, POLICE,
        NOYE(VILLE_0), PECHEUR(VILLE_1), DESSECHE(VILLE_2), BEDOUIN(VILLE_3), LIQUIDATEUR(HAZMAT), IRRADIE(HAZMAT), POLICIER(POLICE), ANTIEMEUTE(POLICE),
        SOLDAT(MILITAIRE), CASQUE(MILITAIRE), OFFICIER(MILITAIRE), PILOTE(MILITAIRE), DETENU(PRISONNIER), ENCHAINE(PRISONNIER), GARDIEN(POLICE), VIGILE(POLICE),
        RANDONNEUR(VILLE_4), CHASSEUR(VILLE_0), BUCHERON(VILLE_1), CAMPEUR(VILLE_2), CIVIL(VILLE_0), LIVREUR(VILLE_1), MARIEE(VILLE_2), CUISINIER(VILLE_3),
        PATIENTE(VILLE_4), INFIRMIERE(VILLE_3), MECANO(VILLE_4), OUVRIER(VILLE_3);

        public static final int VILLES = 5;
        /** values() recopie le tableau à chaque appel ; de() est lu à chaque image pour chaque zombie dessiné. */
        private static final Tenue[] TOUTES = values();
        private final Tenue famille;
        private Tenue visuel = this;

        Tenue() {
            this.famille = this;
        }

        Tenue(Tenue famille) {
            this.famille = famille;
        }

        static {
            VILLE_0.visuel = CIVIL;
            VILLE_1.visuel = LIVREUR;
            VILLE_2.visuel = CUISINIER;
            VILLE_3.visuel = MECANO;
            VILLE_4.visuel = PATIENTE;
            HAZMAT.visuel = LIQUIDATEUR;
            ARCTIQUE.visuel = CHASSEUR;
            MILITAIRE.visuel = SOLDAT;
            PRISONNIER.visuel = DETENU;
            POLICE.visuel = POLICIER;
        }

        public static Tenue de(int i) {
            return TOUTES[Math.floorMod(i, TOUTES.length)];
        }

        /** La tenue de la famille du 28/12 qui se dessine (elle-même, ou la plus proche pour une tenue d'avant). */
        public Tenue visuel() {
            return visuel;
        }

        /** La tenue d'avant le 28/12 à laquelle elle se rattache (butin, quêtes). */
        public Tenue famille() {
            return famille;
        }

        /** Vrai pour les 28 tenues du 28/12. */
        public boolean nouvelle() {
            return visuel == this;
        }
    }

    public static final DeferredRegister<EntityType<?>> ENTITES = DeferredRegister.create(ForgeRegistries.ENTITY_TYPES, HeraliszUtils.MODID);
    /** Usine (01/11) : version serveur ({@code ZombieSurvieServeur}, sa navigation) dans les mondes du serveur, branchée
     *  par la partie serveur ; {@link ZombieSurvie} dans le monde du joueur. */
    public static final UsineEntite<ZombieSurvie> ZOMBIE_USINE = new UsineEntite<>(ZombieSurvie::new);
    public static final RegistryObject<EntityType<ZombieSurvie>> ZOMBIE = ENTITES.register("zombie_survie",
            () -> EntityType.Builder.<ZombieSurvie>of(ZOMBIE_USINE, MobCategory.MONSTER).sized(0.6f, 1.95f)
                    .clientTrackingRange(8).build("zombie_survie"));

    /** Animaux sauvages zombies (28/12) : une entité pour les neuf espèces ({@link fr.heralisz.utils.zombies.animaux.Espece}). Identifiant figé. */
    public static final UsineEntite<AnimalZombie> ANIMAL_USINE = new UsineEntite<>(AnimalZombie::new);
    public static final RegistryObject<EntityType<AnimalZombie>> ANIMAL = ENTITES.register("animal_zombie",
            () -> EntityType.Builder.<AnimalZombie>of(ANIMAL_USINE, MobCategory.MONSTER).sized(0.7f, 1.2f)
                    .clientTrackingRange(8).build("animal_zombie"));

    public static void init(IEventBus modBus) {
        ENTITES.register(modBus);
        modBus.addListener(ZombiesSurvie::attributs);
    }

    private static void attributs(EntityAttributeCreationEvent e) {
        e.put(ZOMBIE.get(), Zombie.createAttributes().build());
        e.put(ANIMAL.get(), AnimalZombie.attributs().build());
    }
}
