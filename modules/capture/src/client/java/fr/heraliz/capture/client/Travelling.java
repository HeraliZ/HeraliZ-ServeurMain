package fr.heraliz.capture.client;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.mojang.blaze3d.pipeline.RenderTarget;
import com.mojang.blaze3d.pipeline.TextureTarget;
import com.mojang.blaze3d.platform.GlStateManager;
import java.io.IOException;
import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.nio.ByteBuffer;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Collection;
import java.util.Locale;
import java.util.Map;
import java.util.Queue;
import java.util.Set;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.atomic.AtomicInteger;
import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Timer;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.particle.Particle;
import net.minecraft.client.particle.ParticleEngine;
import net.minecraft.client.particle.ParticleRenderType;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.protocol.game.ClientboundSetChunkCacheRadiusPacket;
import net.minecraft.util.Mth;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.ViewportEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.fml.util.ObfuscationReflectionHelper;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL30;
import org.lwjgl.stb.STBImageWrite;
import org.lwjgl.system.MemoryUtil;

/**
 * Étape « travelling » (24/12, film de la nouvelle île, écrit par {@code outils/film_ile.py}) : la caméra suit un chemin doux ({@link Trajet}) et chaque
 * image est enregistrée, l'une après l'autre, dans {@code capture/film/<nom>/00001.jpg}, 00002.jpg... Entre deux images le jeu avance de 1/25 de
 * seconde, quel que soit le temps pris pour dessiner ({@link Horloge}) : le film est fluide, nuages, eau et train compris, même à deux images par
 * seconde sur une machine sans carte graphique. Une image où il manque un bout de carte est dessinée de nouveau, sans que rien ne bouge, jusqu'à ce
 * qu'elle soit complète.
 * <pre>{"travelling": "clairval", "points": [[x, y, z, lacet, tangage, champ], ...], "secondes": 8}</pre>
 * x, y, z : l'œil ; champ : angle de vue, facultatif (70). Facultatifs aussi :
 * <ul>
 *     <li>« vers » : {@code [[x, y, z]]}, ou un par point clé : la caméra regarde là, les angles des points ne servent plus ;</li>
 *     <li>« ips » (25), « images » (secondes × ips ; 6 : quelques photos du plan, pour le repérage) ; « elan » (1,5 : secondes de départ et d'arrivée
 *     ralentis), « bout » (0,25 : vitesse aux deux bouts, part de la vitesse normale) ; « taille » ({@code [1600, 900]} : la fenêtre, réduite) ;</li>
 *     <li>« heure » ("12:00", ou {@code ["18:20", "18:50"]} : elle passe pendant le plan), « jour » (8 : pas de brume le matin, pleine lune le soir),
 *     « nuages » (0 : ciel dégagé, à 1) ; « train » ({@code [x, z, 0.5]} : le milieu du train passe à cet endroit à cette part du plan) ;</li>
 *     <li>« vue » (celle annoncée par le serveur : distance de vue en morceaux de carte, à condition qu'il les envoie), « luminosite » (celle du jeu : réglage
 *     « Luminosité » de Minecraft, 0 à 1) ; « pose » (120 : ticks au premier point avant de filmer), « attente » (20 : secondes au plus pour compléter une
 *     image), « commandes » (tapées dans la console du serveur d'essai une fois sur place : ouvrir une porte de bunker...).</li>
 * </ul>
 * Le joueur (spectateur) est envoyé au premier point par la console du serveur d'essai, puis il suit la caméra : la carte se charge autour de lui. L'heure et
 * les nuages ne changent que chez lui. Le script continue quand la dernière image est écrite.
 */
final class Travelling {
    private Travelling() {}

    private static final int REPOS = 0, ARRIVEE = 1, POSE = 2, FILME = 3, ECRITURE = 4;
    /** Ticks du jeu par image pendant la pose : lumière, brume et versions légères des objets s'installent vite. */
    private static final int VITE = 4;
    private static final int QUALITE = 93;

    private static int phase = REPOS;
    private static String nom;
    private static Trajet trajet;
    private static Path dossier;
    private static Consumer<String> journal;
    /** Image en cours, son chemin ({@link Trajet}) et l'endroit où le joueur vient d'être mis. */
    private static int image;
    private static double[] pose;
    private static Vec3 place;
    /** Ticks du jeu par image ; temps du monde et heure à la première image ; durée de l'heure qui passe. */
    private static double pas;
    private static long temps, heure, heures;
    private static JsonArray commandes;
    private static int vue;
    private static double luminosite, luminositeAvant;
    private static int ticks, poseTicks, essais, calme, refaits;
    private static long debut, debutImage, attente;
    private static int redessinees, incompletes, reculs;
    private static boolean hudCache;
    private static boolean branche;

    static boolean actif() {
        if (phase == ECRITURE && enCours.get() == 0) {
            phase = REPOS;
            RenderTarget m = Minecraft.getInstance().getMainRenderTarget();
            journal.accept(String.format(Locale.ROOT, "travelling %s : %d images en %d s, %d redessinées, %d incomplètes, %d reculs, %d perdues ; %dx%d depuis %dx%d",
                nom, trajet.nombre(), (System.nanoTime() - debut) / 1_000_000_000L, redessinees, incompletes, reculs, perdues.getAndSet(0), largeur, hauteur,
                m.width, m.height));
        }
        return phase != REPOS;
    }

    static void lancer(Minecraft mc, JsonObject o, Consumer<String> leJournal) {
        journal = leJournal;
        nom = o.get("travelling").getAsString().replaceAll("[^a-zA-Z0-9_-]", "_");
        double[][] cles = tableau(o.getAsJsonArray("points"), Trajet.N), vises = o.has("vers") ? tableau(o.getAsJsonArray("vers"), 3) : null;
        if (vises != null && vises.length != 1 && vises.length != cles.length) throw new IllegalArgumentException("« vers » : un point, ou un par point clé");
        double duree = nombre(o, "secondes", 8);
        int n = (int) Math.round(nombre(o, "images", duree * nombre(o, "ips", 25)));
        trajet = new Trajet(cles, vises, n, duree, nombre(o, "elan", 1.5), nombre(o, "bout", 0.25));
        pas = 20 * duree / n;
        JsonArray t = o.has("taille") ? o.getAsJsonArray("taille") : null;
        largeur = t == null ? mc.getWindow().getWidth() : t.get(0).getAsInt();
        hauteur = t == null ? mc.getWindow().getHeight() : t.get(1).getAsInt();
        dossier = mc.gameDirectory.toPath().resolve("capture").resolve("film").resolve(nom);
        try {
            Files.createDirectories(dossier);
        } catch (IOException ex) {
            throw new IllegalStateException(ex);
        }
        long jour = (long) nombre(o, "jour", 8) * 24000;
        JsonElement h = o.get("heure");
        heure = jour + heureMc(h == null ? "12:00" : h.isJsonArray() ? h.getAsJsonArray().get(0).getAsString() : h.getAsString());
        heures = h != null && h.isJsonArray() ? Math.floorMod(heureMc(h.getAsJsonArray().get(1).getAsString()) - heureMc(h.getAsJsonArray().get(0).getAsString()), 24000L) : 0;
        temps = choisirTemps(o, 20 * duree);
        poseTicks = (int) nombre(o, "pose", 120);
        commandes = o.has("commandes") ? o.getAsJsonArray("commandes") : new JsonArray();
        vue = (int) nombre(o, "vue", 0);
        luminositeAvant = mc.options.gamma().get();
        luminosite = nombre(o, "luminosite", luminositeAvant);
        attente = (long) (nombre(o, "attente", 20) * 1e9);
        if (!branche) {
            branche = true;
            // avant tous les autres : le ciel, la brume et le train lisent l'heure au même moment
            MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, Travelling::image);
            MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, Travelling::tick);
            MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, Travelling::angles);
            MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, Travelling::champ);
        }
        hudCache = mc.options.hideGui;
        mc.options.hideGui = true;
        redessinees = incompletes = reculs = essais = 0;
        place = null;
        placer(0);
        debut = System.nanoTime();
        phase = ARRIVEE;
        partir();
    }

    // ------------------------------------------------------------------------------------------------- le jeu, image par image
    /** Horloge du jeu pendant un travelling : elle n'avance que quand une image est prise ({@link #reste} ticks). */
    private static final class Horloge extends Timer {
        double reste, partiel;

        Horloge() {
            super(20, 0);
        }

        @Override
        public int advanceTime(long ms) {
            double t = partiel + reste;
            tickDelta = (float) reste;
            reste = 0;
            int n = (int) Math.floor(t + 1e-6);
            partiel = Math.max(0, t - n);
            partialTick = (float) partiel;
            ticks = Math.min(n, 10);                                 // au-delà de dix, le jeu les saute
            return n;
        }
    }

    private static final Horloge HORLOGE = new Horloge();
    private static Timer horlogeDuJeu;

    private static void horloge(Minecraft mc, boolean film) {
        // Minecraft.timer
        if (horlogeDuJeu == null) horlogeDuJeu = ObfuscationReflectionHelper.getPrivateValue(Minecraft.class, mc, "f_90991_");
        HORLOGE.reste = HORLOGE.partiel = 0;
        if (!film) horlogeDuJeu.advanceTime(net.minecraft.Util.getMillis());      // pas tous les ticks du tournage d'un coup
        ObfuscationReflectionHelper.setPrivateValue(Minecraft.class, mc, film ? HORLOGE : horlogeDuJeu, "f_90991_");
    }

    /** Le joueur est envoyé au premier point (la console du serveur d'essai tape cette ligne du journal). */
    private static void partir() {
        journal.accept(String.format(Locale.ROOT, "console> execute in minecraft:overworld run tp @j %.2f %.2f %.2f %.1f %.1f", pose[Trajet.X],
            pose[Trajet.Y] - 1.62, pose[Trajet.Z], Mth.wrapDegrees(pose[Trajet.LACET]), pose[Trajet.TANGAGE]));
        essais++;
        debutImage = System.nanoTime();
    }

    private static void placer(int k) {
        image = k;
        pose = trajet.image(k);
    }

    /** L'heure et le temps du monde de l'image en cours ; le serveur envoie les siens chaque seconde. */
    private static void regler(ClientLevel l, int avant) {
        boolean film = phase == FILME;
        // pendant la pose, cinq minutes plus tôt : au moment de filmer, le train se recale d'un coup à sa place
        l.getLevelData().setGameTime((film ? temps + (long) Math.floor(image * pas + 1e-6) : temps - 6000 + Math.min(essais, 5000)) - avant);
        l.getLevelData().setDayTime(heure + (film && trajet.nombre() > 1 ? heures * image / (trajet.nombre() - 1) : 0));
    }

    private static void tick(TickEvent.ClientTickEvent e) {
        Minecraft mc = Minecraft.getInstance();
        if (phase != POSE && phase != FILME || mc.level == null || e.phase != TickEvent.Phase.START) return;
        regler(mc.level, ticks);
        ticks--;
    }

    private static void image(TickEvent.RenderTickEvent e) {
        if (phase == REPOS || phase == ECRITURE) return;
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null || mc.player == null) {                 // mis dehors : le script s'en occupe
            finir(mc);
            return;
        }
        boolean avant = e.phase == TickEvent.Phase.START;
        if (phase == ARRIVEE) {
            if (avant) arrivee(mc);
            return;
        }
        if (avant) {
            if (mc.screen != null) mc.setScreen(null);
            mc.options.hideGui = true;
            regler(mc.level, 0);
            suivre(mc.player);
            degager(mc);
            return;
        }
        int manque = absents(mc) + enAttente(mc);
        boolean tard = System.nanoTime() - debutImage > (phase == POSE ? Math.max(attente, 90_000_000_000L) : attente);
        if (phase == POSE) {
            essais += VITE;
            int r = refaits();
            calme = r == refaits && manque == 0 ? calme + VITE : 0;
            refaits = r;
            if (!tard && (essais < poseTicks || calme < Math.min(40, poseTicks) && essais < poseTicks + 240 || manque > 0 || !legersPrets())) {
                HORLOGE.reste = VITE;
                return;
            }
            journal.accept(String.format(Locale.ROOT, "travelling %s : prêt en %d s (%d ticks%s), temps du monde %d, heure %d", nom,
                (System.nanoTime() - debut) / 1_000_000_000L, essais, manque > 0 ? ", " + manque + " bouts de carte manquent encore" : "", temps, heure));
            phase = FILME;
            HORLOGE.reste = 2;                                       // deux ticks à la bonne heure avant la première image : le train se met à sa place
            debutImage = System.nanoTime();
            return;
        }
        if (manque > 0 && !tard) {
            redessinees++;
            return;
        }
        if (manque > 0) incompletes++;
        prendre(mc);
        if (image + 1 >= trajet.nombre()) {
            finir(mc);
            return;
        }
        placer(image + 1);
        HORLOGE.reste = pas;
        debutImage = System.nanoTime();
    }

    /** Attend que le serveur ait déplacé le joueur ; redemande deux fois. */
    private static void arrivee(Minecraft mc) {
        double x = mc.player.getX() - pose[Trajet.X], y = mc.player.getEyeY() - pose[Trajet.Y], z = mc.player.getZ() - pose[Trajet.Z];
        if (mc.level.dimension() == Level.OVERWORLD && x * x + y * y + z * z < 9 && mc.screen == null && mc.getOverlay() == null) {
            essais = calme = 0;
            refaits = refaits();
            debutImage = System.nanoTime();
            phase = POSE;
            horloge(mc, true);
            sansManque(true);
            // à chaque changement de monde, le serveur annonce la vue de server.properties, pas celle qu'il envoie vraiment : la brume se fermerait trop près
            if (vue > 0) mc.getConnection().handleSetChunkCacheRadius(new ClientboundSetChunkCacheRadiusPacket(vue));
            mc.options.gamma().set(luminosite);
            HORLOGE.reste = VITE;
            suivre(mc.player);
            for (JsonElement c : commandes) journal.accept("console> " + c.getAsString());
        } else if (System.nanoTime() - debutImage > 15_000_000_000L) {
            if (mc.screen != null) mc.setScreen(null);
            if (essais < 3) {
                partir();
            } else {
                journal.accept("travelling " + nom + " : ÉCHEC, le joueur n'est pas arrivé au premier point");
                finir(mc);
            }
        }
    }

    /** Le joueur est l'œil de la caméra : exactement à l'endroit voulu, sans mouvement entre deux ticks. */
    private static void suivre(LocalPlayer j) {
        if (place != null && j.position().distanceToSqr(place) > 0.25) reculs++;             // remis ailleurs par le serveur
        j.moveTo(pose[Trajet.X], pose[Trajet.Y] - j.getEyeHeight(), pose[Trajet.Z], (float) Mth.wrapDegrees(pose[Trajet.LACET]), (float) pose[Trajet.TANGAGE]);
        j.setDeltaMovement(Vec3.ZERO);
        place = j.position();
    }

    private static final double DEGAGE = 3.5;

    /** Poussières, cendres et bulles tout près de l'œil : elles passeraient devant l'objectif, énormes. */
    private static void degager(Minecraft mc) {
        // ParticleEngine.particles
        Map<ParticleRenderType, Queue<Particle>> m = ObfuscationReflectionHelper.getPrivateValue(ParticleEngine.class, mc.particleEngine, "f_107289_");
        for (Queue<Particle> q : m.values()) q.removeIf(p -> p.getBoundingBox().getCenter().distanceToSqr(pose[Trajet.X], pose[Trajet.Y], pose[Trajet.Z]) < DEGAGE * DEGAGE);
    }

    private static void angles(ViewportEvent.ComputeCameraAngles e) {
        if (phase != POSE && phase != FILME) return;
        e.setYaw((float) Mth.wrapDegrees(pose[Trajet.LACET]));
        e.setPitch((float) pose[Trajet.TANGAGE]);
        e.setRoll(0);
    }

    private static void champ(ViewportEvent.ComputeFov e) {
        if ((phase == POSE || phase == FILME) && e.usedConfiguredFov()) e.setFOV(pose[Trajet.CHAMP]);
    }

    private static void finir(Minecraft mc) {
        horloge(mc, false);
        sansManque(false);
        mc.options.hideGui = hudCache;
        mc.options.gamma().set(luminositeAvant);
        phase = ECRITURE;
    }

    // ------------------------------------------------------------------------------------------------- image complète ?
    /** Tronçons à portée de vue que le serveur n'a pas encore envoyés. */
    private static int absents(Minecraft mc) {
        double r = mc.options.getEffectiveRenderDistance() * 16 - 12;
        int cx = Mth.floor(pose[Trajet.X]) >> 4, cz = Mth.floor(pose[Trajet.Z]) >> 4, m = (int) (r / 16) + 1, n = 0;
        for (int i = cx - m; i <= cx + m; i++) {
            for (int k = cz - m; k <= cz + m; k++) {
                double a = bord(pose[Trajet.X], i << 4), b = bord(pose[Trajet.Z], k << 4);
                if (a * a + b * b < r * r && !mc.level.getChunkSource().hasChunk(i, k)) n++;
            }
        }
        return n;
    }

    private static double bord(double v, int min) {
        return v < min ? min - v : v > min + 16 ? v - min - 16 : 0;
    }

    private static Method rendu, constructeur, aRefaire, file, occupes;
    private static Field gestion, listes, resultats;
    private static boolean sansEmbeddium;

    /** Morceaux de carte encore à construire ou à envoyer à la carte graphique (moteur Embeddium, par réflexion) ; 0 : rien ne manque à l'image. */
    private static int enAttente(Minecraft mc) {
        if (!sansEmbeddium) {
            try {
                if (rendu == null) {
                    Class<?> c = Class.forName("me.jellysquid.mods.sodium.client.render.SodiumWorldRenderer");
                    gestion = attribut(c, "renderSectionManager");
                    Class<?> g = gestion.getType();
                    listes = attribut(g, "rebuildLists");
                    resultats = attribut(g, "buildResults");
                    constructeur = g.getMethod("getBuilder");
                    aRefaire = g.getMethod("needsUpdate");
                    file = constructeur.getReturnType().getMethod("getScheduledJobCount");
                    occupes = constructeur.getReturnType().getMethod("getBusyThreadCount");
                    rendu = c.getMethod("instance");
                }
                Object g = gestion.get(rendu.invoke(null)), b = constructeur.invoke(g);
                int n = (Boolean) aRefaire.invoke(g) ? 1 : 0;
                for (Object l : ((Map<?, ?>) listes.get(g)).values()) n += ((Collection<?>) l).size();
                return n + ((Collection<?>) resultats.get(g)).size() + (Integer) file.invoke(b) + (Integer) occupes.invoke(b);
            } catch (ReflectiveOperationException | LinkageError ex) {
                sansEmbeddium = true;
                journal.accept("travelling : moteur Embeddium illisible (" + ex + "), on regarde seulement celui de Minecraft");
            }
        }
        return mc.levelRenderer.hasRenderedAllChunks() ? 0 : 1;
    }

    private static Field attribut(Class<?> c, String nom) throws NoSuchFieldException {
        Field f = c.getDeclaredField(nom);
        f.setAccessible(true);
        return f;
    }

    /** Embeddium construit tout ce qu'il peut avant de montrer l'image (« FlawlessFrames », prévu pour les logiciels de tournage). */
    @SuppressWarnings("unchecked")
    private static void sansManque(boolean oui) {
        try {
            Set<Object> s = (Set<Object>) attribut(Class.forName("org.embeddedt.embeddium.util.sodium.FlawlessFrames"), "ACTIVE").get(null);
            if (oui) s.add(Travelling.class);
            else s.remove(Travelling.class);
        } catch (ReflectiveOperationException | LinkageError ex) {
            // seulement plus lent : les images incomplètes sont redessinées
        }
    }

    private static final String LEGERS = "fr.heraliz.noyau.client.leger.Legers";

    /** Morceaux changés de version par le noyau (objets et arbres vus de loin) : la pose attend que ça se calme. */
    private static int refaits() {
        try {
            return (Integer) Class.forName(LEGERS).getMethod("refaits").invoke(null);
        } catch (ReflectiveOperationException | LinkageError ex) {
            return 0;
        }
    }

    private static boolean legersPrets() {
        try {
            Method m = Class.forName(LEGERS).getDeclaredMethod("toutArrive");
            m.setAccessible(true);
            return (Boolean) m.invoke(null);
        } catch (ReflectiveOperationException | LinkageError ex) {
            return true;
        }
    }

    // ------------------------------------------------------------------------------------------------- le temps qu'il fait, le train
    /** Heure de Minecraft (0 : 6 h) de « 18:30 » ; avant 6 h : négative, le même jour. */
    private static long heureMc(String h) {
        String[] p = h.split(":");
        return Integer.parseInt(p[0]) * 1000L + Math.round(Integer.parseInt(p[1]) * 1000 / 60.0) - 6000L;
    }

    /**
     * Temps du monde de la première image : les nuages et le train en dépendent (module monde : Ambiance.nebulosite, Horaire). On prend celui où le ciel
     * est le plus près de « nuages » et, si demandé, où le milieu d'un train passe au bon endroit au bon moment.
     */
    private static long choisirTemps(JsonObject o, double duree) {
        double voulu = nombre(o, "nuages", 0), depart = 0, tour = 700;
        try {
            if (o.has("train")) {
                JsonArray a = o.getAsJsonArray("train");
                double[] t = passage(a.get(0).getAsDouble(), a.get(1).getAsDouble());
                depart = t[0] - duree * a.get(2).getAsDouble();
                tour = t[1];
            }
            Method neb = Class.forName("fr.heralisz.utils.ambiance.Ambiance").getMethod("nebulosite", double.class);
            double mieux = Double.MAX_VALUE, choix = depart;
            for (int k = 10; k < 2000 && mieux > 0.01; k++) {
                double t = depart + k * tour, e = 0;
                for (int i = 0; i <= 2; i++) e += Math.abs((Float) neb.invoke(null, t + duree * i / 2) - voulu);
                if (e < mieux && t > 6000) {
                    mieux = e;
                    choix = t;
                }
            }
            return Math.round(choix);
        } catch (ReflectiveOperationException | LinkageError ex) {
            journal.accept("travelling " + nom + " : nuages ou train impossibles (" + ex + ")");
            return 100_000;
        }
    }

    /** Un instant (ticks) où le milieu d'un train est à cet endroit de la voie, et le temps entre deux trains. */
    private static double[] passage(double x, double z) throws ReflectiveOperationException {
        Class<?> c = Class.forName("fr.heralisz.utils.train.Horaire");
        Object horaire = c.getMethod("get").invoke(null), reseau = c.getField("reseau").get(horaire);
        float[] vx = (float[]) reseau.getClass().getField("x").get(reseau), vz = (float[]) reseau.getClass().getField("z").get(reseau);
        int i = 0;
        for (int k = 1; k < vx.length; k++) if (Math.hypot(vx[k] - x, vz[k] - z) < Math.hypot(vx[i] - x, vz[i] - z)) i = k;
        double s = ((double[]) reseau.getClass().getField("s").get(reseau))[i], periode = c.getField("periode").getDouble(horaire), t = 0, avant = 0;
        Method etat = c.getMethod("etat", double.class), ecart = reseau.getClass().getMethod("ecart", double.class, double.class);
        for (double u = 0; u <= periode; u += 0.05) {
            Object e = etat.invoke(horaire, u);
            double d = (Double) ecart.invoke(reseau, s, e.getClass().getMethod("s").invoke(e));
            if (u > 0 && avant < 0 && d >= 0 && d < 50) {
                t = u;
                break;
            }
            avant = d;
        }
        Field decalage = attribut(Class.forName("fr.heralisz.utils.train.TrainClient"), "decalage");
        return new double[]{t * 20 - decalage.getLong(null), periode * 20 / c.getField("RAMES").getInt(null)};
    }

    // ------------------------------------------------------------------------------------------------- écrire les images
    private static int largeur, hauteur;
    private static TextureTarget petite;
    private static final BlockingQueue<ByteBuffer> LIBRES = new ArrayBlockingQueue<>(4);
    private static int tampons;
    private static final AtomicInteger enCours = new AtomicInteger(), perdues = new AtomicInteger();
    private static final ExecutorService ECRIVAINS = Executors.newFixedThreadPool(2, r -> {
        Thread t = new Thread(r, "HeraliZ film");
        t.setDaemon(true);
        return t;
    });

    /** L'image qui vient d'être dessinée, réduite à la taille voulue par la carte graphique (bords lisses), écrite en JPEG par un autre fil. */
    private static void prendre(Minecraft mc) {
        int taille = largeur * hauteur * 3;
        ByteBuffer t;
        try {
            t = tampons < 4 && LIBRES.isEmpty() ? null : LIBRES.take();       // quatre images en attente au plus : la mémoire ne déborde pas
        } catch (InterruptedException ex) {
            return;
        }
        if (t == null) {
            t = MemoryUtil.memAlloc(taille);
            tampons++;
        } else if (t.capacity() != taille) {
            MemoryUtil.memFree(t);
            t = MemoryUtil.memAlloc(taille);
        }
        RenderTarget m = mc.getMainRenderTarget();
        if (petite == null || petite.width != largeur || petite.height != hauteur) {
            if (petite != null) petite.destroyBuffers();
            petite = new TextureTarget(largeur, hauteur, false, Minecraft.ON_OSX);
        }
        GlStateManager._disableScissorTest();
        GlStateManager._glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER, m.frameBufferId);
        GlStateManager._glBindFramebuffer(GL30.GL_DRAW_FRAMEBUFFER, petite.frameBufferId);
        // retournée au passage : la première ligne lue est celle du haut
        GL30.glBlitFramebuffer(0, 0, m.width, m.height, 0, hauteur, largeur, 0, GL11.GL_COLOR_BUFFER_BIT, GL11.GL_LINEAR);
        GlStateManager._glBindFramebuffer(GL30.GL_READ_FRAMEBUFFER, petite.frameBufferId);
        GL11.glPixelStorei(GL11.GL_PACK_ALIGNMENT, 1);
        t.clear();
        GL11.glReadPixels(0, 0, largeur, hauteur, GL11.GL_RGB, GL11.GL_UNSIGNED_BYTE, t);
        GL11.glPixelStorei(GL11.GL_PACK_ALIGNMENT, 4);
        m.bindWrite(true);
        ByteBuffer pixels = t;
        String f = dossier.resolve(String.format(Locale.ROOT, "%05d.jpg", image + 1)).toString();
        int l = largeur, h = hauteur;
        enCours.incrementAndGet();
        ECRIVAINS.execute(() -> {
            try {
                if (!STBImageWrite.stbi_write_jpg(f, l, h, 3, pixels, QUALITE)) perdues.incrementAndGet();
            } finally {
                LIBRES.add(pixels);
                enCours.decrementAndGet();
            }
        });
    }

    // ------------------------------------------------------------------------------------------------- lecture du script
    private static double nombre(JsonObject o, String cle, double sinon) {
        return o.has(cle) ? o.get(cle).getAsDouble() : sinon;
    }

    /** Points clés : les nombres absents valent 0, le champ 70. */
    private static double[][] tableau(JsonArray a, int n) {
        double[][] t = new double[a.size()][n];
        for (int i = 0; i < t.length; i++) {
            JsonArray l = a.get(i).getAsJsonArray();
            if (n == Trajet.N) t[i][Trajet.CHAMP] = 70;
            for (int j = 0; j < Math.min(n, l.size()); j++) t[i][j] = l.get(j).getAsDouble();
        }
        return t;
    }
}
