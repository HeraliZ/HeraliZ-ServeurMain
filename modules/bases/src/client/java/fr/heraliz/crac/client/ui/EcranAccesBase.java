package fr.heraliz.crac.client.ui;

import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.crac.Config;
import fr.heraliz.crac.block.entity.ClaimBlockEntity;
import fr.heraliz.crac.client.group.GroupManageScreen;
import fr.heraliz.crac.client.kit.HzField;
import fr.heraliz.crac.client.kit.SonsUi;
import fr.heraliz.crac.client.kit.Textes;
import fr.heraliz.crac.client.kit.Ui;
import fr.heraliz.crac.network.C2SAccesBase;
import fr.heraliz.crac.network.NetworkHandler;
import fr.heraliz.crac.network.S2CAccesBase;
import fr.heraliz.noyau.client.kit.Anim;
import fr.heraliz.noyau.client.kit.Echelle;
import fr.heraliz.noyau.client.kit.FondVerre;
import fr.heraliz.noyau.client.kit.Formes;
import fr.heraliz.noyau.client.kit.Palette;
import fr.heraliz.noyau.client.kit.Pictogrammes;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.UUID;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.components.PlayerFaceRenderer;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.resources.ResourceLocation;
import org.joml.Matrix4f;

/**
 * Armoire de la base, onglets Accès et Base (CRac 1.10.0) ; l'onglet Entretien est l'écran du stock ({@link ClaimUpkeepScreen}).
 * 23/12 : la même fenêtre que lui ({@link CadreArmoire}), et des onglets remplis de ce qui sert :
 * <ul>
 *     <li>Accès : chaque joueur avec son grade, s'il est là, et ce qu'il peut faire dans la base (portes, coffres,
 *     construction : {@link GradesClan}) ; le chef d'abord, puis les joueurs en ligne. Hors des bases de clan, le propriétaire
 *     cherche un joueur (connectés, ou déconnecté par son pseudo exact) et lui donne ou retire l'accès.</li>
 *     <li>Base : protégée ou pillable, temps que l'entretien tient encore (celui de l'écran de l'armoire, déjà connu du jeu :
 *     {@link ClaimBlockEntity#ecran()}), taille du terrain, qui est là.</li>
 * </ul>
 * Tout est décidé par le serveur, qui renvoie la liste à chaque changement.
 */
public class EcranAccesBase extends Screen {
    private static final int M = CadreArmoire.MARGE, LARGE = CadreArmoire.L - 2 * M, HAUT = CadreArmoire.CONTENU;
    /** Bas de la liste ; lignes : case et écart. Jusqu'à trois joueurs, de grandes fiches avec leurs droits écrits. */
    private static final int LISTE_BAS = CadreArmoire.H - 10, PETITE = 22, GRANDE = 52, GRANDES = 3;
    /** Champ de recherche (qui gère la liste seulement). */
    private static final int CHAMP_Y = HAUT + 5, CHAMP_H = 16;
    /** Attente après la dernière lettre tapée avant de chercher (ticks). */
    private static final int ATTENTE = 5;
    /** Durée du fondu du contenu quand on change d'onglet (ms). */
    private static final int FONDU = 130;
    private static final int BLANC = 0xFFFFFF, ROUGE = 0xFF6B6B;

    private S2CAccesBase etat;
    private long recuA;
    private boolean ongletBase;
    /** Dernier changement d'onglet (fondu du contenu) et ouverture de l'écran (barres qui se remplissent). */
    private long changeA, ouvertA;
    private int attente = -1;
    private int gauche, haut;
    private HzField recherche;
    /** Lignes prêtes à dessiner : qui a l'accès, joueurs trouvés. */
    private List<Vue> ont = List.of(), trouves = List.of();
    private int enLigne;
    /** Droits montrés : portes, coffres, construction (dans la langue du joueur). */
    private final String[] droits = {"", "", ""};
    private String enLigneSeul = "", titreListe = "", ajouter = "", texteEnLigne = "", horsLigne = "", donner = "", retirer = "", aucun = "";
    /** Défilement voulu (molette) et affiché, qui le rejoint en douceur. */
    private float cible, defile;
    private long vu;
    private List<Component> bulle;
    /** L'onglet Base est demandé (sinon Accès) : lu à la réponse du serveur. */
    private static boolean versBase;

    /** Une ligne de la liste, textes préparés. */
    private record Vue(UUID id, String nom, String sous, int couleurSous, boolean enLigne, int role, int droits) {
    }

    private EcranAccesBase(S2CAccesBase etat) {
        super(Component.translatable("crac.acces.titre"));
        this.etat = etat;
        this.recuA = this.ouvertA = Util.getMillis();
    }

    /** Réponse du serveur : met l'écran ouvert à jour, sinon l'ouvre. */
    public static void recevoir(S2CAccesBase m) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.screen instanceof EcranAccesBase e && e.etat.pos().equals(m.pos())) {
            if (!m.recherche().equals(e.etat.recherche())) {
                e.cible = 0;   // nouvelle recherche : on repart du premier
                e.defile = 0;
            }
            e.etat = m;
            e.recuA = Util.getMillis();
            e.preparer();
        } else {
            EcranAccesBase e = new EcranAccesBase(m);
            e.ongletBase = versBase;
            versBase = false;
            mc.setScreen(e);
            CadreArmoire.rendreSouris();
        }
    }

    /** Depuis l'onglet Entretien : demande l'onglet Accès (ou Base) au serveur. */
    public static void demander(BlockPos pos, boolean base) {
        versBase = base;
        NetworkHandler.CHANNEL.sendToServer(new C2SAccesBase(pos, C2SAccesBase.Action.OUVRIR, "", null));
    }

    private String cherche() {
        return this.recherche == null ? this.etat.recherche() : this.recherche.getValue();
    }

    private void envoyer(C2SAccesBase.Action a, UUID cible) {
        NetworkHandler.CHANNEL.sendToServer(new C2SAccesBase(this.etat.pos(), a, this.cherche(), cible));
    }

    private static String t(String cle, Object... args) {
        return Component.translatable(cle, args).getString();
    }

    // ------------------------------------------------------------------------------------------------ préparation

    @Override
    protected void init() {
        Echelle.forcer(this, CadreArmoire.L, CadreArmoire.H);
        CadreArmoire.ouvrir();
        this.gauche = CadreArmoire.x(this.width);
        this.haut = CadreArmoire.y(this.height);
        String avant = this.cherche();
        this.recherche = null;
        if (this.etat.gerer()) {
            HzField f = new HzField(this.gauche + M, this.haut + CHAMP_Y, LARGE, CHAMP_H, 16, s -> s.matches("[A-Za-z0-9_]*"))
                .accent(Ui.accent()).placeholder(t("crac.acces.chercher")).remplacerAuFocus(false);
            f.setValue(avant);
            f.setResponder(s -> this.attente = ATTENTE);
            this.recherche = this.addRenderableWidget(f);
            f.visible = !this.ongletBase;
            if (!this.ongletBase) {
                this.setFocused(f);
                f.setFocused(true);
            }
        }
        this.ajouter = t("crac.acces.ajouter");
        this.horsLigne = t("crac.acces.hors_ligne");
        this.enLigneSeul = t("crac.gui.online");
        for (int i = 0; i < 3; i++) {
            this.droits[i] = t(DROITS[i]);
        }
        this.donner = t("crac.acces.donner");
        this.retirer = t("crac.acces.retirer");
        this.aucun = t("crac.acces.aucun");
        this.preparer();
    }

    /** Textes et ordre des lignes, refaits seulement quand le serveur envoie une liste. */
    private void preparer() {
        List<Vue> l = new ArrayList<>();
        this.enLigne = 0;
        for (S2CAccesBase.Ligne x : this.etat.ont()) {
            l.add(this.vue(x));
            if (x.enLigne()) {
                this.enLigne++;
            }
        }
        // le chef, puis ceux qui sont là, puis par pseudo
        l.sort(Comparator.comparing((Vue v) -> v.role() != S2CAccesBase.PROPRIETAIRE).thenComparing(v -> !v.enLigne())
            .thenComparing(Vue::nom, String.CASE_INSENSITIVE_ORDER));
        this.ont = l;
        List<Vue> f = new ArrayList<>();
        for (S2CAccesBase.Ligne x : this.etat.trouves()) {
            f.add(this.vue(x));
        }
        this.trouves = f;
        this.titreListe = t("crac.acces.ont", String.valueOf(this.ont.size()));
        this.texteEnLigne = t("crac.acces.en_ligne", String.valueOf(this.enLigne));
        this.cible = Math.min(this.cible, this.maxDefile());
    }

    private Vue vue(S2CAccesBase.Ligne x) {
        GradesClan.Fiche f = x.role() == S2CAccesBase.PROPRIETAIRE || x.role() == S2CAccesBase.GROUPE ? GradesClan.de(x.id()) : null;
        String grade = "";
        int couleur = Palette.ATTENUE;
        if (f != null) {
            grade = t(f.grade());
            couleur = f.rang() == 0 ? Ui.OR : f.rang() == 1 ? Palette.INFO : Palette.ATTENUE;
        } else if (x.role() == S2CAccesBase.PROPRIETAIRE) {
            grade = t("crac.acces.role.proprietaire");
            couleur = Ui.OR;
        } else if (x.role() == S2CAccesBase.GROUPE) {
            grade = t("crac.acces.role.groupe");
        }
        int droits = f != null ? f.droits() : -1;
        String nom = Textes.couper(Textes.GRAS_9, x.nom(), LARGE - 26 - (droits >= 0 ? 50 : 8));
        return new Vue(x.id(), nom, grade, couleur, x.enLigne(), x.role(), droits);
    }

    // ------------------------------------------------------------------------------------------------ liste

    /** Les joueurs trouvés remplacent la liste pendant une recherche. */
    private boolean enRecherche() {
        return this.etat.gerer() && !this.cherche().isEmpty();
    }

    private List<Vue> liste() {
        return this.enRecherche() ? this.trouves : this.ont;
    }

    private int listeHaut() {
        return HAUT + (this.etat.gerer() ? CHAMP_H + 24 : 18);
    }

    /** Hauteur d'une case de la liste. */
    private int caseH() {
        return !this.etat.gerer() && this.ont.size() <= GRANDES ? GRANDE : PETITE;
    }

    /** Écart entre deux cases. */
    private static int ecart(int h) {
        return h == GRANDE ? 4 : 2;
    }

    private float maxDefile() {
        int h = this.caseH();
        return Math.max(0, this.liste().size() * (h + ecart(h)) - ecart(h) - (LISTE_BAS - this.listeHaut()));
    }

    private String boutonDe(Vue v) {
        if (!this.etat.gerer()) {
            return null;
        }
        return v.role() == S2CAccesBase.TROUVE ? this.donner : v.role() == S2CAccesBase.ACCES ? this.retirer : null;
    }

    private static float largeurBouton(String s) {
        return Textes.largeurCaps(Textes.GRAS_6, s, 0.6F) + 14;
    }

    /** Ligne sous la souris, -1 sinon. */
    private int ligneSous(double mx, double my) {
        double rx = mx - this.gauche - M, ry = my - this.haut;
        if (this.ongletBase || rx < 0 || rx >= LARGE || ry < this.listeHaut() || ry >= LISTE_BAS) {
            return -1;
        }
        double y = ry - this.listeHaut() + this.defile;
        int h = this.caseH(), pas = h + ecart(h), i = (int) (y / pas);
        return i < this.liste().size() && y - i * pas < h ? i : -1;
    }

    // ------------------------------------------------------------------------------------------------ dessin

    @Override
    public void tick() {
        if (this.recherche != null) {
            this.recherche.tick();
        }
        if (this.attente > 0 && --this.attente == 0) {
            this.attente = -1;
            this.envoyer(C2SAccesBase.Action.CHERCHER, null);
        }
    }

    @Override
    public void render(GuiGraphics g, int mx, int my, float pt) {
        this.bulle = null;
        FondVerre.dessiner(g, this.width, this.height);
        CadreArmoire.dessiner(g, this.font, this.gauche, this.haut, this.ongletBase ? CadreArmoire.BASE : CadreArmoire.ACCES, mx, my);
        float vis = Anim.sortie(Anim.progression(this.changeA, FONDU));
        if (vis < 1F) {
            g.setColor(1F, 1F, 1F, 0.15F + 0.85F * vis);
        }
        if (this.ongletBase) {
            this.renduBase(g, mx, my);
        } else {
            this.renduAcces(g, mx, my, pt);
        }
        g.flush();
        g.setColor(1F, 1F, 1F, 1F);
        if (this.bulle != null) {
            Ui.tooltip(g, this.font, this.bulle, mx, my, Ui.accent());
        }
    }

    private void renduAcces(GuiGraphics g, int mx, int my, float pt) {
        long m = Util.getMillis();
        this.defile = Anim.lisser(this.defile, this.cible, this.vu == 0 ? 1F : (m - this.vu) / 1000F, 20F);
        if (Math.abs(this.defile - this.cible) < 0.3F) {
            this.defile = this.cible;
        }
        this.vu = m;
        int x = this.gauche + M, y = this.haut;
        super.render(g, mx, my, pt);   // champ de recherche

        boolean trouve = this.enRecherche();
        float cy = y + this.listeHaut() - 8;
        Textes.caps(g, Textes.GRAS_6, trouve ? this.ajouter : this.titreListe, 0.7F, x, cy, Palette.argb(Palette.ATTENUE, 255), Textes.GAUCHE);
        if (!trouve) {
            float w = Textes.ecrire(g, Textes.TEXTE_7, this.texteEnLigne, x + LARGE, cy, Palette.argb(Palette.clair(Palette.OK, 0.2F), 255), Textes.DROITE);
            g.flush();
            VertexConsumer vc = Formes.tampon(g);
            Formes.disque(vc, g.pose().last().pose(), x + LARGE - w - 4.5F, cy, 1.7F, Palette.argb(Palette.OK, 255), Formes.pixel());
            g.flush();
        }
        List<Vue> l = this.liste();
        int top = y + this.listeHaut(), bas = y + LISTE_BAS, survol = this.ligneSous(mx, my);
        if (l.isEmpty()) {
            if (trouve && this.attente < 0) {
                Textes.ecrire(g, Textes.TEXTE_9, this.aucun, x + LARGE / 2F, top + 26, Palette.argb(Palette.ATTENUE, 255), Textes.CENTRE);
            }
            return;
        }
        g.enableScissor(x, top, x + LARGE, bas);
        int h = this.caseH(), pas = h + ecart(h);
        int premier = Math.max(0, (int) (this.defile / pas)), dernier = Math.min(l.size(), (int) ((this.defile + bas - top) / pas) + 1);
        for (int i = premier; i < dernier; i++) {
            int ly = top + Math.round(i * pas - this.defile);
            if (h == GRANDE) {
                this.fiche(g, l.get(i), x, ly);
            } else {
                this.ligne(g, l.get(i), x, ly, i == survol, mx, my);
            }
        }
        g.disableScissor();
        float max = this.maxDefile();
        if (max > 0) {
            VertexConsumer vc = Formes.tampon(g);
            Matrix4f mat = g.pose().last().pose();
            float vue = bas - top, pouce = Math.max(14, vue * vue / (vue + max)), py = top + (vue - pouce) * this.defile / max, bx = x + LARGE + 4;
            Formes.rect(vc, mat, bx, top, bx + 1.5F, bas, Palette.argb(BLANC, 16));
            Formes.rect(vc, mat, bx, py, bx + 1.5F, py + pouce, Palette.argb(BLANC, 110));
            g.flush();
        }
    }

    /** Une ligne : tête (pastille verte s'il est là), pseudo, grade, et à droite ses droits ou le bouton. */
    private void ligne(GuiGraphics g, Vue v, int x, int y, boolean survol, int mx, int my) {
        VertexConsumer vc = Formes.tampon(g);
        Matrix4f m = g.pose().last().pose();
        Formes.rect(vc, m, x, y, x + LARGE, y + PETITE, Palette.argb(BLANC, survol ? 20 : 10));
        g.flush();
        float a = v.enLigne() ? 1F : 0.5F;
        ResourceLocation peau = GroupManageScreen.skinFor(v.id());
        PlayerFaceRenderer.draw(g, peau, x + 3, y + 3, 16);
        if (!v.enLigne()) {
            g.fill(x + 3, y + 3, x + 19, y + 19, Palette.argb(Palette.VERRE, 150));
        }
        vc = Formes.tampon(g);
        if (v.enLigne()) {
            Formes.disque(vc, m, x + 19F, y + 18.5F, 3.1F, 0xFF15171D, Formes.pixel());
            Formes.disque(vc, m, x + 19F, y + 18.5F, 2.1F, Palette.argb(Palette.OK, 255), Formes.pixel());
        }
        String bouton = this.boutonDe(v);
        if (bouton == null && v.droits() >= 0) {
            this.droits(vc, m, v, x, y, mx, my);
        }
        g.flush();

        float tx = x + 26;
        boolean seul = v.sous().isEmpty() && v.enLigne();
        Textes.ecrire(g, Textes.GRAS_9, v.nom(), tx, y + (seul ? 11F : 7.6F), Palette.argb(BLANC, Math.round(255 * (v.enLigne() ? 1F : 0.72F))), Textes.GAUCHE);
        float w = v.sous().isEmpty() ? 0 : Textes.ecrire(g, Textes.TEXTE_7, v.sous(), tx, y + 15.8F, Palette.argb(v.couleurSous(), Math.round(255 * Math.max(0.8F, a))), Textes.GAUCHE);
        if (!v.enLigne()) {
            Textes.ecrire(g, Textes.TEXTE_7, w == 0 ? this.horsLigne : " · " + this.horsLigne, tx + w, y + 15.8F, Palette.argb(Palette.TRES_ATTENUE, 255), Textes.GAUCHE);
        }
        if (bouton != null) {
            float bw = largeurBouton(bouton), bx = x + LARGE - 4 - bw;
            boolean dessus = survol && mx >= bx;
            int c = v.role() == S2CAccesBase.TROUVE ? Palette.OK : ROUGE;
            vc = Formes.tampon(g);
            Formes.rect(vc, m, bx, y + 4, bx + bw, y + PETITE - 4, Palette.argb(c, dessus ? 70 : 28));
            Formes.bord(vc, m, bx, y + 4, bw, PETITE - 8, Formes.pixel(), Palette.argb(c, dessus ? 255 : 150));
            g.flush();
            Textes.caps(g, Textes.GRAS_6, bouton, 0.6F, bx + bw / 2F, y + PETITE / 2F, Palette.argb(Palette.clair(c, dessus ? 0.7F : 0.35F), 255), Textes.CENTRE);
        }
        g.flush();
    }

    /** Grande fiche (clan de trois joueurs au plus) : tête, pseudo, grade, et ses droits écrits. */
    private void fiche(GuiGraphics g, Vue v, int x, int y) {
        VertexConsumer vc = Formes.tampon(g);
        Matrix4f m = g.pose().last().pose();
        tuile(vc, m, x, y, LARGE, GRANDE, v.enLigne() ? Palette.OK : 0x5A5F69);
        g.flush();
        PlayerFaceRenderer.draw(g, GroupManageScreen.skinFor(v.id()), x + 10, y + 10, 32);
        if (!v.enLigne()) {
            g.fill(x + 10, y + 10, x + 42, y + 42, Palette.argb(Palette.VERRE, 150));
        }
        boolean droits = v.droits() >= 0;
        float tx = x + 52, y1 = y + (droits ? 12.5F : 20F), y2 = y1 + 12;
        Textes.ecrire(g, Textes.GRAS_11, v.nom(), tx, y1, Palette.argb(BLANC, v.enLigne() ? 255 : 190), Textes.GAUCHE);
        float w = v.sous().isEmpty() ? 0 : Textes.ecrire(g, Textes.TEXTE_7, v.sous(), tx, y2, Palette.argb(v.couleurSous(), 255), Textes.GAUCHE);
        String la = v.enLigne() ? this.enLigneSeul : this.horsLigne;
        Textes.ecrire(g, Textes.TEXTE_7, w == 0 ? la : " · " + la, tx + w, y2, Palette.argb(v.enLigne() ? Palette.clair(Palette.OK, 0.2F) : Palette.TRES_ATTENUE, 255), Textes.GAUCHE);
        if (droits) {
            vc = Formes.tampon(g);
            float pas = (LARGE - 56) / 3F;
            for (int i = 0; i < 3; i++) {
                boolean oui = (v.droits() & 1 << i) != 0;
                picto(vc, m, i, tx + 5 + i * pas, y + 40, 9.5F, Palette.argb(oui ? Palette.TEXTE : BLANC, oui ? 235 : 45));
            }
            g.flush();
            for (int i = 0; i < 3; i++) {
                boolean oui = (v.droits() & 1 << i) != 0;
                Textes.ecrire(g, Textes.TEXTE_6, this.droits[i], tx + 12 + i * pas, y + 40, Palette.argb(oui ? Palette.TEXTE : Palette.TRES_ATTENUE, oui ? 235 : 190), Textes.GAUCHE);
            }
        }
        g.flush();
    }

    private static void picto(VertexConsumer vc, Matrix4f m, int droit, float cx, float cy, float t, int c) {
        switch (droit) {
            case 0 -> Pictogrammes.centrer(vc, m, Pictogrammes.PORTE, cx, cy, t, c);
            case 1 -> Pictogrammes.centrer(vc, m, Pictogrammes.COFFRE, cx, cy, t * 1.3F, c);
            default -> Pictogrammes.centrer(vc, m, Pictogrammes.MARTEAU, cx, cy, t, c);
        }
    }

    private static final String[] DROITS = {"crac.acces.droit.portes", "crac.acces.droit.coffres", "crac.acces.droit.construire"};

    /** Portes, coffres, construction : vif quand il peut, effacé sinon ; le nom du droit au survol. */
    private void droits(VertexConsumer vc, Matrix4f m, Vue v, int x, int y, int mx, int my) {
        for (int i = 0; i < 3; i++) {
            float cx = x + LARGE - 38 + i * 14.5F, cy = y + PETITE / 2F;
            boolean oui = (v.droits() & 1 << i) != 0;
            picto(vc, m, i, cx, cy, 10F, Palette.argb(oui ? Palette.TEXTE : BLANC, oui ? 235 : 40));
            if (mx >= cx - 7 && mx < cx + 7 && my >= y && my < y + PETITE && my >= this.haut + this.listeHaut() && my < this.haut + LISTE_BAS) {
                this.bulle = List.of(Ui.lit(this.droits[i], Ui.BOLD),
                    Ui.lit(t(oui ? "crac.acces.droit.oui" : "crac.acces.droit.non"), Ui.SMALL).withStyle(s -> s.withColor(oui ? Palette.OK : ROUGE)));
            }
        }
    }

    // ------------------------------------------------------------------------------------------------ onglet Base

    private static final int T1 = HAUT + 6, TH = 46, T2 = T1 + TH + 6, T3 = T2 + TH + 6, T3H = CadreArmoire.H - 12 - T3;

    /** Tuile : fond clair, liseré de couleur à gauche. */
    private static void tuile(VertexConsumer vc, Matrix4f m, float x, float y, float w, float h, int couleur) {
        Formes.rect(vc, m, x, y, x + w, y + h, Palette.argb(BLANC, 11));
        Formes.bord(vc, m, x, y, w, h, Formes.pixel(), Palette.argb(BLANC, 20));
        if (couleur >= 0) {
            Formes.rect(vc, m, x, y, x + 2, y + h, Palette.argb(couleur, 230));
        }
    }

    private void renduBase(GuiGraphics g, int mx, int my) {
        int x = this.gauche + M, y = this.haut;
        long prot = this.etat.protection() <= 0 ? 0 : Math.max(0, this.etat.protection() - (Util.getMillis() - this.recuA));
        boolean protegee = prot > 0;
        int cProt = protegee ? Palette.OK : ROUGE;
        int minutes = this.minutes();
        boolean connu = minutes != INCONNU, usure = !Config.SPEC.isLoaded() || Config.decayEnabled.get();
        int cEnt = connu ? ClaimUpkeepScreen.couleurReste(minutes, usure) : Palette.ATTENUE;
        int demi = (LARGE - 6) / 2, x2 = x + LARGE - demi;
        float entree = Anim.sortie(Anim.progression(Math.max(this.changeA, this.ouvertA), 260));

        VertexConsumer vc = Formes.tampon(g);
        Matrix4f m = g.pose().last().pose();
        tuile(vc, m, x, y + T1, LARGE, TH, cProt);
        Pictogrammes.centrer(vc, m, protegee ? Pictogrammes.BOUCLIER : Pictogrammes.BOUCLIER_FENDU, x + 24, y + T1 + TH / 2F, 30F, Palette.argb(cProt, 255));
        tuile(vc, m, x, y + T2, LARGE, TH, cEnt);
        Pictogrammes.centrer(vc, m, Pictogrammes.HORLOGE, x + 24, y + T2 + TH / 2F, 28F, Palette.argb(cEnt, 255));
        if (connu) {
            float part = minutes < 0 ? 1F : (float) Math.min(1.0, minutes / Math.max(1.0, Config.upkeepHours.get() * 60.0));
            float jx = x + 46, jl = LARGE - 46 - 10, jy = y + T2 + TH - 9;
            Formes.rect(vc, m, jx, jy, jx + jl, jy + 2.5F, Palette.argb(BLANC, 30));
            Formes.rect(vc, m, jx, jy, jx + jl * part * entree, jy + 2.5F, Palette.argb(cEnt, 240));
        }
        tuile(vc, m, x, y + T3, demi, T3H, -1);
        this.plan(vc, m, x + demi / 2F, y + T3 + 36F, 36F);
        tuile(vc, m, x2, y + T3, demi, T3H, -1);
        g.flush();

        // protection
        float tx = x + 46;
        int attenue = Palette.argb(Palette.ATTENUE, 255);
        Textes.caps(g, Textes.GRAS_6, t("crac.acces.base.protection"), 0.8F, tx, y + T1 + 11, attenue, Textes.GAUCHE);
        Textes.ecrire(g, Textes.TITRE, t(protegee ? "crac.acces.base.protegee_titre" : "crac.acces.base.ouverte"), tx, y + T1 + 23.5F, Palette.argb(Palette.clair(cProt, 0.25F), 255), Textes.GAUCHE);
        Textes.ecrire(g, Textes.TEXTE_7, protegee ? t("crac.acces.base.protegee", duree(prot)) : t("crac.acces.base.sans_protection"), tx, y + T1 + 36, attenue, Textes.GAUCHE);
        // entretien
        Textes.caps(g, Textes.GRAS_6, t("crac.acces.onglet.entretien"), 0.8F, tx, y + T2 + 11, attenue, Textes.GAUCHE);
        String reste = !connu ? "—" : ClaimUpkeepScreen.texteReste(minutes, usure).getString();
        Textes.Police pr = Textes.largeur(Textes.GRAS_11, reste) <= LARGE - 52 ? Textes.GRAS_11 : Textes.GRAS_9;
        Textes.ecrire(g, pr, reste, tx, y + T2 + 24, Palette.argb(Palette.clair(cEnt, 0.25F), 255), Textes.GAUCHE);
        // terrain
        float c1 = x + demi / 2F, c2 = x2 + demi / 2F;
        Textes.caps(g, Textes.GRAS_6, t("crac.acces.base.terrain"), 0.8F, c1, y + T3 + 9, attenue, Textes.CENTRE);
        String cote = String.valueOf(2 * this.etat.rayon() + 1);
        Textes.ecrire(g, Textes.GRAS_9, t("crac.acces.base.terrain_val", cote, cote), c1, y + T3 + T3H - 9, Palette.argb(BLANC, 255), Textes.CENTRE);
        // clan
        Textes.caps(g, Textes.GRAS_6, t("crac.acces.base.groupe"), 0.8F, c2, y + T3 + 9, attenue, Textes.CENTRE);
        Textes.ecrire(g, Textes.GRAS_9, Textes.couper(Textes.GRAS_9, this.etat.base(), demi - 10), c2, y + T3 + 20, Palette.argb(BLANC, 255), Textes.CENTRE);
        g.flush();
        this.tetes(g, x2, y + T3 + 28, demi);
        Textes.ecrire(g, Textes.TEXTE_7, t("crac.acces.en_ligne_sur", String.valueOf(this.enLigne), String.valueOf(this.ont.size())), c2, y + T3 + T3H - 9, Palette.argb(Palette.clair(Palette.OK, 0.2F), 255), Textes.CENTRE);
        g.flush();
        if (mx >= x && mx < x + demi && my >= y + T3 && my < y + T3 + T3H) {
            this.bulle = List.of(Ui.lit(t("crac.acces.base.niveau_val", String.valueOf(this.etat.tier()), String.valueOf(this.etat.rayon())), Ui.FONT));
        }
    }

    /** Le terrain vu du dessus : son carré, l'armoire au milieu, et la règle de sa largeur. */
    private void plan(VertexConsumer vc, Matrix4f m, float cx, float cy, float t) {
        float r = t / 2F, px = Formes.pixel();
        Formes.rect(vc, m, cx - r, cy - r, cx + r, cy + r, Palette.argb(Palette.INFO, 22));
        for (int i = 1; i < 6; i++) {
            float d = -r + t * i / 6F;
            Formes.rect(vc, m, cx + d, cy - r, cx + d + px, cy + r, Palette.argb(BLANC, 18));
            Formes.rect(vc, m, cx - r, cy + d, cx + r, cy + d + px, Palette.argb(BLANC, 18));
        }
        Formes.bord(vc, m, cx - r, cy - r, t, t, 0.75F, Palette.argb(Palette.INFO, 200));
        Formes.rect(vc, m, cx - 2.5F, cy - 2.5F, cx + 2.5F, cy + 2.5F, Palette.argb(Palette.TEXTE, 255));
    }

    /** Têtes des joueurs (ceux qui sont là d'abord), sur deux rangées au plus ; « +4 » pour les autres. */
    private void tetes(GuiGraphics g, int x, int y, int large) {
        int t = 11, pas = 13, par = 6, max = 2 * par, n = Math.min(max, this.ont.size());
        boolean plus = this.ont.size() > max;
        for (int r = 0, i = 0; i < n; r++) {
            int ici = Math.min(par, n - i), x0 = x + (large - (ici * pas - (pas - t))) / 2;
            for (int k = 0; k < ici; k++, i++) {
                Vue v = this.ont.get(i);
                int tx = x0 + k * pas, ty = y + r * pas;
                if (plus && i == max - 1) {
                    g.fill(tx, ty, tx + t, ty + t, Palette.argb(BLANC, 24));
                    Textes.ecrire(g, Textes.GRAS_6, "+" + (this.ont.size() - max + 1), tx + t / 2F, ty + t / 2F, Palette.argb(BLANC, 230), Textes.CENTRE);
                    continue;
                }
                PlayerFaceRenderer.draw(g, GroupManageScreen.skinFor(v.id()), tx, ty, t);
                if (!v.enLigne()) {
                    g.fill(tx, ty, tx + t, ty + t, Palette.argb(Palette.VERRE, 170));
                }
            }
        }
        g.flush();
    }

    private static final int INCONNU = Integer.MIN_VALUE;

    /** Minutes d'entretien restantes, décomptées depuis le dernier envoi de l'armoire ; -1 : rien à payer. */
    private int minutes() {
        if (this.minecraft == null || this.minecraft.level == null || !(this.minecraft.level.getBlockEntity(this.etat.pos()) instanceof ClaimBlockEntity be)) {
            return INCONNU;
        }
        CompoundTag e = be.ecran();
        if (!e.contains("Min")) {
            return INCONNU;
        }
        int min = e.getInt("Min");
        return min < 0 ? -1 : (int) Math.max(0L, (min * 60L - (this.minecraft.level.getGameTime() - be.ecranRecuA()) / 20L + 59L) / 60L);
    }

    /** « 3 j 21 h », « 5 h 20 min », « 42 min ». */
    private static String duree(long ms) {
        long s = Math.max(0L, ms / 1000L);
        long j = s / 86_400L, h = s % 86_400L / 3600L, m = s % 3600L / 60L;
        if (j > 0) {
            return t("crac.duree.jh", String.valueOf(j), String.valueOf(h));
        }
        return h > 0 ? t("crac.duree.hm", String.valueOf(h), String.valueOf(m)) : t("crac.duree.m", String.valueOf(Math.max(1, m)));
    }

    // ------------------------------------------------------------------------------------------------ souris, clavier

    @Override
    public boolean mouseClicked(double mx, double my, int bouton) {
        if (bouton != 0) {
            return super.mouseClicked(mx, my, bouton);
        }
        if (CadreArmoire.surCroix(this.gauche, this.haut, mx, my)) {
            this.onClose();
            return true;
        }
        int o = CadreArmoire.onglet(this.gauche, this.haut, mx, my);
        if (o == CadreArmoire.ENTRETIEN) {
            CadreArmoire.clic();
            this.envoyer(C2SAccesBase.Action.ENTRETIEN, null);
            return true;
        }
        if (o > 0) {
            boolean base = o == CadreArmoire.BASE;
            if (base != this.ongletBase) {
                SonsUi.clic(0.6F);
                this.ongletBase = base;
                this.changeA = Util.getMillis();
                if (this.recherche != null) {
                    this.recherche.visible = !base;
                    this.recherche.setFocused(!base);
                    this.setFocused(base ? null : this.recherche);
                }
            }
            return true;
        }
        int i = this.ligneSous(mx, my);
        if (i >= 0) {
            Vue v = this.liste().get(i);
            String b = this.boutonDe(v);
            if (b != null && mx >= this.gauche + M + LARGE - 4 - largeurBouton(b)) {
                SonsUi.clic(0.6F);
                this.envoyer(v.role() == S2CAccesBase.TROUVE ? C2SAccesBase.Action.DONNER : C2SAccesBase.Action.RETIRER, v.id());
                return true;
            }
        }
        return super.mouseClicked(mx, my, bouton);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double delta) {
        if (!this.ongletBase) {
            this.cible = (float) Math.max(0, Math.min(this.maxDefile(), this.cible - delta * (this.caseH() + ecart(this.caseH()))));
        }
        return true;
    }

    @Override
    public boolean keyPressed(int key, int scan, int mods) {
        if (this.recherche != null && !this.ongletBase && (key == 257 || key == 335)) {   // Entrée : chercher tout de suite
            this.attente = -1;
            this.envoyer(C2SAccesBase.Action.CHERCHER, null);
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
