package fr.heraliz.evenements.soldats;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Vector3f;

import javax.annotation.Nullable;

/**
 * Corps d'un soldat d'événement (26/12) : clic droit, on le fouille. Une entité simple, comme les corps des joueurs
 * ({@code heraliz_corps}) : ni IA ni physique. Son contenu n'existe que sur le serveur ({@code SoldatMortServeur}) ; son arme
 * n'y est jamais. Jamais enregistré avec la carte.
 */
public class SoldatMort extends Entity {
    static final EntityDataAccessor<Byte> TENUE = SynchedEntityData.defineId(SoldatMort.class, EntityDataSerializers.BYTE);
    static final EntityDataAccessor<Boolean> VIDE = SynchedEntityData.defineId(SoldatMort.class, EntityDataSerializers.BOOLEAN);
    static final EntityDataAccessor<String> SUPPORT = SynchedEntityData.defineId(SoldatMort.class, EntityDataSerializers.STRING);
    static final EntityDataAccessor<Vector3f> LOCAL = SynchedEntityData.defineId(SoldatMort.class, EntityDataSerializers.VECTOR3);

    public SoldatMort(EntityType<? extends SoldatMort> t, Level level) {
        super(t, level);
        this.blocksBuilding = false;
    }

    @Override
    protected void defineSynchedData() {
        entityData.define(TENUE, Soldat.CASQUE);
        entityData.define(VIDE, false);
        entityData.define(SUPPORT, "");
        entityData.define(LOCAL, new Vector3f());
    }

    public byte tenue() {
        return entityData.get(TENUE);
    }

    /** Déjà fouillé jusqu'au bout. */
    public boolean vide() {
        return entityData.get(VIDE);
    }

    @Nullable
    public SupportMobile support() {
        String id = entityData.get(SUPPORT);
        return id.isEmpty() ? null : SupportsMobiles.de(level().isClientSide, id);
    }

    /** Place exacte pour l'image, sur un objet mobile ; null au sol. */
    @Nullable
    public Vec3 placeImage(float partiel) {
        SupportMobile s = support();
        if (s == null) return null;
        Vector3f v = entityData.get(LOCAL);
        return s.versMonde(v.x, v.y, v.z, Heure.image(level(), partiel));
    }

    @Override
    public void tick() {
        // ni feu, ni eau, ni portail, ni chute : la partie serveur compte son temps
        if (level().isClientSide && !entityData.get(SUPPORT).isEmpty()) {
            Vec3 p = placeImage(1f);
            if (p != null) setPos(p.x, p.y, p.z);
        }
    }

    @Override
    public InteractionResult interact(Player p, InteractionHand main) {
        if (main != InteractionHand.MAIN_HAND) return InteractionResult.PASS;
        if (level().isClientSide) return InteractionResult.SUCCESS;
        if (p instanceof ServerPlayer sp) fouiller(sp);
        return InteractionResult.CONSUME;
    }

    /** Neutre ici ; partie serveur : l'écran de fouille. */
    void fouiller(ServerPlayer p) {
    }

    /** Boîte basse qui suit le corps couché, facile à viser ; on marche dessus sans se cogner. */
    @Override
    protected AABB makeBoundingBox() {
        double a = Math.toRadians(getYRot()), ex = Math.abs(Math.sin(a)) * 0.5 + 0.5, ez = Math.abs(Math.cos(a)) * 0.5 + 0.5;
        return new AABB(getX() - ex, getY(), getZ() - ez, getX() + ex, getY() + 0.45, getZ() + ez);
    }

    @Override
    public boolean isPickable() {
        return !isRemoved();
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    public boolean isAttackable() {
        return false;
    }

    @Override
    public boolean skipAttackInteraction(Entity e) {
        return true;
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        return false;
    }

    @Override
    public boolean displayFireAnimation() {
        return false;
    }

    @Override
    public boolean canChangeDimensions() {
        return false;
    }

    @Override
    public boolean shouldBeSaved() {
        return false;
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag t) {
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag t) {
    }
}
