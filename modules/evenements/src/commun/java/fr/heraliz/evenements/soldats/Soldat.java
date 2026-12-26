package fr.heraliz.evenements.soldats;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.util.Mth;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityDimensions;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.PathfinderMob;
import net.minecraft.world.entity.Pose;
import net.minecraft.world.entity.ai.attributes.AttributeSupplier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import javax.annotation.Nullable;

/**
 * Soldat d'un événement (26/12 : convoi militaire, plateforme, cargo) : partie COMMUNE (docs/METHODE_CLIENT_SERVEUR.md §5).
 * Jamais un joueur. Ce que voient les joueurs : sa tenue, sa posture (debout, accroupi), s'il vise ou s'il recharge, et sa
 * place quand il est sur un objet mobile ({@link SupportMobile}). Ce qu'il décide est dans {@code SoldatServeur} (partie
 * serveur). Jamais enregistré avec la carte : après un redémarrage il n'en reste aucun, l'événement recrée les siens.
 */
public class Soldat extends PathfinderMob {
    /** Tenues : modèles écrits par modules/evenements/outils/soldats (même ordre que chez le joueur, ModelesSoldats). */
    public static final byte CASQUE = 0, CASQUE_2 = 1, CHEF = 2, LOURD = 3;
    private static final int ACCROUPI = 1, VISE = 2, RECHARGE = 4;

    static final EntityDataAccessor<Byte> TENUE = SynchedEntityData.defineId(Soldat.class, EntityDataSerializers.BYTE);
    static final EntityDataAccessor<Byte> GESTES = SynchedEntityData.defineId(Soldat.class, EntityDataSerializers.BYTE);
    static final EntityDataAccessor<String> SUPPORT = SynchedEntityData.defineId(Soldat.class, EntityDataSerializers.STRING);
    /** Place dans le repère de l'objet qui le porte. */
    static final EntityDataAccessor<Vector3f> LOCAL = SynchedEntityData.defineId(Soldat.class, EntityDataSerializers.VECTOR3);

    private static final EntityDimensions BAS = EntityDimensions.scalable(0.6f, 1.35f);

    /** Chez le joueur, sur un objet mobile : place affichée (repère de l'objet), au tick d'avant et maintenant. */
    private double lx, ly, lz, lxo, lyo, lzo;
    private boolean localPret;
    /** Chez le joueur : à quel point il est accroupi, vise ou recharge (0 à 1), au tick d'avant et maintenant. */
    public float bas, basO, vise, viseO, recharge, rechargeO;

    public Soldat(EntityType<? extends Soldat> type, Level level) {
        super(type, level);
        this.xpReward = 0;
        this.setMaxUpStep(1.0f);
    }

    public static AttributeSupplier.Builder attributs() {
        return Mob.createMobAttributes().add(Attributes.MAX_HEALTH, 30).add(Attributes.MOVEMENT_SPEED, 0.27).add(Attributes.FOLLOW_RANGE, 32)
                .add(Attributes.KNOCKBACK_RESISTANCE, 0.6).add(Attributes.ATTACK_DAMAGE, 0);
    }

    @Override
    protected void defineSynchedData() {
        super.defineSynchedData();
        entityData.define(TENUE, CASQUE);
        entityData.define(GESTES, (byte) 0);
        entityData.define(SUPPORT, "");
        entityData.define(LOCAL, new Vector3f());
    }

    // ------------------------------------------------------------------ lecture des deux côtés
    public byte tenue() {
        return entityData.get(TENUE);
    }

    public boolean lourd() {
        return tenue() == LOURD;
    }

    public boolean accroupi() {
        return (entityData.get(GESTES) & ACCROUPI) != 0;
    }

    public boolean vise() {
        return (entityData.get(GESTES) & VISE) != 0;
    }

    public boolean recharge() {
        return (entityData.get(GESTES) & RECHARGE) != 0;
    }

    protected void gestes(boolean accroupi, boolean vise, boolean recharge) {
        byte g = (byte) ((accroupi ? ACCROUPI : 0) | (vise ? VISE : 0) | (recharge ? RECHARGE : 0));
        if (entityData.get(GESTES) != g) entityData.set(GESTES, g);
        Pose p = accroupi ? Pose.CROUCHING : Pose.STANDING;
        if (getPose() != p) setPose(p);
    }

    /** L'objet mobile qui le porte, null au sol (ou objet pas encore connu de ce côté). */
    @Nullable
    public SupportMobile support() {
        String id = entityData.get(SUPPORT);
        return id.isEmpty() ? null : SupportsMobiles.de(level().isClientSide, id);
    }

    // ------------------------------------------------------------------ taille, bruits, règles
    @Override
    public EntityDimensions getDimensions(Pose pose) {
        return pose == Pose.CROUCHING ? BAS : super.getDimensions(pose);
    }

    @Override
    protected float getStandingEyeHeight(Pose pose, EntityDimensions d) {
        return pose == Pose.CROUCHING ? 1.17f : 1.62f;
    }

    @Override
    public HumanoidArm getMainArm() {
        return HumanoidArm.RIGHT;
    }

    @Override
    protected SoundEvent getHurtSound(DamageSource source) {
        return SoundEvents.PLAYER_HURT;
    }

    @Override
    protected SoundEvent getDeathSound() {
        return SoundEvents.PLAYER_DEATH;
    }

    @Override
    public boolean removeWhenFarAway(double d) {
        return false;
    }

    @Override
    public boolean requiresCustomPersistence() {
        return true;
    }

    /** Jamais écrit avec le tronçon : rien ne revient après un redémarrage. */
    @Override
    public boolean shouldBeSaved() {
        return false;
    }

    @Override
    public boolean canChangeDimensions() {
        return false;
    }

    @Override
    public boolean isPushable() {
        return !lourd() && entityData.get(SUPPORT).isEmpty();
    }

    @Override
    public boolean canBeLeashed(net.minecraft.world.entity.player.Player p) {
        return false;
    }

    @Override
    public void addAdditionalSaveData(CompoundTag t) {
        super.addAdditionalSaveData(t);
    }

    // ------------------------------------------------------------------ chez le joueur
    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide) return;
        basO = bas;
        viseO = vise;
        rechargeO = recharge;
        bas = vers(bas, accroupi(), 0.25f);
        vise = vers(vise, vise(), 0.25f);
        recharge = vers(recharge, recharge(), 0.2f);
        if (!entityData.get(SUPPORT).isEmpty()) suivreSupport();
    }

    private static float vers(float a, boolean oui, float pas) {
        return Mth.clamp(a + (oui ? pas : -pas), 0f, 1f);
    }

    /** Sur un objet mobile : la place dans son repère est lissée (3 ticks), puis remise dans le monde à l'heure du jeu. */
    private void suivreSupport() {
        Vector3f v = entityData.get(LOCAL);
        if (!localPret) {
            localPret = true;
            lx = lxo = v.x;
            ly = lyo = v.y;
            lz = lzo = v.z;
        }
        lxo = lx;
        lyo = ly;
        lzo = lz;
        lx += (v.x - lx) / 3;
        ly += (v.y - ly) / 3;
        lz += (v.z - lz) / 3;
        SupportMobile s = support();
        if (s == null) return;
        Vec3 a = s.versMonde(lxo, lyo, lzo, Heure.avant(level())), b = s.versMonde(lx, ly, lz, Heure.de(level()));
        setPos(b.x, b.y, b.z);
        xo = xOld = a.x;
        yo = yOld = a.y;
        zo = zOld = a.z;
    }

    /** Place exacte pour l'image (chez le joueur, sur un objet mobile) ; null au sol : celle du jeu suffit. */
    @Nullable
    public Vec3 placeImage(float partiel) {
        SupportMobile s = localPret ? support() : null;
        if (s == null) return null;
        return s.versMonde(Mth.lerp(partiel, lxo, lx), Mth.lerp(partiel, lyo, ly), Mth.lerp(partiel, lzo, lz), Heure.image(level(), partiel));
    }

    /** Sur un objet mobile, la place envoyée par le jeu (en retard sur l'objet) est ignorée : seulement le cap et le regard. */
    @Override
    public void lerpTo(double x, double y, double z, float yRot, float xRot, int pas, boolean saut) {
        if (!entityData.get(SUPPORT).isEmpty()) {
            super.lerpTo(getX(), getY(), getZ(), yRot, xRot, pas, saut);
            return;
        }
        super.lerpTo(x, y, z, yRot, xRot, pas, saut);
    }

    /** Neutre ici ; partie serveur : les dégâts et la mort. */
    @Override
    public boolean hurt(DamageSource source, float amount) {
        return !level().isClientSide && super.hurt(source, amount);
    }

    @Override
    public boolean isAlliedTo(Entity e) {
        return e instanceof Soldat || super.isAlliedTo(e);
    }
}
