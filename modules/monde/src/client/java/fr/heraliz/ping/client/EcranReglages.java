package fr.heraliz.ping.client;

import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.noyau.client.kit.Anim;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.Palette;
import fr.heraliz.noyau.client.kit.PoliceHud;
import fr.heraliz.noyau.client.kit.TexteHud;
import fr.heraliz.noyau.client.kit.ToucheHud;
import fr.heraliz.ping.PingConfig;
import fr.heraliz.ping.PingType;
import fr.heraliz.ping.client.gui.kit.Echelle;
import fr.heraliz.ping.client.gui.kit.SonsUi;
import fr.heraliz.ping.client.gui.kit.Ui;
import fr.heraliz.ping.client.hud.Atlas;
import fr.heraliz.ping.client.hud.Lot;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.network.chat.Component;
import net.minecraft.util.Mth;
import net.minecraftforge.common.ForgeConfigSpec;
import org.joml.Matrix4f;

import javax.annotation.Nullable;

/**
 * Reglages des pings, au style des ecrans de clan (verre, DM Sans, canevas 640 x 360) : volume du son, taille des marqueurs,
 * pseudo des auteurs, fleches au bord de l'ecran, nombre de pings affiches ; les 6 types dessous. Ouvert depuis la liste des
 * mods (Config) ou par la touche « Reglages des pings ». Chaque changement s'applique tout de suite ; le fichier est ecrit a
 * la fermeture.
 * <p>23/12 (charte des interfaces) : titre et croix communs, la touche des pings dessinee a cote du titre, curseurs a glisser
 * (avant : boutons - et +) et interrupteurs comme dans les reglages de la voix ; plus de bouton « Termine » (la croix ou Echap).
 */
public final class EcranReglages extends Screen {
    private static final int L = 344, M = 16, LIGNES_Y = 38, LIGNE = 22, PAS = 24, LEGENDE_Y = 170, H = 214;
    /** Commandes : a droite de chaque ligne ; place de la valeur a droite d'un curseur. */
    private static final int COMMANDE_L = 150, VALEUR_L = 38;
    private static final int BLEU = 0x3E7EE6, BLEU_CLAIR = 0xA9C7FF;
    private static final String[] CLES = {"volume", "taille", "noms", "fleches", "max"};
    private static final int NOMS = 2, FLECHES = 3;

    @Nullable
    private final Screen parent;
    private final TexteHud[] types = new TexteHud[PingType.nombre()];
    private final TexteHud[] choix = {new TexteHud(PoliceHud.TEXTE), new TexteHud(PoliceHud.TEXTE)};
    private final ToucheHud touche = new ToucheHud(PingTouches.PING);
    private final Anim.Horloge horloge = new Anim.Horloge();
    private int px, py;
    /** Curseur tenu par la souris (-1 : aucun) ; place du bouton de l'interrupteur (0 a 1, il glisse). */
    private int tenu = -1;
    private float bascule = -1f;

    public EcranReglages(@Nullable Screen parent) {
        super(Component.translatable("heraliz_ping.reglages.titre"));
        this.parent = parent;
    }

    @Override
    protected void init() {
        Echelle.forcer(this);
        px = (width - L) / 2;
        py = (height - H) / 2;
        for (PingType t : PingType.values()) {
            if (types[t.ordinal()] == null) types[t.ordinal()] = new TexteHud(PoliceHud.MINI_GRAS);
            types[t.ordinal()].texte(I18n.get(t.cle()));
        }
        choix[0].texte(I18n.get("heraliz_ping.reglages.noms.besoin"));
        choix[1].texte(I18n.get("heraliz_ping.reglages.noms.toujours"));
    }

    // ------------------------------------------------------------------------------------------------ valeurs

    private static ForgeConfigSpec.IntValue valeur(int i) {
        return i == 0 ? PingConfig.VOLUME : i == 1 ? PingConfig.TAILLE : PingConfig.MAX_VISIBLES;
    }

    private static int min(int i) {
        return i == 0 ? 0 : i == 1 ? 50 : 4;
    }

    private static int max(int i) {
        return i == 0 ? 100 : i == 1 ? 160 : 32;
    }

    private static int cran(int i) {
        return i == 4 ? 2 : 5;
    }

    private int ligneY(int i) {
        return py + LIGNES_Y + i * PAS;
    }

    private int commandeX() {
        return px + L - M - 8 - COMMANDE_L;
    }

    private void regler(int i, double mx) {
        float t = Mth.clamp((float) (mx - commandeX()) / (COMMANDE_L - VALEUR_L), 0f, 1f);
        int v = min(i) + Math.round(t * (max(i) - min(i)) / cran(i)) * cran(i);
        valeur(i).set(Mth.clamp(v, min(i), max(i)));
    }

    // ------------------------------------------------------------------------------------------------ dessin

    @Override
    public void render(GuiGraphics g, int mx, int my, float pt) {
        float dt = horloge.dt();
        Ui.fond(g, width, height);
        Ui.glass(g, px, py, L, H, 214);
        String titre = title.getString();
        Ui.titre(g, font, titre, px + M, py + 9);
        Ui.croix(g, font, px + L - 8 - Ui.CROIX, py + 8, Ui.surCroix(mx, my, px + L - 8 - Ui.CROIX, py + 8));
        VertexConsumer vc = Formes.tampon(g);
        Matrix4f m = g.pose().last().pose();
        float e = Formes.pixel(), xt = px + M + font.width(Ui.lit(titre, Ui.TITRE)) + 10;
        touche.maj().fond(vc, m, xt, py + 15f, 0f, 0, 1f);
        Formes.rect(vc, m, px + M, py + 28, px + L - M, py + 28 + e, Palette.argb(0xFFFFFF, 26));
        for (int i = 0; i < CLES.length; i++) {
            int y = ligneY(i);
            Formes.rect(vc, m, px + M, y, px + L - M, y + LIGNE, Palette.argb(0xFFFFFF, sur(mx, my, i) ? 20 : 10));
            float cy = y + LIGNE / 2f;
            if (i == NOMS) choix(vc, m, cy, e);
            else if (i == FLECHES) interrupteur(vc, m, cy, dt, e);
            else curseur(vc, m, i, cy, e, sur(mx, my, i) && mx >= commandeX() - 6);
        }
        Formes.rect(vc, m, px + M, py + LEGENDE_Y - 8, px + L - M, py + LEGENDE_Y - 8 + e, Palette.argb(0xFFFFFF, 26));
        g.flush();
        touche.texte(g, xt, py + 15f, 1f);
        for (int i = 0; i < CLES.length; i++) {
            float cy = ligneY(i) + LIGNE / 2f;
            g.drawString(font, Ui.tr(Ui.FONT, "heraliz_ping.reglages." + CLES[i]), px + M + 9, Math.round(cy - 4.4f), Ui.argb(Ui.TEXT, 255), false);
            if (i != NOMS && i != FLECHES) {
                Component v = Ui.lit(valeur(i).get() + (i == 4 ? "" : " %"), Ui.BOLD);
                Ui.right(g, font, v, px + L - M - 9, cy - 4.4f, Ui.argb(0xFFFFFF, 255));
            }
        }
        boolean toujours = PingConfig.NOMS_TOUJOURS.get();
        for (int k = 0; k < 2; k++) {
            choix[k].ajouter(g, commandeX() + COMMANDE_L / 4f * (1 + 2 * k), ligneY(NOMS) + LIGNE / 2f, Palette.argb((k == 1) == toujours ? 0xFFFFFF : Palette.ATTENUE, 255),
                    TexteHud.CENTRE, false);
        }
        legende(g);
        g.flush();
        super.render(g, mx, my, pt);
    }

    private boolean sur(double mx, double my, int i) {
        return mx >= px + M && mx < px + L - M && my >= ligneY(i) && my < ligneY(i) + LIGNE;
    }

    private void curseur(VertexConsumer vc, Matrix4f m, int i, float cy, float e, boolean survol) {
        float x0 = commandeX(), x1 = x0 + COMMANDE_L - VALEUR_L;
        float x = x0 + (x1 - x0) * Mth.clamp((valeur(i).get() - min(i)) / (float) (max(i) - min(i)), 0f, 1f);
        Formes.rect(vc, m, x0, cy - 1, x1, cy + 1, Palette.argb(0xFFFFFF, 40));
        Formes.rect(vc, m, x0, cy - 1, x, cy + 1, Palette.argb(BLEU, 255));
        Formes.disque(vc, m, x, cy, survol || tenu == i ? 5.4f : 5f, Palette.argb(BLEU, 255), e);
        Formes.disque(vc, m, x, cy, 3.4f, 0xFFFFFFFF, e);
    }

    /** « Au besoin » ou « Toujours », cote a cote. */
    private void choix(VertexConsumer vc, Matrix4f m, float cy, float e) {
        boolean toujours = PingConfig.NOMS_TOUJOURS.get();
        float x = commandeX(), w = COMMANDE_L / 2f - 1.5f;
        for (int k = 0; k < 2; k++) {
            float cx = x + k * (w + 3);
            boolean on = (k == 1) == toujours;
            Formes.rect(vc, m, cx, cy - 8, cx + w, cy + 8, on ? Palette.argb(BLEU, 160) : Palette.argb(0xFFFFFF, 15));
            Formes.bord(vc, m, cx, cy - 8, w, 16, e, on ? Palette.argb(BLEU_CLAIR, 235) : Palette.argb(0xFFFFFF, 34));
        }
    }

    private void interrupteur(VertexConsumer vc, Matrix4f m, float cy, float dt, float e) {
        float but = PingConfig.FLECHES.get() ? 1f : 0f, w = 24, r = 6, x = px + L - M - 8 - w;
        bascule = bascule < 0f ? but : Anim.lisser(bascule, but, dt, 24f);
        int c = Palette.argb(Ui.mix(0x474C57, BLEU, bascule), 255);
        Formes.disque(vc, m, x + r, cy, r, c, e);
        Formes.disque(vc, m, x + w - r, cy, r, c, e);
        Formes.rect(vc, m, x + r, cy - r, x + w - r, cy + r, c);
        Formes.disque(vc, m, x + r + bascule * (w - 2 * r), cy, 4, Palette.argb(Ui.mix(0xC4C9D2, 0xFFFFFF, bascule), 255), e);
    }

    /** Les 6 pings : leur icone (celle du HUD) et leur nom. */
    private void legende(GuiGraphics g) {
        int n = PingType.nombre();
        float lc = (L - 2f * M) / n, cy = py + LEGENDE_Y + 11;
        if (Atlas.pret()) {
            g.flush();
            Lot.debut(g.pose().last().pose());
            for (PingType t : PingType.values()) {
                float cx = px + M + lc * (t.ordinal() + 0.5f);
                Lot.carre(Atlas.DISQUE, cx, cy, 9, Lot.argb(Ui.VERRE, 0.9f));
                Lot.carre(Atlas.ANNEAU, cx, cy, 9, Lot.argb(t.couleur, 1f));
                Lot.carre(Atlas.ICONES[t.ordinal()], cx, cy, 5.4f, Lot.argb(t.couleur, 1f));
            }
            Lot.fin();
        }
        for (PingType t : PingType.values()) {
            types[t.ordinal()].ajouter(g, px + M + lc * (t.ordinal() + 0.5f), cy + 16, Ui.argb(Ui.mix(t.couleur, 0xFFFFFF, 0.4f), 255), TexteHud.CENTRE, false);
        }
    }

    // ------------------------------------------------------------------------------------------------ souris

    @Override
    public boolean mouseClicked(double mx, double my, int bouton) {
        if (bouton != 0) return super.mouseClicked(mx, my, bouton);
        if (Ui.surCroix(mx, my, px + L - 8 - Ui.CROIX, py + 8)) {
            SonsUi.clic(0.6F);
            onClose();
            return true;
        }
        for (int i = 0; i < CLES.length; i++) {
            if (!sur(mx, my, i)) continue;
            if (i == FLECHES) {
                PingConfig.FLECHES.set(!PingConfig.FLECHES.get());
                SonsUi.clic(0.6F);
            } else if (mx >= commandeX() - 6) {
                if (i == NOMS) {
                    PingConfig.NOMS_TOUJOURS.set(mx >= commandeX() + COMMANDE_L / 2.0);
                    SonsUi.clic(0.6F);
                } else {
                    tenu = i;
                    regler(i, mx);
                }
            }
            return true;
        }
        return super.mouseClicked(mx, my, bouton);
    }

    @Override
    public boolean mouseDragged(double mx, double my, int bouton, double dx, double dy) {
        if (tenu < 0) return super.mouseDragged(mx, my, bouton, dx, dy);
        regler(tenu, mx);
        return true;
    }

    @Override
    public boolean mouseReleased(double mx, double my, int bouton) {
        tenu = -1;
        return super.mouseReleased(mx, my, bouton);
    }

    @Override
    public void renderBackground(GuiGraphics g) {
        // le fond est dessine par render (degrade, jamais de fond uni)
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void onClose() {
        SonsUi.fermer(0.5f);
        minecraft.setScreen(parent);
    }

    @Override
    public void removed() {
        PingConfig.CLIENT_SPEC.save();
        Echelle.restaurer();
        super.removed();
    }
}
