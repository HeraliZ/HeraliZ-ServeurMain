package fr.heraliz.capture.client;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.Random;
import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.components.AbstractWidget;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import org.lwjgl.glfw.GLFW;

/**
 * Étape « clics » (23/12, avant l'ouverture) : des gestes au hasard dans l'écran ouvert (clics sur les boutons et n'importe où,
 * clics droits, molette, glisser, chiffres et touches de saisie), pour trouver un plantage avant les joueurs.
 * {@code {"clics": 300, "nom": "clan", "ouvrir": {"commande": "clan"}, "eviter": ["dissoudre"], "graine": 1}} : l'écran fermé est
 * rouvert par l'étape « ouvrir » ; un bouton dont le texte est dans « eviter » n'est jamais cliqué. Bilan dans le journal : gestes,
 * réouvertures, écrans vus, et une ligne « ERREUR CLIC » par erreur différente (l'écran reste ouvert, l'essai continue).
 */
final class Martelage {
    private static final int PAR_TICK = 2, AILLEURS = 60, ATTENTE = 80, ESSAIS = 4, CALME = 8;
    private static final int[] TOUCHES = {GLFW.GLFW_KEY_ENTER, GLFW.GLFW_KEY_BACKSPACE, GLFW.GLFW_KEY_RIGHT, GLFW.GLFW_KEY_LEFT,
        GLFW.GLFW_KEY_DOWN, GLFW.GLFW_KEY_UP, GLFW.GLFW_KEY_HOME, GLFW.GLFW_KEY_END};
    private static final String LETTRES = "0123456789azAZ -é";

    private static boolean actif;
    private static JsonObject ouvrir;
    private static String nom;
    private static Consumer<JsonObject> jouer;
    private static Consumer<String> journal;
    private static Random hasard;
    private static final List<String> eviter = new ArrayList<>();
    private static final Map<String, Integer> erreurs = new LinkedHashMap<>(), vus = new LinkedHashMap<>();
    private static int reste, faits, reouvertures, attente, vides, ailleurs, calme;
    private static Class<?> depart;
    private static Screen courant;

    private Martelage() {
    }

    static boolean actif() {
        return actif;
    }

    static void lancer(JsonObject o, Consumer<JsonObject> jouerEtape, Consumer<String> lignes) {
        actif = true;
        ouvrir = o.getAsJsonObject("ouvrir");
        nom = o.has("nom") ? o.get("nom").getAsString() : "écran";
        jouer = jouerEtape;
        journal = lignes;
        hasard = new Random(o.has("graine") ? o.get("graine").getAsLong() : nom.hashCode());
        eviter.clear();
        if (o.has("eviter")) {
            for (JsonElement e : o.getAsJsonArray("eviter")) {
                eviter.add(e.getAsString().toLowerCase(Locale.ROOT));
            }
        }
        erreurs.clear();
        vus.clear();
        reste = o.get("clics").getAsInt();
        faits = reouvertures = attente = vides = ailleurs = calme = 0;
        depart = null;
        courant = null;
    }

    static void tick(Minecraft mc) {
        Screen s = mc.screen;
        if (s == null) {
            courant = null;
            if (attente > 0) {
                attente--;
            } else if (++vides > ESSAIS) {
                fin(mc, " ; ARRÊT : l'écran ne s'ouvre pas");
            } else {
                reouvertures += faits > 0 ? 1 : 0;
                attente = ATTENTE;
                jouer.accept(ouvrir);
            }
            return;
        }
        if (s != courant) {
            courant = s;
            calme = CALME;
            depart = depart == null ? s.getClass() : depart;
            vus.merge(s.getClass().getSimpleName(), 1, Integer::sum);
        }
        if (calme-- > 0) {
            return;
        }
        vides = attente = 0;
        ailleurs = s.getClass() == depart ? 0 : ailleurs + 1;
        if (ailleurs > AILLEURS) {
            ailleurs = 0;
            fermer(mc);
            return;
        }
        for (int i = 0; i < PAR_TICK && reste > 0 && mc.screen == s; i++) {
            reste--;
            faits++;
            geste(mc, s);
        }
        if (reste <= 0) {
            fin(mc, "");
        }
    }

    private static void geste(Minecraft mc, Screen s) {
        List<AbstractWidget> boutons = new ArrayList<>();
        for (AbstractWidget w : Script.widgets(s)) {
            if (w.visible && w.active) {
                boutons.add(w);
            }
        }
        int d = hasard.nextInt(100);
        double x = hasard.nextDouble() * s.width, y = hasard.nextDouble() * s.height;
        if (d < 45 && !boutons.isEmpty()) {
            AbstractWidget w = boutons.get(hasard.nextInt(boutons.size()));
            x = w.getX() + hasard.nextDouble() * w.getWidth();
            y = w.getY() + hasard.nextDouble() * w.getHeight();
        }
        for (AbstractWidget w : boutons) {
            if (x >= w.getX() - 1 && x <= w.getX() + w.getWidth() + 1 && y >= w.getY() - 1 && y <= w.getY() + w.getHeight() + 1) {
                String texte = w.getMessage().getString().toLowerCase(Locale.ROOT);
                for (String e : eviter) {
                    if (texte.contains(e)) {
                        return;
                    }
                }
            }
        }
        double k = (double) mc.getWindow().getWidth() / mc.getWindow().getGuiScaledWidth();
        GLFW.glfwSetCursorPos(mc.getWindow().getWindow(), x * k, y * k);   // le dessin suit : survols et bulles d'aide
        try {
            s.mouseMoved(x, y);
            if (d < 85) {
                int bouton = hasard.nextInt(12) == 0 ? 1 : 0;
                s.mouseClicked(x, y, bouton);
                if (mc.screen == s) {
                    s.mouseReleased(x, y, bouton);
                }
            } else if (d < 93) {
                s.mouseScrolled(x, y, hasard.nextBoolean() ? 1 : -1);
            } else if (d < 96) {
                s.mouseClicked(x, y, 0);
                if (mc.screen == s) {
                    s.mouseDragged(x + 5, y + 9, 0, 5, 9);
                }
                if (mc.screen == s) {
                    s.mouseReleased(x + 5, y + 9, 0);
                }
            } else if (d < 98) {
                s.charTyped(LETTRES.charAt(hasard.nextInt(LETTRES.length())), 0);
            } else {
                s.keyPressed(TOUCHES[hasard.nextInt(TOUCHES.length)], 0, 0);
            }
        } catch (RuntimeException | LinkageError ex) {
            StringBuilder b = new StringBuilder(s.getClass().getSimpleName()).append(" : ").append(ex);
            StackTraceElement[] pile = ex.getStackTrace();
            for (int i = 0; i < Math.min(8, pile.length); i++) {
                String c = pile[i].getClassName();
                b.append(" < ").append(c.substring(c.lastIndexOf('.') + 1)).append('.').append(pile[i].getMethodName()).append(':').append(pile[i].getLineNumber());
            }
            if (erreurs.merge(b.toString(), 1, Integer::sum) == 1) {
                journal.accept("ERREUR CLIC " + nom + " · " + b);
            }
        }
    }

    private static void fermer(Minecraft mc) {
        if (mc.screen instanceof AbstractContainerScreen<?> && mc.player != null) {
            mc.player.closeContainer();
        } else {
            mc.setScreen(null);
        }
    }

    private static void fin(Minecraft mc, String suite) {
        actif = false;
        journal.accept("clics " + nom + " : " + faits + " gestes, " + reouvertures + " réouvertures, écrans " + vus + ", erreurs différentes : "
            + erreurs.size() + suite);
        fermer(mc);
        courant = null;
    }
}
