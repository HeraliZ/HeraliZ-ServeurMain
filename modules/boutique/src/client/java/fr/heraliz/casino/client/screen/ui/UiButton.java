package fr.heraliz.casino.client.screen.ui;

import fr.heraliz.casino.client.render.scene.UiAtlas;
import fr.heraliz.noyau.client.kit.Anim;
import fr.heraliz.noyau.client.kit.Formes;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.client.gui.narration.NarrationElementOutput;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;

import java.util.function.BooleanSupplier;
import java.util.function.Consumer;
import java.util.function.Supplier;

/**
 * Bouton du casino : libelle, icone, couleur, etat "choisi". Dessin des machines ({@link #renderMachine}) ou, pour la tablette du
 * directeur, style des ecrans du staff ({@link #renderClan}).
 */
public class UiButton extends AbstractButton {
    private final Consumer<UiButton> action;
    public int style;
    public boolean round;
    public boolean selected;
    public float textScale = 1f;
    public boolean bold = true;
    public Supplier<Component> label;
    public ItemStack icon = ItemStack.EMPTY;
    public BooleanSupplier enabledWhen;
    public Supplier<Component> tooltip;
    /** Couleur du texte imposee (sinon celle du style). */
    public int textColor = -1;
    /** Pastille de couleur a gauche du libelle (-1 = aucune). */
    public int swatch = -1;
    /** Icone tracee au milieu du bouton, a la place du libelle ({@link UiIcons}), -1 = aucune. */
    public int icone = -1;
    /** Couleurs pleines des choix de jeu, dans l'ordre des styles de {@link UiAtlas} (or, vert, rouge, bleu, sombre, violet, gris). */
    private static final int[] PLEINS = {Pinceau.OR_BAS, 0x2F9E57, 0xC8403C, 0x3A78D6, 0x3A3444, 0x8450D8, 0x4A4652};
    /** Libelle prepare : refait a chaque tick ({@link #refresh}), pas a chaque image. */
    private String texte;

    public UiButton(int w, int h, Component label, int style, Consumer<UiButton> action) {
        super(0, 0, w, h, label);
        this.style = style;
        this.action = action;
        this.label = () -> label;
    }

    public UiButton label(Supplier<Component> l) {
        this.label = l;
        return this;
    }

    public UiButton when(BooleanSupplier c) {
        this.enabledWhen = c;
        return this;
    }

    public UiButton tip(Supplier<Component> t) {
        this.tooltip = t;
        return this;
    }

    public UiButton scale(float k) {
        this.textScale = k;
        return this;
    }

    public UiButton icon(ItemStack s) {
        this.icon = s;
        return this;
    }

    public UiButton round() {
        this.round = true;
        return this;
    }

    public UiButton color(int rgb) {
        this.textColor = rgb;
        return this;
    }

    public UiButton swatch(int rgb) {
        this.swatch = rgb;
        return this;
    }

    public UiButton icone(int i) {
        this.icone = i;
        return this;
    }

    /** Une fois par tick, et apres chaque clic : bouton allume ou eteint, libelle a jour. */
    public void refresh() {
        if (enabledWhen != null) this.active = enabledWhen.getAsBoolean();
        Component c = label.get();
        texte = c == null ? "" : c.getString();
    }

    public String texte() {
        if (texte == null) {
            Component c = label.get();
            texte = c == null ? "" : c.getString();
        }
        return texte;
    }

    /** Taille et place dans la barre de jeu. */
    public void poser(int x, int y, int w, int h) {
        setX(x);
        setY(y);
        this.width = w;
        this.height = h;
    }

    /** Le libelle du moment (narrateur, essais automatiques), meme quand il change en cours de partie. */
    @Override
    public Component getMessage() {
        Component c = label == null ? null : label.get();
        return c == null ? super.getMessage() : c;
    }

    @Override
    public void onPress() {
        action.accept(this);
    }

    @Override
    protected void renderWidget(GuiGraphics g, int mouseX, int mouseY, float partial) {
        if (UiKit.clan) renderClan(g);
        else renderMachine(g);
    }

    /** Eclairage du survol, de 0 a 1 : il suit la souris en douceur, au meme rythme a 30 et a 240 images par seconde. */
    private float chaud;
    private long vuA;

    private float chaleur() {
        long t = Util.getMillis();
        float dt = Math.min(0.1f, (t - vuA) / 1000f);
        vuA = t;
        boolean dessus = active && (isHovered() || isFocused() && Minecraft.getInstance().getLastInputType().isKeyboard());
        chaud = Anim.lisser(chaud, dessus ? 1 : 0, dt, 18f);
        return chaud < 0.004f ? 0 : chaud;
    }

    /** Bouton plein (l'action du moment, un choix de jeu) ; sinon en contour. */
    public boolean plein() {
        return !round && style != UiAtlas.DARK && style != UiAtlas.GREY;
    }

    /** Largeur qu'il faut au libelle dans sa plus grande police, marges comprises. */
    public int largeurVoulue(int marge) {
        Police p = (plein() ? Police.ACTIONS : Police.BOUTON)[0];
        return (int) Math.ceil(p.largeur(texte()) + (icon.isEmpty() ? 0 : 14) + (swatch >= 0 ? 9 : 0)) + 2 * marge;
    }

    /**
     * Machines de jeu (24/12) : l'action du moment en or plein, les choix de jeu en couleur pleine, le reste en contour fin ;
     * survol qui s'eclaire en douceur ; eteint, le bouton reste lisible.
     */
    private void renderMachine(GuiGraphics g) {
        int x = getX(), y = getY(), w = width, h = height;
        float k = chaleur(), px = Formes.pixel();
        if (round) {
            boolean vif = selected || k > 0;
            Pinceau.rect(g, x, y, x + w, y + h, selected ? Pinceau.a(Pinceau.OR, 44 + 24 * k) : Pinceau.a(0xFFFFFF, 14 + 18 * k));
            Pinceau.bord(g, x, y, w, h, px, Pinceau.a(vif ? Pinceau.mix(Pinceau.BORD, Pinceau.OR, selected ? 1 : k) : Pinceau.BORD, 255));
            int c = textColor >= 0 ? textColor : Pinceau.mix(0xD5D9E1, 0xFFFFFF, selected ? 1 : k);
            if (icone >= 0) UiIcons.draw(g, icone, x + w / 2f, y + h / 2f, Math.min(12, h * 0.62f), Pinceau.a(c, 255));
            return;
        }
        String s = texte();
        boolean plein = plein(), actif = active || selected;
        int c;
        if (plein && actif) {
            boolean or = style == UiAtlas.GOLD;
            int base = or ? Pinceau.OR_BAS : PLEINS[style], haut = or ? Pinceau.OR_HAUT : Pinceau.mix(base, 0xFFFFFF, 0.2f);
            Pinceau.voile(g, x - 7, y - 6, x + w + 7, y + h + 6, 9, base, Math.round(46 + 44 * k));
            Pinceau.degradeV(g, x, y, x + w, y + h, Pinceau.a(Pinceau.mix(haut, 0xFFFFFF, 0.28f * k), 255), Pinceau.a(Pinceau.mix(base, 0xFFFFFF, 0.18f * k), 255));
            Pinceau.rect(g, x, y, x + w, y + 2 * px, Pinceau.a(0xFFFFFF, 130));
            Pinceau.rect(g, x, y + h - 1, x + w, y + h, Pinceau.a(0, 64));
            c = or ? Pinceau.ENCRE : 0xFFFFFF;
        } else {
            Pinceau.rect(g, x, y, x + w, y + h, selected ? Pinceau.a(Pinceau.OR, 48 + 20 * k) : Pinceau.a(0xFFFFFF, actif ? 14 + 18 * k : 7));
            Pinceau.bord(g, x, y, w, h, selected ? 2 * px : px, Pinceau.a(selected ? Pinceau.OR : actif ? Pinceau.mix(Pinceau.BORD, Pinceau.OR, k) : Pinceau.LIGNE, 255));
            c = !actif ? Pinceau.PALE : textColor >= 0 ? textColor : Pinceau.mix(Pinceau.TEXTE, 0xFFFFFF, selected ? 1 : k);
        }
        if (icone >= 0) {
            UiIcons.draw(g, icone, x + w / 2f, y + h / 2f, Math.min(12, h * 0.62f), Pinceau.a(c, 255));
            return;
        }
        if (s.isEmpty() && icon.isEmpty()) return;
        float iw = icon.isEmpty() ? 0 : 15, sw = swatch >= 0 ? 9 : 0, max = w - 6 - iw - sw;
        Police p = Police.choisir(plein ? Police.ACTIONS : Police.BOUTON, s, max);
        s = p.tenir(s, max);
        float sx = x + (w - p.largeur(s) - iw - sw) / 2f, cy = y + h / 2f;
        if (sw > 0) {
            Pinceau.rect(g, sx, cy - 3, sx + 6, cy + 3, Pinceau.a(swatch, actif ? 255 : 110));
            Pinceau.rect(g, sx, cy - 3, sx + 6, cy - 3 + px, Pinceau.a(0xFFFFFF, actif ? 110 : 40));
            sx += sw;
        }
        if (iw > 0) {
            g.flush();
            g.pose().pushPose();
            g.pose().translate(sx - 1, cy - 6.5f, 0);
            g.pose().scale(0.8125f, 0.8125f, 1);
            g.renderItem(icon, 0, 0);
            g.pose().popPose();
            sx += iw;
        }
        Pinceau.texte(g, s, sx, cy, p, Pinceau.a(c, 255), Pinceau.GAUCHE);
    }

    /**
     * Style des interfaces HeraliZ (ecrans d'administration) : contour fin, survol a l'accent, choisi = teinte d'accent
     * et filet dessous, bouton or = bouton principal (dore) ; la couleur propre d'une entree devient une petite pastille.
     */
    private void renderClan(GuiGraphics g) {
        int x = getX(), y = getY(), w = width, h = height;
        boolean hover = isHoveredOrFocused() && active;
        int accent = fr.heraliz.casino.client.screen.kit.Ui.accent();
        boolean primary = style == UiAtlas.GOLD;
        int teinte = primary ? fr.heraliz.casino.client.screen.kit.Ui.OR : accent;
        int fill, edge;
        if (!active && !selected) {
            fill = 0x0AFFFFFF;
            edge = 0x14FFFFFF;
        } else if (selected) {
            fill = fr.heraliz.casino.client.screen.kit.Ui.argb(accent, hover ? 50 : 34);
            edge = fr.heraliz.casino.client.screen.kit.Ui.argb(accent, 140);
        } else if (primary) {
            fill = fr.heraliz.casino.client.screen.kit.Ui.argb(teinte, hover ? 96 : 46);
            edge = fr.heraliz.casino.client.screen.kit.Ui.argb(fr.heraliz.casino.client.screen.kit.Ui.mix(teinte, 0xFFFFFF, hover ? 0.3f : 0f), hover ? 255 : 185);
        } else {
            fill = hover ? 0x16FFFFFF : 0x08FFFFFF;
            edge = hover ? fr.heraliz.casino.client.screen.kit.Ui.argb(accent, 220) : 0x24FFFFFF;
        }
        Component text = label.get();
        // entree de liste (couleur propre = machine) : ligne sans contour, barre d'accent a gauche quand elle est choisie
        boolean row = textColor >= 0 && !primary;
        if (row) {
            fr.heraliz.casino.client.screen.kit.Ui.soft(g, x, y, w, h, selected ? fr.heraliz.casino.client.screen.kit.Ui.argb(accent, hover ? 44 : 30)
                    : hover ? 0x14FFFFFF : 0x06FFFFFF);
            if (selected) g.fill(x, y + 2, x + 2, y + h - 2, fr.heraliz.casino.client.screen.kit.Ui.argb(accent, 255));
        } else {
            fr.heraliz.casino.client.screen.kit.Ui.soft(g, x, y, w, h, fill);
            fr.heraliz.casino.client.screen.kit.Ui.softOutline(g, x + 1, y + 1, w - 2, h - 2, edge);
            if (selected) g.fill(x + 3, y + h - 2, x + w - 3, y + h - 1, fr.heraliz.casino.client.screen.kit.Ui.argb(accent, 230));
        }
        if (text == null) return;
        int color = !active && !selected ? 0x7E8591 : selected || hover || primary ? 0xFFFFFF : 0xC9CDD6;
        int iconW = icon.isEmpty() ? 0 : 13;
        int swW = textColor >= 0 || swatch >= 0 ? 8 : 0;
        float maxText = w - 8 - iconW - swW;
        float tw = Math.min(maxText, UiKit.largeur(text, bold || primary, textScale));
        float sx = row ? x + 8 : x + (w - (tw + iconW + swW)) / 2f;
        if (swW > 0) {
            int rgb = swatch >= 0 ? swatch : textColor;
            int dy = y + h / 2 - 2;
            g.fill((int) sx + 1, dy, (int) sx + 4, dy + 5, 0xFF000000 | rgb);
            g.fill((int) sx, dy + 1, (int) sx + 5, dy + 4, 0xFF000000 | rgb);
            sx += swW;
        }
        if (iconW > 0) {
            g.pose().pushPose();
            g.pose().translate(sx - 1, y + (h - 12) / 2f, 0);
            g.pose().scale(0.75f, 0.75f, 1);
            g.renderItem(icon, 0, 0);
            g.pose().popPose();
            sx += iconW;
        }
        UiKit.net(g, text, bold || primary, sx, y + h / 2f, maxText, color, textScale, -1);
    }

    @Override
    protected void updateWidgetNarration(NarrationElementOutput out) {
        defaultButtonNarrationText(out);
    }
}
