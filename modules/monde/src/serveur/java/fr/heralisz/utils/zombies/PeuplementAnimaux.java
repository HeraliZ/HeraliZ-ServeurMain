package fr.heralisz.utils.zombies;

import fr.heralisz.utils.HeraliszUtils;
import fr.heralisz.utils.zombies.animaux.AnimalZombie;
import fr.heralisz.utils.zombies.animaux.Espece;
import fr.heralisz.utils.zombies.animaux.ReglagesAnimaux;
import it.unimi.dsi.fastutil.objects.ReferenceOpenHashSet;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import javax.annotation.Nullable;
import java.util.Iterator;
import java.util.List;

/**
 * Les animaux zombies dans le peuplement de la carte (28/12). Ils passent par le même système que les zombies ({@link Peuplement}) : même
 * tirage par joueur, mêmes règles d'endroit (jamais vu, jamais sur un joueur, ni dans une base, une zone VIP ou près d'une extraction),
 * mêmes places des secteurs ({@link ReservesZombies}). À l'endroit choisi, une part des apparitions ({@code part} du lieu, dans
 * {@code config/heraliz_zombies/animaux.json}) est un animal À LA PLACE du zombie : jamais un monstre de plus que ce que le lieu porte.
 * <p>
 * Lieu : le type de la zone du staff (foret, village, desert, ville...), sinon « ville » dans le cercle d'une ville, sinon ce que le
 * terrain laisse deviner (cote, desert, foret), sinon « campagne ». Plafonds : {@code max_carte} animaux en tout, {@code max_autour} à
 * moins de {@code autour_rayon} blocs de l'endroit, en plus du plafond des monstres de la carte. Une meute (loups, chiens) apparaît
 * ensemble, chaque animal prenant sa place dans le secteur.
 * <p>
 * Comme les zombies du peuplement : étiquette {@link Peuplement#TAG} (butin et points), jamais écrits dans le monde, retirés sans butin
 * loin de tout joueur, leur place rendue. Coût : rien tant qu'aucun animal n'est suivi, sauf une date de fichier toutes les 10 s.
 */
@Mod.EventBusSubscriber(modid = HeraliszUtils.MODID)
public final class PeuplementAnimaux {
    private PeuplementAnimaux() {
    }

    private static final ReferenceOpenHashSet<AnimalZombie> PEUPLES = new ReferenceOpenHashSet<>();
    private static int poses, retires;

    static void vider() {
        PEUPLES.clear();
        poses = retires = 0;
        relire();
    }

    static void relire() {
        if (ReglagesAnimaux.relire()) {
            // nouveaux nombres : les animaux déjà là les prennent (vie, vitesse, dégâts, caractère)
            for (AnimalZombie a : PEUPLES) if (a instanceof fr.heralisz.utils.zombies.animaux.AnimalZombieServeur s && s.isAlive()) s.regler();
        }
    }

    static int suivis() {
        return PEUPLES.size();
    }

    /** Animaux posés et retirés depuis le démarrage (pour /zombies stats). */
    static int[] comptes() {
        return new int[]{PEUPLES.size(), poses, retires};
    }

    /** Animal du peuplement relu du disque (jamais écrit, sauf par une version d'avant) : il n'entre pas. */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void ancien(EntityJoinLevelEvent e) {
        if (e.loadedFromDisk() && !e.getLevel().isClientSide() && e.getEntity() instanceof AnimalZombie z && z.getTags().contains(Peuplement.TAG)) e.setCanceled(true);
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void arrivee(EntityJoinLevelEvent e) {
        if (!e.getLevel().isClientSide() && e.getEntity() instanceof AnimalZombie z && z.getTags().contains(Peuplement.TAG)) PEUPLES.add(z);
    }

    /** Le lieu de cet endroit pour les animaux (voir l'en-tête). */
    static String lieu(ServerLevel sl, double x, double y, double z, @Nullable ZonesZombies.Zone zone) {
        if (zone != null && zone.type() != ZonesZombies.Type.CALME) return zone.type().nom;
        if (SpawnZombiesServeur.valeurVille(x, z) > 0) return "ville";
        String terrain = TenuesZombies.lieuDuTerrain(sl, x, y, z);
        return "ville".equals(terrain) ? "campagne" : terrain;
    }

    /**
     * Appelé par {@link Peuplement} à l'endroit où un zombie allait apparaître : vrai si un animal (ou sa meute) a pris sa place. Faux :
     * le zombie apparaît comme d'habitude (pas d'animal ici, plafond atteint, pas la place pour sa boîte).
     */
    static boolean aLaPlace(ServerLevel sl, Vec3 place, @Nullable ZonesZombies.Zone zone, RandomSource rnd, long cle, long now) {
        ReglagesAnimaux.Reglages r = ReglagesAnimaux.lus();
        if (!r.actif() || PEUPLES.size() >= r.maxCarte()) return false;
        Espece espece = ReglagesAnimaux.tirer(lieu(sl, place.x, place.y, place.z, zone), rnd);
        if (espece == null || autour(place.x, place.z, r.autourRayon()) >= r.maxAutour()) return false;
        int meute = Math.min(1 + rnd.nextInt(Math.max(1, ReglagesAnimaux.fiche(espece).meute())), r.maxAutour());
        if (!poser(sl, espece, place.x, place.y, place.z, rnd, cle, now)) return false;
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        for (int i = 1; i < meute && PEUPLES.size() < r.maxCarte(); i++) {
            // le reste de la meute : à deux ou trois blocs, sur un sol au même niveau (à un bloc près), chacun sa place dans son secteur
            double a = rnd.nextDouble() * Math.PI * 2, d = 2.0 + rnd.nextDouble() * 1.5;
            int bx = Mth.floor(place.x + Math.cos(a) * d), bz = Mth.floor(place.z + Math.sin(a) * d), by = Mth.floor(place.y + 0.01);
            if (!sl.isPositionEntityTicking(m.set(bx, by, bz))) continue;
            Vec3 v = null;
            for (int dy = 1; dy >= -1 && v == null; dy--) v = Peuplement.debout(sl, m, bx, by + dy, bz);
            if (v == null || Peuplement.dansVip(bx, bz) || Peuplement.claimCrac(sl, BlockPos.containing(v))) continue;
            long c2 = ReservesZombies.cle(v.x, v.z);
            if (ReservesZombies.disponible(c2, now) > 0) poser(sl, espece, v.x, v.y, v.z, rnd, c2, now);
        }
        return true;
    }

    private static boolean poser(ServerLevel sl, Espece espece, double x, double y, double z, RandomSource rnd, long cle, long now) {
        AnimalZombie a = ZombiesSurvie.ANIMAL.get().create(sl);
        if (a == null) return false;
        a.espece(espece);
        a.moveTo(x, y, z, rnd.nextFloat() * 360f, 0f);
        if (!sl.noCollision(a) || !ReservesZombies.prendre(cle, now)) return false;      // sa boîte est plus large que celle d'un zombie
        a.getPersistentData().putLong(Peuplement.SECTEUR, cle);
        a.finalizeSpawn(sl, sl.getCurrentDifficultyAt(BlockPos.containing(x, y, z)), MobSpawnType.NATURAL, null, null);
        a.setPersistenceRequired();   // ne disparaît plus à 32 blocs : c'est le retrait ci-dessous qui décide
        a.addTag(Peuplement.TAG);
        if (sl.addFreshEntity(a)) {   // refusé par un plugin (région WorldGuard...) : la place revient
            PorteeZombies.arrivee(a);
            poses++;
            return true;
        }
        ReservesZombies.rendre(x, z, now);
        return true;                  // un animal a été créé : compte dans la limite du tick
    }

    /** Animaux du peuplement à moins de {@code rayon} blocs, à plat (40 au plus à regarder). */
    private static int autour(double x, double z, double rayon) {
        int n = 0;
        double r2 = rayon * rayon;
        for (AnimalZombie a : PEUPLES) {
            double dx = a.getX() - x, dz = a.getZ() - z;
            if (dx * dx + dz * dz < r2 && a.isAlive()) n++;
        }
        return n;
    }

    /** Retire (sans butin) les animaux loin de tout joueur, ou tous si les animaux sont coupés ; ils rendent leur place ; oublie les morts. */
    static void retirerLoin(ServerLevel sl, List<ServerPlayer> tous, long now) {
        if (PEUPLES.isEmpty()) return;
        boolean coupes = !ReglagesAnimaux.lus().actif();
        double d = ZombiesConfig.PEUPLEMENT_RETRAIT.get(), d2 = d * d;
        Iterator<AnimalZombie> it = PEUPLES.iterator();
        while (it.hasNext()) {
            AnimalZombie z = it.next();
            boolean parti = z.isRemoved() || !z.isAlive() || z.level() != sl;
            if (parti && z.getRemovalReason() != Entity.RemovalReason.UNLOADED_TO_CHUNK) {
                it.remove();
                continue;
            }
            if (!parti && !coupes && Peuplement.proche(z.getX(), z.getZ(), tous, d2)) continue;
            it.remove();
            if (z.getPersistentData().contains(Peuplement.SECTEUR)) {
                long cle = z.getPersistentData().getLong(Peuplement.SECTEUR);
                ReservesZombies.rendre(ReservesZombies.centreX(cle), ReservesZombies.centreZ(cle), now);
            }
            if (!parti) {
                z.discard();
                retires++;
            }
        }
    }
}
