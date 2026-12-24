package fr.heraliz.vehicules.client;

import fr.heraliz.noyau.AffichageConfig;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.client.gui.overlay.VanillaGuiOverlay;

/**
 * Vie, faim, armure et air restent à l'écran à bord d'un véhicule (24/12) : un conducteur doit voir qu'il perd de la vie. Limitless Vehicle les cache avec la
 * barre d'objets et le viseur, qui eux ne servent à rien à bord ({@code JaugesABordMixin}). Rien d'autre ne change : une cinématique ou une machine du casino
 * qui cache l'interface les cache toujours. Retour à avant : {@code jauges_a_bord} de heraliz_affichage-server.toml.
 */
public final class JaugesABord {
    /** Faux : cachées, comme avant (HeraliZ Capture compare les deux). */
    static boolean actives = true;

    private JaugesABord() {
    }

    /** Ce calque de Minecraft doit-il rester à bord ? */
    public static boolean garder(ResourceLocation calque) {
        return actives && AffichageConfig.jaugesABord && (calque.equals(VanillaGuiOverlay.PLAYER_HEALTH.id()) || calque.equals(VanillaGuiOverlay.FOOD_LEVEL.id())
                || calque.equals(VanillaGuiOverlay.ARMOR_LEVEL.id()) || calque.equals(VanillaGuiOverlay.AIR_LEVEL.id()));
    }
}
