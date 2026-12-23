package fr.heraliz.usure.client.ecran;

import fr.heraliz.usure.ClientConfig;
import fr.heraliz.usure.client.kit.Echelle;
import fr.heraliz.usure.client.kit.SonsUi;
import fr.heraliz.usure.client.kit.Ui;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import org.lwjgl.glfw.GLFW;

import java.util.List;

/**
 * Reglages du joueur (liste des mods, bouton « Config ») : petit indicateur de l'arme en main, en bas a droite.
 * 18/11 (moins de texte, demande du proprietaire) : plus de sous-titre ; la precision de la ligne (l'alerte « ruinee »
 * reste toujours) passe dans une infobulle, au survol du libelle.
 * 23/12 : panneau a la taille de son unique reglage, titre et croix communs ; plus de bouton « Termine » (la croix ou Echap).
 */
public class EcranReglages extends Screen {
    private final Screen parent;
    private static final int LIGNE = 24;
    private int px, py, pw, ph;

    public EcranReglages(Screen parent) {
        super(Component.translatable("heraliz_usure.reglages.titre"));
        this.parent = parent;
    }

    private static String t(String cle) {
        return Component.translatable(cle).getString();
    }

    @Override
    protected void init() {
        Echelle.forcer(this);
        pw = Math.min(480, width - 24); // segments de 72 : les choix russes y tiennent
        ph = 38 + LIGNE + 14;
        px = (width - pw) / 2;
        py = (height - ph) / 2;
        int cw = pw - 2 * Ui.MARGE;
        String[] modes = {t("heraliz_usure.reglages.hud.toujours"), t("heraliz_usure.reglages.hud.si_usee"), t("heraliz_usure.reglages.hud.jamais")};
        addRenderableWidget(new Segments(px + Ui.MARGE + cw / 2, py + 38 + (LIGNE - 16) / 2, cw / 2 - 6, 16, modes, () -> ClientConfig.HUD.get().ordinal(), i -> {
            ClientConfig.HUD.set(ClientConfig.ModeHud.values()[i]);
            ClientConfig.SPEC.save();
        }));
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        Cadre.panneau(g, font, width, height, px, py, pw, ph, title.getString(), null);
        Cadre.croix(g, font, px, py, pw, mouseX, mouseY);
        int x = px + Ui.MARGE, cw = pw - 2 * Ui.MARGE;
        ligne(g, x, py + 38, cw, "heraliz_usure.reglages.hud", mouseX, mouseY);
        super.render(g, mouseX, mouseY, partialTick);
        if (Cadre.dedans(mouseX, mouseY, x, py + 38, cw / 2, LIGNE)) {
            Ui.tooltip(g, font, List.of(Ui.lit(t("heraliz_usure.reglages.hud.aide"), Ui.FONT)), mouseX, mouseY, Ui.accent());
        }
    }

    /** Ligne de reglage : libelle seul, centre dans sa hauteur (sa precision est dans l'infobulle). */
    private void ligne(GuiGraphics g, int x, int y, int w, String cle, int mx, int my) {
        Cadre.ligne(g, x, y, w, LIGNE, Cadre.dedans(mx, my, x, y, w, LIGNE));
        g.drawString(font, Ui.lit(Ui.ellipsis(font, t(cle), Ui.FONT, w / 2 - 16), Ui.FONT), x + 9, y + 8, Ui.argb(Ui.TEXT, 255), false);
    }

    @Override
    public boolean mouseClicked(double mx, double my, int bouton) {
        if (bouton == GLFW.GLFW_MOUSE_BUTTON_LEFT && Cadre.surCroix(mx, my, px, py, pw)) {
            SonsUi.clic(0.6F);
            onClose();
            return true;
        }
        return super.mouseClicked(mx, my, bouton);
    }

    @Override
    public void onClose() {
        if (minecraft != null) minecraft.setScreen(parent);
    }

    @Override
    public void removed() {
        Echelle.restaurer();
        super.removed();
    }
}
