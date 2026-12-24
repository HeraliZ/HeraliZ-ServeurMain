package fr.heraliz.casino.client.screen;

import fr.heraliz.casino.block.entity.RpsBlockEntity;
import fr.heraliz.casino.client.render.scene.UiAtlas;
import fr.heraliz.casino.client.screen.ui.Pinceau;
import fr.heraliz.casino.client.screen.ui.Police;
import fr.heraliz.casino.client.screen.ui.UiButton;
import fr.heraliz.casino.game.duel.DuelRules;
import fr.heraliz.casino.game.duel.Rps;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;

/**
 * Pierre-feuille-ciseaux : trois boutons, les coups sont reveles en meme temps (grandes icones au centre).
 */
public class RpsScreen extends DuelScreen<RpsBlockEntity> {
    private static final ItemStack[] ICONS = {new ItemStack(Items.COBBLESTONE), new ItemStack(Items.PAPER), new ItemStack(Items.SHEARS)};

    public RpsScreen(RpsBlockEntity be) {
        super(be);
    }

    @Override
    protected DuelRules rules() {
        return cfg(true);
    }

    private boolean iChose(int side) {
        return side == 1 ? be.chosenA : be.chosenB;
    }

    @Override
    protected int layoutKey() {
        return super.layoutKey() + be.step * 1000 + (be.clientChoice + 1) * 10000 + be.round * 100000;
    }

    @Override
    protected void gameDock(Dock d, int side) {
        for (int c = Rps.ROCK; c <= Rps.SCISSORS; c++) {
            final int choice = c;
            UiButton b = d.add(new UiButton(92, 28, Component.translatable("screen.heralizcasino.rps." + Rps.KEYS[c]), UiAtlas.DARK, x -> {
                send(RpsBlockEntity.ACTION_CHOOSE, choice);
                be.clientChoice = choice;
                click();
            }).icon(ICONS[c]).when(() -> be.step == RpsBlockEntity.CHOOSE && !iChose(side) && be.clientChoice == Rps.NONE));
            b.selected = be.clientChoice == c;
        }
    }

    @Override
    protected Component gameStatus(int side) {
        if (be.step == RpsBlockEntity.REVEAL) {
            if (be.roundWinner == 0) return Component.translatable("screen.heralizcasino.rps.draw");
            return Component.translatable("screen.heralizcasino.rps.round_for", be.name(be.roundWinner));
        }
        if (side != 0 && !iChose(side) && be.clientChoice == Rps.NONE) {
            return Component.translatable("screen.heralizcasino.rps.choose", be.round, secondsLeft());
        }
        int other = side == 1 ? 2 : 1;
        if (side != 0) return Component.translatable("screen.heralizcasino.rps.wait", be.name(other), secondsLeft());
        return Component.translatable("screen.heralizcasino.rps.spectate", be.round, secondsLeft());
    }

    @Override
    protected int statusColor() {
        if (be.phase == RpsBlockEntity.PLAYING && be.step == RpsBlockEntity.CHOOSE && mySide() != 0 && be.clientChoice == Rps.NONE) {
            return secondsLeft() <= 5 ? RED : GREEN;
        }
        return super.statusColor();
    }

    /** Le duel se joue dans la scene 3D (mains dans le dos, objets lances sur la table) : ici seulement le score. */
    @Override
    protected void renderGame(GuiGraphics g, int mx, int my, float partial) {
        int side = mySide();
        boolean coup = side != 0 && be.step == RpsBlockEntity.CHOOSE && be.clientChoice >= Rps.ROCK;
        float bas = joueurs(g, coup ? 40 : 24), y = bas - (coup ? 40 : 24) + 9;
        float since = be.step == RpsBlockEntity.REVEAL ? partialNow() - be.revealTick : 0;
        String score = be.shownScore(1, since) + " – " + be.shownScore(2, since);
        float w = Pinceau.texte(g, score, COIN + 9, y, Police.TITRE, Pinceau.a(GOLD, 255), Pinceau.GAUCHE);
        Pinceau.texte(g, Component.translatable("screen.heralizcasino.rps.first_to", rules().winsNeeded).getString(), COIN + 17 + w, y + 1.5f, Police.PETIT,
                Pinceau.a(GREY, 255), Pinceau.GAUCHE);
        if (coup) {
            // mon coup, que moi seul connais avant la revelation
            Component c = Component.translatable("screen.heralizcasino.rps.your_choice_is", Component.translatable("screen.heralizcasino.rps." + Rps.KEYS[be.clientChoice]));
            Pinceau.texte(g, c.getString(), COIN + 25, y + 17, Police.GRAS, Pinceau.a(CREAM, 255), Pinceau.GAUCHE);
            g.flush();
            g.pose().pushPose();
            g.pose().translate(COIN + 8, y + 10.5f, 0);
            g.pose().scale(0.8125f, 0.8125f, 1);
            g.renderItem(ICONS[be.clientChoice], 0, 0);
            g.pose().popPose();
        }
    }

    @Override
    protected float largeurJeu() {
        return 130;
    }
}
