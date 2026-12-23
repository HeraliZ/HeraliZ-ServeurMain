package fr.heraliz.clashwar.tournoi.client;

import fr.heralisz.clans.model.Banniere;
import fr.heraliz.clashwar.HeralizClashWar;
import fr.heraliz.clashwar.client.kit.TexteNet;
import fr.heraliz.clashwar.tournoi.net.VueTableau;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import fr.heraliz.noyau.client.kit.Ui;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.resources.ResourceLocation;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.UUID;

/**
 * Rencontres du tournoi posées dans un rectangle : les deux moitiés du tableau convergent vers la finale, au centre. Les
 * positions et les textes sont préparés une fois (nouvelle vue, nouvelle taille), puis dessinés sans rien mesurer. Sert au
 * mur de la salle d'attente ({@link PeintreTableau}) et à l'écran {@code /clashwar tableau} ({@link EcranTableau}), chacun
 * à sa vraie taille (23/12 : l'écran montrait l'image du mur réduite, ses textes faisaient 5 unités).
 */
final class PlanTableau {
    /** Ligne d'équipe (survol, clic) : rectangle, équipe, rencontre (tour, index), vrai si elle se joue en direct. */
    record Zone(int x, int y, int w, int h, int equipe, int tour, int index, boolean direct) {
        boolean dedans(double mx, double my) {
            return mx >= x && my >= y && mx < x + w && my < y + h;
        }
    }

    private record Lien(int x0, int y0, int x1, int y1, int argb) {
    }

    private record Boite(int x, int y, int w, int ligneH, boolean direct, boolean finale) {
    }

    private record Ligne(int x, int y, int w, int h, int couleur, boolean gagne, boolean perdu, boolean coche, @Nullable Banniere banniere) {
    }

    private record Texte(TexteNet t, float x, float cy, int argb, int align) {
    }

    /** Hauteur des titres de colonnes, au-dessus des rencontres. */
    private static final int TITRES = 14;
    /** Couleur de la 3e place. */
    private static final int BRONZE = 0xD08A4E;
    private static final ResourceLocation GRAS_13 = HeralizClashWar.id("ui_bold_13");

    private final List<Lien> liens = new ArrayList<>();
    private final List<Boite> boites = new ArrayList<>();
    private final List<Ligne> lignes = new ArrayList<>();
    private final List<Texte> textes = new ArrayList<>();
    private final List<Zone> zones = new ArrayList<>();
    /** Étiquettes « Direct » (rectangle dans l'ordre x, y, largeur). */
    private final List<int[]> directs = new ArrayList<>();
    @Nullable
    private Banniere champion;
    private int championX, championY;

    private final VueTableau v;
    private final int moi;
    /** Écriture des équipes, la même dans toutes les cases : grasse ou petite, avec ou sans les crochets du tag. */
    private boolean petit, sansCrochets;
    /** Colonnes étroites (32 équipes et plus) : marges réduites. */
    private static final int ETROIT = 70;

    /** Hauteur utile des rencontres, titres compris : ce que demandent le premier tour et la finale (jouée : avec sa bannière). */
    static int hauteur(VueTableau v, int max) {
        int premiers = v.tours().isEmpty() ? 1 : Math.max(1, v.tours().get(0).size() / 2);
        VueTableau.Rencontre f = v.rencontre(v.tours().size() - 1, 0);
        return Math.min(max, TITRES + Math.max(f != null && f.finie() ? 218 : 152, premiers * 54));
    }

    PlanTableau(VueTableau v, @Nullable UUID joueur, int x, int y, int w, int h) {
        this.v = v;
        int m = -1;
        if (joueur != null) for (int i = 0; i < v.equipes().size(); i++) if (v.equipes().get(i).uuids().contains(joueur)) m = i;
        moi = m;
        List<List<VueTableau.Rencontre>> tours = v.tours();
        int nb = tours.size(), yb = y + TITRES, hb = h - TITRES, milieu = yb + hb / 2;
        if (nb == 1) {
            int l = Math.min(220, w);
            finale(tours.get(0).get(0), 0, x + (w - l) / 2, milieu, l);
            return;
        }
        int colonnes = 2 * nb - 1, ecart = colonnes > 7 ? 8 : colonnes > 5 ? 12 : 20, finaleL = colonnes > 7 ? 100 : colonnes > 5 ? 124 : 156;
        int colL = Math.min(176, (w - finaleL - (colonnes - 1) * ecart) / (colonnes - 1));
        int x0 = x + (w - (colonnes - 1) * (colL + ecart) - finaleL) / 2, x1 = x0 + (colonnes - 1) * (colL + ecart) + finaleL;
        int ligneH = Math.max(7, Math.min(18, hb / Math.max(1, tours.get(0).size() / 2) / 2 - 3));
        ecriture(colL - retrait(colL, ligneH) - reserve(colL), ligneH);
        titres(tours, nb, colL, ecart, x0, x1, y + 5);
        int finaleX = x0 + (nb - 1) * (colL + ecart);
        for (int t = 0; t < nb - 1; t++) {
            List<VueTableau.Rencontre> l = tours.get(t);
            int parCote = Math.max(1, l.size() / 2);
            float creneau = hb / (float) parCote;
            for (int i = 0; i < l.size(); i++) {
                boolean gauche = i < parCote;
                int k = gauche ? i : i - parCote;
                int bx = gauche ? x0 + t * (colL + ecart) : x1 - (t + 1) * colL - t * ecart, cy = Math.round(yb + (k + 0.5f) * creneau);
                // vers la rencontre suivante : au milieu de deux, puis la finale
                int sy = t + 1 < nb - 1 ? Math.round(yb + (k / 2 + 0.5f) * creneau * 2) : milieu;
                int sx = t + 1 < nb - 1 ? (gauche ? bx + colL + ecart : bx - ecart) : gauche ? finaleX : finaleX + finaleL;
                VueTableau.Rencontre r = l.get(i);
                boolean connu = r.gagnant >= 0 && r.gagnant < v.equipes().size();
                liens.add(new Lien(gauche ? bx + colL : bx, cy, sx, sy, connu ? Ui.argb(v.equipes().get(r.gagnant).couleur(), 190) : Ui.argb(0xFFFFFF, 46)));
                boite(r, t, i, bx, cy - ligneH, colL, ligneH, false, creneau - 2 * ligneH >= 20);
            }
        }
        finale(tours.get(nb - 1).get(0), nb - 1, finaleX, milieu, finaleL);
        VueTableau.Rencontre tr = v.troisieme();
        if (tr != null && tr.statut != 3) {
            int l = Math.min(finaleL, 120), bx = finaleX + (finaleL - l) / 2, by = yb + hb - 30;
            texte(Ui.SMALL, 9, tr("clashwar.tour.troisieme").toUpperCase(Locale.ROOT), finaleL + 2 * ecart, bx + l / 2f, by - 7, Ui.argb(BRONZE, 255), 0);
            boite(tr, nb - 1, 1, bx, by, l, 15, false, false);
        }
    }

    // ------------------------------------------------------------------ préparation
    private static String tr(String cle, Object... args) {
        return PeintreTableau.tr(cle, args);
    }

    private TexteNet texte(ResourceLocation police, int taille, String s, float max, float x, float cy, int argb, int align) {
        TexteNet t = TexteNet.ui(police, taille).texte(s, max);
        textes.add(new Texte(t, x, cy, argb, align));
        return t;
    }

    /** Marge à gauche de la bannière, puis place prise à gauche et à droite du nom. */
    private static int marge(int w) {
        return w < ETROIT ? 4 : 7;
    }

    private static int retrait(int w, int ligneH) {
        return ligneH < 11 ? 7 : marge(w) + banniereL(ligneH) + (w < ETROIT ? 3 : 5);
    }

    private static int reserve(int w) {
        return w < ETROIT ? 10 : 14;
    }

    private static int banniereL(int ligneH) {
        return Math.round((ligneH - 5) * 2 / 3f);
    }

    private static String nom(String libelle, boolean sansCrochets) {
        return sansCrochets ? libelle.replace("[", "").replace("]", "") : libelle;
    }

    /** La plus grande écriture où toutes les équipes tiennent dans {@code max} unités. */
    private void ecriture(int max, int ligneH) {
        for (int essai = ligneH < 13 ? 2 : 0; essai < 4; essai++) {
            petit = essai >= 2;
            sansCrochets = essai % 2 == 1;
            TexteNet t = petit ? TexteNet.ui(Ui.SMALL, 9) : TexteNet.ui(Ui.BOLD, 11);
            boolean tient = true;
            for (VueTableau.Equipe e : v.equipes()) if (t.mesurer(nom(e.libelle(), sansCrochets)) > max) tient = false;
            if (tient) return;
        }
    }

    /** Nom de chaque tour au-dessus de ses deux colonnes : en entier s'ils tiennent tous, sinon en court (« 1/8 »). */
    private void titres(List<List<VueTableau.Rencontre>> tours, int nb, int colL, int ecart, int x0, int x1, float cy) {
        TexteNet t = TexteNet.ui(Ui.SMALL, 9);
        boolean court = false;
        for (int i = 0; i < nb - 1; i++) if (t.mesurer(tr("clashwar.tour." + v.cleTour(i)).toUpperCase(Locale.ROOT)) > colL + ecart - 4) court = true;
        for (int i = 0; i < nb - 1; i++) {
            String nom = tr((court ? "clashwar.tour.court." : "clashwar.tour.") + v.cleTour(i)).toUpperCase(Locale.ROOT);
            int c = Ui.argb(i == v.tourCourant() && v.etat() == VueTableau.Etat.EN_COURS ? 0xFFFFFF : Ui.MUTED, 255);
            texte(Ui.SMALL, 9, nom, colL + ecart, x0 + i * (colL + ecart) + colL / 2f, cy, c, 0);
            texte(Ui.SMALL, 9, nom, colL + ecart, x1 - (i + 1) * colL - i * ecart + colL / 2f, cy, c, 0);
        }
    }

    /** Case d'une rencontre : équipe A en haut, équipe B en bas. */
    private void boite(VueTableau.Rencontre r, int tour, int index, int x, int y, int w, int ligneH, boolean finale, boolean etiquette) {
        boites.add(new Boite(x, y, w, ligneH, r.enCours(), finale));
        ligne(r, tour, index, r.a, r.vivantsA, r.totalA, x, y, w, ligneH, finale);
        ligne(r, tour, index, r.b, r.vivantsB, r.totalB, x, y + ligneH, w, ligneH, finale);
        if (r.enCours() && etiquette) {
            TexteNet t = TexteNet.ui(Ui.SMALL, 9).texte(tr("clashwar.mur.direct").toUpperCase(Locale.ROOT));
            int l = (int) Math.ceil(t.largeur()) + 8;
            directs.add(new int[]{x + w - l, y - 11, l});
            textes.add(new Texte(t, x + w - l / 2f, y - 5.5f, 0xFFFFFFFF, 0));
        }
    }

    private void ligne(VueTableau.Rencontre r, int tour, int index, int equipe, int manches, int total, int x, int y, int w, int h, boolean finale) {
        float cy = y + h / 2f;
        if (equipe < 0 || equipe >= v.equipes().size()) {
            texte(Ui.SMALL, 9, r.statut == 3 ? tr("clashwar.mur.exempt") : "—", w - 12, x + 7, cy, Ui.argb(Ui.FAINT, 255), -1);
            return;
        }
        VueTableau.Equipe e = v.equipes().get(equipe);
        boolean gagne = r.gagnant == equipe, perdu = r.finie() && r.gagnant >= 0 && !gagne;
        // à droite : manches gagnées en direct, F (forfait), coche du vainqueur
        boolean score = r.enCours() && total > 0, forfait = gagne && r.statut == 2 && r.forfait, coche = gagne && r.statut == 2 && !r.forfait;
        zones.add(new Zone(x, y, w, h, equipe, tour, index, r.enCours()));
        lignes.add(new Ligne(x, y, w, h, e.couleur(), gagne, perdu, coche, h < 11 ? null : e.banniere()));
        if (score) texte(Ui.BOLD, 11, String.valueOf(manches), 20, x + w - (w < ETROIT ? 4 : 6), cy, Ui.argb(manches >= total - 1 ? Ui.OR : Ui.TEXT, 255), 1);
        else if (forfait) texte(Ui.BOLD, 11, "F", 20, x + w - (w < ETROIT ? 4 : 6), cy, Ui.argb(Ui.AMBRE, 255), 1);
        int tx = x + retrait(w, h), place = x + w - (score || forfait || coche ? reserve(w) : 3) - tx;
        boolean mien = equipe == moi, p = petit && !finale;
        int couleur = perdu ? Ui.FAINT : mien ? Ui.mix(e.couleur(), 0xFFFFFF, 0.45f) : Ui.TEXT;
        TexteNet t = texte(p ? Ui.SMALL : Ui.BOLD, p ? 9 : 11, nom(e.libelle(), sansCrochets && !finale), place, tx, cy, Ui.argb(couleur, 255), -1);
        // le nom du clan à la suite du tag, dans les cases larges
        float reste = place - t.largeur() - 5;
        if (w >= 110 && reste > 24) texte(Ui.SMALL, 9, e.nomClan(), reste, tx + t.largeur() + 5, cy, Ui.argb(perdu ? Ui.FAINT : Ui.MUTED, 255), -1);
    }

    /** Finale : case plus haute, cerclée d'or ; jouée, la bannière du champion au-dessus et ses joueurs dessous. */
    private void finale(VueTableau.Rencontre r, int tour, int x, int milieu, int w) {
        int h = 20, y = milieu - h;
        float cx = x + w / 2f;
        texte(GRAS_13, 13, tr("clashwar.tour.finale").toUpperCase(Locale.ROOT), w + 40, cx, y - 12, Ui.argb(Ui.OR, 255), 0);
        boite(r, tour, 0, x, y, w, h, true, false);
        if (r.finie() && r.gagnant >= 0 && r.gagnant < v.equipes().size()) {
            VueTableau.Equipe c = v.equipes().get(r.gagnant);
            champion = c.banniere();
            championX = Math.round(cx) - 18;
            championY = y - 22 - 54;
            texte(Ui.SMALL, 9, tr("clashwar.mur.champion").toUpperCase(Locale.ROOT), w + 40, cx, championY - 7, Ui.argb(Ui.OR, 255), 0);
            texte(Ui.BOLD, 11, c.nomClan(), w + 16, cx, milieu + h + 10, Ui.argb(c.couleur(), 255), 0);
            texte(Ui.SMALL, 9, String.join(" · ", c.joueurs()), w + 16, cx, milieu + h + 21, Ui.argb(Ui.MUTED, 255), 0);
        }
    }

    // ------------------------------------------------------------------ dessin
    /**
     * Dessine le plan.
     *
     * @param px pixels d'écran par unité (finesse des bannières)
     */
    void dessiner(GuiGraphics g, float px) {
        for (Lien l : liens) {
            int xm = (l.x0 + l.x1) / 2;
            g.fill(Math.min(l.x0, xm), l.y0, Math.max(l.x0, xm) + 1, l.y0 + 1, l.argb);
            g.fill(xm, Math.min(l.y0, l.y1), xm + 1, Math.max(l.y0, l.y1) + 1, l.argb);
            g.fill(Math.min(xm, l.x1), l.y1, Math.max(xm, l.x1), l.y1 + 1, l.argb);
        }
        for (Boite b : boites) {
            int h = b.ligneH * 2;
            Ui.soft(g, b.x, b.y, b.w, h, 0xFF12151C);
            if (b.finale) Ui.soft(g, b.x, b.y, b.w, h, Ui.argb(Ui.OR, 20));
            Ui.softOutline(g, b.x + 1, b.y + 1, b.w - 2, h - 2, b.direct ? Ui.argb(Ui.DANGER, 220) : b.finale ? Ui.argb(Ui.OR, 170) : Ui.argb(0xFFFFFF, 34));
            g.fill(b.x + 4, b.y + b.ligneH, b.x + b.w - 4, b.y + b.ligneH + 1, Ui.argb(0xFFFFFF, 22));
        }
        for (Ligne l : lignes) {
            if (l.gagne) g.fill(l.x + 1, l.y + 1, l.x + l.w - 1, l.y + l.h - 1, Ui.argb(l.couleur, 40));
            if (l.gagne || l.banniere == null) g.fill(l.x + 1, l.y + 1, l.x + 3, l.y + l.h - 1, Ui.argb(l.couleur, l.perdu ? 110 : 240));
            if (l.banniere != null) PeintreTableau.banniere(g, l.banniere, l.x + marge(l.w), l.y + 3, banniereL(l.h), l.h - 5, px, l.perdu ? 0.5f : 1f);
            if (l.coche) {
                int t = Math.min(8, l.h - 2);
                Pictogrammes.dessiner(g, Pictogrammes.COCHE, l.x + l.w - (l.w < ETROIT ? 2 : 4) - t, l.y + (l.h - t) / 2f, t, Ui.argb(Ui.mix(l.couleur, 0xFFFFFF, 0.35f), 255));
            }
        }
        for (int[] d : directs) Ui.soft(g, d[0], d[1], d[2], 11, Ui.argb(0xC9343B, 255));
        if (champion != null) PeintreTableau.banniere(g, champion, championX, championY, 36, 54, px, 1f);
        for (Texte t : textes) t.t.ajouter(g, t.x, t.cy, t.argb, t.align, false);
        g.flush();
    }

    /** Éclaire toutes les lignes de l'équipe survolée (son parcours), un peu plus celle sous la souris ; {@code k} de 0 à 1. */
    void eclairer(GuiGraphics g, Zone z, float k) {
        for (Zone a : zones) {
            if (a.equipe == z.equipe) Ui.soft(g, a.x + 1, a.y + 1, a.w - 2, a.h - 1, Ui.argb(0xFFFFFF, Math.round((a.equals(z) ? 34 : 18) * k)));
        }
    }

    /** Équipe sous la souris, ou null. */
    @Nullable
    Zone zone(double mx, double my) {
        for (Zone z : zones) if (z.dedans(mx, my)) return z;
        return null;
    }
}
