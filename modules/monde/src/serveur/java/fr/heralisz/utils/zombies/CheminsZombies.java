package fr.heralisz.utils.zombies;

import fr.heraliz.noyau.api.Sols;
import fr.heralisz.utils.HeraliszUtils;
import it.unimi.dsi.fastutil.ints.Int2ObjectOpenHashMap;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceKey;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.BlockPathTypes;
import net.minecraft.world.level.pathfinder.Node;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

import java.util.ArrayList;
import java.util.List;
import java.util.Set;

/**
 * Budget et partage des recherches de chemin des zombies HeraliZ (24/10, « le calcul des chemins a un budget par tick, et
 * un groupe qui suit la même cible partage le même chemin »). Appelé par le mixin {@code CheminsZombiesMixin} au début de
 * chaque recherche de chemin d'un {@link ZombieSurvie} (fil serveur) :
 * <ul>
 *     <li>un autre zombie a cherché un chemin vers la même case il y a moins d'une seconde, en partant à 4 blocs au plus :
 *     on reprend une copie de son chemin, sans rien calculer ;</li>
 *     <li>sinon, s'il reste du budget ce tick ({@code chemins_budget} recherches et, depuis le 01/11,
 *     {@code chemins_budget_ms} millisecondes), Minecraft calcule ; sinon le zombie garde le chemin qu'il suit déjà (il
 *     ne s'arrête plus) et son objectif réessaie un peu plus tard.</li>
 * </ul>
 * 26/10 (banc 150 / 300 / 450 zombies) : avant tout ça, un zombie qui poursuit sa cible à moins de {@value #DIRECT} blocs,
 * à la même hauteur, la ligne droite libre au sol, y va tout droit (chemin d'un seul point, rien calculé) ; et une horde
 * qui suit la même créature reprend le chemin d'un voisin même si la cible a bougé d'une case ou deux ({@value #CIBLE_TICKS}
 * ticks au plus).
 * <p>
 * 01/11 : budget en temps en plus du nombre (un calcul vers une cible hors d'atteinte parcourt toutes les cases permises et
 * coûte autant que des dizaines de petits calculs : 40 calculs pouvaient prendre bien plus de 20 ms) ; le temps des calculs
 * est mesuré ({@code /zombies stats} : pire tick de la dernière minute).
 * <p>
 * 26/12 (« un pathfinding ultra bizarre ») : un chemin repris d'un voisin commençait toujours à SON premier point, parfois loin
 * derrière (demi-tour) ou de l'autre côté d'une clôture, d'un mur ou d'un plancher. Il est maintenant rejoint à son point le
 * plus avancé que le zombie atteint vraiment tout droit ({@link #rejoindre}) ; s'il n'y en a pas, vrai calcul. Et la ligne droite
 * est jugée avec la largeur du corps, plus seulement son axe : un coin de mur ou de porte n'arrête plus un zombie qui pousse
 * dessus. Retour en arrière : {@code chemins_precis = false}.
 */
@Mod.EventBusSubscriber(modid = HeraliszUtils.MODID)
public final class CheminsZombies {
    private CheminsZombies() {
    }

    /** Réponse « pas de calcul ce tick » (jamais rendue à Minecraft : le mixin rend le chemin en cours, ou null). */
    public static final Path REFUS = new Path(List.of(), BlockPos.ZERO, false);

    private record Entree(Path chemin, int tick, double x, double y, double z, ResourceKey<Level> monde) {
    }

    private record EntreeCible(Path chemin, int tick, double x, double y, double z, double cx, double cy, double cz,
                               ResourceKey<Level> monde) {
    }

    /** Chasse en ligne droite jusqu'à cette distance (blocs). */
    static final double DIRECT = 6.0;
    /** Un chemin repris est rejoint à cette distance au plus (blocs), en essayant tant de points au plus. */
    private static final double REJOINDRE = 4.5;
    private static final int ESSAIS_REJOINDRE = 4;
    /** Demi-largeur (un rien de moins que 0,3 : un zombie collé à un mur n'est pas dedans) et hauteur du corps, libres sur toute la ligne. */
    private static final double DEMI = 0.28, CORPS = 1.9;
    /** Chemin vers une créature repris d'un voisin pendant tant de ticks, si elle a bougé de 2 blocs au plus. */
    static final int CIBLE_TICKS = 10;

    /** Clé : case visée (BlockPos.asLong) ; cibles : identifiant de la créature visée (pas de Long ni d'Integer créés). */
    private static final Long2ObjectOpenHashMap<Entree> CACHE = new Long2ObjectOpenHashMap<>();
    private static final Int2ObjectOpenHashMap<EntreeCible> CACHE_CIBLE = new Int2ObjectOpenHashMap<>();
    private static int restant = Integer.MAX_VALUE, tick;
    /** Budget en temps de ce tick, temps déjà pris, début du calcul en cours (0 : aucun) ; pire tick de la minute. */
    private static long budgetNs = Long.MAX_VALUE, nsTick, debutCalcul, pireMinuteNs, pireNs, nsTout;
    private static long calcules, partages, refuses, directs, refusesTemps, gardes, pasRejoints;

    @SubscribeEvent
    public static void tickServeur(TickEvent.ServerTickEvent e) {
        if (e.phase != TickEvent.Phase.START) return;
        tick = e.getServer().getTickCount();
        int budget = ZombiesConfig.CHEMINS_BUDGET.get();
        restant = budget <= 0 ? Integer.MAX_VALUE : budget;
        double ms = ZombiesConfig.CHEMINS_BUDGET_MS.get();
        budgetNs = ms <= 0 ? Long.MAX_VALUE : (long) (ms * 1_000_000.0);
        if (nsTick > pireMinuteNs) pireMinuteNs = nsTick;
        nsTick = 0;
        debutCalcul = 0;
        if (tick % 1200 == 0) {
            pireNs = pireMinuteNs;
            pireMinuteNs = 0;
        }
        if (tick % 40 == 0) {
            CACHE.values().removeIf(en -> tick - en.tick > 20);
            CACHE_CIBLE.values().removeIf(en -> tick - en.tick > CIBLE_TICKS);
            LARGES.values().removeIf(l -> tick - l.tick > LARGE_ECHEC);
        }
    }

    /**
     * Budget épuisé : ce zombie peut-il garder le chemin qu'il suit ? 26/12 : seulement s'il mène à peu près là où il veut aller (trois
     * blocs). Avant, une attaque qui commençait recevait le chemin de sa promenade, et le zombie partait à l'opposé jusqu'au bout.
     */
    public static boolean encoreUtile(Mob mob, Path p, Set<BlockPos> cibles) {
        if (p == null || p.isDone()) return false;
        if (!ZombiesConfig.CHEMINS_PRECIS.get() || cibleDansEau(mob)) return true;
        BlockPos b = p.getTarget();
        for (BlockPos c : cibles) if (b.distSqr(c) <= 9) return true;
        return false;
    }

    /**
     * La cible de ce zombie est-elle dans l'eau ? (26/12, choix du propriétaire : les zombies ne poursuivent pas mieux dans l'eau.) Aucune
     * des corrections ne sert alors à l'atteindre, et à partir de {@code eau_refuge} blocs d'eau, ils l'attendent au bord ({@link NavigationZombie}).
     */
    static boolean cibleDansEau(Mob mob) {
        LivingEntity c = mob.getTarget();
        return c != null && c.isInWater();
    }

    /** Blocs d'eau de ce chemin. */
    static int eau(Path p) {
        int n = 0;
        for (int i = 0; i < p.getNodeCount(); i++) if (p.getNode(i).type == BlockPathTypes.WATER) n++;
        return n;
    }

    /** Assez d'eau sur ce chemin pour que les zombies s'arrêtent au bord ? Aussi quand il s'arrête en pleine eau, trop court pour la traverser. */
    static boolean refuge(Path p) {
        int r = ZombiesConfig.EAU_REFUGE.get();
        return r > 0 && (eau(p) >= r || !p.canReach() && p.getEndNode() != null && p.getEndNode().type == BlockPathTypes.WATER);
    }

    /** Reste-t-il de quoi calculer un chemin ce tick (nombre et temps) ? */
    static boolean peutCalculer() {
        return restant > 0 && nsTick < budgetNs;
    }

    /** Un zombie a gardé son chemin vers sa cible au lieu d'en calculer un ({@link NavigationZombie}). */
    static void garde() {
        gardes++;
    }

    /** La créature visée par ce chemin : la cible du zombie si le chemin va à sa case. */
    private static LivingEntity cible(Mob mob, Set<BlockPos> cibles) {
        LivingEntity c = mob.getTarget();
        return c != null && cibles.size() == 1 && c.level() == mob.level() && cibles.contains(c.blockPosition()) ? c : null;
    }

    /**
     * Ligne droite au sol du zombie à sa cible, case par case : de quoi marcher (place libre aux pieds et à la tête, sol
     * dessous qui porte). Seulement à la même hauteur (une marche au plus) et de près : sinon le vrai calcul.
     * <p>24/12 (nouvelle île : collines en couches de 1/8 de bloc) : le sol est suivi à sa vraie hauteur, avec la marche que
     * le zombie monte sans sauter. Avant, toute couche de sol comptait comme un mur : sur une pente, chaque zombie proche de
     * sa cible refaisait un calcul complet, et le budget de chemins y passait.
     */
    private static boolean ligneLibre(Mob mob, LivingEntity c) {
        if (!mob.onGround() || mob.isInWaterOrBubble() || Math.abs(c.getY() - mob.getY()) > 1.0) return false;
        double dx = c.getX() - mob.getX(), dz = c.getZ() - mob.getZ(), d2 = dx * dx + dz * dz;
        if (d2 > DIRECT * DIRECT) return false;
        if (ZombiesConfig.CHEMINS_PRECIS.get()) return !Double.isNaN(marcher(mob, c.getX(), c.getZ()));
        int pas = Mth.ceil(Math.sqrt(d2) * 2);
        double haut = mob.getY(), marche = mob.getStepHeight();   // hauteur des pieds, suivie de case en case
        int px = mob.getBlockX(), pz = mob.getBlockZ();
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        Level lv = mob.level();
        for (int i = 1; i <= pas; i++) {
            double f = (double) i / pas;
            int x = Mth.floor(mob.getX() + dx * f), z = Mth.floor(mob.getZ() + dz * f);
            if (x == px && z == pz) continue;
            px = x;
            pz = z;
            haut = solSuivant(lv, m, x, z, haut, marche);
            if (Double.isNaN(haut)) return false;
        }
        return true;
    }

    /**
     * Marche en ligne droite du zombie jusqu'à (x, z), son corps entier compris (26/12) : hauteur de ses pieds à l'arrivée, NaN si
     * un mur, un coin, un trou, une marche trop haute ou de l'eau l'arrête. Un pas d'un demi-bloc : le corps (0,6 de large) ne saute
     * aucune case. Seulement des blocs lus, rien de créé.
     */
    private static double marcher(Mob mob, double x, double z) {
        double x0 = mob.getX(), z0 = mob.getZ(), dx = x - x0, dz = z - z0;
        int pas = Mth.ceil(Math.sqrt(dx * dx + dz * dz) * 2);
        double haut = mob.getY(), marche = mob.getStepHeight();
        int px = mob.getBlockX(), pz = mob.getBlockZ(), ax = Integer.MIN_VALUE, az = 0, bx = 0, bz = 0;
        double hautVu = Double.NaN;
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        Level lv = mob.level();
        for (int i = 1; i <= pas; i++) {
            double f = (double) i / pas, ix = x0 + dx * f, iz = z0 + dz * f;
            int cx = Mth.floor(ix), cz = Mth.floor(iz);
            if (cx != px || cz != pz) {
                px = cx;
                pz = cz;
                haut = solSuivant(lv, m, cx, cz, haut, marche);
                if (Double.isNaN(haut)) return Double.NaN;
            }
            int x1 = Mth.floor(ix - DEMI), x2 = Mth.floor(ix + DEMI), z1 = Mth.floor(iz - DEMI), z2 = Mth.floor(iz + DEMI);
            if (x1 == ax && x2 == bx && z1 == az && z2 == bz && haut == hautVu && x1 == x2 && z1 == z2) continue;   // tout entier dans la même colonne
            ax = x1;
            bx = x2;
            az = z1;
            bz = z2;
            hautVu = haut;
            for (int cxx = x1; cxx <= x2; cxx++) {
                for (int czz = z1; czz <= z2; czz++) {
                    if ((cxx != cx || czz != cz) && !cote(lv, m, cxx, czz, ix, iz, haut, marche)) return Double.NaN;
                }
            }
        }
        return haut;
    }

    /** Une colonne que le corps ne fait que mordre : rien n'y dépasse la marche qu'il monte sans sauter, là où passe son corps. */
    private static boolean cote(Level lv, BlockPos.MutableBlockPos m, int x, int z, double ix, double iz, double haut, double marche) {
        double bas = haut + marche + 0.01;
        for (int y = Mth.floor(haut + 0.01), fin = Mth.floor(haut + CORPS); y <= fin; y++) {
            VoxelShape f = lv.getBlockState(m.set(x, y, z)).getCollisionShape(lv, m);
            if (f.isEmpty() || y + f.max(Direction.Axis.Y) <= bas) continue;
            if (f == net.minecraft.world.phys.shapes.Shapes.block()) return false;
            for (AABB b : f.toAabbs()) {
                if (y + b.maxY > bas && y + b.minY < haut + CORPS && x + b.maxX > ix - DEMI && x + b.minX < ix + DEMI && z + b.maxZ > iz - DEMI && z + b.minZ < iz + DEMI) return false;
            }
        }
        return true;
    }

    /**
     * Chemin d'un voisin, pris en route (26/12) : à partir de son point le plus avancé, à {@value #REJOINDRE} blocs au plus, que ce
     * zombie rejoint tout droit à pied. null : aucun (de l'autre côté d'un mur, d'une clôture, d'un étage, ou tous derrière un
     * obstacle) ; il calculera le sien.
     */
    private static Path rejoindre(Mob mob, Path p) {
        // cible dans l'eau : comme avant, rien de mieux ; même un chemin qui n'arrive pas encore jusqu'à l'eau (eau_refuge = 0, 26/12)
        boolean eau = cibleDansEau(mob) && !refuge(p) && (eau(p) > 0 || ZombiesConfig.EAU_REFUGE.get() == 0);
        return ZombiesConfig.CHEMINS_PRECIS.get() && !eau ? prendre(mob, p) : copie(p);
    }

    private static Path prendre(Mob mob, Path p) {
        if (!mob.onGround() || mob.isInWaterOrBubble()) return null;
        int essais = 0;
        for (int i = p.getNodeCount() - 1; i >= 0 && essais < ESSAIS_REJOINDRE; i--) {
            Node n = p.getNode(i);
            double dx = n.x + 0.5 - mob.getX(), dz = n.z + 0.5 - mob.getZ();
            if (dx * dx + dz * dz > REJOINDRE * REJOINDRE || Math.abs(n.y - mob.getY()) > 2.0) continue;
            essais++;
            double h = marcher(mob, n.x + 0.5, n.z + 0.5);
            // les pieds arrivent bien au même sol que ce point (une couche haute est sous sa case, une couche basse dedans)
            if (Double.isNaN(h) || h < n.y - 0.5 || h >= n.y + 1.0) continue;
            List<Node> noeuds = new ArrayList<>(p.getNodeCount() - i);
            for (int k = i; k < p.getNodeCount(); k++) noeuds.add(p.getNode(k));
            return new Path(noeuds, p.getTarget(), p.canReach());
        }
        pasRejoints++;
        return null;
    }

    /**
     * Hauteur des pieds dans la colonne (x, z) en venant de {@code haut} : la couche de sol de la case des pieds, ou de celle du
     * dessus (la pente change de rang de blocs), sinon le bloc du dessous. NaN : mur, vide, eau ou marche plus haute que
     * {@code marche}.
     */
    private static double solSuivant(Level lv, BlockPos.MutableBlockPos m, int x, int z, double haut, double marche) {
        int y = Mth.floor(haut + 0.01);
        BlockState pieds = lv.getBlockState(m.set(x, y, z));
        if (!Sols.couche(pieds) && !libre(lv, m)) {
            // un bloc plein à hauteur des pieds : la case du dessus, si la marche est petite (dessus d'une couche presque pleine)
            y++;
            pieds = lv.getBlockState(m.set(x, y, z));
            if (!Sols.couche(pieds) && !libre(lv, m)) return Double.NaN;
        }
        double sol;
        if (Sols.couche(pieds)) {
            sol = y + Sols.hauteur(pieds);
        } else {
            BlockState dessous = lv.getBlockState(m.set(x, y - 1, z));
            VoxelShape forme = dessous.getCollisionShape(lv, m);
            if (forme.isEmpty() || !dessous.getFluidState().isEmpty()) return Double.NaN;
            sol = y - 1 + forme.max(Direction.Axis.Y);   // clôture : 1,5 bloc, trop haut
        }
        return sol - haut <= marche && libre(lv, m.set(x, y + 1, z)) && (sol < y + 0.05 || libre(lv, m.set(x, y + 2, z))) ? sol : Double.NaN;
    }

    private static boolean libre(Level lv, BlockPos p) {
        BlockState s = lv.getBlockState(p);
        return s.getCollisionShape(lv, p).isEmpty() && s.getFluidState().isEmpty();
    }

    // ------------------------------------------------------------------ recherche plus large (26/12)
    /** Par créature visée : où elle était à la dernière recherche large, quand, et le chemin trouvé (null : vraiment hors d'atteinte). */
    private record Large(Path chemin, int tick, double x, double y, double z) {
    }

    private static final Int2ObjectOpenHashMap<Large> LARGES = new Int2ObjectOpenHashMap<>();
    /** Un chemin large sert 5 s à toute la horde ; un échec n'est pas refait avant 10 s ; une recherche large au plus tous les 5 ticks. */
    private static final int LARGE_BON = 100, LARGE_ECHEC = 200, LARGE_ECART = 5;
    private static int derniereLarge;
    private static boolean largeEnCours;
    private static long larges, largesTrouves, largesPartages;
    /** Recherches arrêtées à {@code calcul_max_ms}, et la dernière l'a-t-elle été. Coupée, une recherche large n'a rien prouvé : reprise 2 s après. */
    private static long coupees;
    private static boolean coupee;
    private static final int LARGE_COUPEE = 40;

    static void coupee() {
        coupee = true;
        coupees++;
    }

    /**
     * Le chemin de ce zombie n'atteint pas sa cible : recherche trop courte (joueur au fond d'une maison : le chemin le plus « proche »
     * menait dehors, contre le mur de sa chambre) ou cible vraiment hors d'atteinte (toit). Une seule recherche large répond pour toute
     * la horde : son chemin est gardé, et chaque zombie le prend au point qu'il peut rejoindre ({@link #rejoindre}). null : garder l'autre.
     */
    static Path large(Mob mob, net.minecraft.world.entity.Entity e, java.util.function.Supplier<Path> chercher) {
        Large l = LARGES.get(e.getId());
        boolean memePlace = l != null && e.distanceToSqr(l.x, l.y, l.z) <= 4;
        if (memePlace && l.chemin != null && tick - l.tick <= LARGE_BON) {
            Path p = prendre(mob, l.chemin);
            if (p != null) {
                largesPartages++;
                return p;
            }
        }
        if (memePlace && l.chemin == null && tick - l.tick <= LARGE_ECHEC || tick - derniereLarge < LARGE_ECART && tick >= derniereLarge || !peutCalculer()) return null;
        derniereLarge = tick;
        larges++;
        restant--;
        commencer();
        largeEnCours = true;
        coupee = false;
        Path p;
        try {
            p = chercher.get();
        } finally {
            largeEnCours = false;
        }
        boolean bon = p != null && p.canReach();
        LARGES.put(e.getId(), new Large(bon ? p : null, !bon && coupee ? tick - LARGE_ECHEC + LARGE_COUPEE : tick, e.getX(), e.getY(), e.getZ()));
        if (!bon) return null;
        largesTrouves++;
        return copie(p);
    }

    /** null : laisser Minecraft calculer ; {@link #REFUS} : rien ce tick ; sinon le chemin repris d'un autre zombie. */
    public static Path avant(Mob mob, Set<BlockPos> cibles) {
        if (largeEnCours) return null;   // recherche large : toujours calculée, déjà comptée
        LivingEntity c = cible(mob, cibles);
        if (c != null && ligneLibre(mob, c)) {
            directs++;
            BlockPos b = c.blockPosition();
            return new Path(new ArrayList<>(List.of(new Node(b.getX(), b.getY(), b.getZ()))), b, true);
        }
        if (c != null && ZombiesConfig.CHEMINS_PARTAGE.get()) {
            EntreeCible en = CACHE_CIBLE.get(c.getId());
            if (en != null && tick - en.tick <= CIBLE_TICKS && en.monde == mob.level().dimension()
                    && mob.distanceToSqr(en.x, en.y, en.z) <= 16 && c.distanceToSqr(en.cx, en.cy, en.cz) <= 4) {
                Path p = rejoindre(mob, en.chemin);
                if (p != null) {
                    partages++;
                    return p;
                }
            }
        }
        if (cibles.size() == 1 && ZombiesConfig.CHEMINS_PARTAGE.get()) {
            Entree en = CACHE.get(cibles.iterator().next().asLong());
            if (en != null && tick - en.tick <= 20 && en.monde == mob.level().dimension() && mob.distanceToSqr(en.x, en.y, en.z) <= 16) {
                Path p = rejoindre(mob, en.chemin);
                if (p != null) {
                    partages++;
                    return p;
                }
            }
        }
        if (restant <= 0) {
            refuses++;
            return REFUS;
        }
        if (nsTick >= budgetNs) {
            refusesTemps++;
            return REFUS;
        }
        restant--;
        calcules++;
        commencer();
        return null;
    }

    /** Chemin calculé par Minecraft : temps compté ; gardé une seconde pour les zombies voisins qui visent la même case. */
    public static void apres(Mob mob, Set<BlockPos> cibles, Path p) {
        if (debutCalcul != 0) {
            long ns = System.nanoTime() - debutCalcul;
            nsTout += ns;
            if (ns > LONG_NS) ns = isole(mob, cibles, p, ns);
            nsTick += ns;
            debutCalcul = 0;
        }
        if (p == null || p.getNodeCount() < 2 || cibles.size() != 1 || !ZombiesConfig.CHEMINS_PARTAGE.get()) return;
        LivingEntity c = cible(mob, cibles);
        if (c != null) CACHE_CIBLE.put(c.getId(), new EntreeCible(p, tick, mob.getX(), mob.getY(), mob.getZ(), c.getX(), c.getY(), c.getZ(),
                mob.level().dimension()));
        CACHE.put(cibles.iterator().next().asLong(), new Entree(p, tick, mob.getX(), mob.getY(), mob.getZ(), mob.level().dimension()));
    }

    /** Un calcul plus long que ça (3 ms) est regardé de près : 560 cases au plus en prennent bien moins. */
    private static final long LONG_NS = 3_000_000L;
    private static long plusLongNs, froidNs, arretsNs, prochaineLigneMs;
    /** Les premiers calculs après le démarrage : Java les lit encore ligne à ligne (39,7 ms pour le tout premier, 26/12) ; comptés à part. */
    private static final int FROID = 300;
    private static String plusLong = "aucun";

    /** Temps de processeur pris par ce fil (ns) ; -1 si Java ne sait pas le dire. */
    private static long cpu() {
        return FILS != null ? FILS.getCurrentThreadCpuTime() : -1;
    }

    private static final java.lang.management.ThreadMXBean FILS = fils();

    /** Repère du tick, pris à son premier calcul : le demander à chaque calcul coûtait une demi-milliseconde par tick (banc du 26/12, 400 zombies). */
    private static int repereTick = -1;
    private static long repereNs, repereCpu;

    private static void commencer() {
        debutCalcul = System.nanoTime();
        if (repereTick == tick) return;
        repereTick = tick;
        repereNs = debutCalcul;
        repereCpu = cpu();
    }

    /** Vrai travail du calcul en cours (ns) : son temps, moins celui où le fil du serveur était arrêté depuis le repère ; -1 si Java ne sait pas le dire. */
    static long travail() {
        if (repereCpu < 0) return -1;
        long ici = System.nanoTime(), arret = Math.max(0, ici - repereNs - (cpu() - repereCpu));
        return Math.max(0, ici - debutCalcul - arret);
    }

    private static java.lang.management.ThreadMXBean fils() {
        java.lang.management.ThreadMXBean f = java.lang.management.ManagementFactory.getThreadMXBean();
        return f.isCurrentThreadCpuTimeSupported() && f.isThreadCpuTimeEnabled() ? f : null;
    }

    /**
     * Calcul isolé très long (26/12, banc : 94,9 ms sur un tick pour un budget de 4) : une pause de Java tombée dedans (92 ms ce jour-là),
     * ou une machine occupée ailleurs, jamais un tronçon chargé (Minecraft ne lit ici que ceux déjà là, {@code getChunkNow}). Seul le temps
     * de processeur du fil du serveur compte pour le budget et {@code /zombies stats} ; le plus long est gardé, avec d'où à où.
     */
    private static long isole(Mob mob, Set<BlockPos> cibles, Path p, long ns) {
        long cpu = travail();
        long vrai = cpu < 0 ? ns : Math.min(ns, cpu), arret = ns - vrai;
        arretsNs += arret;
        if (calcules <= FROID) {
            froidNs = Math.max(froidNs, vrai);
            return vrai;
        }
        if (vrai > plusLongNs) {
            plusLongNs = vrai;
            BlockPos b = cibles.isEmpty() ? BlockPos.ZERO : cibles.iterator().next();
            plusLong = String.format(java.util.Locale.ROOT, "%.1f ms (serveur arrete en plus : %.1f ms%s), de %d %d %d a %d %d %d, %s points%s", vrai / 1.0E6, arret / 1.0E6,
                    largeEnCours ? ", recherche large" : "", mob.getBlockX(), mob.getBlockY(), mob.getBlockZ(), b.getX(), b.getY(), b.getZ(),
                    p == null ? "0" : String.valueOf(p.getNodeCount()), p == null || !p.canReach() ? ", n'y arrive pas" : "");
            long ms = System.currentTimeMillis();
            if (vrai > 10_000_000L && ms >= prochaineLigneMs) {
                prochaineLigneMs = ms + 10_000L;
                HeraliszUtils.LOG.warn("[zombies] calcul de chemin le plus long : {}", plusLong);
            }
        }
        return vrai;
    }

    /** Le plus long calcul isolé une fois Java échauffé, le plus long des premiers, et le temps où le serveur était arrêté pendant un calcul ({@code /zombies stats}). */
    static String plusLong() {
        return plusLong + String.format(java.util.Locale.ROOT, " ; dans les %d premiers apres le demarrage : %.1f ms ; serveur arrete pendant des calculs : %.0f ms en tout ; calculs coupes : %d", FROID, froidNs / 1.0E6, arretsNs / 1.0E6, coupees);
    }

    private static Path copie(Path p) {
        List<Node> noeuds = new ArrayList<>(p.getNodeCount());
        for (int i = 0; i < p.getNodeCount(); i++) noeuds.add(p.getNode(i));
        return new Path(noeuds, p.getTarget(), p.canReach());
    }

    /**
     * Compteurs depuis le démarrage : {calculés, repris d'un autre, refusés faute de budget, tout droit, refusés faute de
     * temps, gardés (cible loin ou hors d'atteinte), pire temps de calcul sur un tick de la dernière minute (ns), chemins de
     * voisins que rien ne permettait de rejoindre, temps de calcul depuis le démarrage (ns), recherches larges,
     * celles qui ont abouti, zombies servis par le chemin large d'un autre, et recherches coupées à {@code calcul_max_ms}}.
     */
    public static long[] compteurs() {
        return new long[]{calcules, partages, refuses, directs, refusesTemps, gardes, Math.max(pireNs, pireMinuteNs), pasRejoints, nsTout, larges, largesTrouves, largesPartages, coupees};
    }
}
