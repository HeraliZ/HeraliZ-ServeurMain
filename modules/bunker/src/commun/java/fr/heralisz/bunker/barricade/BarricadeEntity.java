package fr.heralisz.bunker.barricade;

import net.minecraft.core.particles.BlockParticleOption;
import net.minecraft.core.particles.ParticleTypes;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.Packet;
import net.minecraft.network.protocol.game.ClientGamePacketListener;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.entity.PartEntity;
import net.minecraftforge.network.NetworkHooks;

/**
 * Barricade en bois façon Rust : posée au point exact cliqué, orientée selon le regard (angle libre, pas seulement
 * N/S/E/O). La collision est faite d'un segment (PartEntity) par rondin : ils arrêtent joueurs et balles.
 * 150 PV, s'abîme visuellement (4 états) et se brise à 0.
 */
public class BarricadeEntity extends Entity {
   public static final float MAX_HP = 150.0F;
   /**
    * Segments de collision le long de la barricade (un tous les {@link #LOG_STEP} px). 14/10 : hauteurs prises sur le
    * modèle « mur de rondins couchés » (outils/BarricadeModele.java) au lieu de l'ancienne palissade à pointes, qui
    * dépassait le mur de 4 à 8 px : un joueur qui sautait derrière voyait par-dessus le mur sans pouvoir être touché.
    * Mur : dessus du rondin du haut ({@link #MUR_H}) ; les trois poteaux (segments 0, 4 et 8) : leur hauteur ({@link #POTEAU_H}).
    */
   public static final int LOGS = 9;
   /** Dessus du mur de rondins couchés et des poteaux (px). */
   public static final float MUR_H = 37.2F, POTEAU_H = 44.0F;
   /** Épaisseur d'un segment, écart entre deux segments (px). */
   public static final float LOG_D = 4.6F, LOG_STEP = 4.8F;
   /** Position des jambes de force le long de la barricade (px depuis le centre). */
   public static final float LEG_X = 16.0F;
   private static final int SEGMENTS = LOGS;
   private static final EntityDataAccessor<Float> HP = SynchedEntityData.defineId(BarricadeEntity.class, EntityDataSerializers.FLOAT);
   /** Pente du sol qu'elle suit, le long et vers l'arrière ({@link BarricadePlacement.Result}) ; 0 : posée à plat, ou avant le 24/12. */
   private static final EntityDataAccessor<Float> PENTE = SynchedEntityData.defineId(BarricadeEntity.class, EntityDataSerializers.FLOAT);
   private static final EntityDataAccessor<Float> TRAVERS = SynchedEntityData.defineId(BarricadeEntity.class, EntityDataSerializers.FLOAT);
   private final BarricadePart[] parts = new BarricadePart[SEGMENTS];
   /** 23/12 : une barricade posée par un joueur disparaît au bout de ce temps (elle ne se ramasse pas, sinon elle restait toujours). */
   private static final long DUREE_MS = 24 * 3_600_000L;
   /** Heure de pose par un joueur en survie ; 0 : posée par le staff, ou avant le 23/12 : elle reste. */
   private long poseeLe;

   void dater() {
      this.poseeLe = System.currentTimeMillis();
   }

   public BarricadeEntity(EntityType<? extends BarricadeEntity> type, Level level) {
      super(type, level);
      for (int i = 0; i < SEGMENTS; i++) {
         this.parts[i] = new BarricadePart(this, LOG_D / 16F, hauteur(i) / 16F);
      }
      this.setId(ENTITY_COUNTER.getAndAdd(this.parts.length + 1) + 1);
   }

   @Override
   public void setId(int id) {
      super.setId(id);
      for (int i = 0; i < this.parts.length; i++) {
         this.parts[i].setId(id + i + 1);
      }
   }

   @Override
   protected void defineSynchedData() {
      this.entityData.define(HP, MAX_HP);
      this.entityData.define(PENTE, 0.0F);
      this.entityData.define(TRAVERS, 0.0F);
   }

   void incliner(float pente, float travers) {
      this.entityData.set(PENTE, pente);
      this.entityData.set(TRAVERS, travers);
   }

   /** Montée des rondins le long de la barricade (blocs par bloc). */
   public float pente() {
      return this.entityData.get(PENTE);
   }

   /** Montée du sol vers l'arrière (jambes de force). */
   public float travers() {
      return this.entityData.get(TRAVERS);
   }

   public float hp() {
      return this.entityData.get(HP);
   }

   /** 0 = intacte ... 3 = très abîmée. */
   public int damageStage() {
      float r = this.hp() / MAX_HP;
      return r > 0.75F ? 0 : r > 0.5F ? 1 : r > 0.25F ? 2 : 3;
   }

   /** Hauteur du segment i (px) : poteau aux deux bouts et au milieu, mur ailleurs. */
   public static float hauteur(int i) {
      return i == 0 || i == LOGS / 2 || i == LOGS - 1 ? POTEAU_H : MUR_H;
   }

   /** Décalage (en blocs) du centre du rondin i depuis le centre de la barricade, le long de celle-ci. */
   public static double logOffset(int i) {
      return (i - (LOGS - 1) / 2.0) * LOG_STEP / 16.0;
   }

   /**
    * Place les segments le long de la barricade (perpendiculaire au regard de celui qui l'a posée), chacun à la hauteur des rondins
    * dessinés à cet endroit : joueurs et balles touchent ce qu'on voit, en pente aussi.
    */
   private void placeParts() {
      Vec3 along = BarricadePlacement.along(this.getYRot());
      for (int i = 0; i < SEGMENTS; i++) {
         Vec3 p = this.position().add(along.scale(logOffset(i)));
         double y = p.y + this.pente() * logOffset(i);
         this.parts[i].setPos(p.x, y, p.z);
         this.parts[i].xo = this.parts[i].xOld = p.x;
         this.parts[i].yo = this.parts[i].yOld = y;
         this.parts[i].zo = this.parts[i].zOld = p.z;
      }
   }

   /** Position et angle pour lesquels les segments sont placés (NaN : jamais placés). */
   private double partsX = Double.NaN, partsY, partsZ;
   private float partsYaw, partsPente;

   @Override
   public void tick() {
      super.tick();
      // 01/11 (perf) : une barricade ne bouge pas ; ses 9 segments ne sont replacés que si elle a bougé ou tourné (avant :
      // à chaque tick, 18 vecteurs et 9 boîtes neufs par barricade chargée, côté serveur comme côté joueur)
      if (this.getX() != this.partsX || this.getY() != this.partsY || this.getZ() != this.partsZ || this.getYRot() != this.partsYaw || this.pente() != this.partsPente) {
         this.placeParts();
         this.partsX = this.getX();
         this.partsY = this.getY();
         this.partsZ = this.getZ();
         this.partsYaw = this.getYRot();
         this.partsPente = this.pente();
      }
      if (this.poseeLe > 0L && this.tickCount % 1200 == 20 && !this.level().isClientSide
            && System.currentTimeMillis() - this.poseeLe > DUREE_MS) {
         this.discard();
      }
   }

   @Override
   public boolean hurt(DamageSource source, float amount) {
      if (this.isInvulnerableTo(source) || this.level().isClientSide || this.isRemoved()) {
         return false;
      }
      // à la main / au corps à corps : ~10 coups pour la casser
      if (source.getDirectEntity() instanceof net.minecraft.world.entity.player.Player) {
         amount = Math.max(amount, 15.0F);
      }
      float hp = this.hp() - amount;
      ServerLevel level = (ServerLevel) this.level();
      level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.OAK_PLANKS.defaultBlockState()),
         this.getX(), this.getY() + 1.0, this.getZ(), 6, 0.6, 0.5, 0.6, 0.05);
      if (hp <= 0) {
         level.sendParticles(new BlockParticleOption(ParticleTypes.BLOCK, Blocks.OAK_PLANKS.defaultBlockState()),
            this.getX(), this.getY() + 1.0, this.getZ(), 60, 0.9, 0.8, 0.9, 0.15);
         this.playSound(SoundEvents.WOOD_BREAK, 1.2F, 0.7F);
         this.discard();
      } else {
         this.entityData.set(HP, hp);
         this.level().playSound(null, this.blockPosition(), SoundEvents.WOOD_HIT, SoundSource.BLOCKS, 0.8F, 0.8F + this.random.nextFloat() * 0.3F);
      }
      return true;
   }

   /**
    * Boite de visibilite : toute la barricade (l'entite elle-meme ne fait que 0,4 bloc, la barricade disparaissait au bord
    * de l'ecran).
    */
   @Override
   public net.minecraft.world.phys.AABB getBoundingBoxForCulling() {
      double haut = 1.6 * Math.abs(this.pente()) + 0.6 * Math.abs(this.travers());
      return new net.minecraft.world.phys.AABB(this.getX() - 1.7, this.getY() - haut, this.getZ() - 1.7, this.getX() + 1.7, this.getY() + 3.0 + haut, this.getZ() + 1.7);
   }

   @Override
   public boolean isPickable() {
      return !this.isRemoved();
   }

   @Override
   public boolean isMultipartEntity() {
      return true;
   }

   @Override
   public PartEntity<?>[] getParts() {
      return this.parts;
   }

   @Override
   protected void readAdditionalSaveData(CompoundTag tag) {
      if (tag.contains("Hp")) {
         this.entityData.set(HP, tag.getFloat("Hp"));
      }
      this.poseeLe = tag.getLong("PoseeLe");
      this.incliner(tag.getFloat("Pente"), tag.getFloat("Travers"));   // absents (posée avant le 24/12) : 0
   }

   @Override
   protected void addAdditionalSaveData(CompoundTag tag) {
      tag.putFloat("Hp", this.hp());
      if (this.pente() != 0.0F || this.travers() != 0.0F) {
         tag.putFloat("Pente", this.pente());
         tag.putFloat("Travers", this.travers());
      }
      if (this.poseeLe > 0L) {
         tag.putLong("PoseeLe", this.poseeLe);
      }
   }

   @Override
   public Packet<ClientGamePacketListener> getAddEntityPacket() {
      return NetworkHooks.getEntitySpawningPacket(this);
   }
}
