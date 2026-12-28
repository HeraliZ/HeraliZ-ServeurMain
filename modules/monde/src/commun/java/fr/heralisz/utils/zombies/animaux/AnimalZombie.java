package fr.heralisz.utils.zombies.animaux;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.chat.Component;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Animal sauvage zombie (28/12) : une seule entité ({@code heralisz_utils:animal_zombie}, identifiant figé) pour les neuf espèces
 * ({@link Espece}), comme le zombie a ses tenues. Deux petits nombres envoyés aux joueurs seulement quand ils changent : l'espèce et
 * l'état de la tête et des quatre pattes ({@link MorceauxAnimal}). Ce qui décide (caractère, attaque, sommeil loin des joueurs,
 * réglages) est dans la version serveur ({@code AnimalZombieServeur}) : toujours le créer par son type
 * ({@code ZombiesSurvie.ANIMAL.get().create}).
 */
public class AnimalZombie extends Monster {
    public static final EntityDataAccessor<Integer> ESPECE = SynchedEntityData.defineId(AnimalZombie.class, EntityDataSerializers.INT);
    /** État de la tête et des quatre pattes, deux bits chacun. */
    public static final EntityDataAccessor<Integer> ETAT = SynchedEntityData.defineId(AnimalZombie.class, EntityDataSerializers.INT);

    /** Copies des deux valeurs ci-dessus, tenues à jour quand elles changent : le dessin les lit à chaque image sans rien chercher. */
    private Espece espece = Espece.CHEVRE;
    private int etat;
    /** Compte les changements d'allure (espèce, morceaux). */
    public int versionCorps;
    /** Réservé au dessin, chez le joueur (fr.heralisz.utils.zombies.client.RenduAnimaux). */
    public Object dessin;
    /** Réservé au serveur (DemembrementAnimaux) : balles reçues par chaque morceau, créé à la première blessure, jamais envoyé ni sauvé. */
    public float[] usure;
    /** Faux tant que l'espèce n'a pas été choisie (/summon sans données). */
    public boolean especeChoisie;

    public AnimalZombie(EntityType<? extends Monster> type, Level level) {
        super(type, level);
    }

    /** Valeurs de départ ; les vraies viennent du fichier de réglages, posées par le serveur quand l'espèce est choisie. */
    public static AttributeSupplier.Builder attributs() {
        return Monster.createMonsterAttributes().add(Attributes.MAX_HEALTH, 16.0).add(Attributes.MOVEMENT_SPEED, 0.26).add(Attributes.ATTACK_DAMAGE, 3.0)
                .add(Attributes.FOLLOW_RANGE, 24.0);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(ESPECE, 0);
        entityData.define(ETAT, 0);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> cle) {
        super.onSyncedDataUpdated(cle);
        if (ESPECE.equals(cle)) {
            espece = Espece.de(entityData.get(ESPECE));
            refreshDimensions();
        } else if (ETAT.equals(cle)) {
            etat = entityData.get(ETAT);
        } else {
            return;
        }
        versionCorps++;
    }

    public Espece espece() {
        return espece;
    }

    /**
     * L'espèce, sous le nom que lisent par réflexion HeraliZ Loot (butin des zombies, table par « tenue ») et les quêtes du jour, comme
     * {@code ZombieSurvie.tenue()} : ne jamais renommer.
     */
    public Espece tenue() {
        return espece;
    }

    /** Choisit l'espèce ; le corps repart de l'état de départ de cette espèce. */
    public void espece(Espece e) {
        entityData.set(ESPECE, e.ordinal());
        espece = e;
        especeChoisie = true;
        corps(CorpsAnimal.de(e).etat0);
        refreshDimensions();
    }

    public int etat() {
        return etat;
    }

    /** Change le corps (serveur) : envoyé aux joueurs seulement si quelque chose a changé. */
    public void corps(int etat) {
        entityData.set(ETAT, etat);
        this.etat = etat;
    }

    /** La boîte de l'espèce (l'espèce n'est pas encore connue pendant la création : celle du type). */
    private AABB boiteVue, boiteJeu;

    /**
     * La boîte qui dit au jeu du joueur si l'animal est dans l'image : plus grande que sa boîte de collision, carrée, dont la tête, les
     * bois et la croupe dépassent (sinon il disparaît d'un coup au bord de l'écran). Refaite seulement quand il bouge.
     */
    @Override
    public AABB getBoundingBoxForCulling() {
        AABB b = getBoundingBox();
        if (b != boiteJeu) {
            boiteJeu = b;
            boiteVue = b.inflate(1.4, 1.0, 1.4);
        }
        return boiteVue;
    }

    @Override
    public EntityDimensions getDimensions(Pose pose) {
        return espece == null ? super.getDimensions(pose) : CorpsAnimal.de(espece).taille;
    }

    @Override
    protected float getStandingEyeHeight(Pose pose, EntityDimensions taille) {
        return espece == null ? taille.height * 0.8f : Math.min(CorpsAnimal.de(espece).yeux, taille.height - 0.05f);
    }

    /** « Loup zombie », « Cerf zombie »... : textes {@code entity.heralisz_utils.animal_zombie.<espèce>}. */
    @Override
    protected Component getTypeName() {
        Espece e = espece == null ? Espece.CHEVRE : espece;
        return Component.translatableWithFallback("entity.heralisz_utils.animal_zombie." + e.cle, e.nomFr);
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putString("HeralizEspece", espece.name());
        tag.putInt("HeralizCorps", etat);
    }

    /** {@code HeralizEspece} : le nom de l'espèce (ou son numéro) ; {@code HeralizCorps} : l'état des morceaux (essais, captures). */
    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        if (tag.contains("HeralizEspece")) {
            Espece e = tag.contains("HeralizEspece", Tag.TAG_STRING) ? Espece.parNom(tag.getString("HeralizEspece")) : Espece.de(tag.getInt("HeralizEspece"));
            espece(e == null ? Espece.CHEVRE : e);
        }
        if (tag.contains("HeralizCorps")) corps(tag.getInt("HeralizCorps"));
        // sans tête, il tombe : le serveur s'est arrêté entre-temps
        if (MorceauxAnimal.sansTete(etat) && !level().isClientSide) setHealth(0f);
    }

    // ------------------------------------------------------------------------------------------------ voix (sons de Minecraft, plus graves)
    @Override
    protected SoundEvent getAmbientSound() {
        return switch (espece) {
            case CHIEN, LOUP -> SoundEvents.WOLF_GROWL;
            case SANGLIER -> SoundEvents.ZOGLIN_AMBIENT;
            case VACHE -> SoundEvents.COW_AMBIENT;
            case MOUTON -> SoundEvents.SHEEP_AMBIENT;
            case CHEVRE, BOUC -> SoundEvents.GOAT_AMBIENT;
            default -> SoundEvents.ZOMBIE_HORSE_AMBIENT;
        };
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return switch (espece) {
            case CHIEN, LOUP -> SoundEvents.WOLF_HURT;
            case SANGLIER -> SoundEvents.ZOGLIN_HURT;
            case VACHE -> SoundEvents.COW_HURT;
            case MOUTON -> SoundEvents.SHEEP_HURT;
            case CHEVRE, BOUC -> SoundEvents.GOAT_HURT;
            default -> SoundEvents.ZOMBIE_HORSE_HURT;
        };
    }

    @Override
    protected SoundEvent getDeathSound() {
        return switch (espece) {
            case CHIEN, LOUP -> SoundEvents.WOLF_DEATH;
            case SANGLIER -> SoundEvents.ZOGLIN_DEATH;
            case VACHE -> SoundEvents.COW_DEATH;
            case MOUTON -> SoundEvents.SHEEP_DEATH;
            case CHEVRE, BOUC -> SoundEvents.GOAT_DEATH;
            default -> SoundEvents.ZOMBIE_HORSE_DEATH;
        };
    }

    @Override
    public float getVoicePitch() {
        return 0.6f + random.nextFloat() * 0.15f;
    }

    /** Un cri toutes les 12 secondes au moins, comme le zombie : pas de vacarme dans une meute. */
    @Override
    public int getAmbientSoundInterval() {
        return 240;
    }

    // ------------------------------------------------------------------------------------------------ coût (mêmes économies que le zombie)
    /** Un animal pousse ses voisins un tick sur {@value #POUSSE_RYTHME}. */
    public static final int POUSSE_RYTHME = 4;
    /** Au repos, le déplacement (gravité, collisions) n'est refait qu'un tick sur {@value #REPOS_RYTHME}. */
    public static final int REPOS_RYTHME = 10;

    /** Jamais écrasé par la foule : une meute serrée autour d'un joueur ne se tue pas toute seule. */
    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (source.is(DamageTypes.CRAMMING)) return false;
        return super.hurt(source, amount);
    }

    @Override
    protected void pushEntities() {
        if ((tickCount + getId()) % POUSSE_RYTHME == 0) super.pushEntities();
    }

    /** Animal au repos (serveur : posé au sol, sans cible, sans chemin, immobile, ni dans l'eau ni dans la lave) : un tick sur {@value #REPOS_RYTHME}. */
    @Override
    public void travel(Vec3 entree) {
        if (!level().isClientSide && auRepos(entree) && (tickCount + getId()) % REPOS_RYTHME != 0) return;
        super.travel(entree);
    }

    private boolean auRepos(Vec3 entree) {
        if (!onGround() || getTarget() != null || !getNavigation().isDone() || isPassenger() || isVehicle()) return false;
        if (entree.lengthSqr() > 1.0E-6 || jumping || hurtTime > 0 || isInWaterOrBubble() || isInLava()) return false;
        Vec3 v = getDeltaMovement();
        return v.x * v.x + v.z * v.z < 1.0E-6 && v.y <= 0 && v.y > -0.1;
    }
}
