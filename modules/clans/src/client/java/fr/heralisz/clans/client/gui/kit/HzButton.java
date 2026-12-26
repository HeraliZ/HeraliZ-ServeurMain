package fr.heralisz.clans.client.gui.kit;

import fr.heralisz.clans.registry.Sons;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.AbstractButton;
import net.minecraft.client.gui.narration.NarrationElementOutput;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.client.sounds.SoundManager;
import net.minecraft.network.chat.Component;

/**
 * Bouton sobre (repris des caisses) : texte en capitales espacees, filet fin qui prend la couleur d'accent au survol.
 * Styles : contour (defaut), principal (teinte d'accent), pastille (petite etiquette coloree), lien (texte seul).
 * Son de clic maison (ui_clic) a la place du son vanilla.
 */
public class HzButton extends AbstractButton {
    public enum Look { OUTLINE, PRIMARY, PILL, LINK }

    private final Runnable action;
    private int accent;
    private Look look = Look.OUTLINE;
    private boolean danger;
    /** Pictogramme a gauche du libelle (fr.heraliz.noyau.client.kit.Pictogrammes), -1 : aucun. */
    private int picto = -1;

    public HzButton(int x, int y, int w, int h, Component label, int accent, Runnable action) {
        super(x, y, w, h, label);
        this.accent = accent & 0xFFFFFF;
        this.action = action;
    }

    public HzButton look(Look look) {
        this.look = look;
        return this;
    }

    public HzButton accent(int rgb) {
        this.accent = rgb & 0xFFFFFF;
        return this;
    }

    /** Pictogramme dessine a gauche du libelle. */
    public HzButton picto(int p) {
        this.picto = p;
        return this;
    }

    /** Lien ou contour en rouge (actions dangereuses). */
    public HzButton danger() {
        this.danger = true;
        this.accent = Ui.DANGER;
        return this;
    }

    public void setBounds(int x, int y, int w, int h) {
        setX(x);
        setY(y);
        setWidth(w);
        height = h;
    }

    @Override
    public void onPress() {
        eclat = 1f;
        action.run();
    }

    @Override
    public void playDownSound(SoundManager sounds) {
        if (Sons.UI_CLIC.isPresent()) sounds.play(SimpleSoundInstance.forUI(Sons.UI_CLIC.get(), 0.6F));
    }

    /** Survol (0 à 1) et éclat du clic, en temps réel : même rythme à 30 ou 240 images par seconde, rien d'alloué. */
    private float survol, eclat;
    private long vu;

    private float survoler(boolean dessus) {
        long m = net.minecraft.Util.getMillis();
        float dt = vu == 0 ? 1f : Math.min(0.1f, (m - vu) / 1000f), cible = dessus ? 1f : 0f;
        vu = m;
        survol += (cible - survol) * (1f - (float) Math.exp(-16f * dt));
        if (Math.abs(survol - cible) < 0.01f) survol = cible;
        eclat = Math.max(0f, eclat - dt * 5f);
        return survol;
    }

    @Override
    protected void renderWidget(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        int x = getX(), y = getY(), w = getWidth(), h = getHeight();
        boolean hover = active && isHovered;
        float k = survoler(hover);
        Font font = Minecraft.getInstance().font;
        String label = getMessage().getString();
        switch (look) {
            case LINK -> {
                int base = danger ? Ui.DANGER : Ui.MUTED;
                int c = Ui.argb(!active ? Ui.FAINT : Ui.mix(base, danger ? Ui.mix(Ui.DANGER, 0xFFFFFF, 0.3f) : Ui.TEXT, k), 255);
                Ui.spaced(g, font, label, Ui.SMALL, x, y + (h - 6) / 2f, c, 0.8f);
                float tw = Ui.spacedWidth(font, label.toUpperCase(java.util.Locale.ROOT), Ui.SMALL, 0.8f);
                if (k > 0f) g.fill(x, y + h - 1, x + Math.round(tw * k), y + h, Ui.argb(accent, 160));
            }
            case PILL -> {
                Ui.soft(g, x, y, w, h, Ui.argb(accent, (int) (26 + 18 * k)));
                Ui.softOutline(g, x + 1, y + 1, w - 2, h - 2, Ui.argb(accent, (int) (70 + 80 * k)));
                int c = Ui.argb(Ui.mix(accent, 0xFFFFFF, 0.25f), 255);
                Ui.spacedCentered(g, font, label, Ui.SMALL, x + w / 2f, y + h / 2f - Ui.milieu(9f), c, 0.6f);
            }
            default -> {
                int fill, edge, text;
                if (!active) {
                    // eteint mais lisible (23/12 : « presque invisibles ») : on voit ce qu'il fera
                    fill = Ui.argb(0xFFFFFF, 5);
                    edge = Ui.argb(look == Look.PRIMARY ? accent : 0xFFFFFF, look == Look.PRIMARY ? 70 : 34);
                    text = Ui.argb(Ui.MUTED, 190);
                } else if (look == Look.PRIMARY) {
                    fill = Ui.argb(accent, (int) (46 + 50 * k));
                    edge = Ui.argb(Ui.mix(accent, 0xFFFFFF, 0.3f * k), (int) (185 + 70 * k));
                    text = 0xFFFFFFFF;
                } else {
                    fill = Ui.argb(0xFFFFFF, (int) (9 + 14 * k));
                    edge = Ui.argb(Ui.mix(0xFFFFFF, accent, k), (int) (52 + 178 * k));
                    text = Ui.argb(Ui.mix(Ui.TEXT, 0xFFFFFF, k), (int) (235 + 20 * k));
                }
                Ui.soft(g, x, y, w, h, fill);
                Ui.softOutline(g, x + 1, y + 1, w - 2, h - 2, edge);
                if (active && look == Look.PRIMARY) g.fill(x + 2, y + 1, x + w - 2, y + 2, Ui.argb(Ui.mix(accent, 0xFFFFFF, 0.5f), (int) (50 + 60 * k)));
                if (eclat > 0f) Ui.soft(g, x, y, w, h, Ui.argb(0xFFFFFF, (int) (46 * eclat)));
                // libelle (et son pictogramme) centres ensemble ; trop long : espacement resserre, puis coupe avec « … »
                int dispo = w - 12 - (picto >= 0 ? 14 : 0);
                float esp = Ui.spacingFit(font, label, Ui.BOLD, 1.2f, 0.2f, dispo);
                String l = Ui.spacedEllipsis(font, label, Ui.BOLD, esp, dispo);
                float tw = Ui.spacedWidth(font, l, Ui.BOLD, esp), lx = x + (w - tw + (picto >= 0 ? 14 : 0)) / 2f;
                if (picto >= 0) fr.heraliz.noyau.client.kit.Pictogrammes.dessiner(g, picto, lx - 14, y + h / 2f - 5f, 10, text);
                Ui.spaced(g, font, l, Ui.BOLD, lx, y + h / 2f - Ui.milieu(11f), text, esp);
            }
        }
    }

    @Override
    protected void updateWidgetNarration(NarrationElementOutput out) {
        defaultButtonNarrationText(out);
    }
}
