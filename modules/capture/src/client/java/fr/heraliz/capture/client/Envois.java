package fr.heraliz.capture.client;

import java.util.HashMap;
import java.util.Map;
import java.util.function.Consumer;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;

/**
 * Étape « envois » (24/12) : {@code {"envois": "foule"}} : combien de paquets une image envoie à la carte graphique, et pour quoi (type de rendu et image). Chaque
 * envoi coûte au processeur, quelle que soit sa taille : c'est ce qui pèse avec beaucoup de joueurs à l'écran.
 */
public final class Envois {
    private static final Pattern IMAGE = Pattern.compile("[a-z0-9_.-]+:[a-z0-9_./-]+\\.png");
    /** Type de rendu -> envois, coins. */
    private static final Map<String, int[]> TYPES = new HashMap<>();
    private static Consumer<String> journal;
    private static String nom;
    private static Object enCours;
    private static boolean compte, branche;

    private Envois() {}

    static void lancer(String leNom, Consumer<String> leJournal) {
        nom = leNom;
        journal = leJournal;
        if (branche) return;
        branche = true;
        MinecraftForge.EVENT_BUS.addListener((TickEvent.RenderTickEvent e) -> {
            if (e.phase == TickEvent.Phase.START && nom != null) {
                TYPES.clear();
                compte = true;
            } else if (e.phase == TickEvent.Phase.END && compte) {
                compte = false;
                ecrire();
            }
        });
    }

    static boolean actif() {
        return nom != null;
    }

    public static void type(Object t) {
        enCours = t;
    }

    public static void compter(int coins) {
        if (!compte) return;
        int[] c = TYPES.computeIfAbsent(nommer(enCours), k -> new int[2]);
        c[0]++;
        c[1] += coins;
    }

    /** Nom du type et son image, sans le reste de la description. */
    private static String nommer(Object t) {
        if (t == null) return "(sans type : modeles deja envoyes, interface)";
        String s = t.toString();
        int a = s.indexOf('['), b = s.indexOf(':', Math.max(0, a));
        String type = a >= 0 && b > a ? s.substring(a + 1, b) : s.substring(0, Math.min(40, s.length()));
        Matcher m = IMAGE.matcher(s);
        return type + (m.find() ? " " + m.group() : "");
    }

    private static void ecrire() {
        int n = 0, coins = 0;
        for (int[] c : TYPES.values()) {
            n += c[0];
            coins += c[1];
        }
        StringBuilder t = new StringBuilder("envois " + nom + " : " + n + " envois, " + coins / 3 + " triangles");
        TYPES.entrySet().stream().sorted((a, b) -> b.getValue()[0] - a.getValue()[0]).limit(24)
                .forEach(e -> t.append(" ; ").append(e.getValue()[0]).append(" x ").append(e.getKey()).append(" (").append(e.getValue()[1] / 3).append(" tr.)"));
        nom = null;
        journal.accept(t.toString());
    }
}
