package fr.heralisz.utils.zombies.animaux;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.event.common.EntityHurtByGunEvent;
import com.tacz.guns.resource.index.CommonGunIndex;
import fr.heralisz.utils.HeraliszUtils;
import fr.heralisz.utils.zombies.ZombiesConfig;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.entity.living.LivingDamageEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.LogicalSide;
import net.minecraftforge.fml.common.Mod;

import javax.annotation.Nullable;

/**
 * Démembrement des animaux zombies (28/12, même règle que les zombies : « ça détruit cet endroit précis »), en plus simple : la tête et
 * les quatre pattes ({@link MorceauxAnimal}).
 * <ul>
 * <li>patte touchée : elle passe à l'os ({@code patte_os} balles de fusil), puis elle part ({@code patte_partie}) ; une part des dégâts
 * seulement ({@code degats_membre} des zombies) ; il boite, puis se traîne ({@link AnimalZombieServeur#effets}) ;</li>
 * <li>tête touchée : le crâne se met à nu ({@code tete_os}) ; c'est un tir à la tête pour les règles des armes ; le coup qui tue par la
 * tête l'emporte, et l'animal tombe ;</li>
 * <li>tronc et cou : des dégâts, rien ne change.</li>
 * </ul>
 * Le poids d'une balle selon l'arme est celui des zombies ({@code [demembrement]} de heraliz_zombies-server.toml), que
 * {@code actif = false} coupe aussi ici. Coût : un calcul par balle qui touche un animal (12 boîtes) ; rien par tick.
 * <p>
 * Le trajet de la balle vient de {@code TaczImpactZombieMixin} ; {@code TaczToucheAnimalMixin} fait en plus toucher ce qui dépasse de
 * la boîte du jeu (la tête). Une balle qui touche la boîte du jeu sans toucher une boîte de l'animal compte quand même : le morceau est
 * alors le plus proche de son trajet. L'animal est jugé dans sa pose de repos. Le corps à corps ne passe pas par là.
 */
@Mod.EventBusSubscriber(modid = HeraliszUtils.MODID)
public final class DemembrementAnimaux {
    private DemembrementAnimaux() {
    }

    // ---- le trajet de la balle en cours, noté par le mixin
    private static AnimalZombie impactSur;
    private static double ox, oy, oz, dx, dy, dz;
    // ---- la balle en cours, entre la première et la dernière écoute de l'événement de TaCZ
    private static AnimalZombie cours;
    private static int morceau;
    private static float poids;
    // ---- la dernière balle dans une tête : si elle tue, la tête part
    private static AnimalZombie teteDe;
    private static long teteTick;

    /** Appelé par le mixin, juste avant que TaCZ ne fabrique son événement pour cette balle. */
    public static void impact(AnimalZombie z, Vec3 de, Vec3 a) {
        impactSur = z;
        ox = de.x;
        oy = de.y;
        oz = de.z;
        dx = a.x - de.x;
        dy = a.y - de.y;
        dz = a.z - de.z;
    }

    /**
     * Le morceau que touche le trajet {@code de} vers {@code a} (repère du monde), ramené dans le repère du modèle comme le dessin le
     * place : 16 unités par bloc, y vers le bas, sabots à 24, le museau vers -z. -1 : la balle passe à côté. {@link CorpsAnimal#entree} dit où.
     */
    private static int morceau(AnimalZombie z, double ox, double oy, double oz, double dx, double dy, double dz, boolean auPlusPres) {
        float lacet = (180f - z.yBodyRot) * Mth.DEG_TO_RAD;
        float cos = Mth.cos(lacet), sin = Mth.sin(lacet);
        double px = ox - z.getX(), py = oy - z.getY(), pz = oz - z.getZ();
        float mx = (float) -(cos * px - sin * pz) * 16f, my = (float) (1.501 - py) * 16f, mz = (float) (sin * px + cos * pz) * 16f;
        float vx = (float) -(cos * dx - sin * dz) * 16f, vy = (float) -dy * 16f, vz = (float) (sin * dx + cos * dz) * 16f;
        return CorpsAnimal.de(z.espece()).touche(mx, my, mz, vx, vy, vz, z.etat(), auPlusPres);
    }

    /**
     * Pour TaCZ ({@code TaczToucheAnimalMixin}) : où la balle qui va de {@code de} à {@code a} touche une boîte de cet animal, ou null si
     * elle passe à côté de toutes (TaCZ essaie alors la boîte du jeu). {@link #tete} dit ensuite si c'est la tête.
     */
    @Nullable
    public static Vec3 trajet(AnimalZombie z, Vec3 de, Vec3 a) {
        double tx = a.x - de.x, ty = a.y - de.y, tz = a.z - de.z;
        int m = morceau(z, de.x, de.y, de.z, tx, ty, tz, false);
        tete = m == MorceauxAnimal.TETE;
        if (m < 0) return null;
        float t = CorpsAnimal.entree;
        return new Vec3(de.x + tx * t, de.y + ty * t, de.z + tz * t);
    }

    /** Vrai si le dernier {@link #trajet} a touché la tête. */
    public static boolean tete;

    /** Avant les règles des armes : quel morceau, et « tête » seulement si c'est vraiment la tête. */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void viser(EntityHurtByGunEvent.Pre e) {
        cours = null;
        if (e.getLogicalSide() != LogicalSide.SERVER || !(e.getHurtEntity() instanceof AnimalZombie z) || !z.isAlive()) return;
        if (!ZombiesConfig.DEMEMBREMENT.get()) return;
        int m;
        if (impactSur == z) {
            m = morceau(z, ox, oy, oz, dx, dy, dz, true);
        } else {
            m = e.isHeadShot() && !MorceauxAnimal.sansTete(z.etat()) ? MorceauxAnimal.TETE : MorceauxAnimal.CORPS;
        }
        impactSur = null;
        if (m < 0) return;
        morceau = m;
        poids = poids(type(e.getGunId()), e, z);
        cours = z;
        e.setHeadshot(m == MorceauxAnimal.TETE);
    }

    /** Après les règles des armes : la blessure, et la part des dégâts qui passe. */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void blesser(EntityHurtByGunEvent.Pre e) {
        AnimalZombie z = cours;
        cours = null;
        if (z == null || z != e.getHurtEntity() || morceau >= MorceauxAnimal.NOMBRE) return;
        toucher(z, morceau, poids);
        if (morceau == MorceauxAnimal.TETE) {
            teteDe = z;
            teteTick = z.level().getGameTime();
        } else {
            e.setBaseAmount(e.getBaseAmount() * ZombiesConfig.DEGATS_MEMBRE.get().floatValue());
        }
    }

    /** Une balle de ce poids dans ce morceau : change le corps de l'animal s'il y a lieu. */
    private static void toucher(AnimalZombie z, int m, float poids) {
        ReglagesAnimaux.Reglages r = ReglagesAnimaux.lus();
        int etat = z.etat();
        float[] u = z.usure;
        if (u == null) {
            u = z.usure = new float[MorceauxAnimal.NOMBRE];
            for (int i = 0; i < u.length; i++) {
                int e = MorceauxAnimal.etat(etat, i);
                u[i] = e == MorceauxAnimal.OS ? (float) (i == MorceauxAnimal.TETE ? r.teteOs() : r.patteOs()) : e == MorceauxAnimal.PARTI ? (float) r.pattePartie() : 0f;
            }
        }
        float v = u[m] += poids;
        int nouveau;
        if (m == MorceauxAnimal.TETE) nouveau = v >= r.teteOs() ? MorceauxAnimal.OS : MorceauxAnimal.INTACT;      // elle ne part qu'avec le coup qui tue
        else nouveau = v >= r.pattePartie() ? MorceauxAnimal.PARTI : v >= r.patteOs() ? MorceauxAnimal.OS : MorceauxAnimal.INTACT;
        if (nouveau <= MorceauxAnimal.etat(etat, m)) return;
        z.corps(MorceauxAnimal.mettre(etat, m, nouveau));
        if (z instanceof AnimalZombieServeur s) s.effets();
    }

    /** Type de l'arme dans TaCZ : pistol, smg, rifle, shotgun, sniper, mg, rpg ; vide si inconnue. */
    private static String type(@Nullable ResourceLocation arme) {
        if (arme == null) return "";
        CommonGunIndex index = TimelessAPI.getCommonGunIndex(arme).orElse(null);
        return index == null || index.getType() == null ? "" : index.getType();
    }

    /** Ce que vaut une balle selon l'arme : les nombres des zombies. */
    private static float poids(String type, EntityHurtByGunEvent.Pre e, AnimalZombie z) {
        double v;
        switch (type) {
            case "pistol", "smg" -> v = ZombiesConfig.USURE_PISTOLET.get();
            case "sniper" -> v = ZombiesConfig.USURE_PRECISION.get();
            case "shotgun" -> {
                LivingEntity tireur = e.getAttacker();
                double pres = ZombiesConfig.POMPE_PRES.get();
                v = tireur != null && tireur.distanceToSqr(z) <= pres * pres ? ZombiesConfig.USURE_POMPE_PRES.get() : ZombiesConfig.USURE_POMPE_LOIN.get();
            }
            default -> v = ZombiesConfig.USURE_FUSIL.get();
        }
        return (float) v;
    }

    /** Le coup qui tue par la tête l'emporte : l'animal tombe sans elle. */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void degats(LivingDamageEvent e) {
        if (!(e.getEntity() instanceof AnimalZombie z) || z != teteDe || z.level().isClientSide) return;
        if (z.level().getGameTime() != teteTick || e.getAmount() < z.getHealth()) return;
        teteDe = null;
        z.corps(MorceauxAnimal.mettre(z.etat(), MorceauxAnimal.TETE, MorceauxAnimal.PARTI));
    }

    @SubscribeEvent
    public static void arret(ServerStoppedEvent e) {
        impactSur = cours = teteDe = null;
    }

    // ------------------------------------------------------------------------------------------------ pour le staff (essais, captures)
    /** Pose un corps tel quel ({@code /zombies animal_corps}) : l'usure repart de ce qui se voit. */
    public static void poser(AnimalZombie z, int etat) {
        z.usure = null;
        z.corps(etat);
        if (z instanceof AnimalZombieServeur s) s.effets();
        if (MorceauxAnimal.sansTete(etat)) z.kill();
    }
}
