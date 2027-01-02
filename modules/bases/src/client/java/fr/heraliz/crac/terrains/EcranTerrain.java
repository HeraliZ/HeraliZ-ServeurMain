package fr.heraliz.crac.terrains;

import fr.heraliz.crac.client.kit.SonsUi;
import fr.heraliz.crac.client.kit.Textes;
import fr.heraliz.crac.network.NetworkHandler;
import fr.heraliz.crac.terrains.DessinTerrain.Carte;
import fr.heraliz.crac.terrains.DessinTerrain.Style;
import fr.heraliz.crac.terrains.VueTerrain.Page;
import fr.heraliz.noyau.client.kit.Echelle;
import fr.heraliz.noyau.client.kit.Palette;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.Util;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.world.item.ItemStack;
import org.jetbrains.annotations.Nullable;

/**
 * Les écrans d'un terrain de clan : une question par écran, un seul bouton plein par choix. Tout vient du serveur
 * ({@link VueTerrain}) et tout repart au serveur ({@link C2STerrain}) : rien n'est décidé ici, un refus s'affiche sous le
 * panneau. Le dessin est à part ({@link DessinTerrain}) ; chaque page est parcourue une fois pour dessiner et une fois par clic.
 */
public final class EcranTerrain extends Screen {
    private static final int LARGE = 480, HAUT = 260;

    private final DessinTerrain d = new DessinTerrain();
    private final Map<String, String> textes = new HashMap<>();
    private VueTerrain vue;
    private Page page;
    /** Page d'où l'on vient (flèche de retour, Échap) ; null : on ferme. */
    @Nullable
    private Page retour;
    /** Coffre-fort plutôt que caisse, armoire plutôt qu'étagère. */
    private boolean aCle;
    /** Bouton sans retour touché une fois : il faut recommencer. */
    private String arme = "";
    /** Demande partie, réponse attendue (rien d'autre ne part pendant ce temps). */
    private long attente;
    private float gauche, haut, l, h;

    private EcranTerrain(VueTerrain v) {
        super(Component.translatable("crac.terrain.ecran.base"));
        this.montrer(v);
        this.aCle = v.place != null && v.place.meuble() != null && v.place.meuble().cle;
    }

    public static void recevoir(S2CTerrain m) {
        Minecraft mc = Minecraft.getInstance();
        VueTerrain v = m.vue();
        if (v.maj && !(mc.screen instanceof EcranTerrain e && e.page == Page.RAID && e.vue.terrain.equals(v.terrain) && e.vue.ou.equals(v.ou))) {
            return;   // nouvelles d'un raid dont l'écran n'est plus ouvert
        }
        if (mc.screen instanceof EcranTerrain e) {
            if (v.fermer) {
                e.fermer();
            } else {
                e.montrer(v);
            }
        } else if (v.reponse == null && mc.screen == null) {
            mc.setScreen(new EcranTerrain(v));
        }
    }

    private void montrer(VueTerrain v) {
        this.attente = 0;
        this.arme = "";
        if (this.vue != null && v.page == Page.DEFENSE && this.retour == Page.DEFENSE) {
            this.retour = this.vue.maison > 0 && this.venuDeLaBase ? Page.BASE : null;
        }
        if (v.maj && this.vue != null && this.vue.reponse != null && !this.vue.reussi) {
            v.reponse = this.vue.reponse;   // un refus reste lisible
        }
        this.vue = v;
        this.page = v.page;
        this.recuLe = Util.getMillis();
    }

    /** Heure où l'état est arrivé : les comptes à rebours avancent tout seuls à partir d'elle. */
    private long recuLe;

    private int reste(int ms) {
        return (int) Math.max(0, ms - (Util.getMillis() - this.recuLe));
    }

    private boolean venuDeLaBase;

    private void aller(Page p) {
        this.venuDeLaBase |= this.page == Page.BASE;
        this.retour = this.page;
        this.page = p;
        this.vue.reponse = null;
        this.arme = "";
    }

    private void fermer() {
        super.onClose();
    }

    /** Échap : la page d'avant, sinon on ferme. */
    @Override
    public void onClose() {
        if (this.retour == null) {
            this.fermer();
        } else {
            this.page = this.retour;
            this.retour = this.page != Page.BASE && this.venuDeLaBase ? Page.BASE : null;
            this.vue.reponse = null;
            this.arme = "";
        }
    }

    private void demander(C2STerrain.Action a, @Nullable Article article, String ou, int i) {
        long m = Util.getMillis();
        if (m - this.attente > 1_500) {
            this.attente = m;
            NetworkHandler.CHANNEL.sendToServer(new C2STerrain(a, this.vue.terrain, article, ou, i));
        }
    }

    /** Premier clic : « Sûr ? » ; le second agit. */
    private boolean sur(String cle) {
        if (this.arme.equals(cle)) {
            return true;
        }
        this.arme = cle;
        return false;
    }

    private String t(String cle) {
        return this.textes.computeIfAbsent(cle, c -> Component.translatable("crac.terrain.ecran." + c).getString());
    }

    private static String t(String cle, Object... args) {
        return Component.translatable("crac.terrain.ecran." + cle, args).getString();
    }

    private String nom(Article a) {
        return this.textes.computeIfAbsent(a.cle(), c -> Component.translatable(c).getString());
    }

    private String prix(Article a) {
        return DessinTerrain.nombre(Math.max(0, this.vue.prix(a).montant()));
    }

    // ---------------------------------------------------------------------------------------------- passes

    @Override
    protected void init() {
        Echelle.forcer(this, LARGE, HAUT);
        Textes.oublier();
        this.textes.clear();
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

    @Override
    public void render(GuiGraphics g, int mx, int my, float pt) {
        this.d.passe(g, mx, my);
        this.d.fond(this.width, this.height);
        this.contenu();
        if (this.vue.reponse != null && !this.vue.reussi) {
            String s = this.vue.reponse.getString();
            float w = Textes.largeur(Textes.GRAS_9, s) + 24, x = (this.width - w) / 2F, y = this.haut + this.h + 8;
            this.d.cadre(x, y, w, 20, Palette.argb(Palette.VERRE, 236), Palette.argb(DessinTerrain.ROUGE, 255));
            this.d.texte(Textes.GRAS_9, s, this.width / 2F, y + 10, 0xFF8A80, Textes.CENTRE);
        }
    }

    @Override
    public boolean mouseClicked(double mx, double my, int bouton) {
        if (bouton != 0) {
            return super.mouseClicked(mx, my, bouton);
        }
        String avant = this.arme;
        this.d.passe(null, (float) mx, (float) my);
        this.contenu();
        if (this.d.zone(this.gauche, this.haut, this.l, this.h)) {   // à côté de tout
            if (this.arme.equals(avant)) {
                this.arme = "";
            }
        } else if (this.d.zone(0, 0, this.width, this.height)) {
            this.fermer();
        } else {
            SonsUi.clic(0.6F);
        }
        return true;
    }

    private void contenu() {
        switch (this.page) {
            case PRISE -> this.prise();
            case BASE -> this.base();
            case MAISON -> this.maison();
            case CLOTURE -> this.cloture();
            case BATIMENTS -> this.batiments();
            case DEFENSE -> this.defense();
            case FUSIBLES -> this.fusibles();
            case ALARME -> this.alarme();
            case MEUBLE -> this.meuble();
            case RAID -> this.raid();
            case FONDERIE -> this.fonderie();
        }
    }

    /** Panneau centré, titre, argent du clan ; rend le haut du contenu. */
    private float cadre(String titre, float l, float contenu, boolean argent) {
        this.l = l;
        this.h = 46 + contenu + 16;
        this.gauche = Math.round((this.width - l) / 2F);
        this.haut = Math.round((this.height - this.h) / 2F);
        this.d.panneau(this.gauche, this.haut, l, this.h);
        float x = this.gauche + DessinTerrain.MARGE, cy = this.haut + 24, droite = this.gauche + l - DessinTerrain.MARGE;
        if (this.retour != null) {
            this.d.texte(Textes.TITRE, "←", x, cy, Palette.ATTENUE, Textes.GAUCHE);
            if (this.d.zone(x - 5, cy - 11, 21, 22)) {
                this.onClose();
            }
            x += 19;
        }
        float reste = droite - x;
        if (argent) {
            String s = DessinTerrain.nombre(this.vue.banque);
            this.d.montant(Textes.GRAS_9, s, droite, cy, Palette.TEXTE, Textes.DROITE, 1F);
            reste -= Textes.largeur(Textes.GRAS_9, s) + 24;
        }
        this.d.texte(Textes.TITRE, Textes.couper(Textes.TITRE, titre, reste), x, cy, Palette.TEXTE, Textes.GAUCHE);
        return this.haut + 46;
    }

    /** Écran de cartes ; rend celle dont le bouton est cliqué, ou -1. {@code bas} : hauteur gardée dessous. */
    private int cartes(String titre, List<Carte> cartes, float bas) {
        int n = cartes.size();
        float large = n * DessinTerrain.CARTE_L + (n - 1) * DessinTerrain.ECART;
        float l = Math.max(230, large + 2 * DessinTerrain.MARGE), y = this.cadre(titre, l, DessinTerrain.CARTE_H + bas, true);
        float x = this.gauche + (l - large) / 2F;
        int r = -1;
        Page la = this.page;
        for (int i = 0; i < n && this.page == la; i++) {
            if (this.d.carte(cartes.get(i), x + i * (DessinTerrain.CARTE_L + DessinTerrain.ECART), y)) {
                r = i;
            }
        }
        return r;
    }

    // ---------------------------------------------------------------------------------------------- pages

    /** Terrain libre : le prendre, ou y déménager. */
    private void prise() {
        float y = this.cadre(this.t("prise"), 250, 117, true);
        this.d.image("maison_1", this.gauche + 125, y + 38, 84, 1F);
        if (this.d.bouton(this.gauche + DessinTerrain.MARGE, y + 94, 216, 23, this.t(this.vue.demenage ? "demenager" : "prendre"),
            DessinTerrain.nombre(this.vue.prixPrise), Style.PLEIN)) {
            this.demander(C2STerrain.Action.PRENDRE, null, "", 0);
        }
    }

    private void base() {
        VueTerrain v = this.vue;
        int n = (v.dependances[0] == null ? 0 : 1) + (v.dependances[1] == null ? 0 : 1);
        Article cloture = Article.de(Article.Genre.CONTOUR, Math.max(2, v.contour));
        VueTerrain.Boitier b = v.boitier(VueTerrain.BATIMENT_MAISON);
        boolean grille = false;
        for (VueTerrain.Boitier x : v.boitiers) {
            grille |= grilles(x) > 0;
        }
        List<Carte> c = List.of(
            new Carte("maison_" + Math.max(1, v.maison), this.t("maison"), "", v.maison, 3, this.t(v.maison < 3 ? "ameliorer" : "maximum"), null, v.maison < 3 ? Style.PLEIN : Style.ETEINT, false),
            new Carte(cloture.id, this.t("cloture"), "", v.contour, 4, this.t(v.contour == 0 ? "ajouter" : v.contour < 4 ? "ameliorer" : "maximum"), null, v.contour < 4 ? Style.PLEIN : Style.ETEINT, false),
            new Carte((v.dependances[0] != null ? v.dependances[0] : v.dependances[1] != null ? v.dependances[1] : Article.GARAGE).id, this.t("batiments"), "", n, 2,
                this.t(n < 2 ? "ajouter" : "voir"), null, n < 2 ? Style.PLEIN : Style.VIDE, false),
            new Carte(grille ? "defense_grillee" : "defense", this.t("defense"), b == null ? "" : String.valueOf(b.defense()), this.t(grille ? "reparer" : "renforcer"), null, Style.PLEIN));
        int k = this.cartes(this.t("base"), c, 0);
        if (k >= 0) {
            if (k == 3 && grille && grilles(b) == 0) {   // droit au bâtiment qui en a besoin
                for (VueTerrain.Boitier x : v.boitiers) {
                    v.ou = grilles(x) > 0 ? x.ou() : v.ou;
                }
            }
            this.aller(new Page[] {Page.MAISON, Page.CLOTURE, Page.BATIMENTS, Page.DEFENSE}[k]);
        }
    }

    private void maison() {
        int la = Math.max(1, Math.min(2, this.vue.maison));
        Article apres = Article.de(Article.Genre.MAISON, la + 1);
        float y = this.cadre(this.nom(apres), 320, 167, true), x = this.gauche;
        this.d.image("maison_" + la, x + 90, y + 50, 70, 0.5F);
        this.d.image("fleche", x + 153, y + 50, 25, 1F);
        this.d.image(apres.id, x + 231, y + 48, 97, 1F);
        VueTerrain.Niveau a = this.vue.maisons[la - 1], b = this.vue.maisons[la];
        int[] plus = {b.rangements() - a.rangements(), b.etageres() - a.etageres(), b.etablis() - a.etablis(), b.fusibles() - a.fusibles()};
        String[] noms = {"gain.rangements", "gain.etageres", plus[2] == 1 ? "gain.etabli" : "gain.etablis", "gain.fusibles"};
        int n = 0;
        for (int p : plus) {
            n += p > 0 ? 1 : 0;
        }
        float pas = 286F / Math.max(1, n), cx = x + 17 + pas / 2F;
        for (int i = 0; i < 4; i++) {
            if (plus[i] > 0) {
                this.d.texte(Textes.CHIFFRE_17, "+" + plus[i], cx, y + 110, DessinTerrain.OK, Textes.CENTRE);
                this.d.texte(Textes.TEXTE_7, this.t(noms[i]), cx, y + 123, Palette.ATTENUE, Textes.CENTRE);
                cx += pas;
            }
        }
        if (this.d.bouton(x + DessinTerrain.MARGE, y + 144, 286, 23, this.t("ameliorer"), this.prix(apres), Style.PLEIN)) {
            this.demander(C2STerrain.Action.ACHETER, apres, VueTerrain.BATIMENT_MAISON, 0);
        }
    }

    /** Ce qu'il manque au clan pour acheter cet article, ou « ». */
    private String manque(Article a) {
        int m = this.vue.prix(a).maison();
        return this.vue.maison >= m ? "" : t("il_faut", this.nom(Article.de(Article.Genre.MAISON, m)));
    }

    private void cloture() {
        List<Carte> c = new ArrayList<>();
        for (int i = 1; i <= 4; i++) {
            Article a = Article.de(Article.Genre.CONTOUR, i);
            String manque = this.manque(a);
            boolean la = this.vue.contour == i;
            c.add(new Carte(a.id, this.t("cloture." + i), !manque.isEmpty() ? manque : this.vue.prix(a).defense() > 0 ? t("defense_de", this.vue.prix(a).defense()) : this.t("sans_defense"), 0, 0, la ? this.t("en_place") : "",
                la ? null : this.prix(a), la || this.vue.contour > i || !manque.isEmpty() ? Style.ETEINT : Style.PLEIN, la));
        }
        int k = this.cartes(this.t("cloture"), c, 0);
        if (k >= 0) {
            this.demander(C2STerrain.Action.ACHETER, Article.de(Article.Genre.CONTOUR, k + 1), "contour", 0);
        }
    }

    private void batiments() {
        List<Carte> c = new ArrayList<>();
        boolean complet = this.vue.dependances[0] != null && this.vue.dependances[1] != null;
        for (int i = 1; i <= 4; i++) {
            Article a = Article.de(Article.Genre.DEPENDANCE, i);
            boolean la = a == this.vue.dependances[0] || a == this.vue.dependances[1], sur = la && this.arme.equals(a.id);
            c.add(la ? new Carte(a.id, this.nom(a), this.t("construit"), 0, 0, this.t(sur ? "sur" : "demolir"), null, sur ? Style.ROUGE : Style.VIDE, true)
                : new Carte(a.id, this.nom(a), this.t("pour." + a.id), "", this.prix(a), complet ? Style.ETEINT : Style.PLEIN));
        }
        int k = this.cartes(this.t(complet ? "batiments" : "ajouter_batiment"), c, 0);
        if (k >= 0) {
            Article a = Article.de(Article.Genre.DEPENDANCE, k + 1);
            int cote = a == this.vue.dependances[0] ? 0 : a == this.vue.dependances[1] ? 1 : -1;
            if (cote < 0) {
                this.demander(C2STerrain.Action.ACHETER, a, "", 0);
            } else if (this.sur(a.id)) {
                this.demander(C2STerrain.Action.DEMOLIR, null, cote == 0 ? "gauche" : "droite", 0);
            }
        }
    }

    private static int grilles(@Nullable VueTerrain.Boitier b) {
        int n = 0;
        for (byte x : b == null ? new byte[0] : b.cases()) {
            n += x < 0 ? 1 : 0;
        }
        return n;
    }

    private String batiment(Article a) {
        return a.genre == Article.Genre.MAISON ? "maison" : a.genre == Article.Genre.CONTOUR ? "contour" : a.id;
    }

    private void defense() {
        VueTerrain.Boitier b = this.vue.boitier(this.vue.ou);
        if (b == null) {
            this.cadre(this.t("defense"), 230, 0, false);
            return;
        }
        // une case par sorte de fusible : [rang][bon, grillé] et la première case de la sorte
        int[][] n = new int[5][2], premier = new int[5][2];
        long cout = 0;
        int poses = 0, sortes = 0;
        for (int i = b.cases().length - 1; i >= 0; i--) {
            int c = b.cases()[i];
            if (c != 0) {
                int g = c < 0 ? 1 : 0, r = Math.abs(c);
                sortes += n[r][g]++ == 0 ? 1 : 0;
                premier[r][g] = i;
                poses++;
                cout += g * this.vue.prix(Article.tous()[Article.FUSIBLE_PETIT.ordinal() + r - 1]).reparation();
            }
        }
        boolean grille = cout > 0 || grilles(b) > 0, place = poses < b.cases().length;
        sortes += place && !grille ? 1 : 0;
        List<String> noms = new ArrayList<>();
        int la = 0;
        for (VueTerrain.Boitier x : this.vue.boitiers) {
            la = x == b ? noms.size() : la;
            noms.add(x.batiment().genre == Article.Genre.DEPENDANCE ? this.nom(x.batiment()) : this.t(x.batiment().genre == Article.Genre.MAISON ? "maison" : "cloture"));
        }
        noms.add(this.t("alarme"));
        float l = Math.max(300, sortes * 50.5F + 30), bas = grille ? 33 : 18;
        float y = this.cadre(this.t((grille ? "grille." : "defense.") + this.batiment(b.batiment())), l, 104 + bas + 30, grille), cx = this.gauche + l / 2F;
        String s = String.valueOf(b.defense());
        float w = Textes.largeur(Textes.CHIFFRE_40, s) + 53, x = cx - w / 2F;
        this.d.image(grille ? "defense_grillee" : "defense", x + 21.5F, y + 20, 43, 1F);
        this.d.texte(Textes.CHIFFRE_40, s, x + 53, y + 20, grille ? DessinTerrain.AMBRE : DessinTerrain.OK, Textes.GAUCHE);
        x = cx - (sortes * 50.5F - 5.5F) / 2F;
        for (int g = 1; g >= 0; g--) {
            for (int r = 4; r > 0; r--) {
                if (n[r][g] > 0) {
                    String sous = g == 1 ? this.t("grille") : "+" + Article.tous()[Article.FUSIBLE_PETIT.ordinal() + r - 1].niveau;
                    if (this.d.fusible(r, g == 1, n[r][g], sous, x, y + 47) && this.sur("fusible" + r)) {
                        this.demander(C2STerrain.Action.FUSIBLE_RETIRER, null, b.ou(), premier[r][g]);
                    }
                    if (this.arme.equals("fusible" + r) && g == 0) {
                        this.d.texte(Textes.GRAS_6, this.t("reprendre"), x + 22.5F, y + 108.5F, DessinTerrain.OR, Textes.CENTRE);
                    }
                    x += 50.5F;
                }
            }
        }
        if (place && !grille && this.d.plus(x, y + 47)) {
            this.vue.ou = b.ou();
            this.aller(Page.FUSIBLES);
        }
        y += 104;
        if (grille) {
            if (this.d.bouton(this.gauche + DessinTerrain.MARGE, y + 10, l - 2 * DessinTerrain.MARGE, 23, this.t("tout_reparer"), DessinTerrain.nombre(cout), Style.PLEIN)) {
                this.demander(C2STerrain.Action.REPARER, null, b.ou(), -1);
            }
        } else {
            this.d.texte(Textes.TEXTE_7, this.textes.computeIfAbsent("n" + poses + "/" + b.cases().length, k -> t("fusibles_sur", String.valueOf(this.compte(b)), b.cases().length)),
                cx, y + 12, Palette.ATTENUE, Textes.CENTRE);
        }
        int k = this.d.choix(noms, la, cx, y + bas + 11);
        if (k >= 0) {
            this.arme = "";
            this.vue.reponse = null;
            if (k < this.vue.boitiers.size()) {
                this.vue.ou = this.vue.boitiers.get(k).ou();
            } else {
                this.vue.ou = b.ou();
                this.aller(Page.ALARME);
            }
        }
    }

    private int compte(VueTerrain.Boitier b) {
        int n = 0;
        for (byte x : b.cases()) {
            n += x != 0 ? 1 : 0;
        }
        return n;
    }

    /** Les fusibles que le joueur a sur lui, et le petit, en vente. */
    private void fusibles() {
        int[] n = new int[5];
        if (this.minecraft.player != null) {
            for (int i = 0; i < this.minecraft.player.getInventory().getContainerSize(); i++) {
                ItemStack s = this.minecraft.player.getInventory().getItem(i);
                if (s.getItem() instanceof FusibleItem f) {
                    n[f.article.ordinal() - Article.FUSIBLE_PETIT.ordinal() + 1] += s.getCount();
                }
            }
        }
        List<Carte> c = new ArrayList<>();
        List<Article> l = new ArrayList<>();
        int tout = 0;
        for (int r = 4; r > 0; r--) {
            Article a = Article.tous()[Article.FUSIBLE_PETIT.ordinal() + r - 1];
            tout += n[r];
            if (n[r] > 0) {
                c.add(new Carte(a.id, "+" + a.niveau, t("sur_toi", n[r]), this.t("poser"), null, Style.PLEIN));
                l.add(a);
            } else if (this.vue.prix(a).montant() >= 0) {
                c.add(new Carte(a.id, "+" + a.niveau, this.t("a_acheter"), "", this.prix(a), Style.PLEIN));
                l.add(a);
            }
        }
        int k = this.cartes(this.t("ajouter_fusible"), c, tout > 1 ? 30 : 0);
        if (k >= 0) {
            Article a = l.get(k);
            this.demander(n[a.ordinal() - Article.FUSIBLE_PETIT.ordinal() + 1] > 0 ? C2STerrain.Action.FUSIBLE_POSER : C2STerrain.Action.FUSIBLE_ACHETER, a, this.vue.ou, -1);
        }
        if (tout > 1 && this.d.bouton(this.gauche + this.l / 2F - 60, this.haut + 46 + DessinTerrain.CARTE_H + 9, 120, 21, t("tout_poser", tout), null, Style.VIDE)) {
            this.demander(C2STerrain.Action.FUSIBLES_POSER, null, this.vue.ou, 0);
        }
    }

    private void alarme() {
        VueTerrain.Boitier b = this.vue.boitier(this.vue.ou);
        int la = b == null ? 0 : b.alarme();
        List<Carte> c = new ArrayList<>();
        for (int i = 1; i <= 3; i++) {
            Article a = Article.de(Article.Genre.ALARME, i);
            c.add(new Carte(a.id, this.t("alarme." + i), this.t("alarme.sous." + i), 0, 0, la == i ? this.t("en_place") : "", la == i ? null : this.prix(a),
                la >= i || b == null ? Style.ETEINT : Style.PLEIN, la == i));
        }
        int k = this.cartes(b == null ? this.t("alarme") : this.t("alarme_de." + this.batiment(b.batiment())), c, 0);
        if (k >= 0) {
            this.demander(C2STerrain.Action.ACHETER, Article.de(Article.Genre.ALARME, k + 1), b.ou(), 0);
        }
    }

    /** Une place visée dans la maison : trois tailles ; un meuble déjà posé se change pour mieux, ou se retire vide. */
    private void meuble() {
        VueTerrain.Place p = this.vue.place;
        if (p == null) {
            this.fermer();
            return;
        }
        Article la = p.meuble();
        boolean deuxSortes = false;
        List<Carte> c = new ArrayList<>();
        List<Article> l = new ArrayList<>();
        for (Article a : Article.tous()) {
            if (a.place == p.type()) {
                deuxSortes |= a.cle;
                if (a.cle == this.aCle) {
                    boolean ici = a == la;
                    c.add(new Carte(a.id, a.stockage() ? this.t((a.place == TypePlace.ETAGERE ? "taille_f." : "taille.") + a.niveau) : this.nom(a), a.stockage() ? t("cases", a.cases) : this.t("pour." + a.id), 0, 0,
                        ici ? this.t("en_place") : "", ici ? null : this.prix(a), ici || la != null && !a.remplace(la) ? Style.ETEINT : Style.PLEIN, ici));
                    l.add(a);
                }
            }
        }
        float bas = (deuxSortes ? 28 : 0) + (la != null ? 30 : 0);
        int k = this.cartes(this.t((la == null ? "poser." : "changer.") + p.type().id), c, bas);
        if (k >= 0) {
            this.demander(C2STerrain.Action.MEUBLER, l.get(k), p.cle(), 0);
        }
        float y = this.haut + 46 + DessinTerrain.CARTE_H + 9, cx = this.gauche + this.l / 2F;
        if (deuxSortes) {
            int s = this.d.choix(List.of(this.t("sorte." + p.type().id), this.t("sorte_cle." + p.type().id)), this.aCle ? 1 : 0, cx, y);
            if (s >= 0) {
                this.aCle = s == 1;
                this.arme = "";
            }
            y += 28;
        }
        if (la != null) {
            boolean vide = p.occupees() == 0, sur = this.arme.equals("retirer");
            if (this.d.bouton(cx - 75, y, 150, 21, vide ? sur ? this.t("sur") : t("retirer", DessinTerrain.nombre(this.vue.prix(la).revente())) : this.t("pas_vide"), null,
                !vide ? Style.ETEINT : sur ? Style.ROUGE : Style.VIDE) && this.sur("retirer")) {
                this.demander(C2STerrain.Action.RETIRER, null, p.cle(), 0);
            }
        }
    }

    /** Pour qui force le boîtier d'un autre clan ({@link VueTerrain#raid}). */
    private void raid() {
        VueTerrain.Raid r = this.vue.raid;
        if (r == null) {
            this.fermer();
            return;
        }
        float y = this.cadre(this.t("raid." + this.batiment(r.batiment())), 320, 150, false), x = this.gauche;
        boolean tourne = r.msDuree() > 0;
        int ms = this.reste(r.msRestants());
        this.d.anneau(x + 104, y + 57, 50, r.reste() / (float) Math.max(1, r.total()));
        this.d.texte(Textes.CHIFFRE_40, String.valueOf(r.reste()), x + 104, y + (r.absent() ? 47 : 52), Palette.TEXTE, Textes.CENTRE);
        this.d.texte(Textes.TEXTE_7, this.t("reste"), x + 104, y + (r.absent() ? 69 : 76), Palette.ATTENUE, Textes.CENTRE);
        if (r.absent()) {
            this.d.texte(Textes.GRAS_7, this.t("clan_absent"), x + 104, y + 81, DessinTerrain.AMBRE, Textes.CENTRE);
        }
        this.d.image(r.points() >= 5 ? "decodeur_gros" : r.points() >= 3 ? "decodeur_moyen" : "decodeur_petit", x + 228, y + 34, 64, tourne ? 1F : 0.5F);
        if (tourne) {
            this.d.texte(Textes.GRAS_11, t("secondes", (ms + 999) / 1000), x + 228, y + 76, Palette.TEXTE, Textes.CENTRE);
            this.d.barre(x + 188, y + 87, 80, 1F - ms / (float) r.msDuree());
        }
        this.d.texte(Textes.TEXTE_7, tourne ? r.encore() == 0 ? this.t("encore_0") : t("encore", r.encore()) : t(r.encore() == 1 ? "il_faut_un" : "il_faut_n", r.encore()),
            x + 228, y + (tourne ? 102 : 83), Palette.ATTENUE, Textes.CENTRE);
        if (this.d.bouton(x + DessinTerrain.MARGE, y + 127, 286, 23, r.surSoi() == 0 ? this.t("sans_decodeur") : t(tourne || r.reste() < r.total() ? "poser_suivant" : "poser_decodeur", r.surSoi()), null,
            r.surSoi() > 0 && !tourne ? Style.ROUGE : Style.ETEINT)) {
            this.demander(C2STerrain.Action.DECODEUR, null, this.vue.ou, 0);
        }
    }

    /** Les quatre files de la fonderie, ce que le joueur peut y mettre, et un bouton pour tout prendre. */
    private void fonderie() {
        if (this.vue.files.isEmpty() || this.vue.recettes.size() < Fonte.toutes().length) {
            this.fermer();
            return;
        }
        float y = this.cadre(this.t("fonderie"), 320, 163, false), x = this.gauche + DessinTerrain.MARGE;
        int prets = 0;
        boolean libre = false;
        for (int i = 0; i < this.vue.files.size(); i++) {
            VueTerrain.File f = this.vue.files.get(i);
            float cx = x + i * 73.4F, l = 66;
            if (f.sorte() == null) {
                libre = true;
                this.d.cadre(cx, y, l, 76, Palette.argb(DessinTerrain.BLANC, 4), Palette.argb(0x262A33, 255));
                this.d.texte(Textes.TEXTE_7, this.t("libre"), cx + l / 2, y + 38, Palette.TRES_ATTENUE, Textes.CENTRE);
                continue;
            }
            int ms = this.reste(f.msReste()), un = Math.max(1, this.vue.recettes.get(f.sorte().ordinal()).secondes() * 1000);
            int faits = Math.max(f.prets(), ms == 0 ? f.lingots() : f.lingots() - (ms + un - 1) / un);
            boolean fini = ms == 0;
            prets += Math.max(0, faits);
            this.d.cadre(cx, y, l, 76, Palette.argb(fini ? DessinTerrain.OK : DessinTerrain.AMBRE, 16), Palette.argb(fini ? DessinTerrain.OK : DessinTerrain.AMBRE, 150));
            this.d.image(f.sorte().lingot, cx + l / 2, y + 23, 34, 1F);
            this.d.texte(Textes.GRAS_9, fini ? "×" + f.lingots() : faits + " / " + f.lingots(), cx + l / 2, y + 49, Palette.TEXTE, Textes.CENTRE);
            if (fini) {
                this.d.texte(Textes.GRAS_7, this.t("pret"), cx + l / 2, y + 63, DessinTerrain.OK, Textes.CENTRE);
            } else {
                int s = (ms + 999) / 1000;
                this.d.texte(Textes.TEXTE_7, s >= 60 ? t("minutes", (s + 59) / 60) : t("secondes", s), cx + l / 2, y + 62, Palette.ATTENUE, Textes.CENTRE);
                this.d.barre(cx + 8, y + 69, l - 16, 1F - Math.min(1F, ms / (float) (un * (long) Math.max(1, f.lingots()))));
            }
        }
        for (Fonte f : Fonte.toutes()) {
            VueTerrain.Recette r = this.vue.recettes.get(f.ordinal());
            int n = this.minecraft.player == null ? 0 : this.minecraft.player.getInventory().countItem(f.minerai());
            float bx = x + f.ordinal() * 146.5F;
            if (this.d.bouton(bx, y + 86, 139.5F, 21, t("fondre." + f.lingot, n), null, libre && n >= r.parLingot() ? Style.VIDE : Style.ETEINT)) {
                this.demander(C2STerrain.Action.FONDRE, null, "", f.ordinal());
            }
            this.d.texte(Textes.TEXTE_7, this.textes.computeIfAbsent("recette" + f.ordinal(), k -> t("recette", r.parLingot())), bx + 69.75F, y + 116, Palette.ATTENUE, Textes.CENTRE);
        }
        if (this.d.bouton(x, y + 130, 286, 23, prets == 0 ? this.t("rien_de_pret") : t(prets == 1 ? "prendre_lingot" : "prendre_lingots", prets), null, prets > 0 ? Style.PLEIN : Style.ETEINT)) {
            this.demander(C2STerrain.Action.LINGOTS, null, "", 0);
        }
    }
}
