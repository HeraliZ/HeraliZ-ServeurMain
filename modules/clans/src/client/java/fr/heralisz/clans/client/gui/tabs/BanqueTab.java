package fr.heralisz.clans.client.gui.tabs;

import fr.heralisz.clans.client.ClientClans;
import fr.heralisz.clans.client.gui.kit.HzButton;
import fr.heralisz.clans.client.gui.kit.HzField;
import fr.heralisz.clans.client.gui.kit.HzScroll;
import fr.heralisz.clans.client.gui.kit.Ui;
import fr.heralisz.clans.model.Mouvement;
import fr.heralisz.clans.model.Perm;
import fr.heralisz.clans.network.Packets;
import fr.heralisz.clans.registry.Sons;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;

import java.util.List;

/**
 * Banque (refaite le 23/12 : DEPOSER et RETIRER se voyaient a peine) : a gauche la carte du solde du clan, le solde du joueur,
 * le montant, DEPOSER (dore, action principale) et RETIRER cote a cote, avec sous chacun ce qui manque quand le montant est
 * trop grand ; puis le coffre du clan. A droite les 30 derniers mouvements : fleche verte (entre) ou rouge (sort), date,
 * joueur, montant, motif. Le solde est dans une police a sa vraie taille (regle du 23/10 : jamais de texte agrandi).
 */
public final class BanqueTab extends Tab {
    private static final int LIGNE = 16, GAUCHE = 208, ECART = 6, DEMI = (GAUCHE - ECART) / 2;
    /** Decalages verticaux de la colonne de gauche. */
    private static final int Y_CHAMP = 80, Y_BOUTONS = 107, Y_MANQUE = 134, Y_COFFRE = 164;
    private HzField montant;
    private HzButton deposer, retirer, coffre;

    @Override
    protected void construire() {
        montant = new HzField(x, y + Y_CHAMP, GAUCHE, 20, 12, HzField.NOMBRE).accent(Ui.OR).remplacerAuFocus(true)
                .placeholder(tr("gui.banque.montant")).suffix(Ui.motJetons(2));
        montant.setValue(ecran.brouillon("banque.montant", ""));
        montant.setResponder(v -> {
            ecran.garderBrouillon("banque.montant", v);
            majBoutons();
        });
        ecran.ajouter(montant);
        deposer = new HzButton(x, y + Y_BOUTONS, DEMI, 20, Component.translatable("banque.deposer"), Ui.OR, () -> envoyerMontant(true))
                .look(HzButton.Look.PRIMARY);
        retirer = new HzButton(x + DEMI + ECART, y + Y_BOUTONS, DEMI, 20, Component.translatable("banque.retirer"), accent, () -> envoyerMontant(false));
        if (!s.jePeux(Perm.BANQUE_DEPOSER)) deposer.picto(Pictogrammes.CADENAS);
        if (!s.jePeux(Perm.BANQUE_RETIRER)) retirer.picto(Pictogrammes.CADENAS);
        ecran.ajouter(deposer);
        ecran.ajouter(retirer);
        // coffre du clan (3.5.0) : une ligne de cases, ouverte par le serveur (écran de coffre de Minecraft)
        coffre = new HzButton(x, y + Y_COFFRE, GAUCHE, 20, Component.translatable("gui.banque.coffre"), accent, () -> {
            Ui.son(Sons.BANQUE, 0.5f);
            envoyer(new Packets.SimpleC2S(Packets.SimpleC2S.Genre.COFFRE));
        }).picto(Pictogrammes.COFFRE);
        coffre.active = s.jePeux(Perm.BANQUE_DEPOSER) || s.jePeux(Perm.BANQUE_RETIRER);
        ecran.ajouter(coffre);
        majBoutons();
        if (s.jePeux(Perm.BANQUE_JOURNAL)) {
            Liste liste = new Liste(x + GAUCHE + 24, y + 14, w - GAUCHE - 24, h - 14);
            liste.accent(accent);
            liste.setContentHeight(s.journalBanque().size() * LIGNE);
            ecran.ajouter(liste);
        }
    }

    private long valeur() {
        try {
            return montant.getValue().isEmpty() ? 0 : Long.parseLong(montant.getValue());
        } catch (NumberFormatException ex) {
            return 0;
        }
    }

    private void majBoutons() {
        long v = valeur();
        deposer.active = s.jePeux(Perm.BANQUE_DEPOSER) && v > 0 && v <= s.monSolde();
        retirer.active = s.jePeux(Perm.BANQUE_RETIRER) && v > 0 && v <= s.banque();
    }

    private void envoyerMontant(boolean depot) {
        long v = valeur();
        if (v <= 0) return;
        Ui.son(Sons.BANQUE, 0.7f);
        envoyer(new Packets.BanqueC2S(depot, v));
        montant.setValue("");
        ecran.garderBrouillon("banque.montant", "");
        majBoutons();
    }

    @Override
    public void tick() {
        montant.tick();
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        // solde du clan
        Ui.carte(g, x, y, GAUCHE, 54, false);
        Ui.ecusson(g, Pictogrammes.PIECE, x + 10, y + 12, 30, Ui.OR);
        Ui.caps(g, font, tr("banque.solde"), x + 50, y + 16, Ui.MUTED, 1.0f, -1);
        Component gros = Ui.jetonsGlyphe(s.banque(), Ui.MONTANT);
        boolean tient = font.width(gros) <= GAUCHE - 58;
        ResourceLocation police = tient ? Ui.MONTANT : Ui.GROS;
        Ui.texte(g, font, tient ? gros : Ui.jetonsGlyphe(s.banque(), Ui.GROS), police, x + 50, y + 35, Ui.argb(Ui.OR, 255), -1);
        // solde du joueur, puis le montant a deposer ou a retirer
        Ui.texte(g, font, Ui.in(Component.translatable("banque.votre_solde", Ui.jetons(s.monSolde(), Ui.FONT)), Ui.FONT), Ui.FONT, x, y + 66,
                Ui.argb(Ui.TEXT, 255), -1);
        // sous chaque bouton, ce qui manque quand le montant est trop grand
        long v = valeur();
        boolean retrait = s.jePeux(Perm.BANQUE_RETIRER);
        if (s.jePeux(Perm.BANQUE_DEPOSER) && v > s.monSolde()) manque(g, v - s.monSolde(), x);
        if (retrait && v > s.banque()) manque(g, v - s.banque(), x + DEMI + ECART);
        if (!retrait && v <= s.monSolde()) {
            Ui.texte(g, font, Ui.ellipsis(font, tr("gui.banque.retrait_reserve"), Ui.SMALL, GAUCHE), Ui.SMALL, x, y + Y_MANQUE, Ui.MUTED);
        }
        Ui.hairline(g, x, x + GAUCHE, y + Y_COFFRE - 13, 0xFFFFFF, 34, false, true);
        Ui.texte(g, font, Ui.ellipsis(font, tr("gui.banque.coffre_aide"), Ui.SMALL, GAUCHE), Ui.SMALL, x, y + Y_COFFRE + 28, Ui.MUTED);
        // separateur vertical doux
        g.fill(x + GAUCHE + 11, y, x + GAUCHE + 12, y + h, Ui.argb(0xFFFFFF, 18));
        // journal
        int jx = x + GAUCHE + 24, jw = w - GAUCHE - 24;
        Ui.section(g, font, tr("banque.mouvements"), jx, y, jw);
        if (!s.jePeux(Perm.BANQUE_JOURNAL)) {
            Ui.vide(g, font, Pictogrammes.CADENAS, tr("gui.banque.journal_reserve"), null, jx + jw / 2f, y + h / 2f, jw);
        } else if (s.journalBanque().isEmpty()) {
            Ui.vide(g, font, Pictogrammes.PIECE, tr("gui.banque.journal_vide"), null, jx + jw / 2f, y + h / 2f, jw);
        }
    }

    private void manque(GuiGraphics g, long combien, int mx) {
        Component c = Ui.in(Component.translatable("gui.manque", Ui.jetons(combien, Ui.SMALL)), Ui.SMALL);
        if (font.width(c) > DEMI) c = Ui.jetonsSigne(-combien, Ui.SMALL);     // tres gros montant : le nombre seul, il tient sous son bouton
        Ui.texte(g, font, c, Ui.SMALL, mx, y + Y_MANQUE, Ui.argb(Ui.DANGER, 255), -1);
    }

    private final class Liste extends HzScroll {
        Liste(int x, int y, int w, int h) {
            super(x, y, w, h);
        }

        @Override
        protected void renderContent(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
            List<Mouvement> l = s.journalBanque();
            long now = ClientClans.maintenantServeur();
            int premiere = Math.max(0, getScroll() / LIGNE), derniere = Math.min(l.size(), (getScroll() + getHeight()) / LIGNE + 1);
            int wl = getWidth() - 4;
            for (int i = premiere; i < derniere; i++) {
                Mouvement m = l.get(i);
                int ly = getY() + i * LIGNE;
                float cy = ly + LIGNE / 2f;
                if (dans(mouseX, mouseY, getX(), ly, wl, LIGNE)) Ui.soft(g, getX(), ly, wl, LIGNE, Ui.argb(0xFFFFFF, 14));
                boolean entre = m.montant() >= 0;
                int c = Ui.argb(entre ? Ui.OK : Ui.DANGER, 255);
                Pictogrammes.dessiner(g, entre ? Pictogrammes.HAUT : Pictogrammes.BAS, getX() + 2, cy - 4, 8, c);
                Ui.texte(g, font, Ui.dateCourte(m.quand(), now), Ui.SMALL, getX() + 15, cy, Ui.MUTED);
                Ui.texte(g, font, Ui.ellipsis(font, m.nom(), Ui.FONT, 82), Ui.FONT, getX() + 46, cy, Ui.TEXT);
                Ui.texte(g, font, Ui.jetonsSigne(m.montant(), Ui.BOLD), Ui.BOLD, getX() + 206, cy, c, 1);
                String motif = Component.translatable("banque.motif." + m.motif()).getString();
                if (motif.startsWith("banque.motif.")) motif = m.motif();
                Ui.texte(g, font, Ui.ellipsis(font, motif, Ui.SMALL, wl - 214), Ui.SMALL, getX() + 214, cy, Ui.MUTED);
                if (i < l.size() - 1) Ui.hairline(g, getX(), getX() + wl, ly + LIGNE - 1, 0xFFFFFF, 14, false, true);
            }
        }
    }
}
