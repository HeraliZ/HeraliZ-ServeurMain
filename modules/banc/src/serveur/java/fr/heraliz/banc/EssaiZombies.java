package fr.heraliz.banc;

import com.google.gson.Gson;
import com.google.gson.JsonArray;
import com.google.gson.JsonObject;
import fr.heralisz.utils.zombies.CheminsZombies;
import fr.heralisz.utils.zombies.IaZombies;
import fr.heralisz.utils.zombies.ZombieSurvie;
import fr.heralisz.utils.zombies.ZombiesConfig;
import fr.heralisz.utils.zombies.ZombiesSurvie;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.MobSpawnType;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.DoorBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.DoubleBlockHalf;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.level.pathfinder.Node;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.living.LivingHurtEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.fml.loading.FMLPaths;

import javax.annotation.Nullable;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Random;

/**
 * Comment se déplacent nos zombies sur la vraie carte (26/12, demande du propriétaire : « que le pathfinding ne fasse vraiment
 * pas bugger »). {@code /bots zombies jouer <lieu> [observateur]} : un bot est posé à un endroit précis de l'île, trente
 * zombies autour de lui à des places d'où l'on peut vraiment le rejoindre à pied ({@link ChampPas} le vérifie avec les vraies
 * formes des blocs). Le joueur reste immobile, puis court. Chaque zombie est suivi : pas qui lui restent, temps d'arrivée,
 * temps bloqué, tours en rond, demi-tours, chutes, corps pris dans un bloc, cible perdue ; et pour chaque blocage, où il est,
 * contre quoi, et ce que dit son chemin. Mêmes places à chaque essai : deux versions du mod se comparent.
 * <p>Lieux et durées : {@code config/heraliz_banc/essai_zombies.json}. Journal : « [zombies] LIEU {…} », « [zombies] DETAIL {…} » ;
 * trajets complets dans {@code diag/essai_zombies/<lieu>.json}. {@code /bots zombies bilan} : le tableau. L'observateur
 * (spectateur) est placé au-dessus, et son niveau d'expérience dit au jeu qui le filme où en est l'essai (1 : posés, 2 : au
 * milieu, 3 : fin immobile, 4 : pendant la course, 5 : fini).
 * <p>Jamais sur le vrai serveur : portes, trou et base sont faits pour de bon dans le monde (celui de l'essai est jeté).
 */
final class EssaiZombies {
    private EssaiZombies() {
    }

    static final String TAG = "heraliz_essai_zombie";
    private static final Gson GSON = new Gson();
    private static final int RAYON = 46, POSES = 5, FENETRE = 40;

    /** Un lieu du fichier. */
    private static final class Lieu {
        String nom = "";
        int[] ici = {0, 80, 0};
        /** Place de départ des zombies quand le joueur est hors d'atteinte. */
        int[] sol;
        /** "telles", "ouvertes" ou "fermees". */
        String portes = "telles";
        /** Trou creusé sous le joueur (profondeur), base posée autour de lui. */
        int trou;
        boolean base, eau;
        int[] distance = {12, 40};
        /** Caméra : x, y, z, lacet, tangage ; sinon au-dessus du joueur. */
        double[] vue;
        int zombies;
        /** Après l'immobilité, le joueur marche jusque-là et y reste (au lieu d'aller et venir), pendant {@code course} ticks : le suivent-ils ? */
        int[] fuite;
        int course;
    }

    private static final class Fichier {
        int zombies = 30, immobile = 600, course = 500;
        List<Lieu> lieux = new ArrayList<>();
    }

    /** Un zombie suivi. */
    private static final class Suivi {
        ZombieSurvie z;
        String variete;
        float depart;
        double vitesse;
        int arrive = -1, vuSeul = -1, approche = -1, pertes, demiTours, chutes, bloque, rond, dansBloc, sansCible, coups, episode, details;
        float mini;
        double hautPrecedent;
        /** Dernières poses : x, y, z, pas (une toutes les {@value #POSES} poses de temps). */
        final double[][] passe = new double[FENETRE / POSES + 1][];
        int poses;
        final List<int[]> traces = new ArrayList<>();
        /** Dernier chemin vu, et celui dont on regarde l'effet : quand il l'a reçu, ses pas ce jour-là, sorte ({@link #SORTES}). */
        Path chemin;
        int recuT = -1, sorte;
        float recuPas;
        // course
        int bloqueC, rondC, sansCibleC, cibleFin;
        double distanceC;
        int mesuresC, prochesC;
    }

    /** Corrections du 26/12 allumées ({@code /bots zombies corrections}) ; null : réglages du serveur tels quels, noms sans suffixe. */
    @Nullable
    private static Boolean corrections;
    /** Trou déjà creusé (hauteur du fond) ou base déjà posée (NaN) à ce lieu : le même lieu est joué avant et après. */
    private static final Map<String, Double> DECORS = new java.util.HashMap<>();

    /** Allume ou éteint d'un coup les corrections de déplacement livrées allumées, pour comparer avant et après dans la même partie. */
    static void corriger(boolean oui) {
        corrections = oui;
        ZombiesConfig.CHEMINS_PRECIS.set(oui);
        ZombiesConfig.TERRAIN_PRECIS.set(oui);
        ZombiesConfig.CHEMINS_LEGERS.set(oui);
        // eau_refuge : jamais touché ici (le propriétaire garde l'eau comme avant, 26/12)
        ZombiesConfig.CALCUL_MAX_MS.set(oui ? 4.0 : 0.0);
        ZombiesConfig.ATTENDRE.set(oui);
        ZombiesConfig.RECHERCHE_LARGE.set(oui ? 3.0 : 0.0);
        note("corrections " + (oui ? "allumées" : "éteintes"));
    }

    /** Suite du nom des résultats quand un réglage de plus est essayé ({@code /bots zombies nage}). */
    private static String suffixe = "";

    /** Zombies qui se cèdent le passage devant une porte (réglage {@code ceder_passage}), jugés à part. */
    static void ceder(boolean oui) {
        ZombiesConfig.CEDER.set(oui);
        suffixe = oui ? "_cede" : "";
        note("céder le passage : " + (oui ? "oui" : "non"));
    }

    /** Vitesse dans l'eau des prochains zombies posés (réglage {@code nage}). */
    static void nage(double v) {
        ZombiesConfig.NAGE.set(v);
        suffixe = v == 1 ? "" : "_nage" + Math.round(v * 10);
        note("nage " + v);
    }

    /**
     * Distance d'affichage des zombies essayée ({@code /bots zombies affichage}) : tous ceux de la carte, et les suivants ; le peuplement suit (il ne
     * les fait apparaître que plus loin). 0 : comme les autres monstres, 38 blocs.
     */
    static void affichage(MinecraftServer s, int blocs) {
        ZombiesConfig.AFFICHAGE.set(blocs);
        ZombiesConfig.VUE_PORTEE.set(blocs == 0 ? 44 : blocs + 6);
        ZombiesConfig.VUE_TOUR.set(blocs == 0 ? 40 : blocs + 2);
        ZombiesConfig.DEVANT_MIN.set(blocs == 0 ? 46 : blocs + 6);
        ZombiesConfig.APPARITION_MAX.set(Math.max(72, blocs + 14));
        int n = 0;
        for (Entity e : s.overworld().getAllEntities()) {
            if (e instanceof ZombieSurvie z) {
                fr.heralisz.utils.zombies.PorteeZombies.regler(z, blocs);
                n++;
            }
        }
        for (ServerPlayer p : s.overworld().players()) s.overworld().getChunkSource().move(p);   // ce que chacun voit est rejugé tout de suite
        note("affichage " + (blocs == 0 ? "38 (comme les autres monstres)" : String.valueOf(blocs)) + ", " + n + " zombies");
    }

    /** {@code n} zombies devant ce joueur, entre {@code pres} et {@code loin} blocs, à 50 degrés de chaque côté de son regard (mesure des images par seconde). */
    static int devant(ServerPlayer o, int n, int pres, int loin) {
        ServerLevel lv = o.serverLevel();
        Random r = new Random(26);
        int faits = 0;
        for (int k = 0; k < n * 20 && faits < n; k++) {
            double a = Math.toRadians(o.getYRot() + 90 + (r.nextDouble() - 0.5) * 100), d = pres + r.nextDouble() * (loin - pres);
            double x = Mth.floor(o.getX() + Math.cos(a) * d) + 0.5, z = Mth.floor(o.getZ() + Math.sin(a) * d) + 0.5;
            ZombieSurvie e = ZombiesSurvie.ZOMBIE.get().create(lv);
            if (e == null) break;
            e.moveTo(x, MarcheZombies.sol(lv, Mth.floor(x), Mth.floor(z), o.getY()), z, r.nextFloat() * 360, 0);
            if (Math.abs(e.getY() - o.getY()) > 9 || !lv.noCollision(e)) continue;
            e.finalizeSpawn(lv, lv.getCurrentDifficultyAt(e.blockPosition()), MobSpawnType.COMMAND, null, null);
            e.setPersistenceRequired();
            e.addTag(TAG);
            if (lv.addFreshEntity(e)) faits++;
        }
        note(faits + " zombies devant " + o.getGameProfile().getName() + ", de " + pres + " à " + loin + " blocs");
        return faits;
    }

    private static String nom() {
        return lieu.nom + suffixe + (corrections == null ? "" : corrections ? "_apres" : "_avant");
    }

    /** Un chemin calculé commence sous les pieds du zombie, un chemin copié sur un voisin commence ailleurs, une ligne droite n'a qu'un point. */
    private static final String[] SORTES = {"calcule", "copie", "droit"};
    /** Par sorte : reçus et jugés, puis ceux après lesquels le zombie s'est éloigné d'un pas ou plus en {@value #APRES} ticks ; copies qui commençaient derrière lui. */
    private static final int[] RECUS = new int[3], RECULS = new int[3];
    private static final int APRES = 30;
    private static int copiesDerriere;

    private enum Etat { RIEN, CHARGER, POSER, IMMOBILE, COURSE }

    private static Etat etat = Etat.RIEN;
    private static MinecraftServer srv;
    private static Lieu lieu;
    private static Fichier fichier;
    private static Pilote pilote;
    private static String observateur = "";
    private static int t, attente;
    private static ChampPas champ;
    private static final List<Suivi> SUIVIS = new ArrayList<>();
    private static final Map<Integer, Suivi> PAR_ID = new LinkedHashMap<>();
    private static Vec3 place = Vec3.ZERO;
    private static boolean atteignable;
    private static int[] trajet;
    private static double avance;
    private static long[] comptesAvant;
    private static final List<int[]> TRACE_JOUEUR = new ArrayList<>();
    private static final List<JsonObject> FAITS = new ArrayList<>();
    private static final JsonArray DETAILS = new JsonArray();

    static void init() {
        MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, EssaiZombies::coup);
    }

    static boolean actif() {
        return etat != Etat.RIEN;
    }

    /** Le bot des lieux s'en va : il comptait comme un joueur de plus, resté à son dernier lieu, pendant une marche (rôdeurs venus pour lui, 26/12). */
    static void liberer() {
        if (etat != Etat.RIEN || pilote == null) return;
        Bots.partir(pilote.id);
        pilote = null;
    }

    /**
     * Pose une armoire (claim) dans la base de l'essai, près de {@code c} ({@code /bots zombies armoire}) : les bases des bots n'en ont pas, et sans
     * elle ce n'est la base de personne pour le serveur.
     */
    static boolean armoire(MinecraftServer s, BlockPos c) {
        ServerLevel lv = s.overworld();
        for (BlockPos p : BlockPos.withinManhattan(c, 4, 2, 4)) {   // les plus proches d'abord
            if (p.getX() == c.getX() && p.getZ() == c.getZ() || !lv.getBlockState(p).isAir() || !lv.getBlockState(p.above()).isAir()
                    || lv.getBlockState(p.below()).isAir() || lv.canSeeSky(p)) continue;
            BlockPos ou = p.immutable();
            try {
                Block b = net.minecraftforge.registries.ForgeRegistries.BLOCKS.getValue(new net.minecraft.resources.ResourceLocation("crac", "claim_block"));
                lv.setBlock(ou, b.defaultBlockState(), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
                Class.forName("fr.heraliz.crac.claim.ClaimManager").getMethod("addClaim", ServerLevel.class, BlockPos.class, java.util.UUID.class, int.class)
                        .invoke(null, lv, ou, java.util.UUID.randomUUID(), 1);
                note("armoire posée en " + ou.toShortString());
                return true;
            } catch (ReflectiveOperationException | RuntimeException ex) {
                note("RATÉ : armoire pas posée (" + ex + ")");
                return false;
            }
        }
        note("RATÉ : pas de place pour une armoire près de " + c.toShortString());
        return false;
    }

    static void oublier() {
        etat = Etat.RIEN;
        pilote = null;
        champ = null;
        SUIVIS.clear();
        PAR_ID.clear();
    }

    /** Le joueur d'essai ne perd pas de vie (donc ni sang ni mise à terre) ; chaque coup qui aurait porté est compté. */
    private static void coup(LivingHurtEvent e) {
        if (etat == Etat.RIEN || pilote == null || e.getEntity() != pilote.joueur) return;
        e.setCanceled(true);
        Entity a = e.getSource().getEntity();
        Suivi s = a == null ? null : PAR_ID.get(a.getId());
        if (s != null) {
            s.coups++;
            if (s.arrive < 0 && etat == Etat.IMMOBILE) s.arrive = t;
        }
    }

    private static void note(String x) {
        HeralizBanc.LOG.info("[zombies] {}", x);
    }

    // ------------------------------------------------------------------ commandes
    static boolean jouer(MinecraftServer s, String nom, String obs) {
        if (actif()) {
            note("RATÉ : un lieu est déjà en cours");
            return false;
        }
        try {
            fichier = GSON.fromJson(Files.readString(FMLPaths.CONFIGDIR.get().resolve("heraliz_banc/essai_zombies.json"), StandardCharsets.UTF_8), Fichier.class);
        } catch (Exception ex) {
            note("RATÉ : config/heraliz_banc/essai_zombies.json illisible (" + ex + ")");
            return false;
        }
        lieu = fichier.lieux.stream().filter(l -> l.nom.equals(nom)).findFirst().orElse(null);
        if (lieu == null) {
            note("RATÉ : lieu inconnu : " + nom);
            return false;
        }
        srv = s;
        observateur = obs;
        if (pilote == null || !pilote.enLigne()) {
            List<Pilote> l = Bots.figurants(s, 1, false);
            if (l.isEmpty()) {
                note("RATÉ : bot pas créé");
                return false;
            }
            pilote = l.get(0);
        }
        etat = Etat.CHARGER;
        t = 0;
        attente = 0;
        niveau(0);
        return true;
    }

    private static void niveau(int n) {
        ServerPlayer o = srv.getPlayerList().getPlayerByName(observateur);
        if (o != null) o.setExperienceLevels(n);
    }

    // ------------------------------------------------------------------ déroulé
    static void tick(MinecraftServer s) {
        if (etat == Etat.RIEN || pilote == null) return;
        try {
            ServerPlayer j = pilote.joueur;
            if (j == null || !pilote.enLigne()) {
                rater("bot déconnecté");
                return;
            }
            if (etat == Etat.CHARGER) {
                if (!Bots.figurantPret(pilote.id)) {
                    if (++attente > 1200) rater("bot jamais prêt");
                    return;
                }
                charger(j);
                return;
            }
            tenir(j);
            switch (etat) {
                case POSER -> poser(j);
                case IMMOBILE -> {
                    relever(j);
                    if (t == 60) forcer(j);
                    if (t == 200) niveau(2);
                    if (++t >= fichier.immobile) finImmobile(j);
                }
                case COURSE -> {
                    relever(j);
                    if (t == course() / 2) niveau(4);
                    if (++t >= course()) finir();
                }
                default -> {
                }
            }
        } catch (RuntimeException ex) {
            HeralizBanc.LOG.error("[zombies] RATÉ : erreur du metteur en scène ({})", lieu == null ? "" : lieu.nom, ex);
            retirer();
            etat = Etat.RIEN;
            niveau(5);
        }
    }

    private static int course() {
        return lieu.course > 0 ? lieu.course : fichier.course;
    }

    private static void rater(String pourquoi) {
        note("RATÉ : " + lieu.nom + " : " + pourquoi);
        retirer();
        etat = Etat.RIEN;
        niveau(5);
    }

    /** Le joueur d'essai est tenu à sa place (les zombies le poussent) et ne meurt ni de faim ni de rien. */
    private static void tenir(ServerPlayer j) {
        j.setHealth(j.getMaxHealth());
        j.getFoodData().setFoodLevel(20);
        j.setAirSupply(j.getMaxAirSupply());
        j.setDeltaMovement(Vec3.ZERO);
        if (etat == Etat.COURSE && trajet != null && trajet.length > 1) courir(j);
        else j.absMoveTo(place.x, place.y, place.z, j.getYRot(), 0);
        j.setOnGround(true);
        j.fallDistance = 0;
    }

    /** Sprint d'un joueur (0,2806 bloc par tick) le long du trajet, aller puis retour. */
    private static void courir(ServerPlayer j) {
        double long_ = trajet.length - 1;
        avance += 0.2806;
        double a = lieu.fuite != null ? Math.min(avance, long_ - 1.0E-3) : avance % (2 * long_);
        if (a > long_) a = 2 * long_ - a;
        int i = Math.min((int) a, trajet.length - 2);
        double f = a - i;
        int u = trajet[i], v = trajet[i + 1];
        double x = Mth.lerp(f, champ.cx[u] + 0.5, champ.cx[v] + 0.5), z = Mth.lerp(f, champ.cz[u] + 0.5, champ.cz[v] + 0.5);
        double y = f < 0.5 ? champ.pieds[u] : champ.pieds[v];
        float lacet = (float) Math.toDegrees(Math.atan2(-(x - j.getX()), z - j.getZ()));
        j.absMoveTo(x, y, z, Double.isFinite(lacet) ? lacet : 0, 0);
        place = new Vec3(x, y, z);
    }

    private static void charger(ServerPlayer j) {
        ServerLevel lv = srv.overworld();
        double x = lieu.ici[0] + 0.5, y = lieu.ici[1], z = lieu.ici[2] + 0.5;
        if (attente++ == 0) {
            j.teleportTo(lv, x, y, z, 0, 0);
            place = new Vec3(x, y, z);
            ServerPlayer o = srv.getPlayerList().getPlayerByName(observateur);
            if (o != null) {
                double[] v = lieu.vue != null ? lieu.vue : new double[]{x, y + 30, z + 9, 180, 72};
                o.teleportTo(lv, v[0], v[1], v[2], (float) v[3], (float) v[4]);
            }
            return;
        }
        place = new Vec3(x, y, z);
        tenir(j);
        boolean pret = attente > 40;
        for (int dx = -3; dx <= 3 && pret; dx++) {
            for (int dz = -3; dz <= 3 && pret; dz++) {
                int cx = (lieu.ici[0] >> 4) + dx, cz = (lieu.ici[2] >> 4) + dz;
                pret = lv.getChunkSource().getChunkNow(cx, cz) != null && (Math.max(Math.abs(dx), Math.abs(dz)) > 2 || lv.isPositionEntityTicking(new BlockPos(cx << 4, 80, cz << 4)));
            }
        }
        if (pret) {
            for (Entity e : lv.getEntitiesOfClass(ZombieSurvie.class, new AABB(BlockPos.containing(place)).inflate(80))) e.discard();
            decor(lv, j);
            etat = Etat.POSER;
            attente = 0;
        } else if (attente > 1200) rater("tronçons jamais chargés");
    }

    /** Portes, trou, base : le lieu tel que l'essai le veut. */
    private static void decor(ServerLevel lv, ServerPlayer j) {
        BlockPos c = BlockPos.containing(place);
        if (!lieu.portes.equals("telles")) {
            boolean ouvrir = lieu.portes.equals("ouvertes");
            int n = 0;
            for (BlockPos p : BlockPos.betweenClosed(c.offset(-26, -9, -26), c.offset(26, 12, 26))) {
                BlockState s = lv.getBlockState(p);
                if (!(s.getBlock() instanceof DoorBlock) || s.getValue(DoorBlock.HALF) != DoubleBlockHalf.LOWER || s.getValue(DoorBlock.OPEN) == ouvrir) continue;
                BlockPos bas = p.immutable(), haut = bas.above();
                lv.setBlock(bas, s.setValue(DoorBlock.OPEN, ouvrir), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
                BlockState h = lv.getBlockState(haut);
                if (h.getBlock() instanceof DoorBlock) lv.setBlock(haut, h.setValue(DoorBlock.OPEN, ouvrir), Block.UPDATE_CLIENTS | Block.UPDATE_KNOWN_SHAPE);
                n++;
            }
            note(lieu.nom + " : " + n + " porte(s) " + lieu.portes);
        }
        if (lieu.trou > 0 && DECORS.containsKey(lieu.nom)) {
            place = new Vec3(place.x, DECORS.get(lieu.nom), place.z);
        } else if (lieu.trou > 0) {
            int sol = lv.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, c.getX(), c.getZ());
            for (int dx = -1; dx <= 1; dx++) {
                for (int dz = -1; dz <= 1; dz++) {
                    for (int y = sol - lieu.trou; y < sol + 2; y++) lv.setBlock(new BlockPos(c.getX() + dx, y, c.getZ() + dz), Blocks.AIR.defaultBlockState(), 2);
                    lv.setBlock(new BlockPos(c.getX() + dx, sol - lieu.trou - 1, c.getZ() + dz), Blocks.STONE.defaultBlockState(), 2);
                }
            }
            place = new Vec3(place.x, sol - lieu.trou, place.z);
            DECORS.put(lieu.nom, place.y);
        }
        if (lieu.base && DECORS.putIfAbsent(lieu.nom, Double.NaN) == null) {
            // la base est posée huit blocs devant le regard du bot (Bots.construire) : il recule d'autant
            j.absMoveTo(place.x, place.y, place.z - 8, 0, 0);
            boolean ok = false;
            for (long g = 2; g < 34 && !ok; g += 4) ok = Bots.construire(j, g);
            note(lieu.nom + " : base " + (ok ? "posée" : "REFUSÉE"));
        }
    }

    private static void poser(ServerPlayer j) {
        if (attente++ < 10) return;
        ServerLevel lv = srv.overworld();
        long t0 = System.nanoTime();
        int by = Mth.floor(place.y);
        champ = new ChampPas(lv, Mth.floor(place.x), Mth.floor(place.z), RAYON, by - 18, by + 18);
        int but = champ.proche(place.x, place.y, place.z, lieu.base ? 3.5 : 4);
        if (lieu.base) {
            // dans la base : la case la plus haute sous son toit
            for (int i = 0; i < champ.n; i++) {
                double dx = champ.cx[i] + 0.5 - place.x, dz = champ.cz[i] + 0.5 - place.z;
                if (dx * dx + dz * dz < 4 && !lv.canSeeSky(new BlockPos(champ.cx[i], champ.cy[i], champ.cz[i])) && (but < 0 || champ.pieds[i] > champ.pieds[but])) but = i;
            }
        }
        if (but < 0) {
            rater("aucune place où tenir debout près de " + place);
            return;
        }
        place = new Vec3(champ.cx[but] + 0.5, champ.pieds[but], champ.cz[but] + 0.5);
        champ.viser(but);
        int accessibles = 0;
        for (int i = 0; i < champ.n; i++) if (champ.pas[i] >= lieu.distance[0] && champ.pas[i] <= lieu.distance[1]) accessibles++;
        atteignable = accessibles >= 60 && lieu.sol == null;
        float[] choix = champ.pas;
        if (!atteignable) {
            int s = lieu.sol == null ? champ.proche(place.x, place.y - 4, place.z, 14) : champ.proche(lieu.sol[0] + 0.5, lieu.sol[1], lieu.sol[2] + 0.5, 6);
            choix = champ.distances(s, false);
        }
        List<Integer> l = new ArrayList<>();
        for (int i = 0; i < champ.n; i++) {
            double dx = champ.cx[i] + 0.5 - place.x, dy = champ.pieds[i] - place.y, dz = champ.cz[i] + 0.5 - place.z, d = Math.sqrt(dx * dx + dy * dy + dz * dz);
            if (choix[i] == ChampPas.LOIN || champ.eau[i] && !lieu.eau || d < 7 || d > 31) continue;
            if (atteignable && (choix[i] < lieu.distance[0] || choix[i] > lieu.distance[1])) continue;
            l.add(i);
        }
        Collections.shuffle(l, new Random(26));
        int voulus = lieu.zombies > 0 ? lieu.zombies : fichier.zombies;
        SUIVIS.clear();
        PAR_ID.clear();
        TRACE_JOUEUR.clear();
        for (int i : l) {
            if (SUIVIS.size() >= voulus) break;
            boolean serre = false;
            for (Suivi s : SUIVIS) serre |= s.z.distanceToSqr(champ.cx[i] + 0.5, champ.pieds[i], champ.cz[i] + 0.5) < 4;
            if (serre) continue;
            Suivi s = creer(lv, i, SUIVIS.size());
            if (s == null) continue;
            s.depart = s.mini = atteignable ? champ.pas[i] : 0;
            SUIVIS.add(s);
            PAR_ID.put(s.z.getId(), s);
        }
        if (SUIVIS.isEmpty()) {
            rater("aucun zombie posé (" + l.size() + " places)");
            return;
        }
        comptesAvant = CheminsZombies.compteurs();
        java.util.Arrays.fill(RECUS, 0);
        java.util.Arrays.fill(RECULS, 0);
        copiesDerriere = 0;
        note(String.format(Locale.ROOT, "%s : joueur en %.1f %.2f %.1f, %s, %d places sur %d cases, %d zombies posés, juge prêt en %d ms", lieu.nom, place.x, place.y, place.z,
                atteignable ? "atteignable" : "HORS D'ATTEINTE", l.size(), champ.n, SUIVIS.size(), (System.nanoTime() - t0) / 1_000_000));
        etat = Etat.IMMOBILE;
        t = 0;
        attente = 0;
        niveau(1);
    }

    /** Mêmes parts et mêmes vitesses que sur le serveur, mais toujours dans le même ordre : 1 coureur sur 5, 1 costaud sur 12. */
    @Nullable
    private static Suivi creer(ServerLevel lv, int i, int rang) {
        ZombieSurvie z = ZombiesSurvie.ZOMBIE.get().create(lv);
        if (z == null) return null;
        Suivi s = new Suivi();
        s.z = z;
        s.variete = rang % 5 == 2 ? "coureur" : rang % 12 == 5 ? "costaud" : "marcheur";
        z.getPersistentData().putString(IaZombies.VARIETE, s.variete);
        s.vitesse = switch (s.variete) {
            case "coureur" -> ZombiesConfig.VITESSE_COUREUR.get();
            case "costaud" -> ZombiesConfig.VITESSE_COSTAUD.get();
            default -> ZombiesConfig.VITESSE_MARCHEUR.get();
        };
        z.moveTo(champ.cx[i] + 0.5, champ.pieds[i], champ.cz[i] + 0.5, (rang * 47) % 360, 0);
        z.finalizeSpawn(lv, lv.getCurrentDifficultyAt(z.blockPosition()), MobSpawnType.COMMAND, null, null);
        z.getAttribute(Attributes.MOVEMENT_SPEED).setBaseValue(s.vitesse);
        z.setPersistenceRequired();
        z.addTag(TAG);
        s.hautPrecedent = z.getY();
        return lv.addFreshEntity(z) ? s : null;
    }

    /** Au bout de 3 s, ceux qui n'ont pas vu le joueur tout seuls le visent quand même : on juge le chemin, pas les yeux. */
    private static void forcer(ServerPlayer j) {
        for (Suivi s : SUIVIS) if (s.z.isAlive() && s.z.getTarget() == null) s.z.setTarget(j);
    }

    // ------------------------------------------------------------------ mesure
    private static void relever(ServerPlayer j) {
        boolean course = etat == Etat.COURSE;
        if (course && t % 20 == 0 && atteignable) {
            int c = champ.de(place.x, place.y, place.z);
            if (c >= 0) champ.viser(c);
        }
        for (Suivi s : SUIVIS) {
            ZombieSurvie z = s.z;
            if (!z.isAlive()) continue;
            boolean cible = z.getTarget() != null;
            if (!course) {
                if (cible && t < 60 && s.vuSeul < 0) s.vuSeul = t;
                if (!cible && t > 60) {
                    s.sansCible++;
                    if (t % 20 == 0) {   // cible oubliée (3 s sans la voir) : comptée, puis rendue
                        s.pertes++;
                        z.setTarget(j);
                    }
                }
            } else if (!cible) s.sansCibleC++;
            if (!course && atteignable && s.arrive < 0) recu(s, z);
            if (t % POSES != 0) continue;
            int c = champ.de(z.getX(), z.getY(), z.getZ());
            float pas = c < 0 ? ChampPas.LOIN : champ.pas[c];
            s.traces.add(new int[]{(int) Math.round(z.getX() * 20), (int) Math.round(z.getY() * 20), (int) Math.round(z.getZ() * 20), cible ? 1 : 0});
            if (s.hautPrecedent - z.getY() > 1.6) s.chutes++;
            s.hautPrecedent = z.getY();
            if (s.arrive >= 0 && !course) continue;
            double d = z.distanceTo(j);
            boolean pres = atteignable ? pas <= 3.2f : d < 1.9 && Math.abs(z.getY() - place.y) < 1.6;
            if (!course && d <= 3.2 && s.approche < 0) s.approche = t;
            if (!pres && atteignable && !course && d < 6) {
                // il attend son tour : collé à un zombie déjà arrivé
                for (Suivi o : SUIVIS) {
                    if (o != s && o.arrive >= 0 && o.z.distanceToSqr(z) < 1.3 && pas < 6.5f) {
                        pres = true;
                        break;
                    }
                }
            }
            if (!lvLibre(z)) s.dansBloc += POSES;
            if (course) {
                s.distanceC += d;
                s.mesuresC++;
                if (d < 4) s.prochesC++;
            } else if (pres && atteignable) {
                s.arrive = t;
                continue;
            }
            fenetre(s, z, cible, pas, pres, course);
        }
        if (t % POSES == 0) TRACE_JOUEUR.add(new int[]{(int) Math.round(place.x * 20), (int) Math.round(place.y * 20), (int) Math.round(place.z * 20)});
    }

    /** Un chemin neuf vient d'arriver : de quelle sorte, et le zombie s'éloigne-t-il du joueur juste après ? (joueur immobile) */
    private static void recu(Suivi s, ZombieSurvie z) {
        if (s.recuT >= 0 && t - s.recuT >= APRES) {
            int c = champ.de(z.getX(), z.getY(), z.getZ());
            if (c >= 0 && champ.pas[c] != ChampPas.LOIN) {
                RECUS[s.sorte]++;
                if (champ.pas[c] > s.recuPas + 1.0f) RECULS[s.sorte]++;
            }
            s.recuT = -1;
        }
        Path p = z.getNavigation().getPath();
        if (p == s.chemin) return;
        s.chemin = p;
        if (p == null || p.getNodeCount() == 0 || s.recuT >= 0) return;
        Node q = p.getNode(0);
        double dx = q.x + 0.5 - z.getX(), dz = q.z + 0.5 - z.getZ();
        int c = champ.de(z.getX(), z.getY(), z.getZ());
        if (c < 0 || champ.pas[c] == ChampPas.LOIN) return;
        s.sorte = p.getNodeCount() == 1 ? 2 : dx * dx + dz * dz > 1.7 * 1.7 ? 1 : 0;
        s.recuT = t;
        s.recuPas = champ.pas[c];
        if (s.sorte == 1) {
            int k = champ.de(q.x + 0.5, q.y, q.z + 0.5);
            if (k < 0 || champ.pas[k] > champ.pas[c] + 1.0f) copiesDerriere++;
        }
    }

    private static boolean lvLibre(ZombieSurvie z) {
        return !z.level().getBlockCollisions(z, z.getBoundingBox().deflate(0.06)).iterator().hasNext();
    }

    /** Les deux dernières secondes : il a une cible et n'avance pas, ou il marche sans se rapprocher. */
    private static void fenetre(Suivi s, ZombieSurvie z, boolean cible, float pas, boolean pres, boolean course) {
        int k = s.passe.length;
        s.passe[s.poses++ % k] = new double[]{z.getX(), z.getY(), z.getZ(), pas};
        if (pas != ChampPas.LOIN && atteignable && !course) {
            if (pas > s.mini + 2.5f) {
                s.demiTours++;
                s.mini = pas;
                if (s.details < 4) detail(s, z, "demi-tour", pas);
            } else s.mini = Math.min(s.mini, pas);
        }
        if (s.poses < k) return;
        double[] vieux = s.passe[s.poses % k];
        double chemin = 0;
        for (int i = 1; i < k; i++) {
            double[] a = s.passe[(s.poses + i - 1) % k], b = s.passe[(s.poses + i) % k];
            chemin += Math.hypot(b[0] - a[0], b[2] - a[2]);
        }
        double net = Math.hypot(z.getX() - vieux[0], z.getZ() - vieux[2]);
        boolean avance_ = atteignable ? pas != ChampPas.LOIN && vieux[3] - pas > 0.7 : net > 1.0;
        if (!cible || pres || avance_ || course && net > 2.0) {
            s.episode = 0;
            return;
        }
        boolean tourne = chemin > 2.0;
        if (course) {
            if (tourne) s.rondC += POSES;
            else s.bloqueC += POSES;
        } else if (tourne) s.rond += POSES;
        else s.bloque += POSES;
        s.episode += POSES;
        if (s.episode == 40 && s.details < 4) detail(s, z, tourne ? "tourne en rond" : "bloqué", pas);
    }

    /** Tout ce qui dit pourquoi un zombie n'avance pas. */
    private static void detail(Suivi s, ZombieSurvie z, String quoi, float pas) {
        s.details++;
        JsonObject o = new JsonObject();
        o.addProperty("lieu", nom());
        o.addProperty("quoi", quoi);
        o.addProperty("phase", etat == Etat.COURSE ? "course" : "immobile");
        o.addProperty("t", t);
        o.addProperty("z", SUIVIS.indexOf(s));
        o.addProperty("variete", s.variete);
        o.addProperty("ou", String.format(Locale.ROOT, "%.2f %.2f %.2f", z.getX(), z.getY(), z.getZ()));
        o.addProperty("pas", pas == ChampPas.LOIN ? -1 : Math.round(pas * 10) / 10.0);
        o.addProperty("joueur", String.format(Locale.ROOT, "%.2f %.2f %.2f", place.x, place.y, place.z));
        o.addProperty("vue", pilote.joueur != null && z.hasLineOfSight(pilote.joueur));
        o.addProperty("sol", z.onGround());
        o.addProperty("mur", z.horizontalCollision);
        o.addProperty("dedans", !lvLibre(z));
        StringBuilder b = new StringBuilder();
        z.goalSelector.getRunningGoals().forEach(g -> b.append(b.isEmpty() ? "" : ",").append(g.getGoal().getClass().getSimpleName()));
        o.addProperty("taches", b.toString());
        Path p = z.getNavigation().getPath();
        if (p == null) o.addProperty("chemin", "aucun");
        else {
            StringBuilder c = new StringBuilder(p.isDone() ? "fini " : "").append(p.canReach() ? "" : "incomplet ").append(p.getNextNodeIndex()).append('/').append(p.getNodeCount());
            for (int i = Math.max(0, p.getNextNodeIndex() - 1); i < Math.min(p.getNodeCount(), p.getNextNodeIndex() + 4); i++) {
                Node q = p.getNode(i);
                c.append(' ').append(q.x).append(',').append(q.y).append(',').append(q.z).append(':').append(q.type);
            }
            o.addProperty("chemin", c.toString());
            o.addProperty("but", p.getTarget().toShortString());
        }
        // blocs qui touchent son corps un peu gonflé
        StringBuilder m = new StringBuilder();
        AABB bb = z.getBoundingBox().inflate(0.35, 0, 0.35);
        for (BlockPos q : BlockPos.betweenClosed(BlockPos.containing(bb.minX, bb.minY - 0.3, bb.minZ), BlockPos.containing(bb.maxX, bb.maxY, bb.maxZ))) {
            BlockState e = z.level().getBlockState(q);
            if (e.getCollisionShape(z.level(), q).isEmpty()) continue;
            if (q.getY() < Mth.floor(z.getY() + 0.01) && m.length() > 260) continue;
            if (m.length() > 520) break;
            double h = e.getCollisionShape(z.level(), q).max(Direction.Axis.Y);
            m.append(m.isEmpty() ? "" : " | ").append(q.getX() - z.getBlockX()).append(',').append(q.getY() - z.getBlockY()).append(',').append(q.getZ() - z.getBlockZ()).append(' ')
                    .append(BuiltInRegistries.BLOCK.getKey(e.getBlock()).getPath()).append(String.format(Locale.ROOT, "(%.2f)", h));
        }
        o.addProperty("blocs", m.toString());
        int voisins = 0;
        for (Suivi v : SUIVIS) if (v != s && v.z.isAlive() && v.z.distanceToSqr(z) < 1.2) voisins++;
        o.addProperty("voisins", voisins);
        DETAILS.add(o);
        note("DETAIL " + GSON.toJson(o));
    }

    // ------------------------------------------------------------------ fin des phases
    private static void finImmobile(ServerPlayer j) {
        niveau(3);
        trajet = null;
        avance = 0;
        int but = champ.de(place.x, place.y, place.z);
        if (but >= 0 && lieu.fuite != null) {
            int la = champ.proche(lieu.fuite[0] + 0.5, lieu.fuite[1], lieu.fuite[2] + 0.5, 6);
            float[] d = champ.distances(la, true);
            if (la >= 0 && d[but] != ChampPas.LOIN) trajet = champ.trajet(but, d);
            else note(lieu.nom + " : pas de trajet de fuite");
        } else if (but >= 0 && course() > 0) {
            // le trajet le plus long (40 pas au plus) que l'on peut faire dans les deux sens
            float[] d = champ.distances(but, true);
            int loin = -1;
            for (int i = 0; i < champ.n; i++) if (d[i] <= 40 && !champ.eau[i] && (loin < 0 || d[i] > d[loin])) loin = i;
            if (loin >= 0 && d[loin] >= 8) {
                int[] r = champ.trajet(loin, d);
                trajet = new int[r.length];
                for (int i = 0; i < r.length; i++) trajet[i] = r[r.length - 1 - i];
            }
        }
        for (Suivi s : SUIVIS) {
            s.poses = 0;
            s.episode = 0;
            s.details = Math.max(0, s.details - 1);
        }
        t = 0;
        etat = Etat.COURSE;
        if (trajet == null) {
            note(lieu.nom + " : pas de trajet de course (place trop petite)");
            finir();
        }
    }

    private static double r1(double v) {
        return Math.round(v * 10) / 10.0;
    }

    private static void finir() {
        JsonObject o = new JsonObject();
        o.addProperty("lieu", nom());
        o.addProperty("atteignable", atteignable);
        int n = SUIVIS.size(), arrives = 0, approches = 0, seuls = 0, bloque = 0, rond = 0, coinces = 0, demi = 0, chutes = 0, pertes = 0, jamais = 0, coups = 0, bC = 0, rC = 0, garde = 0, proches = 0, mesures = 0;
        double retard = 0, temps = 0;
        List<Integer> durees = new ArrayList<>();
        JsonArray z = new JsonArray();
        for (Suivi s : SUIVIS) {
            boolean la = s.arrive >= 0;
            if (la) {
                arrives++;
                durees.add(s.arrive);
                // temps d'un zombie qui irait droit au but, à sa vitesse mesurée en terrain plat (vitesse × 0,43 bloc par tick)
                temps += s.arrive;
                retard += s.arrive / Math.max(1.0, s.depart / (s.vitesse * 0.43));
            } else jamais++;
            if (s.vuSeul >= 0) seuls++;
            if (la || s.approche >= 0) approches++;
            bloque += s.bloque;
            rond += s.rond;
            if (s.dansBloc > 20) coinces++;
            demi += s.demiTours;
            chutes += s.chutes;
            pertes += s.pertes;
            coups += s.coups;
            bC += s.bloqueC;
            rC += s.rondC;
            if (s.z.isAlive() && s.z.getTarget() != null) garde++;
            proches += s.prochesC;
            mesures += s.mesuresC;
            JsonObject q = new JsonObject();
            q.addProperty("variete", s.variete);
            q.addProperty("pas", r1(s.depart));
            q.addProperty("arrive", s.arrive);
            q.addProperty("bloque", s.bloque);
            q.addProperty("rond", s.rond);
            q.addProperty("demi", s.demiTours);
            q.addProperty("pertes", s.pertes);
            q.addProperty("dedans", s.dansBloc);
            q.addProperty("bloqueC", s.bloqueC);
            q.addProperty("rondC", s.rondC);
            JsonArray tr = new JsonArray();
            for (int[] a : s.traces) for (int v : a) tr.add(v);
            q.add("trace", tr);
            z.add(q);
        }
        Collections.sort(durees);
        o.addProperty("zombies", n);
        o.addProperty("vus_seuls", seuls);
        o.addProperty("arrives", arrives);
        o.addProperty("a_trois_blocs", approches);
        o.addProperty("jamais", jamais);
        o.addProperty("temps_median_s", durees.isEmpty() ? -1 : r1(durees.get(durees.size() / 2) / 20.0));
        o.addProperty("temps_90_s", durees.isEmpty() ? -1 : r1(durees.get(Math.min(durees.size() - 1, (int) (durees.size() * 0.9))) / 20.0));
        o.addProperty("lenteur", arrives == 0 ? -1 : r1(retard / arrives));
        o.addProperty("bloque_s", r1(bloque / 20.0 / n));
        o.addProperty("rond_s", r1(rond / 20.0 / n));
        o.addProperty("demi_tours", demi);
        o.addProperty("chutes", chutes);
        o.addProperty("coinces", coinces);
        o.addProperty("pertes", pertes);
        o.addProperty("coups", coups);
        o.addProperty("course_bloque_s", r1(bC / 20.0 / n));
        o.addProperty("course_rond_s", r1(rC / 20.0 / n));
        o.addProperty("course_garde", garde);
        o.addProperty("course_pres_pct", mesures == 0 ? -1 : Math.round(100.0 * proches / mesures));
        // à la fin : encore dans l'eau, et à quelle distance du joueur
        int eau = 0;
        List<Double> loin = new ArrayList<>();
        for (Suivi s : SUIVIS) {
            if (!s.z.isAlive()) continue;
            if (s.z.isInWater()) eau++;
            loin.add(Math.hypot(s.z.getX() - place.x, s.z.getZ() - place.z));
        }
        Collections.sort(loin);
        o.addProperty("fin_dans_eau", eau);
        o.addProperty("fin_distance_mediane", loin.isEmpty() ? -1 : r1(loin.get(loin.size() / 2)));
        long[] c = CheminsZombies.compteurs();
        String[] noms = {"calcules", "partages", "refuses", "directs", "refuses_temps", "gardes"};
        for (int i = 0; i < noms.length; i++) o.addProperty(noms[i], c[i] - comptesAvant[i]);
        o.addProperty("pire_tick_ms", Math.round(c[6] / 10_000.0) / 100.0);
        o.addProperty("chemins_ms", Math.round((c[8] - comptesAvant[8]) / 1.0E6));
        o.addProperty("larges", c[9] - comptesAvant[9]);
        o.addProperty("larges_trouves", c[10] - comptesAvant[10]);
        o.addProperty("larges_partages", c[11] - comptesAvant[11]);
        for (int i = 0; i < 3; i++) {
            o.addProperty("chemins_" + SORTES[i], RECUS[i]);
            o.addProperty("recule_apres_" + SORTES[i], RECULS[i]);
        }
        o.addProperty("copies_derriere", copiesDerriere);
        note("LIEU " + GSON.toJson(o));
        FAITS.add(o);
        JsonObject tout = o.deepCopy();
        tout.addProperty("immobile", fichier.immobile);
        tout.addProperty("pose", POSES);
        JsonArray tj = new JsonArray();
        for (int[] a : TRACE_JOUEUR) for (int v : a) tj.add(v);
        tout.add("joueur", tj);
        tout.add("suivis", z);
        JsonArray det = new JsonArray();
        for (var d : DETAILS) if (d.getAsJsonObject().get("lieu").getAsString().equals(nom())) det.add(d);
        tout.add("details", det);
        try {
            java.nio.file.Path f = srv.getServerDirectory().toPath().resolve("diag/essai_zombies");
            Files.createDirectories(f);
            Files.writeString(f.resolve(nom() + ".json"), GSON.toJson(tout), StandardCharsets.UTF_8);
        } catch (java.io.IOException ex) {
            note("RATÉ : trajets de " + lieu.nom + " pas écrits (" + ex + ")");
        }
        retirer();
        etat = Etat.RIEN;
        niveau(5);
    }

    private static void retirer() {
        for (Suivi s : SUIVIS) s.z.discard();
        SUIVIS.clear();
        PAR_ID.clear();
        champ = null;
    }

    /** Tableau de tous les lieux joués, puis « BILAN » (lu par outils/jeu_essai.py). */
    static void bilan() {
        for (JsonObject o : FAITS) {
            boolean la = o.get("atteignable").getAsBoolean();
            int n = o.get("zombies").getAsInt(), a = o.get("arrives").getAsInt();
            double perdu = o.get("bloque_s").getAsDouble() + o.get("rond_s").getAsDouble();
            boolean ok = la ? a >= n * 0.9 && perdu < 1.5 : o.get("rond_s").getAsDouble() < 1.5;
            note((ok ? "RÉUSSI" : "A_REVOIR") + " : " + o.get("lieu").getAsString() + String.format(Locale.ROOT,
                    " : %s ; %d sur %d arrivés (médiane %s s, 90 %% en %s s, %s fois le temps d'une ligne sans détour) ; par zombie %s s bloqué, %s s en rond ; %d demi-tours, %d chutes, %d pris dans un bloc ; "
                            + "en course %s s bloqué, %s s en rond, %d gardent leur cible",
                    la ? "atteignable" : "hors d'atteinte", a, n, o.get("temps_median_s"), o.get("temps_90_s"), o.get("lenteur"), o.get("bloque_s"), o.get("rond_s"), o.get("demi_tours").getAsInt(),
                    o.get("chutes").getAsInt(), o.get("coinces").getAsInt(), o.get("course_bloque_s"), o.get("course_rond_s"), o.get("course_garde").getAsInt())
                    + " ; s'éloignent juste après un chemin copié : " + o.get("recule_apres_copie").getAsInt() + " sur " + o.get("chemins_copie").getAsInt() + ", calculé : "
                    + o.get("recule_apres_calcule").getAsInt() + " sur " + o.get("chemins_calcule").getAsInt() + " ; à la fin, " + o.get("fin_dans_eau").getAsInt() + " dans l'eau, à "
                    + o.get("fin_distance_mediane") + " blocs du joueur (médiane) ; " + o.get("a_trois_blocs").getAsInt() + " venus à trois blocs de lui");
        }
        note("BILAN : " + FAITS.size() + " lieux joués");
        FAITS.clear();
    }
}
