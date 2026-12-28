package fr.heralisz.clans.client.gui.tabs;

import fr.heralisz.clans.client.ClientClans;
import fr.heralisz.clans.client.gui.ClanScreen;
import fr.heralisz.clans.client.gui.kit.BannerArt;
import fr.heralisz.clans.client.gui.kit.Ui;
import fr.heralisz.clans.model.Arbre;
import fr.heralisz.clans.model.ClanSnapshot;
import fr.heralisz.clans.model.Evenement;
import fr.heralisz.clans.model.Perm;
import fr.heralisz.clans.model.QueteEtat;
import fr.heralisz.clans.model.Stats;
import fr.heralisz.clans.network.Packets;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.List;

/**
 * Apercu : a gauche la banniere et la description ; a droite, de haut en bas, ce qui compte le plus d'abord. 28/12 (« assez
 * lourd ») : le clan dans la saison ({@link BandeSaison}), puis six chiffres en deux colonnes, le nom a gauche et le chiffre
 * a droite, sans case autour (avant : six tuiles encadrees) ; « A faire » en lignes, la premiere seule mise en avant ; les
 * dernieres lignes d'activite. Le prochain niveau n'y est plus : la jauge d'XP de l'en-tete et l'onglet Niveau le disent deja.
 * Tout ce qui s'eclaire au survol mene a l'onglet concerne.
 */
public final class ApercuTab extends Tab {
    /** Colonne de droite ; haut et pas des chiffres ; ecart des deux colonnes ; pas des lignes « A faire ». */
    private static final int DROITE = 112, CHIFFRES_Y = BandeSaison.H + 7, CHIFFRE_H = 17, ECART = 28, FAIRE_Y = CHIFFRES_Y + 3 * CHIFFRE_H + 11, FAIRE_H = 22;
    /** Bandeau de la saison : bord droit des points PVE, PVP et Events. */
    private static final int[] COLONNES = {222, 304, 386};

    /** Une ligne « A faire » : pictogramme, ce qu'il y a a faire, ou on en est a droite, jauge facultative (ratio negatif), onglet. */
    private record Action(String cle, int picto, int teinte, String titre, String sous, float ratio, ClanScreen.Onglet vers) {
    }

    private final List<Action> actions = new ArrayList<>(3);
    private final List<List<FormattedCharSequence>> description = new ArrayList<>();
    private int tx, tw;

    @Override
    protected void construire() {
        tx = x + DROITE;
        tw = w - DROITE;
        for (String ligne : s.description().split("\n")) {
            if (!ligne.isBlank()) description.add(font.split(Ui.lit(ligne, Ui.FONT), DROITE - 14));
        }
        boolean achat = point();   // le plus utile d'abord : lui seul est mis en avant
        quete();
        if (!achat) place();
    }

    // ------------------------------------------------------------------ « A faire »
    /** La quete de clan non finie la plus avancee. */
    private void quete() {
        QueteEtat mieux = null;
        List<QueteEtat> toutes = new ArrayList<>(s.quetesJour());
        toutes.addAll(s.quetesSemaine());
        for (QueteEtat q : toutes) if (!q.terminee && (mieux == null || q.ratio() > mieux.ratio())) mieux = q;
        if (mieux == null) return;
        actions.add(new Action("quete", Pictogrammes.LISTE, Ui.ACCENT_NEUTRE, tr(mieux.type.libelle()),
                Ui.nombre(Math.min(mieux.progression, mieux.objectif)) + " / " + Ui.nombre(mieux.objectif), mieux.ratio(), ClanScreen.Onglet.QUETES));
    }

    /** Une amelioration que le chef peut acheter tout de suite. */
    private boolean point() {
        Packets.ArbreSaisonS2C a = ClientClans.arbre();
        Arbre.Branche b = NiveauTab.achetable(s, a);
        if (b == null) return false;
        actions.add(new Action("point", Pictogrammes.ETOILE, Ui.OR, pluriel("gui.arbre.points", a.pointsLibres()), tr("arbre." + b.id()), -1, ClanScreen.Onglet.NIVEAU));
        return true;
    }

    private void place() {
        int libres = s.membresMax() - s.membres().size();
        if (libres <= 0 || !s.jePeux(Perm.INVITER)) return;
        actions.add(new Action("place", Pictogrammes.PLUS, Ui.OK, pluriel("gui.apercu.place", libres), "/clan inviter", -1, ClanScreen.Onglet.MEMBRES));
    }

    // ------------------------------------------------------------------ rendu
    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        BannerArt.draw(g, s.banniere(), x, y, 96, 128);
        int dy = y + 136;
        for (List<FormattedCharSequence> lignes : description) {
            for (FormattedCharSequence seq : lignes) {
                if (dy + 10 > y + h) break;
                g.drawString(font, seq, x, dy, Ui.argb(Ui.mix(Ui.MUTED, Ui.TEXT, 0.35f), 255), false);
                dy += 11;
            }
        }
        saison(g, mouseX, mouseY);
        chiffres(g, mouseX, mouseY);
        int cy = y + FAIRE_Y;
        if (!actions.isEmpty()) {
            Ui.section(g, font, tr("gui.apercu.a_faire"), tx, cy, tw);
            for (int i = 0; i < actions.size(); i++) action(g, actions.get(i), i, mouseX, mouseY);
            cy = actionY(actions.size()) + 8;
        }
        activite(g, cy);
    }

    private int actionY(int i) {
        return y + FAIRE_Y + 13 + i * FAIRE_H;
    }

    private static final int[] SANS_RANG = {0, 0, 0, 0};

    /** Place du clan dans la saison : ce que tout le serveur se dispute, donc en premier. */
    private void saison(GuiGraphics g, int mouseX, int mouseY) {
        Packets.ArbreSaisonS2C a = ClientClans.arbre();
        boolean active = a != null && a.saison();
        BandeSaison.dessiner(g, font, tx, y, tw, active ? null : tr("gui.saison.arretee"), active && a.coeur(), COLONNES, active ? a.rangs() : SANS_RANG,
                active ? a.pve() : 0, active ? a.pvp() : 0, active ? a.events() : 0, true, true, active && dans(mouseX, mouseY, tx, y, tw, BandeSaison.H));
    }

    /** Banque, membres, territoires ; kills, K/D, anciennete : le nom a gauche, le chiffre aligne a droite. */
    private void chiffres(GuiGraphics g, int mouseX, int mouseY) {
        Stats t = s.totaux();
        long age = ClientClans.maintenantServeur() - s.creeLe(), jours = age / 86400_000L;
        // 31/10 : capture des zones a partir du niveau 5 du clan (puis amelioration Territoires) : « Niv. 5 » avant
        boolean ferme = s.niveau() < Arbre.NIVEAU_CAPTURE && s.territoires().isEmpty();
        String zones = ferme ? tr("gui.tuile.territoires_niveau", Arbre.NIVEAU_CAPTURE) : s.territoires().size() + " / " + s.territoiresMax();
        chiffre(g, 0, Pictogrammes.PIECE, Ui.OR, Ui.jetons(s.banque(), Ui.BOLD), "gui.tuile.banque", mouseX, mouseY);
        chiffre(g, 1, Pictogrammes.MEMBRES, accent, Ui.lit(s.membres().size() + " / " + s.membresMax(), Ui.BOLD), "gui.tuile.membres", mouseX, mouseY);
        chiffre(g, 2, ferme ? Pictogrammes.CADENAS : Pictogrammes.DRAPEAU, ferme ? Ui.MUTED : Ui.OK, Ui.lit(zones, Ui.BOLD), "gui.tuile.territoires", mouseX, mouseY);
        chiffre(g, 3, Pictogrammes.CRANE, Ui.DANGER, Ui.lit(Ui.nombre(t.kills), Ui.BOLD), "gui.tuile.kills", mouseX, mouseY);
        chiffre(g, 4, Pictogrammes.VISEUR, Ui.ACCENT_NEUTRE, Ui.lit(Ui.ratio(t.kd()), Ui.BOLD), "gui.tuile.kd", mouseX, mouseY);
        chiffre(g, 5, Pictogrammes.HORLOGE, Ui.MUTED, Ui.lit(jours >= 1 ? jours + tr("gui.duree.j") : Ui.duree(age), Ui.BOLD), "gui.tuile.anciennete", mouseX, mouseY);
        if (!s.territoires().isEmpty() && dans(mouseX, mouseY, chiffreX(2), chiffreY(2), colonne(), CHIFFRE_H)) {
            List<Component> l = new ArrayList<>(s.territoires().size() + 1);
            l.add(Ui.tr(Ui.BOLD, "gui.tuile.territoires"));
            for (ClanSnapshot.TerritoireVue z : s.territoires()) l.add(Ui.lit(z.nom(), Ui.FONT));
            ecran.infobulle(l);
        }
    }

    private int colonne() {
        return (tw - ECART) / 2;
    }

    private int chiffreX(int i) {
        return i < 3 ? tx : tx + tw - colonne();
    }

    private int chiffreY(int i) {
        return y + CHIFFRES_Y + i % 3 * CHIFFRE_H;
    }

    /** Onglet ou mene le chiffre i (null : aucun). */
    @Nullable
    private static ClanScreen.Onglet versChiffre(int i) {
        return i == 0 ? ClanScreen.Onglet.BANQUE : i == 1 ? ClanScreen.Onglet.MEMBRES : null;
    }

    private void chiffre(GuiGraphics g, int i, int picto, int teinte, Component valeur, String cle, int mouseX, int mouseY) {
        int cx = chiffreX(i), cy = chiffreY(i), cw = colonne();
        float milieu = cy + CHIFFRE_H / 2f;
        boolean survol = versChiffre(i) != null && dans(mouseX, mouseY, cx, cy, cw, CHIFFRE_H);
        if (survol) Ui.soft(g, cx - 4, cy, cw + 8, CHIFFRE_H, Ui.argb(teinte, 30));
        Pictogrammes.dessiner(g, picto, cx + 1, milieu - 5, 10, Ui.argb(teinte, 255));
        float vw = Ui.texte(g, font, valeur, Ui.BOLD, cx + cw, milieu, Ui.argb(Ui.TEXT, 255), 1);
        Ui.texte(g, font, Ui.ellipsis(font, tr(cle), Ui.FONT, cw - 18 - (int) vw - 8), Ui.FONT, cx + 18, milieu, survol ? Ui.TEXT : Ui.MUTED);
        if (i % 3 < 2) Ui.hairline(g, cx, cx + cw, cy + CHIFFRE_H, 0xFFFFFF, 12, false, false);
    }

    /** Ligne « A faire » ; la premiere est la seule sur fond de couleur, sauf quand le coeur manque (il passe avant tout). */
    private void action(GuiGraphics g, Action a, int i, int mouseX, int mouseY) {
        int cy = actionY(i), h = FAIRE_H - 3;
        float milieu = cy + h / 2f;
        Packets.ArbreSaisonS2C sa = ClientClans.arbre();
        boolean survol = dans(mouseX, mouseY, tx, cy, tw, h), avant = i == 0 && !(sa != null && sa.saison() && !sa.coeur());
        Ui.soft(g, tx, cy, tw, h, avant ? Ui.argb(a.teinte(), survol ? 52 : 32) : Ui.argb(0xFFFFFF, survol ? 22 : 9));
        if (avant || survol) Ui.softOutline(g, tx + 1, cy + 1, tw - 2, h - 2, Ui.argb(a.teinte(), survol ? 170 : 100));
        Pictogrammes.dessiner(g, a.picto(), tx + 7, milieu - 5.5f, 11, Ui.argb(a.teinte(), 255));
        Pictogrammes.dessiner(g, Pictogrammes.SUITE, tx + tw - 14, milieu - 4.5f, 9, Ui.argb(survol ? 0xFFFFFF : Ui.MUTED, 255));
        int fin = tx + tw - 22;
        float sw = Ui.texte(g, font, Ui.lit(Ui.ellipsis(font, a.sous(), Ui.SMALL_GRAS, 130), Ui.SMALL_GRAS), Ui.SMALL_GRAS, fin, milieu, Ui.argb(Ui.TEXT, 255), 1);
        fin -= (int) sw + 10;
        if (a.ratio() >= 0) {
            fin -= 90;
            ecran.jauge(a.cle()).dessiner(g, fin, milieu - 1.5f, 90, 3, a.ratio(), a.teinte());
            fin -= 10;
        }
        Ui.texte(g, font, Ui.ellipsis(font, a.titre(), Ui.BOLD, fin - tx - 25), Ui.BOLD, tx + 25, milieu, Ui.TEXT);
    }

    private void activite(GuiGraphics g, int ay) {
        Ui.section(g, font, tr("gui.activite"), tx, ay, tw);
        List<Evenement> j = s.journal();
        float cy = ay + 17;
        if (j.isEmpty()) {
            Ui.texte(g, font, tr("gui.apercu.sans_activite"), Ui.SMALL, tx, cy, Ui.MUTED);
            return;
        }
        for (int i = 0; i < j.size() && cy + 4 <= y + h; i++, cy += 13) {
            Evenement e = j.get(i);
            Component quand = Ui.lit(Ui.ilYA(Math.max(0, ClientClans.maintenantServeur() - e.quand())), Ui.SMALL);
            float qw = Ui.texte(g, font, quand, Ui.SMALL, tx + tw, cy, Ui.argb(Ui.MUTED, 255), 1);
            Ui.point(g, tx + 1, Math.round(cy - 2.5f), i == 0 ? accent : Ui.FAINT, 255);
            // PERSO (autres mods) et PERMISSION ont leur propre mise en forme
            Ui.texte(g, font, Ui.ellipsis(font, e.texte().getString(), Ui.FONT, tw - 12 - (int) qw - 10), Ui.FONT, tx + 12, cy, Ui.TEXT);
        }
    }

    // ------------------------------------------------------------------ clics
    @Override
    public boolean mouseClicked(double mx, double my, int button) {
        if (button != 0) return false;
        Packets.ArbreSaisonS2C a = ClientClans.arbre();
        if (a != null && a.saison() && dans(mx, my, tx, y, tw, BandeSaison.H)) {
            ecran.aller(ClanScreen.Onglet.SAISON);
            return true;
        }
        for (int i = 0; i < 6; i++) {
            ClanScreen.Onglet vers = versChiffre(i);
            if (vers != null && dans(mx, my, chiffreX(i), chiffreY(i), colonne(), CHIFFRE_H)) {
                ecran.aller(vers);
                return true;
            }
        }
        for (int i = 0; i < actions.size(); i++) {
            if (dans(mx, my, tx, actionY(i), tw, FAIRE_H - 3)) {
                ecran.aller(actions.get(i).vers());
                return true;
            }
        }
        return false;
    }
}
