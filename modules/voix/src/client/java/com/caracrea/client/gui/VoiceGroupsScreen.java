package com.caracrea.client.gui;

import com.caracrea.client.gui.kit.Echelle;
import com.caracrea.client.gui.kit.HzButton;
import com.caracrea.client.gui.kit.HzField;
import com.caracrea.client.gui.kit.Pictos;
import com.caracrea.client.gui.kit.SonsUi;
import com.caracrea.client.gui.kit.Ui;
import com.caracrea.client.voice.VoiceClient;
import com.caracrea.network.CaraCreaNetwork.GroupInfo;
import com.caracrea.voice.VoiceActivity;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.multiplayer.PlayerInfo;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayList;
import java.util.List;
import java.util.UUID;

import static com.caracrea.client.gui.CreatorUi.*;

/**
 * Voice groups: talk to your group from anywhere. The « Groupes » tab of the voice chat window ({@link VoiceUi}). On the left,
 * the groups to join, or the members of yours; on the right, a form to create one (name, optional password, and kind:
 * normal, the group keeps its words to itself; open, the players around hear you too; isolated, you only hear your group),
 * or your group and the way out of it.
 * <p>23/12 : le mot de passe d'un groupe fermé se tape dans la ligne du groupe, après « Rejoindre » (avant, il fallait deviner
 * qu'on devait le taper dans le formulaire de création).
 */
public class VoiceGroupsScreen extends Screen {
    private static final int ROW = 28, STEP = ROW + VoiceUi.GAP, MEMBER = 26;
    /** Height of a locked group's row while its password is asked. */
    private static final int ROW_CODE = 50;
    /** Room between the two columns, width of the right one. */
    private static final int BETWEEN = 18, RIGHT_W = 176;
    /** Right column, from the top of the content: name, password, kind, its explanation, button; height of a field. */
    private static final int NAME_Y = 12, PASSWORD_Y = 47, KIND_Y = 82, HINT_Y = 106, CREATE_Y = 130, FIELD_H = 18, BUTTON_H = 20;
    private static final String[] TYPES = {"normal", "open", "isolated"};

    private final Screen parent;
    private VoiceUi.Frame frame;
    private int listW, rightX;
    private HzField name, password, code;
    private HzButton create, leave;
    private int type;
    /** Locked group whose password is being typed, 0 for none. */
    private int unlocking;
    private float scroll, joinW;
    private boolean wasInGroup;

    public VoiceGroupsScreen(Screen parent) {
        super(Component.translatable("caracrea.voice.groups.title"));
        this.parent = parent;
    }

    private boolean inGroup() {
        return minecraft.player != null && VoiceClient.groupOf(minecraft.player.getUUID()) != 0;
    }

    @Override
    protected void init() {
        Echelle.forcer(this);
        frame = new VoiceUi.Frame(this, font);
        listW = frame.inner - BETWEEN - RIGHT_W;
        rightX = frame.left + listW + BETWEEN;
        joinW = VoiceUi.buttonWidth(font, VoiceUi.tr("caracrea.voice.groups.join"));
        String keptName = name == null ? "" : name.getValue();
        String keptPassword = password == null ? "" : password.getValue();
        String keptCode = code == null ? "" : code.getValue();
        name = addRenderableWidget(new HzField(rightX, frame.top + NAME_Y, RIGHT_W, FIELD_H, 24, HzField.TOUT).accent(SELECT)
                .placeholder(VoiceUi.tr("caracrea.voice.groups.name.hint")).remplacerAuFocus(false));
        name.setValue(keptName);
        password = addRenderableWidget(new HzField(rightX, frame.top + PASSWORD_Y, RIGHT_W, FIELD_H, 32, HzField.TOUT).accent(SELECT)
                .placeholder(VoiceUi.tr("caracrea.voice.groups.password.hint")).remplacerAuFocus(false));
        password.setValue(keptPassword);
        // drawn with its row, inside the list (see render)
        code = addWidget(new HzField(frame.left + 8, 0, Math.round(listW - joinW - 22), 16, 32, HzField.TOUT).accent(SELECT)
                .placeholder(VoiceUi.tr("caracrea.voice.groups.password")).remplacerAuFocus(false));
        code.setValue(keptCode);
        create = addRenderableWidget(new HzButton(rightX, frame.top + CREATE_Y, RIGHT_W, BUTTON_H, Component.translatable("caracrea.voice.groups.create"),
                GOLD, this::create).look(HzButton.Look.PRIMARY));
        leave = addRenderableWidget(new HzButton(rightX, frame.top + 66, RIGHT_W, BUTTON_H, Component.translatable("caracrea.voice.groups.leave"), SELECT,
                VoiceClient::leaveGroup).danger());
        update();
    }

    private void create() {
        if (!name.getValue().isBlank()) {
            VoiceClient.createGroup(name.getValue().trim(), password.getValue(), type);
        }
    }

    private void update() {
        boolean in = inGroup();
        name.visible = !in;
        password.visible = !in;
        create.visible = !in;
        create.active = !name.getValue().isBlank();
        leave.visible = in;
        if (in != wasInGroup) {
            scroll = 0; // l'autre liste repart du haut
        }
        wasInGroup = in;
        if (unlocking != 0 && (in || VoiceClient.group(unlocking) == null)) {
            unlocking = 0;
        }
        code.visible = unlocking != 0;
    }

    @Override
    public void tick() {
        name.tick();
        password.tick();
        code.tick();
        update();
    }

    private List<PlayerInfo> members(int group) {
        List<PlayerInfo> list = new ArrayList<>();
        if (minecraft.getConnection() != null) {
            for (PlayerInfo info : minecraft.getConnection().getOnlinePlayers()) {
                if (VoiceClient.groupOf(info.getProfile().getId()) == group) {
                    list.add(info);
                }
            }
        }
        return list;
    }

    private static String typeName(int t) {
        return VoiceUi.tr("caracrea.voice.group.type." + TYPES[Mth.clamp(t, 0, 2)]);
    }

    /** Height of the title over the list: only over the members (the groups are already named by the tab). */
    private int titleH() {
        return inGroup() ? 14 : 0;
    }

    private int listY() {
        return frame.top + titleH();
    }

    private int listH() {
        return frame.view - titleH();
    }

    private int rowH(GroupInfo group) {
        return group.id() == unlocking ? ROW_CODE : ROW;
    }

    private int listContent(List<GroupInfo> groups, int members) {
        if (members >= 0) {
            return members * (MEMBER + VoiceUi.GAP) - VoiceUi.GAP;
        }
        int h = -VoiceUi.GAP;
        for (GroupInfo group : groups) {
            h += rowH(group) + VoiceUi.GAP;
        }
        return groups.isEmpty() ? VoiceUi.EMPTY_H : h;
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        boolean in = inGroup();
        UUID me = minecraft.player == null ? null : minecraft.player.getUUID();
        List<GroupInfo> groups = in ? List.of() : VoiceClient.groups();
        List<PlayerInfo> members = in ? members(VoiceClient.groupOf(me)) : List.of();
        int content = listContent(groups, in ? members.size() : -1);
        frame.render(g, this, Math.max(titleH() + content, in ? 86 : CREATE_Y + BUTTON_H), VoiceUi.GROUPS, mouseX, mouseY);

        int max = Math.max(0, content - (frame.room - titleH()));
        scroll = Mth.clamp(scroll, 0, max);
        int w = listW - (max > 0 ? 6 : 0);
        if (in) {
            caps(g, font, VoiceUi.tr("caracrea.voice.groups.members"), TEXT_BOLD, frame.left, frame.top + 4, SPACING, a(MUTED, 255), LEFT);
        }
        g.enableScissor(frame.x, listY(), rightX, listY() + listH());
        if (in) {
            int y = listY() - Math.round(scroll);
            for (PlayerInfo member : members) {
                if (y + MEMBER > listY() && y < listY() + listH()) {
                    UUID uuid = member.getProfile().getId();
                    boolean talking = VoiceActivity.isTalking(uuid) || uuid.equals(me) && VoiceClient.transmitting();
                    VoiceUi.rowBackground(g, frame.left, y, w, MEMBER, false);
                    VoiceUi.head(g, uuid, frame.left + 7, y + 5, talking);
                    text(g, font, member.getProfile().getName(), Ui.FONT, frame.left + 32, y + MEMBER / 2F, a(talking ? WHITE : LIGHT, 255), LEFT);
                }
                y += MEMBER + VoiceUi.GAP;
            }
        } else if (groups.isEmpty()) {
            VoiceUi.empty(g, font, "MEMBRES", VoiceUi.tr("caracrea.voice.groups.none"), frame.left + listW / 2F, listY() + 36);
        } else {
            int y = listY() - Math.round(scroll);
            boolean inList = VoiceUi.inside(mouseX, mouseY, frame.left, listY(), listW, listH());
            for (GroupInfo group : groups) {
                int h = rowH(group);
                if (y + h > listY() && y < listY() + listH()) {
                    group(g, group, y, w, h, inList ? mouseX : -1000, inList ? mouseY : -1000, partialTick);
                }
                y += h + VoiceUi.GAP;
            }
        }
        g.disableScissor();
        if (max > 0) {
            float thumb = Math.max(14, listH() * listH() / (float) content), ty = listY() + (listH() - thumb) * scroll / max;
            rect(g, frame.left + listW - 2, listY(), frame.left + listW, listY() + listH(), a(WHITE, 20));
            rect(g, frame.left + listW - 2, ty, frame.left + listW, ty + thumb, a(WHITE, 110));
        }
        rect(g, rightX - BETWEEN / 2F, frame.top, rightX - BETWEEN / 2F + VoiceUi.pixel(), frame.top + frame.view, a(WHITE, 26));
        if (in) {
            mine(g, VoiceClient.group(VoiceClient.groupOf(me)), members.size());
        } else {
            form(g, mouseX, mouseY);
        }
        super.render(g, mouseX, mouseY, partialTick);
        if (create.visible && !create.active && VoiceUi.inside(mouseX, mouseY, create.getX(), create.getY(), create.getWidth(), create.getHeight())) {
            // le bouton gris dit ce qui manque
            Ui.tooltip(g, font, List.of(Ui.tr(Ui.SMALL, "caracrea.voice.groups.create.need_name")), mouseX, mouseY, SELECT);
        }
    }

    private static final float SPACING = 0.8F;

    /** One group to join: name, kind and players, and its button; the field of the password when it is being asked. */
    private void group(GuiGraphics g, GroupInfo group, int y, int w, int h, int mouseX, int mouseY, float partialTick) {
        int x = frame.left;
        boolean asking = group.id() == unlocking;
        VoiceUi.rowBackground(g, x, y, w, h, asking || VoiceUi.inside(mouseX, mouseY, x, y, w, h));
        float joinX = x + w - 8 - joinW, joinY = asking ? y + 28 : y + 6;
        int room = Math.round((asking ? x + w - 8 : joinX - 8) - x - 9 - (group.locked() ? 14 : 0));
        String title = Ui.ellipsis(font, group.name(), BOLD_9, room);
        text(g, font, title, BOLD_9, x + 9, y + 9, a(LIGHT, 255), LEFT);
        if (group.locked()) {
            Pictos.dessiner(g, "CADENAS", x + 9 + width(font, title, BOLD_9) + 4, y + 4, 9, a(Ui.AMBRE, 255));
        }
        info(g, typeName(group.type()), members(group.id()).size(), x + 9, y + 20);
        if (asking) {
            code.setX(x + 8);
            code.setY(y + 28);
            code.render(g, mouseX, mouseY, partialTick);
        }
        VoiceUi.button(g, font, joinX, joinY, joinW, 16, VoiceUi.tr("caracrea.voice.groups.join"), 0x6FA8FF, false,
                VoiceUi.inside(mouseX, mouseY, joinX, joinY, joinW, 16));
    }

    /** Kind of a group, and how many players it has. */
    private void info(GuiGraphics g, String kind, int players, float x, float cy) {
        text(g, font, kind, TEXT_9, x, cy, a(OPTION, 255), LEFT);
        float px = x + width(font, kind, TEXT_9) + 8;
        Pictos.dessiner(g, "MEMBRES", px, cy - 5, 10, a(MUTED, 255));
        text(g, font, String.valueOf(players), TEXT_9, px + 13, cy, a(OPTION, 255), LEFT);
    }

    /** Form of a new group; the fields and the button are widgets. */
    private void form(GuiGraphics g, int mouseX, int mouseY) {
        int y = frame.top;
        caps(g, font, VoiceUi.tr("caracrea.voice.groups.name"), TEXT_BOLD, rightX, y + 4, SPACING, a(MUTED, 255), LEFT);
        caps(g, font, VoiceUi.tr("caracrea.voice.groups.password"), TEXT_BOLD, rightX, y + PASSWORD_Y - 8, SPACING, a(MUTED, 255), LEFT);
        caps(g, font, VoiceUi.tr("caracrea.voice.groups.kind"), TEXT_BOLD, rightX, y + KIND_Y - 8, SPACING, a(MUTED, 255), LEFT);
        float px = VoiceUi.pixel(), w = typeW();
        for (int i = 0; i < TYPES.length; i++) {
            float ox = rightX + i * (w + 4);
            boolean over = i != type && VoiceUi.inside(mouseX, mouseY, ox, y + KIND_Y, w, FIELD_H);
            option(g, font, ox, y + KIND_Y, w, FIELD_H, px, typeName(i), smallTypes(), i == type, over ? 1 : 0, 1);
        }
        hint(g, type, y + HINT_Y);
    }

    private static float typeW() {
        return (RIGHT_W - 8) / 3F;
    }

    /** Smaller letters for the kinds when a language does not fit. */
    private boolean smallTypes() {
        for (int i = 0; i < TYPES.length; i++) {
            if (width(font, typeName(i), BOLD_9) > typeW() - 6) {
                return true;
            }
        }
        return false;
    }

    /** What a kind of group does, on two lines at most. */
    private void hint(GuiGraphics g, int kind, float y) {
        List<FormattedCharSequence> lines = font.split(Ui.tr(TEXT_9, "caracrea.voice.group.type." + TYPES[kind] + ".hint"), RIGHT_W);
        for (int i = 0; i < Math.min(2, lines.size()); i++) {
            g.drawString(font, lines.get(i), rightX, Math.round(y + i * 10), a(MUTED, 255), false);
        }
    }

    /** Your group: name, kind and players; the way out is a widget. */
    private void mine(GuiGraphics g, GroupInfo group, int players) {
        if (group == null) {
            return;
        }
        int y = frame.top;
        caps(g, font, VoiceUi.tr("caracrea.voice.groups.mine"), TEXT_BOLD, rightX, y + 4, SPACING, a(MUTED, 255), LEFT);
        String title = Ui.ellipsis(font, group.name(), NAME, RIGHT_W - (group.locked() ? 16 : 0));
        text(g, font, title, NAME, rightX, y + 20, a(WHITE, 255), LEFT);
        if (group.locked()) {
            Pictos.dessiner(g, "CADENAS", rightX + width(font, title, NAME) + 5, y + 14, 11, a(Ui.AMBRE, 255));
        }
        info(g, typeName(group.type()), players, rightX, y + 34);
        hint(g, Mth.clamp(group.type(), 0, 2), y + 43);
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
        if (tab >= 0) {
            if (tab != VoiceUi.GROUPS) {
                SonsUi.clic(0.6F);
                VoiceUi.open(parent, tab);
            }
            return true;
        }
        if (inGroup()) {
            return false;
        }
        for (int i = 0; i < TYPES.length; i++) {
            if (VoiceUi.inside(mx, my, rightX + i * (typeW() + 4), frame.top + KIND_Y, typeW(), FIELD_H)) {
                type = i;
                SonsUi.clic(0.6F);
                return true;
            }
        }
        if (VoiceUi.inside(mx, my, frame.left, listY(), listW, listH())) {
            List<GroupInfo> groups = VoiceClient.groups();
            int w = listW - (listContent(groups, -1) > frame.room ? 6 : 0);
            double y = listY() - Math.round(scroll);
            for (GroupInfo group : groups) {
                int h = rowH(group);
                if (my >= y && my < y + h) {
                    boolean asking = group.id() == unlocking;
                    if (VoiceUi.inside(mx, my, frame.left + w - 8 - joinW, asking ? y + 28 : y + 6, joinW, 16)) {
                        SonsUi.clic(0.6F);
                        join(group);
                        return true;
                    }
                    return false;
                }
                y += h + VoiceUi.GAP;
            }
        }
        return false;
    }

    /** Joins a group; a locked one asks for its password first, in its own row. */
    private void join(GroupInfo group) {
        if (!group.locked() || group.id() == unlocking && !code.getValue().isEmpty()) {
            VoiceClient.joinGroup(group.id(), group.locked() ? code.getValue() : "");
            return;
        }
        if (group.id() != unlocking) {
            code.setValue("");
        }
        unlocking = group.id();
        code.visible = true;
        setFocused(code);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double delta) {
        scroll -= (float) delta * 20;
        return true;
    }

    @Override
    public boolean keyPressed(int key, int scan, int modifiers) {
        if ((key == GLFW.GLFW_KEY_ENTER || key == GLFW.GLFW_KEY_KP_ENTER) && !inGroup()) {
            GroupInfo asked = unlocking == 0 ? null : VoiceClient.group(unlocking);
            if (code.isFocused() && asked != null) {
                join(asked);
                return true;
            }
            if (name.isFocused() || password.isFocused()) {
                create();
                return true;
            }
        }
        return super.keyPressed(key, scan, modifiers);
    }

    @Override
    public void onClose() {
        minecraft.setScreen(parent);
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
