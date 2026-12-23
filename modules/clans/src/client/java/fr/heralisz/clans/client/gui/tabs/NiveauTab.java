package fr.heralisz.clans.client.gui.tabs;

import fr.heralisz.clans.client.ClientClans;
import fr.heralisz.clans.client.gui.kit.HzButton;
import fr.heralisz.clans.client.gui.kit.Ui;
import fr.heralisz.clans.model.Arbre;
import fr.heralisz.clans.model.Avantages;
import fr.heralisz.clans.model.ClanSnapshot;
import fr.heralisz.clans.model.Niveaux;
import fr.heralisz.clans.model.SourceXp;
import fr.heralisz.clans.network.Packets;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.List;

/**
 * Niveau du clan (maquette validee du 21/10, arbre de la saison des clans du 22/10, refait le 23/12) : a gauche « Prochain
 * niveau » (jauge, XP qui manque, ce qu'il apporte) et « Gagner de l'XP » (les huit sources) ; a droite les ameliorations, une
 * ligne chacune : paliers, effet d'aujourd'hui et effet suivant en vert, puis AMELIORER en dore quand on peut l'acheter tout de
 * suite, sinon ce qui manque (niveau du clan, points ou herals). En tete, 03/11, la ligne Membres : places donnees par le niveau
 * du clan, rien a acheter. Chiffres : {@link Arbre} (les memes que le serveur, qui verifie tout). La place dans la saison, qui
 * etait en bas, est maintenant dans l'en-tete et l'apercu.
 */
public final class NiveauTab extends Tab {
    private static final int GAUCHE = 180, CARTE_H = 104, LIGNE = 12, ENTETE = 22, BOUTON_W = 76, BOUTON_H = 17;
    private final List<HzButton> boutons = new ArrayList<>();
    private int tx, tw, rang;

    @Override
    protected void construire() {
        boutons.clear();
        tx = x + GAUCHE + 8;
        tw = w - GAUCHE - 8;
        Arbre.Branche[] br = Arbre.Branche.values();
        rang = (h - ENTETE - 3) / (br.length + 1);
        for (int i = 0; i < br.length; i++) {
            Arbre.Branche b = br[i];
            // rang i + 1 : la ligne Membres (sans bouton) est en tete (03/11)
            HzButton bt = new HzButton(tx + tw - 8 - BOUTON_W, ligneY(i + 1) + (rang - BOUTON_H) / 2, BOUTON_W, BOUTON_H,
                    Component.translatable("gui.arbre.ameliorer"), Ui.OR, () -> envoyer(new Packets.AmeliorerC2S(b.id()))).look(HzButton.Look.PILL);
            ecran.ajouter(bt);
            boutons.add(bt);
        }
        majBoutons();
    }

    private int ligneY(int i) {
        return y + ENTETE + i * rang;
    }

    @Override
    public void tick() {
        majBoutons();
    }

    private void majBoutons() {
        Packets.ArbreSaisonS2C a = ClientClans.arbre();
        Arbre.Branche[] br = Arbre.Branche.values();
        for (int i = 0; i < boutons.size(); i++) boutons.get(i).visible = boutons.get(i).active = achetable(s, a, br[i]);
    }

    private static int palier(@Nullable Packets.ArbreSaisonS2C a, int i) {
        return a == null || i >= a.paliers().length ? 0 : a.paliers()[i];
    }

    /** Le prochain palier de cette branche peut-il etre achete tout de suite par ce joueur ? (memes regles que le serveur) */
    static boolean achetable(ClanSnapshot s, @Nullable Packets.ArbreSaisonS2C a, Arbre.Branche b) {
        int suivant = palier(a, b.ordinal()) + 1;
        return a != null && a.chef() && suivant <= b.max && a.pointsLibres() >= Arbre.coutPoints(b, suivant)
                && s.banque() >= Arbre.coutHerals(b, suivant) && s.niveau() >= Arbre.niveauRequis(b, suivant);
    }

    /** Premiere branche achetable tout de suite, null si aucune. */
    @Nullable
    static Arbre.Branche achetable(ClanSnapshot s, @Nullable Packets.ArbreSaisonS2C a) {
        if (a == null || !a.chef() || a.pointsLibres() <= 0) return null;
        for (Arbre.Branche b : Arbre.Branche.values()) if (achetable(s, a, b)) return b;
        return null;
    }

    /** Vrai quand le chef peut acheter une amelioration maintenant : point dore sur l'onglet. */
    public static boolean achatPossible(ClanSnapshot s, @Nullable Packets.ArbreSaisonS2C a) {
        return achetable(s, a) != null;
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        prochain(g);
        sources(g, mouseX, mouseY);
        arbre(g);
        if (dans(mouseX, mouseY, tx + 5, ligneY(0), tw - 10, rang)) ecran.infobulle(infobulleMembres());
    }

    /** « Prochain niveau » : jauge, XP qui manque et ce qu'il apporte. */
    private void prochain(GuiGraphics g) {
        int n = s.niveau(), wc = GAUCHE - 20;
        Ui.carte(g, x, y, GAUCHE, CARTE_H, false);
        Ui.caps(g, font, tr("gui.niveau.prochain"), x + 10, y + 12, Ui.MUTED, 1.0f, -1);
        if (n >= Niveaux.MAX) {
            Ui.texte(g, font, tr("gui.niveau_max"), Ui.GROS, x + 10, y + 30, Ui.OR);
            ecran.jauge("niveau").dessiner(g, x + 10, y + 42, wc, 5, 1, Ui.OR);
            return;
        }
        float ratio = s.xpSuivant() <= 0 ? 0 : s.xp() / (float) s.xpSuivant();
        Ui.texte(g, font, tr("gui.niveau.n", n + 1), Ui.GROS, x + 10, y + 29, Ui.OR);
        Ui.texte(g, font, Ui.lit((int) (100 * Math.min(1, ratio)) + " %", Ui.BOLD), Ui.BOLD, x + GAUCHE - 10, y + 30, Ui.argb(Ui.TEXT, 255), 1);
        ecran.jauge("niveau").dessiner(g, x + 10, y + 41, wc, 5, ratio, accent);
        Ui.texte(g, font, tr("gui.niveau.reste", Ui.nombre(Math.max(0, s.xpSuivant() - s.xp()))), Ui.SMALL, x + 10, y + 54, Ui.MUTED);
        float cy = y + 69;
        cy = gain(g, Pictogrammes.ETOILE, Ui.OR, tr("gui.niveau.gain.point"), cy);
        if (Arbre.niveauDonneMembre(n + 1)) cy = gain(g, Pictogrammes.MEMBRES, Ui.OK, tr("gui.niveau.gain.membres", Arbre.membresMax(n + 1)), cy);
        for (int p : Avantages.PALIERS) if (p == n + 1) cy = gain(g, Pictogrammes.DRAPEAU, accent, tr("gui.niveau.court." + p), cy);
    }

    private float gain(GuiGraphics g, int picto, int teinte, String texte, float cy) {
        if (cy > y + CARTE_H - 6) return cy;
        Pictogrammes.dessiner(g, picto, x + 10, cy - 5, 10, Ui.argb(teinte, 255));
        Ui.texte(g, font, Ui.ellipsis(font, texte, Ui.FONT, GAUCHE - 34), Ui.FONT, x + 25, cy, Ui.TEXT);
        return cy + 13;
    }

    /** Lignes de « Gagner de l'XP », dans l'ordre d'affichage. */
    private static final SourceXp[] ORDRE_XP = {SourceXp.QUETE, SourceXp.CAPTURE, SourceXp.TENUE, SourceXp.RAVITAILLEMENT, SourceXp.DON,
            SourceXp.JOUEUR, SourceXp.ZOMBIE, SourceXp.BOSS};

    /**
     * « Gagner de l'XP » : gains et plafonds du jour envoyes par le serveur (31/10) ; plafond atteint : « max du jour » a la place
     * du gain. Au survol, le plafond et ce que le clan a deja recu aujourd'hui.
     */
    private void sources(GuiGraphics g, int mouseX, int mouseY) {
        int y2 = y + CARTE_H + 6, h2 = h - CARTE_H - 6;
        Ui.carte(g, x, y2, GAUCHE, h2, false);
        Ui.caps(g, font, tr("gui.niveau.gagner"), x + 10, y2 + 12, Ui.MUTED, 1.0f, -1);
        Packets.ArbreSaisonS2C a = ClientClans.arbre();
        float cy = y2 + 27;
        for (SourceXp src : ORDRE_XP) {
            int i = src.ordinal();
            long gain = a == null ? 0 : Packets.ArbreSaisonS2C.de(a.xpGain(), i);
            long plafond = a == null ? 0 : Packets.ArbreSaisonS2C.de(a.xpPlafond(), i);
            boolean plein = plafond > 0 && Packets.ArbreSaisonS2C.de(a.xpAujourdhui(), i) >= plafond;
            if (a != null && dans(mouseX, mouseY, x + 5, Math.round(cy) - LIGNE / 2, GAUCHE - 10, LIGNE)) {
                Ui.soft(g, x + 5, Math.round(cy) - LIGNE / 2, GAUCHE - 10, LIGNE, Ui.argb(0xFFFFFF, 18));
                ecran.infobulle(infobulleXp(a, src));
            }
            String v = plein ? tr("gui.niveau.xp.plein") : gain <= 0 ? tr("gui.niveau.xp.variable") : tr("gui.niveau.xp.valeur", Ui.nombre(gain));
            float vw = Ui.texte(g, font, Ui.lit(v, Ui.SMALL_GRAS), Ui.SMALL_GRAS, x + GAUCHE - 10, cy, Ui.argb(plein || gain <= 0 ? Ui.MUTED : Ui.OR, 255), 1);
            Ui.texte(g, font, Ui.ellipsis(font, tr("gui.niveau.xp.court." + src.cle), Ui.SMALL, GAUCHE - 26 - (int) vw), Ui.SMALL, x + 10, cy,
                    plein ? Ui.MUTED : Ui.TEXT);
            cy += LIGNE;
        }
    }

    /** Infobulle d'une source : plafond du jour, part au-dela, XP deja recue aujourd'hui (31/10). */
    private static List<Component> infobulleXp(Packets.ArbreSaisonS2C a, SourceXp src) {
        int i = src.ordinal();
        long plafond = Packets.ArbreSaisonS2C.de(a.xpPlafond(), i), recu = Packets.ArbreSaisonS2C.de(a.xpAujourdhui(), i);
        int pct = i < a.xpAuDelaPct().length ? a.xpAuDelaPct()[i] : 0;
        List<Component> l = new ArrayList<>(4);
        l.add(Ui.tr(Ui.BOLD, src.libelle()));
        if (plafond <= 0) {
            l.add(Ui.tr(Ui.FONT, "gui.niveau.xp.sans_plafond"));
        } else {
            l.add(Ui.tr(Ui.FONT, "gui.niveau.xp.plafond", Ui.nombre(plafond)));
            l.add(Ui.tr(Ui.FONT, "gui.niveau.xp.aujourdhui", Ui.nombre(Math.min(recu, plafond)), Ui.nombre(plafond)));
            l.add(pct > 0 ? Ui.tr(Ui.FONT, "gui.niveau.xp.au_dela", pct) : Ui.tr(Ui.FONT, "gui.niveau.xp.au_dela_rien"));
        }
        return l;
    }

    // ------------------------------------------------------------------ ameliorations
    private static int picto(Arbre.Branche b) {
        return switch (b) {
            case BASE -> Pictogrammes.BOUCLIER;
            case TP -> Pictogrammes.REPERE;
            case REVENU -> Pictogrammes.PIECE;
            case RAVITAILLEMENT -> Pictogrammes.CADEAU;
            case LOOT -> Pictogrammes.COFFRE;
            case TERRITOIRES -> Pictogrammes.DRAPEAU;
        };
    }

    private void arbre(GuiGraphics g) {
        Packets.ArbreSaisonS2C a = ClientClans.arbre();
        Ui.carte(g, tx, y, tw, h, false);
        Ui.caps(g, font, tr("gui.arbre.titre"), tx + 10, y + 12, Ui.MUTED, 1.0f, -1);
        int libres = a == null ? 0 : a.pointsLibres();
        String points = pluriel("gui.arbre.points", libres);
        if (libres > 0) {
            int cw = (int) Ui.spacedWidth(font, points.toUpperCase(java.util.Locale.ROOT), Ui.SMALL, 0.6f) + 10;
            Ui.chip(g, font, points, tx + tw - 8 - cw, y + 6, Ui.OR);
        } else {
            Ui.caps(g, font, points, tx + tw - 10, y + 12, Ui.MUTED, 0.6f, 1);
        }
        membres(g, ligneY(0));
        for (Arbre.Branche b : Arbre.Branche.values()) branche(g, a, b, ligneY(b.ordinal() + 1));
    }

    /** Une branche : pictogramme, nom et effet, paliers et effet suivant ; a droite AMELIORER (widget) ou ce qui manque. */
    private void branche(GuiGraphics g, @Nullable Packets.ArbreSaisonS2C a, Arbre.Branche b, int ry) {
        int p = palier(a, b.ordinal());
        boolean plein = p >= b.max, achat = achetable(s, a, b);
        String id = "arbre.effet." + b.id();
        int xd = tx + tw - 8, droite = xd;                                  // bord droit, puis debut de ce qui est a droite
        float c1 = ry + rang / 2f - 5.5f, c2 = ry + rang / 2f + 6f;
        if (plein) {
            float mw = Ui.texte(g, font, Ui.tr(Ui.SMALL_GRAS, "gui.arbre.max"), Ui.SMALL_GRAS, xd, ry + rang / 2f, Ui.argb(Ui.OK, 255), 1);
            Pictogrammes.dessiner(g, Pictogrammes.COCHE, xd - mw - 13, ry + rang / 2f - 5, 10, Ui.argb(Ui.OK, 255));
            droite = (int) (xd - mw - 16);
        } else {
            int pts = Arbre.coutPoints(b, p + 1), requis = Arbre.niveauRequis(b, p + 1);
            long herals = Arbre.coutHerals(b, p + 1);
            Component cout = Ui.in(Component.translatable("gui.arbre.prix", pts, Ui.jetons(herals, Ui.SMALL)), Ui.SMALL);
            if (achat) {
                Ui.soft(g, tx + 4, ry + 1, tw - 8, rang - 2, Ui.argb(Ui.OR, 16));
                xd -= BOUTON_W + 8;
                droite = (int) (xd - Ui.texte(g, font, cout, Ui.SMALL, xd, c2, Ui.argb(Ui.OR, 255), 1));
            } else {
                Component raison = raison(a, pts, requis, herals);
                float rw = raison == null ? 0 : Ui.texte(g, font, raison, Ui.SMALL_GRAS, xd, c1, Ui.argb(Ui.AMBRE, 255), 1);
                float cw = Ui.texte(g, font, cout, Ui.SMALL, xd, raison == null ? ry + rang / 2f : c2, Ui.argb(Ui.MUTED, 255), 1);
                droite = (int) (xd - Math.max(rw, cw));
            }
        }
        ligne(g, picto(b), achat ? Ui.OR : accent, tr("arbre." + b.id()), tr(id, Arbre.effet(b, p)), p, b.max,
                plein ? null : tr(id, Arbre.effet(b, p + 1)), ry, achat ? tx + tw - 8 - BOUTON_W : droite, droite);
        if (b.ordinal() < Arbre.Branche.values().length - 1) Ui.hairline(g, tx + 34, tx + tw - 8, ry + rang, 0xFFFFFF, 16, false, true);
    }

    /** Ce qui manque pour le prochain palier, dans l'ordre ou il faut l'obtenir ; null pour un membre (seul le chef achete). */
    @Nullable
    private Component raison(@Nullable Packets.ArbreSaisonS2C a, int pts, int requis, long herals) {
        if (a == null) return null;
        if (requis > s.niveau()) return Ui.tr(Ui.SMALL_GRAS, "gui.arbre.requis", requis);
        if (!a.chef()) return null;
        if (a.pointsLibres() < pts) return Ui.lit(pluriel("gui.arbre.manque_points", pts - a.pointsLibres()), Ui.SMALL_GRAS);
        return Ui.in(Component.translatable("gui.manque", Ui.jetons(Math.max(0, herals - s.banque()), Ui.SMALL_GRAS)), Ui.SMALL_GRAS);
    }

    /**
     * Dessin commun d'une ligne : pictogramme, nom puis effet actuel ; dessous, un trait par palier (dore si atteint) et l'effet
     * suivant en vert. {@code fin1} et {@code fin2} : ou s'arretent les deux lignes de texte.
     */
    private void ligne(GuiGraphics g, int picto, int teinte, String nom, String effet, int palier, int max, @Nullable String suivant, int ry, int fin1, int fin2) {
        float c1 = ry + rang / 2f - 5.5f, c2 = ry + rang / 2f + 6f;
        Ui.ecusson(g, picto, tx + 8, ry + (rang - 20) / 2, 20, teinte);
        int lx = tx + 34;
        String n = Ui.ellipsis(font, nom, Ui.BOLD, fin1 - lx - 6);
        float nw = Ui.texte(g, font, n, Ui.BOLD, lx, c1, Ui.TEXT);
        int reste = (int) (fin1 - 6 - lx - nw - 7);
        if (reste > 20) Ui.texte(g, font, Ui.ellipsis(font, effet, Ui.SMALL, reste), Ui.SMALL, lx + nw + 7, c1, Ui.MUTED);
        var vc = Formes.tampon(g);
        var m = g.pose().last().pose();
        for (int k = 0; k < max; k++) {
            float bx = lx + k * 13;
            Formes.rect(vc, m, bx, Formes.caler(c2 - 1.5f), bx + 10, Formes.caler(c2 + 1.5f), k < palier ? Ui.argb(Ui.OR, 255) : Ui.argb(0xFFFFFF, 60));
        }
        g.flush();
        if (suivant != null) {
            int sx = lx + max * 13 + 4;
            Ui.texte(g, font, Ui.ellipsis(font, "→ " + suivant, Ui.SMALL, fin2 - 6 - sx), Ui.SMALL, sx, c2, Ui.OK);
        }
    }

    /**
     * Ligne « Membres » (03/11, retour du propriétaire : « je ne vois pas l'amelioration pour augmenter le nombre max de
     * membres ») : les places viennent du niveau du clan ({@link Arbre#membresMax}, rien a acheter) ; meme dessin qu'une
     * branche, avec a droite le niveau qui donne la place suivante. Chiffres envoyes par le serveur.
     */
    private void membres(GuiGraphics g, int ry) {
        int n = s.niveau(), max = Arbre.membresMax(n), prochain = Arbre.prochainNiveauMembres(n), atteints = 0;
        int[] paliers = Arbre.niveauxMembres();
        for (int v : paliers) if (n >= v) atteints++;
        int xd = tx + tw - 8;
        Component t = Ui.lit(prochain > 0 ? tr("gui.arbre.membres.bloque", prochain) : tr("gui.arbre.membres.toutes"), Ui.SMALL_GRAS);
        float rw = Ui.texte(g, font, t, Ui.SMALL_GRAS, xd, ry + rang / 2f, Ui.argb(prochain > 0 ? Ui.AMBRE : Ui.OK, 255), 1);
        if (prochain <= 0) Pictogrammes.dessiner(g, Pictogrammes.COCHE, xd - rw - 13, ry + rang / 2f - 5, 10, Ui.argb(Ui.OK, 255));
        int fin = (int) (xd - rw - (prochain > 0 ? 0 : 14));
        ligne(g, Pictogrammes.MEMBRES, accent, tr("arbre.membres"), tr("arbre.effet.membres", max), atteints, paliers.length,
                prochain > 0 ? tr("arbre.effet.membres", max + 1) : null, ry, fin, fin);
        Ui.hairline(g, tx + 34, tx + tw - 8, ry + rang, 0xFFFFFF, 16, false, true);
    }

    /** Infobulle de la ligne Membres : rien a payer, places au depart, puis chaque palier debloque ou bloque. */
    private List<Component> infobulleMembres() {
        int n = s.niveau();
        int[] paliers = Arbre.niveauxMembres();
        List<Component> l = new ArrayList<>(paliers.length + 3);
        l.add(Ui.tr(Ui.BOLD, "arbre.membres"));
        l.add(Ui.tr(Ui.FONT, "gui.arbre.membres.aide"));
        l.add(Ui.tr(Ui.FONT, "gui.arbre.membres.depart", Arbre.membresDepart()));
        for (int k = 0; k < paliers.length; k++) {
            boolean ouvert = n >= paliers[k];
            l.add(Ui.tr(Ui.FONT, ouvert ? "gui.arbre.membres.debloque" : "gui.arbre.membres.verrou", Arbre.membresDepart() + k + 1, paliers[k])
                    .withStyle(st -> st.withColor(ouvert ? Ui.OK : Ui.MUTED)));
        }
        return l;
    }
}
