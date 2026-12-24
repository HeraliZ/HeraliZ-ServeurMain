package fr.heraliz.capture.client;

import net.minecraft.client.Minecraft;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;

import java.util.Arrays;
import java.util.Locale;
import java.util.function.Consumer;

/**
 * Étape « mesurer » (24/12, demande du propriétaire : « que si ça fait vraiment 0 lag ») : {@code {"mesurer": "foret", "secondes": 10}}
 * note la durée de chaque image pendant ce temps, sans rien faire d'autre, puis écrit la moyenne, la médiane et les images les plus
 * lentes dans le journal (ligne « mesure », avec les entités et les morceaux de carte dessinés à la fin). Le script attend la fin. Plus sûr que l'étape « ips », qui ne lit qu'un nombre entier
 * d'images par seconde à un instant.
 */
final class Mesure {
    private static final float[] DUREES = new float[20_000];
    private static int nombre;
    private static long avant, fin;
    private static String nom;
    private static Consumer<String> journal;
    private static boolean branche;

    private Mesure() {}

    static void lancer(String leNom, int secondes, Consumer<String> leJournal) {
        nom = leNom;
        journal = leJournal;
        nombre = 0;
        avant = 0;
        fin = System.nanoTime() + secondes * 1_000_000_000L;
        if (!branche) {
            branche = true;
            MinecraftForge.EVENT_BUS.addListener(Mesure::image);
        }
    }

    static boolean active() {
        return fin != 0;
    }

    private static void image(TickEvent.RenderTickEvent e) {
        if (fin == 0 || e.phase != TickEvent.Phase.START) return;
        long t = System.nanoTime();
        if (avant != 0 && nombre < DUREES.length) DUREES[nombre++] = (t - avant) / 1e6f;
        avant = t;
        if (t < fin) return;
        fin = 0;
        if (nombre == 0) {
            journal.accept("mesure " + nom + " : aucune image");
            return;
        }
        Arrays.sort(DUREES, 0, nombre);
        double somme = 0;
        for (int i = 0; i < nombre; i++) somme += DUREES[i];
        journal.accept(String.format(Locale.ROOT, "mesure %s : %.2f images/s, moyenne %.2f ms, mediane %.2f ms, 1 sur 20 au-dessus de %.2f ms, 1 sur 100 au-dessus de %.2f ms (%d images) ; %s ; %s",
            nom, 1000 * nombre / somme, somme / nombre, DUREES[nombre / 2], DUREES[Math.min(nombre - 1, nombre * 95 / 100)], DUREES[Math.min(nombre - 1, nombre * 99 / 100)], nombre,
            Minecraft.getInstance().levelRenderer.getEntityStatistics(), Minecraft.getInstance().levelRenderer.getChunkStatistics() + legers()));
    }

    /** Objets et arbres autour du joueur, avec leurs versions légères (noyau, par réflexion : absent d'un ancien noyau). */
    private static String legers() {
        try {
            return " ; " + Class.forName("fr.heraliz.noyau.client.leger.Legers").getMethod("etat").invoke(null);
        } catch (ReflectiveOperationException | LinkageError ex) {
            return "";
        }
    }
}
