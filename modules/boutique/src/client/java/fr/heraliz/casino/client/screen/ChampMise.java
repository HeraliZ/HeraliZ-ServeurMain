package fr.heraliz.casino.client.screen;

import fr.heraliz.casino.client.screen.ui.Pinceau;
import fr.heraliz.casino.client.screen.ui.Police;
import fr.heraliz.casino.economy.Chips;
import fr.heraliz.grades.client.boutique.Trace;
import fr.heraliz.noyau.client.kit.Formes;
import net.minecraft.Util;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;

/**
 * Champ de la mise : la capsule et le nombre au milieu, groupe par milliers pendant la saisie, curseur fin. Le clavier est
 * celui du champ de Minecraft (chiffres, effacer, coller...) ; seul le dessin est le notre.
 */
final class ChampMise extends EditBox {
    private static final ResourceLocation[] CAPSULES = {image(1), image(5), image(10)};

    /** Mise hors limites ou au-dessus du solde : le nombre passe au rouge. */
    boolean refusee;
    /** Capsule montree : la plus grande que la mise contient. */
    int capsule;
    private String brut = "", groupe = "";

    ChampMise(Font f, int x, int y, int w, int h, Component nom) {
        super(f, x, y, w, h, nom);
        setBordered(false);
    }

    static ResourceLocation image(int valeur) {
        return new ResourceLocation("heralizcasino", "textures/item/jeton_" + valeur + ".png");
    }

    /** Un clic prend le clavier et met le curseur a la fin (le nombre est centre et groupe : pas de place a viser). */
    @Override
    public void onClick(double mx, double my) {
        moveCursorToEnd();
    }

    private String groupe() {
        String v = getValue();
        if (!v.equals(brut)) {
            brut = v;
            try {
                groupe = v.isEmpty() ? "" : Chips.format(Long.parseLong(v));
            } catch (NumberFormatException e) {
                groupe = v;
            }
        }
        return groupe;
    }

    /** Debut du texte jusqu'au curseur : les chiffres d'apres se comptent depuis la fin (les espaces ne comptent pas). */
    private int curseur(String s) {
        int apres = getValue().length() - getCursorPosition(), i = s.length();
        while (i > 0 && apres > 0) {
            i--;
            if (Character.isDigit(s.charAt(i))) apres--;
        }
        return i;
    }

    @Override
    public void renderWidget(GuiGraphics g, int mouseX, int mouseY, float partial) {
        if (!isVisible()) return;
        int x = getX(), y = getY(), w = getWidth(), h = getHeight();
        float px = Formes.pixel(), cy = y + h / 2f;
        boolean prend = isFocused();
        Pinceau.rect(g, x, y, x + w, y + h, Pinceau.a(0, prend ? 170 : 130));
        Pinceau.bord(g, x, y, w, h, prend ? 2 * px : px, Pinceau.a(prend ? Pinceau.OR : isHovered() ? Pinceau.GRIS : Pinceau.BORD, 255));
        String s = groupe();
        Police p = Police.MISE.largeur(s) <= w - 24 ? Police.MISE : Police.GRAS;
        float lw = p.largeur(s), tx = x + (w - lw - 14) / 2f + 14;
        if (prend && !getHighlighted().isEmpty()) Pinceau.rect(g, tx - 1.5f, cy - 5.5f, tx + lw + 1.5f, cy + 5.5f, Pinceau.a(Pinceau.OR, 80));
        Pinceau.texte(g, s, tx, cy, p, Pinceau.a(refusee ? Pinceau.ROUGE : 0xFFFFFF, 255), Pinceau.GAUCHE);
        if (prend && Util.getMillis() / 500 % 2 == 0) {
            float cx = tx + p.largeur(s.substring(0, curseur(s))) + 0.4f;
            Pinceau.rect(g, cx, cy - 5, cx + 2 * px, cy + 5, Pinceau.a(Pinceau.OR, 255));
        }
        Trace.image(g, CAPSULES[Math.max(0, Math.min(2, capsule))], tx - 14, cy - 5.5f, 11, 11, 1);
    }
}
