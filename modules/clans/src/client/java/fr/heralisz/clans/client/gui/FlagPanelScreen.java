package fr.heralisz.clans.client.gui;

import fr.heralisz.clans.client.gui.kit.BannerArt;
import fr.heralisz.clans.client.gui.kit.HzButton;
import fr.heralisz.clans.client.gui.kit.HzIcon;
import fr.heralisz.clans.client.gui.kit.Icons;
import fr.heralisz.clans.client.gui.kit.Ui;
import fr.heralisz.clans.model.EtatZone;
import fr.heralisz.clans.model.ZoneVue;
import fr.heralisz.clans.network.ClansNet;
import fr.heralisz.clans.network.Packets;
import fr.heralisz.clans.registry.Sons;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.List;

/**
 * Panneau du drapeau (clic droit sur le socle) : petit verre 260 x 150 a l'echelle du joueur (pas d'echelle forcee).
 * Nom de la zone, banniere + nom du proprietaire + « depuis 2 h 14 » (ou « Zone libre »), bonus de loot, bloc
 * RAVITAILLEMENT : bouton PRIMARY « LANCER LE SIGNAL » (membre avec la permission, disponible) ou « disponible dans
 * 1 h 03 » ; les non-membres voient l'information seule.
 */
public class FlagPanelScreen extends Screen {
    private static final int W = 260, H = 150;
    private final ZoneVue z;
    private int px, py;
    private boolean envoye;

    public FlagPanelScreen(ZoneVue zone) {
        super(Component.literal(zone.nom()));
        this.z = zone;
    }

    @Override
    protected void init() {
        px = (width - W) / 2;
        py = (height - H) / 2;
        addRenderableWidget(new HzIcon(px + W - 22, py + 8, Ui.CROIX, Icons.CROIX, Component.translatable("gui.fermer"), this::onClose));
        if (!z.libre() && z.membre() && z.peutLancer() && z.ravitaillementDansMs() <= 0 && !envoye) {
            addRenderableWidget(new HzButton(px + 16, py + H - 16 - 20, 132, 20, Component.translatable("zone.lancer_signal"), Ui.OR, () -> {
                envoye = true;
                Ui.son(Sons.UI_CLIC, 0.7f);
                if (minecraft != null && minecraft.getConnection() != null) ClansNet.toServer(new Packets.RavitaillementC2S(z.zoneId()));
                else fr.heralisz.clans.HeraliszClans.LOG.info("[clans] (hors ligne) signal demande pour {}", z.zoneId());
                onClose();
            }).look(HzButton.Look.PRIMARY));
        }
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        Ui.fondLeger(g, width, height);
        Ui.glass(g, px, py, W, H);
        int accent = Ui.vif(z.banniere());
        // titre
        String nom = Ui.ellipsis(font, z.nom(), Ui.TITRE, W - 60);
        Ui.titre(g, font, nom, px + 16, py + 9);
        if (z.etat() != EtatZone.NEUTRE && z.etat() != EtatZone.TENUE) {
            int tw = font.width(Ui.lit(nom, Ui.TITRE));
            Ui.chip(g, font, etatCourt(), px + 16 + tw + 8, py + 10, z.etat() == EtatZone.CONTESTE ? Ui.DANGER : Ui.AMBRE);
        }
        Ui.hairline(g, px + 8, px + W - 8, py + 28, 0xFFFFFF, 40, true, true);
        // proprietaire
        int y = py + 36;
        if (z.libre() || z.banniere() == null) {
            g.drawString(font, Ui.tr(Ui.BOLD, "zone.libre"), px + 16, y, Ui.argb(Ui.TEXT, 255), false);
            // aide coupee en lignes dans le panneau (trois au plus avant le bloc RAVITAILLEMENT)
            List<FormattedCharSequence> l = font.split(Ui.tr(Ui.SMALL, "gui.drapeau.libre_info"), W - 32);
            for (int i = 0; i < Math.min(3, l.size()); i++) g.drawString(font, l.get(i), px + 16, y + 12 + i * 10, Ui.argb(Ui.MUTED, 255), false);
        } else {
            BannerArt.draw(g, z.banniere(), px + 16, y - 2, 30, 40);
            int tx = px + 54;
            // « Votre clan » a la suite du nom et du tag (23/12 : sous les trois lignes, la pastille touchait le bonus de loot)
            String votre = Component.translatable("gui.drapeau.votre_clan").getString(), tag = "[" + z.proprioTag() + "]";
            int vw = z.membre() ? (int) Ui.spacedWidth(font, votre.toUpperCase(java.util.Locale.ROOT), Ui.SMALL, 0.6f) + 18 : 0, tagW = font.width(Ui.lit(tag, Ui.FONT));
            float nw = Ui.texte(g, font, Ui.ellipsis(font, z.proprioNom(), Ui.BOLD, W - 54 - 16 - tagW - 6 - vw), Ui.BOLD, tx, y + 5, Ui.TEXT);
            Ui.texte(g, font, tag, Ui.FONT, tx + nw + 6, y + 5, accent);
            if (vw > 0) Ui.chip(g, font, votre, Math.round(tx + nw + 6 + tagW + 8), y, accent);
            Ui.texte(g, font, Component.translatable("zone.depuis", Ui.duree(z.tenueDepuisMs())).getString(), Ui.SMALL, tx, y + 19, Ui.MUTED);
            Ui.texte(g, font, Component.translatable("zone.bonus_loot", z.lootBonus()).getString(), Ui.SMALL, tx, y + 32, Ui.OK);
        }
        // ravitaillement
        int ry = py + 90;
        Ui.section(g, font, Component.translatable("zone.ravitaillement").getString(), px + 16, ry, W - 32);
        int ly = py + H - 16 - 20 + 6;
        if (z.libre()) {
            g.drawString(font, Ui.tr(Ui.SMALL, "gui.drapeau.libre_ravito"), px + 16, ly, Ui.argb(Ui.MUTED, 255), false);
        } else if (!z.membre()) {
            g.drawString(font, Ui.tr(Ui.SMALL, "gui.drapeau.reserve"), px + 16, ly, Ui.argb(Ui.MUTED, 255), false);
        } else if (z.ravitaillementDansMs() > 0) {
            fr.heraliz.noyau.client.kit.Pictogrammes.dessiner(g, fr.heraliz.noyau.client.kit.Pictogrammes.HORLOGE, px + 16, ly - 2, 11, Ui.argb(Ui.AMBRE, 255));
            g.drawString(font, Ui.tr(Ui.FONT, "zone.disponible_dans", Ui.duree(z.ravitaillementDansMs())), px + 31, ly - 1, Ui.argb(Ui.TEXT, 255), false);
        } else if (!z.peutLancer()) {
            g.drawString(font, Ui.tr(Ui.SMALL, "gui.drapeau.sans_permission"), px + 16, ly, Ui.argb(Ui.MUTED, 255), false);
        } else if (envoye) {
            g.drawString(font, Ui.tr(Ui.SMALL, "gui.drapeau.signal_envoye"), px + 16, ly, Ui.argb(Ui.OK, 255), false);
        } else {
            // a droite du bouton : les deux textes coupes en lignes jusqu'au bord, centres sur le bouton (4 lignes au plus)
            List<FormattedCharSequence> l = new ArrayList<>(font.split(Ui.tr(Ui.SMALL, "gui.drapeau.signal_info"), W - 16 - 158));
            l.addAll(font.split(Ui.tr(Ui.SMALL, "gui.drapeau.signal_info2"), W - 16 - 158));
            int n = Math.min(4, l.size()), haut = ly + 4 - n * 9 / 2;
            for (int i = 0; i < n; i++) g.drawString(font, l.get(i), px + 158, haut + i * 9, Ui.argb(Ui.MUTED, 255), false);
        }
        super.render(g, mouseX, mouseY, partialTick);
    }

    private String etatCourt() {
        return switch (z.etat()) {
            case CAPTURE -> Component.translatable("gui.hud.capture_court").getString();
            case CONTESTE -> Component.translatable("gui.hud.conteste").getString();
            case DEFENSE -> Component.translatable("gui.hud.defense_court").getString();
            case PROTEGEE -> Component.translatable("gui.hud.protegee_court").getString();
            case LIMITE -> Component.translatable("gui.hud.limite").getString();
            case VERROUILLEE -> Component.translatable("gui.hud.verrouillee").getString();
            default -> "";
        };
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        if (key == GLFW.GLFW_KEY_ESCAPE) {
            onClose();
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }

    @Override
    public void onClose() {
        Ui.son(Sons.UI_FERMER, 0.6f);
        super.onClose();
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
