package fr.heraliz.airstrike.entity;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.protocol.game.ClientboundAddEntityPacket;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.core.registries.Registries;
import net.minecraft.tags.TagKey;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;

/**
 * Invisible entity carrying a lingering area effect: smoke screen, toxic gas, napalm fire or signal smoke.
 * The server applies the gameplay effects, clients emit the particles.
 */
public class EffectCloudEntity extends Entity {
    public static final int SMOKE = 0;
    public static final int GAS = 1;
    public static final int NAPALM = 2;
    public static final int MARKER = 3;

    /** Helmets protecting against the toxic gas (fill it with your gas masks). */
    public static final TagKey<Item> GAS_MASKS = TagKey.create(Registries.ITEM, new ResourceLocation("airstrike", "gas_masks"));

    static final EntityDataAccessor<Integer> KIND = SynchedEntityData.defineId(EffectCloudEntity.class, EntityDataSerializers.INT);
    static final EntityDataAccessor<Float> RADIUS = SynchedEntityData.defineId(EffectCloudEntity.class, EntityDataSerializers.FLOAT);
    static final EntityDataAccessor<Integer> DURATION = SynchedEntityData.defineId(EffectCloudEntity.class, EntityDataSerializers.INT);
    static final EntityDataAccessor<Integer> COLOR = SynchedEntityData.defineId(EffectCloudEntity.class, EntityDataSerializers.INT);
    static final EntityDataAccessor<Integer> AGE = SynchedEntityData.defineId(EffectCloudEntity.class, EntityDataSerializers.INT);

    int age;

    /**
     * What a cloud looks like ({@code client.Nuages}), plugged in by PartieClient (docs/METHODE_CLIENT_SERVEUR.md §6). Never null on a physical
     * client; null elsewhere (nothing drawn).
     */
    public interface RenduNuage {
        void tick(EffectCloudEntity nuage);
    }

    public static volatile RenduNuage RENDU;
    /** Clouds currently loaded on this client: the fog lookup is skipped when there are none. */
    private static int clientClouds;

    public EffectCloudEntity(EntityType<? extends EffectCloudEntity> type, Level level) {
        super(type, level);
        this.noPhysics = true;
    }

    @Override
    public void onAddedToWorld() {
        super.onAddedToWorld();
        if (level().isClientSide) clientClouds++;
    }

    @Override
    public void onRemovedFromWorld() {
        super.onRemovedFromWorld();
        if (level().isClientSide) clientClouds = Math.max(0, clientClouds - 1);
    }

    public static boolean anyOnClient() {
        return clientClouds > 0;
    }

    /** Leaving the world (the client level is dropped without removing its entities one by one). */
    public static void resetClientCount() {
        clientClouds = 0;
    }

    @Override
    protected void defineSynchedData() {
        this.entityData.define(KIND, SMOKE);
        this.entityData.define(RADIUS, 5.0f);
        this.entityData.define(DURATION, 600);
        this.entityData.define(COLOR, 0xDDDDDD);
        this.entityData.define(AGE, 0);
    }

    public int getKind() {
        return entityData.get(KIND);
    }

    public float getRadius() {
        return entityData.get(RADIUS);
    }

    public int getDuration() {
        return entityData.get(DURATION);
    }

    public int getColor() {
        return entityData.get(COLOR);
    }

    public int getAge() {
        return age;
    }

    /** 0..1 intensity: quick fade-in, long plateau, fade-out over the last 20%. */
    public float intensity() {
        float d = Math.max(1, getDuration());
        float t = age / d;
        float in = getKind() == GAS ? Mth.clamp(age / 60f, 0f, 1f) : Mth.clamp(age / 10f, 0f, 1f);
        float out = Mth.clamp((1f - t) / 0.2f, 0f, 1f);
        return in * out;
    }

    /** Current effective radius (gas slowly spreads). */
    public float effectiveRadius() {
        float r = getRadius();
        if (getKind() == GAS) return r * (0.45f + 0.55f * Mth.clamp(age / 120f, 0f, 1f));
        return r;
    }

    private static float smoothstep(double a, double b, double x) {
        double t = Mth.clamp((x - a) / (b - a), 0.0, 1.0);
        return (float) (t * t * (3.0 - 2.0 * t));
    }

    /** How deep a point is inside the visible cloud, 0..1 (client fog). */
    public float fogDensityAt(Vec3 p) {
        int kind = getKind();
        if (kind != SMOKE && kind != GAS) return 0f;
        double dx = p.x - getX(), dz = p.z - getZ();
        double h = Math.sqrt(dx * dx + dz * dz) / Math.max(0.5f, effectiveRadius());
        double dy = p.y - getY();
        double top = kind == GAS ? 3.4 : 6.0;
        float horizontal = 1f - smoothstep(0.55, 1.1, h);
        float vertical = (1f - smoothstep(top - 1.5, top + 1.0, dy)) * smoothstep(-2.5, -0.8, dy);
        return horizontal * vertical * intensity();
    }

    @Override
    public void tick() {
        super.tick();
        if (!level().isClientSide) {
            tickServeur();
        } else {
            int synced = entityData.get(AGE);
            if (Math.abs(synced - age) > 25) age = synced;
            age++;
            clientParticles();
        }
    }

    /** Server tick (lifetime, gameplay effects, napalm fire, hiss): EffectCloudEntityServeur. Neutral here. */
    void tickServeur() {
    }

    // ------------------------------------------------------------------------------------------------------------
    // Client visuals: {@code client.Nuages}, plugged in by PartieClient (26/12)

    void clientParticles() {
        RenduNuage r = RENDU;
        if (r != null) r.tick(this);
    }

    // ------------------------------------------------------------------------------------------------------------

    @Override
    public boolean isPickable() {
        return false;
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    public boolean shouldRenderAtSqrDistance(double distSqr) {
        return distSqr < 256 * 256;
    }

    // Save data: EffectCloudEntityServeur (server part). Neutral here (abstract in Entity).
    @Override
    protected void readAdditionalSaveData(CompoundTag tag) {
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag tag) {
    }

    @Override
    public Packet<ClientGamePacketListener> getAddEntityPacket() {
        return new ClientboundAddEntityPacket(this);
    }
}
