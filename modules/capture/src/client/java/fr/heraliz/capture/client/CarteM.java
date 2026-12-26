package fr.heraliz.capture.client;

import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Locale;
import java.util.concurrent.Callable;
import net.minecraft.client.Minecraft;

/**
 * Carte du monde (24/12) : {@code {"carte_vue": [x, z, 0.5]}} place la carte ouverte sur ce point, à tant d'unités d'interface par bloc ;
 * {@code {"memoire": "nom"}} écrit la mémoire du jeu dans le journal : celle de Java après nettoyage, celle du programme entier (sous Linux : VmRSS, qui compte
 * aussi les images de la carte graphique quand c'est le processeur qui dessine, comme sur GitHub) et la taille des images du fond de la carte. Les noms de
 * {@code EcranCarte} et {@code Fond} sont lus par réflexion.
 */
final class CarteM {
    private CarteM() {
    }

    /** Le texte de l'étape, ou « RATÉ » et la cause. */
    static String essayer(String etape, Callable<String> c) {
        try {
            return c.call();
        } catch (Exception e) {
            return "RATÉ " + etape + " : " + e;
        }
    }

    static String vue(Minecraft mc, double x, double z, float k) throws ReflectiveOperationException {
        if (mc.screen == null || !mc.screen.getClass().getName().equals("fr.heraliz.carte.client.EcranCarte")) return "RATÉ carte_vue : la carte n'est pas ouverte";
        poser(mc.screen, "cx", x);
        poser(mc.screen, "cxCible", x);
        poser(mc.screen, "cz", z);
        poser(mc.screen, "czCible", z);
        poser(mc.screen, "k", k);
        poser(mc.screen, "kCible", k);
        return String.format(Locale.ROOT, "carte_vue %.0f %.0f %.3f", x, z, k);
    }

    private static void poser(Object o, String nom, Object v) throws ReflectiveOperationException {
        Field f = o.getClass().getDeclaredField(nom);
        f.setAccessible(true);
        f.set(o, v);
    }

    static String memoire(String nom) throws Exception {
        System.gc();
        Runtime r = Runtime.getRuntime();
        long rss = -1;
        Path etat = Path.of("/proc/self/status");
        if (Files.isReadable(etat)) {
            for (String l : Files.readAllLines(etat)) if (l.startsWith("VmRSS:")) rss = Long.parseLong(l.replaceAll("\\D", "")) / 1024;
        }
        Method m = Class.forName("fr.heraliz.carte.client.Fond").getDeclaredMethod("octets");
        m.setAccessible(true);
        return String.format(Locale.ROOT, "memoire %s : java %d Mo, programme %d Mo, fond de la carte %.1f Mo", nom, (r.totalMemory() - r.freeMemory()) >> 20, rss,
                (long) m.invoke(null) / 1048576.0);
    }
}
