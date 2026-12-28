package fr.heralisz.utils.zombies;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.damagesource.DamageTypes;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.monster.Zombie;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Zombie de Minecraft avec une tenue (voir {@link ZombiesSurvie}) et, depuis le 28/12, un corps en 31 morceaux ({@link Morceaux}) :
 * deux petits nombres envoyés aux joueurs seulement quand ils changent.
 */
public class ZombieSurvie extends Zombie {
    public static final EntityDataAccessor<Integer> VARIANTE = SynchedEntityData.defineId(ZombieSurvie.class, EntityDataSerializers.INT);
    /** État des 31 morceaux, deux bits chacun. */
    public static final EntityDataAccessor<Long> ETAT = SynchedEntityData.defineId(ZombieSurvie.class, EntityDataSerializers.LONG);
    /** Coiffe ou casque, gilet, tête entière partie. */
    public static final EntityDataAccessor<Integer> PROTECTIONS = SynchedEntityData.defineId(ZombieSurvie.class, EntityDataSerializers.INT);

    /** Copies des trois valeurs ci-dessus, tenues à jour quand elles changent : le dessin les lit à chaque image sans rien chercher. */
    private ZombiesSurvie.Tenue apparence = ZombiesSurvie.Tenue.VILLE_0;
    private long etat;
    private int protections;
    /** Compte les changements d'allure (tenue, morceaux, protections). */
    public int versionCorps;
    /** Réservé au dessin, chez le joueur (fr.heralisz.utils.zombies.client.RenduZombies28). */
    public Object dessin;
    /** Réservé au serveur (DemembrementServeur) : balles reçues par chaque morceau, créé à la première blessure, jamais envoyé ni sauvé. */
    public float[] usure;

    /** Faux tant que la tenue n'a pas ete choisie selon l'endroit (zombie des vagues de drapeau, /summon sans tenue). */
    public boolean tenueChoisie;

    public ZombieSurvie(EntityType<? extends Zombie> type, Level level) {
        super(type, level);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(VARIANTE, 0);
        entityData.define(ETAT, 0L);
        entityData.define(PROTECTIONS, 0);
    }

    @Override
    public void onSyncedDataUpdated(EntityDataAccessor<?> cle) {
        super.onSyncedDataUpdated(cle);
        if (VARIANTE.equals(cle)) apparence = ZombiesSurvie.Tenue.de(entityData.get(VARIANTE));
        else if (ETAT.equals(cle)) etat = entityData.get(ETAT);
        else if (PROTECTIONS.equals(cle)) protections = entityData.get(PROTECTIONS);
        else return;
        versionCorps++;
    }

    /**
     * La tenue d'avant le 28/12 à laquelle ce zombie se rattache (« MILITAIRE », « VILLE_0 »...). Lue par réflexion par HeraliZ
     * Loot (butin des zombies) et par les quêtes du jour : ne jamais renommer, ne jamais lui faire rendre une tenue du 28/12.
     */
    public ZombiesSurvie.Tenue tenue() {
        return apparence.famille();
    }

    /** La tenue qui se dessine (une des 28 du 28/12). */
    public ZombiesSurvie.Tenue apparence() {
        return apparence.visuel();
    }

    /** Choisit la tenue ; le corps repart de l'état de départ de cette tenue. */
    public void tenue(ZombiesSurvie.Tenue t) {
        entityData.set(VARIANTE, t.ordinal());
        apparence = t;
        corps(Corps.de(t).etat0, 0);
        tenueChoisie = true;
    }

    public long etat() {
        return etat;
    }

    public int protections() {
        return protections;
    }

    /** Change le corps (serveur) : envoyé aux joueurs seulement si quelque chose a changé. */
    public void corps(long etat, int protections) {
        entityData.set(ETAT, etat);
        entityData.set(PROTECTIONS, protections);
        this.etat = etat;
        this.protections = protections;
    }

    /** Les blessures reçues depuis son arrivée ({@link Morceaux#acquis}), membres pendants compris. */
    public long blessures() {
        return Morceaux.acquis(Morceaux.effectif(etat), Morceaux.effectif(Corps.de(apparence).etat0));
    }

    /** Un des quatre dessins de blessure, le même pour tous les joueurs et pour toute la vie du zombie. */
    public int style() {
        return (int) (getUUID().getLeastSignificantBits() & 3L);
    }

    @Override
    public void addAdditionalSaveData(CompoundTag tag) {
        super.addAdditionalSaveData(tag);
        tag.putInt("HeralizTenue", entityData.get(VARIANTE));
        tag.putBoolean("HeralizTenueChoisie", tenueChoisie);
        tag.putLong("HeralizCorps", etat);
        tag.putInt("HeralizProtections", protections);
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        super.readAdditionalSaveData(tag);
        entityData.set(VARIANTE, tag.getInt("HeralizTenue"));
        apparence = ZombiesSurvie.Tenue.de(tag.getInt("HeralizTenue"));
        tenueChoisie = tag.contains("HeralizTenue") || tag.getBoolean("HeralizTenueChoisie");
        // zombie d'avant le 28/12 : pas de corps gardé, il prend celui de sa tenue
        if (tag.contains("HeralizCorps")) corps(tag.getLong("HeralizCorps"), tag.getInt("HeralizProtections"));
        else corps(Corps.de(apparence).etat0, 0);
        // sans tête, il ne marchait plus que quelques secondes : le serveur s'est arrêté ou il est sorti de la carte entre-temps
        if ((protections & Morceaux.SANS_TETE) != 0 && !level().isClientSide) setHealth(0f);
    }

    /** Pas de bebes ni de conversion en noye : un seul modele, une seule taille. */
    @Override
    public boolean isBaby() {
        return false;
    }

    @Override
    public void setBaby(boolean bebe) {
    }

    /** Ne brule jamais au soleil (le feu, les molotovs et la lave brulent toujours). */
    @Override
    protected boolean isSunSensitive() {
        return false;
    }

    @Override
    protected boolean convertsInWater() {
        return false;
    }

    /** Un zombie pousse ses voisins un tick sur {@value #POUSSE_RYTHME} (banc du 26/10 : dans une horde, chercher les
     *  voisins à pousser à chaque tick était la plus grosse part du coût d'un zombie). */
    public static final int POUSSE_RYTHME = 4;
    /** Au repos, le déplacement (gravité, collisions) n'est refait qu'un tick sur {@value #REPOS_RYTHME}. */
    public static final int REPOS_RYTHME = 10;

    /** Jamais écrasé par la foule (dégâts « entassement » de Minecraft au-delà de 24 créatures au même endroit) : une
     *  horde serrée autour d'un joueur ne se tue pas toute seule. */
    @Override
    public boolean hurt(DamageSource source, float amount) {
        if (source.is(DamageTypes.CRAMMING)) return false;
        return super.hurt(source, amount);
    }

    @Override
    protected void pushEntities() {
        if ((tickCount + getId()) % POUSSE_RYTHME == 0) super.pushEntities();
    }

    /**
     * Zombie au repos (serveur : posé au sol, sans cible, sans chemin, immobile, ni dans l'eau ni dans la lave) : son
     * déplacement n'est calculé qu'un tick sur {@value #REPOS_RYTHME} (le reste du temps il ne bouge pas de toute façon).
     * Un coup, une poussée, une cible ou un chemin le réveillent aussitôt.
     */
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
