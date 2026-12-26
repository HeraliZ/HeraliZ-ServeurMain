package fr.heraliz.evenements.convoi;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.protocol.game.ClientboundAddEntityPacket;
import net.minecraft.network.syncher.EntityDataAccessor;
import net.minecraft.network.syncher.EntityDataSerializers;
import net.minecraft.network.syncher.SynchedEntityData;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraftforge.entity.PartEntity;

import javax.annotation.Nullable;

/**
 * Le volume d'un véhicule du convoi près des joueurs (26/12) : quelques boîtes qui arrêtent les balles et, à l'arrêt, les
 * joueurs. Il ne se dessine pas (le jeu du joueur dessine le véhicule d'après {@link EtatConvoi}, de bien plus loin) et
 * n'existe que quand quelqu'un est assez près : un convoi qui roule sans personne autour n'est qu'un calcul. Sa place vient
 * toujours du trajet et de l'heure, des deux côtés, jamais d'un paquet de position. Jamais enregistré avec la carte.
 */
public class VehiculeConvoi extends Entity {
    static final EntityDataAccessor<Integer> CONVOI = SynchedEntityData.defineId(VehiculeConvoi.class, EntityDataSerializers.INT);
    static final EntityDataAccessor<Byte> RANG = SynchedEntityData.defineId(VehiculeConvoi.class, EntityDataSerializers.BYTE);
    /** Assez de morceaux pour le plus long ; ceux en trop restent vides. */
    static final int MORCEAUX = 4;

    final Morceau[] morceaux = new Morceau[MORCEAUX];
    protected final Trajets.Place place = new Trajets.Place();
    private final double[] travail = new double[3];
    private Vehicule type;

    public VehiculeConvoi(EntityType<? extends VehiculeConvoi> t, Level level) {
        super(t, level);
        this.noPhysics = true;
        this.blocksBuilding = false;
        for (int i = 0; i < MORCEAUX; i++) morceaux[i] = new Morceau(this, i);
        // numéros des morceaux = celui du véhicule + 1, + 2… : le jeu du joueur recrée les mêmes (comme l'épave de l'hélicoptère)
        this.setId(ENTITY_COUNTER.getAndAdd(MORCEAUX + 1) + 1);
    }

    @Override
    public void setId(int id) {
        super.setId(id);
        if (morceaux == null) return;
        for (int i = 0; i < MORCEAUX; i++) if (morceaux[i] != null) morceaux[i].setId(id + i + 1);
    }

    @Override
    protected void defineSynchedData() {
        entityData.define(CONVOI, 0);
        entityData.define(RANG, (byte) 0);
    }

    @Nullable
    public EtatConvoi etat() {
        return EtatsConvoi.de(level().isClientSide, entityData.get(CONVOI));
    }

    public int rang() {
        return entityData.get(RANG);
    }

    /** À l'arrêt : on se cogne dedans. En marche : il bouscule (serveur), on ne reste pas collé à lui. */
    public boolean solide() {
        EtatConvoi e = etat();
        return e != null && e.allure.arrete(level().getGameTime());
    }

    /** Pose le véhicule et ses boîtes à l'heure du jeu. Faux : convoi inconnu de ce côté pour l'instant. */
    public boolean placer(double temps) {
        EtatConvoi e = etat();
        if (e == null || rang() >= e.membres.length) return false;
        type = e.membres[rang()].type;
        e.placer(rang(), temps, place, travail);
        setPos(place.x, place.y, place.z);
        setYRot(place.lacet());
        yRotO = getYRot();
        for (int i = 0; i < MORCEAUX; i++) morceaux[i].poser(type, place, travail);
        return true;
    }

    @Override
    public void tick() {
        xo = xOld = getX();
        yo = yOld = getY();
        zo = zOld = getZ();
        if (level().isClientSide) placer(fr.heraliz.evenements.soldats.Heure.de(level()));
    }

    /** Une de ses boîtes touche-t-elle celle-là ? */
    public boolean gene(AABB b) {
        for (Morceau m : morceaux) if (m.getBoundingBox().intersects(b)) return true;
        return false;
    }

    /** Balle ou coup sur un morceau : neutre ici, compté par la partie serveur. */
    boolean touche(Morceau m, DamageSource source, float amount) {
        return false;
    }

    @Override
    public void recreateFromPacket(ClientboundAddEntityPacket p) {
        super.recreateFromPacket(p);
        for (Morceau m : morceaux) m.setPos(getX(), getY(), getZ());
    }

    /** Les places envoyées par le jeu sont ignorées : la sienne se calcule. */
    @Override
    public void lerpTo(double x, double y, double z, float yRot, float xRot, int pas, boolean saut) {
    }

    @Override
    public boolean isMultipartEntity() {
        return true;
    }

    @Override
    public PartEntity<?>[] getParts() {
        return morceaux;
    }

    @Override
    public boolean isPickable() {
        return false;
    }

    @Override
    public boolean isPushable() {
        return false;
    }

    @Override
    public boolean hurt(DamageSource source, float amount) {
        return false;
    }

    @Override
    public boolean shouldBeSaved() {
        return false;
    }

    @Override
    public boolean canChangeDimensions() {
        return false;
    }

    @Override
    protected void readAdditionalSaveData(CompoundTag t) {
    }

    @Override
    protected void addAdditionalSaveData(CompoundTag t) {
    }

    /** Une boîte du véhicule, d'aplomb (elle ne tourne pas : plusieurs, les unes derrière les autres, suivent sa longueur). */
    public static final class Morceau extends PartEntity<VehiculeConvoi> {
        public final VehiculeConvoi vehicule;
        public final int rang;
        private double cote, bas, haut;

        Morceau(VehiculeConvoi v, int rang) {
            super(v);
            this.vehicule = v;
            this.rang = rang;
            this.noPhysics = true;
        }

        void poser(Vehicule t, Trajets.Place p, double[] o) {
            if (rang >= t.boites.length) {
                cote = 0;
                setPos(p.x, p.y, p.z);
                return;
            }
            float[] b = t.boites[rang];
            p.versMonde(b[0], 0, 0, o);
            // un carré d'aplomb, un peu plus petit quand le véhicule est en biais : ses coins ne dépassent pas trop du modèle
            double biais = Math.abs(Math.sin(2 * p.cap));
            cote = b[2] * (1 - 0.10 * biais);
            bas = b[1];
            haut = b[3];
            setPos(o[0], o[1], o[2]);
            xo = xOld = o[0];
            yo = yOld = o[1];
            zo = zOld = o[2];
        }

        @Override
        protected AABB makeBoundingBox() {
            double r = cote / 2;
            return new AABB(getX() - r, getY() + bas, getZ() - r, getX() + r, getY() + Math.max(bas, haut), getZ() + r);
        }

        @Override
        protected void defineSynchedData() {
        }

        @Override
        protected void readAdditionalSaveData(CompoundTag t) {
        }

        @Override
        protected void addAdditionalSaveData(CompoundTag t) {
        }

        @Override
        public boolean canBeCollidedWith() {
            return cote > 0 && vehicule.solide();
        }

        @Override
        public boolean isPickable() {
            return cote > 0;
        }

        @Override
        public boolean hurt(DamageSource source, float amount) {
            return vehicule.touche(this, source, amount);
        }

        @Override
        public boolean is(Entity e) {
            return this == e || vehicule == e;
        }

        @Override
        public boolean shouldBeSaved() {
            return false;
        }
    }
}
