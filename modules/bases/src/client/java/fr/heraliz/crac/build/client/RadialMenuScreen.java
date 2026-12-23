package fr.heraliz.crac.build.client;

import com.mojang.blaze3d.platform.InputConstants;
import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.crac.build.world.BuildCost;
import fr.heraliz.crac.client.kit.EcranCanevas;
import fr.heraliz.crac.client.kit.Textes;
import fr.heraliz.noyau.client.kit.Anim;
import fr.heraliz.noyau.client.kit.CaseVerre;
import fr.heraliz.noyau.client.kit.Formes;
import java.util.ArrayList;
import java.util.IdentityHashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;
import org.joml.Matrix4f;

import static fr.heraliz.crac.client.kit.Dessin.*;

/**
 * Roue à tenir ouverte, comme dans Rust : on tient la touche ou le bouton, on vise une case, on relâche pour la choisir (un clic
 * gauche choisit aussi, Échap annule). Ouverte d'un coup, sans animation ; la direction de la souris suffit, dès qu'elle quitte
 * le centre.
 * <p>23/12 (retour du propriétaire : images et prix trop petits, case visée peu visible) : un seul anneau dont le rayon, les
 * images et les prix sont calculés d'après le nombre de cases ({@link #mesurer}), de 5 à 24. La case visée est pleine et bleue
 * (rouge si elle est refusée) et sort de l'anneau ; ce qu'on ne peut pas payer est grisé, son prix en rouge ; le moyeu dit en grand
 * le nom, le prix et ce qui manque. Dessinée sur le canevas de 640 x 360 : même taille à toutes les échelles d'interface.
 */
@OnlyIn(Dist.CLIENT)
public abstract class RadialMenuScreen extends EcranCanevas {
    /**
     * De combien la case visée sort de l'anneau, zone sans choix au centre, demi-écart entre deux cases, place du titre au-dessus,
     * bandeau de couleur au bord d'une case.
     */
    private static final float POP = 5F, CENTRE = 26F, ECART = 1.3F, TITRE_H = 20F, BANDE = 3F;
    private static final int NOIR = 0x0A0C10;

    /** Rayons du moyeu et des cases (intérieur, extérieur), taille des images. */
    protected float rMoyeu, rInt, rExt, icone;

    /** How a segment looks besides hover. */
    protected enum Look { NORMAL, CURRENT, DIMMED, DANGER }

    /** The key that opened the last wheel: no new wheel opens until it is released. */
    private static InputConstants.Key latch;

    private final InputConstants.Key trigger;
    protected int hovered = -1;
    private boolean done;
    private float[] pops = new float[0];
    private final Anim.Horloge horloge = new Anim.Horloge();
    /** Ce que le joueur a de chaque matière, et cases qu'il peut payer (0 : à compter, 1 : oui, 2 : non) : recomptés à chaque tick. */
    private final Map<BuildCost, Integer> stock = new IdentityHashMap<>();
    private byte[] payables = new byte[0];

    protected RadialMenuScreen(Component title, InputConstants.Key trigger) {
        super(title);
        this.trigger = trigger;
    }

    /** False until the key or button that opened the previous wheel has been released. */
    public static boolean mayOpen() {
        return latch == null;
    }

    /** Called every client tick: forgets the previous wheel's key once it is up. */
    public static void tickLatch() {
        if (latch != null && !BuildKeys.isHeld(latch)) {
            latch = null;
        }
    }

    protected abstract int count();

    protected abstract boolean enabled(int i);

    /** The entry currently in use (white edge). */
    protected boolean active(int i) {
        return false;
    }

    protected Look look(int i) {
        return this.active(i) ? Look.CURRENT : this.enabled(i) ? Look.NORMAL : Look.DIMMED;
    }

    /** Couleur du bandeau au bord de la case (matière du marteau), -1 : aucun. */
    protected int bande(int i) {
        return -1;
    }

    /** Dessine la case {@code i}, {@code (x, y)} : son milieu ; {@code alpha} de 0 à 1 (grisée). */
    protected abstract void drawEntry(GuiGraphics g, int i, float x, float y, boolean hover, float alpha);

    /** Le choix que le tutoriel des bases demande (HeraliZ) : la seule case verte. */
    protected boolean conseille(int i) {
        return false;
    }

    protected abstract void drawHub(GuiGraphics g, float cx, float cy);

    /** The line above the wheel. */
    protected abstract String heading();

    protected abstract void pick(int i);

    @Override
    public void onClose() {
        latch = this.trigger;
        super.onClose();
    }

    /** Test bench only (dev/CracHarness): keeps the wheel open as if its key were held, for screenshots. */
    public static boolean benchHold;

    @Override
    public void tick() {
        this.stock.clear();
        java.util.Arrays.fill(this.payables, (byte) 0);
        if (!benchHold && !BuildKeys.isHeld(this.trigger)) {
            this.commit();
        }
    }

    // ------------------------------------------------------------------ mesures

    @Override
    protected void initCanevas() {
        Textes.oublier();
        this.mesurer();
    }

    /**
     * Rayons et taille des images d'après le nombre de cases et la hauteur de la fenêtre. Au-delà de 12 cases, l'anneau
     * s'élargit et les images baissent un peu (34 au lieu de 38) ; au-delà de 18, elles suivent la largeur d'une case. Un seul
     * anneau : viser une direction suffit, comme dans Rust.
     */
    private void mesurer() {
        int n = Math.max(1, this.count());
        this.pops = new float[n];
        this.payables = new byte[n];
        this.rExt = Math.min(this.ch / 2F - TITRE_H, n <= 8 ? 140F : n <= 12 ? 146F : 156F);
        this.rInt = this.rExt - (n <= 8 ? 64F : n <= 12 ? 70F : 66F);
        this.rMoyeu = this.rInt - 4F;
        float large = (float) (2 * Math.PI * (this.rExt - 21F) / n) - 2 * ECART;
        this.icone = Math.min(n <= 12 ? 38F : 34F, large * 0.8F);
    }

    /** Angle of the middle of segment i, in radians from noon, clockwise (the first segment points up). */
    private double angle(int i) {
        return i * 2 * Math.PI / this.count();
    }

    /** Point de l'axe de la case {@code i} au rayon {@code r} (la case visée sort un peu). */
    protected final float axeX(int i, float r) {
        return this.cw / 2F + (r + POP * this.pops[i]) * (float) Math.sin(this.angle(i));
    }

    protected final float axeY(int i, float r) {
        return this.ch / 2F - (r + POP * this.pops[i]) * (float) Math.cos(this.angle(i));
    }

    private int pickIndex(double dx, double dy) {
        if (dx * dx + dy * dy < CENTRE * CENTRE) {
            return -1;
        }
        double a = Math.atan2(dx, -dy) + Math.PI / this.count();
        double twoPi = Math.PI * 2;
        a = (a % twoPi + twoPi) % twoPi;
        return Math.min(this.count() - 1, (int) (a / (twoPi / this.count())));
    }

    // ------------------------------------------------------------------ dessin

    @Override
    protected void rendu(GuiGraphics g, float mouseX, float mouseY, float pt) {
        float dt = this.horloge.dt();
        int n = this.count();
        float cx = this.cw / 2F, cy = this.ch / 2F;
        this.hovered = this.pickIndex(mouseX - cx, mouseY - cy);
        VertexConsumer vc = Formes.tampon(g);
        Matrix4f m = g.pose().last().pose();
        // the world stays visible, darker
        Formes.rect(vc, m, 0, 0, this.cw, this.ch, a(0, 105));
        for (int i = 0; i < n; i++) {
            this.pops[i] = Anim.lisser(this.pops[i], i == this.hovered && this.enabled(i) ? 1 : 0, dt, 24F);
            if (i != this.hovered) {
                this.caseRoue(vc, m, i, cx, cy);
            }
        }
        if (this.hovered >= 0) {
            this.caseRoue(vc, m, this.hovered, cx, cy);   // en dernier : elle sort par-dessus ses voisines
        }
        Formes.disque(vc, m, cx, cy, this.rMoyeu, a(NOIR, 235), this.px);
        Formes.arc(vc, m, cx, cy, this.rMoyeu - this.px, this.rMoyeu, 0, 1, a(BLANC, 38), this.px);
        g.flush();
        float r = (this.rInt + this.rExt - BANDE) / 2F;
        for (int i = 0; i < n; i++) {
            boolean vise = i == this.hovered;
            this.drawEntry(g, i, this.axeX(i, r), this.axeY(i, r), vise && this.enabled(i), this.look(i) != Look.DIMMED ? 1 : vise ? 0.8F : 0.42F);
        }
        this.drawHub(g, cx, cy);
        Textes.caps(g, Textes.GRAS_7, this.heading(), 1.4F, cx, cy - this.rExt - 13F, a(TEXTE, 235), Textes.CENTRE);
        g.flush();
        // 18/11 (retour du propriétaire) : plus d'aide « Relâche [touche] ou clic : choisir · [Échap] annuler » sous la roue
    }

    /** Une case : fond, contour, bandeau de sa matière. */
    private void caseRoue(VertexConsumer vc, Matrix4f m, int i, float cx, float cy) {
        double half = Math.PI / this.count(), a0 = this.angle(i) - half, a1 = this.angle(i) + half;
        float pop = POP * this.pops[i], r0 = this.rInt + pop, r1 = this.rExt + pop, e = this.px;
        Look look = this.look(i);
        int dedans, dehors, bord;
        if (i == this.hovered) {
            e = 2 * this.px;
            if (look == Look.CURRENT && !this.enabled(i)) {
                dedans = a(0x232A38, 240);   // déjà en place : rien à choisir, mais rien d'interdit
                dehors = a(0x3A465C, 240);
                bord = a(BLANC, 255);
            } else if (!this.enabled(i)) {
                dedans = a(0x2A0E0E, 238);
                dehors = a(0x551613, 238);
                bord = a(ROUGE_PALE, 255);
            } else if (look == Look.DANGER) {
                dedans = a(0x7A1310, 245);
                dehors = a(0xC9201B, 245);
                bord = a(0xFFD0CC, 255);
            } else if (look == Look.DIMMED) {
                dedans = a(0x1A2A46, 238);
                dehors = a(0x2B4878, 238);
                bord = a(0x9DBEFA, 255);
            } else {
                dedans = a(0x244C92, 245);
                dehors = a(0x3E7EE6, 245);
                bord = a(0xD9E7FF, 255);
            }
        } else if (this.conseille(i)) {
            e = 2 * this.px;
            dedans = a(0x173F26, 235);
            dehors = a(0x277042, 235);
            bord = a(0x55E07A, 255);
        } else {
            int alpha = look == Look.DIMMED ? 165 : 222;
            dedans = a(look == Look.DANGER ? 0x1B0B0B : look == Look.CURRENT ? 0x171C27 : 0x0D0F14, alpha);
            dehors = a(look == Look.DANGER ? 0x2A0F0E : look == Look.CURRENT ? 0x252D3C : 0x171A21, alpha);
            bord = look == Look.DANGER ? a(ROUGE, 120) : a(BLANC, look == Look.CURRENT ? 110 : look == Look.DIMMED ? 16 : 34);
        }
        anneau(vc, m, cx, cy, a0, a1, r0, r1, dedans, dehors);
        int bande = look == Look.CURRENT ? BLANC : i == this.hovered ? -1 : this.bande(i);
        if (bande >= 0) {
            int c = a(bande, look == Look.DIMMED ? 90 : 255);
            anneau(vc, m, cx, cy, a0, a1, r1 - BANDE, r1, c, c);
        }
        // contour, puis un pixel fondu tout autour
        int vide = bord & 0xFFFFFF;
        anneau(vc, m, cx, cy, a0, a1, r1 - e, r1, bord, bord);
        anneau(vc, m, cx, cy, a0, a1, r1, r1 + this.px, bord, vide);
        anneau(vc, m, cx, cy, a0, a1, r0, r0 + e, bord, bord);
        anneau(vc, m, cx, cy, a0, a1, r0 - this.px, r0, vide, bord);
        cote(vc, m, cx, cy, a0, 1, r0, r1, 0, e, bord, bord);
        cote(vc, m, cx, cy, a0, 1, r0, r1, -this.px, 0, vide, bord);
        cote(vc, m, cx, cy, a1, -1, r0, r1, 0, e, bord, bord);
        cote(vc, m, cx, cy, a1, -1, r0, r1, -this.px, 0, vide, bord);
    }

    /**
     * Morceau d'anneau entre les angles {@code a0} et {@code a1} (radians depuis midi, sens horaire), du rayon {@code r0} (couleur
     * {@code c0}) au rayon {@code r1} : l'écart avec les cases voisines est le même du centre au bord (bords droits parallèles).
     */
    private static void anneau(VertexConsumer vc, Matrix4f m, float cx, float cy, double a0, double a1, float r0, float r1, int c0, int c1) {
        double d0 = Math.asin(ECART / r0), d1 = Math.asin(ECART / r1);
        int n = Math.max(3, (int) Math.ceil((a1 - a0) * r1 / 5));
        float x0 = 0, y0 = 0, x1 = 0, y1 = 0;
        for (int k = 0; k <= n; k++) {
            double t = k / (double) n, b0 = a0 + d0 + (a1 - a0 - 2 * d0) * t, b1 = a0 + d1 + (a1 - a0 - 2 * d1) * t;
            float u0 = cx + r0 * (float) Math.sin(b0), v0 = cy - r0 * (float) Math.cos(b0), u1 = cx + r1 * (float) Math.sin(b1), v1 = cy - r1 * (float) Math.cos(b1);
            if (k > 0) {
                Formes.quad(vc, m, x1, y1, c1, x0, y0, c0, u0, v0, c0, u1, v1, c1);
            }
            x0 = u0;
            y0 = v0;
            x1 = u1;
            y1 = v1;
        }
    }

    /** Bande le long du bord droit d'une case ({@code sens} : 1 vers les angles croissants), de {@code e0} à {@code e1} du bord vers l'intérieur. */
    private static void cote(VertexConsumer vc, Matrix4f m, float cx, float cy, double a, int sens, float r0, float r1, float e0, float e1, int c0, int c1) {
        float s = (float) Math.sin(a), c = (float) Math.cos(a);
        float l0 = (ECART + e0) * sens, l1 = (ECART + e1) * sens;
        float x0 = cx + r0 * s, y0 = cy - r0 * c, x1 = cx + r1 * s, y1 = cy - r1 * c;
        Formes.quad(vc, m, x0 + c * l0, y0 + s * l0, c0, x1 + c * l0, y1 + s * l0, c0, x1 + c * l1, y1 + s * l1, c1, x0 + c * l1, y0 + s * l1, c1);
    }

    // ------------------------------------------------------------------ choix

    private void commit() {
        if (this.done) {
            return;
        }
        this.done = true;
        int i = this.hovered;
        this.onClose();
        if (i >= 0 && i < this.count() && this.enabled(i)) {
            this.pick(i);
        }
    }

    /** La case sous la souris au moment même du geste (pas celle de la dernière image). */
    private void viser(double mx, double my) {
        this.hovered = this.pickIndex(mx - this.cw / 2.0, my - this.ch / 2.0);
    }

    @Override
    protected boolean clic(double mx, double my, int button) {
        if (button == 0) {
            this.viser(mx, my);
            this.commit();
        }
        return true;
    }

    @Override
    protected boolean relache(double mx, double my, int button) {
        if (this.trigger.getType() == InputConstants.Type.MOUSE && this.trigger.getValue() == button) {
            this.viser(mx, my);
            this.commit();
        }
        return true;
    }

    @Override
    public boolean keyReleased(int keyCode, int scanCode, int modifiers) {
        if (this.trigger.getType() != InputConstants.Type.MOUSE && this.trigger.getValue() == keyCode) {
            this.commit();
            return true;
        }
        return super.keyReleased(keyCode, scanCode, modifiers);
    }

    // ------------------------------------------------------------------ prix

    private LocalPlayer joueur() {
        return this.minecraft == null ? null : this.minecraft.player;
    }

    /** Combien le joueur a de cette matière (tout, en créatif). */
    protected final int stock(BuildCost c) {
        LocalPlayer p = this.joueur();
        if (p == null || p.getAbilities().instabuild) {
            return Integer.MAX_VALUE;
        }
        Integer n = this.stock.get(c);
        if (n == null) {
            n = BuildClient.count(p, c);
            this.stock.put(c, n);
        }
        return n;
    }

    /** Le joueur peut payer la case {@code i}, dont voici le prix. */
    protected final boolean payable(int i, List<BuildCost> cost) {
        if (this.payables[i] == 0) {
            LocalPlayer p = this.joueur();
            this.payables[i] = (byte) (p == null || BuildClient.has(p, cost) ? 1 : 2);
        }
        return this.payables[i] == 1;
    }

    /** Côté de l'image d'une matière à côté de son nombre, écart entre deux matières. */
    private static float coteMatiere(Textes.Police p) {
        return p == Textes.GRAS_11 ? 12F : 10F;
    }

    private static final float ECART_PRIX = 4F;

    /** Largeur de {@link #prix} : matières côte à côte, ou l'une sous l'autre ({@code pile}). */
    protected static float largeurPrix(List<BuildCost> cost, Textes.Police p, boolean pile) {
        float t = coteMatiere(p), total = -ECART_PRIX, max = 0;
        for (int j = 0; j < Math.min(3, cost.size()); j++) {
            float w = Textes.largeur(p, String.valueOf(cost.get(j).count())) + t;
            total += w + ECART_PRIX;
            max = Math.max(max, w);
        }
        return pile ? max : total;
    }

    /**
     * Prix d'une case, centré sur {@code (x, y)} : pour chaque matière, son nombre (rouge s'il en manque) et son image ;
     * côte à côte, ou l'une sous l'autre ({@code pile}) quand la case est étroite.
     */
    protected final void prix(GuiGraphics g, List<BuildCost> cost, float x, float y, Textes.Police p, boolean pile) {
        float t = coteMatiere(p);
        int k = Math.min(3, cost.size());
        float px = x - largeurPrix(cost, p, pile) / 2F;
        for (int j = 0; j < k; j++) {
            BuildCost c = cost.get(j);
            String s = String.valueOf(c.count());
            float w = Textes.largeur(p, s), x0 = pile ? x - (w + t) / 2F : px, y0 = pile ? y + (j - (k - 1) / 2F) * (t - 0.5F) : y;
            Textes.ecrire(g, p, s, x0, y0, a(this.stock(c) >= c.count() ? BLANC : ROUGE, 255), Textes.GAUCHE);
            objet(g, c.icon(), x0 + w + 0.5F, y0 - t / 2F, t);
            px += w + t + ECART_PRIX;
        }
        g.flush();
    }

    /** Un objet dessiné dans un carré de {@code t}. */
    protected static void objet(GuiGraphics g, ItemStack st, float x, float y, float t) {
        g.pose().pushPose();
        g.pose().translate(x, y, 0);
        g.pose().scale(t / 16F, t / 16F, 1);
        g.renderItem(st, 0, 0);
        g.pose().popPose();
    }

    // ------------------------------------------------------------------ hub helpers

    /** Une ligne du moyeu : un titre, un texte, ou les matières à payer. */
    protected record HubLine(Component text, int argb, boolean title, List<BuildCost> couts) {
    }

    /** Title of the hub (smaller, then on two lines, when it is long). */
    protected static HubLine title(String s) {
        return new HubLine(Component.literal(s), a(BLANC, 255), true, null);
    }

    protected static HubLine line(Component c, int argb) {
        return new HubLine(c, argb, false, null);
    }

    /** Les matières à payer, en grand : image, nombre (« 3 / 16 » en rouge s'il en manque), nom, et ce que le joueur a. */
    protected static HubLine costs(List<BuildCost> cost) {
        return cost.isEmpty() ? line(Component.translatable("crac.hud.free"), a(VERT_PALE, 255)) : new HubLine(null, 0, false, cost);
    }

    /** Une matière du moyeu, prête à dessiner. */
    private record Colonne(ItemStack pile, String nombre, List<FormattedCharSequence> nom, int couleur, String etat, boolean manque) {
    }

    /** Draws the lines centred on the hub; long lines wrap. */
    protected void hub(GuiGraphics g, float cx, float cy, List<HubLine> lines) {
        float large = this.rMoyeu * 1.5F, total = 0;
        List<Object> blocs = new ArrayList<>(lines.size());
        List<Textes.Police> polices = new ArrayList<>(lines.size());
        for (HubLine l : lines) {
            Textes.Police p = Textes.TEXTE_7;
            Object bloc;
            if (l.couts() != null) {
                List<Colonne> cols = this.colonnes(l.couts(), large);
                bloc = cols;
                total += hauteur(cols) + 4;
            } else {
                String s = l.text().getString();
                if (l.title()) {
                    p = Textes.largeur(Textes.TITRE, s) <= large ? Textes.TITRE : Textes.GRAS_11;
                }
                List<FormattedCharSequence> t = Textes.lignes(p, s, large);
                bloc = t;
                total += t.size() * interligne(p) + (l.title() ? 3 : 0);
            }
            blocs.add(bloc);
            polices.add(p);
        }
        float y = cy - total / 2F;
        for (int i = 0; i < lines.size(); i++) {
            HubLine l = lines.get(i);
            Textes.Police p = polices.get(i);
            if (l.couts() != null) {
                @SuppressWarnings("unchecked")
                List<Colonne> cols = (List<Colonne>) blocs.get(i);
                y += 4;
                this.dessinerColonnes(g, cols, cx, y, large);
                y += hauteur(cols);
                continue;
            }
            for (Object o : (List<?>) blocs.get(i)) {
                Textes.ligne(g, p, (FormattedCharSequence) o, cx, y + interligne(p) / 2F, l.argb(), Textes.CENTRE);
                y += interligne(p);
            }
            y += l.title() ? 3 : 0;
        }
        g.flush();
    }

    private static float interligne(Textes.Police p) {
        return p == Textes.TITRE ? 16F : p == Textes.GRAS_11 ? 12.5F : 9.5F;
    }

    private List<Colonne> colonnes(List<BuildCost> cost, float large) {
        List<Colonne> l = new ArrayList<>(cost.size());
        LocalPlayer p = this.joueur();
        boolean compte = p != null && !p.getAbilities().instabuild;
        int k = Math.min(3, cost.size());
        for (int j = 0; j < k; j++) {
            BuildCost c = cost.get(j);
            int a = this.stock(c);
            boolean manque = a < c.count();
            ItemStack st = c.icon();
            int rarete = CaseVerre.couleurRarete(st);
            l.add(new Colonne(st, manque ? a + " / " + c.count() : String.valueOf(c.count()), Textes.lignes(k == 1 ? Textes.TEXTE_7 : Textes.TEXTE_6, c.displayName().getString(), large / k - 3),
                rarete < 0 ? TEXTE : mix(rarete, BLANC, 0.25F), !compte ? "" : manque ? Component.translatable("crac.wheel.manque", c.count() - a).getString()
                : Component.translatable("crac.wheel.have", a).getString(), manque));
        }
        return l;
    }

    private static float hauteur(List<Colonne> cols) {
        int noms = 1;
        boolean etat = false;
        for (Colonne c : cols) {
            noms = Math.max(noms, Math.min(2, c.nom().size()));
            etat |= !c.etat().isEmpty();
        }
        return cols.size() == 1 ? 24 + noms * 9.5F + (etat ? 9.5F : 0) : 21 + noms * 8F + (etat ? 9F : 0);
    }

    private void dessinerColonnes(GuiGraphics g, List<Colonne> cols, float cx, float y, float large) {
        int k = cols.size(), noms = 1;
        for (Colonne c : cols) {
            noms = Math.max(noms, Math.min(2, c.nom().size()));
        }
        float w = large / k, t = k == 1 ? 24F : 18F, pas = k == 1 ? 9.5F : 8F;
        Textes.Police petit = k == 1 ? Textes.TEXTE_7 : Textes.TEXTE_6;
        for (int j = 0; j < k; j++) {
            Colonne c = cols.get(j);
            float x = cx + (j - (k - 1) / 2F) * w;
            Textes.Police p = k == 1 && Textes.largeur(Textes.TITRE, c.nombre()) + t < w ? Textes.TITRE : Textes.largeur(Textes.GRAS_11, c.nombre()) + t + 2 <= w ? Textes.GRAS_11 : Textes.GRAS_7;
            float nw = Textes.largeur(p, c.nombre()), x0 = x - (nw + t + 2) / 2F;
            objet(g, c.pile(), x0, y, t);
            Textes.ecrire(g, p, c.nombre(), x0 + t + 2, y + t / 2F, a(c.manque() ? ROUGE : BLANC, 255), Textes.GAUCHE);
            float ly = y + t + (k == 1 ? 5F : 6F);
            for (int i = 0; i < Math.min(2, c.nom().size()); i++) {
                Textes.ligne(g, petit, c.nom().get(i), x, ly + i * pas, a(c.couleur(), 255), Textes.CENTRE);
            }
            Textes.ecrire(g, k == 1 ? (c.manque() ? Textes.GRAS_7 : petit) : c.manque() ? Textes.GRAS_6 : petit, c.etat(), x, ly + noms * pas + 0.5F, a(c.manque() ? ROUGE_PALE : ATTENUE, 255), Textes.CENTRE);
        }
    }

    /** Nom sous l'image d'une case, centré, sur deux lignes au plus ; rend le nombre de lignes. */
    protected int label(GuiGraphics g, String s, float x, float y, int argb) {
        List<FormattedCharSequence> l = Textes.lignes(Textes.GRAS_7, s, 62);
        int n = Math.min(2, l.size());
        for (int i = 0; i < n; i++) {
            Textes.ligne(g, Textes.GRAS_7, l.get(i), x, y + i * 8.5F, argb, Textes.CENTRE);
        }
        g.flush();
        return n;
    }
}
