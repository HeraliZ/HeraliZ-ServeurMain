package fr.heraliz.casino.client.screen;

import fr.heraliz.casino.block.entity.CashierBlockEntity;
import fr.heraliz.casino.client.PontEconomieClient;
import fr.heraliz.casino.client.render.scene.UiAtlas;
import fr.heraliz.casino.client.screen.ui.Pinceau;
import fr.heraliz.casino.client.screen.ui.Police;
import fr.heraliz.casino.client.screen.ui.UiButton;
import fr.heraliz.casino.config.CasinoConfig;
import fr.heraliz.casino.economy.Chips;
import fr.heraliz.casino.economy.EconomieServeur;
import fr.heraliz.casino.registry.ModRegistry;
import fr.heraliz.grades.client.boutique.Trace;
import fr.heraliz.noyau.client.kit.CaseVerre;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.Noms;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.events.GuiEventListener;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

/**
 * Caisse : une ligne par echange avec ses boutons d'echange des capsules (jetons de casino, trouvees sur la carte)
 * contre des objets, puis les encaissements par commande. Le change avec les herals est ferme par le code
 * (EconomieServeur.CHANGE_HERALS) : sa ligne n'apparait plus, le pied de l'ecran rappelle ou trouver les capsules.
 * <p>24/12 : un seul panneau de verre, comme le marchand et l'hotel des ventes : l'objet dans sa case, son nom a la couleur
 * de sa rarete, le prix, ce qu'on en a deja, les quantites. Volume, explication et croix dans l'en-tete : plus de barre en bas.
 */
public class CashierScreen extends MachineScreen<CashierBlockEntity> {
    private static final int ROW = 27, MAX_ROWS = 10, BW = 42, TROU = 4, GROUPE = 3 * BW + 2 * TROU, TETE = 46, COLONNES = 17, PIED = 24;
    /** Ligne des jetons du serveur : jetons de casino vises par les boutons d'achat et de revente (0 = tout revendre). */
    private static final long[] SERVER_BUY = {10, 100, 1000}, SERVER_SELL = {10, 100, 0};

    /**
     * Une ligne de la caisse. server : change avec les jetons du serveur (chips = jetons de casino et amount = jetons du
     * serveur pour une unite du taux).
     */
    private record Line(int index, boolean command, boolean server, ItemStack icon, Component name, long chips, long amount, boolean buy, boolean sell) {
    }

    private final List<Line> lines = new ArrayList<>();
    /** Nom et prix ecrits de chaque ligne, couleur de la rarete (case) et du nom ; nombre deja sur soi (relu a chaque tick). */
    private final List<String> noms = new ArrayList<>(), prix = new ArrayList<>();
    private final List<Integer> raretes = new ArrayList<>(), teintes = new ArrayList<>();
    private String[] surSoi = new String[0];
    private final List<UiButton> serverButtons = new ArrayList<>();
    private int lx, ly, lw, lh;
    /** Lignes affichees : autant que la hauteur de l'ecran le permet (au plus MAX_ROWS) ; les autres a la molette. */
    private int shown, defile;
    /** Au moins une ligne propose l'achat de capsules (sinon la colonne ACHETER n'est pas affichee). */
    private boolean anyBuy;

    public CashierScreen(CashierBlockEntity be) {
        super(be);
        CasinoConfig.Cashier c = CasinoConfig.get().caisse;
        CasinoConfig.JetonsServeur eco = c.economie;
        if (EconomieServeur.ouvert() && (eco.achat || eco.vente)) {
            lines.add(new Line(-1, false, true, ItemStack.EMPTY, Component.empty(), eco.jetonsCasino, eco.jetonsServeur, eco.achat, eco.vente));
        }
        // toutes les lignes sont gardees (plus de 10 : la liste defile a la molette)
        for (int i = 0; c.echangesObjets && i < c.echanges.size(); i++) {
            CasinoConfig.Exchange e = c.echanges.get(i);
            ItemStack s = CashierBlockEntity.stack(e);
            if (s == null || e.jetons <= 0 || !e.permis() || (!e.achat && !e.vente)) continue;
            // achat de capsules : jamais avec un objet a NBT (le serveur le refuse aussi)
            boolean buy = e.achat && !s.hasTag();
            if (!buy && !e.vente) continue;
            lines.add(new Line(i, false, false, s, s.getHoverName(), e.jetons, 1, buy, e.vente));
        }
        for (int i = 0; i < c.encaissements.size(); i++) {
            CasinoConfig.CommandExchange e = c.encaissements.get(i);
            if (e.jetons <= 0 || e.commande == null || e.commande.isBlank()) continue;
            lines.add(new Line(i, true, false, new ItemStack(ModRegistry.chip(2)), Component.literal(e.nom), e.jetons, e.montant, false, true));
        }
        for (Line l : lines) {
            anyBuy |= l.buy;
            int rare = l.server || l.command ? -1 : CaseVerre.couleurRarete(l.icon);
            raretes.add(rare < 0 ? CREAM : rare);
            teintes.add(l.server || l.command ? CREAM : teinte(l.icon));
            noms.add(l.server ? "" : l.command ? l.amount + " " + l.name.getString() : Noms.de(l.icon));
            prix.add(Chips.format(l.chips));
        }
    }

    /**
     * Couleur du nom, la meme que dans l'infobulle (HeraliZ Loot, NomsRarete, sans dependance) : celle de sa rarete, sinon
     * celle de l'objet (cles des caisses, camouflages), sinon le blanc des textes.
     */
    private static int teinte(ItemStack s) {
        Component nom = s.getHoverName();
        try {
            nom = (Component) Class.forName("fr.heraliz.loot.client.NomsRarete").getMethod("nom", ItemStack.class, Component.class).invoke(null, s, nom);
        } catch (ReflectiveOperationException | LinkageError | RuntimeException e) {
            // HeraliZ Loot absent : couleur propre de l'objet
        }
        Optional<Integer> c = nom.visit((style, t) -> style.getColor() == null || t.isBlank() ? Optional.empty() : Optional.of(style.getColor().getValue()), s.getRarity().getStyleModifier().apply(Style.EMPTY));
        return c.orElse(CREAM);
    }

    @Override
    protected void dock(Dock d) {
        // la caisse n'a pas de mise : volume, "i" et croix sont dans l'en-tete
    }

    /** Panneau au milieu, autant de lignes que la hauteur le permet. */
    private void mesurer() {
        lw = Math.min(width - 12, anyBuy ? 640 : 508);
        shown = Math.max(1, Math.min(Math.min(lines.size(), MAX_ROWS), (height - 20 - TETE - COLONNES - PIED) / ROW));
        defile = Math.max(0, Math.min(defile, lines.size() - shown));
        lh = TETE + COLONNES + shown * ROW + PIED;
        lx = (width - lw) / 2;
        ly = (height - lh) / 2;
        sellX = lx + lw - 16 - GROUPE;
        buyX = sellX - 12 - GROUPE;
    }

    /** Premiere case de boutons ; prix aligne a droite et nombre deja porte juste avant. */
    private int sellX, buyX;

    private int debutBoutons() {
        return anyBuy ? buyX : sellX;
    }

    @Override
    protected boolean placerIcones(UiButton volume, UiButton info, UiButton fermer) {
        mesurer();
        dockX = lx;
        dockW = 0;
        int x = lx + lw - 24;
        for (UiButton b : new UiButton[]{fermer, info, volume}) {
            b.poser(x, ly + 10, 16, 16);
            place(b, x, ly + 10);
            x -= 19;
        }
        return true;
    }

    @Override
    protected boolean showBalance() {
        return false;
    }

    @Override
    protected int etatY() {
        return ly + lh - ETAT_H - 4;
    }

    @Override
    protected void majTextes() {
        if (surSoi.length != lines.size()) surSoi = new String[lines.size()];
        for (int i = 0; i < surSoi.length; i++) surSoi[i] = lines.get(i).command || lines.get(i).server ? "" : Chips.format(have(lines.get(i)));
        super.majTextes();
    }

    private int have(Line l) {
        if (l.command || l.server || minecraft == null || minecraft.player == null) return 0;
        return CashierBlockEntity.countStack(minecraft.player, l.icon);
    }

    /** Solde de jetons du serveur (envoye par le mod economie). */
    private static long serverBalance() {
        return PontEconomieClient.solde();
    }

    /** Unites du taux pour viser "target" jetons de casino (0 : tous les jetons de casino de l'inventaire). */
    private long units(Line l, long target, boolean sell) {
        if (target <= 0) return sell ? balance() / l.chips : 0;
        return Math.max(1, target / l.chips);
    }

    @Override
    protected void extraWidgets() {
        serverButtons.clear();
        for (int r = 0; r < shown && defile + r < lines.size(); r++) {
            Line l = lines.get(defile + r);
            int y = ly + TETE + COLONNES + r * ROW + 4;
            if (l.server) {
                serverWidgets(l, buyX, sellX, y);
                continue;
            }
            if (l.buy) {
                long[] counts = {1, 10, -1};
                for (int k = 0; k < 3; k++) {
                    final long n = counts[k];
                    Component label = n < 0 ? Component.translatable("screen.heralizcasino.cashier.all") : Component.literal("+" + n);
                    place(new UiButton(BW, 19, label, UiAtlas.DARK, b -> {
                        long c = n < 0 ? have(l) : Math.min(n, have(l));
                        if (c <= 0) return;
                        send(CashierBlockEntity.ACTION_BUY, l.index, c);
                        chipSound();
                    }).color(GREEN).when(() -> have(l) > 0).tip(() -> {
                        long c = n < 0 ? have(l) : Math.min(n, have(l));
                        return Component.translatable("screen.heralizcasino.cashier.buy_tip", c, l.name, Chips.format(c * l.chips));
                    }), buyX + k * (BW + TROU), y);
                }
            }
            if (l.sell) {
                long[] counts = l.command ? new long[]{1, 10, 100} : new long[]{1, 10, 64};
                for (int k = 0; k < 3; k++) {
                    final long n = counts[k];
                    place(new UiButton(BW, 19, Component.literal("×" + n), UiAtlas.DARK, b -> {
                        if (balance() < n * l.chips) return;
                        send(l.command ? CashierBlockEntity.ACTION_CASH_CMD : CashierBlockEntity.ACTION_SELL, l.index, n);
                        click();
                    }).when(() -> balance() >= n * l.chips).tip(() -> l.command
                            ? Component.translatable("screen.heralizcasino.cashier.cash_tip", Chips.format(n * l.chips), n * l.amount, l.name)
                            : Component.translatable("screen.heralizcasino.cashier.sell_tip", Chips.format(n * l.chips), n, l.name)), sellX + k * (BW + TROU), y);
                }
            }
        }
    }

    /** Boutons de la ligne des jetons du serveur : acheter 10 / 100 / 1 000 jetons de casino, en revendre 10 / 100 / tous. */
    private void serverWidgets(Line l, int buyX, int sellX, int y) {
        for (int k = 0; k < 3 && l.buy; k++) {
            final long target = SERVER_BUY[k];
            UiButton b = place(new UiButton(BW, 19, Component.literal("+" + Chips.format(units(l, target, false) * l.chips)), UiAtlas.DARK, x -> {
                long u = units(l, target, false);
                if (serverBalance() < u * l.amount) return;
                send(CashierBlockEntity.ACTION_BUY_SERVER, 0, u);
                chipSound();
            }).color(GREEN).when(() -> serverBalance() >= units(l, target, false) * l.amount).tip(() -> {
                long u = units(l, target, false);
                return Component.translatable("screen.heralizcasino.cashier.server_buy_tip", PontEconomieClient.format(u * l.amount), Chips.text(u * l.chips));
            }), buyX + k * (BW + TROU), y);
            serverButtons.add(b);
        }
        for (int k = 0; k < 3 && l.sell; k++) {
            final long target = SERVER_SELL[k];
            Component label = target <= 0 ? Component.translatable("screen.heralizcasino.cashier.all") : Component.literal("×" + Chips.format(units(l, target, true) * l.chips));
            UiButton b = place(new UiButton(BW, 19, label, UiAtlas.DARK, x -> {
                long u = units(l, target, true);
                if (u <= 0 || balance() < u * l.chips) return;
                send(CashierBlockEntity.ACTION_SELL_SERVER, 0, u);
                click();
            }).when(() -> {
                long u = units(l, target, true);
                return u > 0 && balance() >= u * l.chips;
            }).tip(() -> {
                long u = Math.max(1, units(l, target, true));
                return Component.translatable("screen.heralizcasino.cashier.server_sell_tip", Chips.text(u * l.chips),
                        PontEconomieClient.format(CasinoConfig.get().caisse.economie.reventeServeur(u)));
            }), sellX + k * (BW + TROU), y);
            serverButtons.add(b);
        }
    }

    @Override
    protected void fond(GuiGraphics g, int mx, int my) {
        // la scene passe derriere un voile : on lit une liste
        Pinceau.rect(g, 0, 0, width, height, Pinceau.a(0x07080B, 120));
        Pinceau.verre(g, lx, ly, lw, lh, Pinceau.VERRE_PLEIN);
        float px = Formes.pixel(), xp = debutBoutons() - 54, xh = debutBoutons() - 24;
        int y0 = ly + TETE + COLONNES, max = lines.size() - shown;
        Pinceau.rect(g, lx + 8, ly + TETE - 4, lx + lw - 8, ly + TETE - 4 + px, Pinceau.a(Pinceau.LIGNE, 255));
        for (int r = 0; r < shown && defile + r < lines.size(); r++) {
            int y = y0 + r * ROW, c = raretes.get(defile + r);
            boolean dessus = mx >= lx + 12 && mx < lx + lw - 12 && my >= y && my < y + ROW;
            if (r % 2 == 0 || dessus) Pinceau.rect(g, lx + 12, y, lx + lw - 12, y + ROW, Pinceau.a(0xFFFFFF, dessus ? 17 : 7));
            if (dessus) Pinceau.rect(g, lx + 12, y + 2, lx + 13.33f, y + ROW - 2, Pinceau.a(GOLD, 255));
            // case de l'objet, fond et trait a la couleur de sa rarete
            float cx = lx + 18, cy = y + 3, t = 21;
            CaseVerre.dessiner(Formes.tampon(g), g.pose().last().pose(), cx, cy, t, false);
            Pinceau.degradeV(g, cx + px, cy + 8, cx + t - px, cy + t - px, Pinceau.a(c, 0), Pinceau.a(c, 62));
            Pinceau.rect(g, cx + 1, cy + t - 2 * px, cx + t - 1, cy + t, Pinceau.a(c, 235));
        }
        if (max > 0) {
            float hh = shown * ROW, th = Math.max(12, hh * shown / lines.size()), ty = y0 + (hh - th) * defile / max;
            Pinceau.rect(g, lx + lw - 8, y0, lx + lw - 6.33f, y0 + hh, Pinceau.a(0xFFFFFF, 16));
            Pinceau.rect(g, lx + lw - 8, ty, lx + lw - 6.33f, ty + th, Pinceau.a(0xFFFFFF, 110));
        }
        // ---- textes : titre, colonnes, lignes
        float ty = ly + TETE + COLONNES / 2f - 1;
        String capsules = I18n.get("screen.heralizcasino.atm.sur_toi");
        Pinceau.texte(g, Police.TITRE.tenir(title.getString(), lw * 0.5f), lx + 16, ly + 16, Police.TITRE, Pinceau.a(0xFFFFFF, 255), Pinceau.GAUCHE);
        Pinceau.texte(g, I18n.get("screen.heralizcasino.cashier.sous_titre"), lx + 16, ly + 31, Police.SOUS, Pinceau.a(GREY, 255), Pinceau.GAUCHE);
        Pinceau.texte(g, I18n.get("screen.heralizcasino.cashier.objet"), lx + 46, ty, Police.LABEL, Pinceau.a(GREY, 255), Pinceau.GAUCHE);
        Pinceau.texte(g, I18n.get("screen.heralizcasino.cashier.prix"), xp, ty, Police.LABEL, Pinceau.a(GREY, 255), Pinceau.DROITE);
        Pinceau.texte(g, capsules, xh, ty, Police.LABEL, Pinceau.a(GREY, 255), Pinceau.CENTRE);
        if (anyBuy) Pinceau.texte(g, I18n.get("screen.heralizcasino.cashier.buy"), buyX, ty, Police.LABEL, Pinceau.a(GREEN, 255), Pinceau.GAUCHE);
        Pinceau.texte(g, I18n.get("screen.heralizcasino.cashier.sell"), sellX, ty, Police.LABEL, Pinceau.a(GOLD, 255), Pinceau.GAUCHE);
        if (lines.isEmpty()) {
            Pinceau.texte(g, I18n.get("screen.heralizcasino.cashier.empty"), lx + lw / 2f, y0 + ROW / 2f, Police.TEXTE, Pinceau.a(GREY, 255), Pinceau.CENTRE);
        }
        for (int r = 0; r < shown && defile + r < lines.size(); r++) {
            Line l = lines.get(defile + r);
            float cy = y0 + r * ROW + ROW / 2f;
            if (l.server) {
                ligneServeur(g, l, y0 + r * ROW, debutBoutons() - 10);
                continue;
            }
            String p = prix.get(defile + r), n = surSoi.length > defile + r && surSoi[defile + r] != null ? surSoi[defile + r] : "";
            float wp = Pinceau.texte(g, p, xp, cy, Police.MOYEN, Pinceau.a(GOLD, 255), Pinceau.DROITE);
            Police pn = Police.MOYEN;
            float place = xp - wp - 26 - (lx + 46);
            if (pn.largeur(noms.get(defile + r)) > place) pn = Police.GRAS;
            Pinceau.texte(g, pn.tenir(noms.get(defile + r), place), lx + 46, cy, pn, Pinceau.a(teintes.get(defile + r), 255), Pinceau.GAUCHE);
            boolean rien = n.isEmpty() || n.equals("0");
            Pinceau.texte(g, n, xh, cy, rien ? Police.TEXTE : Police.GRAS, Pinceau.a(rien ? Pinceau.PALE : 0xFFFFFF, 255), Pinceau.CENTRE);
        }
        g.flush();
        // ---- images : capsule des prix, objets
        for (int r = 0; r < shown && defile + r < lines.size(); r++) {
            Line l = lines.get(defile + r);
            if (l.server) continue;
            float cy = y0 + r * ROW + ROW / 2f, wp = Police.MOYEN.largeur(prix.get(defile + r));
            Trace.image(g, ChampMise.image(10), xp - wp - 12.5f, cy - 4.5f, 9, 9, 1);
            g.pose().pushPose();
            g.pose().translate(lx + 20.5f, y0 + r * ROW + 5.5f, 0);
            g.renderItem(l.icon, 0, 0);
            g.pose().popPose();
        }
        dessinerSolde(g, lx + lw - 70, ly + 9, 18, Police.MISE);
        g.flush();
    }

    /** Change avec les herals (ferme par le code) : jeton du serveur, solde du compte, taux. */
    private void ligneServeur(GuiGraphics g, Line l, int y, int xd) {
        int tx = lx + 46;
        g.pose().pushPose();
        g.pose().translate(lx + 21, y + 5, 0);
        g.pose().scale(1.75f, 1.75f, 1);
        g.drawString(font, PontEconomieClient.glyphe(), 0, 0, 0xFFFFFFFF, false);
        g.pose().popPose();
        String bal = Component.translatable("screen.heralizcasino.cashier.server_balance", PontEconomieClient.montant(serverBalance())).getString();
        double fee = CasinoConfig.get().caisse.economie.commissionRevente;
        Component rate = fee > 0
                ? Component.translatable("screen.heralizcasino.cashier.rate_server_fee", PontEconomieClient.format(l.amount), Chips.text(l.chips),
                        String.format(java.util.Locale.ROOT, "%.0f", fee * 100))
                : Component.translatable("screen.heralizcasino.cashier.rate_server", PontEconomieClient.format(l.amount), Chips.text(l.chips));
        Pinceau.texte(g, Police.GRAS.tenir(bal, xd - tx), tx, y + 9, Police.GRAS, Pinceau.a(CREAM, 255), Pinceau.GAUCHE);
        Pinceau.texte(g, Police.PETIT.tenir(rate.getString(), xd - tx), tx, y + 19, Police.PETIT, Pinceau.a(GOLD, 255), Pinceau.GAUCHE);
    }

    /** Pied du panneau : l'echange du bouton survole (« Echanger 45 000 capsules contre 10 x Cle Camos »), sinon ou trouver les capsules. */
    @Override
    protected Component status() {
        for (GuiEventListener o : children()) {
            if (o instanceof UiButton b && !b.round && b.tooltip != null && b.isHovered()) return b.tooltip.get();
        }
        return Component.translatable("screen.heralizcasino.cashier.footer");
    }

    /** Une bulle cacherait les colonnes et les lignes voisines : l'aide des quantites s'ecrit dans le pied. */
    @Override
    protected boolean bulleDe(UiButton b) {
        return b.round;
    }

    /** Le premier rang affiche fait partie de la composition : le changer refait les boutons des lignes. */
    @Override
    protected int layoutKey() {
        return defile;
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double delta) {
        if (!infoOuvert() && lines.size() > shown && mx >= lx && mx < lx + lw && my >= ly && my < ly + lh) {
            int d = Math.max(0, Math.min(lines.size() - shown, defile - (int) Math.signum(delta)));
            if (d != defile) {
                defile = d;
                recomposer();
            }
            return true;
        }
        return super.mouseScrolled(mx, my, delta);
    }

    @Override
    protected boolean overUi(int mx, int my) {
        return super.overUi(mx, my) || (mx >= lx && mx < lx + lw && my >= ly && my < ly + lh);
    }

    // =================================================================== tests automatiques
    /**
     * Tests automatiques : bouton de la ligne des jetons du serveur (achat : k = 0, 1, 2 pour +10, +100, +1 000 ;
     * revente : k = 3, 4, 5 pour 10, 100, tout), ou null.
     */
    @Nullable
    public UiButton testServerButton(int k) {
        return k >= 0 && k < serverButtons.size() ? serverButtons.get(k) : null;
    }
}
