package com.caracrea.client.gui;

import com.caracrea.client.gui.kit.Echelle;
import com.caracrea.client.gui.kit.SonsUi;
import com.caracrea.client.gui.kit.Ui;
import com.caracrea.client.voice.TabIcons;
import com.caracrea.client.voice.VoiceVolumes;
import com.caracrea.voice.VoiceActivity;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.multiplayer.PlayerInfo;
import net.minecraft.network.chat.Component;
import net.minecraft.util.Mth;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.UUID;

import static com.caracrea.client.gui.CreatorUi.*;

/**
 * The volume of each player's voice for you (0 to 200 %), and a button to silence someone completely. Kept on your
 * computer, across sessions. C'est l'onglet « Joueurs » de la fenêtre du chat vocal, celui qu'ouvre la touche « menu
 * vocal » (« ) » en AZERTY) ; les groupes et les réglages sont dans les autres onglets ({@link VoiceUi}).
 */
public class VoiceVolumesScreen extends Screen {
    private static final int ROW = 26, STEP = ROW + VoiceUi.GAP;
    /** From the left of a row: name, slider; width of the value column. */
    private static final int NAME_X = 32, SLIDER_X = 188, VALUE_W = 40;

    private final Screen parent;
    private final List<PlayerInfo> players = new ArrayList<>();
    private VoiceUi.Frame frame;
    private float scroll, muteW;
    private UUID dragging;

    public VoiceVolumesScreen(Screen parent) {
        super(Component.translatable("caracrea.voice.volumes.title"));
        this.parent = parent;
    }

    @Override
    protected void init() {
        Echelle.forcer(this);
        players.clear();
        if (minecraft.getConnection() != null && minecraft.player != null) {
            for (PlayerInfo info : minecraft.getConnection().getOnlinePlayers()) {
                if (!info.getProfile().getId().equals(minecraft.player.getUUID())) {
                    players.add(info);
                }
            }
        }
        players.sort(Comparator.comparing(info -> info.getProfile().getName().toLowerCase(java.util.Locale.ROOT)));
        frame = new VoiceUi.Frame(this, font);
        muteW = Math.max(VoiceUi.buttonWidth(font, VoiceUi.tr("caracrea.voice.volumes.mute")),
                VoiceUi.buttonWidth(font, VoiceUi.tr("caracrea.voice.volumes.unmute")));
    }

    private int content() {
        return players.isEmpty() ? VoiceUi.EMPTY_H : players.size() * STEP - VoiceUi.GAP;
    }

    private float maxScroll() {
        return Math.max(0, content() - frame.room);
    }

    /** Width of the rows: the scrollbar takes its place on the right when there is one. */
    private int rowW() {
        return frame.inner - (maxScroll() > 0 ? 8 : 0);
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        frame.render(g, this, content(), VoiceUi.PLAYERS, mouseX, mouseY);
        if (players.isEmpty()) {
            VoiceUi.empty(g, font, "MEMBRES", VoiceUi.tr("caracrea.voice.volumes.empty"), frame.x + frame.w / 2F, frame.top);
            return;
        }
        scroll = Mth.clamp(scroll, 0, maxScroll());
        boolean inList = VoiceUi.inside(mouseX, mouseY, frame.x, frame.top, frame.w, frame.view);
        int mx = inList || dragging != null ? mouseX : -1000;
        int my = inList || dragging != null ? mouseY : -1000;
        g.enableScissor(frame.x, frame.top, frame.x + frame.w, frame.top + frame.view);
        int y = frame.top - Math.round(scroll);
        for (PlayerInfo info : players) {
            if (y + ROW > frame.top && y < frame.top + frame.view) {
                row(g, info, frame.left, y, rowW(), mx, my);
            }
            y += STEP;
        }
        g.disableScissor();
        frame.bar(g, frame.top, frame.view, content(), scroll);
    }

    private float muteX() {
        return frame.left + rowW() - 8 - muteW;
    }

    private float sliderEnd() {
        return muteX() - 10 - VALUE_W;
    }

    private void row(GuiGraphics g, PlayerInfo info, int x, int y, int w, int mouseX, int mouseY) {
        UUID uuid = info.getProfile().getId();
        boolean hover = VoiceUi.inside(mouseX, mouseY, x, y, w, ROW);
        float cy = y + ROW / 2F;
        VoiceUi.rowBackground(g, x, y, w, ROW, hover);
        VoiceUi.head(g, uuid, x + 7, y + 5, VoiceActivity.isTalking(uuid));
        String name = Ui.ellipsis(font, info.getProfile().getName(), Ui.FONT, SLIDER_X - NAME_X - 24);
        text(g, font, name, Ui.FONT, x + NAME_X, cy, a(LIGHT, 255), LEFT);
        int state = TabIcons.state(uuid);
        if (state >= 0) {
            g.blit(TabIcons.TEXTURE, x + NAME_X + 4 + font.width(Ui.lit(name, Ui.FONT)), y + 9, 8, 8, state * 16, 0, 16, 16, TabIcons.COUNT * 16, 16);
        }
        float volume = VoiceVolumes.get(uuid);
        boolean muted = volume == 0;
        float from = x + SLIDER_X, to = sliderEnd(), knob = from + (to - from) * volume / 2, middle = (from + to) / 2;
        boolean over = uuid.equals(dragging) || hover && mouseX >= from - 6 && mouseX < to + 6;
        slide(g, from, to, cy, from, knob, true, 1);
        rect(g, middle - 0.33F, cy - 3, middle + 0.33F, cy + 3, a(WHITE, 110));   // 100 %
        knob(g, knob, cy, true, over ? 1 : 0, 1);
        text(g, font, Math.round(volume * 100) + " %", BOLD_9, to + VALUE_W, cy, a(muted ? DANGER : WHITE, 255), RIGHT);
        VoiceUi.button(g, font, muteX(), y + 5, muteW, ROW - 10, VoiceUi.tr(muted ? "caracrea.voice.volumes.unmute" : "caracrea.voice.volumes.mute"),
                muted ? DANGER : WHITE, muted, VoiceUi.inside(mouseX, mouseY, muteX(), y + 5, muteW, ROW - 10));
    }

    private PlayerInfo at(double my) {
        int index = (int) Math.floor((my - frame.top + scroll) / STEP);
        return index >= 0 && index < players.size() ? players.get(index) : null;
    }

    private void setFrom(UUID uuid, double mx) {
        float from = frame.left + SLIDER_X;
        float value = (float) Mth.clamp((mx - from) / (sliderEnd() - from), 0, 1) * 2;
        float stepped = Math.round(value * 20) / 20F;
        VoiceVolumes.set(uuid, Math.abs(stepped - 1) < 0.051F ? 1 : stepped);
    }

    @Override
    public boolean mouseClicked(double mx, double my, int button) {
        if (super.mouseClicked(mx, my, button)) {
            return true;
        }
        if (button != GLFW.GLFW_MOUSE_BUTTON_LEFT) {
            return false;
        }
        if (frame.onCross(mx, my)) {
            SonsUi.clic(0.6F);
            onClose();
            return true;
        }
        int tab = frame.tabAt(mx, my);
        if (tab > VoiceUi.PLAYERS) {
            SonsUi.clic(0.6F);
            VoiceUi.open(parent, tab);
            return true;
        }
        if (VoiceUi.inside(mx, my, frame.x, frame.top, frame.w, frame.view)) {
            PlayerInfo info = at(my);
            if (info != null) {
                UUID uuid = info.getProfile().getId();
                if (mx >= muteX() - 2) {
                    VoiceVolumes.set(uuid, VoiceVolumes.get(uuid) == 0 ? 1 : 0);
                    SonsUi.clic(0.6F);
                } else if (mx >= frame.left + SLIDER_X - 6) {
                    dragging = uuid;
                    setFrom(uuid, mx);
                }
                return true;
            }
        }
        return false;
    }

    @Override
    public boolean mouseDragged(double mx, double my, int button, double dx, double dy) {
        if (dragging != null) {
            setFrom(dragging, mx);
            return true;
        }
        return super.mouseDragged(mx, my, button, dx, dy);
    }

    @Override
    public boolean mouseReleased(double mx, double my, int button) {
        dragging = null;
        return super.mouseReleased(mx, my, button);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double delta) {
        scroll = Mth.clamp(scroll - (float) delta * 20, 0, maxScroll());
        return true;
    }

    @Override
    public void onClose() {
        minecraft.setScreen(parent);
    }

    /** Also when another tab replaces this one, or when the server closes it: the volumes are always written. */
    @Override
    public void removed() {
        VoiceVolumes.save();
        Echelle.restaurer();
        super.removed();
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
