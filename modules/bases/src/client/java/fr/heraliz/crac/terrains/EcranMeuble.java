package fr.heraliz.crac.terrains;

import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.crac.client.kit.SonsUi;
import fr.heraliz.crac.client.kit.Textes;
import fr.heraliz.noyau.client.kit.EcranConteneurVerre;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.Palette;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.world.entity.player.Inventory;

/** Un meuble de terrain ouvert : comme les coffres, avec une page par 54 cases (« 1 / 3 », flèches ou molette). */
public class EcranMeuble extends EcranConteneurVerre<MeubleMenu> {
    private static final float T = 14;

    public EcranMeuble(MeubleMenu menu, Inventory inv, Component titre) {
        super(menu, inv, titre, menu.article().colonnes(), menu.article().lignes());
    }

    /** Coin gauche des deux flèches, à droite du titre. */
    private float fleche(int b) {
        return this.leftPos + this.imageWidth - MARGE - (b == MeubleMenu.APRES ? T : 2 * T + 28);
    }

    private boolean sur(double mx, double my, int b) {
        float x = this.fleche(b), y = this.topPos + TITRE_CY - T / 2;
        return mx >= x && mx < x + T && my >= y && my < y + T;
    }

    @Override
    protected void apresNom(GuiGraphics g, float x, float cy) {
        int n = this.menu.pages(), p = this.menu.page();
        if (n < 2) {
            return;
        }
        VertexConsumer vc = Formes.tampon(g);
        for (int b = 0; b < 2; b++) {
            boolean possible = b == MeubleMenu.APRES ? p < n - 1 : p > 0;
            float fx = this.fleche(b);
            Formes.rect(vc, g.pose().last().pose(), fx, cy - T / 2, fx + T, cy + T / 2, Palette.argb(0xFFFFFF, possible ? 24 : 8));
        }
        g.flush();
        float milieu = this.leftPos + this.imageWidth - MARGE - T - 14;
        Textes.ecrire(g, Textes.GRAS_9, "‹", this.fleche(MeubleMenu.AVANT) + T / 2, cy, Palette.argb(p > 0 ? 0xFFFFFF : Palette.TRES_ATTENUE, 255), Textes.CENTRE);
        Textes.ecrire(g, Textes.GRAS_9, "›", this.fleche(MeubleMenu.APRES) + T / 2, cy, Palette.argb(p < n - 1 ? 0xFFFFFF : Palette.TRES_ATTENUE, 255), Textes.CENTRE);
        Textes.ecrire(g, Textes.GRAS_7, p + 1 + " / " + n, milieu, cy, Palette.argb(Palette.TEXTE, 255), Textes.CENTRE);
        g.flush();
    }

    private boolean tourner(int b) {
        int p = this.menu.page() + (b == MeubleMenu.APRES ? 1 : -1);
        if (p < 0 || p >= this.menu.pages() || this.minecraft.gameMode == null) {
            return false;
        }
        SonsUi.clic(0.6F);
        this.minecraft.gameMode.handleInventoryButtonClick(this.menu.containerId, b);   // le serveur montre la page
        return true;
    }

    @Override
    public boolean mouseClicked(double mx, double my, int bouton) {
        for (int b = 0; b < 2 && bouton == 0 && this.menu.pages() > 1; b++) {
            if (this.sur(mx, my, b)) {
                this.tourner(b);
                return true;
            }
        }
        return super.mouseClicked(mx, my, bouton);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double delta) {
        return this.menu.pages() > 1 && delta != 0 ? this.tourner(delta < 0 ? MeubleMenu.APRES : MeubleMenu.AVANT) : super.mouseScrolled(mx, my, delta);
    }
}
