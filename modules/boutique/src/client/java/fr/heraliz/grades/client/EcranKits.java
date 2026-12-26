package fr.heraliz.grades.client;

import fr.heraliz.noyau.client.kit.Noms;
import fr.heraliz.grades.Grade;
import fr.heraliz.grades.client.kit.Echelle;
import fr.heraliz.grades.client.kit.HzButton;
import fr.heraliz.grades.client.kit.SonsUi;
import fr.heraliz.grades.client.kit.Ui;
import fr.heraliz.noyau.client.kit.Anim;
import fr.heraliz.noyau.client.kit.Jauge;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import fr.heraliz.grades.reseau.ReseauGrades;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;

import java.util.List;

/**
 * Menu /kit (maquette validée, style des écrans de clan ; échelle forcée, canevas 640 x 360) : à gauche la liste des
 * kits, à droite le kit choisi (nom en couleur du grade, contenu, recharge, bouton). Le menu n'affiche que ce que le
 * serveur envoie et ne fait que DEMANDER le kit : le serveur décide de tout. Grands textes dans des polices à leur vraie
 * taille, posés sur un point de l'écran (règle du 23/10 : jamais de texte agrandi, il deviendrait flou).
 * <p>
 * 18/11 (retour du propriétaire : « pas besoin d'avoir autant de texte, c'est très intuitif ») : plus de sous-titre ni de
 * phrase sous le nom du kit (elle répétait la pastille, le bas du panneau et le bouton) ; le contenu remonte d'autant.
 * <p>
 * 23/12 : un seul panneau (titre et croix de la charte), à la hauteur de ce qu'il contient (avant : la moitié vide) ; état de
 * chaque kit par son pictogramme (coche, horloge, cadenas), ligne choisie qui glisse, bouton doré.
 */
public final class EcranKits extends Screen {
    private static final int LISTE_L = 170, LIGNE_H = 32, CASE = 18, LIGNE_OBJET = 22;
    /** Police grasse à sa vraie taille : nom du kit choisi, 15. */
    private static final ResourceLocation NOM = new ResourceLocation("heraliz_grades", "ui_nom");
    /** Marge du panneau autour de la liste et du kit choisi. */
    private static final int M = 14;

    private ReseauGrades.EtatKits etat;
    private long recuA;
    private int choix, defile;
    private boolean attente;
    private HzButton bouton;
    private int px, py, pw, ph;
    private String etatBouton = "";
    /** Temps réel : ligne choisie qui glisse, jauge de la recharge. */
    private final Anim.Horloge horloge = new Anim.Horloge();
    private final Jauge jauge = new Jauge();
    private float glisse = -1;

    private EcranKits(ReseauGrades.EtatKits etat) {
        super(Component.translatable("gui.heraliz_grades.kits.titre"));
        recevoirEtat(etat);
        for (int i = 0; i < etat.kits().size(); i++) {
            if (etat.kits().get(i).id().equals(etat.kitJoueur())) choix = i;
        }
    }

    /** Paquet reçu du serveur : ouvre le menu, ou met à jour celui qui est ouvert. */
    public static void recevoir(ReseauGrades.EtatKits e) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.screen instanceof EcranKits k) {
            k.recevoirEtat(e);
            k.majBouton();
        } else if (e.ouvrir()) {
            SonsUi.ouvrir(0.6F);
            mc.setScreen(new EcranKits(e));
        }
    }

    private void recevoirEtat(ReseauGrades.EtatKits e) {
        etat = e;
        recuA = System.currentTimeMillis();
        attente = false;
        if (choix >= e.kits().size()) choix = 0;
    }

    private static String t(String cle, Object... args) {
        return Component.translatable("gui.heraliz_grades.kits." + cle, args).getString();
    }

    private ReseauGrades.VueKit choisi() {
        return etat.kits().isEmpty() ? null : etat.kits().get(choix);
    }

    private static boolean soutien(ReseauGrades.VueKit k) {
        return k != null && Grade.SOUTIEN.id.equals(k.grade());
    }

    /** Titre d'un kit : son nom (réglé dans l'éditeur des grades), sinon le nom du grade. */
    private static Component titre(ReseauGrades.VueKit k) {
        return k.nom() == null || k.nom().isBlank() ? nom(k.grade()) : Component.literal(k.nom());
    }

    private long reste(ReseauGrades.VueKit k) {
        return Math.max(0, k.resteMs() - (System.currentTimeMillis() - recuA));
    }

    private static int couleur(String id) {
        Grade g = Grade.parId(id);
        return g == null ? Ui.ACCENT_NEUTRE : g.couleur;
    }

    private static Component nom(String id) {
        Grade g = Grade.parId(id);
        return g == null ? Component.literal(id) : g.nom();
    }

    /** Durée lisible : « 1 j 3 h », « 2 j », « 7 h 05 », « 7 h », « 12 min », « 40 s ». */
    private static String duree(long ms) {
        long s = Math.max(0, (ms + 999) / 1000), min = s / 60, h = min / 60, j = h / 24;
        if (j >= 1 && h % 24 == 0) return Component.translatable("item.heraliz_grades.bon.duree.j", j).getString();
        if (j >= 1) return Component.translatable("gui.heraliz_grades.duree.jh", j, h % 24).getString();
        if (h >= 1 && min % 60 == 0) return Component.translatable("item.heraliz_grades.bon.duree.h", h).getString();
        if (h >= 1) return Component.translatable("gui.heraliz_grades.duree.hm", h, String.format(java.util.Locale.ROOT, "%02d", min % 60)).getString();
        if (min >= 1) return Component.translatable("gui.heraliz_grades.duree.min", min).getString();
        return Component.translatable("gui.heraliz_grades.duree.s", s).getString();
    }

    /** Lignes de kits qui tiennent dans la liste (le reste a la molette, comme le menu /warp). */
    private int visibles() {
        return Math.max(1, (ph - 34 - 34) / (LIGNE_H + 4));
    }

    // ------------------------------------------------------------------ mise en page
    @Override
    protected void init() {
        Echelle.forcer(this, 560, 300);
        pw = Math.min(560, width - 32);
        // hauteur du contenu : la liste des kits, ou le kit le plus rempli (la même pour tous : rien ne saute d'un kit à l'autre)
        int objets = 0;
        for (ReseauGrades.VueKit k : etat.kits()) objets = Math.max(objets, k.objets().size());
        int liste = 32 + etat.kits().size() * (LIGNE_H + 4), contenu = 48 + Math.min(objets, 7) * LIGNE_OBJET + 14 + 52;
        ph = Math.min(34 + Math.max(176, Math.max(liste, contenu)), height - 40);
        px = (width - pw) / 2;
        py = (height - ph) / 2 - 2;
        // le kit choisi reste visible
        int max = Math.max(0, etat.kits().size() - visibles());
        if (choix < defile) defile = choix;
        else if (choix >= defile + visibles()) defile = choix - visibles() + 1;
        defile = Math.max(0, Math.min(max, defile));
        int rx = px + LISTE_L + 10, rw = pw - LISTE_L - 10, bas = py + ph - 14;
        bouton = addRenderableWidget(new HzButton(rx + 14, bas - 20, rw - 28, 20, Component.empty(), Ui.OR, this::demander)
                .look(HzButton.Look.PRIMARY));
        etatBouton = "";
        majBouton();
    }

    private void demander() {
        ReseauGrades.VueKit k = choisi();
        if (k == null || attente) return;
        attente = true;
        ReseauGrades.CANAL.sendToServer(new ReseauGrades.Recuperer(k.id()));
        majBouton();
    }

    /** Libellé et état du bouton (appelé au changement de kit, à chaque tick pour la fin de la recharge). */
    private void majBouton() {
        if (bouton == null) return;
        ReseauGrades.VueKit k = choisi();
        bouton.visible = k != null;
        if (k == null) return;
        boolean sien = k.debloque(), pret = sien && reste(k) <= 0;
        String cle = !sien ? "non_debloque" : attente ? "attente_serveur" : pret ? "recuperer" : "en_recharge";
        String nouvel = cle + ":" + k.id();
        if (nouvel.equals(etatBouton)) return;
        etatBouton = nouvel;
        bouton.setMessage(Component.literal(t(cle)));
        bouton.active = pret && !attente;
    }

    @Override
    public void tick() {
        super.tick();
        majBouton();
    }

    @Override
    public boolean mouseClicked(double mx, double my, int b) {
        if (b == 0 && Ui.surCroix(mx, my, px + pw + M - 22, py + 1)) {
            SonsUi.clic(0.6F);
            onClose();
            return true;
        }
        int lx = px, ly = py + 34;
        for (int i = defile; i < Math.min(etat.kits().size(), defile + visibles()); i++) {
            int y = ly + 26 + (i - defile) * (LIGNE_H + 4);
            if (mx >= lx + 8 && mx < lx + LISTE_L - 8 && my >= y && my < y + LIGNE_H) {
                if (choix != i) {
                    choix = i;
                    SonsUi.clic(0.6F);
                    majBouton();
                }
                return true;
            }
        }
        return super.mouseClicked(mx, my, b);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double delta) {
        int max = Math.max(0, etat.kits().size() - visibles());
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

        // en-tête
        Ui.glass(g, px - M, py - 7, pw + 2 * M, ph + 7 + M);
        Ui.titre(g, f, t("titre"), px, py + 2);
        if (!etat.kitJoueur().isEmpty()) {
            Component droite = Ui.in(Component.literal(t("ton_kit").toUpperCase(java.util.Locale.ROOT) + "  ·  "), Ui.SMALL)
                    .append(Ui.in(nom(etat.kitJoueur().split("/")[0]).copy(), Ui.BOLD));
            Ui.right(g, f, droite, px + pw + M - 32, py + 4, Ui.argb(Ui.MUTED, 255));
        }
        Ui.croix(g, f, px + pw + M - 22, py + 1, Ui.surCroix(mx, my, px + pw + M - 22, py + 1));
        Ui.hairline(g, px, px + pw, py + 24, 0xFFFFFF, 60, true, true);

        // liste
        int lx = px, ly = py + 34, lh = ph - 34;
        Ui.glass(g, lx, ly, LISTE_L, lh, 110);
        Ui.section(g, f, t("liste"), lx + 10, ly + 10, LISTE_L - 20);
        int max = Math.max(0, etat.kits().size() - visibles());
        defile = Math.max(0, Math.min(max, defile));
        // ligne choisie : elle glisse d'un kit à l'autre
        glisse = glisse < 0 ? choix : Anim.lisser(glisse, choix, horloge.dt(), 20f);
        int sy0 = ly + 26 + Math.round((glisse - defile) * (LIGNE_H + 4));
        if (!etat.kits().isEmpty() && sy0 >= ly + 20 && sy0 + LIGNE_H <= ly + lh - 2) {
            Ui.soft(g, lx + 8, sy0, LISTE_L - 16, LIGNE_H, Ui.argb(Ui.OR, 26));
            Ui.softOutline(g, lx + 9, sy0 + 1, LISTE_L - 18, LIGNE_H - 2, Ui.argb(Ui.OR, 120));
        }
        for (int i = defile; i < Math.min(etat.kits().size(), defile + visibles()); i++) {
            ReseauGrades.VueKit k = etat.kits().get(i);
            int y = ly + 26 + (i - defile) * (LIGNE_H + 4), x0 = lx + 8, w = LISTE_L - 16;
            boolean survol = mx >= x0 && mx < x0 + w && my >= y && my < y + LIGNE_H;
            if (survol && i != choix) Ui.soft(g, x0, y, w, LIGNE_H, Ui.argb(0xFFFFFF, 14));
            boolean sien = k.debloque();
            long resteK = reste(k);
            boolean pret = sien && resteK <= 0;
            Pictogrammes.dessiner(g, !sien ? Pictogrammes.CADENAS : pret ? Pictogrammes.COCHE : Pictogrammes.HORLOGE, x0 + 7, y + LIGNE_H / 2f - 6, 12,
                    Ui.argb(!sien ? Ui.MUTED : pret ? Ui.OK : Ui.AMBRE, 255));
            // 25/10 (audit des écrans) : nom entier sur sa ligne (avant : coupé par la pastille, « Kit Roi de la Zo… »),
            // état en petites capitales dessous, avec le temps restant pendant la recharge
            net(g, f, Ui.in(Component.literal(Ui.ellipsis(f, titre(k).getString(), Ui.BOLD, w - 34)), Ui.BOLD), x0 + 26, y + 11 - milieu(11),
                    Ui.argb(sien ? couleur(k.grade()) : Ui.MUTED, 255));
            String etatKit = t(!sien ? "verrou" : pret ? "pret" : "attente") + (sien && !pret ? "  ·  " + duree(resteK) : "");
            Ui.spaced(g, f, Ui.ellipsisSpaced(f, etatKit, Ui.SMALL, 0.6f, w - 34), Ui.SMALL, x0 + 26, y + 19,
                    Ui.argb(!sien ? Ui.MUTED : pret ? Ui.OK : Ui.AMBRE, 255), 0.6f);
        }
        // barre de defilement de la liste
        if (max > 0) {
            int hh = visibles() * (LIGNE_H + 4) - 4, th = Math.max(10, hh * visibles() / etat.kits().size());
            int ty = ly + 26 + (hh - th) * defile / max;
            g.fill(lx + LISTE_L - 4, ty, lx + LISTE_L - 3, ty + th, Ui.argb(0xFFFFFF, 90));
        }
        if (etat.kits().isEmpty()) Ui.spaced(g, f, t("aucun"), Ui.SMALL, lx + 10, ly + 28, Ui.argb(Ui.MUTED, 255), 0.6f);

        // kit choisi
        int rx = px + LISTE_L + 10, rw = pw - LISTE_L - 10;
        Ui.glass(g, rx, ly, rw, lh, 110);
        ReseauGrades.VueKit k = choisi();
        ItemStack survole = ItemStack.EMPTY;
        if (k != null) {
            int c = couleur(k.grade());
            boolean sien = k.debloque();
            // nom en gras 15 : même milieu des capitales que l'ancien texte 11 agrandi 1,4 fois depuis ly + 12
            Component nomKit = Ui.in(titre(k).copy(), NOM);
            net(g, f, nomKit, rx + 14, ly + 12 + 1.4f * milieu(11) - milieu(15), Ui.argb(c, 255));
            int nw = f.width(nomKit);
            Ui.chip(g, f, t(sien ? "debloque" : "non_debloque"), rx + 14 + nw + 10, ly + 13, sien ? Ui.OK : Ui.MUTED);

            // contenu en liste (25/10, audit des écrans : des icônes seules ne disent pas ce qu'il y a) : case, nom,
            // quantité ; deux colonnes s'il ne tient pas en une, « + N autres » au-delà ; 18/11 : juste sous le nom
            Ui.section(g, f, t("contenu"), rx + 14, ly + 36, rw - 28);
            int haut = ly + 48, parColonne = Math.max(1, (ly + lh - 14 - 52 - haut) / LIGNE_OBJET);
            int colonnes = k.objets().size() > parColonne ? 2 : 1, cl = colonnes == 2 ? (rw - 28 - 12) / 2 : rw - 28;
            int montres = Math.min(k.objets().size(), parColonne * colonnes);
            if (montres < k.objets().size()) montres--;
            for (int i = 0; i < montres; i++) {
                int sx = rx + 14 + (i / parColonne) * (cl + 12), sy = haut + (i % parColonne) * LIGNE_OBJET;
                boolean survol = mx >= sx && mx < sx + cl && my >= sy && my < sy + CASE;
                if (survol) Ui.soft(g, sx - 3, sy - 1, cl + 6, CASE + 2, Ui.argb(0xFFFFFF, 8));
                Ui.soft(g, sx, sy, CASE, CASE, Ui.argb(0x000000, 90));
                Ui.softOutline(g, sx + 1, sy + 1, CASE - 2, CASE - 2, Ui.argb(0xFFFFFF, survol ? 60 : 26));
                ItemStack s = k.objets().get(i);
                g.renderItem(s, sx + 1, sy + 1);
                String quantite = s.getCount() > 1 ? "×" + s.getCount() : "";
                float qw = quantite.isEmpty() ? 0 : f.width(Ui.lit(quantite, Ui.BOLD)) + 6;
                net(g, f, Ui.lit(Ui.ellipsis(f, Noms.de(s), Ui.FONT, (int) (cl - CASE - 8 - qw)), Ui.FONT), sx + CASE + 7,
                        sy + CASE / 2f - milieu(11), Ui.argb(Ui.TEXT, 255));
                if (!quantite.isEmpty()) {
                    net(g, f, Ui.lit(quantite, Ui.BOLD), sx + cl - f.width(Ui.lit(quantite, Ui.BOLD)), sy + CASE / 2f - milieu(11), Ui.argb(Ui.MUTED, 255));
                }
                if (survol) survole = s;
            }
            if (montres < k.objets().size()) {
                int i = montres, sx = rx + 14 + (i / parColonne) * (cl + 12), sy = haut + (i % parColonne) * LIGNE_OBJET;
                net(g, f, Ui.lit(Component.translatable("gui.heraliz_grades.kits.autres", k.objets().size() - montres).getString(), Ui.SMALL),
                        sx + CASE + 7, sy + CASE / 2f - milieu(9), Ui.argb(Ui.MUTED, 255));
            }

            // recharge
            int bas = ly + lh - 14;
            long reste = reste(k);
            String gauche, droite = "";
            float ratio;
            if (!sien) {
                gauche = soutien(k) ? t("reserve_soutien") : Component.translatable("gui.heraliz_grades.kits.reserve", nom(k.grade())).getString();
                ratio = 0;
            } else if (reste <= 0) {
                gauche = t("disponible");
                droite = Component.translatable("gui.heraliz_grades.kits.recharge", duree(k.rechargeMs())).getString();
                ratio = 1;
            } else {
                gauche = t("prochain");
                droite = duree(reste);
                ratio = k.rechargeMs() <= 0 ? 0 : 1f - (float) reste / k.rechargeMs();
            }
            Ui.spaced(g, f, gauche, Ui.SMALL, rx + 14, bas - 42, Ui.argb(Ui.MUTED, 255), 0.6f);
            if (!droite.isEmpty()) Ui.spacedRight(g, f, droite, Ui.SMALL, rx + rw - 14, bas - 42, Ui.argb(Ui.TEXT, 255), 0.6f);
            jauge.dessiner(g, rx + 14, bas - 31, rw - 28, 4, ratio, !sien ? Ui.FAINT : reste <= 0 ? Ui.OK : Ui.AMBRE);
        }

        super.render(g, mx, my, pt);
        if (!survole.isEmpty()) g.renderTooltip(f, survole, mx, my);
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
}
