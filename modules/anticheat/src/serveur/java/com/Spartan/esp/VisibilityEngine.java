package com.Spartan.esp;

import com.Spartan.Spartan;
import com.Spartan.config.SpartanConfig;
import it.unimi.dsi.fastutil.ints.Int2ObjectOpenHashMap;
import it.unimi.dsi.fastutil.ints.IntIterator;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import it.unimi.dsi.fastutil.longs.LongArrayList;
import it.unimi.dsi.fastutil.objects.ObjectIterator;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.core.BlockPos;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Anti-ESP / anti-wallhack côté serveur.
 *
 * Un cheat ESP affiche les joueurs que le serveur envoie au client, murs compris.
 * Ici, le serveur n'envoie plus un joueur à un autre tant qu'aucune ligne de vue
 * n'existe entre eux : derrière un mur, dans un bâtiment fermé, sous terre, le
 * tricheur n'a tout simplement pas l'information. Aucun client injecté ne peut
 * afficher ce qu'il n'a jamais reçu.
 *
 * Jamais d'invisibilité injuste :
 * - anticipation : on montre la cible dès qu'elle serait visible après un pas de
 *   côté, un saut ou le mouvement en cours de l'observateur pendant son ping ;
 * - une cible vue reste envoyée hideDelayTicks après avoir disparu (pas de clignotement) ;
 * - toujours visibles : coéquipiers, joueurs en surbrillance (Glowing), même
 *   véhicule, très proches ; spectateurs et créatifs voient tout ;
 * - bruit : un joueur qui tire (TaCZ) ou parle (Simple Voice Chat) est envoyé aux
 *   joueurs à portée d'oreille, sinon son tir / sa voix ne serait pas joué chez eux ;
 * - une paire cachée qui n'a pas pu être revérifiée à temps (serveur saturé) est
 *   montrée (comportement vanilla), jamais l'inverse ;
 * - table des blocs qui cachent la vue pas encore calculée (quelques secondes après le
 *   démarrage, ou après un changement de réglage ou de tags) : personne n'est caché.
 *
 * Performances (50-70 joueurs) : les lignes de vue sont calculées sur d'autres
 * cœurs (EspWorkers) pendant le tick suivant ; le thread serveur ne fait que lister
 * les paires et appliquer les décisions. Une paire dont aucun des deux joueurs n'a
 * bougé et sans bloc modifié entre eux n'est pas recalculée. Mode synchrone
 * (threads = 0) avec budget de temps par tick pour les petites machines.
 *
 * La décision est lue par vanilla via ServerPlayer.broadcastToPlayer (Mixin) et
 * appliquée immédiatement quand elle change. État : thread serveur uniquement.
 *
 * Arrivées (26/12) : une première vue ne se calcule jamais depuis un instantané d'avant une téléportation ou un
 * changement de monde ({@link #aJour}). Minecraft demande « qui voit qui » en posant le joueur dans son nouveau monde,
 * AVANT l'événement qui faisait oublier son ancienne place : le rayon partait donc de l'île et finissait au camp (des
 * milliers de blocs lus par paire, 3 000 paires quand 50 joueurs reviennent ensemble) et sa réponse ne valait rien.
 *
 * Suivi à travers les murs (03/11, {@link SuiviMurs}) : les mêmes paires, échantillonnées dans la boucle des décisions,
 * signalent au staff un joueur dont la visée suit un joueur caché.
 */
public final class VisibilityEngine {
    /** Paire visible : revérifiée tous les N ticks (pour la cacher à temps). */
    private static final int VISIBLE_INTERVAL = 4;
    /** Rien n'a bougé : le résultat est repris tel quel au plus N ticks de suite. */
    private static final int STILL_MAX_TICKS = 20;
    /** Déplacement en dessous duquel un joueur est considéré immobile (blocs). */
    private static final double STILL_EPSILON = 0.05;
    /** Paire plus listée (hors de portée, joueur parti) depuis N ticks : oubliée. */
    private static final int STALE_TICKS = 40;
    /** Coéquipiers : test refait tous les N ticks. */
    private static final int ALLY_REFRESH = 40;
    /** Blocs modifiés retenus par tick ; au-delà, tout est considéré comme modifié. */
    private static final int MAX_CHANGES = 256;
    /** Un lot de calcul ne doit pas déborder sur plus d'un tick. */
    private static final long BATCH_DEADLINE_NANOS = 45_000_000L;
    private static final long NEVER = -1_000_000L;

    private static final Long2ObjectOpenHashMap<Pair> PAIRS = new Long2ObjectOpenHashMap<>();
    private static final Int2ObjectOpenHashMap<Snap> SNAPS = new Int2ObjectOpenHashMap<>();
    private static final Int2ObjectOpenHashMap<double[]> LAST_POS = new Int2ObjectOpenHashMap<>();
    /** Joueurs qui parlent (thread de Simple Voice Chat) : uuid → {fin (nanos), portée (bits du double)}. */
    private static final Map<UUID, long[]> VOICE = new ConcurrentHashMap<>();
    /** Blocs modifiés depuis le dernier tick, par monde (rend « sales » les paires immobiles proches). */
    private static final Map<Level, LongArrayList> CHANGES = new IdentityHashMap<>();
    private static boolean changesOverflow;

    // Calcul sur le thread serveur : première vue d'une paire et mode synchrone.
    private static final LevelVoxels MAIN_VOXELS = new LevelVoxels(true);
    private static final Raycaster MAIN_RAYS = new Raycaster(MAIN_VOXELS);
    private static final Sight MAIN_SIGHT = new Sight(MAIN_RAYS);

    private static final List<Pair> DUE = new ArrayList<>();
    private static final List<Pair> CHANGED = new ArrayList<>();
    private static final Stats STATS = new Stats();
    private static final Comparator<Pair> PRIORITY = (a, b) -> {
        int ka = a.lastCheck == NEVER ? 0 : a.visible ? 2 : 1;
        int kb = b.lastCheck == NEVER ? 0 : b.visible ? 2 : 1;
        return ka != kb ? Integer.compare(ka, kb) : Double.compare(a.dist, b.dist);
    };

    private static EspWorkers workers;
    private static EspWorkers.Batch inFlight;
    private static boolean active;
    private static long tick;

    /**
     * Réglages lus une fois par tick (et à chaque première vue) au lieu d'une fois par paire (2.9.5, perf) : le tri des
     * paires en lisait jusqu'à quatre pour chacune des ~22 000 paires d'un monde à 150 joueurs. Mêmes valeurs.
     */
    private static double minDistance;
    private static boolean revealAllies;
    private static double peek;
    private static int hideDelay;
    /** Réglage {@code freshPositions} (26/12) : faux = arrivées calculées comme avant (instantané du tick d'avant). */
    private static boolean positionsFraiches;
    /** Instantanés des joueurs d'un monde, dans l'ordre de sa liste (réutilisé, vidé après chaque monde). */
    private static Snap[] snapsMonde = new Snap[0];

    private VisibilityEngine() {
    }

    /** Une paire orientée : ce que l'observateur reçoit de la cible. */
    static final class Pair {
        final int observer;
        final int target;
        /** Monde où la paire a été vue : au changement de monde, seules les paires des autres mondes sont oubliées (26/12). */
        final Level monde;
        /** Décision appliquée au suivi vanilla : la cible est-elle envoyée à l'observateur ? */
        boolean visible = true;
        long lastSeen = NEVER;
        long lastCheck = NEVER;
        long lastComputed = NEVER;
        boolean lastResult;
        long nextCheck;
        long revealUntil = NEVER;
        long listed;
        boolean inFlight;
        double dist;
        boolean allied;
        long alliedAt = NEVER;
        // Positions lors du dernier calcul (paires immobiles).
        double ex;
        double ey;
        double ez;
        double tx;
        double ty;
        double tz;
        /** Suivi à travers les murs (03/11) : épisode en cours, null presque toujours (SuiviMurs). */
        SuiviCalcul.Episode suivi;
        /** Suivi à travers les murs : dernière fois vue à travers une porte, une trappe ou un bloc invisible. */
        long vuSuivi = NEVER;
        /** Tick où la cible a cessé d'être envoyée (19/11, interactions sur un joueur caché), NEVER si envoyée. */
        long cacheDepuis = NEVER;

        Pair(int observer, int target, Level monde) {
            this.observer = observer;
            this.target = target;
            this.monde = monde;
        }
    }

    /** Instantané d'un joueur pour ce tick. */
    static final class Snap {
        ServerPlayer p;
        ServerLevel level;
        int id;
        Sight.Eye eye;
        Sight.Body body;
        double fx;
        double fy;
        double fz;
        boolean seesAll;
        boolean glowing;
        Entity root;
        int lookahead;
        int range;
        /** Direction de la visée (vecteur unitaire), pour le tri rapide du suivi à travers les murs. */
        double lx;
        double ly;
        double lz;
    }

    /** Statistiques sur une fenêtre de 100 ticks (5 s). */
    static final class Stats {
        long ticks;
        long nanos;
        long maxNanos;
        long evals;
        long reused;
        long rays;
        long steps;
        long overruns;
        long failOpens;
        long firstLooks;
        long reveals;
        long hides;
        String last = "pas encore de mesure";
    }

    private static long key(int observer, int target) {
        return ((long) observer << 32) | (target & 0xFFFFFFFFL);
    }

    // ------------------------------------------------------------------ décision (Mixin)

    /**
     * Appelé par vanilla (ServerPlayer.broadcastToPlayer, via Mixin) chaque fois qu'il
     * se demande s'il doit envoyer {@code target} à {@code observer}.
     * @return true pour NE PAS l'envoyer
     */
    public static boolean hides(ServerPlayer target, ServerPlayer observer) {
        if (!active || target == observer || observer.isSpectator() || !target.server.isSameThread()) {
            return false;
        }
        Pair pr = PAIRS.get(key(observer.getId(), target.getId()));
        if (pr == null) {
            pr = firstLook(observer, target);
        }
        if (!pr.visible && tick - pr.lastCheck > SpartanConfig.ESP_FAIL_OPEN_TICKS.get()) {
            return false; // pas revérifiée à temps : on montre
        }
        return !pr.visible;
    }

    /**
     * Interactions (19/11) : l'anti-ESP cache {@code target} à {@code observer} depuis au moins {@code ticks} ticks, la
     * décision est à jour (pas montrée faute de temps) et Minecraft ne lui envoie vraiment plus cette cible (suivi des
     * entités) : le jeu de l'observateur n'a pas ce joueur, il ne peut ni le frapper ni cliquer dessus. Faux dans le doute.
     * Thread serveur.
     */
    public static boolean cacheeConfirmee(ServerPlayer observer, ServerPlayer target, long ticks) {
        if (!active || observer == target || !observer.server.isSameThread()) {
            return false;
        }
        Pair pr = PAIRS.get(key(observer.getId(), target.getId()));
        if (pr == null || pr.visible || pr.cacheDepuis == NEVER || tick - pr.cacheDepuis < ticks
                || tick - pr.lastCheck > SpartanConfig.ESP_FAIL_OPEN_TICKS.get()) {
            return false;
        }
        return Boolean.FALSE.equals(TrackerAccess.isSent(observer, target));
    }

    /** Paire jamais vue (entrée dans la portée, connexion, téléportation) : décision immédiate. */
    private static Pair firstLook(ServerPlayer observer, ServerPlayer target) {
        lireReglages();
        Snap o = aJour(observer);
        Snap t = aJour(target);
        Pair pr = new Pair(o.id, t.id, o.level);
        pr.listed = tick;
        pr.dist = distance(o, t);
        if (alwaysVisible(o, t, pr)) {
            pr.lastSeen = tick;
            pr.lastCheck = tick;
            pr.nextCheck = tick + VISIBLE_INTERVAL;
        } else {
            MAIN_VOXELS.reset();
            computeNow(pr, o, t);
            pr.visible = tick - pr.lastSeen <= SpartanConfig.ESP_HIDE_DELAY_TICKS.get();
            if (!pr.visible) {
                pr.cacheDepuis = tick;
            }
        }
        PAIRS.put(key(o.id, t.id), pr);
        STATS.firstLooks++;
        return pr;
    }

    /**
     * Instantané du joueur pour une première vue : celui du dernier tick, sauf s'il a été téléporté ou a changé de monde
     * depuis (26/12). Alors l'instantané est refait à sa vraie place, sans vitesse, et gardé pour toutes ses paires de ce
     * tick (cinquante arrivants : un instantané chacun, pas un par paire).
     */
    private static Snap aJour(ServerPlayer p) {
        Snap s = SNAPS.get(p.getId());
        if (!positionsFraiches) {
            return s == null || s.p != p ? snap(p, false) : s; // comme avant le 26/12
        }
        if (s != null && s.p == p && s.level == p.serverLevel()
                && !Sight.teleporte(p.getX() - s.fx, p.getY() - s.fy, p.getZ() - s.fz)) {
            return s;
        }
        if (s != null) {
            LAST_POS.remove(s.id); // sa place d'avant ne donne aucune vitesse
        }
        s = snap(p, false);
        SNAPS.put(s.id, s);
        return s;
    }

    // ------------------------------------------------------------------ tick

    /** Fin de chaque tick serveur. */
    public static void tick(MinecraftServer server) {
        tick++;
        if (!SpartanConfig.ENABLED.get() || !SpartanConfig.ESP_ENABLED.get()) {
            if (active) {
                shutdown();
            }
            return;
        }
        // table des blocs qui cachent la vue : calculée sur un fil à part (démarrage, réglage ou tags changés, 2.10.2) ;
        // tant qu'elle n'est pas prête, l'anti-ESP est comme désactivé : personne n'est caché, rien n'est calculé
        Occluders.refresh();
        if (!Occluders.prete()) {
            if (active) {
                shutdown(); // tout ce qui était caché est renvoyé
            }
            return;
        }
        active = true;
        long start = System.nanoTime();
        lireReglages();
        long rays0 = MAIN_RAYS.rays();
        long steps0 = MAIN_RAYS.steps();
        // cases de construction de CRac demandées par les threads au tick d'avant (avant le tri des paires)
        StructuresCrac.resoudre(VisibilityEngine::marquer);
        MAIN_VOXELS.reset();
        configureWorkers();
        int viewRange = server.getPlayerList().getViewDistance() * 16;

        // 1. Résultats du lot calculé pendant ce tick par les autres cœurs.
        collect();

        // 2. Instantanés des joueurs.
        SNAPS.clear();
        for (ServerLevel level : server.getAllLevels()) {
            for (ServerPlayer p : level.players()) {
                SNAPS.put(p.getId(), snap(p, true));
            }
        }
        if (tick % 200 == 0) {
            IntIterator ids = LAST_POS.keySet().iterator();
            while (ids.hasNext()) {
                if (!SNAPS.containsKey(ids.nextInt())) {
                    ids.remove();
                }
            }
        }
        voiceReveals(server);

        // 3. Paires à portée de suivi vanilla : décision immédiate, résultat repris, ou calcul à planifier.
        DUE.clear();
        for (ServerLevel level : server.getAllLevels()) {
            List<ServerPlayer> players = level.players();
            LongArrayList changes = CHANGES.get(level);
            int n = players.size();
            if (n < 2) {
                continue; // aucune paire
            }
            // 2.9.5 : instantané de chaque joueur cherché une fois (avant : deux recherches par paire, n × n)
            Snap[] snaps = snapsMonde.length >= n ? snapsMonde : (snapsMonde = new Snap[Math.max(n, snapsMonde.length * 2)]);
            for (int i = 0; i < n; i++) {
                snaps[i] = SNAPS.get(players.get(i).getId());
            }
            for (int i = 0; i < n; i++) {
                // bots de charge (/bots) : pas observateurs (aucun écran), seulement cibles
                if (players.get(i).getTags().contains("heraliz_bot")) continue;
                Snap o = snaps[i];
                if (o == null) {
                    continue;
                }
                for (int j = 0; j < n; j++) {
                    Snap t = snaps[j];
                    if (i == j || t == null) {
                        continue;
                    }
                    double dx = o.fx - t.fx;
                    double dz = o.fz - t.fz;
                    double range = Math.min(t.range, viewRange) + 2.0;
                    if (dx * dx + dz * dz > range * range) {
                        continue;
                    }
                    long k = key(o.id, t.id);
                    Pair pr = PAIRS.get(k);
                    if (pr == null) {
                        pr = new Pair(o.id, t.id, level);
                        PAIRS.put(k, pr);
                    }
                    pr.listed = tick;
                    pr.dist = distance(o, t);
                    if (alwaysVisible(o, t, pr)) {
                        pr.lastSeen = tick;
                        pr.lastCheck = tick;
                        pr.nextCheck = tick + VISIBLE_INTERVAL;
                    } else if (!pr.inFlight && tick >= pr.nextCheck) {
                        if (unchanged(pr, o, t, changes)) {
                            reuse(pr); // rien n'a bougé entre eux : le dernier résultat tient
                        } else {
                            DUE.add(pr);
                        }
                    }
                }
            }
            Arrays.fill(snaps, 0, n, null); // ne garde aucun joueur d'un tick à l'autre
        }
        CHANGES.clear();
        changesOverflow = false;

        // 4. Calcul : lot envoyé aux autres cœurs, ou sur ce thread dans le budget.
        int done = 0;
        if (!DUE.isEmpty()) {
            DUE.sort(PRIORITY);
            if (workers != null) {
                dispatch();
            } else {
                long budget = SpartanConfig.ESP_BUDGET_MICROS.get() * 1000L;
                for (Pair pr : DUE) {
                    if ((done & 7) == 7 && System.nanoTime() - start > budget) {
                        STATS.overruns++;
                        break;
                    }
                    Snap o = SNAPS.get(pr.observer);
                    Snap t = SNAPS.get(pr.target);
                    if (o != null && t != null) {
                        computeNow(pr, o, t);
                        done++;
                    }
                }
            }
        }

        // 5. Décisions, puis application immédiate de celles qui changent.
        int failOpen = SpartanConfig.ESP_FAIL_OPEN_TICKS.get();
        CHANGED.clear();
        int hidden = 0;
        // suivi à travers les murs (03/11) : échantillonné dans cette même boucle, sur les paires déjà calculées
        boolean suivi = SuiviMurs.debut(tick);
        ObjectIterator<Pair> it = PAIRS.values().iterator();
        while (it.hasNext()) {
            Pair pr = it.next();
            if (tick - pr.listed > STALE_TICKS) {
                it.remove();
                continue;
            }
            if (suivi) {
                if (SuiviMurs.candidate(pr, tick)) {
                    Snap so = SNAPS.get(pr.observer);
                    Snap st = SNAPS.get(pr.target);
                    if (so != null && st != null) {
                        SuiviMurs.echantillon(pr, so, st, tick);
                    } else {
                        SuiviMurs.clore(pr);
                    }
                } else if (pr.suivi != null) {
                    SuiviMurs.clore(pr);
                }
            }
            boolean vis = tick - pr.lastSeen <= hideDelay || tick < pr.revealUntil;
            if (!vis && tick - pr.lastCheck > failOpen) {
                vis = true;
                STATS.failOpens++;
            }
            if (vis != pr.visible) {
                pr.visible = vis;
                CHANGED.add(pr);
                if (!vis) {
                    STATS.hides++;
                    pr.cacheDepuis = tick;
                }
            }
            if (!pr.visible) {
                hidden++;
            }
        }
        for (Pair pr : CHANGED) {
            apply(pr);
        }

        long dt = System.nanoTime() - start;
        STATS.ticks++;
        STATS.nanos += dt;
        STATS.maxNanos = Math.max(STATS.maxNanos, dt);
        STATS.evals += done;
        STATS.rays += MAIN_RAYS.rays() - rays0;
        STATS.steps += MAIN_RAYS.steps() - steps0;
        if (STATS.ticks >= 100) {
            closeWindow(hidden);
        }
    }

    /** Dernière valeur du réglage {@code threads} vue, et nombre de fils qui en découle (-2 : pas encore calculé). */
    private static int reglageThreads = -2, threadsVoulus;

    /**
     * Threads de calcul selon la config (0 = thread serveur, -1 = automatique). 19/11 (audit des lenteurs, C13) : le nombre
     * de fils n'est recalculé que si le réglage change (chargement, relecture) ; avant, {@code availableProcessors()} était
     * appelé à chaque tick (dans un conteneur, Java relit alors les fichiers cgroup quand son cache expire : jusqu'à 119 ms
     * relevés le 18/11).
     */
    private static void configureWorkers() {
        int reglage = SpartanConfig.ESP_THREADS.get();
        if (reglage != reglageThreads) {
            reglageThreads = reglage;
            threadsVoulus = reglage < 0 ? Math.max(1, Math.min(4, Runtime.getRuntime().availableProcessors() / 4)) : reglage;
        }
        int wanted = threadsVoulus;
        int current = workers == null ? 0 : workers.threads();
        if (wanted == current) {
            return;
        }
        if (workers != null) {
            if (inFlight != null) {
                inFlight.cancel = true;
                releaseInFlight();
            }
            workers.shutdown();
            workers = null;
        }
        if (wanted > 0) {
            workers = new EspWorkers(wanted);
            Spartan.LOGGER.info("[Spartan] Anti-ESP : lignes de vue calculées sur {} thread(s) séparé(s).", wanted);
        }
    }

    private static void dispatch() {
        if (inFlight != null) {
            return; // le lot précédent n'est pas fini : ces paires attendront
        }
        EspWorkers.Job[] jobs = new EspWorkers.Job[DUE.size()];
        int n = 0;
        for (Pair pr : DUE) {
            Snap o = SNAPS.get(pr.observer);
            Snap t = SNAPS.get(pr.target);
            if (o == null || t == null) {
                continue;
            }
            remember(pr, o, t);
            pr.inFlight = true;
            // +1 tick : le résultat ne sera appliqué qu'au tick suivant.
            jobs[n++] = new EspWorkers.Job(pr, o.level, o.level.getMinSection(), o.level.getSectionsCount(),
                    o.eye, t.body, o.lookahead + 1);
        }
        if (n == 0) {
            return;
        }
        if (n < jobs.length) {
            jobs = Arrays.copyOf(jobs, n);
        }
        inFlight = workers.submit(jobs, tick, SpartanConfig.ESP_PEEK.get(), SpartanConfig.ESP_JUMP.get(),
                System.nanoTime() + BATCH_DEADLINE_NANOS);
    }

    /** Récupère les tranches finies du lot en cours. */
    private static void collect() {
        EspWorkers.Batch b = inFlight;
        if (b == null) {
            return;
        }
        boolean all = true;
        for (int k = 0; k < b.slices; k++) {
            if (b.collected[k]) {
                continue;
            }
            if (b.finished.get(k) == 0) {
                all = false;
                continue;
            }
            b.collected[k] = true;
            STATS.rays += b.rays[k];
            STATS.steps += b.steps[k];
            for (int i = k; i < b.jobs.length; i += b.slices) {
                Pair pr = (Pair) b.jobs[i].pair();
                pr.inFlight = false;
                if (b.done[i]) {
                    result(pr, b.seen[i], b.tick);
                    STATS.evals++;
                } else {
                    STATS.overruns++;
                }
            }
        }
        if (all) {
            inFlight = null;
        } else if (tick - b.tick > 2) {
            b.cancel = true; // les threads abandonnent le reste au prochain point de contrôle
        }
    }

    /** Lot abandonné (changement de config, arrêt) : ses paires redeviennent libres. */
    private static void releaseInFlight() {
        if (inFlight != null) {
            for (EspWorkers.Job j : inFlight.jobs) {
                ((Pair) j.pair()).inFlight = false;
            }
            inFlight = null;
        }
    }

    /** Calcul immédiat sur le thread serveur. */
    private static void computeNow(Pair pr, Snap o, Snap t) {
        remember(pr, o, t);
        MAIN_VOXELS.use(o.level, o.level.getMinSection(), o.level.getSectionsCount());
        boolean seen;
        try {
            seen = MAIN_SIGHT.canSee(o.eye, t.body, o.lookahead, SpartanConfig.ESP_PEEK.get(), SpartanConfig.ESP_JUMP.get());
        } catch (RuntimeException e) {
            seen = true;
        }
        result(pr, seen, tick);
    }

    /** Positions au moment du calcul (pour reconnaître une paire immobile). */
    private static void remember(Pair pr, Snap o, Snap t) {
        pr.ex = o.eye.x();
        pr.ey = o.eye.y();
        pr.ez = o.eye.z();
        pr.tx = t.body.cx();
        pr.ty = t.body.cy();
        pr.tz = t.body.cz();
    }

    private static void result(Pair pr, boolean seen, long at) {
        pr.lastCheck = Math.max(pr.lastCheck, at);
        pr.lastComputed = at;
        pr.lastResult = seen;
        if (seen) {
            pr.lastSeen = Math.max(pr.lastSeen, at);
        }
        boolean shown = tick - pr.lastSeen <= hideDelay;
        pr.nextCheck = tick + (shown ? VISIBLE_INTERVAL : hiddenInterval(pr.dist));
    }

    /** Le dernier résultat calculé reste valable : rien n'a bougé entre eux. */
    private static void reuse(Pair pr) {
        pr.lastCheck = tick;
        if (pr.lastResult) {
            pr.lastSeen = tick;
        }
        boolean shown = tick - pr.lastSeen <= hideDelay;
        pr.nextCheck = tick + (shown ? VISIBLE_INTERVAL : hiddenInterval(pr.dist));
        STATS.reused++;
    }

    /**
     * Ni l'observateur ni la cible n'ont bougé depuis le dernier calcul, aucun bloc n'a
     * changé entre eux, et ce calcul date de moins d'une seconde.
     */
    private static boolean unchanged(Pair pr, Snap o, Snap t, LongArrayList changes) {
        if (pr.lastComputed == NEVER || tick - pr.lastComputed > STILL_MAX_TICKS || changesOverflow) {
            return false;
        }
        if (Math.abs(pr.ex - o.eye.x()) > STILL_EPSILON || Math.abs(pr.ey - o.eye.y()) > STILL_EPSILON
                || Math.abs(pr.ez - o.eye.z()) > STILL_EPSILON || Math.abs(pr.tx - t.body.cx()) > STILL_EPSILON
                || Math.abs(pr.ty - t.body.cy()) > STILL_EPSILON || Math.abs(pr.tz - t.body.cz()) > STILL_EPSILON) {
            return false;
        }
        if (changes == null || changes.isEmpty()) {
            return true;
        }
        double m = peek + 2.0;
        double minX = Math.min(o.eye.x(), t.body.minX()) - m;
        double minY = Math.min(o.eye.y(), t.body.minY()) - m;
        double minZ = Math.min(o.eye.z(), t.body.minZ()) - m;
        double maxX = Math.max(o.eye.x(), t.body.maxX()) + m;
        double maxY = Math.max(o.eye.y(), t.body.maxY()) + m;
        double maxZ = Math.max(o.eye.z(), t.body.maxZ()) + m;
        for (int i = 0; i < changes.size(); i++) {
            long p = changes.getLong(i);
            int x = BlockPos.getX(p);
            int y = BlockPos.getY(p);
            int z = BlockPos.getZ(p);
            if (x + 1 >= minX && x <= maxX && y + 1 >= minY && y <= maxY && z + 1 >= minZ && z <= maxZ) {
                return false;
            }
        }
        return true;
    }

    /** Un bloc a changé (porte ouverte, mur cassé…) : appelé par ServerLevel.sendBlockUpdated (Mixin). */
    public static void onBlockChanged(Level level, BlockPos pos) {
        if (!active) {
            return;
        }
        StructuresCrac.oublier(level, pos);
        marquer(level, pos);
    }

    /** Bloc à reprendre dans les lignes de vue (bloc changé, case de construction calculée). Thread serveur. */
    private static void marquer(Level level, BlockPos pos) {
        if (changesOverflow) {
            return;
        }
        LongArrayList list = CHANGES.computeIfAbsent(level, k -> new LongArrayList());
        if (list.size() >= MAX_CHANGES) {
            changesOverflow = true;
            return;
        }
        list.add(pos.asLong());
    }

    /** Cible cachée : revérifiée d'autant plus souvent qu'elle est proche. */
    private static int hiddenInterval(double dist) {
        if (dist < 16) {
            return 1;
        }
        if (dist < 32) {
            return 2;
        }
        if (dist < 64) {
            return 3;
        }
        return dist < 128 ? 4 : 6;
    }

    /** Cas où la cible est toujours envoyée, sans calcul de ligne de vue. */
    private static boolean alwaysVisible(Snap o, Snap t, Pair pr) {
        if (o.seesAll || t.glowing || pr.dist < minDistance) {
            return true;
        }
        if (o.root == t.root && o.root != o.p) {
            return true; // même véhicule
        }
        if (revealAllies) {
            if (tick - pr.alliedAt >= ALLY_REFRESH) {
                pr.alliedAt = tick;
                pr.allied = Allies.allied(o.p, t.p);
            }
            return pr.allied;
        }
        return false;
    }

    private static void apply(Pair pr) {
        Snap o = SNAPS.get(pr.observer);
        Snap t = SNAPS.get(pr.target);
        if (o != null && t != null) {
            TrackerAccess.refresh(o.p, t.p);
        }
    }

    private static void lireReglages() {
        minDistance = SpartanConfig.ESP_MIN_DISTANCE.get();
        revealAllies = SpartanConfig.ESP_ALLIES.get();
        peek = SpartanConfig.ESP_PEEK.get();
        hideDelay = SpartanConfig.ESP_HIDE_DELAY_TICKS.get();
        positionsFraiches = SpartanConfig.ESP_FRESH_POSITIONS.get();
    }

    private static double distance(Snap o, Snap t) {
        double dx = o.eye.x() - t.body.cx();
        double dy = o.eye.y() - t.body.cy();
        double dz = o.eye.z() - t.body.cz();
        return Math.sqrt(dx * dx + dy * dy + dz * dz);
    }

    private static Snap snap(ServerPlayer p, boolean remember) {
        Snap s = new Snap();
        s.p = p;
        s.level = p.serverLevel();
        s.id = p.getId();
        Vec3 pos = p.position();
        double vx = 0;
        double vy = 0;
        double vz = 0;
        double[] last = LAST_POS.get(s.id);
        if (last != null) {
            vx = pos.x - last[0];
            vy = pos.y - last[1];
            vz = pos.z - last[2];
            if (Sight.teleporte(vx, vy, vz)) {
                vx = 0;
                vy = 0;
                vz = 0;
            }
        }
        if (remember) {
            if (last == null) {
                LAST_POS.put(s.id, new double[] {pos.x, pos.y, pos.z});
            } else {
                last[0] = pos.x;
                last[1] = pos.y;
                last[2] = pos.z;
            }
        }
        Vec3 eye = p.getEyePosition();
        s.eye = new Sight.Eye(eye.x, eye.y, eye.z, vx, vy, vz, p.onGround());
        AABB box = p.getBoundingBox();
        s.root = p.getRootVehicle();
        if (s.root != p) {
            box = box.minmax(s.root.getBoundingBox()); // passager : visible dès que son véhicule l'est
        }
        s.body = new Sight.Body(box.minX, box.minY, box.minZ, box.maxX, box.maxY, box.maxZ, vx, vy, vz);
        s.fx = pos.x;
        s.fy = pos.y;
        s.fz = pos.z;
        s.lookahead = Math.max(1, Math.min(8, Math.round(Math.max(0, p.latency) / 50f) + 1));
        s.seesAll = p.isSpectator()
                || (SpartanConfig.ESP_BYPASS_CREATIVE.get() && p.isCreative())
                || (SpartanConfig.ESP_STAFF_SEE_ALL.get() && p.hasPermissions(2));
        s.glowing = p.isCurrentlyGlowing();
        double yaw = Math.toRadians(p.getYRot());
        double pitch = Math.toRadians(p.getXRot());
        s.lx = -Math.sin(yaw) * Math.cos(pitch);
        s.ly = -Math.sin(pitch);
        s.lz = Math.cos(yaw) * Math.cos(pitch);
        int range = TrackerAccess.effectiveRange(p);
        s.range = range > 0 ? range : 512;
        return s;
    }

    /**
     * Suivi à travers les murs : un allié de l'observateur (hors la cible) a-t-il vu la cible depuis moins de {@code ticks}
     * (annonces en vocal, ping) ? Appelé rarement (début d'un épisode, puis toutes les 2 s). Thread serveur.
     */
    static boolean allieVoit(Snap o, Snap t, int ticks) {
        if (ticks <= 0) {
            return false;
        }
        for (ServerPlayer q : o.level.players()) {
            if (q == o.p || q == t.p) {
                continue;
            }
            Pair qp = PAIRS.get(key(q.getId(), t.id));
            if (qp != null && tick - qp.lastSeen <= ticks && Allies.allied(o.p, q)) {
                return true;
            }
        }
        return false;
    }

    // ------------------------------------------------------------------ bruits

    /**
     * Un bruit lié à une entité (tir TaCZ…) : elle est montrée tout de suite aux joueurs
     * à moins de {@code radius} blocs, pendant {@code ticks}. Sinon leur client ignorerait
     * le son (TaCZ ne joue un tir que si le tireur existe chez le client). Thread serveur.
     */
    public static void reveal(Entity source, double radius, int ticks) {
        if (!active || !(source instanceof ServerPlayer src) || !(src.level() instanceof ServerLevel level)
                || !src.server.isSameThread()) {
            return;
        }
        double r2 = radius * radius;
        for (ServerPlayer obs : level.players()) {
            if (obs == src || obs.distanceToSqr(src) > r2) {
                continue;
            }
            long k = key(obs.getId(), src.getId());
            Pair pr = PAIRS.get(k);
            if (pr == null) {
                pr = new Pair(obs.getId(), src.getId(), level);
                pr.listed = tick;
                PAIRS.put(k, pr);
            }
            pr.revealUntil = Math.max(pr.revealUntil, tick + ticks);
            if (!pr.visible) {
                pr.visible = true;
                STATS.reveals++;
                TrackerAccess.refresh(obs, src);
            }
        }
    }

    /** Simple Voice Chat : un joueur parle (appelé depuis le thread réseau de la voix). */
    public static void noteVoice(UUID speaker, double range) {
        long until = System.nanoTime() + 250_000_000L;
        VOICE.put(speaker, new long[] {until, Double.doubleToLongBits(range)});
    }

    private static void voiceReveals(MinecraftServer server) {
        if (VOICE.isEmpty()) {
            return;
        }
        long now = System.nanoTime();
        int ticks = SpartanConfig.ESP_VOICE_REVEAL_TICKS.get();
        boolean on = SpartanConfig.ESP_REVEAL_VOICE.get();
        VOICE.entrySet().removeIf(e -> {
            long[] v = e.getValue();
            if (now > v[0]) {
                return true;
            }
            ServerPlayer p = on ? server.getPlayerList().getPlayer(e.getKey()) : null;
            if (p != null) {
                reveal(p, Double.longBitsToDouble(v[1]), ticks);
            }
            return false;
        });
    }

    // ------------------------------------------------------------------ cycle de vie

    /** Déconnexion, réapparition : l'état du joueur repart de zéro. */
    public static void forget(ServerPlayer p) {
        oublier(p, null);
    }

    /**
     * Changement de monde : tout est oublié, sauf les paires calculées dans le nouveau monde (26/12). Minecraft vient de les
     * demander en posant le joueur, elles sont justes ({@link #aJour}) : un joueur caché reste caché (les jeter le faisait
     * passer pour visible jusqu'au tick suivant), un joueur visible est revérifié dès le prochain tick, comme avant.
     */
    public static void changeDeMonde(ServerPlayer p) {
        oublier(p, positionsFraiches ? p.serverLevel() : null);
    }

    /**
     * Oublie les paires du joueur, sauf celles vues dans {@code garde} (null : toutes). 26/12 : ses paires sont cherchées
     * par leur clé (deux par joueur connecté), au lieu de relire toute la table (des milliers de paires) à chaque joueur
     * qui change de monde. Une paire avec un joueur déjà parti a été oubliée à son départ ; sinon elle s'en va seule après
     * {@link #STALE_TICKS}.
     */
    private static void oublier(ServerPlayer p, Level garde) {
        int id = p.getId();
        if (positionsFraiches) {
            for (ServerPlayer q : p.server.getPlayerList().getPlayers()) {
                oublier(key(id, q.getId()), garde);
                oublier(key(q.getId(), id), garde);
            }
        } else {
            PAIRS.values().removeIf(pr -> pr.observer == id || pr.target == id);
        }
        LAST_POS.remove(id);
        SNAPS.remove(id);
        VOICE.remove(p.getUUID());
    }

    private static void oublier(long cle, Level garde) {
        Pair pr = PAIRS.get(cle);
        if (pr == null) {
            return;
        }
        if (garde == null || pr.monde != garde) {
            PAIRS.remove(cle);
        } else if (pr.visible) {
            // même état qu'une paire neuve : montrée, à calculer au prochain tick, sans délai avant de la cacher
            pr.lastSeen = NEVER;
            pr.lastCheck = NEVER;
            pr.lastComputed = NEVER;
            pr.nextCheck = 0;
        }
    }

    /** Désactivé (config) : tout ce qui était caché est renvoyé. */
    private static void shutdown() {
        active = false;
        if (inFlight != null) {
            inFlight.cancel = true;
            releaseInFlight();
        }
        for (Pair pr : PAIRS.values()) {
            if (!pr.visible) {
                pr.visible = true;
                apply(pr);
            }
        }
        PAIRS.clear();
        SNAPS.clear();
        LAST_POS.clear();
        CHANGES.clear();
        StructuresCrac.vider();
    }

    /** Arrêt du serveur : rien ne doit survivre (serveur intégré). */
    public static void reset() {
        active = false;
        if (inFlight != null) {
            inFlight.cancel = true;
            inFlight = null;
        }
        if (workers != null) {
            workers.shutdown();
            workers = null;
        }
        PAIRS.clear();
        SNAPS.clear();
        LAST_POS.clear();
        VOICE.clear();
        CHANGES.clear();
        ChunkTable.clear();
        StructuresCrac.vider();
        SuiviMurs.reset();
    }

    /** Chunk chargé (thread serveur) : lisible par les threads de calcul. */
    public static void onChunkLoad(net.minecraftforge.event.level.ChunkEvent.Load event) {
        ChunkTable.onLoad(event);
    }

    public static void onChunkUnload(net.minecraftforge.event.level.ChunkEvent.Unload event) {
        ChunkTable.onUnload(event);
    }

    /** Tags de blocs rechargés. */
    public static void onTagsUpdated() {
        Occluders.invalidate();
    }

    public static boolean isActive() {
        return active;
    }

    // ------------------------------------------------------------------ diagnostic

    private static void closeWindow(int hidden) {
        Stats s = STATS;
        double avgMs = s.nanos / 1e6 / s.ticks;
        s.last = String.format("%d paires suivies, %d cachées | thread serveur : %.2f ms/tick en moyenne (max %.2f), "
                        + "calcul : %s | %.0f calculs/s (%.0f repris sans calcul), %.0f rayons/s (%.0f blocs/rayon) | "
                        + "%d premières vues, %d cachées, %d montrées par bruit, %d montrées faute de temps, "
                        + "%d non calculées à temps",
                PAIRS.size(), hidden, avgMs, s.maxNanos / 1e6,
                workers == null ? "sur le thread serveur" : workers.threads() + " thread(s) séparé(s)",
                s.evals * 20.0 / s.ticks, s.reused * 20.0 / s.ticks, s.rays * 20.0 / s.ticks,
                s.rays == 0 ? 0.0 : (double) s.steps / s.rays, s.firstLooks, s.hides, s.reveals, s.failOpens,
                s.overruns);
        s.ticks = 0;
        s.nanos = 0;
        s.maxNanos = 0;
        s.evals = 0;
        s.reused = 0;
        s.rays = 0;
        s.steps = 0;
        s.overruns = 0;
        s.failOpens = 0;
        s.firstLooks = 0;
        s.reveals = 0;
        s.hides = 0;
    }

    /** /spartan esp : coût et activité (fenêtre des 5 dernières secondes). */
    public static String describe() {
        if (!active) {
            if (SpartanConfig.ENABLED.get() && SpartanConfig.ESP_ENABLED.get() && !Occluders.prete()) {
                return "Anti-ESP en préparation (table des blocs qui cachent la vue en calcul) : personne n'est caché.";
            }
            return "Anti-ESP inactif (antiEsp.enabled=false).";
        }
        return "Anti-ESP actif : " + STATS.last;
    }

    /** /spartan esp <joueur> : ce que ce joueur reçoit des autres. */
    public static List<String> describeObserver(ServerPlayer observer) {
        List<String> hidden = new ArrayList<>();
        List<String> shown = new ArrayList<>();
        for (Pair pr : PAIRS.values()) {
            if (pr.observer != observer.getId()) {
                continue;
            }
            Snap t = SNAPS.get(pr.target);
            String name = t == null ? "#" + pr.target : t.p.getName().getString();
            Boolean sent = t == null ? null : TrackerAccess.isSent(observer, t.p);
            String check = sent == null || sent == pr.visible ? "" : sent ? " [ENVOYÉ quand même]" : " [non envoyé]";
            String entry = String.format("%s (%.0f m)%s", name, pr.dist, check);
            (pr.visible ? shown : hidden).add(entry);
        }
        List<String> out = new ArrayList<>();
        out.add(observer.getName().getString() + " — caché(s) : " + (hidden.isEmpty() ? "aucun" : String.join(", ", hidden)));
        out.add("envoyé(s) : " + (shown.isEmpty() ? "aucun" : String.join(", ", shown)));
        out.add(SuiviMurs.decrire(observer.getUUID()));
        return out;
    }
}
