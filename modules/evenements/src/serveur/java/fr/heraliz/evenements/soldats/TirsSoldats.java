package fr.heraliz.evenements.soldats;

import com.tacz.guns.api.entity.IGunOperator;
import com.tacz.guns.api.event.common.EntityHurtByGunEvent;
import com.tacz.guns.api.event.server.AmmoHitBlockEvent;
import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.item.builder.GunItemBuilder;
import com.tacz.guns.api.item.gun.AbstractGunItem;
import com.tacz.guns.api.item.gun.FireMode;
import com.tacz.guns.item.ModernKineticGunScriptAPI;
import fr.heraliz.evenements.HeralizEvenements;
import fr.heraliz.evenements.Sons;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.monster.Enemy;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.fml.LogicalSide;

import javax.annotation.Nullable;

/**
 * Les armes des soldats (26/12) : de vraies armes TaCZ, qui tirent de vraies balles de TaCZ (bruit, flamme, traçantes, impacts et
 * vitres compris), sans jamais vider de chargeur ni changer l'objet en main (rien à renvoyer aux joueurs à chaque coup). Ce
 * que valent ces balles est décidé ici : les dégâts du rôle, seulement contre une cible de leur escouade ou un zombie ; un
 * passant, un joueur à terre, un spectateur ou un autre soldat n'est jamais blessé. L'armure du joueur compte comme en PvP
 * (même famille de dégâts), et le marquage de combat du noyau ne regarde que les dégâts entre joueurs.
 */
final class TirsSoldats {
    private TirsSoldats() {
    }

    static void brancher() {
        // après les dégâts des armes contre les joueurs (DegatsArmes du module armes, priorité normale)
        MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, false, EntityHurtByGunEvent.Pre.class, TirsSoldats::touche);
        MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, false, AmmoHitBlockEvent.class, TirsSoldats::bloc);
    }

    /** Une pièce de base de clan (CRac) arrête la balle d'un soldat sans rien sentir : échelle, porte et mur gardent leurs points de vie. */
    private static void bloc(AmmoHitBlockEvent e) {
        if (e.getAmmo() == null || !(e.getAmmo().getOwner() instanceof SoldatServeur)) return;
        if (!"crac".equals(BuiltInRegistries.BLOCK.getKey(e.getState().getBlock()).getNamespace())) return;
        e.setCanceled(true);
        e.getAmmo().discard();
    }

    static ItemStack arme(String id) {
        ResourceLocation r = ResourceLocation.tryParse(id);
        if (r == null) return ItemStack.EMPTY;
        try {
            return GunItemBuilder.create().setId(r).setFireMode(FireMode.AUTO).setAmmoCount(30).setAmmoInBarrel(true).build();
        } catch (RuntimeException | LinkageError e) {
            HeralizEvenements.LOG.warn("[evenements] soldats : arme {} impossible ({})", id, e.toString());
            return ItemStack.EMPTY;
        }
    }

    /** Blocs par tick, chute ajoutée à chaque tick et part de vitesse perdue des balles de cette arme ; null : arme inconnue. */
    @Nullable
    static double[] balistique(String id) {
        ResourceLocation r = ResourceLocation.tryParse(id);
        if (r == null) return null;
        try {
            return TimelessAPI.getCommonGunIndex(r).map(i -> i.getBulletData())
                    .map(b -> new double[]{Math.max(0.5, Math.min(30, b.getSpeed() / 20.0)), b.getGravity(), b.getFriction()}).orElse(null);
        } catch (RuntimeException | LinkageError e) {
            HeralizEvenements.LOG.warn("[evenements] soldats : vol des balles de {} inconnu ({})", id, e.toString());
            return null;
        }
    }

    /** De combien la balle est tombée après {@code blocs} (EntityKineticBullet : elle avance, puis ralentit, puis prend de la chute). */
    static double chute(@Nullable double[] b, double blocs) {
        if (b == null) return 0;
        double v = b[0], vy = 0, x = 0, y = 0;
        for (int k = 0; k < 40 && x < blocs; k++) {
            double part = Math.min(1, (blocs - x) / v);
            x += v * part;
            y += vy * part;
            v *= 1 - b[2];
            vy = vy * (1 - b[2]) + b[1];
        }
        return y;
    }

    /** L'arme vient d'être mise en main. */
    static void preparer(SoldatServeur s) {
        IGunOperator o = IGunOperator.fromLivingEntity(s);
        o.initialData();
        o.draw(s::getMainHandItem);
    }

    static void viser(SoldatServeur s, boolean oui) {
        IGunOperator.fromLivingEntity(s).aim(oui);
    }

    /** Une balle, dans cette direction (degrés de Minecraft). Faux : l'arme ne tire pas (gunpack absent). */
    static boolean tirer(SoldatServeur s, float tangage, float lacet) {
        ItemStack arme = s.getMainHandItem();
        if (!(arme.getItem() instanceof AbstractGunItem objet)) return false;
        IGunOperator o = IGunOperator.fromLivingEntity(s);
        if (o.getCacheProperty() == null) preparer(s);
        ModernKineticGunScriptAPI api = new ModernKineticGunScriptAPI();
        api.setItemStack(arme);
        api.setShooter(s);
        api.setDataHolder(o.getDataHolder());
        api.setPitchSupplier(() -> tangage);
        api.setYawSupplier(() -> lacet);
        if (api.getGunIndex() == null) return false;
        api.shootOnce(false);
        if (objet.getHeatAmount(arme) > 0 || objet.isOverheatLocked(arme)) {      // jamais de surchauffe : l'objet en main reste le même
            objet.setHeatAmount(arme, 0);
            objet.setOverheatLocked(arme, false);
        }
        return true;
    }

    /** Le minigun qui monte en régime : entendu de loin, c'est l'avertissement. */
    static void bruitChauffe(SoldatServeur s) {
        s.level().playSound(null, s.getX(), s.getY() + 1.2, s.getZ(), Sons.MINIGUN_CHAUFFE.get(), SoundSource.HOSTILE, 4.0f, 1.0f);
    }

    static void bruitRecharge(SoldatServeur s) {
        s.level().playSound(null, s.getX(), s.getY() + 1.2, s.getZ(), Sons.RECHARGE.get(), SoundSource.HOSTILE, 1.0f, 0.95f + s.getRandom().nextFloat() * 0.1f);
    }

    private static void touche(EntityHurtByGunEvent.Pre e) {
        if (e.getLogicalSide() != LogicalSide.SERVER || !(e.getAttacker() instanceof SoldatServeur s)) return;
        Entity v = e.getHurtEntity();
        double d = e.getBullet() == null ? 0 : v == null ? 0 : v.distanceTo(s);
        if (v instanceof ServerPlayer p) {
            EscouadeServeur q = s.escouade();
            if (q == null || !q.estCible(p) || !EscouadeServeur.visable(p)) {
                e.setCanceled(true);
                return;
            }
            double loin = Math.min(1, d / Math.max(1, q.portee()));
            e.setBaseAmount((float) (s.degatsBalle() * (1 - (1 - ReglagesSoldats.chuteDegats) * loin * loin)));
            if (!ReglagesSoldats.teteCompte) e.setHeadshotMultiplier(1f);
            q.blesse();
            q.touche(e.getBaseAmount());
            return;
        }
        if (v instanceof Enemy && v instanceof LivingEntity) {
            e.setBaseAmount((float) ReglagesSoldats.degatsZombies);
            return;
        }
        e.setCanceled(true);
    }
}
