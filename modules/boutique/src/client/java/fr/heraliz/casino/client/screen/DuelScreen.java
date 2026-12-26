package fr.heraliz.casino.client.screen;

import fr.heraliz.casino.block.entity.DuelBlockEntity;
import fr.heraliz.casino.client.render.scene.MachineDesign;
import fr.heraliz.casino.client.render.scene.UiAtlas;
import fr.heraliz.casino.client.screen.ui.Pinceau;
import fr.heraliz.casino.client.screen.ui.Police;
import fr.heraliz.casino.client.screen.ui.UiButton;
import fr.heraliz.casino.config.CasinoConfig;
import fr.heraliz.casino.economy.Chips;
import fr.heraliz.casino.game.duel.DuelRules;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;

import java.util.List;

/**
 * Ecran commun des duels entre joueurs : lancer un defi (mise), l'accepter, l'annuler ; le jeu lui-meme est dessine
 * par chaque duel. Le gagnant touche les deux mises moins la commission du casino.
 */
public abstract class DuelScreen<T extends DuelBlockEntity> extends MachineScreen<T> {
    protected DuelScreen(T be) {
        super(be);
    }

    protected abstract DuelRules rules();

    /** Boutons du jeu pour un joueur du duel. */
    protected abstract void gameDock(Dock d, int side);

    /** Etat du jeu en cours. */
    protected abstract Component gameStatus(int side);

    /** Dessin du jeu (au centre de l'ecran, sans fond). */
    protected abstract void renderGame(GuiGraphics g, int mx, int my, float partial);

    /** Ligne du pot sous les noms des joueurs. */
    protected boolean showPot() {
        return true;
    }

    protected int mySide() {
        return be.sideOf(me());
    }

    @Override
    protected void init() {
        super.init();
        if (mySide() != 0 && be.phase == DuelBlockEntity.PLAYING) send(DuelBlockEntity.ACTION_SYNC);
    }

    @Override
    protected int layoutKey() {
        return be.phase * 10 + mySide();
    }

    @Override
    protected void dock(Dock d) {
        int side = mySide();
        if (be.phase == DuelBlockEntity.PLAYING && side != 0) {
            gameDock(d, side);
            return;
        }
        if (be.phase == DuelBlockEntity.OPEN) {
            if (side == 1) {
                d.button(Component.translatable("screen.heralizcasino.duel.cancel"), UiAtlas.DARK, 110, () -> {
                    send(DuelBlockEntity.ACTION_CANCEL);
                    click();
                });
            } else {
                d.add(new UiButton(180, 28, Component.empty(), UiAtlas.GOLD, b -> primary())
                        .label(() -> Component.translatable("screen.heralizcasino.duel.accept", Chips.format(be.stake)))
                        .when(() -> balance() >= be.stake)
                        .tip(() -> Component.translatable("screen.heralizcasino.duel.accept_tip", be.nameA, Chips.format(rules().prize(be.stake)))));
            }
            return;
        }
        if (be.phase == DuelBlockEntity.PLAYING) return;
        d.bet();
        d.ecart();
        d.button(Component.translatable("screen.heralizcasino.duel.create"), UiAtlas.GOLD, 118, this::primary).when(() -> be.free(now()))
                .tip(() -> Component.translatable("screen.heralizcasino.duel.create_tip"));
    }

    @Override
    protected void primary() {
        if (be.phase == DuelBlockEntity.OPEN && mySide() != 1) {
            if (balance() < be.stake) {
                checkBet(be.stake);
                return;
            }
            send(DuelBlockEntity.ACTION_JOIN);
            chipSound();
            return;
        }
        if (be.free(now()) && checkBet(bet)) {
            send(DuelBlockEntity.ACTION_CREATE, bet);
            chipSound();
        }
    }

    @Override
    protected int cameraMode() {
        return be.phase == DuelBlockEntity.PLAYING ? MachineDesign.CAM_PLAY : MachineDesign.CAM_MENU;
    }

    @Override
    protected boolean watchDone() {
        return be.phase == DuelBlockEntity.IDLE || (be.phase == DuelBlockEntity.DONE && now() >= be.phaseStart + DuelBlockEntity.SHOW_TICKS);
    }

    /** Temps qui reste : attente d'un adversaire, sinon le coup a jouer (trois fois plus pour placer sa flotte). */
    protected int secondsLeft() {
        return secondes(be.deadline, be.phase == DuelBlockEntity.OPEN ? rules().waitSeconds : 3 * rules().turnSeconds);
    }

    @Override
    protected Component status() {
        int side = mySide();
        switch (be.phase) {
            case DuelBlockEntity.OPEN -> {
                if (side == 1) return Component.translatable("screen.heralizcasino.duel.waiting", secondsLeft());
                return Component.translatable("screen.heralizcasino.duel.challenge", be.nameA, Chips.format(be.stake));
            }
            case DuelBlockEntity.PLAYING -> {
                return gameStatus(side);
            }
            case DuelBlockEntity.DONE -> {
                if (be.winner == DuelBlockEntity.VOID) return Component.translatable("screen.heralizcasino.duel.void");
                int w = be.winner;
                if (w == side) return Component.translatable("screen.heralizcasino.duel.you_win", Chips.format(be.prize));
                if (side != 0) return Component.translatable("screen.heralizcasino.duel.you_lose", be.name(w));
                return Component.translatable("screen.heralizcasino.duel.winner", be.name(w), Chips.format(be.prize));
            }
            default -> {
                return Component.translatable("screen.heralizcasino.duel.idle");
            }
        }
    }

    @Override
    protected int statusColor() {
        if (be.phase == DuelBlockEntity.DONE) {
            int side = mySide();
            if (be.winner == side) return GOLD;
            return side != 0 && be.winner != DuelBlockEntity.VOID ? RED : CREAM;
        }
        if (be.phase == DuelBlockEntity.OPEN && mySide() != 1) return GOLD;
        return CREAM;
    }

    /** Marge du panneau du duel, dans le coin en haut a gauche (la scene 3D reste degagee). */
    protected static final int COIN = 9;

    @Override
    protected void dessus(GuiGraphics g, int mx, int my, float partial) {
        // explication ouverte : rien ne se superpose (noms, pot, score, flottes)
        if ((be.phase == DuelBlockEntity.PLAYING || be.phase == DuelBlockEntity.DONE) && !infoOuvert()) renderGame(g, mx, my, partial);
    }

    /** Panneau des deux joueurs (le mien en or) et de ce qui se joue ; rend son bas. {@code dessous} : place gardee sous les noms. */
    protected float joueurs(GuiGraphics g, float dessous) {
        String contre = "—", pot = showPot() ? Component.translatable("screen.heralizcasino.duel.pot", Chips.format(rules().prize(be.stake)),
                court(rules().commission * 100)).getString() : "";
        float wa = Police.GRAS.largeur(be.nameA), wc = Police.TEXTE.largeur(contre) + 10, wb = Police.GRAS.largeur(be.nameB);
        float w = Math.max(wa + wc + wb, Police.PETIT.largeur(pot)) + 18, h = 17 + (pot.isEmpty() ? 0 : 10) + dessous, x = COIN, y = COIN;
        w = Math.max(w, largeurJeu());
        Pinceau.verre(g, x, y, w, h, Pinceau.VERRE);
        float cy = y + 9;
        Pinceau.texte(g, be.nameA, x + 9, cy, Police.GRAS, Pinceau.a(mySide() == 1 ? GOLD : CREAM, 255), Pinceau.GAUCHE);
        Pinceau.texte(g, contre, x + 9 + wa + wc / 2f, cy, Police.TEXTE, Pinceau.a(Pinceau.PALE, 255), Pinceau.CENTRE);
        Pinceau.texte(g, be.nameB, x + 9 + wa + wc, cy, Police.GRAS, Pinceau.a(mySide() == 2 ? GOLD : CREAM, 255), Pinceau.GAUCHE);
        if (!pot.isEmpty()) Pinceau.texte(g, pot, x + 9, y + h - dessous - 6, Police.PETIT, Pinceau.a(GREY, 255), Pinceau.GAUCHE);
        return y + h;
    }

    /** Largeur minimale du panneau pour ce que le jeu y ecrit. */
    protected float largeurJeu() {
        return 0;
    }

    @Override
    protected long echeance() {
        return be.phase == DuelBlockEntity.OPEN || be.phase == DuelBlockEntity.PLAYING ? be.deadline : 0;
    }

    @Override
    protected List<Component> infoExtra() {
        DuelRules r = rules();
        return List.of(Component.translatable("screen.heralizcasino.duel.info_limits", Chips.format(r.minBet), Chips.format(r.maxBet)),
                Component.translatable("screen.heralizcasino.duel.info_pot", court(r.commission * 100)));
    }

    protected static DuelRules cfg(boolean rps) {
        return rps ? CasinoConfig.get().pierreFeuilleCiseaux : CasinoConfig.get().batailleNavale;
    }
}
