package fr.heraliz.capture.client;

import com.mojang.blaze3d.platform.Window;
import net.minecraft.client.Minecraft;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.event.TickEvent;
import org.lwjgl.opengl.ARBPipelineStatisticsQuery;
import org.lwjgl.opengl.GL;
import org.lwjgl.opengl.GL15;
import org.lwjgl.opengl.GL33;

import java.util.Arrays;
import java.util.Locale;
import java.util.function.Consumer;

/**
 * Étape « mesurer » (24/12, demande du propriétaire : « que si ça fait vraiment 0 lag ») : {@code {"mesurer": "foret", "secondes": 10}}
 * note la durée de chaque image pendant ce temps, sans rien faire d'autre, puis écrit la moyenne, la médiane et les images les plus
 * lentes dans le journal (ligne « mesure », avec les entités et les morceaux de carte dessinés à la fin). Le script attend la fin. Plus sûr que l'étape « ips », qui ne lit qu'un nombre entier
 * d'images par seconde à un instant. Juste après, sur une image à part : triangles envoyés et pixels calculés par la carte graphique, en nombre
 * d'écrans (le moteur logiciel de GitHub n'y compte pas les points transparents) ; ces deux nombres ne dépendent pas de la vitesse de la machine.
 */
final class Mesure {
    private static final float[] DUREES = new float[20_000];
    private static int nombre;
    private static long avant, fin;
    private static int duree;
    private static String nom;
    private static Consumer<String> journal;
    private static boolean branche;
    /** Compteurs de la carte graphique : triangles, pixels calculés (0 : pas encore créés) ; -1 : cette carte n'en a pas. */
    private static final int[] COMPTEURS = new int[2], SORTES = {ARBPipelineStatisticsQuery.GL_PRIMITIVES_SUBMITTED_ARB, ARBPipelineStatisticsQuery.GL_FRAGMENT_SHADER_INVOCATIONS_ARB};
    private static boolean compte;
    private static String ligne;
    /** Morceaux de carte refaits par les versions légères : avant la mesure. */
    private static int refaits;
    /** Fois où le monde a été dessiné pendant la mesure (moins que d'images : carte du monde ouverte par-dessus). */
    private static int mondes;

    private Mesure() {}

    static void lancer(String leNom, int secondes, Consumer<String> leJournal) {
        nom = leNom;
        journal = leJournal;
        nombre = 0;
        avant = 0;
        fin = System.nanoTime() + secondes * 1_000_000_000L;
        refaits = refaits();
        mondes = 0;
        duree = secondes;
        if (!branche) {
            branche = true;
            MinecraftForge.EVENT_BUS.addListener(Mesure::image);
            MinecraftForge.EVENT_BUS.addListener((RenderLevelStageEvent e) -> {
                if (e.getStage() == RenderLevelStageEvent.Stage.AFTER_LEVEL) mondes++;
            });
        }
    }

    static boolean active() {
        return fin != 0 || ligne != null;
    }

    /** Une image comptée après la mesure, puis la ligne du journal. */
    private static void compter(boolean debut) {
        if (debut && COMPTEURS[0] == 0) {
            if (GL.getCapabilities().GL_ARB_pipeline_statistics_query) GL15.glGenQueries(COMPTEURS);
            else COMPTEURS[0] = -1;
        }
        if (COMPTEURS[0] > 0 && debut) {
            for (int i = 0; i < 2; i++) GL15.glBeginQuery(SORTES[i], COMPTEURS[i]);
            compte = true;
        } else if (!debut && compte) {
            compte = false;
            long[] v = new long[2];
            for (int i = 0; i < 2; i++) GL15.glEndQuery(SORTES[i]);
            for (int i = 0; i < 2; i++) v[i] = GL33.glGetQueryObjecti64(COMPTEURS[i], GL15.GL_QUERY_RESULT);
            Window w = Minecraft.getInstance().getWindow();
            journal.accept(ligne + String.format(Locale.ROOT, " ; %d triangles, %.2f ecrans de pixels", v[0], v[1] / (double) (w.getWidth() * w.getHeight())));
            ligne = null;
        } else if (COMPTEURS[0] < 0) {
            journal.accept(ligne);
            ligne = null;
        }
    }

    private static void image(TickEvent.RenderTickEvent e) {
        if (ligne != null) compter(e.phase == TickEvent.Phase.START);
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
        ligne = String.format(Locale.ROOT, "mesure %s : %.2f images/s, moyenne %.2f ms, mediane %.2f ms, 1 sur 20 au-dessus de %.2f ms, 1 sur 100 au-dessus de %.2f ms (%d images) ; %s ; %s",
            nom, 1000 * nombre / somme, somme / nombre, DUREES[nombre / 2], DUREES[Math.min(nombre - 1, nombre * 95 / 100)], DUREES[Math.min(nombre - 1, nombre * 99 / 100)], nombre,
            Minecraft.getInstance().levelRenderer.getEntityStatistics(), Minecraft.getInstance().levelRenderer.getChunkStatistics() + legers()
                + String.format(Locale.ROOT, " ; %.1f morceaux refaits par seconde ; monde dessine %.1f fois par seconde", (refaits() - refaits) / (double) duree, mondes / (double) duree));
    }

    private static int refaits() {
        try {
            return (Integer) Class.forName("fr.heraliz.noyau.client.leger.Legers").getMethod("refaits").invoke(null);
        } catch (ReflectiveOperationException | LinkageError ex) {
            return 0;
        }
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
