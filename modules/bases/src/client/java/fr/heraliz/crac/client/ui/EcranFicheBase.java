package fr.heraliz.crac.client.ui;

import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.crac.build.client.BuildIcons;
import fr.heraliz.crac.build.client.PlanRadialScreen;
import fr.heraliz.crac.client.kit.Onglets;
import fr.heraliz.crac.client.kit.SonsUi;
import fr.heraliz.crac.client.kit.Textes;
import fr.heraliz.crac.client.kit.Ui;
import fr.heraliz.crac.network.S2CFicheBase;
import fr.heraliz.noyau.client.kit.Anim;
import fr.heraliz.noyau.client.kit.CaseVerre;
import fr.heraliz.noyau.client.kit.Echelle;
import fr.heraliz.noyau.client.kit.FondVerre;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.Palette;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.Util;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.Items;
import net.minecraftforge.registries.ForgeRegistries;
import org.joml.Matrix4f;

/**
 * Fiche technique des bases ({@code /base info}) : onglets Poser, Améliorer, Réparer, Entretien et Raids. Rien n'est calculé
 * ici : les chiffres viennent du serveur ({@link S2CFicheBase}).
 * <p>23/12 (retour du propriétaire : texte minuscule, moitié de l'écran vide) : une grande carte par matière, à la même place
 * dans tous les onglets : son image, son nom, sa solidité en barre, puis les objets en grand avec leur nombre, et sous chacun
 * où le trouver : son prix en hérals chez le Bâtisseur, ou « sur la carte ». Onglet Poser : une tuile par pièce (image, prix en
 * brindilles), autant qu'il y en a. Le nom d'un objet a la couleur de sa rareté ; son infobulle au survol. Une seule règle
 * courte sous les onglets.
 */
public class EcranFicheBase extends Screen {
    private static final int L = 452, H = 238, M = 14, LARGE = L - 2 * M;
    private static final int ONGLETS_Y = 29, ONGLETS_H = 16, FILET = 45, CARTES_Y = 64, CARTES_H = H - 12 - CARTES_Y, ECART = 8;
    private static final float REGLE_CY = 55F;
    private static final int BLANC = 0xFFFFFF, ROUGE = 0xFF8A80;
    private static final String[] ONGLETS = {"poser", "ameliorer", "reparer", "entretien", "raids"};
    private static final int POSER = 0, AMELIORER = 1, REPARER = 2, ENTRETIEN = 3, RAIDS = 4;

    private final S2CFicheBase fiche;
    private final Onglets onglets = new Onglets();
    private int onglet = AMELIORER;
    private long changeA = Util.getMillis();
    private int gauche, haut;
    private String titre = "", regle = "";
    /** Cartes de l'onglet, textes et objets préparés à l'ouverture et à chaque changement d'onglet. */
    private List<Carte> cartes = List.of();
    private List<Tuile> tuiles = List.of();
    /** Objet sous la souris (infobulle dessinée en dernier). */
    private ItemStack survole = ItemStack.EMPTY;

    /** Un objet et son nombre ; nom en lignes, et où le trouver (prix, ou « sur la carte »). */
    private record Objet(ItemStack pile, String nombre, List<FormattedCharSequence> nom, int couleur, String source, int couleurSource) {
    }

    /** Une matière : image, nom, solidité, objets ; {@code nombres} : explosifs (onglet Raids). */
    private record Carte(ResourceLocation image, String nom, int couleur, String solidite, float part, List<Objet> objets, String[] nombres) {
    }

    /** Une pièce à poser et son prix. */
    private record Tuile(ResourceLocation image, List<FormattedCharSequence> nom, List<Objet> prix) {
    }

    public EcranFicheBase(S2CFicheBase fiche) {
        super(Component.translatable("crac.fiche.titre"));
        this.fiche = fiche;
    }

    private static String t(String cle, Object... args) {
        return Component.translatable(cle, args).getString();
    }

    // ------------------------------------------------------------------------------------------------ préparation

    @Override
    protected void init() {
        Echelle.forcer(this, L, H);
        Textes.oublier();
        this.gauche = (this.width - L) / 2;
        this.haut = (this.height - H) / 2;
        this.titre = t("crac.fiche.titre");
        String[] n = new String[ONGLETS.length];
        for (int i = 0; i < n.length; i++) {
            n[i] = t("crac.fiche.onglet." + ONGLETS[i]);
        }
        this.onglets.noms(n);
        this.preparer();
    }

    private void preparer() {
        this.cartes = List.of();
        this.tuiles = List.of();
        this.regle = Textes.couper(Textes.TEXTE_7, this.regleDe(this.onglet), LARGE);
        if (this.onglet == POSER) {
            List<Tuile> l = new ArrayList<>();
            float w = tuileL(this.fiche.poses().size()) - 8;
            List<S2CFicheBase.Pose> poses = new ArrayList<>(this.fiche.poses());
            poses.sort(java.util.Comparator.comparingInt(p -> PlanRadialScreen.rang(p.piece())));   // même ordre que dans la roue
            for (S2CFicheBase.Pose p : poses) {
                List<Objet> prix = new ArrayList<>();
                for (S2CFicheBase.Cout c : p.couts()) {
                    this.ajouter(prix, c, 60);
                }
                l.add(new Tuile(new ResourceLocation("crac", "textures/gui/pieces/" + p.piece() + ".png"), Textes.lignes(Textes.GRAS_6, t("piece.crac." + p.piece()), w), prix));
            }
            this.tuiles = l;
            return;
        }
        int max = 1;
        for (S2CFicheBase.Palier p : this.fiche.paliers()) {
            max = Math.max(max, p.pvMur());
        }
        List<S2CFicheBase.Palier> montres = new ArrayList<>();
        for (S2CFicheBase.Palier p : this.fiche.paliers()) {
            if (this.onglet != AMELIORER || !p.ameliorer().isEmpty()) {
                montres.add(p);
            }
        }
        List<Carte> l = new ArrayList<>();
        for (S2CFicheBase.Palier p : montres) {
            List<Objet> o = new ArrayList<>();
            String[] nombres = null;
            float w = carteL(montres.size());
            switch (this.onglet) {
                case AMELIORER -> {
                    for (S2CFicheBase.Cout c : p.ameliorer()) {
                        this.ajouter(o, c, w - 48);
                    }
                }
                case REPARER -> {
                    for (S2CFicheBase.Cout c : p.reparer()) {
                        this.ajouter(o, c, w - 10);
                    }
                }
                case ENTRETIEN -> this.ajouter(o, p.entretien(), w - 10);
                default -> {
                    nombres = new String[]{String.valueOf(p.c4()), String.valueOf(p.charges())};
                    o.add(new Objet(new ItemStack(fr.heraliz.crac.registry.ModItems.C4_ITEM.get()), "", Textes.lignes(Textes.TEXTE_7, t("crac.fiche.col.c4"), w - 40), BLANC, "", 0));
                    o.add(new Objet(new ItemStack(fr.heraliz.crac.registry.ModItems.EXPLOSIVE_CHARGE.get()), "", Textes.lignes(Textes.TEXTE_7, t("crac.fiche.col.charges"), w - 40), BLANC, "", 0));
                }
            }
            l.add(new Carte(new ResourceLocation("crac", "textures/gui/tiers/" + p.id() + ".png"), t("tier.crac." + p.id()), couleur(p.id()), t("crac.fiche.pv", nombre(p.pvMur())),
                Math.max(0.02F, p.pvMur() / (float) max), o, nombres));
        }
        this.cartes = l;
    }

    /** La seule règle écrite de chaque onglet. */
    private String regleDe(int o) {
        switch (o) {
            case POSER:
                return t("crac.fiche.poser.pied1");
            case AMELIORER: {
                boolean meme = true;
                for (S2CFicheBase.Palier p : this.fiche.paliers()) {
                    meme &= p.memePartout();
                }
                return t(meme ? "crac.fiche.ameliorer.aide" : "crac.fiche.ameliorer.aide_mur");
            }
            case REPARER:
                return t("crac.fiche.reparer.aide", String.valueOf(this.fiche.reparePourcent()), dixiemes(this.fiche.repareSecondes()));
            case ENTRETIEN: {
                String a = t("crac.fiche.entretien.aide", dixiemes(this.fiche.entretienHeures())), b = a + " " + t("crac.fiche.entretien.pied");
                return Textes.largeur(Textes.TEXTE_7, b) <= LARGE ? b : a;
            }
            default: {
                String a = t("crac.fiche.raids.pied"), b = a + " " + t("crac.fiche.raids.aide", nombre(this.fiche.degatsC4()), nombre(this.fiche.degatsCharge()));
                return Textes.largeur(Textes.TEXTE_7, b) <= LARGE ? b : a;
            }
        }
    }

    private void ajouter(List<Objet> l, S2CFicheBase.Cout c, float place) {
        Item i = objet(c.objet());
        if (i == Items.AIR || c.nombre() <= 0) {
            return;
        }
        ItemStack st = new ItemStack(i);
        int rarete = CaseVerre.couleurRarete(st);
        Integer prix = this.fiche.prix().get(c.objet());
        boolean vendu = prix != null;
        l.add(new Objet(st, nombre(c.nombre()), Textes.lignes(Textes.TEXTE_7, st.getHoverName().getString(), place), rarete < 0 ? Palette.TEXTE : Palette.clair(rarete, 0.25F),
            vendu ? t("crac.fiche.herals", nombre(prix * c.nombre())) : this.fiche.prix().isEmpty() ? "" : t("crac.fiche.sur_carte"), vendu ? Ui.OR : Palette.INFO));
    }

    /** « 1 250 » : milliers séparés par une espace (celle de la police, juste à la taille des petits textes). */
    private static String nombre(int n) {
        String s = Integer.toString(n);
        StringBuilder b = new StringBuilder(s);
        for (int i = s.length() - 3; i > 0; i -= 3) {
            b.insert(i, ' ');
        }
        return b.toString();
    }

    /** « 3 », « 2,5 ». */
    private static String dixiemes(float v) {
        int d = Math.round(v * 10);
        return d % 10 == 0 ? String.valueOf(d / 10) : d / 10 + (Ui.french() ? "," : ".") + d % 10;
    }

    /** Couleur d'une matière (fiche, roue du marteau). */
    public static int couleur(String palier) {
        return switch (palier) {
            case "wood" -> 0xC8965A;
            case "stone" -> 0xB4B4AE;
            case "metal" -> 0x8CAAC8;
            case "armored" -> 0xDCB450;
            default -> 0xB9A36E;
        };
    }

    private static Item objet(String id) {
        ResourceLocation rl = ResourceLocation.tryParse(id);
        Item i = rl == null ? null : ForgeRegistries.ITEMS.getValue(rl);
        return i == null ? Items.AIR : i;
    }

    // ------------------------------------------------------------------------------------------------ mise en page

    private static float carteL(int n) {
        return (LARGE - (n - 1) * ECART) / (float) Math.max(1, n);
    }

    /** Tuiles de pièces : six par rangée (quatre s'il y en a peu). */
    private static int parRangee(int n) {
        return n <= 8 ? 4 : 6;
    }

    private static float tuileL(int n) {
        int c = parRangee(n);
        return (LARGE - (c - 1) * 6) / (float) c;
    }

    // ------------------------------------------------------------------------------------------------ dessin

    @Override
    public void render(GuiGraphics g, int mx, int my, float pt) {
        this.survole = ItemStack.EMPTY;
        FondVerre.dessiner(g, this.width, this.height);
        int x = this.gauche, y = this.haut;
        Ui.glass(g, x, y, L, H, 214);
        Ui.titre(g, this.font, this.titre, x + M, y + 9);
        Ui.croix(g, this.font, x + L - 8 - Ui.CROIX, y + 8, this.surCroix(mx, my));
        VertexConsumer vc = Formes.tampon(g);
        Formes.rect(vc, g.pose().last().pose(), x + M, y + 28, x + L - M, y + 28 + Formes.pixel(), Palette.argb(BLANC, 26));
        this.onglets.dessiner(g, x + M, y + 36.5F, y + FILET, x + L - M, this.onglet, this.ongletSous(mx, my));

        float vis = Anim.sortie(Anim.progression(this.changeA, 130)), barre = Anim.sortie(Anim.progression(this.changeA, 320));
        if (vis < 1F) {
            g.setColor(1F, 1F, 1F, 0.15F + 0.85F * vis);
        }
        Textes.ecrire(g, Textes.TEXTE_7, this.regle, x + M, y + REGLE_CY, Palette.argb(Palette.ATTENUE, 255), Textes.GAUCHE);
        g.flush();
        if (this.onglet == POSER) {
            this.dessinerTuiles(g, mx, my);
        } else {
            float w = carteL(this.cartes.size());
            for (int i = 0; i < this.cartes.size(); i++) {
                this.carte(g, this.cartes.get(i), x + M + i * (w + ECART), y + CARTES_Y, w, barre, mx, my);
            }
        }
        g.flush();
        g.setColor(1F, 1F, 1F, 1F);
        if (!this.survole.isEmpty()) {
            g.renderTooltip(this.font, this.survole, mx, my);
        }
    }

    /** Une matière : bande de sa couleur, image, nom, solidité, puis ses objets. */
    private void carte(GuiGraphics g, Carte c, float x, float y, float w, float barre, int mx, int my) {
        boolean survol = mx >= x && mx < x + w && my >= y && my < y + CARTES_H;
        VertexConsumer vc = Formes.tampon(g);
        Matrix4f m = g.pose().last().pose();
        float px = Formes.pixel(), cx = x + w / 2F;
        Formes.rect(vc, m, x, y, x + w, y + CARTES_H, Palette.argb(BLANC, survol ? 17 : 11));
        Formes.degradeV(vc, m, x, y, x + w, y + 46, Palette.argb(c.couleur(), survol ? 52 : 38), Palette.argb(c.couleur(), 0));
        Formes.bord(vc, m, x, y, w, CARTES_H, px, Palette.argb(BLANC, survol ? 44 : 22));
        Formes.rect(vc, m, x, y, x + w, y + 2, Palette.argb(c.couleur(), 255));
        float jx = x + 10, jl = w - 20, jy = y + 72;
        Formes.rect(vc, m, jx, jy, jx + jl, jy + 4, Palette.argb(BLANC, 28));
        Formes.rect(vc, m, jx, jy, jx + jl * c.part() * barre, jy + 4, Palette.argb(c.couleur(), 255));
        Formes.rect(vc, m, x + 10, y + 83, x + w - 10, y + 83 + px, Palette.argb(BLANC, 22));
        g.flush();
        BuildIcons.draw(g, c.image(), cx - 18, y + 8, 36, 1F);
        Textes.ecrire(g, Textes.largeur(Textes.GRAS_11, c.nom()) <= w - 6 ? Textes.GRAS_11 : Textes.GRAS_9, c.nom(), cx, y + 53, Palette.argb(Palette.clair(c.couleur(), 0.3F), 255), Textes.CENTRE);
        Textes.ecrire(g, Textes.GRAS_7, c.solidite(), cx, y + 64.5F, Palette.argb(BLANC, 235), Textes.CENTRE);
        g.flush();
        if (c.nombres() != null) {
            this.explosifs(g, c, x, y, w, mx, my);
        } else if (c.objets().isEmpty()) {
            Textes.ecrire(g, Textes.GRAS_9, t("crac.fiche.gratuit"), cx, y + (83 + CARTES_H) / 2F, Palette.argb(Palette.clair(Palette.OK, 0.2F), 255), Textes.CENTRE);
        } else if (this.onglet == AMELIORER) {
            float pas = (CARTES_H - 87) / (float) Math.max(2, c.objets().size());
            for (int i = 0; i < c.objets().size(); i++) {
                float by = y + 87 + i * pas + (pas - 30) / 2F;
                Objet o = c.objets().get(i);
                this.caseObjet(g, o, Math.round(x + 8), Math.round(by), 30, mx, my);
                this.nomObjet(g, o, x + 43, by + 15, Textes.GAUCHE);
            }
        } else {
            Objet o = c.objets().get(0);
            this.caseObjet(g, o, Math.round(cx - 20), Math.round(y + 90), 40, mx, my);
            this.nomObjet(g, o, cx, y + (130 + CARTES_H) / 2F, Textes.CENTRE);
        }
        g.flush();
    }

    /** Case de {@code t} de côté : l'objet en grand et son nombre dans le coin, comme dans l'inventaire. */
    private void caseObjet(GuiGraphics g, Objet o, int x, int y, int t, int mx, int my) {
        boolean survol = mx >= x && mx < x + t && my >= y && my < y + t;
        VertexConsumer vc = Formes.tampon(g);
        CaseVerre.dessiner(vc, g.pose().last().pose(), x, y, t, survol);
        g.flush();
        float k = t * 0.8F / 16F, d = t * 0.1F;
        g.pose().pushPose();
        g.pose().translate(x + d, y + d, 0);
        g.pose().scale(k, k, 1F);
        g.renderItem(o.pile(), 0, 0);
        g.pose().popPose();
        if (!o.nombre().isEmpty()) {
            Textes.Police p = t >= 40 ? Textes.TITRE : Textes.GRAS_11;
            float nx = x + t - 1.4F, ny = y + t - (t >= 40 ? 6.5F : 5.3F);
            g.pose().pushPose();
            g.pose().translate(0, 0, 300);   // devant l'objet
            Textes.ecrire(g, p, o.nombre(), nx + 0.5F, ny + 0.5F, 0xD0000000, Textes.DROITE);
            Textes.ecrire(g, p, o.nombre(), nx, ny, 0xFFFFFFFF, Textes.DROITE);
            g.flush();
            g.pose().popPose();
        }
        if (survol) {
            this.survole = o.pile();
        }
    }

    /** Nom de l'objet (trois lignes au plus) et où le trouver, centrés ensemble en hauteur sur {@code cy}. */
    private void nomObjet(GuiGraphics g, Objet o, float x, float cy, int align) {
        int n = Math.min(3, o.nom().size()), lignes = n + (o.source().isEmpty() ? 0 : 1);
        float pas = lignes > 3 ? 8F : 9F, ly = cy - (lignes - 1) * pas / 2F;
        for (int i = 0; i < n; i++) {
            Textes.ligne(g, Textes.TEXTE_7, o.nom().get(i), x, ly, Palette.argb(o.couleur(), 255), align);
            ly += pas;
        }
        Textes.ecrire(g, Textes.GRAS_7, o.source(), x, ly, Palette.argb(o.couleurSource(), 255), align);
    }

    /** Onglet Raids : l'explosif et combien il en faut, en grand. */
    private void explosifs(GuiGraphics g, Carte c, float x, float y, float w, int mx, int my) {
        float pas = (CARTES_H - 87) / 2F;
        for (int i = 0; i < 2; i++) {
            Objet o = c.objets().get(i);
            float by = y + 87 + i * pas + (pas - 30) / 2F, tx = x + 41;
            this.caseObjet(g, o, Math.round(x + 7), Math.round(by), 30, mx, my);
            int n = Math.min(2, o.nom().size());
            float cy = by + 15 - n * 4F;
            Textes.ecrire(g, Textes.TITRE, "× " + c.nombres()[i], tx, cy, Palette.argb(ROUGE, 255), Textes.GAUCHE);
            for (int k = 0; k < n; k++) {
                Textes.ligne(g, Textes.TEXTE_6, o.nom().get(k), tx, cy + 10 + k * 7, Palette.argb(Palette.ATTENUE, 255), Textes.GAUCHE);
            }
        }
    }

    /**
     * Onglet Poser : une tuile par pièce. Tuiles hautes (deux rangées) : l'image en grand, le nom, le prix dessous ; tuiles
     * basses (dès que les pièces sont nombreuses) : le prix passe à droite de l'image.
     */
    private void dessinerTuiles(GuiGraphics g, int mx, int my) {
        int n = this.tuiles.size(), c = parRangee(n), r = Math.max(2, (n + c - 1) / c);
        float w = tuileL(n), h = (CARTES_H - (r - 1) * 6) / (float) r;
        boolean haute = h >= 66;
        for (int i = 0; i < n; i++) {
            Tuile p = this.tuiles.get(i);
            float x = this.gauche + M + (i % c) * (w + 6), y = this.haut + CARTES_Y + (i / c) * (h + 6);
            boolean survol = mx >= x && mx < x + w && my >= y && my < y + h;
            VertexConsumer vc = Formes.tampon(g);
            Matrix4f m = g.pose().last().pose();
            Formes.rect(vc, m, x, y, x + w, y + h, Palette.argb(BLANC, survol ? 20 : 11));
            Formes.bord(vc, m, x, y, w, h, Formes.pixel(), Palette.argb(BLANC, survol ? 60 : 22));
            g.flush();
            int lignes = Math.min(2, p.nom().size());
            float nom;
            if (haute) {
                float t = Math.min(w - 16, h - 32);
                BuildIcons.draw(g, p.image(), x + (w - t) / 2F, y + 3, t, 1F);
                nom = y + h - 20.5F - (lignes - 1) * 3.5F;
                this.prix(g, p, x + w / 2F, y + h - 8.5F, true, mx, my);
            } else {
                float t = Math.min(h - 18, w - 30), centre = y + (h - 14) / 2F + 1;
                BuildIcons.draw(g, p.image(), x + 4, centre - t / 2F, t, 1F);
                nom = y + h - 8.5F - (lignes - 1) * 3.5F;
                this.prix(g, p, x + w - 5, centre, false, mx, my);
            }
            for (int j = 0; j < lignes; j++) {
                Textes.ligne(g, Textes.GRAS_6, p.nom().get(j), x + w / 2F, nom + j * 7, Palette.argb(Palette.TEXTE, 255), Textes.CENTRE);
            }
        }
    }

    /** Prix d'une pièce : « 16 » et l'image de la matière ; en ligne centrée sur {@code x}, ou l'un sous l'autre à droite. */
    private void prix(GuiGraphics g, Tuile p, float x, float cy, boolean enLigne, int mx, int my) {
        int k = p.prix().size();
        if (k == 0) {
            Textes.ecrire(g, Textes.GRAS_6, t("crac.fiche.gratuit"), x, cy, Palette.argb(Palette.clair(Palette.OK, 0.2F), 255), enLigne ? Textes.CENTRE : Textes.DROITE);
            return;
        }
        float large = -5;
        for (Objet o : p.prix()) {
            large += Textes.largeur(Textes.GRAS_9, o.nombre()) + 18;
        }
        float px = x - large / 2F;
        for (int j = 0; j < k; j++) {
            Objet o = p.prix().get(j);
            float w = Textes.largeur(Textes.GRAS_9, o.nombre()), x0 = enLigne ? px : x - w - 13, y0 = enLigne ? cy : cy + (j - (k - 1) / 2F) * 13;
            Textes.ecrire(g, Textes.GRAS_9, o.nombre(), x0, y0, Palette.argb(BLANC, 255), Textes.GAUCHE);
            g.pose().pushPose();
            g.pose().translate(x0 + w + 1.5F, y0 - 6, 0);
            g.pose().scale(0.75F, 0.75F, 1F);
            g.renderItem(o.pile(), 0, 0);
            g.pose().popPose();
            if (mx >= x0 && mx < x0 + w + 14 && my >= y0 - 6.5F && my < y0 + 6.5F) {
                this.survole = o.pile();
            }
            px += w + 18;
        }
    }

    // ------------------------------------------------------------------------------------------------ souris

    private boolean surCroix(double mx, double my) {
        return Ui.surCroix(mx, my, this.gauche + L - 8 - Ui.CROIX, this.haut + 8);
    }

    private int ongletSous(double mx, double my) {
        double ry = my - this.haut;
        return ry >= ONGLETS_Y && ry < ONGLETS_Y + ONGLETS_H ? this.onglets.sous(mx - this.gauche - M) : -1;
    }

    @Override
    public boolean mouseClicked(double mx, double my, int bouton) {
        if (bouton == 0 && this.surCroix(mx, my)) {
            this.onClose();
            return true;
        }
        int o = bouton == 0 ? this.ongletSous(mx, my) : -1;
        if (o >= 0 && o != this.onglet) {
            SonsUi.clic(0.6F);
            this.onglet = o;
            this.changeA = Util.getMillis();
            this.preparer();
        }
        return o >= 0 || super.mouseClicked(mx, my, bouton);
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
