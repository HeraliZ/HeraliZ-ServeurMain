package fr.heraliz.casino.client.screen;

import fr.heraliz.casino.block.MachineBlockEntity;
import fr.heraliz.casino.block.entity.RoundBlockEntity;
import fr.heraliz.casino.client.Views;
import fr.heraliz.casino.client.camera.CasinoCamera;
import fr.heraliz.casino.client.render.HotspotHighlight;
import fr.heraliz.casino.client.render.MachineRenderer;
import fr.heraliz.casino.client.render.scene.Designs;
import fr.heraliz.casino.client.render.scene.Hotspots;
import fr.heraliz.casino.client.render.scene.MachineDesign;
import fr.heraliz.casino.client.render.scene.Scene;
import fr.heraliz.casino.registry.Snd;
import fr.heraliz.casino.client.WinOverlay;
import fr.heraliz.casino.client.render.scene.UiAtlas;
import fr.heraliz.casino.client.screen.kit.Echelle;
import fr.heraliz.casino.client.screen.kit.Ui;
import fr.heraliz.casino.client.screen.ui.Pinceau;
import fr.heraliz.casino.client.screen.ui.Police;
import fr.heraliz.casino.client.screen.ui.UiButton;
import fr.heraliz.casino.client.screen.ui.UiIcons;
import fr.heraliz.casino.config.CasinoConfig;
import fr.heraliz.casino.config.ClientConfig;
import fr.heraliz.casino.economy.Chips;
import fr.heraliz.casino.machine.MachineType;
import fr.heraliz.casino.net.ActionPacket;
import fr.heraliz.casino.net.CasinoNet;
import fr.heraliz.casino.registry.ModRegistry;
import fr.heraliz.grades.client.boutique.Trace;
import fr.heraliz.noyau.client.kit.Anim;
import fr.heraliz.noyau.client.kit.Formes;
import com.mojang.blaze3d.systems.RenderSystem;
import net.minecraft.ChatFormatting;
import net.minecraft.Util;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.EditBox;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.client.resources.sounds.SimpleSoundInstance;
import net.minecraft.network.chat.Component;
import net.minecraft.network.chat.TextColor;
import net.minecraft.network.chat.contents.TranslatableContents;
import net.minecraft.sounds.SoundEvents;
import org.lwjgl.glfw.GLFW;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.EnumMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;
import java.util.UUID;
import java.util.regex.Pattern;

/**
 * Ecran de jeu : la camera se place sur la machine (plan cinematique) et une barre de verre en bas de l'ecran contient le
 * strict necessaire (reglages, mise, choix du jeu, action, fermer). On peut aussi cliquer directement dans la scene 3D
 * (cases du tapis, dalles, cartes...) : la zone survolee s'illumine.
 * <p>24/12 (« le rendu du casino visuel des machines quand on joue ») : barre, solde, messages, bulles, regles et volume dans
 * le style des autres ecrans (verre, DM Sans nette, or pour l'action du moment) ; echelle d'interface forcee comme eux
 * ({@link Echelle}). Les textes qui changent sont prepares a chaque tick, pas a chaque image. Maquettes :
 * {@code maquettes/casino_24dec/}.
 */
public abstract class MachineScreen<T extends MachineBlockEntity> extends Screen {
    public static final int GOLD = Pinceau.OR, CREAM = Pinceau.TEXTE, GREY = Pinceau.GRIS, RED = Pinceau.ROUGE, GREEN = Pinceau.VERT, BLUE = Pinceau.BLEU;
    private static final Map<MachineType, Long> LAST_BET = new EnumMap<>(MachineType.class);
    /** Zoom choisi sur chaque machine (retrouve en revenant jouer). */
    private static final Map<MachineType, Boolean> LAST_ZOOM = new EnumMap<>(MachineType.class);
    /** Barre : hauteur, marge du bas, marge des bords ; bande d'etat : hauteur, ecart avec la barre. */
    protected static final int DOCK_H = 38, BAS = 7, PAD = 9, ETAT_H = 15, ECART = 3;
    /** Rangee des reglages (sous les etiquettes), hauteur du bouton d'action, cote des icones, boutons de la mise. */
    private static final int RANG_Y = 14, RANG_H = 19, ACTION_H = 28, ICONE = 20, PAS_W = 19;
    /** Panneau du volume : largeur, hauteur, et ou commence la jauge (depuis le bord gauche du panneau). */
    private static final int VOL_W = 190, VOL_H = 46, VOL_TRACK_X = 74, VOL_TRACK_W = 78;

    protected final T be;
    protected long bet;
    /** Ouvert automatiquement au depart d'un tour ou le joueur a mise : se referme seul a la fin. */
    protected boolean watch;
    private boolean infoOpen;

    /** Vrai quand le panneau « i » est ouvert en haut a gauche : rien d'autre ne s'y dessine. */
    protected boolean infoOuvert() {
        return infoOpen;
    }

    @Nullable
    private Component notice;
    private long noticeUntil;
    /** Bande d'etat preparee a chaque tick : texte, couleur, depuis quand elle dit ça. */
    private String etat = "", etatBrut = "";
    private int etatCouleur = CREAM;
    private long etatDepuis;
    /** Echeance suivie par la barre de temps de la bande : tick de fin, duree totale. */
    private long echeanceVue;
    private float echeanceDuree;
    /** Solde : vrai montant (relu a chaque tick), montant affiche qui le rejoint en douceur, dernier ecart et son instant. */
    private long solde = -1, ecart, ecartA;
    private double soldeVu = -1;
    private long soldeEcrit = Long.MIN_VALUE;
    private String soldeTexte = "";
    /** Il s'efface en douceur quand il cacherait le jeu ({@link #showBalance}), de 0 a 1. */
    private float soldeVisible = 1;
    private final Anim.Horloge horloge = new Anim.Horloge();
    private float dt;
    /** Panneau des regles, prepare a l'ouverture. */
    @Nullable
    private PanneauRegles regles;
    protected final Hotspots hotspots = new Hotspots();
    /** Zone 3D survolee (identifiant), -1 sinon. */
    protected int hover = -1;
    @Nullable
    protected EditBox betBox;
    private int layout = Integer.MIN_VALUE;
    private final List<UiButton> dockButtons = new ArrayList<>();
    private UiButton infoButton, volumeButton, zoomButton;
    /** Panneau du volume ouvert ; jauge tiree a la souris (0 musique, 1 bruitages, -1 aucune). */
    private boolean volumeOpen;
    private int volumeDrag = -1;
    protected int dockX, dockY, dockW;
    private int betX = -1, betW;
    /** Etiquettes au-dessus des reglages et filets entre les groupes de la barre. */
    private final List<Etiquette> etiquettes = new ArrayList<>();
    private final List<Integer> filets = new ArrayList<>();
    /** Barre remontee depuis (ms) : elle entre en douceur. */
    private long dockDepuis;
    private float lastPartial;
    /** Dock affiche ; il se range quand l'ecran de la machine prend toute la vue (zoom, intro) et revient sous la souris. */
    private boolean dockShown = true;

    protected MachineScreen(T be) {
        super(be.type.displayName());
        this.be = be;
        this.bet = LAST_BET.getOrDefault(be.type, minBet());
    }

    /** Machine sur laquelle joue cet ecran. */
    public MachineBlockEntity machine() {
        return be;
    }

    // =================================================================== a definir par chaque machine
    /** Remplit le dock (entre le "i" et la croix). Appele a nouveau quand layoutKey() change. */
    protected abstract void dock(Dock d);

    /** Etat qui change la composition du dock (ex. mise / main en cours). */
    protected int layoutKey() {
        return 0;
    }

    /** Plan de camera demande au modele. */
    protected int cameraMode() {
        return MachineDesign.CAM_MENU;
    }

    /** Ligne d'etat au-dessus du dock. */
    @Nullable
    protected Component status() {
        return null;
    }

    protected int statusColor() {
        return CREAM;
    }

    /** Zone 3D cliquable en ce moment ? */
    protected boolean hotspotEnabled(int id) {
        return false;
    }

    protected void onHotspot(int id) {
    }

    @Nullable
    protected Component hotspotTip(int id) {
        return null;
    }

    protected int hotspotColor(int id) {
        return 0xFFD36A;
    }

    /** L'aide de ce bouton s'ecrit dans une bulle (sinon l'ecran la montre lui-meme). */
    protected boolean bulleDe(UiButton b) {
        return true;
    }

    /** Bulle des zones du jeu au-dessus de la barre plutot que sous la souris (cases serrees : elle cacherait les voisines). */
    protected boolean bulleEnBas() {
        return false;
    }

    /** Lignes supplementaires de l'explication (gains...). */
    protected List<Component> infoExtra() {
        return List.of();
    }

    /** Action principale (Espace / Entree). */
    protected void primary() {
    }

    /** Fin du mode "spectateur" (ecran ouvert automatiquement). */
    protected boolean watchDone() {
        return be instanceof RoundBlockEntity r && r.phase == RoundBlockEntity.IDLE;
    }

    /** Ecran ouvert automatiquement (tour en cours) : se referme a la fin du tour si le joueur n'y touche pas. */
    public void setWatch() {
        watch = true;
    }

    // =================================================================== dock
    /** Nom d'un groupe de reglages, en petites capitales au-dessus de lui. */
    private record Etiquette(String texte, int x) {
    }

    /** Composition de la barre, de gauche a droite. */
    protected final class Dock {
        private final List<Object> items = new ArrayList<>();

        public UiButton add(UiButton b) {
            items.add(b);
            return b;
        }

        /** Bouton : {@code w} est sa largeur au moins, elle suit le libelle dans chaque langue. */
        public UiButton button(Component label, int style, int w, Runnable action) {
            return add(new UiButton(w, RANG_H, label, style, b -> action.run()));
        }

        /** Champ de mise (moins, montant libre, plus). */
        public void bet() {
            groupe("screen.heralizcasino.bet");
            items.add(BET);
        }

        /** Nouveau groupe de reglages, son nom au-dessus. */
        public void groupe(String cle) {
            items.add(new Etiquette(Component.translatable(cle).getString(), 0));
        }

        /** Nouveau groupe sans nom. */
        public void ecart() {
            items.add(GROUPE);
        }

        /** Le bouton suivant touche le precedent. */
        public void colle() {
            items.add(COLLE);
        }
    }

    private static final Object BET = new Object(), COLLE = new Object(), GROUPE = new Object(), FILET = new Object();

    @Override
    protected void init() {
        Echelle.forcer(this);
        CasinoCamera.enter(be);
        CasinoCamera.setZoom(zoomable() && LAST_ZOOM.getOrDefault(be.type, false));
        if (dockDepuis == 0) dockDepuis = Util.getMillis();
        regles = null;
        rebuild();
        majTextes();
    }

    /** L'ecran de la machine s'agrandit (zoom du joueur). */
    protected boolean zoomable() {
        return Designs.get(be.type.id).zoomable();
    }

    /** Bouton d'icone des reglages. */
    private UiButton icone(int dessin, String tip, Runnable action) {
        return new UiButton(ICONE, ICONE, Component.empty(), UiAtlas.DARK, b -> {
            action.run();
            click();
        }).round().icone(dessin).tip(() -> Component.translatable(tip));
    }

    private void rebuild() {
        clearWidgets();
        dockButtons.clear();
        etiquettes.clear();
        filets.clear();
        betBox = null;
        betX = -1;
        if (!dockShown) dockDepuis = Util.getMillis();
        dockShown = true;
        layout = layoutKey();
        // reglages personnels : volume de la machine, zoom sur l'ecran, explication
        volumeButton = icone(muted() ? UiIcons.MUTED : UiIcons.SPEAKER, "screen.heralizcasino.volume_tip", () -> volumeOpen = !volumeOpen);
        zoomButton = zoomable() ? icone(CasinoCamera.zoom() ? UiIcons.SHRINK : UiIcons.EXPAND, "screen.heralizcasino.zoom_tip", () -> setZoom(!CasinoCamera.zoom())) : null;
        infoButton = icone(UiIcons.INFO, "screen.heralizcasino.info_tip", this::toggleInfo).label(() -> Component.literal("i"));
        UiButton fermer = new UiButton(ICONE, ICONE, Component.literal("✕"), UiAtlas.DARK, b -> onClose()).round().icone(UiIcons.CLOSE)
                .tip(() -> Component.translatable("screen.heralizcasino.close_tip"));
        dockY = height - DOCK_H - BAS;
        if (!placerIcones(volumeButton, infoButton, fermer)) {
            Dock d = new Dock();
            d.add(volumeButton);
            if (zoomButton != null) d.add(zoomButton);
            d.add(infoButton);
            d.items.add(FILET);
            int avant = d.items.size();
            dock(d);
            if (d.items.size() > avant) d.items.add(FILET);
            d.add(fermer);
            composer(d.items);
        }
        extraWidgets();
        for (UiButton b : dockButtons) b.refresh();
    }

    /** Recompose tout de suite l'ecran (liste qui defile), sans attendre le tick suivant. */
    protected final void recomposer() {
        rebuild();
        majTextes();
    }

    /** Ecran sans barre (guichet) : il place lui-meme ces trois icones et rend vrai. */
    protected boolean placerIcones(UiButton volume, UiButton info, UiButton fermer) {
        return false;
    }

    /**
     * Place la barre au centre : largeurs voulues par les libelles de la langue ; ecran etroit, tout se resserre, puis les
     * boutons se partagent ce qui reste.
     */
    private void composer(List<Object> items) {
        boolean rang = false;
        for (Object o : items) rang |= o == BET || o instanceof Etiquette;
        int max = width - 8, w = poser(items, 0, false, 1f, rang, false);
        boolean serre = w > max;
        float k = 1f;
        if (serre) {
            w = poser(items, 0, true, 1f, rang, false);
            for (int i = 0; i < 12 && w > max; i++) {
                k *= 0.94f;
                w = poser(items, 0, true, k, rang, false);
            }
        }
        dockW = w;
        dockX = Math.round((width - w) / 2f);
        poser(items, dockX, serre, k, rang, true);
    }

    /** Mesure (ou place, si {@code pour}) les elements a partir de x0 ; rend la largeur de la barre. */
    private int poser(List<Object> items, int x0, boolean serre, float k, boolean rang, boolean pour) {
        int x = x0 + PAD, marge = serre ? 5 : 8, groupe = serre ? 7 : 10, entre = serre ? 3 : 4;
        boolean debut = true, colle = false;
        for (Object o : items) {
            if (o == FILET) {
                x += marge;
                if (pour) filets.add(x);
                x += marge;
                debut = true;
            } else if (o == COLLE) {
                colle = true;
            } else if (o == GROUPE || o instanceof Etiquette) {
                if (!debut) x += groupe;
                debut = true;
                if (pour && o instanceof Etiquette e) etiquettes.add(new Etiquette(e.texte(), x));
            } else {
                if (!debut && !colle) x += entre;
                debut = colle = false;
                if (o == BET) {
                    int l = Math.max(84, Math.round((serre ? 104 : 122) * k));
                    if (pour) addBetField(x, l);
                    x += l;
                } else if (o instanceof UiButton b) {
                    int l, h;
                    if (b.round) {
                        l = h = ICONE;
                    } else {
                        l = serre ? Math.max(18, Math.round(b.largeurVoulue(b.plein() ? 7 : 4) * k)) : Math.max(b.getWidth(), b.largeurVoulue(b.plein() ? 13 : 7));
                        h = b.plein() ? ACTION_H : rang ? RANG_H : 22;
                    }
                    if (pour) {
                        b.poser(x, dockY + (b.round || b.plein() || !rang ? (DOCK_H - h) / 2 : RANG_Y), l, h);
                        addRenderableWidget(b);
                        dockButtons.add(b);
                    }
                    x += l;
                }
            }
        }
        return x + PAD - x0;
    }

    /** Boutons hors du dock (ex. lignes de la caisse), ajoutes apres chaque recomposition. */
    protected void extraWidgets() {
    }

    /** Place un bouton a une position libre de l'ecran (rafraichi et infobulle comme ceux du dock). */
    protected UiButton place(UiButton b, int x, int y) {
        b.setX(x);
        b.setY(y);
        addRenderableWidget(b);
        dockButtons.add(b);
        return b;
    }

    private void addBetField(int x, int w) {
        betX = x;
        betW = w;
        int y = dockY + RANG_Y;
        UiButton minus = new UiButton(PAS_W, RANG_H, Component.literal("−"), UiAtlas.DARK, b -> {
            setBet(bet - step(bet, false));
            click();
        }).round().icone(UiIcons.MINUS);
        place(minus, x, y);
        UiButton plus = new UiButton(PAS_W, RANG_H, Component.literal("+"), UiAtlas.DARK, b -> {
            setBet(bet + step(bet, true));
            click();
        }).round().icone(UiIcons.PLUS);
        place(plus, x + w - PAS_W, y);
        ChampMise box = new ChampMise(font, x + PAS_W, y, w - 2 * PAS_W, RANG_H, Component.translatable("screen.heralizcasino.bet"));
        box.setMaxLength(9);
        box.setFilter(s -> s.isEmpty() || s.chars().allMatch(Character::isDigit));
        box.setValue(Long.toString(bet));
        box.setResponder(s -> {
            if (!s.isEmpty()) {
                try {
                    bet = Long.parseLong(s);
                } catch (NumberFormatException e) {
                    bet = maxBet();
                }
            }
        });
        addRenderableWidget(box);
        betBox = box;
    }

    // =================================================================== cycle
    @Override
    public void tick() {
        if (minecraft == null || minecraft.player == null || minecraft.level == null || be.isRemoved()
                || minecraft.level.getBlockEntity(be.getBlockPos()) != be || !be.isNear(minecraft.player)) {
            super.onClose();
            return;
        }
        CasinoCamera.setMode(cameraMode());
        if (layoutKey() != layout) rebuild();
        majTextes();
        if (watch && watchDone()) onClose();
    }

    /** Une fois par tick, et apres un clic : boutons, bande d'etat, solde. Une image ne fait ensuite que dessiner. */
    protected void majTextes() {
        for (UiButton b : dockButtons) b.refresh();
        if (infoButton != null) infoButton.selected = infoOpen;
        if (volumeButton != null) {
            volumeButton.selected = volumeOpen;
            volumeButton.icone = muted() ? UiIcons.MUTED : UiIcons.SPEAKER;
            volumeButton.textColor = muted() ? RED : -1;
        }
        if (zoomButton != null) {
            zoomButton.selected = CasinoCamera.zoom();
            zoomButton.icone = CasinoCamera.zoom() ? UiIcons.SHRINK : UiIcons.EXPAND;
        }
        long vrai = balance();
        if (solde >= 0 && vrai != solde) {
            ecart = vrai - solde + (Util.getMillis() - ecartA < 600 ? ecart : 0);
            ecartA = Util.getMillis();
        }
        solde = vrai;
        if (betBox instanceof ChampMise c) {
            c.refusee = bet < minBet() || bet > maxBet() || bet > solde;
            c.capsule = chipIndex(bet);
        }
        // etat du jeu ou message du serveur (l'etat se range avec le dock : l'ecran de la machine affiche deja tout)
        Component ligne = notice != null && System.currentTimeMillis() < noticeUntil ? notice : dockShown ? status() : null;
        String s = ligne == null ? "" : ligne.getString();
        int c = CREAM;
        if (ligne != null) {
            TextColor tc = ligne.getStyle().getColor();
            c = ligne != notice ? statusColor() : tc == null ? CREAM : couleur(tc.getValue());
        }
        if (s.isEmpty() != etat.isEmpty() || c != etatCouleur) etatDepuis = Util.getMillis();
        if (!s.equals(etatBrut)) {
            etatBrut = s;
            etat = fois(s);
        }
        etatCouleur = c;
        long fin = echeance();
        if (fin != echeanceVue) {
            echeanceVue = fin;
            echeanceDuree = fin == 0 ? 0 : Math.max(1, -depuis(fin));
        }
    }

    /** Couleurs de Minecraft (messages du serveur) vers celles de la charte. */
    private static int couleur(int rgb) {
        Integer rouge = ChatFormatting.RED.getColor(), or = ChatFormatting.GOLD.getColor(), jaune = ChatFormatting.YELLOW.getColor(),
                vert = ChatFormatting.GREEN.getColor(), gris = ChatFormatting.GRAY.getColor();
        return rgb == rouge ? RED : rgb == or ? GOLD : rgb == jaune ? BLUE : rgb == vert ? GREEN : rgb == gris ? GREY : rgb;
    }

    /** Fin du temps laisse au joueur (tick du monde), 0 sinon : la bande d'etat montre ce qu'il en reste. */
    protected long echeance() {
        return 0;
    }

    /** En pleine partie (cartes distribuees, mines payees, duel, rouleaux lances) : impossible de quitter la machine. */
    @Override
    public void onClose() {
        if (minecraft != null && minecraft.player != null && be.locks(minecraft.player.getUUID())) {
            notice(Component.translatable("message.heralizcasino.locked"));
            return;
        }
        super.onClose();
    }

    @Override
    public void removed() {
        if (zoomable()) LAST_ZOOM.put(be.type, CasinoCamera.zoom());
        CasinoCamera.setZoom(false);
        CasinoCamera.exit();
        Echelle.restaurer();
        HotspotHighlight.clear();
        LAST_BET.put(be.type, bet);
        if (volumeDrag >= 0) saveVolume();
        super.removed();
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void renderBackground(GuiGraphics g) {
        // pas de fond : la machine reste visible
    }

    // =================================================================== rendu
    @Override
    public void render(GuiGraphics g, int realX, int realY, float partial) {
        lastPartial = partial;
        dt = horloge.dt();
        int mx = testMouse != null ? testMouse[0] : realX, my = testMouse != null ? testMouse[1] : realY;
        updateHover(mx, my, partial);
        updateDock(my);
        fond(g, mx, my);
        // ---- barre : elle monte de quelques points et s'eclaire en arrivant (temps reel, jamais au prix d'un clic)
        float entree = Anim.sortie(Anim.progression(dockDepuis, 160));
        boolean glisse = entree < 1;
        if (glisse) {
            g.flush();
            RenderSystem.setShaderColor(1, 1, 1, Math.max(0.02f, entree));
            g.pose().pushPose();
            g.pose().translate(0, (1 - entree) * 8, 0);
        }
        if (dockShown && dockW > 0) barre(g);
        super.render(g, mx, my, partial);
        g.flush();
        if (glisse) {
            g.pose().popPose();
            RenderSystem.setShaderColor(1, 1, 1, 1);
        }
        if (!infoOpen) {
            bande(g);
            soldeVisible = Anim.lisser(soldeVisible, showBalance() ? 1 : 0, dt, 9f);
            if (soldeVisible > 0.02f) solde(g);
        }
        dessus(g, mx, my, partial);
        WinOverlay.dessiner(g, width, height);
        // ---- explication, volume
        if (infoOpen) {
            if (regles == null) regles = new PanneauRegles(this);
            // devant les objets du guichet, que le jeu dessine 150 plus pres
            g.flush();
            g.pose().pushPose();
            g.pose().translate(0, 0, 190);
            Pinceau.rect(g, 0, 0, width, height, Pinceau.a(0x07080B, 110));
            g.flush();
            g.pose().popPose();
            regles.dessiner(g, font, mx, my);
        }
        if (volumeOpen) drawVolume(g, mx, my);
        g.flush();
        // ---- infobulles
        if (infoOpen && regles.dedans(mx, my)) return;
        Component tip = null;
        int accent = -1;
        // bouton de la barre : sa bulle est au-dessus d'elle, au milieu du bouton (jamais sur les autres)
        float milieu = -1;
        for (UiButton b : dockButtons) {
            if (!b.visible || !b.isHovered() || b.tooltip == null || !bulleDe(b)) continue;
            tip = b.tooltip.get();
            milieu = dockW > 0 ? b.getX() + b.getWidth() / 2f : -1;
        }
        if (tip == null && hover >= 0) {
            tip = hotspotTip(hover);
            accent = hotspotColor(hover);
            milieu = bulleEnBas() ? width / 2f : -1;
        }
        if (tip == null && betX >= 0 && dockShown && mx >= betX + PAS_W && mx < betX + betW - PAS_W && my >= dockY + RANG_Y && my < dockY + RANG_Y + RANG_H) {
            tip = Component.translatable("screen.heralizcasino.bet_tip", Chips.format(minBet()), Chips.format(maxBet()));
            milieu = betX + betW / 2f;
        }
        if (tip != null) bulle(g, fois(tip.getString()), mx, my, accent, milieu);
    }

    /** Dessin de l'ecran sous la barre et ses boutons (guichet). */
    protected void fond(GuiGraphics g, int mx, int my) {
    }

    /** Dessin de l'ecran au-dessus de la scene : scores, derniers tours... */
    protected void dessus(GuiGraphics g, int mx, int my, float partial) {
    }

    private void barre(GuiGraphics g) {
        Pinceau.voile(g, dockX - 26, dockY - 20, dockX + dockW + 26, height + 14, 26, 0x000000, 96);
        Pinceau.verre(g, dockX, dockY, dockW, DOCK_H, Pinceau.VERRE);
        float px = Formes.pixel();
        for (int x : filets) Pinceau.rect(g, x, dockY + 7, x + px, dockY + DOCK_H - 7, Pinceau.a(0xFFFFFF, 34));
        for (Etiquette e : etiquettes) Pinceau.texte(g, e.texte(), e.x(), dockY + 8.2f, Police.LABEL, Pinceau.a(GREY, 255), Pinceau.GAUCHE);
    }

    /** Haut de la bande d'etat. */
    protected int etatY() {
        return dockShown ? dockY - ECART - ETAT_H : height - BAS - ETAT_H;
    }

    /** Etat du jeu ou message du serveur : une bande de verre courte au-dessus de la barre, avec le temps qui reste. */
    private void bande(GuiGraphics g) {
        if (etat.isEmpty()) return;
        float al = Anim.sortie(Anim.progression(etatDepuis, 140));
        Police p = Police.GRAS;
        float max = width - 40;
        if (p.largeur(etat) > max) p = Police.PETIT_GRAS;
        String s = p.tenir(etat, max);
        float w = p.largeur(s) + 22, x = Math.round((width - w) / 2f), y = etatY();
        Pinceau.verre(g, x, y, w, ETAT_H, Math.round(Pinceau.VERRE * (0.5f + 0.5f * al)));
        Pinceau.rect(g, x, y + 1, x + 1.33f, y + ETAT_H - 1, Pinceau.a(etatCouleur, 255));
        if (echeanceVue > 0 && echeanceDuree > 0) {
            float t = Anim.borner(-depuis(echeanceVue) / echeanceDuree);
            Pinceau.rect(g, x + 1.33f, y + ETAT_H - 1.33f, x + 1.33f + (w - 1.33f) * t, y + ETAT_H, Pinceau.a(etatCouleur, 235));
        }
        Pinceau.texte(g, s, x + w / 2f + 0.6f, y + ETAT_H / 2f, p, Pinceau.a(Pinceau.mix(etatCouleur, 0xFFFFFF, 0.35f), 80 + 175 * al), Pinceau.CENTRE);
    }

    /** Solde en haut a droite : il glisse vers son nouveau montant, l'ecart s'affiche un instant dessous. */
    private void solde(GuiGraphics g) {
        boolean fondu = soldeVisible < 0.99f;
        if (fondu) {
            g.flush();
            RenderSystem.setShaderColor(1, 1, 1, soldeVisible);
        }
        dessinerSolde(g, width - 9, 9, 21, Police.GRAND);
        long age = Util.getMillis() - ecartA;
        if (ecart != 0 && age < 1500) {
            float al = Math.min(1, Math.min(age / 120f, (1500 - age) / 400f));
            Pinceau.texte(g, (ecart > 0 ? "+" : "−") + Chips.format(Math.abs(ecart)), width - 18, 39 - 3 * Anim.sortie(age / 220f), Police.MISE,
                    Pinceau.a(ecart > 0 ? GREEN : Pinceau.DOUX, 255 * al), Pinceau.DROITE);
        }
        if (fondu) {
            g.flush();
            RenderSystem.setShaderColor(1, 1, 1, 1);
        }
    }

    /** Pastille du solde, bord droit en {@code xd} ; rend son bord gauche. */
    protected final float dessinerSolde(GuiGraphics g, float xd, float y, float h, Police p) {
        soldeVu = soldeVu < 0 || solde < 0 ? Math.max(0, solde) : soldeVu + (solde - soldeVu) * (1 - Math.exp(-12 * dt));
        if (Math.abs(solde - soldeVu) < 0.6) soldeVu = Math.max(0, solde);
        long n = Math.round(soldeVu);
        if (n != soldeEcrit) {
            soldeEcrit = n;
            soldeTexte = Chips.format(n);
        }
        String mot = motCapsules();
        float wn = p.largeur(soldeTexte), wm = Police.TEXTE.largeur(mot), ic = h * 0.62f, w = 8 + ic + 5 + wn + 4 + wm + 9, x = xd - w, cy = y + h / 2f;
        Pinceau.verre(g, x, y, w, h, Pinceau.VERRE);
        Pinceau.texte(g, soldeTexte, x + 13 + ic, cy, p, Pinceau.a(0xFFFFFF, 255), Pinceau.GAUCHE);
        // le mot sur la meme ligne de base que le nombre
        Pinceau.texte(g, mot, x + 17 + ic + wn, cy + (p.cap - Police.TEXTE.cap) / 2f, Police.TEXTE, Pinceau.a(GOLD, 255), Pinceau.GAUCHE);
        Trace.image(g, ChampMise.image(10), x + 8, cy - ic / 2f, ic, ic, 1);
        return x;
    }

    private static String motCapsules() {
        return net.minecraft.client.resources.language.I18n.get("screen.heralizcasino.atm.capsules");
    }

    /**
     * Bulle d'aide en verre : « nom — detail », le nom en clair ; toujours entiere a l'ecran, jamais sous la souris.
     * {@code milieu} >= 0 : bouton de la barre, la bulle se pose au-dessus de la barre et de la bande d'etat.
     */
    private void bulle(GuiGraphics g, String s, int mx, int my, int accent, float milieu) {
        int coupe = s.indexOf(" — ");
        String nom = coupe < 0 ? s : s.substring(0, coupe), detail = coupe < 0 ? "" : s.substring(coupe + 3);
        Police p = coupe < 0 ? Police.TEXTE : Police.GRAS;
        float max = width - 40;
        nom = p.tenir(nom, max);
        float wn = p.largeur(nom), wd = detail.isEmpty() ? 0 : 8 + Police.TEXTE.largeur(detail), w = Math.min(width - 8, wn + wd + 18), h = 17;
        float x = Math.max(4, Math.min(width - w - 4, (milieu >= 0 ? milieu : mx) - w / 2f)), y = my - h - 9;
        if (milieu >= 0) y = (etat.isEmpty() ? etatY() + ETAT_H : etatY()) - ECART - h;
        if (y < 4) y = my + 14;
        g.flush();
        g.pose().pushPose();
        g.pose().translate(0, 0, 400);
        Pinceau.verre(g, x, y, w, h, Pinceau.VERRE_PLEIN);
        if (accent >= 0) Pinceau.rect(g, x, y + 1, x + 1.33f, y + h - 1, Pinceau.a(accent, 255));
        Pinceau.texte(g, nom, x + 9, y + h / 2f, p, Pinceau.a(0xFFFFFF, 255), Pinceau.GAUCHE);
        if (wd > 0) Pinceau.texte(g, Police.TEXTE.tenir(detail, w - wn - 26), x + 17 + wn, y + h / 2f, Police.TEXTE, Pinceau.a(Pinceau.DOUX, 255), Pinceau.GAUCHE);
        g.flush();
        g.pose().popPose();
    }

    // =================================================================== volume et zoom du joueur
    /** Coin haut gauche du panneau du volume (au-dessus du bouton haut-parleur, sans toucher la bande d'etat). */
    private int volX() {
        return volumeButton == null ? dockX : Math.max(6, Math.min(width - VOL_W - 6, volumeButton.getX() - 9));
    }

    private int volY() {
        return volumeButton != null && volumeButton.getY() < height / 2 ? volumeButton.getY() + 20 : dockY - ECART - ETAT_H - 5 - VOL_H;
    }

    /** Volume personnel (0..2) : 0 la musique, 1 les bruitages de la machine. */
    private static double volume(int k) {
        return (k == 0 ? ClientConfig.MUSIC_VOLUME : ClientConfig.MACHINE_VOLUME).get();
    }

    private static void setVolume(int k, double v) {
        double c = Math.round(Math.max(0, Math.min(2, v)) * 20) / 20.0;
        (k == 0 ? ClientConfig.MUSIC_VOLUME : ClientConfig.MACHINE_VOLUME).set(c);
    }

    private static void saveVolume() {
        try {
            ClientConfig.MUSIC_VOLUME.save();
        } catch (RuntimeException ignored) {
            // configuration pas encore chargee : le reglage vaut pour la session
        }
    }

    private static boolean muted() {
        return volume(0) <= 0.001 && volume(1) <= 0.001;
    }

    /** Jauge du volume sous la souris (0, 1) ou -1. */
    private int volumeRow(double mx, double my) {
        if (!volumeOpen) return -1;
        int x = volX(), y = volY();
        if (mx < x || mx >= x + VOL_W || my < y || my >= y + VOL_H) return -1;
        return my < y + VOL_H / 2f ? 0 : 1;
    }

    private void dragVolume(int row, double mx) {
        float u = (float) ((mx - (volX() + VOL_TRACK_X)) / VOL_TRACK_W);
        setVolume(row, Math.max(0, Math.min(1, u)) * 2);
    }

    private void drawVolume(GuiGraphics g, int mx, int my) {
        int x = volX(), y = volY();
        g.flush();
        g.pose().pushPose();
        g.pose().translate(0, 0, 200);
        Pinceau.verre(g, x, y, VOL_W, VOL_H, Pinceau.VERRE_PLEIN);
        for (int k = 0; k < 2; k++) {
            float cy = y + 13.5f + k * 19;
            double v = volume(k);
            boolean hot = volumeDrag == k || volumeRow(mx, my) == k;
            String nom = net.minecraft.client.resources.language.I18n.get(k == 0 ? "screen.heralizcasino.volume_music" : "screen.heralizcasino.volume_fx");
            Pinceau.texte(g, Police.LABEL.tenir(nom, VOL_TRACK_X - 14), x + 10, cy, Police.LABEL, Pinceau.a(hot ? CREAM : GREY, 255), Pinceau.GAUCHE);
            // jauge : or jusqu'a 100 % (repere au milieu), orange au-dela
            float tx = x + VOL_TRACK_X, fin = tx + (float) (VOL_TRACK_W * Math.min(1, v / 2)), moitie = tx + VOL_TRACK_W / 2f;
            Pinceau.rect(g, tx, cy - 1.5f, tx + VOL_TRACK_W, cy + 1.5f, Pinceau.a(0xFFFFFF, 34));
            Pinceau.rect(g, tx, cy - 1.5f, Math.min(fin, moitie), cy + 1.5f, Pinceau.a(GOLD, 255));
            Pinceau.rect(g, moitie, cy - 1.5f, fin, cy + 1.5f, Pinceau.a(0xF08A3C, 255));
            Pinceau.rect(g, moitie - 0.33f, cy - 3.5f, moitie + 0.33f, cy + 3.5f, Pinceau.a(0xFFFFFF, 90));
            Formes.disque(Formes.tampon(g), g.pose().last().pose(), fin, cy, hot ? 4.2f : 3.5f, Pinceau.a(0xFFFFFF, 255), Formes.pixel());
            Pinceau.texte(g, Math.round(v * 100) + " %", x + VOL_W - 9, cy, Police.GRAS, Pinceau.a(v <= 0.001 ? RED : v > 1.001 ? 0xF7A768 : CREAM, 255), Pinceau.DROITE);
        }
        g.flush();
        g.pose().popPose();
    }

    /**
     * Ecran agrandi (un seul bouton, pas de molette) : la camera entre dans la machine, l'ecran remplit la vue et la
     * carrosserie l'entoure.
     */
    private void setZoom(boolean on) {
        CasinoCamera.setZoom(on);
        LAST_ZOOM.put(be.type, on);
    }

    /**
     * L'ecran de la machine prend toute la vue (zoom, intro) : le dock et la ligne d'etat se rangent pour ne rien en
     * cacher ; ils reviennent quand la souris descend vers le bas, ou quand un panneau est ouvert.
     */
    private void updateDock(int my) {
        boolean show = !hideDock() && (!autoHide() || my >= dockY - 30 || infoOpen || volumeOpen || keepDock()
                || (betBox != null && betBox.isFocused()));
        if (show == dockShown) return;
        if (show) dockDepuis = Util.getMillis();
        dockShown = show;
        for (UiButton b : dockButtons) b.visible = show;
        if (betBox != null) betBox.visible = show;
    }

    /** Dock range tant que la souris n'est pas en bas : par defaut, quand l'ecran de la machine prend toute la vue. */
    protected boolean autoHide() {
        return CasinoCamera.immersive() >= 0.5f;
    }

    /** Dock cache quoi qu'il arrive, meme sous la souris (ex. bonus en cours : on ne voit que l'ecran de la machine). */
    protected boolean hideDock() {
        return false;
    }

    /** Garder le dock affiche meme quand l'ecran prend toute la vue (ex. achat du bonus en cours, encaissement). */
    protected boolean keepDock() {
        return false;
    }

    /** Le dock reste affiche : la camera cadre l'ecran de la machine au-dessus de lui (et de la ligne d'etat). */
    public boolean reservesDock() {
        return keepDock();
    }

    /** Solde de jetons affiche en haut a droite. */
    protected boolean showBalance() {
        return true;
    }

    /** Rayon de la souris dans le repere du modele {origine, direction}, ou null (camera pas en place, souris sur l'interface). */
    @Nullable
    protected float[] mouseRay(int mx, int my) {
        if (minecraft == null || minecraft.level == null || !CasinoCamera.isOn(be.getBlockPos()) || CasinoCamera.blend() < 0.95f || overUi(mx, my)) {
            return null;
        }
        return CasinoCamera.mouseRayModel(be, mx, my, width, height);
    }

    /** Zone 3D sous la souris (rayon lance depuis la camera de la machine). */
    private void updateHover(int mx, int my, float partial) {
        int i = pickIndex(mx, my, partial);
        hover = i >= 0 ? hotspots.get(i).id : -1;
        if (i >= 0) HotspotHighlight.set(be.getBlockPos(), hotspots.get(i), hotspotColor(hover));
        else HotspotHighlight.clear();
    }

    /** Indice (dans "hotspots") de la zone cliquable sous le point d'ecran, ou -1. */
    private int pickIndex(int mx, int my, float partial) {
        if (minecraft == null || minecraft.level == null || !CasinoCamera.isOn(be.getBlockPos()) || CasinoCamera.blend() < 0.95f || overUi(mx, my)) {
            return -1;
        }
        MachineDesign<?> d = Designs.get(be.type.id);
        if (!d.isBuilt()) return -1;
        float yRot = MachineRenderer.yRot(be.getBlockState());
        Scene s = MachineRenderer.scene(be, minecraft.level, partial, yRot, minecraft.gameRenderer.getMainCamera().getPosition());
        Object view = Views.view(be, s);
        d.hotspotsRaw(view, s, hotspots);
        if (hotspots.size() == 0) return -1;
        float[] r = CasinoCamera.mouseRayModel(be, mx, my, width, height);
        return hotspots.pick(r[0], r[1], r[2], r[3], r[4], r[5], this::hotspotEnabled);
    }

    // =================================================================== tests automatiques
    /** Tests automatiques : position de souris imposee (null = vraie souris). */
    public static int[] testMouse;

    /** Tests automatiques : un point de l'ecran ou se trouve la zone 3D "id" (recherche sur une grille), ou null. */
    public int[] findHotspot(int id) {
        for (int y = 4; y < height; y += 4) {
            for (int x = 4; x < width; x += 4) {
                int i = pickIndex(x, y, lastPartial);
                if (i >= 0 && hotspots.get(i).id == id) return new int[]{x, y};
            }
        }
        return null;
    }

    /** Ouvre ou ferme l'explication (bouton « i », tests automatiques) ; son contenu est refait a chaque ouverture. */
    public void toggleInfo() {
        infoOpen = !infoOpen;
        regles = null;
    }

    /** Tests automatiques : ouvre ou ferme le panneau du volume. */
    public void toggleVolume() {
        volumeOpen = !volumeOpen;
    }

    /** Souris sur l'interface : la scene derriere ne se clique pas. */
    protected boolean overUi(int mx, int my) {
        if (infoOpen && (regles == null || regles.dedans(mx, my))) return true;
        if (dockShown && mx >= dockX - 2 && mx < dockX + dockW + 2 && my >= dockY - 2) return true;
        if (volumeOpen && mx >= volX() - 4 && mx < volX() + VOL_W + 4 && my >= volY() - 4 && my < volY() + VOL_H + 4) return true;
        return my < 32 && mx > width - 120;
    }

    // =================================================================== entrees
    @Override
    public boolean mouseClicked(double mx, double my, int button) {
        watch = false;
        int row = volumeRow(mx, my);
        if (row >= 0 && button == 0) {
            volumeDrag = row;
            dragVolume(row, mx);
            return true;
        }
        // le panneau des regles passe devant tout : ce qui est dessous ne se clique pas
        if (infoOpen && regles != null && regles.dedans(mx, my)) {
            if (button == 0 && regles.croix(mx, my)) {
                click();
                toggleInfo();
                majTextes();
            }
            return true;
        }
        if (super.mouseClicked(mx, my, button)) {
            majTextes();
            return true;
        }
        setFocused(null);
        if (button == 0 && hover >= 0) {
            onHotspot(hover);
            majTextes();
            return true;
        }
        if (infoOpen || volumeOpen) {
            infoOpen = false;
            volumeOpen = false;
            majTextes();
            return true;
        }
        return false;
    }

    @Override
    public boolean mouseDragged(double mx, double my, int button, double dx, double dy) {
        if (volumeDrag >= 0) {
            dragVolume(volumeDrag, mx);
            return true;
        }
        return super.mouseDragged(mx, my, button, dx, dy);
    }

    @Override
    public boolean mouseReleased(double mx, double my, int button) {
        if (volumeDrag >= 0) {
            volumeDrag = -1;
            saveVolume();
            return true;
        }
        return super.mouseReleased(mx, my, button);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double delta) {
        if (infoOpen && regles != null && regles.dedans(mx, my)) {
            regles.defiler(delta);
            return true;
        }
        if (betX >= 0 && dockShown && mx >= betX && mx < betX + betW && my >= dockY && my < dockY + DOCK_H) {
            setBet(delta > 0 ? bet + step(bet, true) : bet - step(bet, false));
            majTextes();
            return true;
        }
        int row = volumeRow(mx, my);
        if (row >= 0) {
            setVolume(row, volume(row) + (delta > 0 ? 0.1 : -0.1));
            saveVolume();
            return true;
        }
        return super.mouseScrolled(mx, my, delta);
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        if (key != GLFW.GLFW_KEY_ESCAPE) watch = false;
        boolean enter = key == GLFW.GLFW_KEY_ENTER || key == GLFW.GLFW_KEY_KP_ENTER;
        if (betBox != null && betBox.isFocused()) {
            if (enter) {
                setFocused(null);
                primary();
                return true;
            }
            return super.keyPressed(key, scan, mods);
        }
        if (key == GLFW.GLFW_KEY_SPACE || enter) {
            primary();
            return true;
        }
        return super.keyPressed(key, scan, mods);
    }

    // =================================================================== mise et jetons
    protected long minBet() {
        return CasinoConfig.get().limits(be.type)[0];
    }

    protected long maxBet() {
        return CasinoConfig.get().limits(be.type)[1];
    }

    /**
     * Capsules utilisables : celles de l'inventaire, plus le compte de capsules s'il paie la caisse et les mises (27/10 pour
     * la caisse, 02/11 pour les machines : les gains vont sur le compte ; solde envoye par le serveur, qui reverifie tout).
     */
    protected long balance() {
        long inv = minecraft != null && minecraft.player != null ? Chips.count(minecraft.player) : 0;
        boolean compte = fr.heraliz.casino.net.ComptePacket.clientActif && fr.heraliz.casino.net.ComptePacket.clientPaiement;
        return inv + (compte ? fr.heraliz.casino.net.ComptePacket.clientSolde : 0);
    }

    protected void setBet(long v) {
        bet = Math.max(minBet(), Math.min(maxBet(), v));
        if (betBox != null) betBox.setValue(Long.toString(bet));
    }

    /**
     * Verifie la mise avant de l'envoyer (le serveur verifie aussi) : limites de la machine et solde.
     * @param total somme retiree (mise x nombre de billes, etc.)
     */
    protected boolean checkBet(long total) {
        if (bet < minBet() || bet > maxBet()) {
            notice(Component.translatable("message.heralizcasino.bet_limits", Chips.format(minBet()), Chips.format(maxBet())).withStyle(ChatFormatting.RED));
            setBet(bet);
            return false;
        }
        if (balance() < total) {
            notice(Component.translatable("message.heralizcasino.not_enough", Chips.format(total), Chips.format(balance())).withStyle(ChatFormatting.RED));
            return false;
        }
        return true;
    }

    private static long step(long bet, boolean up) {
        long b = up ? bet : Math.max(1, bet - 1);
        if (b < 10) return 1;
        if (b < 100) return 5;
        if (b < 1000) return 50;
        if (b < 10000) return 500;
        return 5000;
    }

    private static int chipIndex(long amount) {
        int idx = 0;
        for (int i = 0; i < Chips.VALUES.length; i++) if (amount >= Chips.VALUES[i]) idx = i;
        return idx;
    }

    // =================================================================== utilitaires
    protected long now() {
        return minecraft != null && minecraft.level != null ? minecraft.level.getGameTime() : 0;
    }

    /** Ticks ecoules depuis un tick du monde (negatif : a venir), morceau d'image compris. */
    protected float depuis(long tick) {
        return now() - tick + lastPartial;
    }

    /**
     * Secondes restantes avant un tick du monde, de 0 a {@code max} (la duree reglee) : une echeance perimee (monde remis en
     * arriere, donnees abimees) n'affiche jamais un delai absurde.
     */
    protected int secondes(long fin, int max) {
        return (int) Math.max(0, Math.min(max, Math.ceil(-depuis(fin) / 20f)));
    }

    @Nullable
    protected UUID me() {
        return minecraft != null && minecraft.player != null ? minecraft.player.getUUID() : null;
    }

    protected boolean isMe(@Nullable UUID id) {
        return id != null && id.equals(me());
    }

    protected void send(int action, long... args) {
        CasinoNet.CHANNEL.sendToServer(new ActionPacket(be.getBlockPos(), action, args));
    }

    protected void click() {
        if (minecraft != null) minecraft.getSoundManager().play(SimpleSoundInstance.forUI(SoundEvents.UI_BUTTON_CLICK, 1.0F));
    }

    protected void chipSound() {
        if (minecraft != null) minecraft.getSoundManager().play(SimpleSoundInstance.forUI(ModRegistry.sound(Snd.CHIP), 1.0F));
    }

    protected void notice(Component c) {
        notice = c;
        noticeUntil = System.currentTimeMillis() + 2600;
        majTextes();
    }

    /**
     * Message du serveur (barre d'action), affiche au-dessus du dock. Le resultat d'une partie (perdu, mise rendue) passe en
     * grand, comme un gain : c'est le serveur qui le dit, rien n'est calcule ici.
     */
    public void serverMessage(Component c) {
        if (c.getContents() instanceof TranslatableContents t && resultat(t.getKey(), t.getArgs())) return;
        notice = c;
        noticeUntil = System.currentTimeMillis() + 3500;
        majTextes();
    }

    /** Resultat annonce par le serveur ; vrai s'il est montre en grand (la bande garde l'etat du jeu). */
    protected boolean resultat(String cle, Object[] args) {
        int m = be.type.ordinal();
        return switch (cle) {
            case "message.heralizcasino.lose" -> WinOverlay.montrer(WinOverlay.PERDU, somme(args, 0), 0, m);
            case "message.heralizcasino.push" -> WinOverlay.montrer(WinOverlay.EGALITE, somme(args, 0), 1, m);
            case "message.heralizcasino.partial" -> WinOverlay.montrer(WinOverlay.PERDU, somme(args, 2) - somme(args, 0), 0, m);
            // gain : l'annonce vient du paquet de gain, avec le montant exact
            case "message.heralizcasino.win" -> WinOverlay.actif();
            default -> false;
        };
    }

    /** Somme ecrite par le serveur (« 1 250 »). */
    protected static long somme(Object[] args, int i) {
        if (args == null || i >= args.length) return 0;
        String s = args[i] instanceof Component c ? c.getString() : String.valueOf(args[i]);
        long n = 0;
        for (int k = 0; k < s.length(); k++) if (Character.isDigit(s.charAt(k))) n = n * 10 + s.charAt(k) - '0';
        return n;
    }

    /** Multiplicateur : « ×2 », « ×2,5 » (virgule en francais et en russe). */
    public static String mult(double m) {
        if (Math.abs(m - Math.round(m)) < 0.005) return "×" + Chips.format(Math.round(m));
        return "×" + decimale(m, 2);
    }

    /** Nombre a virgule, dans l'ecriture de la langue du joueur. */
    public static String decimale(double v, int chiffres) {
        String s = String.format(Locale.ROOT, "%." + chiffres + "f", v);
        return Ui.anglais() ? s : s.replace('.', ',');
    }

    /** Nombre a une decimale, sans elle quand elle est nulle : « 5 », « 7,5 ». */
    protected static String court(double v) {
        return Math.abs(v - Math.round(v)) < 0.05 ? Long.toString(Math.round(v)) : decimale(v, 1);
    }

    private static final Pattern FOIS = Pattern.compile("(?<![\\p{L}\\d])x(?=\\d)"), VIRGULE = Pattern.compile("(?<=×\\d{1,4})\\.(?=\\d)");

    /** « x2.5 » d'un texte devient « ×2,5 », comme sur les machines (virgule en francais et en russe). */
    static String fois(String s) {
        if (s.indexOf('x') < 0) return s;
        String r = FOIS.matcher(s).replaceAll("×");
        return Ui.anglais() ? r : VIRGULE.matcher(r).replaceAll(",");
    }

    /** Gains de la machine, en tableau dans le panneau des regles ; par defaut les lignes de {@link #infoExtra}. */
    protected PanneauRegles.Gains gains() {
        return PanneauRegles.Gains.de(infoExtra());
    }
}
