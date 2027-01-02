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
 * Niveau du clan. 28/12 (« assez lourd ») : plus de cadres emboites ; a gauche ce qu'apporte le prochain niveau, puis comment
 * gagner de l'XP ; a droite les ameliorations, une ligne chacune, sur trois colonnes : ce que c'est et ce que ca change
 * (« rayon 20 → 23 blocs »), les paliers, le prix aligne a droite (en ambre quand il manque quelque chose). « manque
 * 7 500 » n'est plus repete a chaque ligne : la banque est ecrite une fois en tete, et le detail est au survol. La jauge d'XP
 * et son pourcentage sont dans l'en-tete de l'ecran, juste au-dessus. AMELIORER seulement quand on peut acheter tout de
 * suite, et la premiere possible est la seule sur fond dore. En tete, 03/11, la ligne Membres : places donnees par le niveau
 * du clan, rien a acheter. Chiffres : {@link Arbre} (les memes que le serveur, qui verifie tout).
 */
public final class NiveauTab extends Tab {
    private static final int GAUCHE = 172, SOURCES_Y = 88, LIGNE = 15, ENTETE = 18, BOUTON_W = 76, BOUTON_H = 17;
    /** Ameliorations, depuis tx : debut des textes, debut des paliers. */
    private static final int TEXTE_X = 20, PALIERS_X = 140;
    private final List<HzButton> boutons = new ArrayList<>();
    private int tx, tw, rang;
    /** Ameliorations montrees, dans l'ordre (« Taille de la base » : pas avec des terrains de clan, 02/01). */
    private Arbre.Branche[] branches = {};

    @Override
    protected void construire() {
        boutons.clear();
        tx = x + GAUCHE + 24;
        tw = w - GAUCHE - 24;
        Arbre.Branche[] br = branches = java.util.Arrays.stream(Arbre.Branche.values()).filter(Arbre.Branche::existe).toArray(Arbre.Branche[]::new);
        rang = (h - ENTETE) / (br.length + 1);
        for (int i = 0; i < br.length; i++) {
            Arbre.Branche b = br[i];
            // rang i + 1 : la ligne Membres (sans bouton) est en tete (03/11)
            HzButton bt = new HzButton(tx + tw - BOUTON_W, ligneY(i + 1) + (rang - BOUTON_H) / 2, BOUTON_W, BOUTON_H,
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
        Arbre.Branche[] br = branches;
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
        for (Arbre.Branche b : Arbre.Branche.values()) if (b.existe() && achetable(s, a, b)) return b;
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
        Formes.rect(Formes.tampon(g), g.pose().last().pose(), x + GAUCHE + 12, y, x + GAUCHE + 12 + Formes.pixel(), y + h, Ui.argb(0xFFFFFF, 36));
        g.flush();
        arbre(g, mouseX, mouseY);
    }

    /** « Prochain niveau » : l'XP qui manque et ce qu'il apporte (la jauge est dans l'en-tete de l'ecran). */
    private void prochain(GuiGraphics g) {
        int n = s.niveau();
        Ui.section(g, font, tr("gui.niveau.prochain"), x, y, GAUCHE);
        if (n >= Niveaux.MAX) {
            Ui.texte(g, font, tr("gui.niveau_max"), Ui.GROS, x, y + 25, Ui.OR);
            return;
        }
        float nw = Ui.texte(g, font, tr("gui.niveau.n", n + 1), Ui.GROS, x, y + 25, Ui.OR);
        String reste = tr("gui.niveau.reste", Ui.nombre(Math.max(0, s.xpSuivant() - s.xp())));
        Ui.texte(g, font, Ui.lit(Ui.ellipsis(font, reste, Ui.SMALL, GAUCHE - (int) nw - 8), Ui.SMALL), Ui.SMALL, x + GAUCHE, y + 26, Ui.argb(Ui.TEXT, 255), 1);
        float cy = y + 44;
        cy = gain(g, Pictogrammes.ETOILE, Ui.OR, tr("gui.niveau.gain.point"), cy);
        if (Arbre.niveauDonneMembre(n + 1)) cy = gain(g, Pictogrammes.MEMBRES, Ui.OK, tr("gui.niveau.gain.membres", Arbre.membresMax(n + 1)), cy);
        for (int p : Avantages.PALIERS) if (p == n + 1) cy = gain(g, Pictogrammes.DRAPEAU, accent, tr("gui.niveau.court." + p), cy);
    }

    private float gain(GuiGraphics g, int picto, int teinte, String texte, float cy) {
        if (cy > y + SOURCES_Y - 10) return cy;
        Pictogrammes.dessiner(g, picto, x, cy - 5, 10, Ui.argb(teinte, 255));
        Ui.texte(g, font, Ui.ellipsis(font, texte, Ui.FONT, GAUCHE - 16), Ui.FONT, x + 16, cy, Ui.TEXT);
        return cy + 14;
    }

    /** Lignes de « Gagner de l'XP », dans l'ordre d'affichage. */
    private static final SourceXp[] ORDRE_XP = {SourceXp.QUETE, SourceXp.CAPTURE, SourceXp.TENUE, SourceXp.RAVITAILLEMENT, SourceXp.DON,
            SourceXp.JOUEUR, SourceXp.ZOMBIE, SourceXp.BOSS};

    /**
     * « Gagner de l'XP » : gains et plafonds du jour envoyes par le serveur (31/10) ; plafond atteint : « max du jour » a la place
     * du gain. Au survol, le plafond et ce que le clan a deja recu aujourd'hui.
     */
    private void sources(GuiGraphics g, int mouseX, int mouseY) {
        Ui.section(g, font, tr("gui.niveau.gagner"), x, y + SOURCES_Y, GAUCHE);
        Packets.ArbreSaisonS2C a = ClientClans.arbre();
        float cy = y + SOURCES_Y + 22;
        for (SourceXp src : ORDRE_XP) {
            int i = src.ordinal();
            long gain = a == null ? 0 : Packets.ArbreSaisonS2C.de(a.xpGain(), i);
            long plafond = a == null ? 0 : Packets.ArbreSaisonS2C.de(a.xpPlafond(), i);
            boolean plein = plafond > 0 && Packets.ArbreSaisonS2C.de(a.xpAujourdhui(), i) >= plafond;
            if (a != null && dans(mouseX, mouseY, x - 4, Math.round(cy - LIGNE / 2f), GAUCHE + 8, LIGNE)) {
                Ui.soft(g, x - 4, Math.round(cy - LIGNE / 2f), GAUCHE + 8, LIGNE, Ui.argb(0xFFFFFF, 18));
                ecran.infobulle(infobulleXp(a, src));
            }
            String v = plein ? tr("gui.niveau.xp.plein") : gain <= 0 ? tr("gui.niveau.xp.variable") : tr("gui.niveau.xp.valeur", Ui.nombre(gain));
            float vw = Ui.texte(g, font, Ui.lit(v, Ui.SMALL_GRAS), Ui.SMALL_GRAS, x + GAUCHE, cy, Ui.argb(plein || gain <= 0 ? Ui.MUTED : Ui.OR, 255), 1);
            Ui.texte(g, font, Ui.ellipsis(font, tr("gui.niveau.xp.court." + src.cle), Ui.SMALL, GAUCHE - 8 - (int) vw), Ui.SMALL, x, cy,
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

    private void arbre(GuiGraphics g, int mouseX, int mouseY) {
        Packets.ArbreSaisonS2C a = ClientClans.arbre();
        // en tete : ce qu'on a pour payer, une fois pour toutes les lignes
        int libres = a == null ? 0 : a.pointsLibres(), xd = tx + tw;
        String points = pluriel("gui.arbre.points", libres);
        if (libres > 0) xd -= Ui.chip(g, font, points, xd - (int) Ui.spacedWidth(font, points.toUpperCase(java.util.Locale.ROOT), Ui.SMALL, 0.6f) - 10, y - 2, Ui.OR);
        else xd -= (int) Ui.caps(g, font, points, xd, y + 3.5f, Ui.MUTED, 0.6f, 1);
        float bw = Ui.texte(g, font, Ui.jetons(s.banque(), Ui.SMALL_GRAS), Ui.SMALL_GRAS, xd - 10, y + 3.5f, Ui.argb(Ui.OR, 255), 1);
        bw += Ui.texte(g, font, Ui.tr(Ui.SMALL, "gui.tuile.banque"), Ui.SMALL, xd - 14 - bw, y + 3.5f, Ui.argb(Ui.MUTED, 255), 1);
        int place = (int) (xd - 22 - bw - tx);
        if (place > 30) Ui.caps(g, font, Ui.spacedEllipsis(font, tr("gui.arbre.titre"), Ui.SMALL, 1.0f, place), tx, y + 3.5f, Ui.MUTED, 1.0f, -1);
        membres(g, ligneY(0));
        if (dans(mouseX, mouseY, tx - 4, ligneY(0), tw + 8, rang)) ecran.infobulle(infobulleMembres());
        Arbre.Branche premiere = achetable(s, a);
        for (int i = 0; i < branches.length; i++) {
            Arbre.Branche b = branches[i];
            int ry = ligneY(i + 1);
            branche(g, a, b, ry, b == premiere);
            if (dans(mouseX, mouseY, tx - 4, ry, tw - BOUTON_W, rang)) ecran.infobulle(infobulleBranche(a, b));
        }
    }

    /** Une amelioration : ce qu'elle change, ses paliers ; a droite le prix, et AMELIORER (widget) quand on peut l'acheter. */
    private void branche(GuiGraphics g, @Nullable Packets.ArbreSaisonS2C a, Arbre.Branche b, int ry, boolean premiere) {
        int p = palier(a, b.ordinal()), xd = tx + tw;
        boolean plein = p >= b.max, achat = achetable(s, a, b);
        float milieu = ry + rang / 2f;
        if (premiere) {
            Ui.soft(g, tx - 4, ry + 1, tw + 8, rang - 2, Ui.argb(Ui.OR, 24));
            Ui.softOutline(g, tx - 3, ry + 2, tw + 6, rang - 4, Ui.argb(Ui.OR, 70));
        }
        if (plein) {
            float mw = Ui.texte(g, font, Ui.tr(Ui.SMALL_GRAS, "gui.arbre.max"), Ui.SMALL_GRAS, xd, milieu, Ui.argb(Ui.OK, 255), 1);
            Pictogrammes.dessiner(g, Pictogrammes.COCHE, xd - mw - 13, milieu - 5, 10, Ui.argb(Ui.OK, 255));
        } else {
            Component cout = Ui.in(prix(b, p), Ui.SMALL_GRAS);
            boolean ferme = Arbre.niveauRequis(b, p + 1) > s.niveau(), manque = a != null && a.chef() && !achat;
            if (achat) xd -= BOUTON_W + 8;
            if (ferme) Ui.texte(g, font, Ui.tr(Ui.SMALL_GRAS, "gui.arbre.requis", Arbre.niveauRequis(b, p + 1)), Ui.SMALL_GRAS, xd, milieu - 5.5f, Ui.argb(Ui.AMBRE, 255), 1);
            Ui.texte(g, font, cout, Ui.SMALL_GRAS, xd, ferme ? milieu + 6 : milieu, Ui.argb(achat ? Ui.OR : manque && !ferme ? Ui.AMBRE : Ui.MUTED, 255), 1);
        }
        ligne(g, picto(b), achat ? Ui.OR : accent, tr("arbre." + b.id()),
                plein ? Ui.tr(Ui.SMALL, "arbre.effet." + b.id(), Arbre.effet(b, p)) : passe(b.id(), Arbre.effet(b, p), Arbre.effet(b, p + 1)), p, b.max, ry);
        if (b != branches[branches.length - 1]) Ui.hairline(g, tx, tx + tw, ry + rang, 0xFFFFFF, 12, false, false);
    }

    /** « 1 pt · 7 500 (héral) » du palier qui suit {@code p}. */
    private static Component prix(Arbre.Branche b, int p) {
        return Component.translatable("gui.arbre.prix", Arbre.coutPoints(b, p + 1), Ui.jetons(Arbre.coutHerals(b, p + 1), Ui.SMALL_GRAS));
    }

    /** « rayon 20 → 23 blocs » : l'effet d'aujourd'hui, et le suivant en vert. */
    private static Component passe(String id, Object avant, Object apres) {
        return Ui.tr(Ui.SMALL, "arbre.passe." + id, avant, Ui.lit(String.valueOf(apres), Ui.SMALL_GRAS).withStyle(st -> st.withColor(Ui.OK)));
    }

    /** Ce qui manque pour le prochain palier, dans l'ordre ou il faut l'obtenir ; null pour un membre (seul le chef achete). */
    @Nullable
    private Component raison(@Nullable Packets.ArbreSaisonS2C a, int pts, int requis, long herals) {
        if (a == null) return null;
        if (requis > s.niveau()) return Ui.tr(Ui.FONT, "gui.arbre.requis", requis);
        if (!a.chef()) return null;
        if (a.pointsLibres() < pts) return Ui.lit(pluriel("gui.arbre.manque_points", pts - a.pointsLibres()), Ui.FONT);
        return herals <= s.banque() ? null : Ui.in(Component.translatable("gui.manque", Ui.jetons(herals - s.banque(), Ui.FONT)), Ui.FONT);
    }

    /** Infobulle d'une amelioration (28/12) : effet d'aujourd'hui, effet suivant, prix, et ce qui manque pour l'acheter. */
    private List<Component> infobulleBranche(@Nullable Packets.ArbreSaisonS2C a, Arbre.Branche b) {
        int p = palier(a, b.ordinal());
        List<Component> l = new ArrayList<>(5);
        l.add(Ui.tr(Ui.BOLD, "arbre." + b.id()));
        l.add(Ui.tr(Ui.FONT, "arbre.effet." + b.id(), Arbre.effet(b, p)));
        if (p >= b.max) {
            l.add(Ui.tr(Ui.FONT, "gui.arbre.max").withStyle(st -> st.withColor(Ui.OK)));
            return l;
        }
        l.add(Ui.lit("→ " + tr("arbre.effet." + b.id(), Arbre.effet(b, p + 1)), Ui.FONT).withStyle(st -> st.withColor(Ui.OK)));
        l.add(Ui.in(Component.translatable("gui.arbre.prix", Arbre.coutPoints(b, p + 1), Ui.jetons(Arbre.coutHerals(b, p + 1), Ui.FONT)), Ui.FONT)
                .withStyle(st -> st.withColor(Ui.OR)));
        Component raison = raison(a, Arbre.coutPoints(b, p + 1), Arbre.niveauRequis(b, p + 1), Arbre.coutHerals(b, p + 1));
        if (raison != null) l.add(raison.copy().withStyle(st -> st.withColor(Ui.AMBRE)));
        return l;
    }

    /** Dessin commun d'une ligne : pictogramme, nom, dessous ce qu'elle change ; puis un trait par palier, dore si atteint. */
    private void ligne(GuiGraphics g, int picto, int teinte, String nom, Component effet, int palier, int max, int ry) {
        float milieu = ry + rang / 2f;
        int lx = tx + TEXTE_X;
        Pictogrammes.dessiner(g, picto, tx, milieu - 6, 12, Ui.argb(Ui.mix(teinte, 0xFFFFFF, 0.15f), 255));
        Ui.texte(g, font, Ui.ellipsis(font, nom, Ui.BOLD, PALIERS_X - TEXTE_X - 6), Ui.BOLD, lx, milieu - 5.5f, Ui.TEXT);
        Ui.texte(g, font, effet, Ui.SMALL, lx, milieu + 6, Ui.argb(Ui.MUTED, 255), -1);
        var vc = Formes.tampon(g);
        var m = g.pose().last().pose();
        float py = Formes.caler(milieu - 1.5f);
        for (int k = 0; k < max; k++) {
            float bx = tx + PALIERS_X + k * 12;
            Formes.rect(vc, m, bx, py, bx + 9, py + 3, k < palier ? Ui.argb(Ui.OR, 255) : Ui.argb(0xFFFFFF, 56));
        }
        g.flush();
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
        int xd = tx + tw;
        Component t = Ui.lit(prochain > 0 ? tr("gui.arbre.membres.bloque", prochain) : tr("gui.arbre.membres.toutes"), Ui.SMALL_GRAS);
        float rw = Ui.texte(g, font, t, Ui.SMALL_GRAS, xd, ry + rang / 2f, Ui.argb(prochain > 0 ? Ui.MUTED : Ui.OK, 255), 1);
        if (prochain <= 0) Pictogrammes.dessiner(g, Pictogrammes.COCHE, xd - rw - 13, ry + rang / 2f - 5, 10, Ui.argb(Ui.OK, 255));
        ligne(g, Pictogrammes.MEMBRES, accent, tr("arbre.membres"),
                prochain > 0 ? passe("membres", max, max + 1) : Ui.tr(Ui.SMALL, "arbre.effet.membres", max), atteints, paliers.length, ry);
        Ui.hairline(g, tx, tx + tw, ry + rang, 0xFFFFFF, 12, false, false);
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
