package fr.heraliz.interfaces.client;

import fr.heraliz.interfaces.HeralizInterface;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.level.border.WorldBorder;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RenderGuiOverlayEvent;
import net.minecraftforge.client.gui.overlay.VanillaGuiOverlay;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Vignette de Minecraft (bords de l'écran assombris dans la pénombre), dessinée seulement quand elle change l'image. En plein jour elle vaut zéro partout,
 * mais repeignait tout l'écran à chaque image, dans tous les profils (Embeddium ne la coupe pas en graphismes rapides). 24/12, même image, un écran entier
 * de points en moins.
 */
@Mod.EventBusSubscriber(modid = HeralizInterface.MODID, value = Dist.CLIENT)
public final class VignetteUtile {
    /** En dessous, même un point blanc dans le coin le plus sombre ne perd pas un demi-ton sur 255. */
    private static final float INVISIBLE = 0.0019f;
    /** Faux : toujours dessinée, comme avant (essais de HeraliZ Capture). */
    private static boolean active = true;

    private VignetteUtile() {
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void calque(RenderGuiOverlayEvent.Pre e) {
        if (!active || e.getOverlay() != VanillaGuiOverlay.VIGNETTE.type()) return;
        Minecraft mc = Minecraft.getInstance();
        Entity vue = mc.getCameraEntity();
        if (mc.gui.vignetteBrightness < INVISIBLE && vue != null && !presDuBord(vue)) e.setCanceled(true);
    }

    /** Près de la bordure du monde, la vignette devient rouge : même règle que Minecraft. */
    private static boolean presDuBord(Entity vue) {
        WorldBorder b = vue.level().getWorldBorder();
        double alerte = Math.min(b.getLerpSpeed() * b.getWarningTime() * 1000.0, Math.abs(b.getLerpTarget() - b.getSize()));
        return b.getDistanceToBorder(vue) < Math.max(b.getWarningBlocks(), alerte);
    }
}
