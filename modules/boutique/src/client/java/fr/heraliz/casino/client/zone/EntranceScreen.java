package fr.heraliz.casino.client.zone;

import fr.heraliz.casino.client.screen.kit.HzButton;
import fr.heraliz.casino.client.screen.kit.SonsUi;
import fr.heraliz.casino.client.screen.kit.Ui;
import fr.heraliz.casino.economy.Chips;
import fr.heraliz.casino.entity.GuardEntity;
import fr.heraliz.casino.net.CasinoNet;
import fr.heraliz.casino.net.ZoneDialogPacket;
import fr.heraliz.casino.net.ZonePayPacket;
import fr.heraliz.casino.registry.ModRegistry;
import fr.heraliz.grades.client.boutique.Trace;
import fr.heraliz.grades.client.kit.Echelle;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.gui.screens.inventory.InventoryScreen;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.Style;
import net.minecraft.resources.ResourceLocation;
import org.lwjgl.glfw.GLFW;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/**
 * Le videur parle au joueur qu'il vient d'arrêter : sa réplique s'écrit lettre par lettre dans un panneau en bas de l'écran
 * (portrait, prix de l'entrée, monnaie rendue), avec deux boutons : partir, ou payer. La salle reste visible : le regard du
 * joueur est tourné vers le videur (voir {@link ZoneClient}). Videur de la zone VIP : sa réplique seule et un bouton pour
 * partir (la zone VIP ne s'achète pas).
 * <p>23/12 : verre, polices et boutons de la charte, comme les personnages des quêtes (avant : le panneau et les lettres
 * pixel des machines de jeu) ; la réplique est coupée en lignes d'avance, un mot ne saute plus à la ligne en s'écrivant.
 */
public class EntranceScreen extends Screen {
    private static final ResourceLocation CAPSULE = new ResourceLocation("heralizcasino", "textures/item/jeton_10.png");
    private static final int PORTRAIT = 54, LIGNE = 11;
    /** Lettres écrites par tick. */
    private static final float SPEED = 1.6f;

    private final ZoneDialogPacket data;
    private final String line;
    /** Réplique coupée à la largeur du panneau. */
    private final List<String> lines = new ArrayList<>();
    /** Videur du portrait : une entité à part (jamais ajoutée au monde), bras croisés. */
    @Nullable
    private GuardEntity portrait;
    private int age;
    private int px, py, pw, ph;

    public EntranceScreen(ZoneDialogPacket data) {
        super(Component.translatable("screen.heralizcasino.entry.title"));
        this.data = data;
        this.line = data.line().getString();
    }

    @Override
    protected void init() {
        Echelle.forcer(this);
        pw = Math.min(width - 16, 430);
        ph = data.vip() ? 82 : 106;
        px = (width - pw) / 2;
        py = height - ph - 14;
        if (portrait == null && minecraft != null && minecraft.level != null) {
            try {
                portrait = new GuardEntity(ModRegistry.GUARD.get(), minecraft.level);
            } catch (RuntimeException e) {
                portrait = null;
            }
        }
        lines.clear();
        font.getSplitter().splitLines(line, pw - PORTRAIT - 40, Style.EMPTY.withFont(Ui.FONT)).forEach(l -> lines.add(l.getString()));
        int right = px + pw - 12, by = py + ph - 12 - 18;
        if (!data.vip()) {
            Component label = Component.translatable("screen.heralizcasino.entry.pay", data.payWith());
            int w = Math.max(120, (int) Ui.spacedWidth(font, label.getString().toUpperCase(Locale.ROOT), Ui.BOLD, 1.2f) + 24);
            HzButton pay = addRenderableWidget(new HzButton(right - w, by, w, 18, label, Ui.OR, this::pay).look(HzButton.Look.PRIMARY));
            pay.active = data.canPay();
            right -= w + 6;
        }
        addRenderableWidget(new HzButton(right - 84, by, 84, 18, Component.translatable("screen.heralizcasino.entry.leave"), Ui.ACCENT_NEUTRE, this::onClose));
    }

    /** Le joueur paie : le serveur vérifie tout, le videur répond dans sa bulle. */
    public void pay() {
        if (data.vip() || !data.canPay()) return;
        CasinoNet.CHANNEL.sendToServer(new ZonePayPacket());
        SonsUi.clic(0.6F);
        onClose();
    }

    public boolean canPay() {
        return !data.vip() && data.canPay();
    }

    /** La réplique est entièrement écrite. */
    private boolean written() {
        return age * SPEED >= line.length();
    }

    @Override
    public void tick() {
        age++;
        if (portrait != null) portrait.tickCount++;
    }

    @Override
    public void renderBackground(GuiGraphics g) {
        // pas de fond : on voit le videur
    }

    @Override
    public void render(GuiGraphics g, int mx, int my, float partial) {
        Ui.glass(g, px, py, pw, ph, 225);
        g.fill(px + 1, py + 4, px + 3, py + ph - 4, Ui.argb(Ui.OR, 255));
        // ---- portrait : tête et buste (les pieds sont loin sous le cadre)
        int bx = px + 12, by = py + 12, bh = ph - 24;
        g.fillGradient(bx, by, bx + PORTRAIT, by + bh, 0xFF262A33, 0xFF12151B);
        if (portrait != null) {
            g.enableScissor(bx, by, bx + PORTRAIT, by + bh);
            InventoryScreen.renderEntityInInventoryFollowsMouse(g, bx + PORTRAIT / 2, by + 10 + Math.round(GuardRenderer.HEIGHT * 62), 62, 0, 0, portrait);
            g.disableScissor();
        }
        Ui.softOutline(g, bx + 1, by + 1, PORTRAIT - 2, bh - 2, Ui.argb(0xFFFFFF, 40));
        // ---- nom, puis réplique écrite lettre par lettre
        int tx = bx + PORTRAIT + 12;
        g.drawString(font, Ui.in(Component.translatable(data.vip() ? "screen.heralizcasino.entry.name_vip" : "screen.heralizcasino.entry.name"), Ui.BOLD),
                tx, py + 12, Ui.argb(Ui.OR, 255), false);
        int left = Math.round((age + partial) * SPEED);
        for (int i = 0; i < Math.min(data.vip() ? 3 : 2, lines.size()) && left > 0; i++) {
            String l = lines.get(i);
            g.drawString(font, Ui.lit(l.substring(0, Math.min(l.length(), left)), Ui.FONT), tx, py + 27 + i * LIGNE, Ui.argb(Ui.TEXT, 255), false);
            left -= l.length() + 1;
        }
        // ---- prix de l'entrée (le ticket ne vaut que pour une entrée : qui ressort repaie), monnaie rendue
        if (!data.vip()) {
            Trace.image(g, CAPSULE, tx, py + 51.5F, 10, 10, 1);
            Component ticket = Component.translatable("screen.heralizcasino.entry.ticket_once");
            g.drawString(font, Ui.in(Component.translatable("screen.heralizcasino.entry.price", Chips.format(data.price()), ticket), Ui.FONT), tx + 14, py + 53,
                    Ui.argb(Ui.OR, 255), false);
            if (data.canPay() && data.change() > 0) {
                g.drawString(font, Ui.in(Component.translatable("screen.heralizcasino.entry.change", data.payWith(), Chips.format(data.change())), Ui.SMALL), tx + 14, py + 65,
                        Ui.argb(Ui.MUTED, 255), false);
            }
        }
        super.render(g, mx, my, partial);
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        if (key == GLFW.GLFW_KEY_ENTER || key == GLFW.GLFW_KEY_KP_ENTER) {
            // première pression : la réplique s'écrit d'un coup ; ensuite : payer
            if (!written()) age = (int) Math.ceil(line.length() / SPEED) + 1;
            else if (data.vip()) onClose();
            else pay();
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }

    @Override
    public void removed() {
        Echelle.restaurer();
        super.removed();
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
