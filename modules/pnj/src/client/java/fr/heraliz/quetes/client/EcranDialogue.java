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
 * <p>28/12 au soir (planche pnj_v2, « une vraie bulle dessinée ») : le panneau de verre laisse la place à une bulle de bande dessinée,
 * fond crème, contour sombre, ombre franche, et sa queue qui pointe vers le PNJ là où il est à l'écran ; texte à l'encre, réponses
 * en étiquettes claires avec leur touche dans une pastille. Le PNJ écouté le sait ({@link #entiteEnCours}) : il salue, puis hoche la tête.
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
    /** La bulle : papier, encre, contour, ombre, étiquette d'une réponse, texte pas encore prêt. */
    private static final int CREME = 0xF4EAD3, ENCRE = 0x2A2420, CONTOUR = 0x1E1915, OMBRE = 0x0E0B09, ETIQUETTE = 0xE8DBBC, PALE = 0xB9AC92, METIER = 0x8A4B2A;
    private static final float RAYON = 9, TRAIT = 1.5F;
    /** Le PNJ à qui on parle (numéro d'entité), -1 : personne. Lu par ses gestes. */
    private static int enCours = -1;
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

    /** Numéro d'entité du PNJ dont le dialogue est ouvert, sinon -1. */
    static int entiteEnCours() {
        return enCours;
    }

    private void changer(Reseau.Dialogue nouveau) {
        d = nouveau;
        enCours = nouveau.entite();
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
        enCours = -1;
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

    /** Rectangle plein aux coins ronds. */
    private static void rond(GuiGraphics g, float x, float y, float w, float h, float r, int argb) {
        Net.rect(g, x + r, y, x + w - r, y + h, argb);
        Net.rect(g, x, y + r, x + r, y + h - r, argb);
        Net.rect(g, x + w - r, y + r, x + w, y + h - r, argb);
        Net.disque(g, x + r, y + r, r, argb);
        Net.disque(g, x + w - r, y + r, r, argb);
        Net.disque(g, x + r, y + h - r, r, argb);
        Net.disque(g, x + w - r, y + h - r, r, argb);
    }

    /** Où est le PNJ sur l'écran, de gauche à droite (le milieu s'il n'est plus là ou derrière nous) : la queue de la bulle le vise. */
    private float cibleX() {
        Minecraft mc = minecraft;
        if (mc == null || mc.level == null) return width / 2f;
        net.minecraft.world.entity.Entity e = mc.level.getEntity(d.entite());
        if (e == null) return width / 2f;
        net.minecraft.client.Camera cam = mc.gameRenderer.getMainCamera();
        double dx = e.getX() - cam.getPosition().x, dz = e.getZ() - cam.getPosition().z;
        float ecart = Mth.wrapDegrees((float) (Mth.atan2(-dx, dz) * 180 / Math.PI) - cam.getYRot());
        if (Math.abs(ecart) > 70) return ecart < 0 ? 0 : width;
        float demi = (float) Math.tan(Math.toRadians(mc.options.fov().get() / 2.0)) * width / Math.max(1, height);
        return width / 2f + (float) Math.tan(Math.toRadians(ecart)) / demi * width / 2f;
    }

    /** Couleur d'une réponse sur le papier crème, selon son style (1 quête, 2 accord, 3 discret, 4 information). */
    private static int encre(int style) {
        return switch (style) {
            case 1 -> 0x9A6410;
            case 2 -> 0x2C7A48;
            case 3 -> 0x7C7263;
            case 4 -> 0x2E5E9E;
            default -> ENCRE;
        };
    }

    @Override
    public void render(GuiGraphics g, int mx, int my, float pt) {
        Font f = font;
        Ui.fondLeger(g, width, height);

        // la bulle : ombre franche, contour, papier ; sa queue vise le PNJ
        float cible = cibleX(), qx = Mth.clamp(cible, px + 34, px + pw - 34), pointe = qx + Mth.clamp(cible - qx, -12, 12);
        rond(g, px - TRAIT, py - TRAIT + 3, pw + 2 * TRAIT, ph + 2 * TRAIT, RAYON + TRAIT, Ui.argb(OMBRE, 255));
        rond(g, px - TRAIT, py - TRAIT, pw + 2 * TRAIT, ph + 2 * TRAIT, RAYON + TRAIT, Ui.argb(CONTOUR, 255));
        Net.triangle(g, qx - 11.5f, py - TRAIT + 1, qx + 11.5f, py - TRAIT + 1, pointe, py - 19, Ui.argb(CONTOUR, 255));
        rond(g, px, py, pw, ph, RAYON, Ui.argb(CREME, 255));
        Net.triangle(g, qx - 8.6f, py + 1, qx + 8.6f, py + 1, pointe, py - 15, Ui.argb(CREME, 255));

        // qui parle : son nom, son métier, puis un trait
        float cn = py + TETE / 2f + 0.5f, nw = Net.texte(g, f, nom, Ui.TITRE, px + MARGE, cn, ENCRE);
        if (!role.isEmpty() && MARGE + nw + 10 + Net.capsLargeur(f, role, Ui.SMALL, 0.8f) < pw - 28) {
            Net.caps(g, f, role, Ui.SMALL, 0.8f, px + MARGE + nw + 10, cn + 1, METIER);
        }
        boolean surCroix = Ui.surCroix(mx, my, px + pw - 22, py + 7);
        float cx = px + pw - 15, cy0 = py + 14;
        if (surCroix) Net.disque(g, cx, cy0, 7, Ui.argb(ETIQUETTE, 255));
        Net.trait(g, cx - 3, cy0 - 3, cx + 3, cy0 + 3, 1.3f, Ui.argb(surCroix ? 0x8A2A20 : ENCRE, surCroix ? 255 : 170));
        Net.trait(g, cx - 3, cy0 + 3, cx + 3, cy0 - 3, 1.3f, Ui.argb(surCroix ? 0x8A2A20 : ENCRE, surCroix ? 255 : 170));
        Net.rect(g, px + MARGE, py + TETE, px + pw - MARGE, py + TETE + 0.5f, Ui.argb(ENCRE, 50));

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
            Net.ligne(g, f, i < derniere || vues >= fins[i] ? pretes[i] : entamee(i, vues), Ui.FONT, px + MARGE, cy, ENCRE);
        }
        g.disableScissor();
        if (max > 0 && tb > th) {
            int zone = tb - th, barre = Math.max(12, zone * zone / (zone + max)), by = th + (zone - barre) * defile / max;
            g.fill(px + pw - 7, by, px + pw - 5, by + barre, Ui.argb(ENCRE, 90));
        }

        // ce qu'on répond : des étiquettes qui prennent leur couleur quand le texte est écrit (un clic avant finit le texte)
        float dt = horloge.dt();
        pret = Anim.lisser(pret, ecrit() ? 1f : 0f, dt, 12f);
        int sous = optionSous(mx, my), rx = px + MARGE - 6, rw = pw - 2 * MARGE + 12;
        for (int i = 0; i < repY.length; i++) {
            Reseau.Option o = d.options().get(i);
            int y = py + repY[i], h = repH[i], c = encre(o.style());
            float k = survols[i] = Anim.lisser(survols[i], i == sous && ecrit() ? 1f : 0f, dt, 18f);
            // une seule réponse se détache : celle sous la souris prend un contour à sa couleur
            if (k > 0.01f) rond(g, rx - 1, y - 1, rw + 2, h + 2, 5, Ui.argb(Ui.mix(CREME, c, k), 255));
            rond(g, rx, y, rw, h, 4, Ui.argb(Ui.mix(ETIQUETTE, 0xFFFFFF, 0.35f * k), 255));
            int touche = Ui.mix(PALE, c, pret);
            Net.disque(g, rx + 10.5f, y + 9.5f, 6.2f, Ui.argb(touche, 255));
            Net.centre(g, f, CHIFFRES[Math.min(i, CHIFFRES.length - 1)], Net.PETIT_GRAS, rx + 10.5f, y + 9.5f, CREME);
            int rgb = Ui.mix(PALE, c, pret);
            List<FormattedCharSequence> l = libelles.get(i);
            for (int j = 0; j < l.size(); j++) Net.ligne(g, f, l.get(j), Ui.FONT, rx + LIBELLE, y + 9.5f + j * REPONSE_LIGNE, rgb);
        }
        super.render(g, mx, my, pt);
    }
}
