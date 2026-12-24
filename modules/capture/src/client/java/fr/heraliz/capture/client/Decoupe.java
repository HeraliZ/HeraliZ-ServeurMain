package fr.heraliz.capture.client;

import com.mojang.blaze3d.platform.Window;
import net.minecraft.client.Minecraft;
import net.minecraftforge.client.event.RenderGuiEvent;
import net.minecraftforge.client.event.RenderGuiOverlayEvent;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import org.lwjgl.opengl.ARBPipelineStatisticsQuery;
import org.lwjgl.opengl.GL;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL15;
import org.lwjgl.opengl.GL33;

import java.util.LinkedHashMap;
import java.util.Locale;
import java.util.Map;
import java.util.function.Consumer;

/**
 * Étape « decouper » (24/12) : {@code {"decouper": "ville", "images": 15}} : une image coupée en morceaux, du ciel au dernier élément d'interface. Pour chacun :
 * points calculés par la carte graphique (en nombre d'écrans) et temps, la carte finissant son travail à chaque coupure. Dit tout de suite quel élément peint
 * l'écran pour rien. Moyenne sur quelques images, une ligne « decoupe » par morceau dans le journal.
 */
final class Decoupe {
    private static final int SORTE = ARBPipelineStatisticsQuery.GL_FRAGMENT_SHADER_INVOCATIONS_ARB;
    /** Morceau -> points, nanosecondes. */
    private static final Map<String, long[]> MORCEAUX = new LinkedHashMap<>();
    private static Consumer<String> journal;
    private static String nom, ouvert;
    private static int images, voulues, requete;
    private static long depuis;

    private Decoupe() {}

    static void lancer(String leNom, int combien, Consumer<String> leJournal) {
        if (!GL.getCapabilities().GL_ARB_pipeline_statistics_query) {
            leJournal.accept("decoupe " + leNom + " : cette carte graphique ne compte pas ses points");
            return;
        }
        if (requete == 0) {
            requete = GL15.glGenQueries();
            var bus = MinecraftForge.EVENT_BUS;
            bus.addListener(EventPriority.HIGHEST, true, TickEvent.RenderTickEvent.class, e -> ouvrir(e.phase == TickEvent.Phase.START ? "debut" : "evenements de fin d'image"));
            bus.addListener(EventPriority.LOWEST, true, TickEvent.RenderTickEvent.class, e -> {
                if (e.phase == TickEvent.Phase.END) ouvrir("recopie a l'ecran");
            });
            bus.addListener(EventPriority.HIGHEST, true, RenderLevelStageEvent.class, e -> ouvrir("monde, mods a " + e.getStage()));
            bus.addListener(EventPriority.LOWEST, true, RenderLevelStageEvent.class, e -> ouvrir("monde, apres " + e.getStage()));
            bus.addListener(EventPriority.HIGHEST, true, RenderGuiEvent.Pre.class, e -> ouvrir("interface, evenement avant"));
            bus.addListener(EventPriority.HIGHEST, true, RenderGuiOverlayEvent.Pre.class, e -> ouvrir("interface, " + e.getOverlay().id()));
            bus.addListener(EventPriority.LOWEST, true, RenderGuiOverlayEvent.Post.class, e -> ouvrir("interface, entre deux"));
            bus.addListener(EventPriority.HIGHEST, true, RenderGuiEvent.Post.class, e -> ouvrir("interface, evenement apres"));
            bus.addListener(EventPriority.LOWEST, true, RenderGuiEvent.Post.class, e -> ouvrir("apres l'interface"));
        }
        nom = leNom;
        journal = leJournal;
        images = 0;
        voulues = combien;
        MORCEAUX.clear();
    }

    static boolean active() {
        return voulues > 0;
    }

    private static void ouvrir(String morceau) {
        if (voulues == 0) return;
        boolean debut = morceau.equals("debut");
        if (ouvert == null && !debut) return;                     // toujours des images entières
        GL11.glFinish();
        long t = System.nanoTime();
        if (ouvert != null) {
            GL15.glEndQuery(SORTE);
            long[] v = MORCEAUX.computeIfAbsent(ouvert, k -> new long[2]);
            v[0] += GL33.glGetQueryObjecti64(requete, GL15.GL_QUERY_RESULT);
            v[1] += t - depuis;
            ouvert = null;
            if (debut && ++images >= voulues) {
                ecrire();
                return;
            }
        }
        ouvert = morceau;
        GL15.glBeginQuery(SORTE, requete);
        depuis = System.nanoTime();
    }

    private static void ecrire() {
        Window w = Minecraft.getInstance().getWindow();
        double ecran = (double) w.getWidth() * w.getHeight() * voulues, points = 0, temps = 0;
        for (Map.Entry<String, long[]> e : MORCEAUX.entrySet()) {
            double p = e.getValue()[0] / ecran, ms = e.getValue()[1] / 1e6 / voulues;
            points += p;
            temps += ms;
            if (p >= 0.004 || ms >= 0.15) journal.accept(String.format(Locale.ROOT, "decoupe %s : %6.3f ecrans, %6.2f ms : %s", nom, p, ms, e.getKey()));
        }
        journal.accept(String.format(Locale.ROOT, "decoupe %s : %6.3f ecrans, %6.2f ms : TOTAL (%d images)", nom, points, temps, voulues));
        voulues = 0;
    }
}
