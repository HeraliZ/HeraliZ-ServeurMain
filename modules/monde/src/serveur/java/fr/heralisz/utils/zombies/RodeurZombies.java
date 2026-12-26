package fr.heralisz.utils.zombies;

import fr.heralisz.utils.HeraliszUtils;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.LivingChangeTargetEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import java.lang.reflect.Field;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.WeakHashMap;
import java.util.function.BiConsumer;

/**
 * Le rôdeur (26/12, choix du propriétaire). Un joueur resté au même endroit ne croisait personne : les zombies naissent à 32 blocs au moins, et
 * au-delà de 24 blocs Spigot ne les fait presque plus bouger (essai : cinq groupes immobiles, aucun zombie rencontré en huit minutes).
 * <p>
 * Quand un joueur n'a pas quitté un cercle de {@code rayon_sejour} blocs et n'a eu aucun zombie à moins de {@value #VUE} blocs en vue libre depuis
 * {@code sans_zombie_secondes}, UN zombie du peuplement déjà là, sans cible, vient flâner à {@code distance_min} - {@code distance_max} blocs de lui.
 * Un seul par groupe ({@value #GROUPE} blocs), jamais créé, ni plus fort ni plus rapide. On ne lui donne jamais le joueur pour cible : s'il le voit
 * en route, il attaque comme d'habitude ; un bruit passe avant. Au bout de {@code trajet_max_secondes}, il redevient un zombie ordinaire. Jamais pour
 * un joueur en véhicule, dans une base, une zone VIP ou près d'une extraction ouverte.
 * <p>
 * Il part de préférence de derrière ou des côtés du joueur, et vise un point que personne du groupe ne regarde : on l'entend avant de le voir.
 * <p>
 * Coût : le séjour de chaque joueur est regardé à son passage du {@link Peuplement} (toutes les 3 s, chacun son tick). Un joueur qui se déplace n'y
 * coûte qu'une comparaison ; les zombies autour ne sont lus que s'il y en a dans les tronçons voisins. Sans rôdeur en route, rien ne tourne.
 */
@Mod.EventBusSubscriber(modid = HeraliszUtils.MODID)
public final class RodeurZombies {
    private RodeurZombies() {
    }

    /** Un zombie plus près que ça et en vue libre : le joueur en a croisé un. C'est aussi la distance où Spigot réveille les monstres. */
    private static final double VUE = 24.0;
    /** Zombie choisi : à cette distance au plus (à plat) et à cette hauteur au plus du joueur. */
    private static final double LOIN = 72.0, HAUTEUR = 12.0;
    /** Joueurs qui comptent pour un seul groupe ; au-delà de {@value #PARTI} blocs de sa place, le joueur est parti : le rôdeur s'arrête là. */
    private static final double GROUPE = 32.0, PARTI = 40.0;
    /** Arrivé à tant de blocs du point voulu. */
    private static final double ARRIVE = 3.0;
    /** Nouvel essai quand personne ne peut venir (30 s) ; un zombie qui n'a pas su venir n'est pas repris avant 5 min. */
    private static final int REESSAI = 600, RATE = 6000;
    /** Déjà tant de zombies tout près, même cachés : personne de plus (un joueur enfermé des heures n'en amasse pas une foule). */
    private static final int CACHES = 3;
    /** Bouts de chemin au plus pour un trajet. */
    private static final int ETAPES = 12;
    /** Même champ de vision que {@link Peuplement} (72 degrés de chaque côté). */
    private static final double COS_VUE = 0.3;

    private static final class Sejour {
        double x, z;
        /** Tick depuis lequel il attend (arrivé là, ou dernier zombie croisé), et dernier passage. */
        int depuis, vu;
    }

    private static final class Trajet {
        ZombieSurvie z;
        UUID joueur;
        int depart, prochain, etapes;
        /** Point voulu, place du joueur quand il a été choisi, et case visée par le chemin en cours. */
        Vec3 but;
        double jx, jz;
        BlockPos vise;
        long activation;
    }

    private static final Map<UUID, Sejour> SEJOURS = new HashMap<>();
    private static final List<Trajet> EN_ROUTE = new ArrayList<>();
    private static final Map<ZombieSurvie, Integer> RATES = new WeakHashMap<>();
    private static int departs, arrives, vus, abandons, personne, sansVoir;

    /** Essais automatiques seulement (banc) : ce qui arrive au rôdeur de ce joueur. */
    public static BiConsumer<ServerPlayer, String> temoin;

    /** Passage d'un joueur du peuplement (toutes les {@code iv} ticks). */
    static void passage(ServerLevel sl, ServerPlayer p, List<ServerPlayer> tous, int t, int iv) {
        Sejour s = SEJOURS.get(p.getUUID());
        double r = ZombiesConfig.RODEUR_SEJOUR.get();
        // resté sans passage (véhicule, mort, autre monde) : il recommence, comme celui qui a changé de place
        if (s == null || t - s.vu > 2 * iv + 20 || Mth.square(p.getX() - s.x) + Mth.square(p.getZ() - s.z) > r * r) {
            if (s == null) SEJOURS.put(p.getUUID(), s = new Sejour());
            s.x = p.getX();
            s.z = p.getZ();
            s.depuis = s.vu = t;
            return;
        }
        s.vu = t;
        int pres = 0;
        if (PlafondZombies.zombiesAutour(p.getX(), p.getZ(), VUE) > 0) {
            for (ZombieSurvie z : sl.getEntitiesOfClass(ZombieSurvie.class, p.getBoundingBox().inflate(VUE, HAUTEUR, VUE))) {
                if (!z.isAlive() || z.distanceToSqr(p) > VUE * VUE) continue;
                if (p.hasLineOfSight(z)) {
                    s.depuis = t;
                    return;
                }
                pres++;
            }
        }
        int delai = ZombiesConfig.RODEUR_DELAI.get() * 20;
        if (t - s.depuis < delai) return;
        s.depuis = t - delai + REESSAI;
        if (pres >= CACHES || EN_ROUTE.size() >= ZombiesConfig.RODEUR_ENSEMBLE.get()) return;
        if (interdit(sl, p.getX(), p.getZ(), p.blockPosition())) return;
        partir(sl, p, tous, t);
    }

    /** Près d'une extraction ouverte, dans une zone VIP ou dans une base. */
    private static boolean interdit(ServerLevel sl, double x, double z, BlockPos ou) {
        return Peuplement.pres(x, z, ZombiesConfig.EXTRACTION_RAYON.get()) || Peuplement.dansVip(Mth.floor(x), Mth.floor(z)) || Peuplement.claimCrac(sl, ou);
    }

    /** Essais automatiques (banc) : ce joueur est-il là où aucun rôdeur ne part pour lui ? */
    public static boolean protege(ServerPlayer p) {
        return interdit(p.serverLevel(), p.getX(), p.getZ(), p.blockPosition());
    }

    private static void partir(ServerLevel sl, ServerPlayer p, List<ServerPlayer> tous, int t) {
        List<ServerPlayer> groupe = new ArrayList<>(), autres = new ArrayList<>();
        for (ServerPlayer q : tous) {
            if (q.isSpectator()) continue;
            (Mth.square(q.getX() - p.getX()) + Mth.square(q.getZ() - p.getZ()) <= GROUPE * GROUPE ? groupe : autres).add(q);
        }
        for (Trajet r : EN_ROUTE) for (ServerPlayer q : groupe) if (r.joueur.equals(q.getUUID())) return;
        ZombieSurvie choisi = null;
        double mieux = Double.MAX_VALUE;
        for (ZombieSurvie z : Peuplement.peuples()) {
            if (!z.isAlive() || z.level() != sl || z.getTarget() != null || z.isPassenger() || z.isInWater()) continue;
            double d = Math.sqrt(Mth.square(z.getX() - p.getX()) + Mth.square(z.getZ() - p.getZ()));
            if (d <= VUE || d > LOIN || Math.abs(z.getY() - p.getY()) > HAUTEUR) continue;
            // le plus proche, mais d'abord ceux que personne du groupe ne regarde
            if (regarde(groupe, z.getEyePosition())) d += 1000;
            // un tronçon qui ne tourne pas (au-delà de la distance de simulation) : il ne pourrait pas marcher
            if (d >= mieux || !sl.isPositionEntityTicking(z.blockPosition()) || enRoute(z) || t - RATES.getOrDefault(z, -RATE) < RATE) continue;
            if (Peuplement.proche(z.getX(), z.getZ(), autres, VUE * VUE)) continue;   // déjà tout près d'un autre joueur
            mieux = d;
            choisi = z;
        }
        Vec3 but = choisi == null ? null : point(sl, p, groupe, choisi);
        if (but == null) {
            personne++;
            return;
        }
        Trajet r = new Trajet();
        r.z = choisi;
        r.joueur = p.getUUID();
        r.depart = r.prochain = t;
        r.but = but;
        r.jx = p.getX();
        r.jz = p.getZ();
        r.activation = eveiller(choisi, Long.MAX_VALUE);
        EN_ROUTE.add(r);
        departs++;
        for (ServerPlayer q : groupe) {
            Sejour s = SEJOURS.get(q.getUUID());
            if (s != null) s.depuis = t;
        }
        dire(p, String.format(java.util.Locale.ROOT, "départ%s : zombie à %.0f blocs, point à %.0f blocs", mieux >= 1000 ? " de face" : "", choisi.distanceTo(p), Math.sqrt(p.distanceToSqr(but))));
    }

    /** Quelqu'un du groupe regarde-t-il par là ? */
    private static boolean regarde(List<ServerPlayer> groupe, Vec3 ou) {
        for (ServerPlayer q : groupe) {
            Vec3 d = ou.subtract(q.getEyePosition());
            double n = d.length();
            if (n < 1e-3 || q.getLookAngle().dot(d) / n >= COS_VUE) return true;
        }
        return false;
    }

    /**
     * Où il va : sur un sol à la hauteur du joueur, du côté d'où il vient, ou en tournant autour de lui tant que quelqu'un regarde par là. Le premier
     * point que personne ne regarde ; à défaut, le premier possible. null : aucun.
     */
    private static Vec3 point(ServerLevel sl, ServerPlayer p, List<ServerPlayer> groupe, ZombieSurvie z) {
        RandomSource rnd = z.getRandom();
        double cap = Math.atan2(z.getZ() - p.getZ(), z.getX() - p.getX());
        double min = ZombiesConfig.RODEUR_MIN.get(), max = Math.max(min, ZombiesConfig.RODEUR_MAX.get());
        Vec3 secours = null;
        for (int i = 0; i <= 6; i++) {
            for (int cote = i == 0 || i == 6 ? 1 : -1; cote <= 1; cote += 2) {
                double a = cap + cote * i * Math.PI / 6, d = min + rnd.nextDouble() * (max - min);
                Vec3 v = sol(sl, Mth.floor(p.getX() + Math.cos(a) * d), Mth.floor(p.getZ() + Math.sin(a) * d), Mth.floor(p.getY()));
                if (v == null || Peuplement.proche(v.x, v.z, groupe, (min - 1) * (min - 1)) || interdit(sl, v.x, v.z, BlockPos.containing(v))) continue;
                if (!regarde(groupe, v.add(0, 1.7, 0))) return v;
                if (secours == null) secours = v;
            }
        }
        return secours;
    }

    /** Le sol le plus proche de la hauteur du joueur, quatre blocs au plus. */
    private static Vec3 sol(ServerLevel sl, int x, int z, int py) {
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos(x, py, z);
        if (!sl.isPositionEntityTicking(m)) return null;   // jamais de tronçon chargé pour ça
        for (int i = 0; i <= 8; i++) {
            Vec3 v = Peuplement.debout(sl, m, x, py + ((i & 1) == 0 ? -(i / 2) : (i + 1) / 2), z);
            if (v != null) return v;
        }
        return null;
    }

    // ------------------------------------------------------------------ en route
    @SubscribeEvent
    public static void tick(TickEvent.ServerTickEvent e) {
        if (EN_ROUTE.isEmpty() || e.phase != TickEvent.Phase.END) return;
        int t = e.getServer().getTickCount();
        for (int i = EN_ROUTE.size() - 1; i >= 0; i--) {
            Trajet r = EN_ROUTE.get(i);
            if (t < r.prochain) continue;
            r.prochain = t + 20;
            ServerPlayer p = e.getServer().getPlayerList().getPlayer(r.joueur);
            String fin = suivre(r, p, t);
            if (fin == null) continue;
            EN_ROUTE.remove(i);
            if (!r.z.isRemoved()) eveiller(r.z, r.activation);
            if (p != null) dire(p, fin + " après " + (t - r.depart) / 20 + " s");
        }
    }

    /** Une fois par seconde. null : il continue ; sinon, pourquoi il s'arrête. */
    private static String suivre(Trajet r, ServerPlayer p, int t) {
        ZombieSurvie z = r.z;
        if (z.isRemoved() || !z.isAlive()) return "tué ou retiré";
        if (z.getTarget() != null) {
            vus++;
            return "a vu quelqu'un";
        }
        if (!ZombiesConfig.RODEUR.get() || p == null || !p.isAlive() || p.isSpectator() || p.level() != z.level()) return "joueur parti";
        double bouge = Mth.square(p.getX() - r.jx) + Mth.square(p.getZ() - r.jz);
        if (bouge > PARTI * PARTI) return "joueur parti";
        // rendu, ou au bout de ce que le terrain lui permet mais déjà tout près du joueur (mur, clôture devant le point voulu)
        double assez = ZombiesConfig.RODEUR_MAX.get() + ARRIVE;
        if (z.position().distanceToSqr(r.but) <= ARRIVE * ARRIVE || r.etapes > 0 && z.getNavigation().isDone() && z.distanceToSqr(p) <= assez * assez) {
            arrives++;
            z.playAmbientSound();
            return "arrivé";
        }
        if (t - r.depart > ZombiesConfig.RODEUR_TRAJET.get() * 20 || r.etapes >= ETAPES) {
            abandons++;
            RATES.put(z, t);
            Sejour s = SEJOURS.get(r.joueur);
            // un autre dans 30 s, sauf si le joueur a croisé quelqu'un entre-temps
            if (s != null && s.depuis == r.depart) s.depuis = t - ZombiesConfig.RODEUR_DELAI.get() * 20 + REESSAI;
            return "abandon";
        }
        if (!(z.getNavigation() instanceof NavigationZombie nav)) return "abandon";
        if (!nav.isDone() && r.vise != null && r.vise.equals(nav.getTargetPos())) return null;
        if (!CheminsZombies.peutCalculer()) return null;
        r.etapes++;
        r.vise = nav.flaner(r.but.x, r.but.y, r.but.z) ? nav.getTargetPos() : null;
        return null;
    }

    /** Ce zombie est-il un rôdeur en route ? (vingt au plus ; {@link IaZombies} n'arrête pas son chemin de loin) */
    static boolean enRoute(ZombieSurvie z) {
        for (int i = 0; i < EN_ROUTE.size(); i++) if (EN_ROUTE.get(i).z == z) return true;
        return false;
    }

    /** Un bruit passe avant ({@link StimuliZombies}) : ce zombie n'est plus un rôdeur. */
    static void lacher(ZombieSurvie z) {
        for (int i = 0; i < EN_ROUTE.size(); i++) {
            if (EN_ROUTE.get(i).z != z) continue;
            eveiller(z, EN_ROUTE.remove(i).activation);
            return;
        }
    }

    /** Contrôle : un rôdeur ne doit jamais prendre pour cible quelqu'un qu'il ne voit pas (sauf celui qui vient de le frapper). */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void cible(LivingChangeTargetEvent e) {
        if (EN_ROUTE.isEmpty() || !(e.getEntity() instanceof ZombieSurvie z) || !enRoute(z)) return;
        LivingEntity c = e.getNewTarget();
        if (c != null && c != z.getLastHurtByMob() && !z.hasLineOfSight(c)) sansVoir++;
    }

    @SubscribeEvent
    public static void depart(PlayerEvent.PlayerLoggedOutEvent e) {
        SEJOURS.remove(e.getEntity().getUUID());
    }

    @SubscribeEvent
    public static void arret(ServerStoppedEvent e) {
        SEJOURS.clear();
        EN_ROUTE.clear();
        RATES.clear();
        temoin = null;
    }

    private static void dire(ServerPlayer p, String x) {
        if (temoin != null) temoin.accept(p, x);
    }

    // ------------------------------------------------------------------ Spigot
    /** {@code Entity.activatedTick} de Mohist (public long) : lui seul reste éveillé loin des joueurs, le temps du trajet. null sans Mohist. */
    private static Field activation;
    private static boolean cherche;

    /** Rend l'ancienne valeur, pour la remettre à la fin du trajet. */
    private static long eveiller(ZombieSurvie z, long valeur) {
        if (!cherche) {
            cherche = true;
            try {
                Field f = Entity.class.getField("activatedTick");
                if (f.getType() == long.class) activation = f;
            } catch (ReflectiveOperationException | RuntimeException absent) {
                // Forge seul : pas de portée d'activation
            }
        }
        if (activation == null) return 0;
        try {
            long avant = activation.getLong(z);
            activation.setLong(z, valeur);
            return avant;
        } catch (IllegalAccessException | RuntimeException ex) {
            activation = null;
            HeraliszUtils.LOG.warn("[zombies] rodeur : activation de Spigot pas modifiable ({})", ex.toString());
            return 0;
        }
    }

    /** {départs, en route, arrivés, ont vu quelqu'un, abandons, personne ne pouvait venir, cible sans voir} ({@code /zombies stats}). */
    public static int[] compteurs() {
        return new int[]{departs, EN_ROUTE.size(), arrives, vus, abandons, personne, sansVoir};
    }
}
