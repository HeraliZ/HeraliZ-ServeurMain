package fr.heraliz.banc;

import com.google.gson.Gson;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import fr.heralisz.utils.zombies.CheminsZombies;
import fr.heralisz.utils.zombies.ZombieSurvie;
import fr.heralisz.utils.zombies.ZombiesConfig;
import fr.heralisz.utils.zombies.ZombiesSurvie;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.fml.loading.FMLPaths;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Combien de zombies un joueur rencontre-t-il vraiment ? (26/12, demande du propriétaire : « il y en avait trop peu qui
 * spawnaient ».) {@code /bots zombies marcher [observateur]} : des bots marchent en même temps sur la vraie île (route, forêt,
 * ville ; seuls et à cinq), à l'allure d'un joueur, pendant dix minutes ; le peuplement du serveur fait ce qu'il fait d'habitude
 * (réglage {@code [peuplement] bots = true} sur ce serveur d'essai). Pour chaque groupe : zombies différents vus (là où le jeu d'un
 * joueur les montre, 38 blocs avec nos réglages, sans rien devant), rencontrés (24 blocs), qui l'ont pris pour cible, arrivés au
 * contact ; plus long moment sans en voir un. Un zombie resté deux secondes à moins de dix blocs, en vue, est abattu, comme le
 * ferait un joueur. Trajets : {@code config/heraliz_banc/marche_zombies.json}. Jamais sur le vrai serveur.
 * <p>Chaque apparition est aussi relevée (un zombie né depuis moins d'une demi-seconde) : à quelle distance du joueur le plus proche, et
 * si ce joueur pouvait la voir, c'est-à-dire à portée d'affichage, sans rien devant, dans son champ de vue. Un groupe peut rester sur
 * place ({@code vitesse} 0) : il tourne la tête d'un quart de tour toutes les cinq secondes.
 * <p>
 * Ce qu'ils coûtent : {@code /bots zombies cout [observateur]}, {@code config/heraliz_banc/cout_zombies.json} : les mêmes bots
 * avancent lentement, et à chaque palier le nombre voulu de zombies, tous éveillés et une cible en vue, est posé autour d'eux ; durée
 * de chaque tick (moyenne, 95 %, pire), calculs de chemin et temps qu'ils prennent. Un palier peut aussi taper une commande de
 * console (soldats de la plateforme) et allumer ou éteindre les corrections ({@link EssaiZombies#corriger}) : avant et après se
 * comparent dans la même partie.
 */
final class MarcheZombies {
    private MarcheZombies() {
    }

    private static final Gson GSON = new Gson();
    private static final double MARCHE = 0.2158, ECART = 3.0;
    private static final int RELEVE = 10;

    private static final class Groupe {
        String nom = "";
        int joueurs = 1;
        double[][] points = {};
        /** Part du temps à l'arrêt (fouille), par tranches de vingt secondes. */
        boolean pauses;
        /** Hauteur de départ (étage, pont) ; sinon le dessus de la carte. */
        Double y;
        /** Blocs par tick ; sinon l'allure du fichier. */
        Double vitesse;
    }

    private static final class Palier {
        String nom = "";
        int zombies;
        /** Commandes de console avant et après la mesure ; attente entre la première et la mesure (secondes). */
        String commande = "", apres = "";
        int attente = 4, secondes = 20;
        Boolean precis;
        /** Profil du serveur (diag/profil-….txt) pendant la mesure. */
        boolean profil;
        /** Après la commande : ce groupe va là ({@code vers}, à la hauteur {@code y}) ; l'événement refuse de partir si un joueur y est déjà. */
        String groupe = "";
        double[][] vers;
        double y;
    }

    private static final class Fichier {
        int minutes = 10;
        double vitesse = MARCHE;
        List<Groupe> groupes = new ArrayList<>();
        /** Non vide : essai du coût. */
        List<Palier> paliers = new ArrayList<>();
    }

    private static final class Suivi {
        Groupe g;
        final List<Pilote> bots = new ArrayList<>();
        final List<double[]> hauteurs = new ArrayList<>();
        double avance;
        /** Par zombie : bits vu (1), rencontré (2), cible (4), contact (8) ; et temps passé tout près. */
        final Map<Integer, Integer> marques = new HashMap<>();
        final Map<Integer, Integer> pres = new HashMap<>();
        int vus, rencontres, cibles, contacts, tues, sansRien, pireSansRien, releves, autour;
        /** Apparitions autour du groupe, sous ses yeux, là où il les verrait en tournant la tête, et la plus proche de lui. */
        int nes, nesVus, nesTour;
        double nesPres = 999;
        /** Rôdeurs envoyés vers ce groupe, dont ceux partis de là où quelqu'un regardait, et arrivés près de lui. */
        int rodeurs, rodeursFace, rodeursArrives;
        final java.util.Set<Integer> connus = new java.util.HashSet<>();
        final List<Integer> parMinute = new ArrayList<>();
    }

    private static boolean actif, parti;
    /** Suite du nom des groupes ({@code /bots zombies rodeur}). */
    private static String suite = "";

    /** Allume ou éteint le rôdeur pour la marche suivante, et le dit dans le nom des groupes. */
    static void rodeur(boolean oui) {
        ZombiesConfig.RODEUR.set(oui);
        suite = oui ? "_rodeur" : "_sans";
        note("rôdeur : " + (oui ? "oui" : "non"));
    }

    private static void temoin(ServerPlayer p, String x) {
        for (Suivi s : SUIVIS) {
            for (Pilote b : s.bots) {
                if (b.joueur != p) continue;
                if (x.startsWith("départ")) s.rodeurs++;
                if (x.startsWith("départ de face")) s.rodeursFace++;
                if (x.startsWith("arrivé") || x.startsWith("a vu")) s.rodeursArrives++;
                note("rôdeur de " + s.g.nom + suite + " à " + t / 20 + " s : " + x);
                return;
            }
        }
        note("rôdeur d'un joueur hors des groupes (" + p.getGameProfile().getName() + ") à " + t / 20 + " s : " + x);
    }

    private static MinecraftServer srv;
    private static String observateur = "";
    private static int t, attente, fin;
    private static final List<Suivi> SUIVIS = new ArrayList<>();
    // coût
    private static List<Palier> paliers = List.of();
    private static double vitesse = MARCHE;
    private static int palier, tp;
    private static final List<ZombieSurvie> POSES = new ArrayList<>();
    private static long debutTick;
    private static final List<Long> TICKS = new ArrayList<>();
    private static long[] comptes;
    private static int eveilles;

    static void init() {
        MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, MarcheZombies::coup);
        MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, (TickEvent.ServerTickEvent e) -> {
            if (actif && e.phase == TickEvent.Phase.START) debutTick = System.nanoTime();
        });
        MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, (TickEvent.ServerTickEvent e) -> {
            if (actif && comptes != null && debutTick != 0 && e.phase == TickEvent.Phase.END) TICKS.add(System.nanoTime() - debutTick);
        });
    }

    static void oublier() {
        actif = false;
        fr.heralisz.utils.zombies.RodeurZombies.temoin = null;
        SUIVIS.clear();
        POSES.clear();
        comptes = null;
    }

    private static void coup(LivingHurtEvent e) {
        if (!actif || !(e.getEntity() instanceof ServerPlayer p) || !Bots.vraiBot(p)) return;
        e.setCanceled(true);
    }

    private static void note(String x) {
        HeralizBanc.LOG.info("[zombies] {}", x);
    }

    static boolean lancer(MinecraftServer s, String obs, String fichier) {
        if (actif || EssaiZombies.actif()) {
            note("RATÉ : un essai est déjà en cours");
            return false;
        }
        Fichier f;
        try {
            f = GSON.fromJson(Files.readString(FMLPaths.CONFIGDIR.get().resolve("heraliz_banc/" + fichier + ".json"), StandardCharsets.UTF_8), Fichier.class);
        } catch (Exception ex) {
            note("RATÉ : config/heraliz_banc/" + fichier + ".json illisible (" + ex + ")");
            return false;
        }
        EssaiZombies.liberer();
        srv = s;
        observateur = obs;
        SUIVIS.clear();
        int voulus = f.groupes.stream().mapToInt(g -> g.joueurs).sum();
        List<Pilote> l = Bots.figurants(s, voulus, false);
        if (l.size() < voulus) {
            note("RATÉ : " + l.size() + " bots sur " + voulus);
            return false;
        }
        int k = 0;
        for (Groupe g : f.groupes) {
            Suivi x = new Suivi();
            x.g = g;
            for (int i = 0; i < g.joueurs; i++) {
                x.bots.add(l.get(k++));
                x.hauteurs.add(new double[]{g.y == null ? Double.NaN : g.y});
            }
            SUIVIS.add(x);
        }
        paliers = f.paliers;
        vitesse = f.vitesse;
        palier = tp = 0;
        comptes = null;
        POSES.clear();
        fin = f.minutes * 1200;
        // le peuplement ignore d'habitude les bots de charge : pas pour cet essai
        if (paliers.isEmpty()) ZombiesConfig.PEUPLEMENT_BOTS.set(true);
        fr.heralisz.utils.zombies.RodeurZombies.temoin = MarcheZombies::temoin;
        t = attente = 0;
        parti = false;
        actif = true;
        niveau(0);
        return true;
    }

    private static void niveau(int n) {
        ServerPlayer o = srv.getPlayerList().getPlayerByName(observateur);
        if (o != null) o.setExperienceLevels(n);
    }

    static void tick() {
        if (!actif) return;
        try {
            ServerLevel lv = srv.overworld();
            if (!parti) {
                preparer(lv);
                return;
            }
            for (Suivi s : SUIVIS) {
                boolean arret = s.g.pauses && t / 400 % 2 == 1;
                if (!arret) s.avance += s.g.vitesse != null ? s.g.vitesse : vitesse;
                for (int i = 0; i < s.bots.size(); i++) placer(lv, s, i, false);
                if (paliers.isEmpty() && t % RELEVE == 0) relever(lv, s);
            }
            if (!paliers.isEmpty()) {
                cout(lv);
                return;
            }
            if (t % 1200 == 1199) for (Suivi s : SUIVIS) s.parMinute.add(s.rencontres);
            if (t == 1200) niveau(1);
            if (++t >= fin) finir();
        } catch (RuntimeException ex) {
            HeralizBanc.LOG.error("[zombies] RATÉ : erreur pendant la marche", ex);
            oublier();
            niveau(5);
        }
    }

    private static void preparer(ServerLevel lv) {
        boolean pret = ++attente > 40;
        for (Suivi s : SUIVIS) {
            for (int i = 0; i < s.bots.size(); i++) {
                Pilote p = s.bots.get(i);
                if (!Bots.figurantPret(p.id)) {
                    pret = false;
                    continue;
                }
                double[] a = s.g.points[0];
                ServerPlayer j = p.joueur;
                if (j.level() != lv || Math.abs(j.getX() - a[0]) > 24 || Math.abs(j.getZ() - a[1]) > 24) {
                    lv.getChunk(Mth.floor(a[0]) >> 4, Mth.floor(a[1]) >> 4);
                    j.teleportTo(lv, a[0], s.g.y != null ? s.g.y : lv.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Mth.floor(a[0]), Mth.floor(a[1])), a[1], 0, 0);
                    pret = false;
                }
                placer(lv, s, i, true);
                pret &= lv.isPositionEntityTicking(j.blockPosition());
            }
        }
        if (pret) {
            parti = true;
            t = 0;
            for (ZombieSurvie z : lv.getEntitiesOfClass(ZombieSurvie.class, new AABB(-2100, -64, -2100, 2100, 320, 2100))) z.discard();
            fr.heralisz.utils.zombies.Peuplement.placesNeuves();
            note("marche : " + SUIVIS.size() + " groupes en route pour " + fin / 1200 + " minutes");
        } else if (attente > 1800) {
            note("RATÉ : les marcheurs ne sont jamais prêts");
            actif = false;
            niveau(5);
        }
    }

    /** Sa place sur le trajet, trois blocs derrière le précédent, les pieds sur le vrai sol. */
    private static void placer(ServerLevel lv, Suivi s, int i, boolean debut) {
        ServerPlayer j = s.bots.get(i).joueur;
        if (j == null || !j.isAlive()) return;
        j.setHealth(j.getMaxHealth());
        j.getFoodData().setFoodLevel(20);
        j.setDeltaMovement(Vec3.ZERO);
        double[][] p = s.g.points;
        double a = Math.max(0, s.avance - i * ECART) / 4.0;             // un point tous les quatre blocs
        int k = Math.min((int) a, p.length - 2);
        double f = Math.min(1.0, a - k), x = Mth.lerp(f, p[k][0], p[k + 1][0]), z = Mth.lerp(f, p[k][1], p[k + 1][1]);
        double[] h = s.hauteurs.get(i);
        if (Double.isNaN(h[0])) h[0] = lv.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, Mth.floor(x), Mth.floor(z));
        h[0] = sol(lv, Mth.floor(x), Mth.floor(z), h[0]);
        if (s.g.vitesse != null && s.g.vitesse == 0) {
            j.absMoveTo(x, h[0], z, t / 100 % 4 * 90 + i * 72, 0);
            j.setOnGround(true);
            j.fallDistance = 0;
            return;
        }
        float lacet = debut || k >= p.length - 1 ? 0 : (float) Math.toDegrees(Math.atan2(-(p[k + 1][0] - p[k][0]), p[k + 1][1] - p[k][1]));
        j.absMoveTo(x, h[0], z, lacet, 0);
        j.setOnGround(true);
        j.fallDistance = 0;
    }

    /** Sol le plus proche de cette hauteur dans la colonne (deux blocs plus haut, six plus bas), sinon celui de la carte. */
    static double sol(ServerLevel lv, int x, int z, double avant) {
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        double best = Double.NaN;
        for (int y = Mth.floor(avant) + 2; y >= Mth.floor(avant) - 6; y--) {
            BlockState s = lv.getBlockState(m.set(x, y, z)), b = lv.getBlockState(m.set(x, y - 1, z));
            VoxelShape fs = s.getCollisionShape(lv, m.set(x, y, z)), fb = b.getCollisionShape(lv, m.set(x, y - 1, z));
            double hs = fs.isEmpty() ? 0 : fs.max(Direction.Axis.Y), hb = fb.isEmpty() ? 0 : fb.max(Direction.Axis.Y);
            if (hs >= 1 || hs <= 0 && hb < 1 && s.getFluidState().isEmpty()) continue;
            if (!lv.getBlockState(m.set(x, y + 1, z)).getCollisionShape(lv, m).isEmpty()) continue;
            double h = y + hs;
            if (Double.isNaN(best) || Math.abs(h - avant) < Math.abs(best - avant)) best = h;
        }
        return Double.isNaN(best) ? lv.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, x, z) : best;
    }

    private static void relever(ServerLevel lv, Suivi s) {
        boolean vu = false;
        // réglage affichage ; 0 : spigot.yml, monstres suivis à 48 blocs, fois entity-broadcast-range-percentage
        double affiche = ZombiesConfig.AFFICHAGE.get() > 0 ? ZombiesConfig.AFFICHAGE.get() : srv.getScaledTrackingDistance(48);
        Map<Integer, Boolean> comptes = new HashMap<>();
        for (Pilote p : s.bots) {
            ServerPlayer j = p.joueur;
            if (j == null || !j.isAlive()) continue;
            for (ZombieSurvie z : lv.getEntitiesOfClass(ZombieSurvie.class, j.getBoundingBox().inflate(48))) {
                double d = z.distanceTo(j);
                if (d > 48 || !z.isAlive()) continue;
                comptes.put(z.getId(), true);
                int m = s.marques.getOrDefault(z.getId(), 0), avant = m;
                boolean voit = d <= affiche && j.hasLineOfSight(z);
                if (voit) {
                    vu = true;
                    m |= 1;
                    if (d <= 24) m |= 2;
                }
                if (z.getTarget() == j) m |= 4;
                if (d <= 2.5) m |= 8;
                if (m != avant) {
                    int neuf = m & ~avant;
                    if ((neuf & 1) != 0) s.vus++;
                    if ((neuf & 2) != 0) s.rencontres++;
                    if ((neuf & 4) != 0) s.cibles++;
                    if ((neuf & 8) != 0) s.contacts++;
                    s.marques.put(z.getId(), m);
                }
                if (voit && d <= 10 && s.pres.merge(z.getId(), RELEVE, Integer::sum) >= 40) {
                    z.hurt(lv.damageSources().playerAttack(j), 1000f);
                    s.tues++;
                }
            }
        }
        naissances(lv, s, affiche);
        s.releves++;
        s.autour += comptes.size();
        if (vu) s.sansRien = 0;
        else {
            s.sansRien += RELEVE;
            s.pireSansRien = Math.max(s.pireSansRien, s.sansRien);
        }
    }

    private static void naissances(ServerLevel lv, Suivi s, double affiche) {
        ServerPlayer un = s.bots.get(0).joueur;
        if (un == null) return;
        for (ZombieSurvie z : lv.getEntitiesOfClass(ZombieSurvie.class, un.getBoundingBox().inflate(100))) {
            if (!s.connus.add(z.getId()) || z.tickCount > RELEVE) continue;
            double d = 999;
            boolean vu = false, tour = false;
            for (Pilote p : s.bots) {
                ServerPlayer j = p.joueur;
                if (j == null) continue;
                double e = Math.hypot(z.getX() - j.getX(), z.getZ() - j.getZ());
                d = Math.min(d, e);
                Vec3 vers = z.getEyePosition().subtract(j.getEyePosition()).normalize();
                boolean libre = e <= affiche && j.hasLineOfSight(z);
                tour |= libre;
                vu |= libre && j.getLookAngle().dot(vers) > 0.3;
            }
            s.nes++;
            if (vu) s.nesVus++;
            if (tour) s.nesTour++;
            s.nesPres = Math.min(s.nesPres, d);
        }
    }

    // ------------------------------------------------------------------ coût
    private static void console(String c) {
        for (String x : c.split(";")) if (!x.isBlank()) srv.getCommands().performPrefixedCommand(srv.createCommandSourceStack(), x.strip());
    }

    /** Un palier : poser, laisser réagir, mesurer, écrire, retirer. */
    private static void cout(ServerLevel lv) {
        if (palier >= paliers.size()) {
            note("BILAN : " + paliers.size() + " paliers mesurés");
            oublier();
            niveau(5);
            return;
        }
        Palier p = paliers.get(palier);
        int avant = p.attente * 20;
        if (tp == 0) {
            if (p.precis != null) EssaiZombies.corriger(p.precis);
            if (!p.commande.isBlank()) console(p.commande);
            for (int i = 0, essais = 0; i < p.zombies && essais < p.zombies * 12; essais++) if (poser(lv, essais)) i++;
        }
        if (tp == 40 && p.vers != null) {
            for (Suivi s : SUIVIS) {
                if (!s.g.nom.equals(p.groupe)) continue;
                s.g.points = p.vers;
                s.avance = 0;
                for (double[] h : s.hauteurs) h[0] = p.y;
            }
        }
        // tous une cible : celle qu'ils ont perdue leur est rendue (le pire cas, mille zombies qui poursuivent)
        if (tp % 20 == 10) {
            for (ZombieSurvie z : POSES) {
                if (!z.isAlive() || z.getTarget() != null) continue;
                net.minecraft.world.entity.player.Player j = lv.getNearestPlayer(z.getX(), z.getY(), z.getZ(), 60, e -> e instanceof ServerPlayer q && Bots.vraiBot(q));
                if (j != null) z.setTarget(j);
            }
        }
        if (tp == avant) {
            TICKS.clear();
            comptes = CheminsZombies.compteurs();
            eveilles = 0;
            if (p.profil) console("diag profil " + p.secondes);
        }
        if (tp > avant && tp % 20 == 0) for (ZombieSurvie z : POSES) if (z.isAlive() && z.getTarget() != null) eveilles++;
        if (++tp < avant + p.secondes * 20) return;
        long[] c = CheminsZombies.compteurs();
        List<Long> l = new ArrayList<>(TICKS);
        java.util.Collections.sort(l);
        double somme = l.stream().mapToLong(Long::longValue).sum() / 1.0E6;
        int n = Math.max(1, l.size());
        JsonObject o = new JsonObject();
        o.addProperty("palier", p.nom);
        o.addProperty("voulus", p.zombies);
        o.addProperty("eveilles_moyenne", eveilles / Math.max(1, p.secondes));
        o.addProperty("ms_moyenne", r2(somme / n));
        o.addProperty("ms_mediane", l.isEmpty() ? 0 : r2(l.get(n / 2) / 1.0E6));
        o.addProperty("ms_95", l.isEmpty() ? 0 : r2(l.get((int) (n * 0.95)) / 1.0E6));
        o.addProperty("ms_pire", l.isEmpty() ? 0 : r2(l.get(n - 1) / 1.0E6));
        o.addProperty("chemins_ms_par_tick", r2((c[8] - comptes[8]) / 1.0E6 / n));
        String[] noms = {"calcules", "partages", "refuses", "directs", "refuses_temps", "gardes"};
        for (int i = 0; i < noms.length; i++) o.addProperty(noms[i] + "_par_tick", r2((double) (c[i] - comptes[i]) / n));
        o.addProperty("pas_rejoints_par_tick", r2((double) (c[7] - comptes[7]) / n));
        o.addProperty("larges_par_tick", r2((double) (c[9] - comptes[9]) / n));
        note("COUT " + GSON.toJson(o));
        note("RÉUSSI : palier " + p.nom + " : " + o.get("ms_moyenne") + " ms par tick (95 % " + o.get("ms_95") + ", pire " + o.get("ms_pire") + "), dont chemins " + o.get("chemins_ms_par_tick") + " ; "
                + o.get("eveilles_moyenne") + " zombies éveillés, " + o.get("calcules_par_tick") + " calculs par tick, " + o.get("directs_par_tick") + " en ligne droite, " + o.get("partages_par_tick") + " partagés");
        comptes = null;
        for (ZombieSurvie z : POSES) z.discard();
        POSES.clear();
        if (!p.apres.isBlank()) console(p.apres);
        palier++;
        tp = 0;
    }

    private static double r2(double v) {
        return Math.round(v * 100) / 100.0;
    }

    /** Un zombie à 8 à 28 blocs d'un des bots, sur un sol à sa hauteur. */
    private static boolean poser(ServerLevel lv, int k) {
        List<Pilote> tous = new ArrayList<>();
        for (Suivi s : SUIVIS) tous.addAll(s.bots);
        ServerPlayer j = tous.get(k % tous.size()).joueur;
        if (j == null) return false;
        java.util.Random r = new java.util.Random(k * 7919L + 26);
        double a = r.nextDouble() * Math.PI * 2, d = 8 + r.nextDouble() * 20, x = j.getX() + Math.cos(a) * d, z = j.getZ() + Math.sin(a) * d;
        double y = sol(lv, Mth.floor(x), Mth.floor(z), j.getY());
        ZombieSurvie e = ZombiesSurvie.ZOMBIE.get().create(lv);
        if (e == null || Math.abs(y - j.getY()) > 7) return false;
        e.moveTo(Mth.floor(x) + 0.5, y, Mth.floor(z) + 0.5, r.nextFloat() * 360, 0);
        if (!lv.noCollision(e)) return false;
        e.finalizeSpawn(lv, lv.getCurrentDifficultyAt(e.blockPosition()), MobSpawnType.COMMAND, null, null);
        e.setPersistenceRequired();
        e.addTag(EssaiZombies.TAG);
        if (!lv.addFreshEntity(e)) return false;
        e.setTarget(j);
        POSES.add(e);
        return true;
    }

    private static void finir() {
        for (Suivi s : SUIVIS) {
            JsonObject o = new JsonObject();
            o.addProperty("groupe", s.g.nom + suite);
            o.addProperty("joueurs", s.g.joueurs);
            o.addProperty("minutes", fin / 1200);
            o.addProperty("blocs", Math.round(s.avance));
            o.addProperty("vus", s.vus);
            o.addProperty("rencontres", s.rencontres);
            o.addProperty("cibles", s.cibles);
            o.addProperty("contacts", s.contacts);
            o.addProperty("tues", s.tues);
            o.addProperty("autour_moyenne", Math.round(10.0 * s.autour / Math.max(1, s.releves)) / 10.0);
            o.addProperty("pire_moment_sans_voir_s", s.pireSansRien / 20);
            o.addProperty("apparitions", s.nes);
            o.addProperty("apparitions_vues", s.nesVus);
            o.addProperty("apparitions_vues_en_tournant", s.nesTour);
            o.addProperty("apparition_la_plus_proche", Math.round(s.nesPres * 10) / 10.0);
            ServerPlayer un = s.bots.get(0).joueur;
            boolean protege = un != null && fr.heralisz.utils.zombies.RodeurZombies.protege(un);
            o.addProperty("rodeur_interdit_ici", protege);
            o.addProperty("rodeurs", s.rodeurs);
            o.addProperty("rodeurs_de_face", s.rodeursFace);
            o.addProperty("rodeurs_venus", s.rodeursArrives);
            JsonArray a = new JsonArray();
            s.parMinute.forEach(a::add);
            o.add("rencontres_minute_par_minute", a);
            note("MARCHE " + GSON.toJson(o));
            note(String.format(Locale.ROOT, "RÉUSSI : marche %s (%d joueur%s, %d blocs en %d min) : %d zombies vus, %d rencontrés à 24 blocs, %d qui l'ont visé, %d au contact, %d abattus ; %.1f autour en moyenne ; "
                            + "plus long moment sans en voir : %d s ; %d apparitions, %d sous ses yeux, %d visibles en tournant la tête, la plus proche à %.1f blocs ; %d rôdeurs, %d venus%s", s.g.nom + suite, s.g.joueurs, s.g.joueurs > 1 ? "s" : "", Math.round(s.avance), fin / 1200, s.vus, s.rencontres, s.cibles, s.contacts, s.tues,
                    (double) s.autour / Math.max(1, s.releves), s.pireSansRien / 20, s.nes, s.nesVus, s.nesTour, s.nesPres, s.rodeurs, s.rodeursArrives, protege ? " ; aucun rôdeur permis ici" : ""));
        }
        note("BILAN : marche finie, " + SUIVIS.size() + " groupes");
        ZombiesConfig.PEUPLEMENT_BOTS.set(false);
        // les marcheurs s'en vont : une deuxième marche dans la même partie ne doit pas les trouver encore là
        for (Suivi s : SUIVIS) for (Pilote p : s.bots) Bots.partir(p.id);
        actif = false;
        fr.heralisz.utils.zombies.RodeurZombies.temoin = null;
        SUIVIS.clear();
        niveau(5);
    }
}
