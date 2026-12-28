package fr.heraliz.capture.client;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.function.Consumer;
import jdk.jfr.Recording;
import jdk.jfr.consumer.RecordedClass;
import jdk.jfr.consumer.RecordedEvent;
import jdk.jfr.consumer.RecordedFrame;
import jdk.jfr.consumer.RecordedMethod;
import jdk.jfr.consumer.RecordingFile;
import net.minecraft.client.Minecraft;

/**
 * Étape « creations » (26/12) : {@code {"creations": "foule", "secondes": 15}} : qui crée de la mémoire sur le fil de rendu. Tout ce qui est créé doit être ramassé un jour,
 * et c'est ce ramassage qui fait un à-coup. Relevé fait par la machine Java elle-même (JFR, échantillons pondérés par leur taille), rangé par méthode, par méthode de nos
 * mods et par sorte d'objet ; résumé dans le journal (lignes « creations »), détail dans {@code capture/profil-creations-<nom>.txt}. Le script continue pendant la mesure.
 */
final class Creations {
    private Creations() {}

    static void lancer(Minecraft mc, String nom, int secondes, Consumer<String> journal) {
        String fil = Thread.currentThread().getName(), n = nom.replaceAll("[^a-zA-Z0-9_-]", "_");
        Path sortie = mc.gameDirectory.toPath().resolve("capture").resolve("profil-creations-" + n + ".txt");
        Recording r = new Recording();
        r.enable("jdk.ObjectAllocationSample").with("throttle", "2000/s").withStackTrace();
        r.start();
        Thread t = new Thread(() -> {
            try {
                Thread.sleep(Duration.ofSeconds(secondes).toMillis());
                r.stop();
                Path f = Files.createTempFile("creations", ".jfr");
                r.dump(f);
                r.close();
                lire(f, fil, n, secondes, sortie, s -> mc.execute(() -> journal.accept(s)));
                Files.deleteIfExists(f);
            } catch (IOException | InterruptedException | RuntimeException ex) {
                mc.execute(() -> journal.accept("creations " + n + " : " + ex));
            }
        }, "heraliz-capture-creations");
        t.setDaemon(true);
        t.start();
    }

    private static void lire(Path f, String fil, String nom, int secondes, Path sortie, Consumer<String> journal) throws IOException {
        Map<String, Long> methodes = new HashMap<>(), nos = new HashMap<>(), sortes = new HashMap<>(), piles = new HashMap<>();
        long total = 0;
        // chaque relevé pèse ce que le fil a créé depuis son relevé d'avant : le tout premier compte donc depuis le lancement du jeu (28/12, casino : 1,5 Go par
        // seconde qui n'existaient pas, mis sur une ligne au hasard). Il est laissé de côté.
        java.time.Instant premierReleve = null;
        try (RecordingFile l = new RecordingFile(f)) {
            while (l.hasMoreEvents()) {
                RecordedEvent e = l.readEvent();
                if (!e.getEventType().getName().equals("jdk.ObjectAllocationSample") || e.getThread() == null || !fil.equals(e.getThread().getJavaName())) continue;
                if (premierReleve == null || e.getStartTime().isBefore(premierReleve)) premierReleve = e.getStartTime();
            }
        }
        try (RecordingFile l = new RecordingFile(f)) {
            while (l.hasMoreEvents()) {
                RecordedEvent e = l.readEvent();
                if (!e.getEventType().getName().equals("jdk.ObjectAllocationSample") || e.getThread() == null || !fil.equals(e.getThread().getJavaName()) || e.getStackTrace() == null || !e.getStartTime().isAfter(premierReleve)) continue;
                long poids = e.getLong("weight");
                RecordedClass c = e.getClass("objectClass");
                total += poids;
                sortes.merge(c == null ? "?" : c.getName(), poids, Long::sum);
                String premier = null, notre = null;
                StringBuilder pile = new StringBuilder();
                int k = 0;
                for (RecordedFrame x : e.getStackTrace().getFrames()) {
                    RecordedMethod m = x.getMethod();
                    String type = m.getType().getName();
                    if (type.startsWith("java.") || type.startsWith("jdk.") || type.startsWith("org.joml.")) continue;
                    String a = type.substring(type.lastIndexOf('.') + 1) + "." + m.getName();
                    if (premier == null) premier = a + ":" + x.getLineNumber();
                    if (notre == null && (type.startsWith("fr.heral") || type.startsWith("com.heraliz.") || type.startsWith("com.caracrea."))) notre = a;
                    if (k++ < 6) pile.append(k == 1 ? "" : " < ").append(a);
                }
                methodes.merge(String.valueOf(premier), poids, Long::sum);
                if (notre != null) nos.merge(notre, poids, Long::sum);
                piles.merge(pile.toString(), poids, Long::sum);
            }
        }
        List<String> o = new ArrayList<>();
        o.add(String.format(Locale.ROOT, "Mémoire créée par le fil de rendu, « %s » : %.1f Mo par seconde", nom, total / 1048576.0 / secondes));
        table(o, "qui la crée", methodes, total, 40);
        table(o, "par sorte d'objet", sortes, total, 25);
        table(o, "la plus proche méthode de nos mods", nos, total, 30);
        table(o, "avec les appels qui y mènent", piles, total, 60);
        Files.createDirectories(sortie.getParent());
        Files.write(sortie, o, StandardCharsets.UTF_8);
        journal.accept("creations " + nom + " : " + o.get(0).substring(o.get(0).indexOf(':', o.get(0).indexOf('»')) + 2));
        long tout = total;
        methodes.entrySet().stream().sorted((a, b) -> Long.compare(b.getValue(), a.getValue())).limit(10)
            .forEach(e -> journal.accept(String.format(Locale.ROOT, "creations %s : %5.1f %% %s", nom, 100.0 * e.getValue() / Math.max(1, tout), e.getKey())));
    }

    private static void table(List<String> o, String titre, Map<String, Long> m, long total, int max) {
        o.add("");
        o.add("== " + titre);
        m.entrySet().stream().sorted((a, b) -> Long.compare(b.getValue(), a.getValue())).limit(max)
            .forEach(e -> o.add(String.format(Locale.ROOT, "%6.2f %%  %s", 100.0 * e.getValue() / Math.max(1, total), e.getKey())));
    }
}
