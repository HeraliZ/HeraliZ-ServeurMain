package fr.heraliz.vehicules.client;

import fr.heraliz.vehicules.HeralizVehicules;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;

import java.lang.reflect.Field;
import java.lang.reflect.Method;
import java.util.List;
import java.util.Map;

/**
 * ApricityUI (bibliothèque d'interface embarquée par le moteur des véhicules) ouvre une page pour ses messages de développeur (« Reloading... » au
 * chargement des textures) et ne la referme jamais : vide, ses deux fonds transparents, grands comme l'écran, étaient repeints à chaque image, chez tout
 * le monde et partout, même à pied (24/12, mesuré dans le vrai jeu : autant de points que le monde entier). Retirée dès qu'elle n'a plus de message ; la
 * bibliothèque la recrée toute seule au suivant. Même image.
 */
final class PageVide {
    private static final String PAGE = "devtools/toast.html";
    private static Method pages, retirer;
    private static Map<?, ?> messages;
    private static boolean enPanne;
    private static int horloge;

    private PageVide() {
    }

    static void init() {
        MinecraftForge.EVENT_BUS.addListener(PageVide::tick);
    }

    private static void tick(TickEvent.ClientTickEvent e) {
        if (enPanne || e.phase != TickEvent.Phase.END || ++horloge % 20 != 0) return;
        try {
            if (messages == null) {
                Class<?> page = Class.forName("com.sighs.apricityui.init.Document");
                pages = page.getMethod("get", String.class);
                retirer = page.getMethod("remove", String.class);
                Field actifs = Class.forName("com.sighs.apricityui.ui.ToastManager").getDeclaredField("ACTIVE");
                actifs.setAccessible(true);
                messages = (Map<?, ?>) actifs.get(null);
            }
            if (messages.isEmpty() && !((List<?>) pages.invoke(null, PAGE)).isEmpty()) retirer.invoke(null, PAGE);
        } catch (ReflectiveOperationException | RuntimeException | LinkageError ex) {
            enPanne = true;
            HeralizVehicules.LOG.warn("[vehicules] page vide d'ApricityUI laissée en place : tout l'écran repeint deux fois de trop à chaque image", ex);
        }
    }
}
