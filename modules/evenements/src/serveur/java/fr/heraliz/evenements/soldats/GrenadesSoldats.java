package fr.heraliz.evenements.soldats;

import fr.heraliz.evenements.reseau.Reseau;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.sounds.SoundSource;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraft.world.level.Explosion;
import net.minecraft.world.phys.Vec3;

import java.util.ArrayList;
import java.util.Iterator;
import java.util.List;

/**
 * Grenades des soldats (26/12), rares : lancées en cloche vers un joueur qui reste caché, elles roulent au sol et explosent
 * après 3 s. Ne blessent que les cibles de l'escouade (moins loin du centre, moins derrière un mur : le calcul des explosions
 * de Minecraft), ne cassent aucun bloc. La grenade qui vole est un objet posé que personne ne peut ramasser.
 */
final class GrenadesSoldats {
    private GrenadesSoldats() {
    }

    private record Vol(ItemEntity objet, SoldatServeur par, long fin) {
    }

    private static final List<Vol> VOLS = new ArrayList<>();
    private static final int MECHE = 60;

    static void lancer(SoldatServeur s, Vec3 vers) {
        ServerLevel l = (ServerLevel) s.level();
        Item objet = BuiltInRegistries.ITEM.get(new ResourceLocation("heralisz_tactical", "throwable"));
        ItemStack pile = new ItemStack(objet == Items.AIR ? Items.FIRE_CHARGE : objet);
        if (objet != Items.AIR) pile.getOrCreateTag().putString("ThrowableId", "heralisz_grenade:m67");
        Vec3 o = s.getEyePosition();
        double dx = vers.x - o.x, dz = vers.z - o.z, d = Math.max(1, Math.sqrt(dx * dx + dz * dz)), vol = Math.min(34, 14 + d * 0.9);
        ItemEntity g = new ItemEntity(l, o.x + dx / d * 0.6, o.y, o.z + dz / d * 0.6, pile);
        // en cloche : la vitesse qui arrive à portée en « vol » ticks (gravité des objets 0,04 par tick, frottement de l'air 0,98)
        double frein = (1 - Math.pow(0.98, vol)) / 0.02;
        g.setDeltaMovement(dx / frein, (vers.y + 0.4 - o.y) / frein + 0.04 * vol * 0.52, dz / frein);
        g.setNeverPickUp();
        g.lifespan = 200;
        l.addFreshEntity(g);
        l.playSound(null, s.getX(), s.getY() + 1.4, s.getZ(), SoundEvents.SNOWBALL_THROW, SoundSource.HOSTILE, 0.9f, 0.6f);
        VOLS.add(new Vol(g, s, l.getGameTime() + MECHE));
    }

    /** Une fois par tick tant qu'il y a une escouade : sans grenade en l'air, un seul test. */
    static void tick() {
        if (VOLS.isEmpty()) return;
        for (Iterator<Vol> it = VOLS.iterator(); it.hasNext(); ) {
            Vol v = it.next();
            if (v.objet.isRemoved()) {
                it.remove();
            } else if (v.objet.level().getGameTime() >= v.fin) {
                it.remove();
                exploser(v);
            }
        }
    }

    private static void exploser(Vol v) {
        ServerLevel l = (ServerLevel) v.objet.level();
        Vec3 c = v.objet.position().add(0, 0.15, 0);
        v.objet.discard();
        Reseau.pres(l, c.x, c.y, c.z, 160, new Reseau.Effet(Reseau.Effet.GRENADE, c.x, c.y, c.z));
        EscouadeServeur e = v.par.escouade();
        if (e == null) return;
        double r = ReglagesSoldats.grenadeRayon;
        for (ServerPlayer p : l.players()) {
            double d = Math.sqrt(p.distanceToSqr(c));
            if (d > r || !e.estCible(p) || !EscouadeServeur.visable(p)) continue;
            double part = (1 - d / r) * Explosion.getSeenPercent(c, p);
            if (part > 0.02) p.hurt(l.damageSources().explosion(v.par, v.par), (float) (ReglagesSoldats.grenadeDegats * e.difficulte.degats() * part));
        }
    }

    static void vider() {
        for (Vol v : VOLS) v.objet.discard();
        VOLS.clear();
    }
}
