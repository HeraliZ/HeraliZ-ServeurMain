package com.caracrea.client.gui;

import com.caracrea.CaraCreaConfig;
import com.caracrea.client.CompositeSkins;
import com.caracrea.client.gui.kit.Pictos;
import com.caracrea.client.gui.kit.Ui;
import com.caracrea.client.voice.VoiceClient;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;

import java.util.UUID;

import static com.caracrea.client.gui.CreatorUi.*;

/**
 * The window of the voice chat, and the pieces its three screens share ({@link VoiceVolumesScreen}, {@link VoiceGroupsScreen},
 * {@link VoiceSettingsScreen}).
 * <p>23/12 (charte des interfaces) : une seule fenêtre à onglets, au même endroit et à la même largeur (avant : trois fenêtres
 * de tailles différentes, ouvertes l'une par-dessus l'autre, chacune avec sa croix et son bouton « Terminé ») ; elle prend la
 * hauteur de son contenu. Le trait sous l'onglet glisse de l'un à l'autre, même d'un écran à l'autre (temps réel).
 */
final class VoiceUi {
    static final int PLAYERS = 0, GROUPS = 1, GENERAL = 2, MICRO = 3, SOUND = 4, NETWORK = 5;
    private static final String[] TABS = {"caracrea.voice.tab.players", "caracrea.voice.groups.open", "caracrea.voice.tab.general",
            "caracrea.voice.tab.micro", "caracrea.voice.tab.sound", "caracrea.voice.tab.network"};

    /** Window, from its corner: width, inner margin, top of the content (under the tabs), margin under it, tallest content. */
    static final int WIDTH = 468, MARGIN = 16, CONTENT = 54, BOTTOM = 14, TALLEST = 218;
    /** Rows of the settings, and the gap between rows. */
    static final int ROW = 22, GAP = 2;

    private static final int TITLE_Y = 9, LINE_1 = 28, TABS_Y = 29, TABS_H = 16, LINE_2 = 45;
    private static final float TITLE_CY = 14.9F, TABS_CY = 36.5F, SPACING = 0.9F, TAB_GAP = 16, FAMILY_GAP = 15;

    /** Kept from one screen to the next: height of the window, line under the tab, last picture. */
    private static float shown, lineX, lineW;
    private static long seen;

    private VoiceUi() {
    }

    static boolean inside(double mx, double my, double x, double y, double w, double h) {
        return mx >= x && my >= y && mx < x + w && my < y + h;
    }

    static String tr(String key, Object... args) {
        return Component.translatable(key, args).getString();
    }

    /** One screen pixel. */
    static float pixel() {
        return (float) (1 / Math.max(1, Minecraft.getInstance().getWindow().getGuiScale()));
    }

    private static float smooth(float v, float target, float dt) {
        float next = v + (target - v) * (1 - (float) Math.exp(-20 * dt));
        return Math.abs(target - next) < 0.3F ? target : next;
    }

    /** The screen of a tab, closing to {@code parent}. */
    static void open(Screen parent, int tab) {
        Minecraft.getInstance().setScreen(tab == PLAYERS ? new VoiceVolumesScreen(parent) : tab == GROUPS ? new VoiceGroupsScreen(parent)
                : new VoiceSettingsScreen(parent).tab(tab - GENERAL));
    }

    /** Place of the window on a screen; made again each time the screen is laid out. */
    static final class Frame {
        final int x, y, w, left, inner, top;
        /** Tallest content that fits under the tabs. */
        final int room;
        /** Height of the window now, and of the content seen through it. */
        int h, view;
        private final Font font;
        private final String[] names = new String[TABS.length];
        private final float[] starts = new float[TABS.length], widths = new float[TABS.length];
        private float between;

        Frame(Screen screen, Font font) {
            this.font = font;
            w = Math.min(WIDTH, screen.width - 24);
            x = (screen.width - w) / 2;
            int tallest = Math.min(CONTENT + TALLEST + BOTTOM, screen.height - 16);
            y = (screen.height - tallest) / 2;
            room = tallest - CONTENT - BOTTOM;
            left = x + MARGIN;
            inner = w - 2 * MARGIN;
            top = y + CONTENT;
            float at = 0;
            for (int i = 0; i < TABS.length; i++) {
                if (i == GROUPS && !VoiceClient.groupsAllowed()) {
                    continue;
                }
                if (i == GENERAL) {
                    // the players and the groups on one side, the settings on the other
                    between = at + (FAMILY_GAP - TAB_GAP) / 2;
                    at += FAMILY_GAP;
                }
                names[i] = VoiceUi.tr(TABS[i]);
                starts[i] = at;
                widths[i] = capsWidth(font, names[i], TEXT_BOLD, SPACING);
                at += widths[i] + TAB_GAP;
            }
        }

        private int crossX() {
            return x + w - 8 - Ui.CROIX;
        }

        boolean onCross(double mx, double my) {
            return Ui.surCroix(mx, my, crossX(), y + 8);
        }

        /** Tab under the mouse, or -1. */
        int tabAt(double mx, double my) {
            if (my < y + TABS_Y || my >= y + TABS_Y + TABS_H) {
                return -1;
            }
            for (int i = 0; i < TABS.length; i++) {
                if (names[i] != null && mx >= left + starts[i] - TAB_GAP / 2 && mx < left + starts[i] + widths[i] + TAB_GAP / 2) {
                    return i;
                }
            }
            return -1;
        }

        /** Veil, glass panel, title, what the voice chat does, cross and tabs ({@code tab} -1: no tabs). */
        void render(GuiGraphics g, Screen screen, int content, int tab, int mouseX, int mouseY) {
            long now = Util.getMillis();
            float dt = (now - seen) / 1000F;
            seen = now;
            float target = CONTENT + Math.min(room, content) + BOTTOM;
            boolean fresh = dt > 0.5F;   // the window has just been opened: everything in its place at once
            shown = fresh ? target : smooth(shown, target, dt);
            h = Math.round(shown);
            view = h - CONTENT - BOTTOM;
            float px = pixel();
            Ui.fond(g, screen.width, screen.height);
            Ui.glass(g, x, y, w, h, 214);
            String title = VoiceUi.tr("caracrea.voice.title");
            Ui.titre(g, font, title, left, y + TITLE_Y);
            state(g, left + font.width(Ui.lit(title, Ui.TITRE)) + 14, y + TITLE_CY);
            Ui.croix(g, font, crossX(), y + 8, onCross(mouseX, mouseY));
            rect(g, left, y + LINE_1, left + inner, y + LINE_1 + px, a(WHITE, 26));
            if (tab < 0) {
                return;
            }
            lineX = fresh ? starts[tab] : smooth(lineX, starts[tab], dt);
            lineW = fresh ? widths[tab] : smooth(lineW, widths[tab], dt);
            rect(g, left, y + LINE_2, left + inner, y + LINE_2 + px, a(WHITE, 26));
            rect(g, left + between, y + TABS_CY - 4, left + between + px, y + TABS_CY + 4, a(WHITE, 70));
            rect(g, left + lineX, y + LINE_2 - 1, left + lineX + lineW, y + LINE_2 + px, a(Ui.accent(), 255));
            int over = tabAt(mouseX, mouseY);
            for (int i = 0; i < TABS.length; i++) {
                if (names[i] != null) {
                    caps(g, font, names[i], TEXT_BOLD, left + starts[i], y + TABS_CY, SPACING, a(i == tab ? WHITE : i == over ? LIGHT : MUTED, 255), LEFT);
                }
            }
        }

        /** A dot and a few words next to the title: how the voices travel, or why there are none. */
        private void state(GuiGraphics g, float sx, float cy) {
            String label;
            int color;
            if (!VoiceClient.serverSupported()) {
                label = VoiceUi.tr(VoiceClient.otherVoiceChat() ? "caracrea.voice.chip.svc" : "caracrea.voice.chip.off");
                color = MUTED;
            } else if (!CaraCreaConfig.CLIENT.voiceChat.get()) {
                label = VoiceUi.tr("caracrea.voice.chip.disabled");
                color = DANGER;
            } else if (VoiceClient.microphoneUnavailable()) {
                label = VoiceUi.tr("caracrea.voice.status.no_mic");
                color = DANGER;
            } else {
                switch (VoiceClient.transportState()) {
                    case "UDP" -> {
                        int rtt = VoiceClient.rttMs();
                        label = rtt >= 0 ? VoiceUi.tr("caracrea.voice.chip.udp_ping", rtt) : VoiceUi.tr("caracrea.voice.chip.udp");
                        color = Ui.OK;
                    }
                    case "CONNECTING" -> {
                        label = VoiceUi.tr("caracrea.voice.chip.connecting");
                        color = Ui.AMBRE;
                    }
                    default -> {
                        label = VoiceUi.tr("caracrea.voice.chip.tcp");
                        color = Ui.AMBRE;
                    }
                }
            }
            disc(g, sx, cy, 2.2F, a(color, 255));
            text(g, font, label, TEXT, sx + 6, cy, a(color == DANGER ? mix(DANGER, WHITE, 0.3F) : OPTION, 255), LEFT);
        }

        /** Thin scrollbar at the right of a list that goes on. */
        void bar(GuiGraphics g, float from, float height, float content, float scroll) {
            if (content <= height) {
                return;
            }
            float bx = left + inner - 2, thumb = Math.max(14, height * height / content);
            float ty = from + (height - thumb) * scroll / (content - height);
            rect(g, bx, from, bx + 2, from + height, a(WHITE, 20));
            rect(g, bx, ty, bx + 2, ty + thumb, a(WHITE, 110));
        }
    }

    // ------------------------------------------------------------------ pieces of the lists

    static void rowBackground(GuiGraphics g, float x, float y, float w, float h, boolean hover) {
        rect(g, x, y, x + w, y + h, a(WHITE, hover ? 20 : 10));
    }

    /** Nothing in the list: a pictogram and one line, centred on {@code cx}. */
    static void empty(GuiGraphics g, Font font, String picto, String line, float cx, float top) {
        Pictos.dessiner(g, picto, cx - 12, top + 8, 24, a(MUTED, 190));
        text(g, font, line, TEXT_9, cx, top + 45, a(OPTION, 255), CENTRE);
    }

    static final int EMPTY_H = 60;

    /** Face of a player in 16 px, on a green frame when he talks. */
    static void head(GuiGraphics g, UUID uuid, int x, int y, boolean talking) {
        ResourceLocation skin = CompositeSkins.skinFor(uuid);
        g.fill(x - 1, y - 1, x + 17, y + 17, talking ? Ui.argb(Ui.OK, 255) : Ui.argb(0xFFFFFF, 40));
        g.blit(skin, x, y, 16, 16, 32, 32, 32, 32, 256, 256);
        g.blit(skin, x, y, 16, 16, 160, 32, 32, 32, 256, 256);
    }

    /** Outlined button with small spaced capitals; {@code rgb}: its colour, white for a plain one. */
    static void button(GuiGraphics g, Font font, float x, float y, float w, float h, String label, int rgb, boolean filled, boolean hover) {
        rect(g, x, y, x + w, y + h, a(rgb, filled ? (hover ? 110 : 80) : (hover ? 34 : 14)));
        border(g, x, y, w, h, pixel(), a(rgb, filled || hover ? 230 : rgb == WHITE ? 90 : 170));
        caps(g, font, label, TEXT_BOLD, x + w / 2, y + h / 2, 0.6F, a(rgb == WHITE || filled ? WHITE : mix(rgb, WHITE, 0.45F), 255), CENTRE);
    }

    static float buttonWidth(Font font, String label) {
        return (float) Math.ceil(capsWidth(font, label, TEXT_BOLD, 0.6F)) + 16;
    }

    /** A key of the keyboard; returns its width. */
    static float key(GuiGraphics g, Font font, String name, float x, float cy) {
        float w = Math.max(11, width(font, name, TEXT_BOLD) + 7);
        rect(g, x, cy - 5.5F, x + w, cy + 5.5F, a(WHITE, 24));
        border(g, x, cy - 5.5F, w, 11, pixel(), a(WHITE, 90));
        text(g, font, name, TEXT_BOLD, x + w / 2, cy, a(LIGHT, 255), CENTRE);
        return w;
    }

    /** Level meter: track, fill (green when the voice passes), optional threshold and background marks. */
    static void meter(GuiGraphics g, float x, float y, float w, float h, float level, boolean active, float threshold, float floor) {
        rect(g, x, y, x + w, y + h, a(WHITE, 26));
        rect(g, x, y, x + w * Math.max(0, Math.min(1, level)), y + h, a(active ? Ui.OK : mix(Ui.OK, 0x101418, 0.55F), 255));
        if (floor >= 0) {
            float fx = x + w * Math.min(1, floor);
            rect(g, fx - 0.5F, y, fx + 0.5F, y + h, a(Ui.AMBRE, 255));
        }
        if (threshold >= 0) {
            float tx = x + w * Math.min(1, threshold);
            rect(g, tx - 1, y - 3, tx + 1, y + h + 3, a(WHITE, 255));
        }
    }

    /** dBFS to 0..1 on the meters: -60 dB empty, 0 dB full. */
    static float scale(float db) {
        return Math.max(0, Math.min(1, (db + 60) / 60));
    }
}
