package fr.heraliz.evenements.convoi;

import fr.heraliz.evenements.soldats.Escouades;
import fr.heraliz.noyau.api.ATerre;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;

import javax.annotation.Nullable;

/** Volume d'un véhicule du convoi, côté serveur (26/12) : il suit le trajet, écarte ce qui est devant lui, et rend compte des coups à son convoi. */
public final class VehiculeConvoiServeur extends VehiculeConvoi {
    @Nullable
    private ConvoiServeur convoi;

    public VehiculeConvoiServeur(EntityType<? extends VehiculeConvoi> t, Level level) {
        super(t, level);
    }

    void lier(ConvoiServeur c, int rang) {
        convoi = c;
        entityData.set(CONVOI, c.etat.id);
        entityData.set(RANG, (byte) rang);
        placer(level().getGameTime());
    }

    @Override
    public void tick() {
        super.tick();
        ConvoiServeur c = convoi;
        if (c == null || c.termine() || !placer(level().getGameTime())) {
            discard();
            return;
        }
        double v = c.etat.allure.vitesse(level().getGameTime());
        if (v > 0.04) ecarter(v);
    }

    /** En marche : ce qui est devant ou contre lui est jeté sur le côté (dégâts : au plus un coup par demi-seconde, règle du jeu). */
    private void ecarter(double v) {
        double cc = Math.cos(place.cap), sc = Math.sin(place.cap);
        for (Morceau m : morceaux) {
            AABB b = m.getBoundingBox();
            if (b.getXsize() < 0.1) continue;
            for (Entity e : level().getEntities(this, b.inflate(0.15, -0.1, 0.15))) {
                if (!(e instanceof LivingEntity x) || !x.isAlive() || Escouades.estSoldat(x) || x.isPassenger() || x instanceof Player p && (p.isSpectator() || p.isCreative())) continue;
                double dx = x.getX() - getX(), dz = x.getZ() - getZ(), cote = -dx * sc + dz * cc >= 0 ? 1 : -1;
                x.setDeltaMovement(cc * v * 0.9 - sc * cote * 0.42, 0.22, sc * v * 0.9 + cc * cote * 0.42);
                x.hurtMarked = true;
                if (v > 0.12 && !(x instanceof Player p && ATerre.aTerre(p))) x.hurt(level().damageSources().generic(), (float) (4 + v * 12));
            }
        }
    }

    @Override
    boolean touche(Morceau m, DamageSource source, float amount) {
        return convoi != null && convoi.touche(rang(), source, amount);
    }
}
