package fr.heralisz.clans.client.gui.tabs;

import fr.heralisz.clans.client.ClientClans;
import fr.heralisz.clans.client.gui.kit.Ui;
import fr.heralisz.clans.model.QueteEtat;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import net.minecraft.client.gui.GuiGraphics;

import java.util.List;
import java.util.Locale;

/**
 * Quetes (refait le 23/12) : « QUOTIDIENNES » puis « HEBDOMADAIRES », avec a droite le temps avant les suivantes. Les cartes
 * remplissent la ligne (3 le jour, 2 la semaine) : pictogramme de ce qu'il faut faire, titre, jauge animee, « 37 / 100 », et la
 * recompense en clair : XP du clan et herals de la banque. Terminee = carte verte avec une coche (avant : eteinte a 50 %).
 */
public final class QuetesTab extends Tab {
    private static final int CARTE_H = 84, ECART = 8;

    @Override
    protected void construire() {
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        section(g, tr("quete.quotidiennes"), s.resetJourMs(), y);
        cartes(g, s.quetesJour(), "jour", y + 13);
        int y2 = y + 13 + CARTE_H + 16;
        section(g, tr("quete.hebdomadaires"), s.resetSemaineMs(), y2);
        cartes(g, s.quetesSemaine(), "semaine", y2 + 13);
        // 18/11 : plus de note « les quêtes se valident toutes seules » sous les cartes
    }

    private void section(GuiGraphics g, String titre, long resetMs, int yy) {
        float cy = yy + 3.5f;
        float tw = Ui.caps(g, font, titre, x, cy, Ui.MUTED, 1.0f, -1);
        float rw = Ui.texte(g, font, Ui.tr(Ui.SMALL, "quete.reset_dans", Ui.duree(ClientClans.reste(resetMs))), Ui.SMALL, x + w, cy, Ui.argb(Ui.TEXT, 255), 1);
        Pictogrammes.dessiner(g, Pictogrammes.HORLOGE, x + w - rw - 13, cy - 5, 10, Ui.argb(Ui.MUTED, 255));
        Ui.hairline(g, x + (int) tw + 8, x + w - (int) rw - 20, yy + 4, 0xFFFFFF, 34, false, true);
    }

    private void cartes(GuiGraphics g, List<QueteEtat> quetes, String cle, int yy) {
        if (quetes.isEmpty()) {
            Ui.vide(g, font, Pictogrammes.LISTE, tr("gui.quetes.aucune"), null, x + w / 2f, yy + CARTE_H / 2f, w);
            return;
        }
        int n = Math.min(3, quetes.size());
        for (int i = 0; i < n; i++) {
            int cx = x + (w + ECART) * i / n;
            carte(g, quetes.get(i), cle + i, cx, yy, x + (w + ECART) * (i + 1) / n - ECART - cx);
        }
    }

    private static int picto(QueteEtat.Type t) {
        return switch (t) {
            case KILL_ZOMBIES, KILL_BOSS -> Pictogrammes.CRANE;
            case KILL_JOUEURS -> Pictogrammes.VISEUR;
            case LOOT_OUVERTS -> Pictogrammes.COFFRE;
            case TEMPS_JEU_MIN -> Pictogrammes.HORLOGE;
            case DEGATS -> Pictogrammes.ECLAIR;
            case CAPTURES, TENIR_ZONE_MIN -> Pictogrammes.DRAPEAU;
            case RAVITAILLEMENTS -> Pictogrammes.CADEAU;
            case DEPOTS_BANQUE -> Pictogrammes.PIECE;
            case DISTANCE_M -> Pictogrammes.REPERE;
        };
    }

    private void carte(GuiGraphics g, QueteEtat q, String cle, int cx, int cy, int cw) {
        boolean fini = q.terminee;
        int teinte = fini ? Ui.OK : accent;
        Ui.carte(g, cx, cy, cw, CARTE_H, false);
        if (fini) {
            Ui.soft(g, cx, cy, cw, CARTE_H, Ui.argb(Ui.OK, 16));
            Ui.softOutline(g, cx + 1, cy + 1, cw - 2, CARTE_H - 2, Ui.argb(Ui.OK, 110));
        }
        Ui.ecusson(g, fini ? Pictogrammes.COCHE : picto(q.type), cx + 8, cy + 8, 20, teinte);
        int max = cw - 36 - 8;
        Ui.texte(g, font, Ui.ellipsis(font, q.titre(Ui.french()), Ui.BOLD, max), Ui.BOLD, cx + 36, cy + 13, Ui.TEXT);
        Ui.caps(g, font, Ui.spacedEllipsis(font, tr(q.type.libelle()).toUpperCase(Locale.ROOT), Ui.SMALL, 0.6f, max), cx + 36, cy + 24.5f, Ui.MUTED, 0.6f, -1);
        ecran.jauge(cle).dessiner(g, cx + 8, cy + 36, cw - 16, 5, fini ? 1 : q.ratio(), teinte);
        Ui.texte(g, font, Ui.nombre(Math.min(q.progression, q.objectif)) + " / " + Ui.nombre(q.objectif), Ui.BOLD, cx + 8, cy + 51, Ui.TEXT);
        if (fini) Ui.texte(g, font, Ui.tr(Ui.BOLD, "quete.terminee"), Ui.BOLD, cx + cw - 8, cy + 51, Ui.argb(Ui.OK, 255), 1);
        else Ui.texte(g, font, Ui.lit(Ui.pct(Math.floor(q.ratio() * 100)), Ui.SMALL), Ui.SMALL, cx + cw - 8, cy + 51, Ui.argb(Ui.MUTED, 255), 1);
        // recompense : XP du clan, herals versees a la banque
        Ui.hairline(g, cx + 8, cx + cw - 8, cy + 61, 0xFFFFFF, 24, false, true);
        float ry = cy + 72.5f;
        Pictogrammes.dessiner(g, Pictogrammes.HAUT, cx + 8, ry - 4.5f, 9, Ui.argb(teinte, 255));
        float rw = Ui.texte(g, font, tr("gui.niveau.xp.valeur", "+" + Ui.nombre(q.xp)), Ui.SMALL_GRAS, cx + 19, ry, Ui.TEXT);
        Ui.texte(g, font, Ui.jetonsSigne(q.argent, Ui.SMALL_GRAS), Ui.SMALL_GRAS, cx + 19 + rw + 12, ry, Ui.argb(Ui.OR, 255), -1);
    }
}
