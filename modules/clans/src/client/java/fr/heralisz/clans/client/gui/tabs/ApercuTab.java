package fr.heralisz.clans.client.gui.tabs;

import fr.heralisz.clans.client.ClientClans;
import fr.heralisz.clans.client.gui.ClanScreen;
import fr.heralisz.clans.client.gui.kit.BannerArt;
import fr.heralisz.clans.client.gui.kit.Ui;
import fr.heralisz.clans.model.Arbre;
import fr.heralisz.clans.model.ClanSnapshot;
import fr.heralisz.clans.model.Evenement;
import fr.heralisz.clans.model.Niveaux;
import fr.heralisz.clans.model.Perm;
import fr.heralisz.clans.model.QueteEtat;
import fr.heralisz.clans.model.Stats;
import fr.heralisz.clans.network.Packets;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.List;

/**
 * Apercu (refait le 23/12 : « comprehensible simplement ») : a gauche la banniere et la description ; a droite, de haut en
 * bas, ce qui compte le plus d'abord : la place du clan dans la saison (ou « Pas de coeur pose », en ambre), six tuiles a
 * pictogramme, « A faire » (la quete la plus avancee, le prochain niveau, le point a depenser ou la place libre) et les
 * dernieres lignes d'activite. Tout ce qui s'eclaire au survol mene a l'onglet concerne.
 */
public final class ApercuTab extends Tab {
    /** Colonne de droite ; bande de la saison, tuiles, cartes « A faire » (hauteurs). */
    private static final int DROITE = 112, BANDE_H = 38, TUILE_H = 32, CARTE_H = 34;

    /** Une carte « A faire » : pictogramme, deux lignes, jauge facultative (ratio negatif : aucune), onglet ou elle mene. */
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
        quete();
        niveau();
        if (!point()) place();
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

    private void niveau() {
        if (s.niveau() >= Niveaux.MAX || s.xpSuivant() <= 0) return;
        actions.add(new Action("niveau", Pictogrammes.HAUT, accent, tr("gui.niveau.n", s.niveau() + 1),
                tr("gui.niveau.reste", Ui.nombre(Math.max(0, s.xpSuivant() - s.xp()))), s.xp() / (float) s.xpSuivant(), ClanScreen.Onglet.NIVEAU));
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
        tuiles(g, mouseX, mouseY);
        int cy = y + BANDE_H + 6 + 2 * TUILE_H + 6 + 10;
        if (!actions.isEmpty()) {
            Ui.section(g, font, tr("gui.apercu.a_faire"), tx, cy, tw);
            cy += 13;
            for (int i = 0; i < actions.size(); i++) carte(g, actions.get(i), carteX(i), cy, carteX(i + 1) - 6 - carteX(i), mouseX, mouseY);
            cy += CARTE_H + 10;
        }
        activite(g, cy);
    }

    private int carteX(int i) {
        return tx + (tw + 6) * i / actions.size();
    }

    /** Place du clan dans la saison : ce que tout le serveur se dispute, donc en premier. */
    private void saison(GuiGraphics g, int mouseX, int mouseY) {
        Packets.ArbreSaisonS2C a = ClientClans.arbre();
        boolean active = a != null && a.saison(), sansCoeur = active && !a.coeur(), survol = active && dans(mouseX, mouseY, tx, y, tw, BANDE_H);
        int teinte = !active ? Ui.FAINT : sansCoeur ? Ui.AMBRE : Ui.OR;
        Ui.carte(g, tx, y, tw, BANDE_H, survol);
        if (active) {
            Ui.soft(g, tx, y, tw, BANDE_H, Ui.argb(teinte, 14));
            Ui.softOutline(g, tx + 1, y + 1, tw - 2, BANDE_H - 2, Ui.argb(teinte, survol ? 150 : 70));
        }
        Ui.ecusson(g, sansCoeur ? Pictogrammes.COEUR : Pictogrammes.COUPE, tx + 8, y + 7, 24, teinte);
        int cx = tx + 42;
        if (!active) {
            Ui.texte(g, font, tr("gui.saison.arretee"), Ui.BOLD, cx, y + BANDE_H / 2f, Ui.MUTED);
            return;
        }
        int max = tw - 42 - 24;
        if (sansCoeur) {
            Ui.texte(g, font, Ui.ellipsis(font, tr("gui.saison.coeur_non"), Ui.BOLD, max), Ui.BOLD, cx, y + 13, Ui.AMBRE);
            Ui.texte(g, font, Ui.ellipsis(font, tr("gui.saison.note"), Ui.SMALL, max), Ui.SMALL, cx, y + 26, Ui.TEXT);
        } else {
            int general = rang(a, 3);
            if (general > 0) {
                Ui.texte(g, font, SaisonTab.rang(general), Ui.GROS, cx, y + 14, general <= 3 ? Ui.OR : Ui.TEXT);
                Ui.caps(g, font, tr("gui.apercu.general"), cx, y + 28, Ui.MUTED, 0.8f, -1);
            } else {
                Ui.texte(g, font, tr("gui.saison.non_classe"), Ui.BOLD, cx, y + BANDE_H / 2f, Ui.TEXT);
            }
            long[] pts = {a.pve(), a.pvp(), a.events()};
            for (int i = 0; i < 3; i++) {
                int px = tx + 146 + i * 86;
                Ui.caps(g, font, tr(SaisonTab.CATEGORIES_COURTES[i]), px, y + 12, SaisonTab.COULEURS[i], 0.8f, -1);
                float pw = Ui.texte(g, font, Ui.nombre(pts[i]), Ui.BOLD, px, y + 26, Ui.TEXT);
                if (rang(a, i) > 0) Ui.texte(g, font, "· " + SaisonTab.rang(rang(a, i)), Ui.SMALL, px + pw + 4, y + 26, Ui.MUTED);
            }
        }
        Pictogrammes.dessiner(g, Pictogrammes.SUITE, tx + tw - 20, y + BANDE_H / 2f - 6, 12, Ui.argb(survol ? 0xFFFFFF : Ui.MUTED, 255));
    }

    private static int rang(Packets.ArbreSaisonS2C a, int i) {
        return i < a.rangs().length ? a.rangs()[i] : 0;
    }

    private void tuiles(GuiGraphics g, int mouseX, int mouseY) {
        Stats t = s.totaux();
        long age = ClientClans.maintenantServeur() - s.creeLe(), jours = age / 86400_000L;
        // 31/10 : capture des zones a partir du niveau 5 du clan (puis amelioration Territoires) : « Niv. 5 » avant
        boolean ferme = s.niveau() < Arbre.NIVEAU_CAPTURE && s.territoires().isEmpty();
        String zones = ferme ? tr("gui.tuile.territoires_niveau", Arbre.NIVEAU_CAPTURE) : s.territoires().size() + " / " + s.territoiresMax();
        ResourceLocation pb = Ui.ajuster(font, Ui.jetonsGlyphe(s.banque(), Ui.GROS), tuileX(1) - 6 - tx - 41);
        tuile(g, 0, Pictogrammes.PIECE, Ui.OR, pb, pb == Ui.GROS ? Ui.jetonsGlyphe(s.banque(), pb) : Ui.jetons(s.banque(), pb), "gui.tuile.banque",
                mouseX, mouseY);
        tuile(g, 1, Pictogrammes.MEMBRES, accent, Ui.GROS, Ui.lit(s.membres().size() + " / " + s.membresMax(), Ui.GROS), "gui.tuile.membres", mouseX, mouseY);
        tuile(g, 2, ferme ? Pictogrammes.CADENAS : Pictogrammes.DRAPEAU, ferme ? Ui.MUTED : Ui.OK, Ui.GROS, Ui.lit(zones, Ui.GROS), "gui.tuile.territoires", mouseX, mouseY);
        tuile(g, 3, Pictogrammes.CRANE, Ui.DANGER, Ui.GROS, Ui.lit(Ui.nombre(t.kills), Ui.GROS), "gui.tuile.kills", mouseX, mouseY);
        tuile(g, 4, Pictogrammes.VISEUR, Ui.ACCENT_NEUTRE, Ui.GROS, Ui.lit(Ui.ratio(t.kd()), Ui.GROS), "gui.tuile.kd", mouseX, mouseY);
        tuile(g, 5, Pictogrammes.HORLOGE, Ui.MUTED, Ui.GROS, Ui.lit(jours >= 1 ? jours + tr("gui.duree.j") : Ui.duree(age), Ui.GROS), "gui.tuile.anciennete",
                mouseX, mouseY);
        if (!s.territoires().isEmpty() && dans(mouseX, mouseY, tuileX(2), tuileY(0), tuileX(3) - 6 - tuileX(2), TUILE_H)) {
            List<Component> l = new ArrayList<>(s.territoires().size() + 1);
            l.add(Ui.tr(Ui.BOLD, "gui.tuile.territoires"));
            for (ClanSnapshot.TerritoireVue z : s.territoires()) l.add(Ui.lit(z.nom(), Ui.FONT));
            ecran.infobulle(l);
        }
    }

    private int tuileX(int colonne) {
        return tx + (tw + 6) * colonne / 3;
    }

    private int tuileY(int rangee) {
        return y + BANDE_H + 6 + rangee * (TUILE_H + 6);
    }

    /** Onglet ou mene la tuile i (null : aucune). */
    @Nullable
    private static ClanScreen.Onglet versTuile(int i) {
        return i == 0 ? ClanScreen.Onglet.BANQUE : i == 1 ? ClanScreen.Onglet.MEMBRES : null;
    }

    private void tuile(GuiGraphics g, int i, int picto, int teinte, ResourceLocation police, Component valeur, String cle, int mouseX, int mouseY) {
        int bx = tuileX(i % 3), by = tuileY(i / 3), bw = tuileX(i % 3 + 1) - 6 - bx;
        Ui.tuile(g, font, bx, by, bw, TUILE_H, picto, teinte, police, valeur, Ui.TEXT, tr(cle));
        if (versTuile(i) != null && dans(mouseX, mouseY, bx, by, bw, TUILE_H)) Ui.softOutline(g, bx + 1, by + 1, bw - 2, TUILE_H - 2, Ui.argb(teinte, 170));
    }

    private void carte(GuiGraphics g, Action a, int cx, int cy, int cw, int mouseX, int mouseY) {
        boolean survol = dans(mouseX, mouseY, cx, cy, cw, CARTE_H);
        Ui.carte(g, cx, cy, cw, CARTE_H, survol);
        if (survol) Ui.softOutline(g, cx + 1, cy + 1, cw - 2, CARTE_H - 2, Ui.argb(a.teinte(), 170));
        boolean jauge = a.ratio() >= 0;
        Ui.ecusson(g, a.picto(), cx + 6, cy + (jauge ? 5 : 7), 20, a.teinte());
        int lx = cx + 32, max = cw - 32 - 16;
        float haut = jauge ? 0 : 2;
        Ui.texte(g, font, Ui.ellipsis(font, a.titre(), Ui.SMALL_GRAS, max), Ui.SMALL_GRAS, lx, cy + 10 + haut, Ui.TEXT);
        Ui.texte(g, font, Ui.ellipsis(font, a.sous(), Ui.SMALL, max), Ui.SMALL, lx, cy + 20.5f + haut, Ui.MUTED);
        if (jauge) ecran.jauge(a.cle()).dessiner(g, cx + 7, cy + CARTE_H - 5.5f, cw - 14, 2.5f, a.ratio(), a.teinte());
        Pictogrammes.dessiner(g, Pictogrammes.SUITE, cx + cw - 14, cy + (jauge ? 10 : 12), 9, Ui.argb(survol ? 0xFFFFFF : Ui.FAINT, 255));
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
        if (a != null && a.saison() && dans(mx, my, tx, y, tw, BANDE_H)) {
            ecran.aller(ClanScreen.Onglet.SAISON);
            return true;
        }
        for (int i = 0; i < 6; i++) {
            ClanScreen.Onglet vers = versTuile(i);
            if (vers != null && dans(mx, my, tuileX(i % 3), tuileY(i / 3), tuileX(i % 3 + 1) - 6 - tuileX(i % 3), TUILE_H)) {
                ecran.aller(vers);
                return true;
            }
        }
        int cy = y + BANDE_H + 6 + 2 * TUILE_H + 6 + 10 + 13;
        for (int i = 0; i < actions.size(); i++) {
            if (dans(mx, my, carteX(i), cy, carteX(i + 1) - 6 - carteX(i), CARTE_H)) {
                ecran.aller(actions.get(i).vers());
                return true;
            }
        }
        return false;
    }
}
