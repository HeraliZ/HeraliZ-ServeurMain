package fr.heraliz.casino.client.screen;

import fr.heraliz.casino.block.entity.CrashBlockEntity;
import fr.heraliz.casino.block.entity.RoundBlockEntity;
import fr.heraliz.casino.client.WinOverlay;
import fr.heraliz.casino.client.camera.CasinoCamera;
import fr.heraliz.casino.client.render.scene.UiAtlas;
import fr.heraliz.casino.client.screen.ui.Pinceau;
import fr.heraliz.casino.client.screen.ui.Police;
import fr.heraliz.casino.client.screen.ui.UiButton;
import fr.heraliz.casino.economy.Chips;
import fr.heraliz.casino.game.crash.CrashGame;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.network.chat.Component;

import java.util.List;
import java.util.UUID;

/**
 * La Fusee : avant le decollage, une mise (et un encaissement automatique optionnel) ; en vol, un seul gros bouton
 * ENCAISSER. En bas, les derniers points d'explosion.
 */
public class CrashScreen extends RoundMachineScreen<CrashBlockEntity> {
    private static final long[] AUTO = {0, 150, 200, 300, 500, 1000};
    private static int autoIndex = 0;

    public CrashScreen(CrashBlockEntity be) {
        super(be);
    }

    private long inPlay() {
        UUID me = me();
        return me == null ? 0 : be.inPlay(me);
    }

    private boolean canCash() {
        return be.phase == RoundBlockEntity.RUNNING && !be.crashed && inPlay() > 0;
    }

    @Override
    protected int layoutKey() {
        return canCash() ? 1 : 0;
    }

    /** Le bouton d'encaissement reste toujours sous la main, meme quand l'ecran de la fusee est en grand. */
    @Override
    protected boolean keepDock() {
        return true;
    }

    @Override
    protected void dock(Dock d) {
        if (canCash()) {
            // largeur fixe : le montant grandit pendant le vol, le bouton ne bouge pas sous la souris
            d.add(new UiButton(210, 28, Component.empty(), UiAtlas.GOLD, b -> primary()).label(this::cashLabel));
            return;
        }
        d.bet();
        d.groupe("screen.heralizcasino.crash.encaisser_a");
        d.add(new UiButton(66, 19, Component.empty(), UiAtlas.DARK, b -> {
            autoIndex = (autoIndex + 1) % AUTO.length;
            click();
        }).label(this::autoLabel).tip(() -> Component.translatable("screen.heralizcasino.crash.auto_tip")));
        d.ecart();
        d.button(Component.translatable("screen.heralizcasino.crash.bet"), UiAtlas.GOLD, 100, this::primary).when(() -> be.acceptingBets());
        cancelButton(d);
    }

    private Component autoLabel() {
        long a = AUTO[autoIndex];
        return a == 0 ? Component.translatable("screen.heralizcasino.crash.auto_off")
                : Component.translatable("screen.heralizcasino.crash.auto_at", decimale(a / 100.0, 1));
    }

    private double liveMultiplier() {
        if (be.crashed) return be.crashShown / 100.0;
        if (be.phase != RoundBlockEntity.RUNNING) return 1.0;
        return CrashGame.multiplier(be.growth, Math.max(0, depuis(be.phaseStart)));
    }

    private Component cashLabel() {
        double m = liveMultiplier();
        long gain = (long) Math.floor(inPlay() * Math.floor(m * 100) / 100.0);
        return Component.translatable("screen.heralizcasino.crash.cashout", Chips.format(gain), decimale(m, 2));
    }

    @Override
    protected void primary() {
        if (canCash()) {
            send(CrashBlockEntity.ACTION_CASHOUT);
            return;
        }
        placeBet((int) AUTO[autoIndex]);
    }

    @Override
    protected Component idleText() {
        return Component.translatable("screen.heralizcasino.crash.idle");
    }

    @Override
    protected Component runningText() {
        long cashed = me() == null ? 0 : be.cashedOut(me());
        if (be.crashed) return Component.translatable("screen.heralizcasino.crash.boom", decimale(be.crashShown / 100.0, 2));
        if (cashed > 0) return Component.translatable("screen.heralizcasino.crash.cashed", decimale(cashed / 100.0, 2));
        return Component.translatable("screen.heralizcasino.crash.flying", decimale(liveMultiplier(), 2));
    }

    @Override
    protected Component resultText() {
        return Component.translatable("screen.heralizcasino.crash.boom", decimale(be.crashShown / 100.0, 2));
    }

    /** Mise perdue deja annoncee pour cette explosion (tick du crash). */
    private long perteA = -1;

    @Override
    public void tick() {
        super.tick();
        // la perte s'annonce a l'explosion, sans attendre le message du serveur (trois secondes plus tard)
        if (be.crashed && be.phase == RoundBlockEntity.RUNNING && perteA != be.crashTick && inPlay() > 0) {
            perteA = be.crashTick;
            WinOverlay.montrer(WinOverlay.PERDU, inPlay(), 0, be.type.ordinal());
        }
    }

    @Override
    protected boolean resultat(String cle, Object[] args) {
        return cle.equals("message.heralizcasino.crash_lost") && perteA >= 0 && WinOverlay.actif() || super.resultat(cle, args);
    }

    @Override
    protected int statusColor() {
        if (be.phase == RoundBlockEntity.RUNNING && !be.crashed) return liveMultiplier() >= 2 ? GREEN : CREAM;
        if (be.crashed || be.phase == RoundBlockEntity.RESULT) return RED;
        return super.statusColor();
    }

    /** Derniers points d'explosion, au-dessus de la bande d'etat ; textes refaits quand un tour s'ajoute, pas a chaque image. */
    private long[] historique = new long[0];
    private String[] points = new String[0];

    @Override
    protected void dessus(GuiGraphics g, int mx, int my, float partial) {
        // en vol ou en grand, l'ecran de la fusee est tout pres : il montre deja les siens au meme endroit
        if (infoOuvert() || CasinoCamera.immersive() > 0.5f || be.phase == RoundBlockEntity.RUNNING && !be.crashed) return;
        if (historique != be.history) {
            historique = be.history;
            points = new String[Math.min(10, historique.length)];
            for (int k = 0; k < points.length; k++) points[k] = "×" + decimale(historique[k] / 100.0, 2);
        }
        if (points.length == 0) return;
        float total = -3, h = 12, y = etatY() - ECART - h;
        for (String s : points) total += Police.PETIT_GRAS.largeur(s) + 13;
        float x = Math.round((width - total) / 2f);
        for (int k = 0; k < points.length; k++) {
            float w = Police.PETIT_GRAS.largeur(points[k]) + 10;
            int c = historique[k] >= 200 ? GREEN : RED;
            Pinceau.rect(g, x, y, x + w, y + h, Pinceau.a(0x0D0F14, k == 0 ? 232 : 200));
            Pinceau.rect(g, x, y + h - 1, x + w, y + h, Pinceau.a(c, k == 0 ? 255 : 150));
            x += w + 3;
        }
        x = Math.round((width - total) / 2f);
        for (int k = 0; k < points.length; k++) {
            float w = Police.PETIT_GRAS.largeur(points[k]) + 10;
            Pinceau.texte(g, points[k], x + w / 2f, y + h / 2f - 0.3f, Police.PETIT_GRAS, Pinceau.a(historique[k] >= 200 ? GREEN : RED, k == 0 ? 255 : 210), Pinceau.CENTRE);
            x += w + 3;
        }
    }

    @Override
    protected List<Component> infoExtra() {
        return List.of(Component.translatable("screen.heralizcasino.crash.info_auto"));
    }
}
