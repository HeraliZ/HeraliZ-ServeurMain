package fr.heraliz.casino.client.screen;

import fr.heraliz.casino.block.entity.MinesBlockEntity;
import fr.heraliz.casino.client.WinOverlay;
import fr.heraliz.casino.client.render.scene.UiAtlas;
import fr.heraliz.casino.client.screen.ui.UiButton;
import fr.heraliz.casino.client.screen.ui.UiIcons;
import fr.heraliz.casino.config.CasinoConfig;
import fr.heraliz.casino.economy.Chips;
import fr.heraliz.casino.game.mines.MinesRules;
import net.minecraft.client.resources.language.I18n;
import net.minecraft.network.chat.Component;

/**
 * Demineur : on clique directement sur les dalles de la table 3D. Chaque gemme augmente le gain ; on encaisse
 * quand on veut.
 */
public class MinesScreen extends MachineScreen<MinesBlockEntity> {
    private static final int[] PRESETS = {1, 3, 5, 10, 24};
    private static int mineCount = 3;

    public MinesScreen(MinesBlockEntity be) {
        super(be);
    }

    private boolean playing() {
        return be.phase == MinesBlockEntity.PLAYING && isMe(be.player);
    }

    private boolean canStart() {
        return be.free(now()) || (be.phase != MinesBlockEntity.PLAYING && isMe(be.player));
    }

    @Override
    protected int layoutKey() {
        return playing() ? 1 : 0;
    }

    @Override
    protected void dock(Dock d) {
        if (playing()) {
            d.add(new UiButton(210, 28, Component.empty(), UiAtlas.GOLD, b -> primary())
                    .label(() -> Component.translatable("screen.heralizcasino.mines.cashout", Chips.format(be.bet * be.mult100 / 100),
                            decimale(be.mult100 / 100.0, 2)))
                    .when(() -> playing() && be.revealedCount() > 0));
            return;
        }
        d.bet();
        d.groupe("heralizcasino.mines.titre");
        d.add(new UiButton(19, 19, Component.literal("−"), UiAtlas.DARK, b -> {
            mineCount = Math.max(1, mineCount - 1);
            click();
        }).icone(UiIcons.MINUS));
        d.colle();
        d.add(new UiButton(52, 19, Component.empty(), UiAtlas.DARK, b -> {
            int k = 0;
            while (k < PRESETS.length && PRESETS[k] <= mineCount) k++;
            mineCount = PRESETS[k % PRESETS.length];
            click();
        }).label(() -> Component.translatable("screen.heralizcasino.mines.count", mineCount)).color(0xFF9A86)
                .tip(() -> Component.translatable("screen.heralizcasino.mines.count_tip")));
        d.colle();
        d.add(new UiButton(19, 19, Component.literal("+"), UiAtlas.DARK, b -> {
            mineCount = Math.min(MinesRules.TILES - 1, mineCount + 1);
            click();
        }).icone(UiIcons.PLUS));
        d.ecart();
        d.button(Component.translatable("screen.heralizcasino.mines.start"), UiAtlas.GOLD, 104, this::primary).when(this::canStart);
    }

    /** Explosion deja annoncee (tick de fin), -1 a l'ouverture : une partie finie avant n'est pas rejouee. */
    private long boumVu = -1;

    @Override
    protected void init() {
        super.init();
        if (boumVu < 0) boumVu = be.phase == MinesBlockEntity.BOOM ? be.endTick : 0;
    }

    @Override
    public void tick() {
        super.tick();
        if (be.phase == MinesBlockEntity.BOOM && be.endTick != boumVu && isMe(be.player)) {
            boumVu = be.endTick;
            WinOverlay.montrer(WinOverlay.PERDU, be.bet, 0, be.type.ordinal());
        }
    }

    @Override
    protected void primary() {
        if (playing()) {
            if (be.revealedCount() > 0) send(MinesBlockEntity.ACTION_CASHOUT);
            return;
        }
        if (!canStart() || !checkBet(bet)) return;
        send(MinesBlockEntity.ACTION_START, bet, mineCount);
        chipSound();
    }

    @Override
    protected boolean hotspotEnabled(int id) {
        return playing() && (be.revealed & (1 << id)) == 0;
    }

    @Override
    protected void onHotspot(int id) {
        send(MinesBlockEntity.ACTION_REVEAL, id);
        click();
    }

    @Override
    protected int hotspotColor(int id) {
        return 0x3DF5A0;
    }

    private String next() {
        int revealed = be.revealedCount();
        int safe = MinesRules.TILES - be.mines;
        if (revealed >= safe) return "-";
        return mult(CasinoConfig.get().mines.multiplier(be.mines, revealed + 1));
    }

    @Override
    protected Component status() {
        if (playing()) return Component.translatable("screen.heralizcasino.mines.playing", next());
        if (be.phase == MinesBlockEntity.PLAYING) return Component.translatable("screen.heralizcasino.occupied_by", be.playerName);
        boolean mine = isMe(be.player);
        if (be.phase == MinesBlockEntity.BOOM && !be.free(now())) {
            return Component.translatable(mine ? "screen.heralizcasino.mines.boom" : "screen.heralizcasino.other_lost", be.playerName);
        }
        if (be.phase == MinesBlockEntity.CASHED && !be.free(now())) {
            return Component.translatable(mine ? "screen.heralizcasino.won" : "screen.heralizcasino.other_won", Chips.text(be.win), mult(be.mult100 / 100.0), be.playerName);
        }
        return Component.translatable("screen.heralizcasino.mines.idle");
    }

    @Override
    protected int statusColor() {
        if (playing()) return GREEN;
        if (be.phase == MinesBlockEntity.BOOM && !be.free(now())) return RED;
        if (be.phase == MinesBlockEntity.CASHED && !be.free(now())) return GOLD;
        return CREAM;
    }

    @Override
    protected PanneauRegles.Gains gains() {
        MinesRules r = CasinoConfig.get().mines;
        int m = playing() ? be.mines : mineCount, sures = MinesRules.TILES - m;
        PanneauRegles.Gains g = new PanneauRegles.Gains().tete(I18n.get("screen.heralizcasino.mines.count", m));
        for (int k : new int[]{1, 2, 3, 4, 5, 7, 10, 15, sures}) {
            if (k > sures || k == sures && g.dernier() == sures) continue;
            g.ligne(k == 1 ? I18n.get("screen.heralizcasino.regles.mines.gemme1") : I18n.get("screen.heralizcasino.regles.mines.gemme", k), mult(r.multiplier(m, k))).dernier(k);
        }
        return g;
    }
}
