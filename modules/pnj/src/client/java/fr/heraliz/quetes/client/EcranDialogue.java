package fr.heraliz.quetes.client;

import fr.heraliz.quetes.client.kit.Echelle;
import fr.heraliz.quetes.client.kit.Net;
import fr.heraliz.quetes.client.kit.SonsUi;
import fr.heraliz.quetes.client.kit.Ui;
import fr.heraliz.quetes.reseau.Reseau;
import fr.heraliz.noyau.client.kit.Anim;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.FormattedText;
import net.minecraft.network.chat.Style;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.List;

/**
 * Dialogue avec un PNJ (style des écrans de clan, canevas 640 x 360) : en bas de l'écran, le nom et le métier du PNJ, son
 * texte qui s'écrit, et les réponses possibles (clic ou touches 1 à 9). Le monde reste visible derrière. L'écran ne fait
 * qu'envoyer le numéro de la réponse : c'est le serveur qui décide de la suite.
 * <p>23/12 : réponses qui s'allument quand le texte est écrit, croix de la charte (comme Échap : on s'en va).
 * <p>28/12 (retour du propriétaire : « refonte des textes des PNJ ») : trois étages bien séparés (qui parle, ce qu'il dit, ce
 * qu'on répond) ; panneau moins large, donc des lignes plus courtes et plus faciles à lire ; le texte est coupé en lignes
 * une seule fois, avant de s'écrire (avant, un mot commencé en bout de ligne sautait à la ligne suivante) ; une réponse trop
 * longue passe à la ligne au lieu d'être coupée par « … ». Lignes préparées à l'ouverture : rien n'est recoupé à chaque image.
 */
public final class EcranDialogue extends Screen {
    /** Largeur du panneau, marge intérieure, hauteur de l'en-tête, d'une ligne de texte. */
    private static final int LARGEUR = 440, MARGE = 18, TETE = 28, TEXTE = 13;
    /** Une réponse : hauteur sur une ligne, ce qu'ajoute chaque ligne de plus, écart entre deux, début du texte. */
    private static final int REPONSE = 19, REPONSE_LIGNE = 11, ECART = 3, LIBELLE = 26;
    /** Écart entre le texte et les réponses, et sous les réponses. */
    private static final int AVANT_REPONSES = 9, BAS = 12;
    /** Marge gardée en haut de l'écran : le panneau ne grandit pas au-delà. */
    private static final int MARGE_HAUT = 10;
    private Reseau.Dialogue d;
    private long debut;
    private String texte = "";
    private int px, py, pw, ph;
    private boolean envoye;
    /** Texte trop long pour le panneau : il défile (molette) ; pendant l'écriture, il suit la dernière ligne. */
    private int defile;
    private boolean suivre = true;
    /** Temps réel : survol de chaque réponse, et allumage des réponses quand le texte est écrit. */
    private final Anim.Horloge horloge = new Anim.Horloge();
    private float[] survols = new float[0];
    private float pret;
    /** Textes de la page, préparés par init : nom, métier, lignes du texte (brutes et prêtes) et fin de chacune en lettres. */
    private String nom = "", role = "";
    private String[] lignes = new String[0];
    private FormattedCharSequence[] pretes = new FormattedCharSequence[0];
    private int[] fins = new int[0];
    /** Réponses : lignes de leur texte, haut (depuis le haut du panneau) et hauteur. */
    private final List<List<FormattedCharSequence>> libelles = new ArrayList<>();
    private int[] repY = new int[0], repH = new int[0];
    /** Début de la ligne qui s'écrit, refait seulement quand une lettre de plus apparaît. */
    private FormattedCharSequence entamee = FormattedCharSequence.EMPTY;
    private int entameeA = -1;

    private EcranDialogue(Reseau.Dialogue d) {
        super(Component.translatable("gui.heraliz_quetes.dialogue"));
        changer(d);
    }

    /** Page reçue du serveur : ouvre le dialogue, ou change la page ; entite -1 = fermer. */
    static void recevoir(Reseau.Dialogue d) {
        Minecraft mc = Minecraft.getInstance();
        if (d.entite() < 0) {
            if (mc.screen instanceof EcranDialogue e) {
                e.envoye = true;
                e.onClose();
            }
            return;
        }
        if (mc.screen instanceof EcranDialogue e) {
            e.changer(d);
            e.init(mc, mc.getWindow().getGuiScaledWidth(), mc.getWindow().getGuiScaledHeight());
        } else {
            SonsUi.ouvrir(0.5F);
            mc.setScreen(new EcranDialogue(d));
        }
    }

    private void changer(Reseau.Dialogue nouveau) {
        d = nouveau;
        texte = TexteClient.str(d.texte());
        debut = System.currentTimeMillis();
        envoye = false;
        defile = 0;
        suivre = true;
        survols = new float[d.options().size()];
        pret = 0;
    }

    /** Lettres du texte (celles des lignes, sans les espaces des retours à la ligne). */
    private int total() {
        return fins.length == 0 ? 0 : fins[fins.length - 1];
    }

    private int visibles() {
        return (int) Math.min(total(), (System.currentTimeMillis() - debut) / 14);
    }

    private boolean ecrit() {
        return visibles() >= total();
    }

    @Override
    protected void init() {
        Echelle.forcer(this, 500, 300);
        pw = Math.min(LARGEUR, width - 40);
        px = (width - pw) / 2;
        nom = TexteClient.str(d.nom());
        role = TexteClient.str(d.role());
        nom = Net.couper(font, nom, Ui.TITRE, pw - 2 * MARGE - 24);
        List<FormattedText> l = font.getSplitter().splitLines(Ui.lit(texte, Ui.FONT), pw - 2 * MARGE, Style.EMPTY);
        lignes = new String[l.size()];
        pretes = new FormattedCharSequence[l.size()];
        fins = new int[l.size()];
        entameeA = -1;
        for (int i = 0, n = 0; i < lignes.length; i++) {
            lignes[i] = l.get(i).getString();
            pretes[i] = Ui.lit(lignes[i], Ui.FONT).getVisualOrderText();
            fins[i] = n += lignes[i].length();
        }
        libelles.clear();
        int n = d.options().size(), haut = 0;
        repY = new int[n];
        repH = new int[n];
        for (int i = 0; i < n; i++) {
            List<FormattedCharSequence> o = font.split(Ui.lit(TexteClient.str(d.options().get(i).libelle()), Ui.FONT), pw - 2 * MARGE - LIBELLE - 8);
            libelles.add(o);
            repY[i] = haut;
            repH[i] = REPONSE + Math.max(0, o.size() - 1) * REPONSE_LIGNE;
            haut += repH[i] + ECART;
        }
        haut = Math.max(0, haut - ECART);
        // hauteur bornée à l'écran (avant, py pouvait passer sous 0) ; le reste du texte défile
        ph = Math.min(TETE + 8 + lignes.length * TEXTE + AVANT_REPONSES + haut + BAS, height - 14 - MARGE_HAUT);
        py = height - ph - 14;
        for (int i = 0; i < n; i++) repY[i] += ph - BAS - haut;
    }

    /** Zone du texte : entre l'en-tête et les réponses. */
    private int texteHaut() {
        return py + TETE + 1;
    }

    private int texteBas() {
        return py + (repY.length == 0 ? ph - BAS : repY[0]) - AVANT_REPONSES + 2;
    }

    /** Défilement qui montre la fin de n lignes de texte. */
    private int defilePour(int n) {
        return Math.max(0, 7 + n * TEXTE - (texteBas() - texteHaut()));
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double delta) {
        int max = defilePour(lignes.length);
        if (max <= 0) return false;
        suivre = false;
        defile = Mth.clamp((int) (defile - delta * 20), 0, max);
        return true;
    }

    private void choisir(int i) {
        if (i < 0 || i >= d.options().size() || envoye) return;
        if (!ecrit()) {
            debut = 0;
            return;
        }
        envoye = true;
        SonsUi.clic(0.6F);
        Reseau.CANAL.sendToServer(new Reseau.Choix(d.entite(), d.options().get(i).id()));
    }

    private int optionSous(double mx, double my) {
        if (mx < px + MARGE - 6 || mx >= px + pw - MARGE + 6) return -1;
        for (int i = 0; i < repY.length; i++) {
            if (my >= py + repY[i] && my < py + repY[i] + repH[i]) return i;
        }
        return -1;
    }

    @Override
    public boolean mouseClicked(double mx, double my, int b) {
        if (b == 0 && Ui.surCroix(mx, my, px + pw - 22, py + 7)) {
            SonsUi.clic(0.6F);
            onClose();
            return true;
        }
        int i = optionSous(mx, my);
        if (i >= 0) {
            choisir(i);
            return true;
        }
        if (!ecrit()) debut = 0;
        return super.mouseClicked(mx, my, b);
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        if (key >= GLFW.GLFW_KEY_1 && key <= GLFW.GLFW_KEY_9) {
            choisir(key - GLFW.GLFW_KEY_1);
            return true;
        }
        if (key >= GLFW.GLFW_KEY_KP_1 && key <= GLFW.GLFW_KEY_KP_9) {
            choisir(key - GLFW.GLFW_KEY_KP_1);
            return true;
        }
        if ((key == GLFW.GLFW_KEY_SPACE || key == GLFW.GLFW_KEY_ENTER) && !ecrit()) {
            debut = 0;
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }

    @Override
    public void onClose() {
        if (!envoye) Reseau.CANAL.sendToServer(new Reseau.Choix(d.entite(), -1));
        envoye = true;
        super.onClose();
    }

    @Override
    public void removed() {
        Echelle.restaurer();
        super.removed();
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    /** Touches écrites devant les réponses. */
    private static final String[] CHIFFRES = {"1", "2", "3", "4", "5", "6", "7", "8", "9", "·"};

    /** Début de la ligne {@code i} (la dernière) quand {@code vues} lettres du texte sont écrites. */
    private FormattedCharSequence entamee(int i, int vues) {
        if (entameeA != vues) {
            entameeA = vues;
            int depart = i == 0 ? 0 : fins[i - 1];
            entamee = Ui.lit(lignes[i].substring(0, Mth.clamp(vues - depart, 0, lignes[i].length())), Ui.FONT).getVisualOrderText();
        }
        return entamee;
    }

    @Override
    public void render(GuiGraphics g, int mx, int my, float pt) {
        Font f = font;
        Ui.fondLeger(g, width, height);
        Ui.glass(g, px, py, pw, ph, 218);
        Net.rect(g, px, py, px + 2, py + ph, Ui.argb(Ui.OR, 255));

        // qui parle : son nom, son métier, puis un trait
        float cn = py + TETE / 2f + 0.5f, nw = Net.texte(g, f, nom, Ui.TITRE, px + MARGE, cn, Ui.TEXT);
        if (!role.isEmpty() && MARGE + nw + 10 + Net.capsLargeur(f, role, Ui.SMALL, 0.8f) < pw - 28) {
            Net.caps(g, f, role, Ui.SMALL, 0.8f, px + MARGE + nw + 10, cn + 1, Ui.OR);
        }
        Ui.croix(g, f, px + pw - 22, py + 7, Ui.surCroix(mx, my, px + pw - 22, py + 7));
        Ui.hairline(g, px + MARGE, px + pw - MARGE, py + TETE, 0xFFFFFF, 30, false, false);

        // ce qu'il dit : lignes déjà coupées, qui s'écrivent l'une après l'autre
        int vues = visibles(), derniere = 0;
        while (derniere < fins.length - 1 && fins[derniere] < vues) derniere++;
        int th = texteHaut(), tb = texteBas(), max = defilePour(lignes.length);
        if (suivre && !ecrit()) defile = defilePour(derniere + 1);
        defile = Mth.clamp(defile, 0, max);
        g.enableScissor(px + 2, th, px + pw - 2, Math.max(th, tb));
        for (int i = 0; i <= derniere && i < lignes.length; i++) {
            float cy = th + 7 - defile + i * TEXTE + TEXTE / 2f - 0.5f;
            if (cy + TEXTE < th || cy - TEXTE > tb) continue;
            Net.ligne(g, f, i < derniere || vues >= fins[i] ? pretes[i] : entamee(i, vues), Ui.FONT, px + MARGE, cy, Ui.TEXT);
        }
        g.disableScissor();
        if (max > 0 && tb > th) {
            int zone = tb - th, barre = Math.max(12, zone * zone / (zone + max)), by = th + (zone - barre) * defile / max;
            g.fill(px + pw - 7, by, px + pw - 5, by + barre, Ui.argb(0xFFFFFF, 60));
        }

        // ce qu'on répond : les réponses s'allument quand le texte est écrit (un clic avant finit le texte)
        float dt = horloge.dt();
        pret = Anim.lisser(pret, ecrit() ? 1f : 0f, dt, 12f);
        int sous = optionSous(mx, my), rx = px + MARGE - 6, rw = pw - 2 * MARGE + 12;
        for (int i = 0; i < repY.length; i++) {
            Reseau.Option o = d.options().get(i);
            int y = py + repY[i], h = repH[i], c = switch (o.style()) {
                case 1 -> Ui.OR;
                case 2 -> Ui.OK;
                case 3 -> Ui.MUTED;
                case 4 -> Ui.ACCENT_NEUTRE;
                default -> Ui.TEXT;
            };
            float k = survols[i] = Anim.lisser(survols[i], i == sous && ecrit() ? 1f : 0f, dt, 18f);
            // un fond calme au repos ; le contour n'apparaît que sous la souris : une seule réponse se détache
            Ui.soft(g, rx, y, rw, h, Ui.argb(k > 0.01f ? c : 0xFFFFFF, Math.round(9 + 7 * pret + 22 * k)));
            if (k > 0.01f) Ui.softOutline(g, rx + 1, y + 1, rw - 2, h - 2, Ui.argb(c, Math.round(150 * k)));
            int touche = Ui.mix(Ui.FAINT, c, pret);
            Ui.soft(g, rx + 4, y + 3, 13, 13, Ui.argb(touche, 34));
            Ui.softOutline(g, rx + 5, y + 4, 11, 11, Ui.argb(touche, 90));
            Net.centre(g, f, CHIFFRES[Math.min(i, CHIFFRES.length - 1)], Net.PETIT_GRAS, rx + 10.5f, y + 9.5f, Ui.mix(touche, 0xFFFFFF, 0.3f));
            int rgb = Ui.mix(Ui.FAINT, o.style() == 0 || o.style() > 4 ? Ui.TEXT : Ui.mix(c, 0xFFFFFF, 0.25f), pret);
            rgb = Ui.mix(rgb, 0xFFFFFF, 0.5f * k);
            List<FormattedCharSequence> l = libelles.get(i);
            for (int j = 0; j < l.size(); j++) Net.ligne(g, f, l.get(j), Ui.FONT, rx + LIBELLE, y + 9.5f + j * REPONSE_LIGNE, rgb);
        }
        super.render(g, mx, my, pt);
    }
}
