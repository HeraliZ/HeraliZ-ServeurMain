package fr.heralisz.utils.zombies.animaux;

import fr.heralisz.utils.zombies.Peuplement;
import fr.heralisz.utils.zombies.ZombiesConfig;
import fr.heralisz.utils.zombies.animaux.ReglagesAnimaux.Caractere;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.DifficultyInstance;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.SpawnGroupData;
import net.minecraft.world.entity.ai.attributes.Attribute;
import net.minecraft.world.entity.ai.attributes.AttributeInstance;
import net.minecraft.world.entity.ai.attributes.AttributeModifier;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.goal.FloatGoal;
import net.minecraft.world.entity.ai.goal.Goal;
import net.minecraft.world.entity.ai.goal.MeleeAttackGoal;
import net.minecraft.world.entity.ai.goal.RandomLookAroundGoal;
import net.minecraft.world.entity.ai.goal.WaterAvoidingRandomStrollGoal;
import net.minecraft.world.entity.ai.goal.target.HurtByTargetGoal;
import net.minecraft.world.entity.ai.goal.target.NearestAttackableTargetGoal;
import net.minecraft.world.entity.ai.util.DefaultRandomPos;
import net.minecraft.world.entity.monster.Monster;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.EnumSet;
import java.util.UUID;

/**
 * Animal zombie côté serveur (28/12) : créé par {@code ZombiesSurvie.ANIMAL_USINE} dans les mondes du serveur ; le jeu des joueurs garde
 * {@link AnimalZombie}. Trois caractères ({@link ReglagesAnimaux}) :
 * <ul>
 * <li>meute (chien, loup, sanglier) : attaque le joueur qu'il voit, et prévient ceux de son espèce autour de lui ;</li>
 * <li>charge (cerf, bouc, vache) : ne s'en prend qu'au joueur qui l'approche ({@code approche} blocs) ou qui le blesse ;</li>
 * <li>paisible (chèvre, mouton, gazelle) : erre, s'écarte du joueur sans courir, ne mord que celui qui est collé à lui.</li>
 * </ul>
 * Coût : loin de tout joueur ({@code reveil} blocs, vu une fois par seconde), il dort : plus aucune IA (objectifs, chemins, regard), et son
 * déplacement n'est refait qu'un tick sur dix. Vie, vitesse, dégâts et vue viennent du fichier, posés quand l'espèce est choisie.
 */
public class AnimalZombieServeur extends AnimalZombie {
    private static final UUID VITESSE = UUID.fromString("5b0e3c52-7a41-4d0e-9a51-2812c0de0011");
    /** Ticks entre deux morsures d'un animal paisible. */
    private static final int MORSURE = 30;
    /** Ticks pendant lesquels un animal blessé reste éveillé. */
    private static final int EVEIL = 200;

    private boolean endormi, vieGardee;
    private int prochaineMorsure;
    /** Blessé : il reste éveillé jusqu'à ce tick, même sans joueur près de lui (tir de loin). */
    private int eveilleJusqua;
    @Nullable
    private Caractere caractere;
    /** Une alerte de meute en cours : celles qu'elle déclenche ne repartent pas. */
    private static boolean enAlerte;

    public AnimalZombieServeur(EntityType<? extends Monster> type, Level level) {
        super(type, level);
    }

    /** Les objectifs dépendent de l'espèce, inconnue à la création : posés par {@link #regler}. */
    @Override
    protected void registerGoals() {
    }

    @Override
    public void espece(Espece e) {
        super.espece(e);
        regler();
    }

    /** Vie, vitesse, dégâts, vue et objectifs de l'espèce, d'après le fichier de réglages. */
    public void regler() {
        ReglagesAnimaux.Fiche f = ReglagesAnimaux.fiche(espece());
        base(Attributes.MAX_HEALTH, f.vie());
        base(Attributes.MOVEMENT_SPEED, f.vitesse());
        base(Attributes.ATTACK_DAMAGE, f.degats());
        base(Attributes.FOLLOW_RANGE, f.vue());
        if (!vieGardee) setHealth(getMaxHealth());
        if (caractere != f.caractere()) objectifs(f.caractere());
        effets();
    }

    private void base(Attribute quoi, double v) {
        AttributeInstance a = getAttribute(quoi);
        if (a != null && a.getBaseValue() != v) a.setBaseValue(v);
    }

    private void objectifs(Caractere c) {
        caractere = c;
        goalSelector.removeAllGoals(g -> true);
        targetSelector.removeAllGoals(g -> true);
        goalSelector.addGoal(0, new FloatGoal(this));
        if (c == Caractere.PAISIBLE) {
            goalSelector.addGoal(2, new Ecart(this));
        } else {
            goalSelector.addGoal(2, new MeleeAttackGoal(this, c == Caractere.CHARGE ? 1.25 : 1.0, false));
            targetSelector.addGoal(1, new HurtByTargetGoal(this));
            targetSelector.addGoal(2, c == Caractere.MEUTE ? new NearestAttackableTargetGoal<>(this, Player.class, 10, true, false, null)
                    : new NearestAttackableTargetGoal<>(this, Player.class, 10, true, false, this::tropPres));
        }
        goalSelector.addGoal(5, new WaterAvoidingRandomStrollGoal(this, 0.6));
        goalSelector.addGoal(6, new RandomLookAroundGoal(this));
    }

    private boolean tropPres(LivingEntity joueur) {
        double d = ReglagesAnimaux.lus().approche();
        return distanceToSqr(joueur) <= d * d;
    }

    /** /summon sans données, œuf : une espèce au hasard. */
    @Override
    @Nullable
    public SpawnGroupData finalizeSpawn(ServerLevelAccessor monde, DifficultyInstance difficulte, MobSpawnType raison, @Nullable SpawnGroupData donnees,
                                        @Nullable CompoundTag tag) {
        if (!especeChoisie) espece(Espece.de(random.nextInt(Espece.nombre())));
        return super.finalizeSpawn(monde, difficulte, raison, donnees, tag);
    }

    @Override
    public void readAdditionalSaveData(CompoundTag tag) {
        vieGardee = tag.contains("Health", 99);
        super.readAdditionalSaveData(tag);
        if (!especeChoisie) espece(Espece.de(random.nextInt(Espece.nombre())));
        else regler();
        vieGardee = false;
    }

    // ------------------------------------------------------------------------------------------------ sommeil
    /** Endormi : Minecraft ne fait plus tourner son IA (objectifs, chemins, regard) ; la gravité et les poussées restent. */
    @Override
    protected boolean isImmobile() {
        return endormi || super.isImmobile();
    }

    @Override
    public void aiStep() {
        if (!level().isClientSide && (tickCount + getId()) % 20 == 0 && isAlive() && !isNoAi()) veille();
        super.aiStep();
    }

    /** Une fois par seconde : dort-il (aucun joueur près, aucune cible) ? Paisible : mord le joueur collé à lui. */
    private void veille() {
        ReglagesAnimaux.Reglages r = ReglagesAnimaux.lus();
        Player p = level().getNearestPlayer(getX(), getY(), getZ(), r.reveil(), false);
        boolean dort = p == null && getTarget() == null && tickCount >= eveilleJusqua && !isInWater();
        if (dort && !endormi) {
            getNavigation().stop();
            setZza(0f);
            setXxa(0f);
            setAggressive(false);
        }
        endormi = dort;
        if (p == null || caractere != Caractere.PAISIBLE || tickCount < prochaineMorsure) return;
        double portee = getBbWidth() * 0.5 + p.getBbWidth() * 0.5 + 0.6;
        if (distanceToSqr(p) > portee * portee || !hasLineOfSight(p)) return;
        prochaineMorsure = tickCount + MORSURE;
        getLookControl().setLookAt(p, 30f, 30f);
        swing(InteractionHand.MAIN_HAND);
        doHurtTarget(p);
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        endormi = false;
        eveilleJusqua = tickCount + EVEIL;
        return super.hurt(source, amount);
    }

    /** Une cible : il se réveille ; en meute, ceux de son espèce autour de lui la prennent aussi (une recherche par cible prise). */
    @Override
    public void setTarget(@Nullable LivingEntity cible) {
        LivingEntity avant = getTarget();
        super.setTarget(cible);
        if (cible == null || avant == cible || getTarget() != cible) return;
        endormi = false;
        if (caractere != Caractere.MEUTE || enAlerte) return;
        enAlerte = true;
        try {
            for (AnimalZombie a : level().getEntitiesOfClass(AnimalZombie.class, getBoundingBox().inflate(12.0, 4.0, 12.0))) {
                if (a != this && a.espece() == espece() && a.isAlive() && a.getTarget() == null) a.setTarget(cible);
            }
        } finally {
            enAlerte = false;
        }
    }

    // ------------------------------------------------------------------------------------------------ blessures
    /**
     * Vitesse d'après les pattes abîmées depuis son arrivée : une patte à l'os ou partie, il boite ; deux parties, il se traîne (mêmes
     * nombres que les zombies : {@code vitesse_boite}, {@code vitesse_rampe}). Réglé quand le corps change : rien par tick.
     */
    public void effets() {
        int e = etat();
        double f = MorceauxAnimal.parties(e) >= 2 ? ZombiesConfig.VITESSE_RAMPE.get()
                : MorceauxAnimal.cassees(e, CorpsAnimal.de(espece()).etat0) >= 1 ? ZombiesConfig.VITESSE_BOITE.get() : 1.0;
        AttributeInstance a = getAttribute(Attributes.MOVEMENT_SPEED);
        if (a == null) return;
        AttributeModifier avant = a.getModifier(VITESSE);
        double v = f - 1.0;
        if (avant != null) {
            if (Math.abs(avant.getAmount() - v) < 1.0e-6) return;
            a.removeModifier(VITESSE);
        }
        if (v < -1.0e-6) a.addPermanentModifier(new AttributeModifier(VITESSE, "heraliz_animal_vitesse", v, AttributeModifier.Operation.MULTIPLY_TOTAL));
    }

    // ------------------------------------------------------------------------------------------------ divers
    @Override
    public int getExperienceReward() {
        return ZombiesConfig.XP.get() ? super.getExperienceReward() : 0;
    }

    /** Un animal du peuplement n'est jamais écrit dans le monde, comme les zombies : sa place revient à son secteur. */
    @Override
    public boolean shouldBeSaved() {
        return !getTags().contains(Peuplement.TAG) && super.shouldBeSaved();
    }

    /**
     * L'animal paisible s'écarte du joueur qui vient trop près, sans courir (il boite). Le joueur le plus proche est cherché une fois toutes
     * les dix ticks dans la liste des joueurs du monde, jamais parmi les entités.
     */
    private static final class Ecart extends Goal {
        private final AnimalZombieServeur a;
        private int prochain;

        Ecart(AnimalZombieServeur a) {
            this.a = a;
            setFlags(EnumSet.of(Flag.MOVE));
        }

        @Override
        public boolean canUse() {
            if (a.tickCount < prochain) return false;
            prochain = a.tickCount + 10;
            Player p = a.level().getNearestPlayer(a.getX(), a.getY(), a.getZ(), 7.0, true);
            if (p == null && a.getLastHurtByMob() == null) return false;
            Vec3 de = p != null ? p.position() : a.getLastHurtByMob().position();
            Vec3 ou = DefaultRandomPos.getPosAway(a, 10, 5, de);
            return ou != null && a.getNavigation().moveTo(ou.x, ou.y, ou.z, 0.9);
        }

        @Override
        public boolean canContinueToUse() {
            return !a.getNavigation().isDone();
        }

        @Override
        public void stop() {
            a.getNavigation().stop();
        }
    }
}
