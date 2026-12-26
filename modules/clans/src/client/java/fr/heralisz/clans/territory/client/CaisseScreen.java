package fr.heralisz.clans.territory.client;

import fr.heralisz.clans.client.gui.kit.Ui;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.inventory.AbstractContainerScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.inventory.ChestMenu;
import net.minecraft.world.inventory.Slot;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;

/**
 * Ecran de la caisse de ravitaillement (menu ChestMenu 3 rangees, type heralisz_clans:caisse_ravitaillement) au style
 * du kit : fond en degrade, panneau verre, titre et croix de la charte (23/12), cases discretes ; aucun element vanilla.
 */
@OnlyIn(Dist.CLIENT)
public class CaisseScreen extends AbstractContainerScreen<ChestMenu> {
    /** HAUT : ce que le panneau depasse au-dessus des cases (titre et croix). */
    private static final int LARGEUR = 176, HAUTEUR = 168, HAUT = 12;

    public CaisseScreen(ChestMenu menu, Inventory inv, Component titre) {
        super(menu, inv, titre);
        this.imageWidth = LARGEUR;
        this.imageHeight = HAUTEUR;
        this.inventoryLabelY = HAUTEUR - 94;
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        renderBackground(g);
        super.render(g, mouseX, mouseY, partialTick);
        Ui.croix(g, font, croixX(), croixY(), Ui.surCroix(mouseX, mouseY, croixX(), croixY()));
        renderTooltip(g, mouseX, mouseY);
    }

    /** Croix de fermeture, a 8 des bords du panneau. */
    private int croixX() {
        return leftPos + imageWidth + 10 - 8 - Ui.CROIX;
    }

    private int croixY() {
        return topPos - HAUT + 8;
    }

    @Override
    public boolean mouseClicked(double mx, double my, int button) {
        if (button == 0 && Ui.surCroix(mx, my, croixX(), croixY())) {
            onClose();
            return true;
        }
        return super.mouseClicked(mx, my, button);
    }

    /** Le monde reste visible derriere un degrade (jamais un aplat). */
    @Override
    public void renderBackground(GuiGraphics g) {
        Ui.fond(g, width, height);
    }

    @Override
    protected void renderBg(GuiGraphics g, float partialTick, int mouseX, int mouseY) {
        Ui.glass(g, leftPos - 10, topPos - HAUT, imageWidth + 20, imageHeight + HAUT + 6);
        int accent = Ui.accent();
        // filet sous le titre et entre la caisse et l'inventaire
        Ui.hairline(g, leftPos + 2, leftPos + imageWidth - 2, topPos + 14, accent, 130, true, true);
        Ui.hairline(g, leftPos + 2, leftPos + imageWidth - 2, topPos + inventoryLabelY - 3, 0xFFFFFF, 22, true, true);
        for (Slot s : menu.slots) {
            boolean caisse = s.container != minecraft.player.getInventory();
            Ui.soft(g, leftPos + s.x - 1, topPos + s.y - 1, 18, 18, Ui.argb(caisse ? accent : 0xFFFFFF, caisse ? 26 : 12));
            Ui.softOutline(g, leftPos + s.x, topPos + s.y, 16, 16, Ui.argb(caisse ? accent : 0xFFFFFF, caisse ? 80 : 26));
        }
    }

    @Override
    protected void renderLabels(GuiGraphics g, int mouseX, int mouseY) {
        // titres tenus dans la largeur de la caisse, coupes avec « … »
        int large = imageWidth - 2;
        Ui.texte(g, font, Ui.ellipsis(font, title.getString(), Ui.TITRE, large - 20), Ui.TITRE, 1, 8 - HAUT + Ui.CROIX / 2f, Ui.TEXT);
        String inv = playerInventoryTitle.getString();
        float espInv = Ui.spacingFit(font, inv, Ui.SMALL, 1.2f, 0.5f, large);
        Ui.spaced(g, font, Ui.spacedEllipsis(font, inv, Ui.SMALL, espInv, large), Ui.SMALL, 1, inventoryLabelY, Ui.argb(Ui.MUTED, 255), espInv);
    }
}
