package fr.heraliz.capture.client;

import com.sun.management.ThreadMXBean;
import java.io.IOException;
import java.lang.management.GarbageCollectorMXBean;
import java.lang.management.ManagementFactory;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.concurrent.locks.LockSupport;
import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.EventPriority;

/**
 * Étape « acoups » (26/12) : {@code {"acoups": "ville_en_courant", "secondes": 60}} : les images bien plus longues que les autres, et pourquoi. Un fil à part relève ce que
 * fait le fil de rendu toutes les deux millisecondes ; quand une image dure deux fois la durée médiane (et 8 ms de plus), ses relevés sont gardés, avec le temps passé par
 * le ramasse-miettes pendant elle. Résumé dans le journal (lignes « acoups »), détail dans {@code capture/profil-acoups-<nom>.txt} ; le script continue pendant la mesure.
 */
final class Acoups extends Thread {
    private static final long PAS_NS = 2_000_000L;
    private static final int IMAGES = 40_000, GARDES = 60;

    /** Une image trop longue. */
    private record Acoup(float duree, long miettes, int ticks, List<StackTraceElement[]> piles, float quand) {}

    private static Acoups enCours;
    private static boolean branche;

    private final Thread cible = Thread.currentThread();
    private final String nom;
    private final Path sortie;
    private final Consumer<String> journal;
    private final long debut = System.nanoTime(), fin;
    private final float[] durees = new float[IMAGES];
    /** Relevés de l'image en cours (partagés entre les deux fils). */
    private List<StackTraceElement[]> piles = new ArrayList<>();
    private final List<Acoup> acoups = new ArrayList<>();
    private final long allouesDebut = alloues();
    private int nombre, ticks;
    private long avant, miettes = miettes(), miettesDebut = miettes;
    private volatile boolean fini;

    private Acoups(Minecraft mc, String nom, int secondes, Consumer<String> journal) {
        super("heraliz-capture-acoups");
        setDaemon(true);
        setPriority(MAX_PRIORITY);
        this.nom = nom.replaceAll("[^a-zA-Z0-9_-]", "_");
        this.sortie = mc.gameDirectory.toPath().resolve("capture").resolve("profil-acoups-" + this.nom + ".txt");
        this.journal = journal;
        this.fin = debut + secondes * 1_000_000_000L;
    }

    /** À appeler sur le fil de rendu. */
    static void lancer(Minecraft mc, String nom, int secondes, Consumer<String> journal) {
        if (!branche) {
            branche = true;
            MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, false, TickEvent.RenderTickEvent.class, e -> {
                if (e.phase == TickEvent.Phase.START && enCours != null) enCours.image();
            });
            MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, false, TickEvent.ClientTickEvent.class, e -> {
                if (e.phase == TickEvent.Phase.START && enCours != null) enCours.ticks++;
            });
        }
        enCours = new Acoups(mc, nom, secondes, journal);
        enCours.start();
    }

    @Override
    public void run() {
        while (!fini && cible.isAlive()) {
            StackTraceElement[] p = cible.getStackTrace();
            synchronized (this) {
                if (piles.size() < 2000) piles.add(p);
            }
            LockSupport.parkNanos(PAS_NS);
        }
    }

    private static long miettes() {
        long t = 0;
        for (GarbageCollectorMXBean b : ManagementFactory.getGarbageCollectorMXBeans()) t += Math.max(0, b.getCollectionTime());
        return t;
    }

    private static long alloues() {
        return ManagementFactory.getThreadMXBean() instanceof ThreadMXBean b ? b.getThreadAllocatedBytes(Thread.currentThread().getId()) : 0;
    }

    /** Début d'une image, sur le fil de rendu : l'image d'avant est finie. */
    private void image() {
        long t = System.nanoTime(), m = miettes();
        List<StackTraceElement[]> p;
        synchronized (this) {
            p = piles;
            piles = new ArrayList<>();
        }
        if (avant != 0 && nombre < IMAGES) {
            float d = (t - avant) / 1e6f;
            // médiane des images déjà vues, refaite de temps en temps : le seuil suit l'endroit
            if (nombre % 50 == 0 || seuil == 0) seuil = seuil();
            if (nombre > 30 && d > seuil) acoups.add(new Acoup(d, m - miettes, ticks, p, (t - debut) / 1e9f));
            durees[nombre++] = d;
        }
        avant = t;
        miettes = m;
        ticks = 0;
        if (t < fin) return;
        fini = true;
        enCours = null;
        ecrire(m - miettesDebut, (t - debut) / 1e9);
    }

    private float seuil;

    private float seuil() {
        if (nombre < 10) return Float.MAX_VALUE;
        float[] d = Arrays.copyOfRange(durees, Math.max(0, nombre - 400), nombre);
        Arrays.sort(d);
        return Math.max(2 * d[d.length / 2], d[d.length / 2] + 8);
    }

    private static String appel(StackTraceElement e) {
        String c = e.getClassName();
        return c.substring(c.lastIndexOf('.') + 1) + "." + e.getMethodName();
    }

    private static boolean outil(StackTraceElement e) {
        String c = e.getClassName();
        return c.startsWith("java.") || c.startsWith("jdk.") || c.startsWith("sun.") || c.startsWith("org.lwjgl.");
    }

    /** Le chemin que suivent la plupart des relevés de cette image, du plus général au plus précis, tant qu'il en garde la moitié. */
    private static List<String> chemin(List<StackTraceElement[]> piles) {
        List<List<String>> l = new ArrayList<>();
        for (StackTraceElement[] p : piles) {
            List<String> a = new ArrayList<>();
            for (int i = p.length - 1; i >= 0; i--) if (!outil(p[i])) a.add(appel(p[i]));
            l.add(a);
        }
        List<String> r = new ArrayList<>();
        int total = l.size();
        for (int rang = 0; !l.isEmpty(); rang++) {
            Map<String, List<List<String>>> par = new HashMap<>();
            for (List<String> a : l) if (a.size() > rang) par.computeIfAbsent(a.get(rang), k -> new ArrayList<>()).add(a);
            Map.Entry<String, List<List<String>>> m = par.entrySet().stream().max((a, b) -> a.getValue().size() - b.getValue().size()).orElse(null);
            if (m == null || m.getValue().size() * 2 < total) break;
            r.add(m.getKey());
            l = m.getValue();
        }
        return r;
    }

    private void ecrire(long miettesTotal, double secondes) {
        float[] d = Arrays.copyOf(durees, nombre);
        Arrays.sort(d);
        double somme = 0;
        for (float x : d) somme += x;
        float mediane = d[nombre / 2];
        Map<String, float[]> causes = new LinkedHashMap<>();
        List<String> l = new ArrayList<>();
        acoups.sort((a, b) -> Float.compare(b.duree, a.duree));
        double perdu = 0;
        for (Acoup a : acoups) {
            List<String> c = chemin(a.piles);
            String cause = a.miettes * 3 > a.duree ? "ramasse-miettes" : c.isEmpty() ? "?" : c.size() > 3 ? c.get(c.size() - 3) + " > " + c.get(c.size() - 2) + " > " + c.get(c.size() - 1) : String.join(" > ", c);
            float[] v = causes.computeIfAbsent(cause, k -> new float[3]);
            v[0]++;
            v[1] += a.duree - mediane;
            v[2] = Math.max(v[2], a.duree);
            perdu += a.duree - mediane;
            if (l.size() < GARDES) l.add(String.format(Locale.ROOT, "%7.1f s : image de %6.1f ms, %d relevés, ramasse-miettes %d ms, %d ticks%n            %s", a.quand, a.duree, a.piles.size(), a.miettes, a.ticks, String.join(" > ", c)));
        }
        long alloue = alloues() - allouesDebut;
        journal.accept(String.format(Locale.ROOT, "acoups %s : %d images en %.0f s, mediane %.2f ms, 1 sur 100 a %.2f ms, 1 sur 1000 a %.2f ms, pire %.1f ms ; %d images trop longues, %.0f ms perdues ; ramasse-miettes %d ms ; %.0f Ko crees par image, %.0f Mo par seconde (fil de rendu)",
            nom, nombre, secondes, mediane, d[Math.min(nombre - 1, nombre * 99 / 100)], d[Math.min(nombre - 1, (int) (nombre * 999L / 1000))], d[nombre - 1], acoups.size(), perdu, miettesTotal, alloue / 1024.0 / nombre, alloue / 1048576.0 / secondes));
        causes.entrySet().stream().sorted((a, b) -> Float.compare(b.getValue()[1], a.getValue()[1])).limit(8).forEach(e -> journal.accept(String.format(Locale.ROOT, "acoups %s : %3.0f fois, %5.0f ms perdues, pire %.1f ms : %s", nom, e.getValue()[0], e.getValue()[1], e.getValue()[2], e.getKey())));
        try {
            Files.createDirectories(sortie.getParent());
            Files.write(sortie, l, StandardCharsets.UTF_8);
        } catch (IOException ex) {
            journal.accept("acoups " + nom + " : " + ex);
        }
    }
}
