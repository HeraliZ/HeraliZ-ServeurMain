package fr.heraliz.capture.client;

import com.mojang.blaze3d.Blaze3D;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.PoseStack;
import java.io.File;
import java.io.IOException;
import java.util.List;
import java.util.Locale;
import java.util.function.Consumer;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.util.TimeSource;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.EventPriority;

/**
 * Étape « comparer » (24/12) : {@code {"comparer": "nuit", "avant": ["ordre"]}} : la même image, au même instant, dessinée trois fois : avec ces interrupteurs
 * de {@link Cacher} (le jeu d'avant), sans (le jeu d'aujourd'hui), puis de nouveau avec. Compte les points différents entre les deux premières ; ceux de la
 * première à la troisième disent ce qui bouge tout seul. {@code "interface": true} : l'image entière, interface comprise. Garde l'image d'aujourd'hui, et s'il
 * y a des différences celle d'avant et leur carte (en rouge). Les horloges du jeu sont arrêtées pendant les trois dessins.
 */
public final class Comparer {
    private static String nom;
    private static List<String> avant;
    private static boolean complete, branche;
    private static Consumer<String> journal;

    private Comparer() {}

    static void lancer(String leNom, List<String> interrupteurs, boolean avecInterface, Consumer<String> leJournal) {
        nom = leNom;
        avant = interrupteurs;
        complete = avecInterface;
        journal = leJournal;
        if (!branche) {
            branche = true;
            MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, Comparer::image);
        }
    }

    static boolean actif() {
        return nom != null;
    }

    /** Heure des animations pendant les trois dessins, en secondes ; négative : l'heure avance. */
    private static double instant = -1;

    public static double instant() {
        return instant;
    }

    /** Arrête l'heure des animations à cet instant ; négatif : elle avance. */
    static void arreter(double heure) {
        instant = heure;
    }

    private static NativeImage dessiner(Minecraft mc, float partiel, List<String> interrupteurs) {
        Cacher.bascules(interrupteurs);
        mc.getMainRenderTarget().bindWrite(true);
        RenderSystem.viewport(0, 0, mc.getWindow().getWidth(), mc.getWindow().getHeight());
        if (complete) mc.gameRenderer.render(partiel, Util.getNanos(), true);
        else mc.gameRenderer.renderLevel(partiel, Util.getNanos(), new PoseStack());
        return Screenshot.takeScreenshot(mc.getMainRenderTarget());
    }

    /** Juste avant l'image du jeu : tout ce qui se règle une fois par image l'est déjà, et rien n'avance entre les trois dessins. */
    private static void image(TickEvent.RenderTickEvent e) {
        if (nom == null || e.phase != TickEvent.Phase.START) return;
        Minecraft mc = Minecraft.getInstance();
        String n = nom;
        TimeSource.NanoTimeSource horloge = Util.timeSource;
        long maintenant = Util.getNanos();
        instant = Blaze3D.getTime();
        Util.timeSource = () -> maintenant;
        try (NativeImage a = dessiner(mc, e.renderTickTime, avant); NativeImage b = dessiner(mc, e.renderTickTime, List.of()); NativeImage c = dessiner(mc, e.renderTickTime, avant)) {
            int w = a.getWidth(), h = a.getHeight(), points = 0, pire = 0, bruit = 0, pireBruit = 0;
            try (NativeImage carte = new NativeImage(w, h, false)) {
                for (int y = 0; y < h; y++) {
                    for (int x = 0; x < w; x++) {
                        int p = a.getPixelRGBA(x, y), d = ecart(p, b.getPixelRGBA(x, y)), s = ecart(p, c.getPixelRGBA(x, y));
                        if (d > 0) points++;
                        if (s > 0) bruit++;
                        pire = Math.max(pire, d);
                        pireBruit = Math.max(pireBruit, s);
                        int gris = ((p & 255) + (p >> 8 & 255) + (p >> 16 & 255)) / 6;
                        carte.setPixelRGBA(x, y, d > 0 ? 0xFF0000FF : 0xFF000000 | gris * 0x010101);
                    }
                }
                File dossier = new File(mc.gameDirectory, "screenshots");
                dossier.mkdirs();
                b.writeToFile(new File(dossier, "comparer_" + n + ".png"));
                if (points > 0) {
                    a.writeToFile(new File(dossier, "comparer_" + n + "_avant.png"));
                    carte.writeToFile(new File(dossier, "comparer_" + n + "_ecarts.png"));
                }
            }
            journal.accept(String.format(Locale.ROOT, "comparaison %s : %d points differents sur %d (ecart le plus grand : %d sur 255) ; sans rien changer : %d (%d)", n, points, w * h, pire, bruit, pireBruit));
        } catch (IOException | RuntimeException ex) {
            journal.accept("comparaison " + n + " en erreur : " + ex);
        } finally {
            Util.timeSource = horloge;
            instant = -1;
            Cacher.bascules(List.of());
            nom = null;
        }
    }

    private static int ecart(int a, int b) {
        return Math.max(Math.abs((a & 255) - (b & 255)), Math.max(Math.abs((a >> 8 & 255) - (b >> 8 & 255)), Math.abs((a >> 16 & 255) - (b >> 16 & 255))));
    }
}
