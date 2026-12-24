package fr.heraliz.grades.client;

import fr.heraliz.grades.Grade;
import fr.heraliz.grades.client.kit.Echelle;
import fr.heraliz.grades.client.kit.HzButton;
import fr.heraliz.grades.client.kit.SonsUi;
import fr.heraliz.grades.client.kit.Ui;
import fr.heraliz.noyau.client.kit.Anim;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import fr.heraliz.grades.reseau.ReseauGrades;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.FormattedText;
import net.minecraft.network.chat.Style;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;

import java.util.List;
import java.util.Locale;

/**
 * Menu /warp (style des écrans de clan, comme le menu /kit ; échelle forcée, canevas 640 x 360) : à gauche la liste des
 * warps, à droite le warp choisi (nom, description, accès, bouton), ou un état vide centré quand il n'y a aucun warp. Le
 * menu n'affiche que ce que le serveur envoie et ne fait que DEMANDER le warp : lieu, grade et règles sont décidés par le
 * serveur. Grands textes dans des polices à leur vraie taille, posés sur un point de l'écran (règle du 23/10 : jamais de
 * texte agrandi, il deviendrait flou).
 * <p>
 * 18/11 (retour du propriétaire : « pas besoin d'avoir autant de texte, c'est très intuitif ») : plus de sous-titre, ni de
 * « seulement au spawn » en haut (le bouton le dit), ni de règle des 3 s (le serveur l'annonce au départ), ni de phrase
 * d'état vide en double ; reste, pour le staff seulement, la commande qui pose un warp.
 * <p>
 * 23/12 : un seul panneau (titre et croix de la charte) à la taille de son contenu ; aucun warp : petit panneau, sans deux
 * cadres vides ; ligne choisie qui glisse, bouton doré.
 */
public final class EcranWarps extends Screen {
    private static final int LISTE_L = 190, LIGNE_H = 26, ECART = 4;
    /** Police grasse à sa vraie taille : nom du warp choisi, 15. */
    private static final ResourceLocation NOM = new ResourceLocation("heraliz_grades", "ui_nom");
    /** Marge du panneau autour de la liste et du warp choisi. */
    private static final int M = 14;

    private final ReseauGrades.EtatWarps etat;
    private int choix, defile;
    private HzButton bouton;
    private int px, py, pw, ph;
    /** Temps réel : ligne choisie qui glisse d'un warp à l'autre. */
    private final Anim.Horloge horloge = new Anim.Horloge();
    private float glisse = -1;

    private EcranWarps(ReseauGrades.EtatWarps etat) {
        super(Component.translatable("gui.heraliz_grades.warps.titre"));
        this.etat = etat;
    }

    /** Paquet reçu du serveur : ouvre (ou rouvre à jour) le menu. */
    public static void recevoir(ReseauGrades.EtatWarps e) {
        Minecraft mc = Minecraft.getInstance();
        int choix = mc.screen instanceof EcranWarps w ? w.choix : 0;
        if (!(mc.screen instanceof EcranWarps)) SonsUi.ouvrir(0.6F);
        EcranWarps ecran = new EcranWarps(e);
        ecran.choix = Math.min(choix, Math.max(0, e.warps().size() - 1));
        mc.setScreen(ecran);
    }

    private static String t(String cle, Object... args) {
        return Component.translatable("gui.heraliz_grades.warps." + cle, args).getString();
    }

    private ReseauGrades.VueWarp choisi() {
        return etat.warps().isEmpty() ? null : etat.warps().get(choix);
    }

    private static Grade grade(int rang) {
        for (Grade g : Grade.values()) if (g.type == Grade.Type.BOUTIQUE && g.rang == rang) return g;
        return null;
    }

    private static int couleur(ReseauGrades.VueWarp w) {
        Grade g = grade(w.rang());
        return g == null ? Ui.ACCENT_NEUTRE : g.couleur;
    }

    private int visibles() {
        return Math.max(1, (ph - 34 - 34) / (LIGNE_H + ECART));
    }

    // ------------------------------------------------------------------ mise en page
    @Override
    protected void init() {
        Echelle.forcer(this, 560, 300);
        boolean vide = etat.warps().isEmpty();
        pw = Math.min(vide ? 330 : 560, width - 32);
        // hauteur du contenu : la liste, ou le warp choisi (description, accès, bouton) ; sans warp, juste la phrase
        ph = Math.min(34 + (vide ? 92 : Math.max(180, 32 + etat.warps().size() * (LIGNE_H + ECART))), height - 40);
        px = (width - pw) / 2;
        py = (height - ph) / 2 - 2;
        int rx = px + LISTE_L + 10, rw = pw - LISTE_L - 10, bas = py + ph - 14;
        bouton = addRenderableWidget(new HzButton(rx + 14, bas - 20, rw - 28, 20, Component.empty(), Ui.OR, this::aller)
                .look(HzButton.Look.PRIMARY));
        majBouton();
    }

    private void aller() {
        ReseauGrades.VueWarp w = choisi();
        if (w == null || !etat.utilisable() || !w.permis()) return;
        ReseauGrades.CANAL.sendToServer(new ReseauGrades.AllerWarp(w.id()));
        onClose();
    }

    private void majBouton() {
        if (bouton == null) return;
        ReseauGrades.VueWarp w = choisi();
        bouton.visible = w != null;
        if (w == null) return;
        String cle = !etat.utilisable() ? "pas_spawn" : !w.permis() ? "reserve" : "aller";
        bouton.setMessage(Component.literal(t(cle)));
        bouton.active = etat.utilisable() && w.permis();
    }

    @Override
    public boolean mouseClicked(double mx, double my, int b) {
        if (b == 0 && Ui.surCroix(mx, my, px + pw + M - 22, py + 1)) {
            SonsUi.clic(0.6F);
            onClose();
            return true;
        }
        int lx = px, ly = py + 34;
        for (int i = defile; i < Math.min(etat.warps().size(), defile + visibles()); i++) {
            int y = ly + 26 + (i - defile) * (LIGNE_H + ECART);
            if (mx >= lx + 8 && mx < lx + LISTE_L - 8 && my >= y && my < y + LIGNE_H) {
                if (choix != i) {
                    choix = i;
                    SonsUi.clic(0.6F);
                    majBouton();
                } else if (b == 0 && bouton.active) {
                    aller();
                }
                return true;
            }
        }
        return super.mouseClicked(mx, my, b);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double delta) {
        int max = Math.max(0, etat.warps().size() - visibles());
        defile = Math.max(0, Math.min(max, defile - (int) Math.signum(delta)));
        return true;
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void removed() {
        Echelle.restaurer();
        super.removed();
    }

    // ------------------------------------------------------------------ dessin
    @Override
    public void render(GuiGraphics g, int mx, int my, float pt) {
        Font f = font;
        Ui.fond(g, width, height);

        Ui.glass(g, px - M, py - 7, pw + 2 * M, ph + 7 + M);
        Ui.titre(g, f, t("titre"), px, py + 2);
        Ui.croix(g, f, px + pw + M - 22, py + 1, Ui.surCroix(mx, my, px + pw + M - 22, py + 1));
        Ui.hairline(g, px, px + pw, py + 24, 0xFFFFFF, 60, true, true);
        if (etat.warps().isEmpty()) {
            vide(g, f, px, py + 34, pw, ph - 34);
            super.render(g, mx, my, pt);
            return;
        }

        // liste
        int lx = px, ly = py + 34, lh = ph - 34;
        Ui.glass(g, lx, ly, LISTE_L, lh, 110);
        Ui.section(g, f, t("liste"), lx + 10, ly + 10, LISTE_L - 20);
        glisse = glisse < 0 ? choix : Anim.lisser(glisse, choix, horloge.dt(), 20f);
        int sy = ly + 26 + Math.round((glisse - defile) * (LIGNE_H + ECART));
        if (sy >= ly + 20 && sy + LIGNE_H <= ly + lh - 2) {
            Ui.soft(g, lx + 8, sy, LISTE_L - 16, LIGNE_H, Ui.argb(Ui.OR, 26));
            Ui.softOutline(g, lx + 9, sy + 1, LISTE_L - 18, LIGNE_H - 2, Ui.argb(Ui.OR, 120));
        }
        for (int i = defile; i < Math.min(etat.warps().size(), defile + visibles()); i++) {
            ReseauGrades.VueWarp w = etat.warps().get(i);
            int y = ly + 26 + (i - defile) * (LIGNE_H + ECART), x0 = lx + 8, wl = LISTE_L - 16;
            boolean survol = mx >= x0 && mx < x0 + wl && my >= y && my < y + LIGNE_H;
            if (survol && i != choix) Ui.soft(g, x0, y, wl, LIGNE_H, Ui.argb(0xFFFFFF, 14));
            g.renderItem(w.icone(), x0 + 5, y + 5);
            String nom = Ui.ellipsis(f, w.nom(), Ui.FONT, wl - 80);
            g.drawString(f, Ui.lit(nom, Ui.FONT), x0 + 26, y + 9, Ui.argb(w.permis() ? Ui.TEXT : Ui.MUTED, 255), false);
            if (w.rang() > 0) {
                String chip = t(w.rang() >= ReseauGrades.VueWarp.STAFF ? "staff" : "vip");
                int cw = (int) Ui.spacedWidth(f, chip.toUpperCase(Locale.ROOT), Ui.SMALL, 0.6f) + 10;
                Ui.chip(g, f, chip, x0 + wl - cw - 6, y + 8, w.permis() ? couleur(w) : Ui.FAINT);
            }
        }

        // warp choisi
        int rx = px + LISTE_L + 10, rw = pw - LISTE_L - 10;
        Ui.glass(g, rx, ly, rw, lh, 110);
        ReseauGrades.VueWarp w = choisi();
        if (w != null) {
            int c = couleur(w);
            // nom en gras 15, coupé à la même largeur qu'avant (rw - 60)
            Component nom = Ui.lit(Ui.ellipsis(f, w.nom(), NOM, rw - 60), NOM);
            g.pose().pushPose();
            g.pose().translate(rx + 14, ly + 12, 0);
            g.pose().scale(1.4f, 1.4f, 1f);
            g.renderItem(w.icone(), 0, -2);
            g.pose().popPose();
            // même milieu des capitales que l'ancien texte 11 agrandi 1,4 fois depuis ly + 14
            net(g, f, nom, rx + 40, ly + 14 + 1.4f * milieu(11) - milieu(15), Ui.argb(w.rang() > 0 ? c : Ui.TEXT, 255));

            int y = ly + 40;
            if (!w.description().isEmpty()) {
                // lignes plafonnees : l'acces, la regle et le bouton restent a leur place (« … » sur la derniere)
                List<FormattedText> lignes = f.getSplitter().splitLines(Ui.lit(w.description(), Ui.SMALL), rw - 28, Style.EMPTY);
                int maxLignes = Math.max(1, (lh - 126) / 10);
                for (int i = 0; i < Math.min(lignes.size(), maxLignes); i++) {
                    String s = lignes.get(i).getString();
                    if (i == maxLignes - 1 && lignes.size() > maxLignes) s = Ui.ellipsis(f, s + " " + lignes.get(i + 1).getString(), Ui.SMALL, rw - 28);
                    g.drawString(f, Ui.lit(s, Ui.SMALL), rx + 14, y, Ui.argb(Ui.MUTED, 255), false);
                    y += 10;
                }
            }
            Ui.section(g, f, t("acces"), rx + 14, Math.max(y + 8, ly + 70), rw - 28);
            int ya = Math.max(y + 8, ly + 70) + 16;
            Grade gr = grade(w.rang());
            String acces = w.rang() >= ReseauGrades.VueWarp.STAFF ? t("staff_seul") : gr == null ? t("tous") : Component.translatable("gui.heraliz_grades.warps.grade_min", gr.nomSansCouleur()).getString();
            Ui.soft(g, rx + 14, ya + 2, 6, 6, Ui.argb(c, 255));
            g.drawString(f, Ui.lit(acces, Ui.SMALL), rx + 26, ya, Ui.argb(Ui.TEXT, 255), false);
            Ui.chip(g, f, t(w.permis() ? "ouvert" : "ferme"), rx + rw - 14 - (int) Ui.spacedWidth(f, t(w.permis() ? "ouvert" : "ferme")
                    .toUpperCase(Locale.ROOT), Ui.SMALL, 0.6f) - 10, ya - 1, w.permis() ? Ui.OK : Ui.FAINT);
        }

        super.render(g, mx, my, pt);
    }

    /**
     * Aucun warp : état vide centré dans le panneau de droite, titre en gras ; pour le staff seulement, une ligne d'aide en
     * petit gris (la commande qui pose un warp ; le serveur garde seul le droit de l'utiliser).
     */
    private void vide(GuiGraphics g, Font f, int x, int y, int w, int h) {
        boolean staff = Minecraft.getInstance().player != null && Minecraft.getInstance().player.hasPermissions(2);
        List<FormattedCharSequence> aide = staff ? f.split(Ui.lit(t("vide_aide_staff"), Ui.SMALL), w - 60) : List.of();
        // bloc centré : titre (milieu des capitales) 14 au-dessus de la première ligne d'aide, lignes de 10 ; seul, au milieu
        float cx = x + w / 2f, cyTitre = aide.isEmpty() ? y + h / 2f + 14 : y + h / 2f + 6 - (aide.size() - 1) * 5f;
        Pictogrammes.dessiner(g, Pictogrammes.REPERE, cx - 13, cyTitre - 40, 26, Ui.argb(Ui.FAINT, 255));
        Component titre = Ui.lit(t("vide_titre"), Ui.BOLD);
        net(g, f, titre, cx - f.width(titre) / 2f, cyTitre - milieu(11), Ui.argb(Ui.TEXT, 255));
        for (int i = 0; i < aide.size(); i++) {
            FormattedCharSequence l = aide.get(i);
            net(g, f, l, cx - f.width(l) / 2f, cyTitre + 14 + i * 10 - milieu(9), Ui.argb(Ui.MUTED, 255));
        }
    }

    // ------------------------------------------------------------------ texte à sa vraie taille, posé net
    /** Milieu des capitales sous le point de dessin, polices DM Sans du mod (décalage 1) : taille x 0,49309 - 1. */
    private static float milieu(float taille) {
        return taille * 0.49309f - 1f;
    }

    /** Texte dessiné à sa vraie taille, posé sur un point entier de l'écran ; (x, y) = point de dessin. */
    private static void net(GuiGraphics g, Font f, Component c, float x, float y, int argb) {
        g.pose().pushPose();
        Ui.placer(g, x, y);
        g.drawString(f, c, 0, 0, argb, false);
        g.pose().popPose();
    }

    /** Ligne déjà coupée, posée comme {@link #net(GuiGraphics, Font, Component, float, float, int)}. */
    private static void net(GuiGraphics g, Font f, FormattedCharSequence l, float x, float y, int argb) {
        g.pose().pushPose();
        Ui.placer(g, x, y);
        g.drawString(f, l, 0, 0, argb, false);
        g.pose().popPose();
    }
}
