package fr.heraliz.capture.client;

import com.mojang.blaze3d.Blaze3D;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.PoseStack;
import java.io.File;
import java.io.IOException;
import java.util.List;
import java.util.Locale;
import java.util.Random;
import java.util.function.Consumer;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.util.TimeSource;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.EventPriority;

/**
 * Étape « verifier » (26/12) : {@code {"verifier": "ville_3", "secondes": 4, "avant": ["caches"], "tourner": true}} : pendant ce temps, chaque image est dessinée avec ces
 * interrupteurs de {@link Cacher}, puis sans, au même instant, et les deux sont comparées point par point. « tourner » : dans une direction au hasard à chaque image. Le
 * script continue : on peut faire courir le joueur, casser un mur, ouvrir une porte. Une ligne à la fin : images comparées, images différentes, points différents, et
 * combien de morceaux de carte étaient laissés de côté. Les premières images différentes sont gardées, avec celle d'avant.
 */
public final class Verifier {
    private static final int GARDEES = 4;

    private static String nom;
    private static List<String> avant;
    private static boolean tourner, branche;
    private static Consumer<String> journal;
    private static long fin;
    private static int images, utiles, differentes, points, pire, bruit, ecartes;
    private static final Random HASARD = new Random(26);

    private Verifier() {}

    static void lancer(String leNom, List<String> interrupteurs, int secondes, boolean auHasard, Consumer<String> leJournal) {
        if (nom != null) dire();
        nom = leNom;
        avant = interrupteurs;
        tourner = auHasard;
        journal = leJournal;
        fin = System.nanoTime() + secondes * 1_000_000_000L;
        images = utiles = differentes = points = pire = bruit = ecartes = 0;
        if (!branche) {
            branche = true;
            MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, Verifier::image);
        }
    }

    private static void dire() {
        journal.accept(String.format(Locale.ROOT, "verification %s : %d images comparees, %d avec des morceaux caches (%.1f en moyenne) ; DIFFERENTES %d, points %d, ecart %d ; bruit %d", nom, images, utiles,
                utiles == 0 ? 0.0 : (double) ecartes / utiles, differentes, points, pire, bruit));
        nom = null;
    }

    private static NativeImage dessiner(Minecraft mc, float partiel, List<String> interrupteurs) {
        Cacher.bascules(interrupteurs);
        mc.getMainRenderTarget().bindWrite(true);
        RenderSystem.viewport(0, 0, mc.getWindow().getWidth(), mc.getWindow().getHeight());
        mc.gameRenderer.renderLevel(partiel, Util.getNanos(), new PoseStack());
        return Screenshot.takeScreenshot(mc.getMainRenderTarget());
    }

    private static int caches() {
        try {
            return (int) Class.forName("fr.heralisz.utils.ambiance.Caches").getMethod("ecartes").invoke(null);
        } catch (ReflectiveOperationException | LinkageError ex) {
            return 0;
        }
    }

    private static void image(TickEvent.RenderTickEvent e) {
        if (nom == null || e.phase != TickEvent.Phase.START) return;
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer j = mc.player;
        if (j == null) return;
        if (System.nanoTime() > fin) {
            dire();
            return;
        }
        float y = j.getYRot(), yo = j.yRotO, x = j.getXRot(), xo = j.xRotO;
        if (tourner) {
            j.setYRot(HASARD.nextFloat() * 360f - 180f);
            j.yRotO = j.getYRot();
            j.setXRot(HASARD.nextInt(4) == 0 ? HASARD.nextFloat() * 160f - 80f : HASARD.nextFloat() * 30f - 15f);
            j.xRotO = j.getXRot();
        }
        TimeSource.NanoTimeSource horloge = Util.timeSource;
        long maintenant = Util.getNanos();
        Comparer.arreter(Blaze3D.getTime());
        Util.timeSource = () -> maintenant;
        try (NativeImage a = dessiner(mc, e.renderTickTime, avant); NativeImage b = dessiner(mc, e.renderTickTime, List.of())) {
            int c = caches();
            images++;
            if (c > 0) utiles++;
            ecartes += c;
            int d = compter(a, b);
            if (d > 0) {
                try (NativeImage encore = dessiner(mc, e.renderTickTime, avant)) {   // ce qui bouge tout seul ne compte pas
                    int s = compter(a, encore);
                    if (s >= d) {
                        bruit++;
                        return;
                    }
                }
                differentes++;
                points += d;
                if (differentes <= GARDEES) {
                    File dossier = new File(mc.gameDirectory, "screenshots");
                    dossier.mkdirs();
                    String n = "verifier_" + nom + "_" + differentes;
                    a.writeToFile(new File(dossier, n + "_avant.png"));
                    b.writeToFile(new File(dossier, n + ".png"));
                    journal.accept(String.format(Locale.ROOT, "DIFFERENTE %s : %d points, %d morceaux caches, oeil %.3f %.3f %.3f, regard %.1f %.1f", n, d, c, j.getX(), j.getEyeY(), j.getZ(), j.getYRot(), j.getXRot()));
                }
            }
        } catch (IOException | RuntimeException ex) {
            journal.accept("verification " + nom + " en erreur : " + ex);
            nom = null;
        } finally {
            Util.timeSource = horloge;
            Comparer.arreter(-1);
            Cacher.bascules(List.of());
            j.setYRot(y);
            j.yRotO = yo;
            j.setXRot(x);
            j.xRotO = xo;
        }
    }

    private static int compter(NativeImage a, NativeImage b) {
        int w = a.getWidth(), h = a.getHeight(), n = 0;
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                int p = a.getPixelRGBA(x, y), q = b.getPixelRGBA(x, y);
                if (p == q) continue;
                int d = Math.max(Math.abs((p & 255) - (q & 255)), Math.max(Math.abs((p >> 8 & 255) - (q >> 8 & 255)), Math.abs((p >> 16 & 255) - (q >> 16 & 255))));
                if (d == 0) continue;
                n++;
                pire = Math.max(pire, d);
            }
        }
        return n;
    }
}
