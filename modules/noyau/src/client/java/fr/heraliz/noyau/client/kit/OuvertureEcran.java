package fr.heraliz.noyau.client.kit;

import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.Util;
import net.minecraft.client.gui.screens.Screen;
import net.minecraftforge.client.event.ScreenEvent;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.eventbus.api.EventPriority;

/**
 * Ouverture en fondu de nos écrans (23/12, demande du propriétaire : interfaces « smooth ») : {@value #DUREE_MS} ms, en temps
 * réel, seulement quand on vient du jeu (passer d'un onglet ou d'un de nos écrans à l'autre reste immédiat, sans clignoter,
 * même quand le serveur ferme le premier avant d'ouvrir le second : onglets de l'armoire de la base).
 * Jamais pour ce qui doit répondre tout de suite (roues, chat) ni pour les machines du casino (scène en 3D). Hors de ces
 * quelques images, un test et on sort.
 */
public final class OuvertureEcran {
    private OuvertureEcran() {
    }

    private static final int DUREE_MS = 130;
    /** Un de nos écrans fermé depuis moins longtemps que ça : le suivant en est la suite (deux ticks et l'aller du réseau). */
    private static final int SUITE_MS = 200;
    /** Début du fondu en cours, 0 sans fondu ; dernier de nos écrans fermé ; couleur du rendu changée pendant cette image. */
    private static long debut, fermeA = -SUITE_MS;
    private static boolean change;

    public static void enregistrer() {
        MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, false, ScreenEvent.Opening.class, e -> {
            Screen avant = e.getCurrentScreen(), apres = e.getNewScreen();
            long m = Util.getMillis();
            debut = apres != null && nous(apres) && (avant == null ? m - fermeA > SUITE_MS : !nous(avant)) ? m : 0;
        });
        MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, false, ScreenEvent.Closing.class, e -> {
            if (nous(e.getScreen())) fermeA = Util.getMillis();
        });
        MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGHEST, false, ScreenEvent.Render.Pre.class, e -> {
            if (debut == 0) return;
            float t = Anim.progression(debut, DUREE_MS);
            if (t >= 1f) {
                debut = 0;
                return;
            }
            change = true;
            RenderSystem.setShaderColor(1f, 1f, 1f, 0.12f + 0.88f * Anim.sortie(t));
        });
        MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, false, ScreenEvent.Render.Post.class, e -> {
            if (!change) return;
            change = false;
            RenderSystem.setShaderColor(1f, 1f, 1f, 1f);
        });
    }

    /** Un de nos écrans qui s'ouvre en fondu. */
    private static boolean nous(Screen s) {
        String n = s.getClass().getName();
        if (!n.startsWith("fr.heraliz.") && !n.startsWith("fr.heralisz.") && !n.startsWith("com.caracrea.")) return false;
        return !n.contains(".casino.") && !n.contains("Radial") && !n.contains("Roue") && !n.contains("Wheel") && !n.contains("Chat");
    }
}
