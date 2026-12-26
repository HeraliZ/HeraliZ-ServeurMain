package fr.heraliz.crac.build.client;

import com.mojang.blaze3d.systems.RenderSystem;
import java.util.HashMap;
import java.util.Map;
import fr.heraliz.crac.build.model.PieceKind;
import fr.heraliz.crac.build.model.Tier;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;

/**
 * GUI icons of pieces ({@code textures/gui/pieces/<kind>.png}) and tiers ({@code textures/gui/tiers/<tier>.png}), of any size
 * (drawn from 0 to 1). Callers fall back to text when an icon is missing.
 * <p>23/12 : lues en lissé, elles sont toujours montrées à une taille qui n'est pas la leur (au point près : traits en escalier,
 * ou qui sautent une ligne quand l'image est réduite).
 */
@OnlyIn(Dist.CLIENT)
public final class BuildIcons {
    private static final Map<ResourceLocation, Boolean> PRESENT = new HashMap<>();

    private BuildIcons() {
    }

    public static ResourceLocation piece(PieceKind kind) {
        return new ResourceLocation("crac", "textures/gui/pieces/" + kind.id + ".png");
    }

    public static ResourceLocation tier(Tier tier) {
        return new ResourceLocation("crac", "textures/gui/tiers/" + tier.id + ".png");
    }

    public static boolean has(ResourceLocation tex) {
        return PRESENT.computeIfAbsent(tex, t -> {
            boolean la = Minecraft.getInstance().getResourceManager().getResource(t).isPresent();
            if (la) {
                Minecraft.getInstance().getTextureManager().getTexture(t).setFilter(true, false);
            }
            return la;
        });
    }

    /** Resource packs changed. */
    public static void reset() {
        PRESENT.clear();
    }

    /** Draws the icon in a size x size square; false (nothing drawn) when the texture does not exist. */
    public static boolean draw(GuiGraphics g, ResourceLocation tex, int x, int y, int size) {
        if (!has(tex)) {
            return false;
        }
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        g.blit(tex, x, y, size, size, 0.0F, 0.0F, 64, 64, 64, 64);
        RenderSystem.disableBlend();
        return true;
    }

    /** Same at a free position and size (wheels drawn on the screens' canvas), with an opacity from 0 to 1. */
    public static boolean draw(GuiGraphics g, ResourceLocation tex, float x, float y, float size, float alpha) {
        if (!has(tex)) {
            return false;
        }
        RenderSystem.enableBlend();
        RenderSystem.defaultBlendFunc();
        g.setColor(1.0F, 1.0F, 1.0F, alpha);
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().scale(size / 64.0F, size / 64.0F, 1.0F);
        g.blit(tex, 0, 0, 0.0F, 0.0F, 64, 64, 64, 64);
        g.pose().popPose();
        g.setColor(1.0F, 1.0F, 1.0F, 1.0F);
        RenderSystem.disableBlend();
        return true;
    }
}
