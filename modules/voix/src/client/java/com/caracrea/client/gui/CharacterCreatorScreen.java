package com.caracrea.client.gui;

import com.caracrea.character.Appearance;
import com.caracrea.character.Catalog;
import com.caracrea.character.Option;
import com.caracrea.character.Scar;
import com.caracrea.character.Swatch;
import com.caracrea.character.Trait;
import com.caracrea.client.CompositeSkins;
import com.caracrea.client.gui.kit.Echelle;
import com.caracrea.client.gui.kit.Pictos;
import com.caracrea.client.gui.kit.SonsUi;
import com.caracrea.client.gui.kit.Ui;
import com.caracrea.network.CaraCreaNetwork;
import com.caracrea.network.CaraCreaNetwork.SaveAppearance;
import com.caracrea.paint.Colors;
import net.minecraft.Util;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Random;

import com.caracrea.client.gui.Vignettes.Rond;

import static com.caracrea.client.gui.CreatorUi.*;

/**
 * The character creator, the first screen of a new player: categories on the left with what is chosen in each, the character
 * in the middle (drag to turn, wheel to zoom), the choices of the category in a glass panel on the right, and the actions at
 * the bottom. Every change shows on the character within a frame or two; nothing is sent to the server until "Confirm".
 * Laid out on the 640 x 360 canvas of our full screens ({@link Echelle}).
 * <p>18/11 (owner's feedback: "no need for so much text, it's intuitive"): no subtitle (the first-time welcome stays), no
 * sentence under the category title, no hints, no keyboard shortcuts row.
 * <p>23/12 (charte des interfaces ; colonne de gauche minuscule et grise) : chaque catégorie a son pictogramme, son nom en
 * grand et ce qui est choisi ; options et couleurs plus grandes ; bleu pour ce qui est choisi, or pour valider ; croix de
 * fermeture à la place du bouton « Annuler » (jamais à la première connexion : il faut un personnage).
 * <p>24/12 (« le rendre plus beau ») : le personnage se tient dans une clairière au petit matin ({@link Decor}), éclairé comme
 * elle ({@link StudioRender}) ; les choix sont des images de ce personnage ({@link Vignettes}) au lieu de petits mots ; la vue
 * s'approche et recule en douceur ; retour en arrière ; « Au hasard » donne toujours une tenue qui va ({@link Allures}).
 */
public class CharacterCreatorScreen extends Screen {
    private static final int CAT_W = 146;
    private static final int PANEL_W = 226;
    private static final float OPT_H = 20;
    private static final float OPT_GAP = 4;
    /** From the top of a section to its content (middle of the title's capitals 9 px below the top). */
    private static final float SECTION = 18;
    private static final float SLIDER_H = 17;
    /** Under the last section of the panel. */
    private static final float BOTTOM_GAP = 6;
    private static final float BAR_H = 20;
    /** « Valider » : un peu plus haut que les autres boutons du bas. */
    private static final float CONFIRM_H = 24;
    /** Changements que « retour en arrière » peut défaire. */
    private static final int HISTORY = 60;

    /** Groups of traits shown together, with where the camera looks. */
    enum Category {
        BODY("body", "CORPS", 0.95F, 2.0F, -18, 0, Trait.SKIN_TONE),
        FACE("face", "VISAGE", 1.645F, 0.95F, -18, 0, Trait.NOSE_STYLE, Trait.MOUTH_STYLE, Trait.MOUTH_WIDTH, Trait.BROW_STYLE, Trait.FACIAL_HAIR, Trait.LIP_COLOR),
        EYES("eyes", "OEIL", 1.655F, 0.84F, -14, 0, Trait.EYE_SHAPE, Trait.EYE_COLOR, Trait.EYE_SIZE, Trait.EYE_SPACING, Trait.EYE_HEIGHT, Trait.IRIS_SIZE),
        HAIR("hair", "CHEVEUX", 1.66F, 1.06F, -28, 7, Trait.HAIR_STYLE, Trait.HAIR_COLOR),
        TOP("top", "TSHIRT", 1.12F, 1.60F, -18, 0, Trait.SHIRT_STYLE, Trait.SHIRT_COLOR, Trait.SHIRT_COLOR2),
        BOTTOM("bottom", "PANTALON", 0.55F, 1.26F, -22, 3, Trait.PANTS_STYLE, Trait.PANTS_COLOR),
        SHOES("shoes", "CHAUSSURE", 0.27F, 1.0F, -34, 14, Trait.SHOES_STYLE, Trait.SHOES_COLOR),
        DETAILS("details", "CICATRICE", 0.95F, 2.0F, -18, 0, Trait.MARKS, Trait.WEAR);

        final String id;
        /** Pictogram of the HeraliZ core ({@link Pictos}). */
        final String picto;
        /** Height (in blocks above the feet) the camera centres on. */
        final float focus;
        /** How much of the character fits in the stage, in blocks. */
        final float frame;
        /** Side the character shows, and how far above the camera stands, in degrees (the player can still turn it). */
        final float yaw, pitch;
        final Trait[] traits;

        Category(String id, String picto, float focus, float frame, float yaw, float pitch, Trait... traits) {
            this.id = id;
            this.picto = picto;
            this.focus = focus;
            this.frame = frame;
            this.yaw = yaw;
            this.pitch = pitch;
            this.traits = traits;
        }

        Component title() {
            return Component.translatable("caracrea.category." + id);
        }
    }

    /** Une valeur qui rejoint sa cible en douceur : elle démarre et s'arrête sans à-coup, à la même allure à 30 ou 240 images par seconde. */
    private static final class Eased {
        float value;
        float target;
        private float speed;

        Eased(float value) {
            this.value = value;
            this.target = value;
        }

        /** {@code seconds} : à peu près le temps pour faire les deux tiers du chemin. */
        void update(float seconds, float dt) {
            float w = 2 / seconds;
            float x = w * dt;
            float decay = 1 / (1 + x + 0.48F * x * x + 0.235F * x * x * x);
            float gap = value - target;
            float push = (speed + w * gap) * dt;
            speed = (speed - w * push) * decay;
            value = target + (gap + push) * decay;
        }

        void jump() {
            value = target;
            speed = 0;
        }
    }

    private final Appearance original;
    private final boolean firstTime;
    private final Random random = new Random();
    private Appearance current;
    /** Les personnages d'avant, le plus récent en tête ({@link #undo}). */
    private final Deque<Appearance> history = new ArrayDeque<>();
    /** Le prochain changement ouvre une étape de l'historique : tout un glissement de souris n'en fait qu'une. */
    private boolean newStep = true;
    private PreviewPlayer preview;
    private Decor decor;
    private Vignettes thumbnails;
    /** Échelle et hauteur pour lesquelles les vignettes sont faites ; celles à refaire après un changement de taille, ou null. */
    private String thumbnailsFor;
    private String thumbnailsDue;
    private long resizedAt;
    /** La fenêtre a fini de changer de taille au bout de ce temps, en millisecondes. */
    private static final long SETTLED = 200;
    private Category category = Category.BODY;
    private List<Row> rows = new ArrayList<>();
    /** La page « Haut » montre la seconde couleur. */
    private boolean twoShown;

    // Layout, in pixels of the canvas; px = one screen pixel (the thin borders).
    private float px = 1 / 3F;
    private int margin;
    private int catX, catY;
    /** Le mot de bienvenue de la première connexion, sur la largeur de la colonne. */
    private List<FormattedCharSequence> welcome = List.of();
    /** Height of a category, with the gap under it. */
    private float catH;
    private int stageX, stageY, stageW, stageH;
    private float stageCX;
    private int panelX, panelY, panelW, panelH;
    private int contentX, contentY, contentW, contentH;
    private int barY;
    /** Widths of the two random buttons. */
    private float randomW, allW;
    /** Tallest panel that fits, and the shown height: the panel is as tall as its content, up to that. */
    private int panelMax;
    private float panelShown = -1;
    /** Widths of the label and value columns of the sliders of the category: their tracks all start and end together. */
    private float labelW, valueW;
    /** Hauteur des vignettes de chaque page, de 0,75 à 1 : sur un écran moins haut, la page tient quand même sans défiler. */
    private final float[] squeeze = new float[Category.values().length];

    // Camera of the preview, eased towards its targets.
    private final Eased yaw = new Eased(-18);
    private final Eased frame = new Eased(2.0F);
    private final Eased focus = new Eased(0.95F);
    private final Eased pitch = new Eased(0);
    private float headTurn;
    private float headTilt;
    /** Petit mouvement du personnage après un choix (il regarde ce qui change), de 1 à 0. */
    private float gesture;
    private Category gestureOf = Category.BODY;
    // Minecraft puts the cursor in the middle of the screen on opening, often over the
    // character: the head only starts following it once the mouse has really moved.
    private double openMouseX = Double.NaN;
    private double openMouseY;
    private boolean mouseMovedSinceOpen;
    // Animations follow time, not frames, so they run at the same speed at any frame rate.
    private long lastFrame;
    private float step = 1;
    private float time;
    private boolean dragging;
    private double lastDragX;

    // Content scrolling and animations.
    private float scroll;
    private float scrollTarget;
    private float contentHeight;
    private float contentFade = 1;
    private float tabY = -1;
    private final Map<String, Float> hovers = new HashMap<>();
    private Row activeRow;
    private String tooltip;
    private int selectedScar;

    public CharacterCreatorScreen(Appearance appearance, boolean firstTime) {
        super(Component.translatable("caracrea.screen.title"));
        this.original = appearance;
        this.current = appearance;
        this.firstTime = firstTime;
    }

    // ----------------------------------------------------------------- layout

    @Override
    protected void init() {
        Echelle.forcer(this);
        px = 1.0F / (float) minecraft.getWindow().getGuiScale();
        if (preview == null && minecraft.level != null) {
            preview = new PreviewPlayer(minecraft.level, current);
        }
        if (decor == null) {
            decor = new Decor();
        }
        margin = Mth.clamp(Math.round(width * 0.035F), 14, 28);
        barY = height - 46;
        catX = margin;
        welcome = firstTime ? font.split(Ui.tr(TEXT_9, "caracrea.screen.first_time"), CAT_W + 18) : List.of();
        catY = firstTime ? 43 + 10 * welcome.size() : 38;
        catH = Math.min(32, (barY - 8 - catY) / (float) Category.values().length);
        panelW = PANEL_W;
        panelX = width - margin - panelW;
        panelY = 14;
        panelMax = barY - 8 - panelY;
        stageX = catX + CAT_W + 4;
        stageW = panelX - 4 - stageX;
        stageY = 26;
        stageH = barY - stageY;
        stageCX = stageX + stageW / 2F;
        contentX = panelX + 12;
        contentW = panelW - 26;
        contentY = panelY + 7;
        // The Random button keeps one width whatever the category.
        randomW = 0;
        for (Category c : Category.values()) {
            randomW = Math.max(randomW, capsWidth(font, randomLabel(c), TEXT_BOLD, 0.7F) + 30);
        }
        allW = capsWidth(font, tr("caracrea.screen.random_all"), TEXT_BOLD, 0.7F) + 30;
        for (Category c : Category.values()) {
            squeeze[c.ordinal()] = 1;
            float all = 0, images = 0;
            for (Row row : rowsOf(c, true)) {
                all += row.height();
                images += row instanceof ImageRow r ? r.imagesHeight() : 0;
            }
            float over = all + BOTTOM_GAP - (panelMax - (contentY - panelY) - 1);
            if (over > 0 && images > 0) {
                squeeze[c.ordinal()] = Mth.clamp(1 - over / images, 0.75F, 1);
            }
        }
        String wanted = px + " " + height;
        if (thumbnails == null) {
            makeThumbnails(wanted);
        } else {
            // fenêtre agrandie en tirant son bord : une nouvelle taille à chaque image. Celles d'avant s'étirent, et les bonnes
            // ne sont refaites qu'une fois, quand la taille ne bouge plus (voir render)
            thumbnailsDue = wanted.equals(thumbnailsFor) ? null : wanted;
            resizedAt = Util.getMillis();
        }
        setCategory(category, true);
    }

    private void makeThumbnails(String wanted) {
        closeThumbnails();
        thumbnails = new Vignettes(1 / px, new Vignettes.Taille() {
            @Override
            public float largeur(Vue vue) {
                return imageW(vue);
            }

            @Override
            public float hauteur(Vue vue) {
                return imageH(vue);
            }
        });
        thumbnailsFor = wanted;
        thumbnailsDue = null;
    }

    private float imageW(Vue vue) {
        return (contentW - (vue.colonnes - 1) * OPT_GAP) / vue.colonnes;
    }

    private float imageH(Vue vue) {
        for (Category c : Category.values()) {
            for (Trait trait : c.traits) {
                if (trait == vue.trait) {
                    return Mth.floor(vue.hauteur * squeeze[c.ordinal()]);
                }
            }
        }
        return vue.hauteur;
    }

    private void setCategory(Category category, boolean instant) {
        boolean changed = this.category != category;
        this.category = category;
        focus.target = category.focus;
        frame.target = category.frame;
        if (instant) {
            focus.jump();
            frame.jump();
        }
        if (changed) {
            contentFade = 0;
            // chaque page a son angle ; et un personnage tourné de dos revient de face : on choisit un visage en le voyant
            faceFront();
            pitch.target = category.pitch;
        }
        if (changed || instant) {
            scroll = 0;
            scrollTarget = 0;
        }
        rebuild();
    }

    /** Tourne le personnage vers l'angle de la page, par le plus court chemin. */
    private void faceFront() {
        yaw.target = Math.round((yaw.target - category.yaw) / 360F) * 360F + category.yaw;
    }

    /** Les lignes de la page : elles changent avec le choix (la seconde couleur seulement pour un haut qui en a deux). */
    private void rebuild() {
        labelW = 50;
        valueW = 30;
        twoShown = twoColours();
        rows = rowsOf(category, twoShown);
        relayoutContent();
        if (thumbnails != null) {
            thumbnails.montrer(current, category.traits);
        }
    }

    /** {@code two}: with the second colour of the tops. */
    private List<Row> rowsOf(Category category, boolean two) {
        List<Row> rows = new ArrayList<>();
        // Scars first on their page: placing them is the main thing there.
        if (category == Category.DETAILS) {
            rows.add(new ScarRow());
        }
        Trait previous = null;
        for (Trait trait : category.traits) {
            if (trait.kind() == Trait.Kind.SLIDER) {
                // The mouth's width sits under the mouth; other sliders open a section of their own.
                boolean titled = trait != Trait.MOUTH_WIDTH && (previous == null || previous.kind() != Trait.Kind.SLIDER);
                rows.add(new SliderRow(trait, titled));
            } else if (trait.kind() == Trait.Kind.FLAGS) {
                rows.add(new ToggleRow(trait));
            } else if (Catalog.isColor(trait)) {
                if (trait != Trait.SHIRT_COLOR2 || two) {
                    // Alone on its page (skin tone): bigger swatches.
                    rows.add(new SwatchRow(trait, category.traits.length == 1));
                }
            } else {
                rows.add(new ImageRow(trait));
            }
            previous = trait;
        }
        return rows;
    }

    /** Les hauts qui se voient en deux couleurs ({@code LimbPainter}). */
    private boolean twoColours() {
        return switch (Catalog.optionId(current, Trait.SHIRT_STYLE)) {
            case "flannel", "jacket", "striped", "camo" -> true;
            default -> false;
        };
    }

    private void relayoutContent() {
        contentHeight = BOTTOM_GAP;
        for (Row row : rows) {
            contentHeight += row.height();
        }
        scrollTarget = Mth.clamp(scrollTarget, 0, maxScroll());
        if (panelShown < 0) {
            panelShown = panelTarget();
        }
        sizePanel();
    }

    /** Height of the panel for the current content: content, and the border at the bottom. */
    private float panelTarget() {
        return Math.min(panelMax, contentY - panelY + contentHeight + 1);
    }

    private void sizePanel() {
        panelH = Math.round(Math.min(panelShown, panelMax));
        contentH = panelY + panelH - 1 - contentY;
    }

    private float maxScroll() {
        float over = contentHeight - (panelY + panelMax - 1 - contentY);
        return over < 1 ? 0 : over;
    }

    // ------------------------------------------------------------------ state

    private void change(Trait trait, int value) {
        set(current.with(trait, value));
    }

    private void set(Appearance appearance) {
        if (!appearance.equals(current)) {
            if (newStep) {
                newStep = false;
                history.push(current);
                if (history.size() > HISTORY) {
                    history.removeLast();
                }
            }
            show(appearance);
        }
    }

    private void show(Appearance appearance) {
        current = appearance;
        if (preview != null) {
            preview.setAppearance(appearance);
        }
        gesture = 1;
        gestureOf = category;
        if (category == Category.TOP && twoColours() != twoShown) {
            rebuild();
        } else {
            relayoutContent();
            if (thumbnails != null) {
                thumbnails.montrer(current, category.traits);
            }
        }
    }

    /** Le personnage d'avant le dernier changement. */
    private void undo() {
        if (!history.isEmpty()) {
            SonsUi.clic(0.5F);
            show(history.pop());
        }
    }

    /** New random values for the current category only: the rest of the character stays as it is. */
    private void randomizeCategory() {
        randomize(category);
    }

    /** A whole new character of the same body type; placed scars are kept. */
    private void randomizeAll() {
        randomize(null);
    }

    private void randomize(Category c) {
        newStep = true;
        Appearance next = current;
        // un autre personnage à chaque appui, jamais « rien ne se passe »
        for (int i = 0; i < 8 && next.equals(current); i++) {
            next = c == null ? Allures.tout(random, current) : switch (c) {
                case BODY -> Allures.corps(random, current);
                case FACE -> Allures.visage(random, current);
                case EYES -> Allures.yeux(random, current);
                case HAIR -> Allures.cheveux(random, current);
                case TOP -> Allures.haut(random, current);
                case BOTTOM -> Allures.bas(random, current);
                case SHOES -> Allures.chaussures(random, current);
                case DETAILS -> Allures.details(random, current);
            };
        }
        set(next);
        newStep = true;
        if (Math.abs(Mth.wrapDegrees(yaw.target)) > 100) {
            faceFront();                               // tourné de dos : le nouveau venu se montre
        }
    }

    private void confirm() {
        SonsUi.clic(0.8F);
        CaraCreaNetwork.CHANNEL.sendToServer(new SaveAppearance(current));
        close();
    }

    /** Closed by the server, even the first-time creator (it opens again once the player is free). */
    public void forceClose() {
        close();
    }

    private void close() {
        dispose();
        if (minecraft != null) {
            minecraft.setScreen(null);
        }
    }

    private void dispose() {
        if (preview != null) {
            preview.dispose();
            preview = null;
        }
        if (decor != null) {
            decor.fermer();
            decor = null;
        }
        closeThumbnails();
    }

    private void closeThumbnails() {
        if (thumbnails != null) {
            thumbnails.fermer();
            thumbnails = null;
            thumbnailsFor = null;
        }
    }

    @Override
    public void onClose() {
        if (!firstTime) {
            close();
        }
    }

    @Override
    public void removed() {
        dispose();
        Echelle.restaurer();
    }

    @Override
    public boolean shouldCloseOnEsc() {
        return !firstTime;
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void tick() {
        if (preview != null) {
            preview.idleTick();
        }
    }

    // ----------------------------------------------------------------- render

    /** Share of the way to a target covered this frame, for a rate given per 1/60 s. */
    private float ease(float rate) {
        return 1 - (float) Math.pow(1 - rate, step);
    }

    private float hover(String key, boolean hovered) {
        float value = hovers.getOrDefault(key, 0F);
        value += ((hovered ? 1 : 0) - value) * ease(0.35F);
        hovers.put(key, value);
        return value;
    }

    private static boolean inside(double mx, double my, float x, float y, float w, float h) {
        return mx >= x && my >= y && mx < x + w && my < y + h;
    }

    private static String tr(String key, Object... args) {
        return Component.translatable(key, args).getString();
    }

    @Override
    public void render(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        tooltip = null;
        long now = System.nanoTime();
        step = lastFrame == 0 ? 1 : Mth.clamp((now - lastFrame) / 16_666_667F, 0.05F, 6);
        lastFrame = now;
        float dt = step / 60;
        time += dt;
        yaw.update(0.24F, dt);
        pitch.update(0.30F, dt);
        frame.update(0.34F, dt);
        focus.update(0.34F, dt);
        gesture = Math.max(0, gesture - dt / 1.1F);
        scroll += (scrollTarget - scroll) * ease(0.4F);
        contentFade = Math.min(1, contentFade + 0.12F * step);
        panelShown += (panelTarget() - panelShown) * ease(0.35F);
        sizePanel();
        if (decor == null || thumbnails == null) {
            return;                                    // l'écran vient d'être fermé
        }
        if (thumbnailsDue != null && Util.getMillis() - resizedAt >= SETTLED) {
            makeThumbnails(thumbnailsDue);
            thumbnails.montrer(current, category.traits);
        }
        decor.avancer(step);
        thumbnails.recevoir(step);
        grouper(g, () -> {
            renderStage(g, mouseX, mouseY, partialTick);
            renderVeil(g);
            renderHeader(g, mouseX, mouseY);
            renderCategories(g, mouseX, mouseY);
            renderPanel(g, mouseX, mouseY);
            renderBar(g, mouseX, mouseY);
            if (tooltip != null) {
                Ui.tooltip(g, font, List.of(Ui.lit(tooltip, Ui.SMALL)), mouseX, mouseY, SELECT);
            }
        });
    }

    /** Le décor, puis le personnage dedans. */
    private void renderStage(GuiGraphics g, int mouseX, int mouseY, float partialTick) {
        // Fit the framed part of the character to the stage, in height and in width.
        float shown = frame.value;
        float scale = Math.max(12, Math.min((stageH - 8) / shown, (stageW - 16) / Mth.clamp(shown * 0.72F, 0.5F, 1.05F)));
        float full = Math.min((stageH - 8) / 2.0F, (stageW - 16) / 1.05F);
        float middle = stageY + stageH / 2F;
        float feetY = middle + focus.value * scale;
        decor.fond(g, width, height, stageCX, middle, scale / full, focus.value, pitch.value);
        if (feetY < height + scale / 4) {
            decor.ombre(g, stageCX, feetY, scale);
        }
        if (preview != null && CompositeSkins.isPainted(preview.getUUID())) {
            // The character looks at you; the head glances at the mouse only while it is over
            // the stage, a little, and less when the camera is close to the face.
            float turnTarget = 0;
            float tiltTarget = 0;
            if (Double.isNaN(openMouseX)) {
                openMouseX = mouseX;
                openMouseY = mouseY;
            } else if (Math.abs(mouseX - openMouseX) + Math.abs(mouseY - openMouseY) > 6) {
                mouseMovedSinceOpen = true;
            }
            if (mouseMovedSinceOpen && inside(mouseX, mouseY, stageX, stageY, stageW, stageH) && !dragging) {
                float reach = Mth.clamp((shown - 0.6F) / 1.6F, 0.25F, 1);
                float headY = feetY - 1.75F * scale;
                turnTarget = Mth.clamp((float) Math.atan((stageCX - mouseX) / 80F) * 24, -12, 12) * reach;
                tiltTarget = Mth.clamp((float) Math.atan((mouseY - headY) / 80F) * 10, -4, 7) * reach;
            }
            // il regarde ce qui vient de changer, puis revient ; pour les cheveux, il tourne un peu la tête
            float glance = gesture > 0 ? Mth.sin((float) Math.PI * Mth.clamp((1 - gesture) * 1.15F, 0, 1)) : 0;
            switch (gestureOf) {
                case TOP -> tiltTarget += 15 * glance;
                case BOTTOM, SHOES -> tiltTarget += 24 * glance;
                case HAIR -> turnTarget += 16 * Mth.sin((1 - gesture) * 2 * (float) Math.PI) * (gesture > 0 ? 1 : 0);
                default -> {
                }
            }
            headTurn += (turnTarget - headTurn) * ease(0.15F);
            headTilt += (tiltTarget - headTilt) * ease(0.15F);
            // il respire, et son poids passe doucement d'une jambe à l'autre
            float breath = 1 + 0.0032F * Mth.sin(time * 1.55F);
            float bodyYaw = 180 + yaw.value + 0.8F * Mth.sin(time * 0.43F);
            preview.face(bodyYaw, bodyYaw + headTurn + 1.3F * Mth.sin(time * 0.61F + 1), headTilt + 0.7F * Mth.sin(time * 0.52F));
            StudioRender.dessiner(g, preview, stageCX, feetY, scale, breath, pitch.value, partialTick);
        }
        decor.poussieres(g, width, height, stageCX, true);
        // Vu de près, le corps se perd dans l'ombre du bas au lieu d'être coupé net.
        float below = Mth.clamp((feetY - barY) / 60F, 0, 1);
        if (below > 0) {
            gradientV(g, 0, barY - 62, width, barY + 4, a(NIGHT, 0), a(NIGHT, 190 * below));
            rect(g, 0, barY + 4, width, height, a(NIGHT, 190 * below));
        }
    }

    /** Les bords s'assombrissent sous les panneaux et les textes ; le milieu garde toute sa lumière. */
    private void renderVeil(GuiGraphics g) {
        gradientH(g, 0, 0, stageX - 10, height, a(NIGHT, 165), a(NIGHT, 110));
        gradientH(g, stageX - 10, 0, stageX + 46, height, a(NIGHT, 110), a(NIGHT, 0));
        gradientH(g, panelX - 50, 0, panelX + 6, height, a(NIGHT, 0), a(NIGHT, 100));
        gradientH(g, panelX + 6, 0, width, height, a(NIGHT, 100), a(NIGHT, 150));
        coin(g, 0, 0, stageX + 110, 80, a(NIGHT, 170));
        gradientV(g, 0, barY - 26, width, height, a(NIGHT, 0), a(NIGHT, 175));
    }

    private void renderHeader(GuiGraphics g, int mouseX, int mouseY) {
        Ui.titre(g, font, title.getString(), margin, 12);
        if (firstTime) {
            // 18/11 (retour du propriétaire : pas de phrase d'explication) : le mot de bienvenue de la première connexion seulement
            float y = 33;
            for (FormattedCharSequence line : welcome) {
                line(g, font, line, TEXT_9, margin, y, a(LIGHT, 255));
                y += 10;
            }
        } else {
            Ui.croix(g, font, crossX(), CROSS_Y, Ui.surCroix(mouseX, mouseY, crossX(), CROSS_Y));
        }
    }

    /** La croix, dans le coin de l'écran, à côté du panneau. */
    private static final int CROSS_Y = 4;

    private int crossX() {
        return width - Ui.CROIX - 4;
    }

    private void renderCategories(GuiGraphics g, int mouseX, int mouseY) {
        Category[] all = Category.values();
        float h = catH - 3;
        for (int i = 0; i < all.length; i++) {
            float y = catY + i * catH;
            float over = hover("cat" + i, all[i] != category && inside(mouseX, mouseY, catX, y, CAT_W, catH));
            rect(g, catX, y, catX + CAT_W, y + h, a(mix(GLASS, WHITE, 0.09F * over), 196));
            border(g, catX, y, CAT_W, h, px, a(WHITE, 26 + 60 * over));
        }
        // The selection slides from one category to the next.
        float target = catY + category.ordinal() * catH;
        tabY = tabY < 0 ? target : tabY + (target - tabY) * ease(0.3F);
        gradientH(g, catX, tabY, catX + CAT_W, tabY + h, a(SELECT, 225), a(SELECT, 120));
        border(g, catX, tabY, CAT_W, h, px, a(SELECT_EDGE, 220));
        rect(g, catX, tabY, catX + 2, tabY + h, a(SELECT_EDGE, 255));
        // Les couleurs choisies, en pastilles : elles se voient, elles ne se lisent pas.
        thumbnails.commencer(g);
        for (int i = 0; i < all.length; i++) {
            float x = catX + CAT_W - 11, cy = catY + i * catH + h / 2;
            for (int color : colours(all[i])) {
                thumbnails.rond(g, Rond.POINT, Vignettes.DISQUE, x, cy, 1, a(color, 255));
                thumbnails.rond(g, Rond.POINT, Vignettes.BORD, x, cy, 1, a(WHITE, 150));
                x -= 11.5F;
            }
        }
        thumbnails.finir();
        for (int i = 0; i < all.length; i++) {
            Pictos.dessiner(g, all[i].picto, catX + 8, catY + i * catH + h / 2 - 8, 16, a(all[i] == category ? WHITE : OPTION, 255));
        }
        for (int i = 0; i < all.length; i++) {
            text(g, font, all[i].title().getString(), NAME, catX + 32, catY + i * catH + h / 2 - 5.6F, a(WHITE, 255), LEFT);
        }
        for (int i = 0; i < all.length; i++) {
            int room = CAT_W - 38 - (colours(all[i]).length == 0 ? 0 : 6 + 11 * colours(all[i]).length);
            text(g, font, Ui.ellipsis(font, summary(all[i]), TEXT_9, room), TEXT_9, catX + 32, catY + i * catH + h / 2 + 6.4F,
                    a(all[i] == category ? LIGHT : MUTED, 255), LEFT);
        }
    }

    private void renderPanel(GuiGraphics g, int mouseX, int mouseY) {
        Ui.glass(g, panelX, panelY, panelW, panelH, 218);

        boolean inContent = inside(mouseX, mouseY, contentX - 4, contentY, contentW + 8, contentH);
        int mx = inContent ? mouseX : -10000;
        int my = inContent ? mouseY : -10000;
        g.enableScissor(contentX - 6, contentY - 1, contentX + contentW + 6, contentY + contentH);
        float y = contentY - scroll + (1 - contentFade) * 8;
        for (Row row : rows) {
            float h = row.height();
            if (y + h >= contentY && y <= contentY + contentH) {
                row.render(g, contentX, y, mx, my, contentFade);
            }
            y += h;
        }
        g.disableScissor();
        // Fades where the content goes on, and a thin scrollbar.
        float max = maxScroll();
        if (scroll > 1) {
            gradientV(g, panelX + 2, contentY - 1, panelX + panelW - 2, contentY + 8, a(GLASS, 220), a(GLASS, 0));
        }
        if (max > 0) {
            if (scroll < max - 1) {
                gradientV(g, panelX + 2, panelY + panelH - 23, panelX + panelW - 2, panelY + panelH - 2, a(GLASS, 0), a(GLASS, 242));
            }
            float thumbH = Math.max(14, contentH * contentH / contentHeight);
            float thumbY = contentY + (contentH - 4 - thumbH) * scroll / max;
            rect(g, panelX + panelW - 7, contentY, panelX + panelW - 5, contentY + contentH - 4, a(WHITE, 20));
            rect(g, panelX + panelW - 7, thumbY, panelX + panelW - 5, thumbY + thumbH, a(WHITE, 110));
        }
    }

    // ------------------------------------------------------------- bottom bar

    private String randomLabel(Category c) {
        return tr("caracrea.screen.random_category", c.title().getString());
    }

    private float allX() {
        return margin + randomW + 5;
    }

    private float undoX() {
        return allX() + allW + 5;
    }

    private float turnY() {
        return barY + BAR_H / 2;
    }

    /** Distance from the stage centre to the turn buttons, side by side; they step aside for the random buttons in a narrow window. */
    private float turnOffset() {
        return 13;
    }

    private float turnX() {
        return Math.max(stageCX, undoX() + BAR_H + 6 + turnOffset() + 10);
    }

    private float confirmY() {
        return barY + (BAR_H - CONFIRM_H) / 2;
    }

    /** {x, y, w, h} of the "back to my current look" link, or null when there is nothing to undo. */
    private float[] resetRect() {
        if (firstTime || current.equals(original)) {
            return null;
        }
        float w = width(font, tr("caracrea.screen.reset"), TEXT_9);
        return new float[]{panelX + (panelW - w) / 2, barY + BAR_H + 5, w, 13};
    }

    private void renderBar(GuiGraphics g, int mx, int my) {
        // Random: this category, or everything.
        randomButton(g, "rand", margin, randomW, randomLabel(category), mx, my);
        randomButton(g, "randAll", allX(), allW, tr("caracrea.screen.random_all"), mx, my);
        // Retour en arrière, à côté : on essaie sans rien perdre.
        boolean can = !history.isEmpty();
        boolean overUndo = inside(mx, my, undoX(), barY, BAR_H, BAR_H);
        float u = hover("undo", can && overUndo);
        barBack(g, undoX(), BAR_H, u, can ? 1 : 0.45F);
        retour(g, undoX() + BAR_H / 2 + 0.4F, barY + BAR_H / 2 + 0.6F, 4.2F, 1.4F, a(can ? mix(LIGHT, WHITE, u) : FAINT, can ? 255 : 150));
        if (can && overUndo) {
            tooltip = tr("caracrea.screen.undo");
        }

        // Turn buttons under the character.
        turnButton(g, turnX() - turnOffset(), turnY(), true, mx, my);
        turnButton(g, turnX() + turnOffset(), turnY(), false, mx, my);

        // Confirm, under the panel; "back to my current look" when something changed.
        float y = confirmY();
        float h = hover("confirm", inside(mx, my, panelX, y, panelW, CONFIRM_H));
        golden(g, panelX, y, panelW, CONFIRM_H, h, px);
        caps(g, font, tr("caracrea.screen.confirm"), NAME, panelX + panelW / 2F, y + CONFIRM_H / 2, 1.4F, a(ON_GOLD, 255), CENTRE);
        float[] reset = resetRect();
        if (reset != null) {
            boolean hovered = inside(mx, my, reset[0] - 3, reset[1], reset[2] + 6, reset[3]);
            int col = a(hovered ? WHITE : OPTION, 255);
            text(g, font, tr("caracrea.screen.reset"), TEXT_9, reset[0], reset[1] + 6, col, LEFT);
            rect(g, reset[0], reset[1] + 11.5F, reset[0] + reset[2], reset[1] + 11.5F + px, col);
        }
    }

    private void barBack(GuiGraphics g, float x, float w, float h, float force) {
        rect(g, x, barY, x + w, barY + BAR_H, a(mix(GLASS, WHITE, 0.12F * h), 205 * force));
        border(g, x, barY, w, BAR_H, px, a(WHITE, (66 + 90 * h) * force));
    }

    private void randomButton(GuiGraphics g, String key, float x, float w, String label, int mx, int my) {
        float h = hover(key, inside(mx, my, x, barY, w, BAR_H));
        barBack(g, x, w, h, 1);
        float content = 16 + capsWidth(font, label, TEXT_BOLD, 0.7F), cx = x + (w - content) / 2, cy = barY + BAR_H / 2;
        int color = a(mix(LIGHT, WHITE, h), 255);
        Pictos.dessiner(g, "DE", cx - 1, cy - 6, 12, color);
        caps(g, font, label, TEXT_BOLD, cx + 16, cy, 0.7F, color, LEFT);
    }

    private void turnButton(GuiGraphics g, float cx, float cy, boolean left, int mx, int my) {
        float h = hover(left ? "turnL" : "turnR", inside(mx, my, cx - 10, cy - 10, 20, 20));
        disc(g, cx, cy, 10, a(mix(GLASS, WHITE, 0.12F * h), 205));
        ring(g, cx, cy, 10 - px, 10, a(WHITE, 80 + 100 * h));
        chevron(g, cx, cy, 3F, left, 1.3F, a(mix(OPTION, WHITE, h), 255));
    }

    // -------------------------------------------------------------- summaries

    private String name(Trait trait) {
        return valueName(trait, current.get(trait)).getString();
    }

    private String id(Trait trait) {
        return Catalog.id(trait, current.get(trait));
    }

    /** What is chosen in a category, under its name on the left ("Hoodie"); its colours are dots ({@link #colours}). */
    private String summary(Category c) {
        String s = switch (c) {
            case BODY -> name(Trait.SKIN_TONE);
            case FACE -> "none".equals(id(Trait.FACIAL_HAIR)) ? tr("caracrea.summary.no_beard") : name(Trait.FACIAL_HAIR);
            case EYES -> name(Trait.EYE_SHAPE);
            case HAIR -> name(Trait.HAIR_STYLE);
            case TOP -> name(Trait.SHIRT_STYLE);
            case BOTTOM -> name(Trait.PANTS_STYLE);
            case SHOES -> name(Trait.SHOES_STYLE);
            case DETAILS -> {
                int scars = Scar.of(current).size();
                yield scars == 0 ? tr("caracrea.summary.scars.none") : scars == 1 ? tr("caracrea.summary.scars.one")
                        : tr("caracrea.summary.scars.many", scars);
            }
        };
        return s.isEmpty() ? s : Character.toUpperCase(s.charAt(0)) + s.substring(1);
    }

    private static final int[] NONE = {};

    /** The colours chosen in a category, the main one last to the right. */
    private int[] colours(Category c) {
        return switch (c) {
            case BODY -> new int[]{colour(Trait.SKIN_TONE)};
            case EYES -> new int[]{colour(Trait.EYE_COLOR)};
            case HAIR -> "bald".equals(id(Trait.HAIR_STYLE)) ? NONE : new int[]{colour(Trait.HAIR_COLOR)};
            case TOP -> twoColours() ? new int[]{colour(Trait.SHIRT_COLOR2), colour(Trait.SHIRT_COLOR)} : new int[]{colour(Trait.SHIRT_COLOR)};
            case BOTTOM -> new int[]{colour(Trait.PANTS_COLOR)};
            case SHOES -> "barefoot".equals(id(Trait.SHOES_STYLE)) ? NONE : new int[]{colour(Trait.SHOES_COLOR)};
            default -> NONE;
        };
    }

    private int colour(Trait trait) {
        return Catalog.swatch(current, trait).argb();
    }

    // ------------------------------------------------------------------ input

    @Override
    public boolean mouseClicked(double mx, double my, int button) {
        if (button != 0) {
            return super.mouseClicked(mx, my, button);
        }
        newStep = true;
        // Categories.
        for (Category c : Category.values()) {
            if (inside(mx, my, catX, catY + c.ordinal() * catH, CAT_W, catH)) {
                if (c != category) {
                    SonsUi.clic(0.5F);
                    setCategory(c, false);
                }
                return true;
            }
        }
        // Bottom bar.
        if (inside(mx, my, margin, barY, randomW, BAR_H)) {
            SonsUi.clic(0.6F);
            randomizeCategory();
            return true;
        }
        if (inside(mx, my, allX(), barY, allW, BAR_H)) {
            SonsUi.clic(0.6F);
            randomizeAll();
            return true;
        }
        if (inside(mx, my, undoX(), barY, BAR_H, BAR_H)) {
            undo();
            return true;
        }
        if (inside(mx, my, panelX, confirmY(), panelW, CONFIRM_H)) {
            confirm();
            return true;
        }
        if (!firstTime && Ui.surCroix(mx, my, crossX(), CROSS_Y)) {
            close();
            return true;
        }
        float[] reset = resetRect();
        if (reset != null && inside(mx, my, reset[0] - 3, reset[1], reset[2] + 6, reset[3])) {
            SonsUi.clic(0.5F);
            set(original);
            return true;
        }
        // Turn buttons, then drag the character to turn it.
        float ty = turnY();
        if (inside(mx, my, turnX() - turnOffset() - 10, ty - 10, 20, 20)) {
            yaw.target -= 45;
            return true;
        }
        if (inside(mx, my, turnX() + turnOffset() - 10, ty - 10, 20, 20)) {
            yaw.target += 45;
            return true;
        }
        if (inside(mx, my, stageX, 0, stageW, barY)) {
            dragging = true;
            lastDragX = mx;
            return true;
        }
        // Content.
        if (inside(mx, my, contentX - 4, contentY, contentW + 8, contentH)) {
            float y = contentY - scroll;
            for (Row row : rows) {
                float h = row.height();
                if (my >= y && my < y + h) {
                    Appearance before = current;
                    if (row.click(mx, my, contentX, y)) {
                        activeRow = row;
                        if (!before.equals(current)) {
                            SonsUi.clic(0.4F);
                        }
                        return true;
                    }
                    return false;
                }
                y += h;
            }
        }
        return super.mouseClicked(mx, my, button);
    }

    @Override
    public boolean mouseDragged(double mx, double my, int button, double dx, double dy) {
        if (dragging) {
            float delta = (float) (mx - lastDragX) * 1.6F;
            lastDragX = mx;
            yaw.target -= delta;
            yaw.value -= delta;                        // il tourne avec la souris, sans retard
            pitch.target = Mth.clamp(pitch.target + (float) dy * 0.5F, -20, 20);
            pitch.value = pitch.target;
            return true;
        }
        if (activeRow != null) {
            float y = contentY - scroll;
            for (Row row : rows) {
                if (row == activeRow) {
                    row.drag(mx, my, contentX, y);
                    return true;
                }
                y += row.height();
            }
        }
        return super.mouseDragged(mx, my, button, dx, dy);
    }

    @Override
    public boolean mouseReleased(double mx, double my, int button) {
        dragging = false;
        activeRow = null;
        return super.mouseReleased(mx, my, button);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double delta) {
        if (inside(mx, my, stageX, 0, stageW, barY)) {
            frame.target = Mth.clamp(frame.target * (1 - (float) delta * 0.12F), 0.55F, 2.6F);
            // Zoomed in, look at the face; zoomed out, at the whole body.
            focus.target = Mth.lerp(Mth.clamp((2.0F - frame.target) / 1.15F, 0, 1), 0.95F, 1.67F);
            return true;
        }
        if (inside(mx, my, panelX, panelY, panelW, panelH)) {
            scrollTarget = Mth.clamp(scrollTarget - (float) delta * 24, 0, maxScroll());
            return true;
        }
        return super.mouseScrolled(mx, my, delta);
    }

    @Override
    public boolean keyPressed(int key, int scan, int modifiers) {
        if (key == GLFW.GLFW_KEY_ENTER || key == GLFW.GLFW_KEY_KP_ENTER) {
            confirm();
            return true;
        }
        if (key == GLFW.GLFW_KEY_R && (modifiers & GLFW.GLFW_MOD_CONTROL) != 0) {
            randomizeCategory();
            return true;
        }
        if (key == GLFW.GLFW_KEY_Z && (modifiers & GLFW.GLFW_MOD_CONTROL) != 0) {
            undo();
            return true;
        }
        if (key == GLFW.GLFW_KEY_LEFT) {
            yaw.target -= 45;
            return true;
        }
        if (key == GLFW.GLFW_KEY_RIGHT) {
            yaw.target += 45;
            return true;
        }
        if (key == GLFW.GLFW_KEY_UP || key == GLFW.GLFW_KEY_DOWN) {
            Category[] all = Category.values();
            int next = Math.floorMod(category.ordinal() + (key == GLFW.GLFW_KEY_DOWN ? 1 : -1), all.length);
            setCategory(all[next], false);
            return true;
        }
        return super.keyPressed(key, scan, modifiers);
    }

    // ------------------------------------------------------------------- rows

    private Component valueName(Trait trait, int value) {
        String id = Catalog.id(trait, value);
        String key = switch (trait) {
            case SHIRT_COLOR, SHIRT_COLOR2, PANTS_COLOR, SHOES_COLOR -> "caracrea.color." + id;
            default -> "caracrea." + trait.key() + "." + id;
        };
        return Component.translatable(key);
    }

    private static Component traitName(Trait trait) {
        return Component.translatable("caracrea.trait." + trait.key());
    }

    /** Section title: spaced capitals, a hairline, and the current value on the right. */
    private void section(GuiGraphics g, String label, String value, float x, float y, float alpha) {
        section(g, label, value, false, x, y, alpha);
    }

    /** {@code pointed}: the value is the one under the mouse, not the chosen one. */
    private void section(GuiGraphics g, String label, String value, boolean pointed, float x, float y, float alpha) {
        float cy = y + 8.5F;
        float lw = caps(g, font, label, TEXT_BOLD, x, cy, 0.8F, a(MUTED, 255 * alpha), LEFT);
        float right = x + contentW;
        if (value != null) {
            String v = Ui.ellipsis(font, value, BOLD_9, Math.max(20, Math.round(contentW - lw - 20)));
            text(g, font, v, BOLD_9, right, cy, a(pointed ? SELECT_EDGE : WHITE, 255 * alpha), RIGHT);
            right -= width(font, v, BOLD_9) + 5;
        }
        gradientH(g, x + lw + 5, cy, right, cy + px, a(WHITE, 44 * alpha), a(WHITE, value == null ? 0 : 16 * alpha));
    }

    /** Track of a slider line: {start, end}, between the label column and the value column. */
    private float[] track(float x) {
        return new float[]{x + labelW + 8, x + contentW - valueW - 9};
    }

    /** Widens the columns of the sliders for this label and this value. */
    private void columns(String label, String value) {
        labelW = Math.max(labelW, width(font, label, TEXT_9));
        valueW = Math.max(valueW, width(font, value, TEXT_BOLD));
    }

    /** A slider line: label, track filled up to the knob (or from the middle), notches, knob, value on the right. */
    private void slider(GuiGraphics g, float x, float y, String label, String value, int v, int min, int max,
                        boolean fromMiddle, boolean enabled, float hover, float alpha) {
        float cy = y + SLIDER_H / 2;
        text(g, font, label, TEXT_9, x, cy, a(enabled ? LIGHT : FAINT, 255 * alpha), LEFT);
        float[] t = track(x);
        float knob = t[0] + (t[1] - t[0]) * (max > min ? (v - min) / (float) (max - min) : 0);
        slide(g, t[0], t[1], cy, fromMiddle ? (t[0] + t[1]) / 2 : t[0], knob, enabled, alpha);
        int steps = max - min + 1;
        if (steps <= 9) {
            for (int i = 0; i < steps; i++) {
                float sx = t[0] + (t[1] - t[0]) * i / (steps - 1);
                rect(g, sx - 0.33F, cy - 2, sx + 0.33F, cy + 2, a(WHITE, 80 * alpha));
            }
        }
        knob(g, knob, cy, enabled, hover, alpha);
        text(g, font, value, TEXT_BOLD, x + contentW, cy, a(enabled ? WHITE : FAINT, 255 * alpha), RIGHT);
    }

    /** Value of a slider from the mouse position. */
    private int sliderValue(double mx, float x, int min, int max) {
        float[] t = track(x);
        float f = Mth.clamp((float) (mx - t[0]) / (t[1] - t[0]), 0, 1);
        return min + Math.round(f * (max - min));
    }

    /** One block of the panel (heights in canvas pixels, fractions allowed). */
    private abstract class Row {
        abstract float height();

        abstract void render(GuiGraphics g, float x, float y, int mx, int my, float alpha);

        /** Returns true when the click was used (the row then receives drags). */
        abstract boolean click(double mx, double my, float x, float y);

        void drag(double mx, double my, float x, float y) {
        }
    }

    /**
     * Presets as a grid of pictures of the player's own character ({@link Vignettes}), only those that can still be chosen
     * (the retired ones are not shown). The name of the pointed one shows in the title of the section.
     */
    private final class ImageRow extends Row {
        private final Trait trait;
        private final Vue vue;
        private final List<Integer> values = new ArrayList<>();

        ImageRow(Trait trait) {
            this.trait = trait;
            this.vue = Vue.de(trait);
            for (int i = 0; i < Catalog.count(trait); i++) {
                if (Catalog.offered(trait, i)) {
                    values.add(i);
                }
            }
        }

        private int lines() {
            return (values.size() + vue.colonnes - 1) / vue.colonnes;
        }

        float imagesHeight() {
            return lines() * vue.hauteur;
        }

        @Override
        float height() {
            return SECTION + lines() * (imageH(vue) + OPT_GAP) - OPT_GAP;
        }

        private float cellX(float x, int n) {
            return x + n % vue.colonnes * (imageW(vue) + OPT_GAP);
        }

        private float cellY(float y, int n) {
            return y + SECTION + n / vue.colonnes * (imageH(vue) + OPT_GAP);
        }

        private int at(double mx, double my, float x, float y) {
            for (int n = 0; n < values.size(); n++) {
                if (inside(mx, my, cellX(x, n), cellY(y, n), imageW(vue), imageH(vue))) {
                    return n;
                }
            }
            return -1;
        }

        @Override
        void render(GuiGraphics g, float x, float y, int mx, int my, float alpha) {
            int pointed = at(mx, my, x, y);
            section(g, traitName(trait).getString(), pointed < 0 ? name(trait) : valueName(trait, values.get(pointed)).getString(),
                    pointed >= 0 && values.get(pointed) != current.get(trait), x, y, alpha);
            float w = imageW(vue), h = imageH(vue);
            for (int n = 0; n < values.size(); n++) {
                boolean on = current.get(trait) == values.get(n);
                float over = hover(trait.key() + values.get(n), n == pointed && !on);
                imageBack(g, cellX(x, n), cellY(y, n), w, h, on, over, alpha);
            }
            thumbnails.commencer(g);
            for (int n = 0; n < values.size(); n++) {
                float cx = snapX(g, cellX(x, n)), cy = snapY(g, cellY(y, n));
                thumbnails.dessiner(vue, n, cx, cy, cx + w, cy + h, alpha);
            }
            thumbnails.finir();
            for (int n = 0; n < values.size(); n++) {
                boolean on = current.get(trait) == values.get(n);
                imageFrame(g, cellX(x, n), cellY(y, n), w, h, px, on, hover(trait.key() + values.get(n), n == pointed && !on), alpha);
            }
            // une coche sur les grandes vignettes ; sur les petites, elle cacherait ce qu'on compare : le cadre bleu suffit
            for (int n = 0; h >= 30 && n < values.size(); n++) {
                if (current.get(trait) == values.get(n)) {
                    float bx = cellX(x, n) + w - 6.5F, by = cellY(y, n) + 6.5F;
                    disc(g, bx, by, 4.6F, a(SELECT, 255 * alpha));
                    Pictos.dessiner(g, "COCHE", bx - 3, by - 3, 6, a(WHITE, 255 * alpha));
                }
            }
        }

        @Override
        boolean click(double mx, double my, float x, float y) {
            int n = at(mx, my, x, y);
            if (n < 0) {
                return false;
            }
            change(trait, values.get(n));
            return true;
        }
    }

    /** Colour swatches. */
    private final class SwatchRow extends Row {
        private final Trait trait;
        private final Rond rond;
        /** Diameter, how many per line (from one edge of the panel to the other), and the distance between two centres. */
        private final float size;
        private final int perLine;
        private final float step;

        SwatchRow(Trait trait, boolean big) {
            this.trait = trait;
            rond = big ? Rond.GRAND : Rond.PETIT;
            size = rond.diametre;
            perLine = big ? 6 : 10;
            step = (contentW - size) / (perLine - 1);
        }

        /** Between two lines: closer than two neighbours when the swatches are big. */
        private float lineStep() {
            return Math.min(step, size + 7);
        }

        private int at(double mx, double my, float x, float y) {
            for (int i = 0; i < Catalog.count(trait); i++) {
                float cx = x + size / 2 + (i % perLine) * step;
                float cy = y + SECTION + size / 2 + (i / perLine) * lineStep();
                if (inside(mx, my, cx - size / 2 - 1.5F, cy - size / 2 - 1.5F, size + 3, size + 3)) {
                    return i;
                }
            }
            return -1;
        }

        @Override
        float height() {
            int lines = (Catalog.count(trait) + perLine - 1) / perLine;
            return SECTION + (lines - 1) * lineStep() + size + 4;
        }

        private int color(int index) {
            if (trait == Trait.LIP_COLOR && index == 0) {
                int skin = Catalog.swatch(current, Trait.SKIN_TONE).argb();
                return Colors.tint(Colors.shade(skin, 0.86F), Colors.rgb(190, 90, 100), 0.3F);
            }
            return Catalog.palette(trait).get(index).argb();
        }

        @Override
        void render(GuiGraphics g, float x, float y, int mx, int my, float alpha) {
            List<Swatch> palette = Catalog.palette(trait);
            int selected = current.get(trait);
            int pointed = at(mx, my, x, y);
            section(g, traitName(trait).getString(), pointed < 0 ? name(trait) : valueName(trait, pointed).getString(), pointed >= 0 && pointed != selected, x, y, alpha);
            thumbnails.commencer(g);
            for (int i = 0; i < palette.size(); i++) {
                float cx = x + size / 2 + (i % perLine) * step;
                float cy = y + SECTION + size / 2 + (i / perLine) * lineStep();
                float h = hover(trait.key() + "s" + i, i == pointed);
                float big = h < 0.01F ? 1 : 1 + 0.09F * h;
                thumbnails.rond(g, rond, Vignettes.DISQUE, cx, cy + 0.67F, big, a(0, 90 * alpha));
                thumbnails.rond(g, rond, Vignettes.DISQUE, cx, cy, big, a(color(i), 255 * alpha));
                thumbnails.rond(g, rond, Vignettes.BORD, cx, cy, big, a(WHITE, 48 * alpha));
                if (i == selected) {
                    thumbnails.rond(g, rond, Vignettes.ANNEAU, cx, cy, 1, a(WHITE, 255 * alpha));
                }
            }
            thumbnails.finir();
        }

        @Override
        boolean click(double mx, double my, float x, float y) {
            int i = at(mx, my, x, y);
            if (i < 0) {
                return false;
            }
            change(trait, i);
            return true;
        }
    }

    /** Five-step slider, with a word for each step ("Medium"); the first of a group opens a section. */
    private final class SliderRow extends Row {
        private final Trait trait;
        private final boolean titled;

        SliderRow(Trait trait, boolean titled) {
            this.trait = trait;
            this.titled = titled;
            for (int i = 0; i < Trait.SLIDER_STEPS; i++) {
                columns(traitName(trait).getString(), word(i));
            }
        }

        private String word(int value) {
            return tr("caracrea.slider." + trait.key() + "." + value);
        }

        private float top() {
            return titled ? SECTION - 3 : 3;
        }

        @Override
        float height() {
            return top() + SLIDER_H;
        }

        @Override
        void render(GuiGraphics g, float x, float y, int mx, int my, float alpha) {
            if (titled) {
                section(g, tr("caracrea.section.tuning"), null, x, y, alpha);
            }
            int value = current.get(trait);
            boolean hovered = inside(mx, my, x, y + top(), contentW, SLIDER_H) || activeRow == this;
            slider(g, x, y + top(), traitName(trait).getString(), word(value), value, 0, Trait.SLIDER_STEPS - 1, false, true,
                    hover(trait.key() + "k", hovered), alpha);
        }

        @Override
        boolean click(double mx, double my, float x, float y) {
            if (!inside(mx, my, x, y + top(), contentW, SLIDER_H)) {
                return false;
            }
            drag(mx, my, x, y);
            return true;
        }

        @Override
        void drag(double mx, double my, float x, float y) {
            change(trait, sliderValue(mx, x, 0, Trait.SLIDER_STEPS - 1));
        }
    }

    /** On/off options with a box (marks), two per line. The old fixed face scars are replaced by placed scars. */
    private final class ToggleRow extends Row {
        private final Trait trait;
        private final List<Integer> bits = new ArrayList<>();

        ToggleRow(Trait trait) {
            this.trait = trait;
            List<Option> options = Catalog.options(trait);
            for (int i = 0; i < options.size(); i++) {
                if (!options.get(i).id().startsWith("scar")) {
                    bits.add(i);
                }
            }
        }

        private String label(int bit) {
            return tr("caracrea.marks." + Catalog.options(trait).get(bit).id());
        }

        private float cellW() {
            return (contentW - OPT_GAP) / 2;
        }

        @Override
        float height() {
            int lines = (bits.size() + 1) / 2;
            return SECTION + lines * (OPT_H + OPT_GAP) - OPT_GAP;
        }

        @Override
        void render(GuiGraphics g, float x, float y, int mx, int my, float alpha) {
            section(g, traitName(trait).getString(), null, x, y, alpha);
            float cw = cellW();
            for (int n = 0; n < bits.size(); n++) {
                int bit = bits.get(n);
                float cx = x + (n % 2) * (cw + OPT_GAP);
                float cy = y + SECTION + (n / 2) * (OPT_H + OPT_GAP);
                boolean on = current.hasMark(1 << bit);
                boolean hovered = inside(mx, my, cx, cy, cw, OPT_H);
                float h = hover("mark" + bit, hovered && !on);
                optionBack(g, cx, cy, cw, OPT_H, px, on, h, alpha);
                float bx = cx + 5, by = cy + OPT_H / 2 - 4;
                rect(g, bx, by, bx + 8, by + 8, on ? a(WHITE, 255 * alpha) : a(0, 60 * alpha));
                border(g, bx, by, 8, 8, px, a(WHITE, (on ? 255 : 120) * alpha));
                if (on) {
                    Pictos.dessiner(g, "COCHE", bx, by, 8, a(0x2A5FC0, 255 * alpha));
                }
                String s = label(bit);
                ResourceLocation f = width(font, s, on ? BOLD_9 : TEXT_9) <= cw - 20 ? on ? BOLD_9 : TEXT_9 : on ? TEXT_BOLD : TEXT;
                String shown = Ui.ellipsis(font, s, f, Math.round(cw - 20));
                text(g, font, shown, f, cx + 17, cy + OPT_H / 2, a(on ? WHITE : mix(OPTION, WHITE, h), 255 * alpha), LEFT);
                if (hovered && !shown.equals(s)) {
                    tooltip = s;
                }
            }
        }

        @Override
        boolean click(double mx, double my, float x, float y) {
            float cw = cellW();
            for (int n = 0; n < bits.size(); n++) {
                if (inside(mx, my, x + (n % 2) * (cw + OPT_GAP), y + SECTION + (n / 2) * (OPT_H + OPT_GAP), cw, OPT_H)) {
                    int bit = bits.get(n);
                    set(current.withMark(1 << bit, !current.hasMark(1 << bit)));
                    return true;
                }
            }
            return false;
        }
    }

    /**
     * Scars: three slots, a front and a back silhouette to click (or drag on) where the selected scar goes, then its
     * size, bend and orientation. A change that would bring two scars too close together is refused (see Scar).
     */
    private final class ScarRow extends Row {
        /** How long the "too close" warning stays, in milliseconds. */
        private static final long WARNING_MS = 2500;
        private static final float GAP = 26;
        private static final float LINE = 9;
        /** The three settings of the selected scar: trait field, first and last value. */
        private static final int[][] SETTINGS = {{Scar.SIZE, 1, Scar.SIZES}, {Scar.BEND, 0, 2 * Scar.BENDS}, {Scar.ANGLE, 0, Scar.ANGLES - 1}};
        private static final String[] SETTING_KEYS = {"caracrea.scar.size", "caracrea.scar.bend", "caracrea.scar.angle"};
        /** What the mouse drags: -1 nothing, 0 the scar on a silhouette, 1 + i the slider i. */
        private int dragging = -1;
        private long refusedAt;
        private boolean warned;

        ScarRow() {
            for (int i = 0; i < SETTINGS.length; i++) {
                for (int v = SETTINGS[i][1]; v <= SETTINGS[i][2]; v++) {
                    columns(tr(SETTING_KEYS[i]), settingValue(i, v));
                }
            }
        }

        /** Pixel size of one model unit on the silhouettes: the whole page fits without scrolling while there is no scar. */
        private int unit() {
            return 3;
        }

        private float mapTop(float y) {
            return y + SECTION + OPT_H + 7;
        }

        private float slidersTop(float y) {
            return mapTop(y) + unit() * 32 + 14;
        }

        private float hintTop(float y) {
            return slidersTop(y) + (placed() ? 3 * SLIDER_H + 4 : 0);
        }

        /** The selected scar is on the body: its settings show. */
        private boolean placed() {
            return current.get(Scar.traits(selectedScar)[Scar.ZONE]) != 0;
        }

        private boolean warning() {
            return System.currentTimeMillis() - refusedAt < WARNING_MS;
        }

        private float removeW() {
            return capsWidth(font, tr("caracrea.scar.remove"), TEXT_BOLD, 0.6F) + 14;
        }

        private List<FormattedCharSequence> lines(String key) {
            return font.split(Ui.tr(TEXT, key), Math.round(contentW - removeW() - 6));
        }

        private float hintH() {
            return Math.max(warning() ? lines("caracrea.scar.too_close").size() * LINE : 0, placed() ? SLIDER_H : 0);
        }

        @Override
        float height() {
            return hintTop(0) + hintH() + 2;
        }

        /** Shown value of setting {@code i}: "5 / 7", "Slight", "45°". */
        private String settingValue(int i, int value) {
            return switch (SETTINGS[i][0]) {
                case Scar.SIZE -> value + " / " + Scar.SIZES;
                case Scar.BEND -> {
                    int d = Math.abs(value - Scar.BENDS);
                    yield tr(d == 0 ? "caracrea.scar.bend.none" : d <= Scar.BENDS / 2 ? "caracrea.scar.bend.light" : "caracrea.scar.bend.strong");
                }
                default -> Math.round(value * 180F / Scar.ANGLES) + "°";
            };
        }

        /** {x, y, w, h} of a body part on a silhouette; view 0 = front, 1 = back. */
        private float[] partRect(Scar.Part part, int view, float ox, float oy, int u) {
            int arm = current.bodyType().slim() ? 3 : 4;
            boolean back = view == 1;
            return switch (part) {
                case HEAD -> new float[]{ox + 4 * u, oy, 8 * u, 8 * u};
                case BODY -> new float[]{ox + 4 * u, oy + 8 * u, 8 * u, 12 * u};
                case RIGHT_ARM -> new float[]{back ? ox + 12 * u : ox + (4 - arm) * u, oy + 8 * u, arm * u, 12 * u};
                case LEFT_ARM -> new float[]{back ? ox + (4 - arm) * u : ox + 12 * u, oy + 8 * u, arm * u, 12 * u};
                case RIGHT_LEG -> new float[]{back ? ox + 8 * u : ox + 4 * u, oy + 20 * u, 4 * u, 12 * u};
                case LEFT_LEG -> new float[]{back ? ox + 4 * u : ox + 8 * u, oy + 20 * u, 4 * u, 12 * u};
            };
        }

        /** Left edge of each silhouette. */
        private float[] mapOrigins(float x) {
            float total = 16 * unit() * 2 + GAP;
            float start = x + (contentW - total) / 2;
            return new float[]{start, start + 16 * unit() + GAP};
        }

        /** The selected scar, brought to the 1.3.0 settings if it was saved before (straight, nearest size and angle). */
        private Appearance modern(Appearance a) {
            Trait[] t = Scar.traits(selectedScar);
            Scar scar = Scar.get(a, selectedScar);
            if (scar == null || a.get(t[Scar.SIZE]) != 0) {
                return a;
            }
            int size = Math.round((scar.length() - Scar.MIN_LENGTH) / (Scar.MAX_LENGTH - Scar.MIN_LENGTH) * (Scar.SIZES - 1)) + 1;
            int angle = Math.round(scar.angle() / (float) Math.PI * Scar.ANGLES) % Scar.ANGLES;
            return a.with(t[Scar.ANGLE], angle).with(t[Scar.SIZE], size).with(t[Scar.BEND], Scar.BENDS);
        }

        /** Applies a change unless two scars would come too close; then the warning shows instead. */
        private void tryApply(Appearance next) {
            if (Scar.valid(next)) {
                set(next);
            } else {
                refusedAt = System.currentTimeMillis();
            }
        }

        @Override
        void render(GuiGraphics g, float x, float y, int mx, int my, float alpha) {
            int used = Scar.of(current).size();
            section(g, tr("caracrea.scar.title"), tr("caracrea.scar.count", used, Scar.COUNT), x, y, alpha);
            // Slots.
            float tw = (contentW - 2 * OPT_GAP) / 3;
            for (int i = 0; i < Scar.COUNT; i++) {
                float tx = x + i * (tw + OPT_GAP), ty = y + SECTION;
                boolean on = i == selectedScar;
                boolean placed = current.get(Scar.traits(i)[Scar.ZONE]) != 0;
                float h = hover("scarTab" + i, !on && inside(mx, my, tx, ty, tw, OPT_H));
                optionBack(g, tx, ty, tw, OPT_H, px, on, h, alpha);
                String name = tr("caracrea.scar.slot", i + 1);
                ResourceLocation f = width(font, name, on ? BOLD_9 : TEXT_9) + 10 <= tw ? on ? BOLD_9 : TEXT_9 : on ? TEXT_BOLD : TEXT;
                float nw = width(font, name, f), lx = tx + (tw - nw - 6) / 2 + 6;
                disc(g, lx - 4, ty + OPT_H / 2, 1.6F, a(placed ? DANGER : WHITE, (placed ? 255 : 90) * alpha));
                text(g, font, name, f, lx, ty + OPT_H / 2, a(on ? WHITE : mix(OPTION, WHITE, h), 255 * alpha), LEFT);
            }
            // Silhouettes.
            int u = unit();
            float top = mapTop(y);
            float[] origins = mapOrigins(x);
            int skin = Catalog.swatch(current, Trait.SKIN_TONE).argb();
            for (int view = 0; view < 2; view++) {
                String caption = tr(view == 0 ? "caracrea.scar.front" : "caracrea.scar.back");
                caps(g, font, caption, TEXT_BOLD, origins[view] + 8 * u, top + 32 * u + 7, 0.5F, a(MUTED, 255 * alpha), CENTRE);
                for (Scar.Part part : Scar.Part.values()) {
                    float[] r = partRect(part, view, origins[view], top, u);
                    boolean hovered = inside(mx, my, r[0], r[1], r[2], r[3]);
                    rect(g, r[0], r[1], r[0] + r[2], r[1] + r[3], a(hovered ? Colors.lighten(skin, 0.12F) : skin, 255 * alpha));
                    border(g, r[0], r[1], r[2], r[3], px, a(0, 46 * alpha));
                }
                // Eyes on the front head, so front and back are easy to tell apart.
                if (view == 0) {
                    float[] head = partRect(Scar.Part.HEAD, 0, origins[0], top, u);
                    float e = u * 0.78F;
                    rect(g, head[0] + 1.5F * u, head[1] + 3.6F * u, head[0] + 1.5F * u + e, head[1] + 3.6F * u + e, a(0x2B2B2B, 255 * alpha));
                    rect(g, head[0] + 5.6F * u, head[1] + 3.6F * u, head[0] + 5.6F * u + e, head[1] + 3.6F * u + e, a(0x2B2B2B, 255 * alpha));
                }
            }
            // Scars on the silhouettes, as they are drawn on the body; a dotted circle marks the selected one.
            for (int i = 0; i < Scar.COUNT; i++) {
                Scar scar = Scar.get(current, i);
                if (scar == null) {
                    continue;
                }
                int view = scar.zone().back ? 1 : 0;
                float[] r = partRect(scar.zone().part, view, origins[view], top, u);
                float[] cube = Scar.cube(scar.zone().part, current.bodyType());
                float[] p = scar.stroke(current.bodyType());
                boolean selected = i == selectedScar;
                int color = a(selected ? 0xFF4A3D : SCAR, 255 * alpha);
                float t = selected ? 1.33F : 0.67F;
                for (int k = 0; k + 3 < p.length; k += 2) {
                    float x0 = onMapX(p[k], cube, r, scar.zone().back), y0 = onMapY(p[k + 1], cube, r);
                    stroke(g, x0, y0, onMapX(p[k + 2], cube, r, scar.zone().back), onMapY(p[k + 3], cube, r), t, color);
                    disc(g, x0, y0, t / 2, color);
                }
                if (selected && p.length >= 2) {
                    int m = (p.length / 2) / 2 * 2;
                    dashedRing(g, onMapX(p[m], cube, r, scar.zone().back), onMapY(p[m + 1], cube, r), 5.5F, 1, 12, a(SELECT, 255 * alpha));
                }
            }
            // Settings of the selected scar.
            Appearance shown = modern(current);
            Trait[] t = Scar.traits(selectedScar);
            boolean placed = placed();
            for (int i = 0; placed && i < SETTINGS.length; i++) {
                float sy = slidersTop(y) + i * SLIDER_H;
                int value = shown.get(t[SETTINGS[i][0]]);
                boolean hovered = inside(mx, my, x, sy, contentW, SLIDER_H) || dragging == 1 + i;
                slider(g, x, sy, tr(SETTING_KEYS[i]), settingValue(i, value), value, SETTINGS[i][1], SETTINGS[i][2],
                        SETTINGS[i][0] == Scar.BEND, true, hover("scarSet" + i, hovered), alpha);
            }
            // Remove, and the "too close" warning when a change was refused.
            float hy = hintTop(y);
            float rowH = hintH();
            if (placed) {
                float bw = removeW();
                float bx = x + contentW - bw;
                float by = hy + (rowH - SLIDER_H) / 2;
                float h = hover("scarRemove", inside(mx, my, bx, by, bw, SLIDER_H));
                rect(g, bx, by, bx + bw, by + SLIDER_H, a(DANGER, (24 + 30 * h) * alpha));
                border(g, bx, by, bw, SLIDER_H, px, a(DANGER, (130 + 110 * h) * alpha));
                caps(g, font, tr("caracrea.scar.remove"), TEXT_BOLD, bx + bw / 2, by + SLIDER_H / 2, 0.6F, a(mix(0xFFB0AB, WHITE, h), 255 * alpha), CENTRE);
            }
            boolean warning = warning();
            if (warned != warning) {
                warned = warning;
                relayoutContent();                     // la page fait de la place à l'avertissement, puis la reprend
            }
            List<FormattedCharSequence> hint = warning ? lines("caracrea.scar.too_close") : List.of();
            float ly = hy + (rowH - hint.size() * LINE) / 2 + LINE / 2 - 2.7F;
            int color = a(DANGER, 255 * alpha);
            if (color >>> 24 >= 4) {
                for (FormattedCharSequence line : hint) {
                    g.pose().pushPose();
                    g.pose().translate(x, ly, 0);
                    g.drawString(font, line, 0, 0, color, false);
                    g.pose().popPose();
                    ly += LINE;
                }
            }
        }

        /** Silhouette x of a bone-space x on a face (seen from behind on the back view). */
        private float onMapX(float bx, float[] cube, float[] r, boolean back) {
            float t = (bx - cube[0]) / cube[3];
            return r[0] + (back ? 1 - t : t) * r[2];
        }

        private float onMapY(float by, float[] cube, float[] r) {
            return r[1] + (by - cube[1]) / cube[4] * r[3];
        }

        @Override
        boolean click(double mx, double my, float x, float y) {
            dragging = -1;
            float tw = (contentW - 2 * OPT_GAP) / 3;
            for (int i = 0; i < Scar.COUNT; i++) {
                if (inside(mx, my, x + i * (tw + OPT_GAP), y + SECTION, tw, OPT_H)) {
                    selectedScar = i;
                    relayoutContent();
                    return true;
                }
            }
            if (place(mx, my, x, y, true)) {
                dragging = 0;
                return true;
            }
            Trait[] t = Scar.traits(selectedScar);
            if (current.get(t[Scar.ZONE]) == 0) {
                return false;
            }
            for (int i = 0; i < SETTINGS.length; i++) {
                if (inside(mx, my, x, slidersTop(y) + i * SLIDER_H, contentW, SLIDER_H)) {
                    dragging = 1 + i;
                    drag(mx, my, x, y);
                    return true;
                }
            }
            float bw = removeW();
            if (inside(mx, my, x + contentW - bw, hintTop(y) + (hintH() - SLIDER_H) / 2, bw, SLIDER_H)) {
                Appearance next = current;
                for (Trait trait : t) {
                    next = next.with(trait, 0);
                }
                set(next);
                return true;
            }
            return false;
        }

        @Override
        void drag(double mx, double my, float x, float y) {
            if (dragging == 0) {
                place(mx, my, x, y, false);
            } else if (dragging > 0) {
                int i = dragging - 1;
                int value = sliderValue(mx, x, SETTINGS[i][1], SETTINGS[i][2]);
                Trait trait = Scar.traits(selectedScar)[SETTINGS[i][0]];
                Appearance next = modern(current);
                if (next.get(trait) != value || next != current) {
                    tryApply(next.with(trait, value));
                }
            }
        }

        /**
         * Puts the selected scar where the mouse is on a silhouette (a new scar starts small, straight and slanted).
         * Returns false when the mouse is not over the body. {@code turn}: also turn the character to that side.
         */
        private boolean place(double mx, double my, float x, float y, boolean turn) {
            Trait[] t = Scar.traits(selectedScar);
            int u = unit();
            float top = mapTop(y);
            float[] origins = mapOrigins(x);
            for (int view = 0; view < 2; view++) {
                for (Scar.Part part : Scar.Part.values()) {
                    float[] r = partRect(part, view, origins[view], top, u);
                    if (!inside(mx, my, r[0], r[1], r[2], r[3])) {
                        continue;
                    }
                    int gx = Mth.clamp((int) ((mx - r[0]) / r[2] * Scar.POSITIONS), 0, Scar.POSITIONS - 1);
                    int gy = Mth.clamp((int) ((my - r[1]) / r[3] * Scar.POSITIONS), 0, Scar.POSITIONS - 1);
                    Appearance next = modern(current).with(t[Scar.ZONE], Scar.Zone.of(part, view == 1).ordinal() + 1)
                            .with(t[Scar.X], gx).with(t[Scar.Y], gy);
                    if (current.get(t[Scar.ZONE]) == 0) {
                        next = next.with(t[Scar.ANGLE], Scar.ANGLES / 6).with(t[Scar.SIZE], 3).with(t[Scar.BEND], Scar.BENDS);
                    }
                    tryApply(next);
                    if (turn) {
                        // Show the side where the scar went.
                        float facing = view == 1 ? 180 : 0;
                        yaw.target = facing + Math.round((yaw.target - facing) / 360F) * 360F;
                    }
                    return true;
                }
            }
            return false;
        }
    }
}
