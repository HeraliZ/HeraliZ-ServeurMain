package fr.heraliz.capture.client;

import com.mojang.blaze3d.Blaze3D;
import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.PoseStack;
import java.io.File;
import java.io.IOException;
import java.lang.reflect.Field;
import java.util.List;
import java.util.Locale;
import java.util.Random;
import java.util.function.Consumer;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.Screenshot;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.util.TimeSource;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.client.event.ViewportEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import org.joml.Matrix4f;

/**
 * Étape « verifier » (26/12) : {@code {"verifier": "ville_3", "secondes": 4, "avant": ["caches"], "tourner": true}} : pendant ce temps, chaque image est dessinée deux fois
 * au même instant, avec ces interrupteurs de {@link Cacher} et sans, tantôt l'une d'abord, tantôt l'autre, et comparée point par point. « tourner » : dans une direction au
 * hasard à chaque image. Le script continue : on peut faire courir le joueur, casser un mur, ouvrir une porte.
 * <p>
 * Deux dessins ne se comparent que si rien d'autre n'a changé entre eux : même caméra (le deuxième reprend celle du premier : des mods la font avancer au temps réel), même
 * carte et mêmes routes lisses (rien n'est redessiné pendant le deuxième, {@link #figee} ; sinon « carte en mouvement »), et une scène qui se redessine à l'identique une
 * troisième fois (sinon « scène en mouvement »). Ces images-là sont comptées à part : elles ne prouvent rien, dans un sens ni dans l'autre. Chaque image différente est
 * encore dessinée une fois de chaque façon, et le journal dit la version de la carte et des routes dans les deux dessins. {@code "routes_libres": true} : les routes se
 * refont pendant le deuxième dessin, comme avant le lot 13 (pour montrer d'où venait la fausse alerte du 26/12 : ligne « EXPLIQUEE »).
 * <p>
 * « premieres images d'un trou » : le dessin d'aujourd'hui est passé d'abord et c'est lui qui a reçu un morceau de carte avec un cube plein de moins. C'est l'instant où un
 * mur vient de tomber : ce qui est derrière doit déjà se voir. {@code "neuf_dabord": true} : toujours dans cet ordre.
 */
public final class Verifier {
    private static final int GARDEES = 4;

    private static String nom;
    private static List<String> avant;
    private static boolean tourner, toujoursNeuf, routesLibres, branche;
    private static Consumer<String> journal;
    private static long fin;
    private static int images, utiles, apres, differentes, points, pire, scene, carte, ecartes, plus, trous, expliquees;
    /** Carrés de route et tronçons de voie refaits depuis le début ({@link fr.heraliz.capture.client.mixin.RoutesFigeesMixin}). */
    public static int routes;
    private static final Random HASARD = new Random(26);

    /** Dessin en cours : 0 aucun, 1 la caméra est notée, 2 la caméra notée est imposée. */
    private static int dessin;
    private static float lacet, tangage, roulis;
    private static final double[] CHAMPS = new double[2];
    private static final Matrix4f PROJECTION = new Matrix4f(), VUE = new Matrix4f();
    private static Vec3 place = Vec3.ZERO;
    private static double derive, deriveApres;

    private Verifier() {}

    static void lancer(String leNom, List<String> interrupteurs, int secondes, boolean auHasard, boolean neufDabord, boolean routesNonGelees, Consumer<String> leJournal) {
        if (nom != null) dire();
        nom = leNom;
        avant = interrupteurs;
        tourner = auHasard;
        toujoursNeuf = neufDabord;
        routesLibres = routesNonGelees;
        journal = leJournal;
        fin = System.nanoTime() + secondes * 1_000_000_000L;
        images = utiles = apres = differentes = points = pire = scene = carte = ecartes = plus = trous = expliquees = 0;
        derive = deriveApres = 0;
        if (!branche) {
            branche = true;
            MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, Verifier::image);
            MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, Verifier::angles);
            MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, Verifier::champ);
            MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, Verifier::apresLeCiel);
        }
    }

    private static void dire() {
        journal.accept(String.format(Locale.ROOT, "verification %s : %d images comparees, dont %d avec des morceaux caches (%.1f en moyenne, %d au plus), %d ou la carte venait de changer, %d premieres images d'un trou ; DIFFERENTES %d, points %d, ecart %d ; "
                + "sans valeur : %d scene en mouvement, %d carte en mouvement ; camera imposee de %.4f, reste %.6f", nom, images, utiles, utiles == 0 ? 0.0 : (double) ecartes / utiles, plus, apres, trous, differentes, points, pire,
                scene, carte, derive, deriveApres));
        nom = null;
    }

    // ------------------------------------------------------------------------------------------------------------ même caméra

    private static void angles(ViewportEvent.ComputeCameraAngles e) {
        if (dessin == 1) {
            lacet = e.getYaw();
            tangage = e.getPitch();
            roulis = e.getRoll();
        } else if (dessin == 2) {
            derive = Math.max(derive, Math.abs(e.getYaw() - lacet) + Math.abs(e.getPitch() - tangage) + Math.abs(e.getRoll() - roulis));
            e.setYaw(lacet);
            e.setPitch(tangage);
            e.setRoll(roulis);
        }
    }

    private static void champ(ViewportEvent.ComputeFov e) {
        int i = e.usedConfiguredFov() ? 1 : 0;
        if (dessin == 1) {
            CHAMPS[i] = e.getFOV();
        } else if (dessin == 2) {
            derive = Math.max(derive, Math.abs(e.getFOV() - CHAMPS[i]));
            e.setFOV(CHAMPS[i]);
        }
    }

    /** Ce que les deux événements ne rattrapent pas (caméra déplacée autrement) est au moins dit dans la ligne de fin. */
    private static void apresLeCiel(RenderLevelStageEvent e) {
        if (dessin == 0 || e.getStage() != RenderLevelStageEvent.Stage.AFTER_SKY) return;
        Matrix4f p = RenderSystem.getProjectionMatrix(), v = e.getPoseStack().last().pose();
        if (dessin == 1) {
            PROJECTION.set(p);
            VUE.set(v);
            place = e.getCamera().getPosition();
        } else {
            deriveApres = Math.max(deriveApres, Math.max(ecart(PROJECTION, p), ecart(VUE, v)) + e.getCamera().getPosition().distanceTo(place));
        }
    }

    private static double ecart(Matrix4f a, Matrix4f b) {
        double d = 0;
        for (int c = 0; c < 4; c++) for (int l = 0; l < 4; l++) d = Math.max(d, Math.abs(a.get(c, l) - b.get(c, l)));
        return d;
    }

    // --------------------------------------------------------------------------------------------------------------- dessins

    static boolean actif() {
        return nom != null;
    }

    /**
     * La carte ne reçoit ses morceaux redessinés que pendant le premier dessin de chaque image ({@link fr.heraliz.capture.client.mixin.CarteFigeeMixin}) : les autres se
     * comparent, et aucun trou n'arrive sans être vu, dans l'image que le jeu dessine pour l'écran.
     */
    public static boolean figee() {
        return nom != null && dessin != 1;
    }

    /** Fois où un cube plein a disparu de la carte dessinée, depuis le début. */
    private static int pertes() {
        try {
            Field f = Class.forName("fr.heralisz.utils.ambiance.Caches").getDeclaredField("pertes");
            f.setAccessible(true);
            return f.getInt(null);
        } catch (ReflectiveOperationException | LinkageError ex) {
            return 0;
        }
    }

    /** Les routes lisses et les voies attendent aussi, sauf demande contraire. */
    public static boolean routesFigees() {
        return figee() && !routesLibres;
    }

    private static NativeImage dessiner(Minecraft mc, float partiel, List<String> interrupteurs, int etape) {
        Cacher.bascules(interrupteurs);
        mc.getMainRenderTarget().bindWrite(true);
        RenderSystem.viewport(0, 0, mc.getWindow().getWidth(), mc.getWindow().getHeight());
        dessin = etape;
        try {
            mc.gameRenderer.renderLevel(partiel, Util.getNanos(), new PoseStack());
        } finally {
            dessin = 0;
        }
        return Screenshot.takeScreenshot(mc.getMainRenderTarget());
    }

    static int caches(String methode) {
        try {
            return (int) Class.forName("fr.heralisz.utils.ambiance.Caches").getMethod(methode).invoke(null);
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
        // une fois sur deux, l'image d'aujourd'hui d'abord : un morceau de carte qui vient de changer arrive dans le premier dessin, c'est là qu'un mur cassé doit déjà laisser voir
        boolean neufDabord = toujoursNeuf || HASARD.nextBoolean();
        List<String> un = neufDabord ? List.of() : avant, deux = neufDabord ? avant : List.of();
        try {
            int c0 = caches("changements"), p0 = pertes();
            try (NativeImage a = dessiner(mc, e.renderTickTime, un, 1)) {
                int c1 = caches("changements"), r1 = routes, n = neufDabord ? caches("ecartes") : 0;
                boolean trou = neufDabord && pertes() != p0;
                try (NativeImage b = dessiner(mc, e.renderTickTime, deux, 2)) {
                    if (!neufDabord) n = caches("ecartes");
                    if (caches("changements") != c1) {
                        carte++;
                        return;
                    }
                    int d = compter(a, b, false);
                    if (d > 0) {
                        int r2 = routes;
                        String detail;
                        try (NativeImage encore = dessiner(mc, e.renderTickTime, un, 2); NativeImage encore2 = dessiner(mc, e.renderTickTime, deux, 2)) {
                            if (caches("changements") != c1) {
                                carte++;
                                return;
                            }
                            int reste = compter(encore, encore2, false);
                            detail = String.format(Locale.ROOT, "%s d'abord, carte %s puis version %d dans les deux dessins, routes version %d puis %d ; redessinee des deux facons : %d points ; premier dessin refait : %d, deuxieme refait : %d",
                                    neufDabord ? "aujourd'hui" : "avant", c1 != c0 ? "recue" : "deja la", c1, r1, r2, reste, compter(a, encore, false), compter(b, encore2, false));
                            if (r2 != r1 && reste == 0) {                    // une route refaite entre les deux, et plus aucune différence ensuite
                                carte++;
                                if (expliquees++ < GARDEES) journal.accept("EXPLIQUEE " + nom + " : " + d + " points, route refaite entre les deux dessins ; " + detail);
                                return;
                            }
                            // quelque chose a bougé tout seul entre le premier dessin et le troisième : le deuxième, pareil au troisième, est venu après ; sinon on ne sait pas.
                            // Sauf si l'image d'aujourd'hui est passée d'abord, avec un morceau de carte reçu : différente une seule fois, c'est justement l'erreur cherchée.
                            if (compter(a, encore, false) > 0 && !(neufDabord && c1 != c0)) {
                                if (compter(b, encore, false) > 0) {
                                    scene++;
                                    return;
                                }
                                d = 0;
                            }
                        }
                        if (d > 0) {
                            compter(a, b, true);
                            differentes++;
                            points += d;
                            garder(mc, j, neufDabord ? b : a, neufDabord ? a : b, d, n, detail);
                        }
                    }
                    images++;
                    if (c1 != c0) apres++;
                    if (trou) trous++;
                    if (n > 0) utiles++;
                    ecartes += n;
                    plus = Math.max(plus, n);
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

    private static void garder(Minecraft mc, LocalPlayer j, NativeImage ancienne, NativeImage neuve, int d, int n, String detail) throws IOException {
        if (differentes > GARDEES) return;
        File dossier = new File(mc.gameDirectory, "screenshots");
        dossier.mkdirs();
        String f = "verifier_" + nom + "_" + differentes;
        ancienne.writeToFile(new File(dossier, f + "_avant.png"));
        neuve.writeToFile(new File(dossier, f + ".png"));
        journal.accept(String.format(Locale.ROOT, "DIFFERENTE %s : %d points, %d morceaux caches, oeil %.3f %.3f %.3f, regard %.1f %.1f ; %s", f, d, n, j.getX(), j.getEyeY(), j.getZ(), j.getYRot(), j.getXRot(), detail));
    }

    private static int compter(NativeImage a, NativeImage b, boolean retenir) {
        int w = a.getWidth(), h = a.getHeight(), n = 0;
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                int p = a.getPixelRGBA(x, y), q = b.getPixelRGBA(x, y);
                if (p == q) continue;
                int d = Math.max(Math.abs((p & 255) - (q & 255)), Math.max(Math.abs((p >> 8 & 255) - (q >> 8 & 255)), Math.abs((p >> 16 & 255) - (q >> 16 & 255))));
                if (d == 0) continue;
                n++;
                if (retenir) pire = Math.max(pire, d);
            }
        }
        return n;
    }
}
