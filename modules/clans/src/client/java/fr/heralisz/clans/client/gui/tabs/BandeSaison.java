package fr.heralisz.clans.client.gui.tabs;

import fr.heralisz.clans.client.gui.kit.Ui;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;

import javax.annotation.Nullable;

/**
 * Bandeau « le clan dans la saison » (28/12), le meme en haut de l'Apercu et de l'onglet Saison, celui que le coeur du clan
 * ouvre : la place au general en grand, le coeur juste dessous, puis les points PVE, PVP et Events alignes a droite sous leur
 * nom (dans l'onglet Saison, sur les colonnes du classement). Une seule couleur vive : l'ambre, quand le coeur n'est pas pose
 * et que le clan ne gagne rien. Avant : deux dessins differents, et le meme rang ecrit jusqu'a trois fois sur l'ecran.
 */
final class BandeSaison {
    private BandeSaison() {
    }

    static final int H = 38;

    /**
     * @param attente  phrase affichee seule (pas de saison, chargement), null quand la saison est en cours
     * @param colonnes bord droit de chaque categorie, depuis x
     * @param rangs    places du clan (PVE, PVP, events, general ; 0 : non classe)
     * @param places   ecrire aussi la place dans chaque categorie, devant son nom (« 2e PVE »)
     * @param lien     fleche a droite : le bandeau mene a l'onglet Saison
     */
    static void dessiner(GuiGraphics g, Font font, int x, int y, int w, @Nullable String attente, boolean coeur, int[] colonnes, int[] rangs,
                         long pve, long pvp, long events, boolean places, boolean lien, boolean survol) {
        boolean manque = attente == null && !coeur;
        int teinte = attente != null ? Ui.FAINT : manque ? Ui.AMBRE : Ui.OR, cx = x + 42, max = w - 42 - (lien ? 26 : 10);
        Ui.carte(g, x, y, w, H, survol);
        if (manque) {
            Ui.soft(g, x, y, w, H, Ui.argb(teinte, 16));
            Ui.softOutline(g, x + 1, y + 1, w - 2, H - 2, Ui.argb(teinte, survol ? 170 : 90));
        }
        Ui.ecusson(g, manque ? Pictogrammes.COEUR : Pictogrammes.COUPE, x + 8, y + 7, 24, teinte);
        if (lien && attente == null) Pictogrammes.dessiner(g, Pictogrammes.SUITE, x + w - 18, y + H / 2f - 5, 10, Ui.argb(survol ? 0xFFFFFF : Ui.MUTED, 255));
        if (attente != null) {
            Ui.texte(g, font, Ui.ellipsis(font, attente, Ui.BOLD, max), Ui.BOLD, cx, y + H / 2f, Ui.MUTED);
            return;
        }
        if (manque) {
            Ui.texte(g, font, Ui.ellipsis(font, Tab.tr("gui.saison.coeur_non"), Ui.BOLD, max), Ui.BOLD, cx, y + 13, Ui.AMBRE);
            Ui.texte(g, font, Ui.ellipsis(font, Tab.tr("gui.saison.note"), Ui.SMALL, max), Ui.SMALL, cx, y + 26, Ui.TEXT);
            return;
        }
        int general = rangs.length > 3 ? rangs[3] : 0;
        if (general > 0) {
            float rw = Ui.texte(g, font, SaisonTab.rang(general), Ui.GROS, cx, y + 13.5f, general <= 3 ? Ui.OR : Ui.TEXT);
            Ui.texte(g, font, Tab.tr("gui.apercu.general"), Ui.SMALL, cx + rw + 5, y + 15, Ui.MUTED);
        } else {
            Ui.texte(g, font, Tab.tr("gui.saison.non_classe"), Ui.BOLD, cx, y + 13.5f, Ui.TEXT);
        }
        Pictogrammes.dessiner(g, Pictogrammes.COEUR, cx, y + 23.5f, 8, Ui.argb(Ui.OK, 255));
        Ui.texte(g, font, Tab.tr("gui.saison.coeur_ok"), Ui.SMALL, cx + 12, y + 27.5f, Ui.OK);
        for (int i = 0; i < 3; i++) {
            float xd = x + colonnes[i];
            float lw = Ui.caps(g, font, Tab.tr(SaisonTab.CATEGORIES_COURTES[i]), xd, y + 13.5f, SaisonTab.COULEURS[i], 0.8f, 1);
            if (places && i < rangs.length && rangs[i] > 0) {
                Ui.texte(g, font, Ui.lit(SaisonTab.rang(rangs[i]), Ui.SMALL), Ui.SMALL, xd - lw - 5, y + 13.5f, Ui.argb(Ui.MUTED, 255), 1);
            }
            Ui.texte(g, font, Ui.lit(Ui.nombre(i == 0 ? pve : i == 1 ? pvp : events), Ui.BOLD), Ui.BOLD, xd, y + 27, Ui.argb(Ui.TEXT, 255), 1);
        }
    }
}
