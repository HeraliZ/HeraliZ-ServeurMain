package com.caracrea.client.gui;

import com.caracrea.CaraCreaConfig;
import com.caracrea.client.gui.kit.Echelle;
import com.caracrea.client.gui.kit.HzButton;
import com.caracrea.client.gui.kit.SonsUi;
import com.caracrea.client.gui.kit.Ui;
import com.caracrea.client.voice.VoiceClient;
import com.caracrea.voice.net.VoiceProtocol;
import net.minecraft.Util;
import net.minecraft.client.KeyMapping;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.FormattedText;
import net.minecraft.network.chat.Style;
import net.minecraft.util.Mth;
import net.minecraftforge.common.ForgeConfigSpec;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;
import java.util.function.BooleanSupplier;
import java.util.function.Consumer;
import java.util.function.IntConsumer;
import java.util.function.IntSupplier;
import java.util.function.Supplier;

import static com.caracrea.client.gui.CreatorUi.*;

/**
 * Settings of the built-in voice chat ({@code /voix}, or the voice menu, key ")" on AZERTY): the last four tabs of the voice
 * chat window ({@link VoiceUi}) — <i>General</i> (on / off, push-to-talk or voice activation
 * with an automatic or set threshold on a live meter, mute, couper tout le monde, mode de voix chuchoter / parler /
 * crier, icons), <i>Microphone</i> (device, amplification, automatic volume, noise suppression strength,
 * and the microphone test: hear yourself with a large level meter showing the background level and the threshold),
 * <i>Sound</i> (output, volume, 3D, walls, jitter buffer, sound test) and <i>Network</i> (UDP or game connection, ping,
 * losses, buffer, bit rates). Changes apply at once.
 * <p>23/12 : une ligne = un nom et sa commande ; l'explication s'affiche quand la souris s'arrête sur la ligne (avant, une
 * phrase sous chaque nom, tout le temps), et la touche d'un réglage est dessinée à côté de son nom.
 */
public class VoiceSettingsScreen extends Screen {
    private static final int TABS = 4;
    /** The mouse stays this long on a row before its explanation shows, in milliseconds; width of the explanation. */
    private static final int HINT_MS = 450, HINT_W = 210;
    private static final int[] BUFFERS = {0, 40, 60, 80, 120, 200};

    private final Screen parent;
    private final List<List<Row>> tabs = new ArrayList<>();
    private final List<String> microphones = new ArrayList<>();
    private final List<String> speakers = new ArrayList<>();
    private int tab;
    private VoiceUi.Frame frame;
    private float px, scroll;
    private Row dragging, hovered;
    private long hoveredAt;
    private float shownLevel;
    private float peak;
    private long peakTime;
    /** Simple Voice Chat carries the voices, or the server runs none: only a card saying where to go. */
    private boolean managed;

    public VoiceSettingsScreen(Screen parent) {
        super(Component.translatable("caracrea.voice.title"));
        this.parent = parent;
    }

    @Override
    protected void init() {
        Echelle.forcer(this);
        microphones.clear();
        microphones.add("");
        microphones.addAll(VoiceClient.microphones());
        speakers.clear();
        speakers.add("");
        speakers.addAll(VoiceClient.speakers());
        frame = new VoiceUi.Frame(this, font);
        px = VoiceUi.pixel();
        managed = managed();
        if (managed) {
            initManaged();
            return;
        }

        CaraCreaConfig.Client c = CaraCreaConfig.CLIENT;
        tabs.clear();
        List<Row> general = new ArrayList<>();
        general.add(new Toggle("enabled", c.voiceChat::get, v -> set(c.voiceChat, v)));
        general.add(new Segments("mode", () -> new String[]{text("caracrea.voice.mode.ptt", VoiceClient.PUSH_TO_TALK.getTranslatedKeyMessage()),
                text("caracrea.voice.mode.activation")}, () -> c.pushToTalk.get() ? 0 : 1, i -> set(c.pushToTalk, i == 0)));
        general.add(new Toggle("auto_activation", c.automaticActivation::get, v -> set(c.automaticActivation, v)) {
            @Override
            boolean shown() {
                return !c.pushToTalk.get();
            }
        });
        general.add(new Threshold());
        general.add(new Toggle("mute", c.muted::get, v -> set(c.muted, v)) {
            @Override
            KeyMapping key() {
                return VoiceClient.MUTE;
            }

            @Override
            String hint() {
                return text("caracrea.voice.mute.hint", VoiceClient.MUTE.getTranslatedKeyMessage());
            }
        });
        // Couper tout le monde : on n'entend plus aucune voix, les autres nous entendent toujours.
        general.add(new Toggle("mute_all", c.deafened::get, v -> set(c.deafened, v)) {
            @Override
            KeyMapping key() {
                return VoiceClient.MUTE_ALL;
            }

            @Override
            String hint() {
                return text("caracrea.voice.mute_all.hint", keyName(VoiceClient.MUTE_ALL));
            }
        });
        // Mode de voix (même ordre que VoiceProtocol.MODE_* : chuchoter, parler, crier).
        general.add(new Segments("voice_mode", () -> new String[]{text(VoiceClient.modeKey(VoiceProtocol.MODE_WHISPER)),
                text(VoiceClient.modeKey(VoiceProtocol.MODE_TALK)), text(VoiceClient.modeKey(VoiceProtocol.MODE_SHOUT))},
                VoiceClient::voiceMode, VoiceClient::setVoiceMode) {
            @Override
            KeyMapping key() {
                return VoiceClient.MODE;
            }

            @Override
            String hint() {
                return text("caracrea.voice.voice_mode.hint", keyName(VoiceClient.MODE));
            }
        });
        general.add(new Toggle("icons", c.icons::get, v -> set(c.icons, v)));
        tabs.add(general);

        List<Row> micro = new ArrayList<>();
        micro.add(new Choice("microphone", microphones, c.microphone));
        micro.add(new Info("capture", () -> VoiceClient.microphoneUnavailable() ? text("caracrea.voice.capture.none")
                : VoiceClient.microphoneKind().isEmpty() ? "—" : VoiceClient.microphoneKind(),
                () -> VoiceClient.microphoneUnavailable() ? Ui.DANGER : Ui.TEXT));
        micro.add(new Slider("gain", c.micGain, 4.0));
        micro.add(new Toggle("agc", c.automaticGain::get, v -> set(c.automaticGain, v)));
        micro.add(new Segments("denoise", () -> new String[]{text("caracrea.voice.denoise.off"), text("caracrea.voice.denoise.light"),
                text("caracrea.voice.denoise.normal"), text("caracrea.voice.denoise.strong")},
                () -> c.denoise.get() ? c.denoiseStrength.get() : 0, i -> {
            set(c.denoise, i > 0);
            if (i > 0) {
                set(c.denoiseStrength, i);
            }
        }));
        micro.add(new Toggle("test", VoiceClient::testing, VoiceClient::setTesting));
        micro.add(new MicTest());
        tabs.add(micro);

        List<Row> sound = new ArrayList<>();
        sound.add(new Choice("speaker", speakers, c.speaker));
        sound.add(new Slider("volume", c.voiceVolume, 2.0));
        sound.add(new Info("output", () -> text(switch (VoiceClient.outputKind()) {
            case "3D (HRTF)" -> "caracrea.voice.output.hrtf";
            case "3D" -> "caracrea.voice.output.3d";
            case "stereo" -> "caracrea.voice.output.stereo";
            case "none" -> "caracrea.voice.output.none";
            default -> "caracrea.voice.output.off";
        }), () -> Ui.TEXT));
        sound.add(new Toggle("occlusion", c.occlusion::get, v -> set(c.occlusion, v)));
        String[] buffers = new String[BUFFERS.length];
        for (int i = 0; i < buffers.length; i++) {
            buffers[i] = BUFFERS[i] == 0 ? text("caracrea.voice.buffer.auto") : text("caracrea.voice.unite.ms", BUFFERS[i]);
        }
        sound.add(new Segments("buffer", () -> buffers, () -> indexOf(BUFFERS, c.jitterBufferMs.get()), i -> set(c.jitterBufferMs, BUFFERS[i])));
        sound.add(new Action("test_sound", "caracrea.voice.test_sound.play", VoiceClient::testSound, VoiceClient::active));
        tabs.add(sound);

        List<Row> network = new ArrayList<>();
        network.add(new Segments("transport", () -> new String[]{text("caracrea.voice.transport.auto"), text("caracrea.voice.transport.tcp")},
                () -> c.transport.get() == CaraCreaConfig.Transport.TCP ? 1 : 0,
                i -> set(c.transport, i == 1 ? CaraCreaConfig.Transport.TCP : CaraCreaConfig.Transport.AUTO)));
        network.add(new Info("state", () -> text(switch (VoiceClient.transportState()) {
            case "UDP" -> "caracrea.voice.state.udp";
            case "CONNECTING" -> "caracrea.voice.state.connecting";
            case "TCP" -> "caracrea.voice.state.tcp";
            default -> "caracrea.voice.state.off";
        }), () -> switch (VoiceClient.transportState()) {
            case "UDP" -> Ui.OK;
            case "CONNECTING", "TCP" -> Ui.AMBRE;
            default -> Ui.MUTED;
        }));
        // unites et virgule dans la langue du joueur (cles caracrea.voice.unite.*)
        network.add(new Info("ping", () -> VoiceClient.rttMs() < 0 ? "—" : text("caracrea.voice.unite.ms", VoiceClient.rttMs()), () -> Ui.TEXT));
        network.add(new Info("loss", () -> text("caracrea.voice.unite.pourcent", decimal(VoiceClient.lossPermille() / 10.0, 1)),
                () -> VoiceClient.lossPermille() > 50 ? Ui.AMBRE : Ui.TEXT));
        network.add(new Info("buffer_now", () -> text("caracrea.voice.unite.ms", VoiceClient.bufferMs()) + (c.jitterBufferMs.get() == 0
                ? " (" + text("caracrea.voice.buffer.auto").toLowerCase(Locale.ROOT) + ")" : ""), () -> Ui.TEXT));
        network.add(new Info("rates", () -> text("caracrea.voice.unite.debits", decimal(VoiceClient.kbpsUp(), 0),
                decimal(VoiceClient.kbpsDown(), 0)), () -> Ui.TEXT));
        tabs.add(network);

        scroll = 0;
    }

    /** Whether this screen only points to where the voices are handled (no microphone test, no device here). */
    private static boolean managed() {
        return VoiceClient.svcActive() || !VoiceClient.serverSupported();
    }

    private void initManaged() {
        if (VoiceClient.otherVoiceChat()) {
            addRenderableWidget(new HzButton(width / 2 - 110, frame.top + 52, 220, 20, Component.translatable("caracrea.voice.managed.open_svc"), SELECT,
                    this::openSvc).look(HzButton.Look.PRIMARY));
        }
    }

    /** Opens Simple Voice Chat's own settings (its public screen), or its main menu. */
    private void openSvc() {
        for (String name : new String[]{"de.maxhenkel.voicechat.gui.VoiceChatSettingsScreen", "de.maxhenkel.voicechat.gui.VoiceChatScreen"}) {
            try {
                Class<?> type = Class.forName(name);
                Screen screen;
                try {
                    screen = (Screen) type.getConstructor(Screen.class).newInstance(parent);
                } catch (NoSuchMethodException e) {
                    screen = (Screen) type.getConstructor().newInstance();
                }
                minecraft.setScreen(screen);
                return;
            } catch (ReflectiveOperationException | LinkageError | ClassCastException ignored) {
                // Try the next one.
            }
        }
    }

    private void renderManaged(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        boolean svc = VoiceClient.svcActive() || VoiceClient.otherVoiceChat();
        frame.render(g, this, VoiceClient.otherVoiceChat() ? 78 : 48, -1, mouseX, mouseY);
        float cx = width / 2F;
        CreatorUi.text(g, font, text(svc ? "caracrea.voice.managed.svc" : "caracrea.voice.managed.off"), NAME, cx, frame.top + 8, a(WHITE, 255), CENTRE);
        int y = frame.top + 20;
        for (var line : font.split(Ui.lit(text(svc ? "caracrea.voice.managed.svc.hint" : "caracrea.voice.managed.off.hint"), TEXT_9), frame.inner)) {
            g.drawString(font, line, Math.round(cx - font.width(line) / 2F), y, a(OPTION, 255), false);
            y += 11;
        }
        super.render(g, mouseX, mouseY, partialTick);
    }

    private static int indexOf(int[] values, int value) {
        for (int i = 0; i < values.length; i++) {
            if (values[i] == value) {
                return i;
            }
        }
        return 0;
    }

    private static String text(String key, Object... args) {
        return Component.translatable(key, args).getString();
    }

    /** Nombre a virgule dans la langue du joueur : « 2,5 » (francais, russe), « 2.5 » (anglais). */
    private static String decimal(double v, int chiffres) {
        return String.format(Locale.ROOT, "%." + chiffres + "f", v).replace(".", text("caracrea.voice.unite.virgule"));
    }

    /** Nom de la touche, ou « à assigner (Contrôles) » quand elle n'en a pas. */
    private static String keyName(KeyMapping key) {
        return key.isUnbound() ? text("caracrea.voice.key.unbound") : key.getTranslatedKeyMessage().getString();
    }

    private List<Row> visible() {
        List<Row> list = new ArrayList<>();
        for (Row row : tabs.get(tab)) {
            if (row.shown()) {
                list.add(row);
            }
        }
        return list;
    }

    private int contentHeight() {
        int h = -VoiceUi.GAP;
        for (Row row : visible()) {
            h += row.height() + VoiceUi.GAP;
        }
        return h;
    }

    private int maxScroll() {
        return Math.max(0, contentHeight() - frame.room);
    }

    /** Width of the rows: the scrollbar takes its place on the right when there is one. */
    private int rowW() {
        return frame.inner - (maxScroll() > 0 ? 8 : 0);
    }

    // ---------------------------------------------------------------- render

    @Override
    public void tick() {
        float level = VoiceClient.micLevel();
        shownLevel = level > shownLevel ? level : shownLevel + (level - shownLevel) * 0.35F;
        float db = VoiceUi.scale(VoiceClient.micLevelDb());
        long now = System.currentTimeMillis();
        if (db >= peak || now - peakTime > 1200) {
            peak = db;
            peakTime = now;
        }
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        if (managed != managed()) {
            rebuildWidgets();
        }
        if (managed) {
            renderManaged(g, mouseX, mouseY, partialTick);
            return;
        }
        frame.render(g, this, contentHeight(), VoiceUi.GENERAL + tab, mouseX, mouseY);
        scroll = Mth.clamp(scroll, 0, maxScroll());
        boolean inList = VoiceUi.inside(mouseX, mouseY, frame.x, frame.top, frame.w, frame.view);
        int mx = inList || dragging != null ? mouseX : -1000;
        int my = inList || dragging != null ? mouseY : -1000;
        g.enableScissor(frame.x, frame.top, frame.x + frame.w, frame.top + frame.view);
        int y = frame.top - Math.round(scroll);
        int w = rowW();
        Row under = null;
        for (Row row : visible()) {
            if (y + row.height() > frame.top && y < frame.top + frame.view) {
                row.render(g, frame.left, y, w, mx, my);
                if (VoiceUi.inside(mx, my, frame.left, y, w * 0.38F, row.height())) {
                    under = row;   // on its name: the explanation never covers the control being used
                }
            }
            y += row.height() + VoiceUi.GAP;
        }
        g.disableScissor();
        frame.bar(g, frame.top, frame.view, contentHeight(), scroll);
        super.render(g, mouseX, mouseY, partialTick);
        // The explanation of a row, once the mouse has stopped on its name.
        if (under != hovered || dragging != null) {
            hovered = under;
            hoveredAt = Util.getMillis();
        } else if (under != null && Util.getMillis() - hoveredAt > HINT_MS) {
            String hint = under.hint();
            if (!hint.isEmpty()) {
                List<Component> lines = new ArrayList<>();
                for (FormattedText line : font.getSplitter().splitLines(Ui.lit(hint, Ui.SMALL), HINT_W, Style.EMPTY)) {
                    lines.add(Ui.lit(line.getString().trim(), Ui.SMALL));
                }
                Ui.tooltip(g, font, lines, mouseX, mouseY, SELECT);
            }
        }
    }

    // ---------------------------------------------------------------- rows

    private abstract class Row {
        final String key;

        Row(String key) {
            this.key = key;
        }

        boolean shown() {
            return true;
        }

        int height() {
            return VoiceUi.ROW;
        }

        Component name() {
            return Component.translatable("caracrea.voice." + key);
        }

        String hint() {
            String k = "caracrea.voice." + key + ".hint";
            String t = Component.translatable(k).getString();
            return t.equals(k) ? "" : t;
        }

        /** Key of this setting, shown next to its name when it has one. */
        KeyMapping key() {
            return null;
        }

        void render(GuiGraphics g, int x, int y, int w, int mouseX, int mouseY) {
            boolean hover = VoiceUi.inside(mouseX, mouseY, x, y, w, height());
            VoiceUi.rowBackground(g, x, y, w, height(), hover);
            float cy = y + VoiceUi.ROW / 2F;
            String s = Ui.ellipsis(font, name().getString(), Ui.FONT, labelWidth(w));
            CreatorUi.text(g, font, s, Ui.FONT, x + 9, cy, a(hover ? WHITE : LIGHT, 255), LEFT);
            KeyMapping key = key();
            if (key != null && !key.isUnbound()) {
                VoiceUi.key(g, font, key.getTranslatedKeyMessage().getString(), x + 9 + CreatorUi.width(font, s, Ui.FONT) + 7, cy);
            }
        }

        int labelWidth(int w) {
            return w / 2 - 12;
        }

        boolean click(double mx, double my, int x, int y, int w) {
            return false;
        }

        void drag(double mx, int x, int w) {
        }

        int controlX(int x, int w) {
            return x + w / 2 + 8;
        }

        int controlW(int x, int w) {
            return x + w - 8 - controlX(x, w);
        }
    }

    private class Toggle extends Row {
        final BooleanSupplier value;
        final Consumer<Boolean> change;
        /** Where the knob is, from 0 (off) to 1 (on), and the last picture: it slides, in real time. */
        private float place;
        private long seen;

        Toggle(String key, BooleanSupplier value, Consumer<Boolean> change) {
            super(key);
            this.value = value;
            this.change = change;
        }

        @Override
        int labelWidth(int w) {
            return w - 110;
        }

        @Override
        void render(GuiGraphics g, int x, int y, int w, int mouseX, int mouseY) {
            super.render(g, x, y, w, mouseX, mouseY);
            long now = Util.getMillis();
            float target = value.getAsBoolean() ? 1 : 0;
            place = seen == 0 ? target : place + (target - place) * (1 - (float) Math.exp(-24 * (now - seen) / 1000F));
            seen = now;
            toggle(g, x + w - 8, y + height() / 2F, place, VoiceUi.inside(mouseX, mouseY, x, y, w, height()));
        }

        @Override
        boolean click(double mx, double my, int x, int y, int w) {
            change.accept(!value.getAsBoolean());
            SonsUi.clic(0.6F);
            return true;
        }
    }

    private class Segments extends Row {
        final Supplier<String[]> labels;
        final IntSupplier selected;
        final IntConsumer change;

        Segments(String key, Supplier<String[]> labels, IntSupplier selected, IntConsumer change) {
            super(key);
            this.labels = labels;
            this.selected = selected;
            this.change = change;
        }

        @Override
        int controlX(int x, int w) {
            return x + w * 2 / 5;
        }

        @Override
        int labelWidth(int w) {
            return w * 2 / 5 - 12;
        }

        @Override
        void render(GuiGraphics g, int x, int y, int w, int mouseX, int mouseY) {
            super.render(g, x, y, w, mouseX, mouseY);
            String[] names = labels.get();
            float cx = controlX(x, w), cw = (controlW(x, w) + 3F) / names.length - 3;
            boolean small = false;
            for (String name : names) {
                small |= CreatorUi.width(font, name, BOLD_9) > cw - 6;
            }
            for (int i = 0; i < names.length; i++) {
                float ox = cx + i * (cw + 3);
                boolean on = i == selected.getAsInt(), over = !on && VoiceUi.inside(mouseX, mouseY, ox, y + 3, cw, height() - 6);
                option(g, font, ox, y + 3, cw, height() - 6, px, names[i], small, on, over ? 1 : 0, 1);
            }
        }

        @Override
        boolean click(double mx, double my, int x, int y, int w) {
            int cx = controlX(x, w);
            int cw = controlW(x, w);
            if (mx < cx || mx >= cx + cw) {
                return false;
            }
            int n = labels.get().length;
            int index = Mth.clamp((int) ((mx - cx) * n / (cw + 3)), 0, n - 1);
            change.accept(index);
            SonsUi.clic(0.6F);
            return true;
        }
    }

    private class Slider extends Row {
        private static final int VALUE_W = 44;
        final ForgeConfigSpec.DoubleValue value;
        final double max;

        Slider(String key, ForgeConfigSpec.DoubleValue value, double max) {
            super(key);
            this.value = value;
            this.max = max;
        }

        @Override
        void render(GuiGraphics g, int x, int y, int w, int mouseX, int mouseY) {
            super.render(g, x, y, w, mouseX, mouseY);
            int cx = controlX(x, w);
            int cw = controlW(x, w) - VALUE_W;
            float cy = y + height() / 2F, knob = cx + cw * (float) Mth.clamp(value.get() / max, 0, 1), normal = cx + (float) (cw / max);
            boolean hover = VoiceUi.inside(mouseX, mouseY, cx - 6, y, cw + 12, height()) || dragging == this;
            slide(g, cx, cx + cw, cy, cx, knob, true, 1);
            rect(g, normal - 0.33F, cy - 3, normal + 0.33F, cy + 3, a(WHITE, 110));   // 100 %
            knob(g, knob, cy, true, hover ? 1 : 0, 1);
            CreatorUi.text(g, font, Math.round(value.get() * 100) + " %", BOLD_9, x + w - 9, cy, a(WHITE, 255), RIGHT);
        }

        @Override
        boolean click(double mx, double my, int x, int y, int w) {
            if (mx < controlX(x, w) - 6) {
                return false;
            }
            dragging = this;
            drag(mx, x, w);
            return true;
        }

        @Override
        void drag(double mx, int x, int w) {
            double t = Mth.clamp((mx - controlX(x, w)) / (controlW(x, w) - VALUE_W), 0, 1) * max;
            double stepped = Math.round(t * 20) / 20.0;
            value.set(Math.abs(stepped - 1) < 0.051 ? 1 : stepped);
        }
    }

    /** A device chosen with arrows. */
    private class Choice extends Row {
        final List<String> options;
        final ForgeConfigSpec.ConfigValue<String> value;

        Choice(String key, List<String> options, ForgeConfigSpec.ConfigValue<String> value) {
            super(key);
            this.options = options;
            this.value = value;
        }

        @Override
        void render(GuiGraphics g, int x, int y, int w, int mouseX, int mouseY) {
            super.render(g, x, y, w, mouseX, mouseY);
            int cx = controlX(x, w);
            int cw = controlW(x, w);
            float cy = y + height() / 2F;
            String current = value.get();
            String name = current.isEmpty() ? text("caracrea.voice.device.default") : current;
            boolean over = VoiceUi.inside(mouseX, mouseY, cx, y, cw, height()), left = over && mouseX < cx + cw / 2;
            optionBack(g, cx, y + 3, cw, height() - 6, px, false, over ? 0.6F : 0, 1);
            chevron(g, cx + 9, cy, 3, true, 1.3F, a(left ? WHITE : MUTED, 255));
            chevron(g, cx + cw - 9, cy, 3, false, 1.3F, a(over && !left ? WHITE : MUTED, 255));
            CreatorUi.text(g, font, Ui.ellipsis(font, name, TEXT_9, cw - 36), TEXT_9, cx + cw / 2F, cy, a(LIGHT, 255), CENTRE);
        }

        @Override
        boolean click(double mx, double my, int x, int y, int w) {
            int cx = controlX(x, w);
            int cw = controlW(x, w);
            if (mx < cx || options.isEmpty()) {
                return false;
            }
            int index = Math.max(0, options.indexOf(value.get()));
            index = Math.floorMod(index + (mx < cx + cw / 2 ? -1 : 1), options.size());
            set(value, options.get(index));
            SonsUi.clic(0.6F);
            return true;
        }
    }

    private class Info extends Row {
        final Supplier<String> value;
        final IntSupplier color;

        Info(String key, Supplier<String> value, IntSupplier color) {
            super(key);
            this.value = value;
            this.color = color;
        }

        @Override
        void render(GuiGraphics g, int x, int y, int w, int mouseX, int mouseY) {
            super.render(g, x, y, w, mouseX, mouseY);
            String v = Ui.ellipsis(font, value.get(), BOLD_9, controlW(x, w));
            CreatorUi.text(g, font, v, BOLD_9, x + w - 9, y + height() / 2F, a(color.getAsInt(), 255), RIGHT);
        }
    }

    private class Action extends Row {
        final String button;
        final Runnable action;
        final BooleanSupplier enabled;

        Action(String key, String button, Runnable action, BooleanSupplier enabled) {
            super(key);
            this.button = button;
            this.action = action;
            this.enabled = enabled;
        }

        @Override
        void render(GuiGraphics g, int x, int y, int w, int mouseX, int mouseY) {
            super.render(g, x, y, w, mouseX, mouseY);
            float bw = buttonW(), bx = x + w - 8 - bw;
            boolean on = enabled.getAsBoolean();
            VoiceUi.button(g, font, bx, y + 3, bw, height() - 6, text(button), on ? WHITE : FAINT, false,
                    on && VoiceUi.inside(mouseX, mouseY, bx, y + 3, bw, height() - 6));
        }

        private float buttonW() {
            return Math.max(70, VoiceUi.buttonWidth(font, text(button)));
        }

        @Override
        boolean click(double mx, double my, int x, int y, int w) {
            if (mx >= x + w - 8 - buttonW() && enabled.getAsBoolean()) {
                action.run();
                SonsUi.clic(0.6F);
                return true;
            }
            return false;
        }
    }

    /** The microphone level, with the threshold to drag in voice activation with a set threshold. */
    private class Threshold extends Row {
        Threshold() {
            super("threshold");
        }

        private boolean manual() {
            return !CaraCreaConfig.CLIENT.pushToTalk.get() && !CaraCreaConfig.CLIENT.automaticActivation.get();
        }

        @Override
        Component name() {
            return Component.translatable(manual() ? "caracrea.voice.threshold" : "caracrea.voice.level");
        }

        @Override
        String hint() {
            return text(manual() ? "caracrea.voice.threshold.hint" : "caracrea.voice.level.hint");
        }

        @Override
        void render(GuiGraphics g, int x, int y, int w, int mouseX, int mouseY) {
            super.render(g, x, y, w, mouseX, mouseY);
            float threshold = CaraCreaConfig.CLIENT.activationThreshold.get().floatValue();
            boolean passes = CaraCreaConfig.CLIENT.pushToTalk.get() ? VoiceClient.transmitting()
                    : manual() ? shownLevel >= threshold : VoiceClient.voiceDetected();
            VoiceUi.meter(g, controlX(x, w), y + height() / 2F - 3, controlW(x, w), 6, shownLevel, passes, manual() ? threshold : -1, -1);
        }

        @Override
        boolean click(double mx, double my, int x, int y, int w) {
            if (!manual() || mx < controlX(x, w) - 4) {
                return false;
            }
            dragging = this;
            drag(mx, x, w);
            return true;
        }

        @Override
        void drag(double mx, int x, int w) {
            CaraCreaConfig.CLIENT.activationThreshold.set((double) Mth.clamp((float) (mx - controlX(x, w)) / controlW(x, w), 0, 1));
        }
    }

    /** The microphone test: a large meter in dB with the peak, the background level and whether a voice is heard. */
    private class MicTest extends Row {
        MicTest() {
            super("mic_test");
        }

        @Override
        int height() {
            return 48;
        }

        @Override
        String hint() {
            return text(VoiceClient.testing() ? "caracrea.voice.mic_test.on" : "caracrea.voice.mic_test.hint");
        }

        @Override
        void render(GuiGraphics g, int x, int y, int w, int mouseX, int mouseY) {
            super.render(g, x, y, w, mouseX, mouseY);
            float level = VoiceUi.scale(VoiceClient.micLevelDb());
            float floor = VoiceUi.scale(VoiceClient.micFloorDb());
            boolean voice = VoiceClient.voiceDetected();
            int mx = x + 9, mw = w - 18;
            VoiceUi.meter(g, mx, y + 23, mw, 8, level, voice, -1, floor);
            float top = mx + mw * peak;
            rect(g, top - 0.5F, y + 22, top + 0.5F, y + 32, a(WHITE, 220));
            for (int db = -60; db <= 0; db += 10) {
                float tx = mx + mw * VoiceUi.scale(db);
                rect(g, tx, y + 32, tx + px, y + 34, a(WHITE, 90));
            }
            String readout = text("caracrea.voice.mic_test.lecture", text("caracrea.voice.mic_test.level"),
                    decimal(Math.max(-99, VoiceClient.micLevelDb()), 0), text("caracrea.voice.mic_test.floor"),
                    decimal(Math.max(-99, VoiceClient.micFloorDb()), 0), text(voice ? "caracrea.voice.mic_test.voice" : "caracrea.voice.mic_test.silence"));
            CreatorUi.text(g, font, Ui.ellipsis(font, readout, TEXT, mw), TEXT, mx, y + 40.5F, a(voice ? Ui.OK : MUTED, 255), LEFT);
        }
    }

    // ---------------------------------------------------------------- input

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
        if (managed) {
            return false;
        }
        int clicked = frame.tabAt(mx, my);
        if (clicked >= 0) {
            if (clicked != VoiceUi.GENERAL + tab) {
                SonsUi.clic(0.6F);
                if (clicked < VoiceUi.GENERAL) {
                    VoiceUi.open(parent, clicked);
                } else {
                    tab = clicked - VoiceUi.GENERAL;
                    scroll = 0;
                }
            }
            return true;
        }
        if (VoiceUi.inside(mx, my, frame.x, frame.top, frame.w, frame.view)) {
            int y = frame.top - Math.round(scroll);
            for (Row row : visible()) {
                if (my >= y && my < y + row.height()) {
                    return row.click(mx, my, frame.left, y, rowW());
                }
                y += row.height() + VoiceUi.GAP;
            }
        }
        return false;
    }

    @Override
    public boolean mouseDragged(double mx, double my, int button, double dx, double dy) {
        if (dragging != null) {
            dragging.drag(mx, frame.left, rowW());
            return true;
        }
        return super.mouseDragged(mx, my, button, dx, dy);
    }

    @Override
    public boolean mouseReleased(double mx, double my, int button) {
        if (dragging != null) {
            dragging = null;
            CaraCreaConfig.CLIENT_SPEC.save();
            return true;
        }
        return super.mouseReleased(mx, my, button);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double delta) {
        if (!managed) {
            scroll = Mth.clamp(scroll - (float) delta * 20, 0, maxScroll());
        }
        return true;
    }

    @Override
    public boolean keyPressed(int key, int scan, int modifiers) {
        if (key == GLFW.GLFW_KEY_TAB && !managed) {
            tab = (tab + 1) % TABS;
            scroll = 0;
            return true;
        }
        return super.keyPressed(key, scan, modifiers);
    }

    /** Opens on a given tab (0 general, 1 microphone, 2 sound, 3 network). */
    public VoiceSettingsScreen tab(int index) {
        tab = Mth.clamp(index, 0, TABS - 1);
        return this;
    }

    private static <T> void set(ForgeConfigSpec.ConfigValue<T> value, T newValue) {
        value.set(newValue);
        CaraCreaConfig.CLIENT_SPEC.save();
    }

    @Override
    public void onClose() {
        VoiceClient.stopTests();
        CaraCreaConfig.CLIENT_SPEC.save();
        minecraft.setScreen(parent);
    }

    /** Also when another screen replaces this one (volumes, groups, Simple Voice Chat): no test keeps running. */
    @Override
    public void removed() {
        VoiceClient.stopTests();
        Echelle.restaurer();
        super.removed();
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }
}
