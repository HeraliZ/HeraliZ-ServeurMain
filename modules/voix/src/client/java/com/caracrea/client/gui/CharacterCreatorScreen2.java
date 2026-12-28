package com.caracrea.client.gui;

import com.caracrea.character.Appearance;
import com.caracrea.character.Catalog;
import com.caracrea.character.Scar;
import com.caracrea.character.Swatch;
import com.caracrea.character.Trait;
import com.caracrea.client.CompositeSkins;
import com.caracrea.client.gui.kit.Echelle;
import com.caracrea.client.gui.kit.SonsUi;
import com.caracrea.client.gui.kit.Ui;
import com.caracrea.network.CaraCreaNetwork;
import com.caracrea.network.CaraCreaNetwork.SaveAppearance;
import com.caracrea.perso2.Atelier2;
import com.mojang.blaze3d.vertex.BufferBuilder;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.gui.screens.Screen;
import net.minecraft.network.chat.Component;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.util.Mth;
import org.joml.Matrix4f;
import org.lwjgl.glfw.GLFW;

import java.util.ArrayDeque;
import java.util.ArrayList;
import java.util.Deque;
import java.util.List;
import java.util.Locale;
import java.util.Random;

import static com.caracrea.client.gui.CreatorUi.*;

/**
 * Le créateur de personnage refait le 28/12 (maquette maquettes/perso_28dec/planches/createur_v2.jpg) : six onglets en haut, le personnage en
 * grand au milieu (on le tourne en glissant, on zoome à la molette), les couleurs et les réglages à gauche, les modèles à droite en
 * vignettes cliquables qui montrent le vrai choix sur le personnage en cours, en bas le hasard, le retour arrière et Valider.
 *
 * <p>Style des écrans de clan : verre sombre, DM Sans à sa vraie taille (une police par taille, jamais d'agrandissement du texte).
 * Rien n'est peint par l'écran : le personnage vient de {@link PreviewPlayer}, les vignettes de {@link Vignettes2} (fil d'arrière-plan) ;
 * les textes sont traduits à l'ouverture d'un onglet, pas à chaque image.
 */
public class CharacterCreatorScreen2 extends Screen {
    private enum Onglet {
        VISAGE("face", 0.86F, 1.60F), CHEVEUX("hair", 1.08F, 1.60F), HAUT("top", 1.55F, 1.18F), BAS("bottom", 1.50F, 0.62F), CHAUSSURES("shoes", 0.90F, 0.30F),
        DETAILS("details", 2.15F, 0.95F);

        final String cle;
        /** Ce que la vue montre : hauteur visible et hauteur regardée, en blocs. */
        final float cadre, vise;

        Onglet(String cle, float cadre, float vise) {
            this.cle = cle;
            this.cadre = cadre;
            this.vise = vise;
        }
    }

    private static final Onglet[] ONGLETS = Onglet.values();
    private static final int HISTORIQUE = 60;
    private static final float TETE = 46, BARRE = 34, GAUCHE = 158, DROITE = 218, MARGE = 14;
    private static final int COLONNES = 4;

    private final boolean premiereFois;
    private final Random hasard = new Random();
    private final Deque<Appearance> historique = new ArrayDeque<>();
    private Appearance courant;
    private boolean nouveauPas = true;
    private PreviewPlayer apercu;
    private Decor decor;
    private Vignettes2 vignettes;
    private Onglet onglet = Onglet.CHEVEUX;
    private final List<Bloc> gauche = new ArrayList<>(), droite = new ArrayList<>();
    private final String[] nomsOnglets = new String[ONGLETS.length];
    private final float[] largeursOnglets = new float[ONGLETS.length];
    private String titre, sousTitre, texteHasard, texteTout, texteValider, texteAnnuler, texteAide;
    private float largeurHasard;
    private float px = 1 / 3F;
    private float scene0, scene1, sceneCX, hauteurPanneau;
    private float celluleL, celluleH;
    private float defile, defileMax;
    /** Vue : angle (degrés), zoom du joueur, valeurs animées. */
    private float angle = -18, angleVu = -18, zoom = 1, cadreVu = 2.15F, viseVu = 0.95F;
    private boolean glisse;
    private Bloc tenu;
    private int cicatrice;
    private boolean tropPres;
    private long image;
    private float temps;
    private String infobulle;

    public CharacterCreatorScreen2(Appearance apparence, boolean premiereFois) {
        super(Component.translatable("caracrea.screen.title"));
        this.courant = apparence;
        this.premiereFois = premiereFois;
    }

    private static String tr(String cle, Object... args) {
        return Component.translatable(cle, args).getString();
    }

    private static String nomTrait(Trait trait) {
        return tr("caracrea.trait." + trait.key());
    }

    private static String nomValeur(Trait trait, int valeur) {
        if (trait.kind() == Trait.Kind.SLIDER) {
            return tr("caracrea.slider." + trait.key() + "." + valeur);
        }
        String id = Catalog.id(trait, valeur);
        return tr(switch (trait) {
            case SHIRT_COLOR, SHIRT_COLOR2, PANTS_COLOR, SHOES_COLOR -> "caracrea.color." + id;
            default -> "caracrea." + trait.key() + "." + id;
        });
    }

    // ------------------------------------------------------------------------------------------- mise en place

    @Override
    protected void init() {
        Echelle.forcer(this);
        px = 1.0F / (float) minecraft.getWindow().getGuiScale();
        if (apercu == null && minecraft.level != null) {
            apercu = new PreviewPlayer(minecraft.level, courant);
            Atelier2.garde(24 << 20);
        }
        if (decor == null) {
            decor = new Decor();
        }
        scene0 = MARGE + GAUCHE;
        scene1 = width - MARGE - DROITE;
        sceneCX = (scene0 + scene1) / 2;
        hauteurPanneau = height - TETE - BARRE - 12;
        celluleL = (DROITE - 20 - (COLONNES - 1) * 4) / COLONNES;
        celluleH = Math.round(celluleL * 1.12F);
        int lv = Math.max(8, Math.round(celluleL / px)), hv = Math.max(8, Math.round(celluleH / px));
        if (vignettes == null || vignettes.largeur() != lv || vignettes.hauteur() != hv) {
            if (vignettes != null) {
                vignettes.fermer();
            }
            vignettes = new Vignettes2(lv, hv);
        }
        titre = tr("caracrea.screen.title");
        sousTitre = tr("caracrea.screen.first_time");
        texteTout = tr("caracrea.screen.random_all");
        texteValider = tr("caracrea.screen.confirm");
        texteAnnuler = tr("caracrea.screen.undo");
        texteAide = tr("caracrea.creator.hint");
        largeurHasard = 0;
        for (Onglet o : ONGLETS) {
            nomsOnglets[o.ordinal()] = tr("caracrea.creator.tab." + o.cle);
            largeursOnglets[o.ordinal()] = capsWidth(font, nomsOnglets[o.ordinal()], TEXT_BOLD, 0.9F);
            largeurHasard = Math.max(largeurHasard, width(font, tr("caracrea.screen.random_category", nomsOnglets[o.ordinal()]), TEXT_BOLD));
        }
        largeurHasard = Math.min(GAUCHE * 0.62F, largeurHasard + 14);
        ouvrir(onglet);
    }

    private void ouvrir(Onglet o) {
        onglet = o;
        defile = 0;
        tenu = null;
        texteHasard = Ui.ellipsis(font, tr("caracrea.screen.random_category", nomsOnglets[o.ordinal()]), TEXT_BOLD, (int) largeurHasard - 8);
        gauche.clear();
        droite.clear();
        switch (o) {
            case VISAGE -> {
                gauche.add(new Couleurs(Trait.SKIN_TONE));
                gauche.add(new Couleurs(Trait.EYE_COLOR));
                gauche.add(new Couleurs(Trait.LIP_COLOR));
                for (Trait t : new Trait[]{Trait.EYE_SIZE, Trait.EYE_SPACING, Trait.EYE_HEIGHT, Trait.IRIS_SIZE, Trait.MOUTH_WIDTH}) {
                    gauche.add(new Curseur(t, nomTrait(t), 0, Catalog.count(t) - 1));
                }
                droite.add(new Images(Trait.EYE_SHAPE, 0, -4.0F, 7.4F));
                droite.add(new Images(Trait.BROW_STYLE, 0, -4.6F, 7.4F));
                droite.add(new Images(Trait.NOSE_STYLE, 0.55F, -3.4F, 7.4F));
                droite.add(new Images(Trait.MOUTH_STYLE, 0, -2.6F, 7.4F));
            }
            case CHEVEUX -> {
                gauche.add(new Couleurs(Trait.HAIR_COLOR));
                gauche.add(new Vues());
                droite.add(new Images(Trait.HAIR_STYLE, 0.45F, -4.6F, 14.5F));
                droite.add(new Images(Trait.FACIAL_HAIR, 0.3F, -2.9F, 10.5F));
            }
            case HAUT -> {
                gauche.add(new Couleurs(Trait.SHIRT_COLOR));
                gauche.add(new Couleurs(Trait.SHIRT_COLOR2));
                gauche.add(new Vues());
                droite.add(new Images(Trait.SHIRT_STYLE, 0.35F, 5.4F, 17.5F));
            }
            case BAS -> {
                gauche.add(new Couleurs(Trait.PANTS_COLOR));
                gauche.add(new Vues());
                droite.add(new Images(Trait.PANTS_STYLE, 0.35F, 17.6F, 15F));
            }
            case CHAUSSURES -> {
                gauche.add(new Couleurs(Trait.SHOES_COLOR));
                gauche.add(new Vues());
                droite.add(new Images(Trait.SHOES_STYLE, 0.6F, 20.5F, 11F));
            }
            case DETAILS -> {
                gauche.add(new Cicatrices());
                gauche.add(new Vues());
                droite.add(new Images(Trait.WEAR, 0.35F, 8F, 34F));
                droite.add(new Images(Trait.MARKS, 0, -4.0F, 9.6F));
            }
        }
        if (vignettes != null) {
            vignettes.vider();
        }
        demanderVignettes();
    }

    /** Demande les vignettes de l'onglet pour le personnage en cours (celles qui ne changent pas ne sont pas refaites). */
    private void demanderVignettes() {
        if (vignettes == null) {
            return;
        }
        List<Vignettes2.Demande> demandes = new ArrayList<>();
        for (Bloc b : droite) {
            if (b instanceof Images images) {
                images.premiere = demandes.size();
                for (int valeur : images.valeurs) {
                    demandes.add(new Vignettes2.Demande(images.avec(valeur, true), images.tourne, images.milieu, images.hauteur));
                }
            }
        }
        vignettes.demander(demandes);
    }

    // ------------------------------------------------------------------------------------------- changements

    private void changer(Trait trait, int valeur) {
        poser(courant.with(trait, valeur));
    }

    private void poser(Appearance apparence) {
        if (apparence.equals(courant)) {
            return;
        }
        if (nouveauPas) {
            nouveauPas = false;
            historique.push(courant);
            if (historique.size() > HISTORIQUE) {
                historique.removeLast();
            }
        }
        montrer(apparence);
    }

    private void montrer(Appearance apparence) {
        courant = apparence;
        if (apercu != null) {
            apercu.setAppearance(apparence);
        }
        demanderVignettes();
    }

    private void annuler() {
        if (!historique.isEmpty()) {
            SonsUi.clic(0.5F);
            montrer(historique.pop());
            nouveauPas = true;
            tropPres = false;
        }
    }

    private void auHasard(boolean tout) {
        nouveauPas = true;
        Appearance suivant = courant;
        for (int i = 0; i < 8 && suivant.equals(courant); i++) {
            suivant = tout ? Allures.tout(hasard, courant) : switch (onglet) {
                case VISAGE -> Allures.yeux(hasard, Allures.visage(hasard, courant));
                case CHEVEUX -> Allures.cheveux(hasard, courant);
                case HAUT -> Allures.haut(hasard, courant);
                case BAS -> Allures.bas(hasard, courant);
                case CHAUSSURES -> Allures.chaussures(hasard, courant);
                case DETAILS -> Allures.details(hasard, courant);
            };
        }
        poser(suivant);
        nouveauPas = true;
        tropPres = false;
        SonsUi.clic(0.6F);
    }

    private void valider() {
        SonsUi.clic(0.8F);
        CaraCreaNetwork.CHANNEL.sendToServer(new SaveAppearance(courant));
        fermer();
    }

    /** Fermé par le serveur (le joueur est pris : match, à terre, mort), même à la première connexion. */
    public void forceClose() {
        fermer();
    }

    private void fermer() {
        liberer();
        if (minecraft != null) {
            minecraft.setScreen(null);
        }
    }

    private void liberer() {
        if (apercu != null) {
            apercu.dispose();
            apercu = null;
            Atelier2.garde(4 << 20);
        }
        if (decor != null) {
            decor.fermer();
            decor = null;
        }
        if (vignettes != null) {
            vignettes.fermer();
            vignettes = null;
        }
    }

    @Override
    public void onClose() {
        if (!premiereFois) {
            fermer();
        }
    }

    @Override
    public void removed() {
        liberer();
        Echelle.restaurer();
    }

    @Override
    public boolean shouldCloseOnEsc() {
        return !premiereFois;
    }

    @Override
    public boolean isPauseScreen() {
        return false;
    }

    @Override
    public void tick() {
        if (apercu != null) {
            apercu.idleTick();
        }
    }

    // ------------------------------------------------------------------------------------------- dessin

    private static boolean dans(double mx, double my, float x, float y, float w, float h) {
        return mx >= x && mx < x + w && my >= y && my < y + h;
    }

    @Override
    public void render(GuiGraphics g, int mx, int my, float partiel) {
        long maintenant = System.nanoTime();
        float pas = image == 0 ? 1 : Mth.clamp((maintenant - image) / 16_666_667F, 0.05F, 6);
        image = maintenant;
        temps += pas / 60;
        float k = 1 - (float) Math.pow(0.78F, pas);
        angleVu += (angle - angleVu) * k;
        cadreVu += (onglet.cadre * zoom - cadreVu) * k;
        viseVu += (onglet.vise - viseVu) * k;
        infobulle = null;
        if (decor == null || vignettes == null) {
            return;
        }
        decor.avancer(pas);
        grouper(g, () -> {
            scene(g, mx, my, partiel);
            voiles(g);
            entete(g, mx, my);
            panneau(g, gauche, MARGE, GAUCHE, mx, my, false);
            panneau(g, droite, width - MARGE - DROITE, DROITE, mx, my, true);
            barre(g, mx, my);
            if (infobulle != null) {
                Ui.tooltip(g, font, List.of(Ui.lit(infobulle, Ui.SMALL)), mx, my, SELECT);
            }
        });
    }

    private void scene(GuiGraphics g, int mx, int my, float partiel) {
        float haut = TETE, h = height - TETE - BARRE;
        float echelle = h / cadreVu;
        float entier = h / 2.15F;
        float milieu = haut + h / 2;
        float pieds = milieu + viseVu * echelle;
        decor.fond(g, width, height, sceneCX, milieu, echelle / entier, viseVu, 0);
        if (pieds < height + echelle / 4) {
            decor.ombre(g, sceneCX, pieds, echelle);
        }
        if (apercu != null && CompositeSkins.isPainted(apercu.getUUID())) {
            float souffle = 1 + 0.0032F * Mth.sin(temps * 1.55F);
            float corps = 180 + angleVu + 0.8F * Mth.sin(temps * 0.43F);
            float regard = 0;
            if (dans(mx, my, scene0, haut, scene1 - scene0, h) && !glisse) {
                regard = Mth.clamp((float) Math.atan((sceneCX - mx) / 80F) * 20, -10, 10);
            }
            apercu.face(corps, corps + regard + 1.3F * Mth.sin(temps * 0.61F + 1), 0.7F * Mth.sin(temps * 0.52F));
            StudioRender.dessiner(g, apercu, sceneCX, pieds, echelle, souffle, 0, partiel);
        }
        decor.poussieres(g, width, height, sceneCX, true);
    }

    /** Les bords s'assombrissent sous les panneaux ; le milieu garde sa lumière. */
    private void voiles(GuiGraphics g) {
        gradientH(g, 0, 0, scene0 - 10, height, a(NIGHT, 170), a(NIGHT, 120));
        gradientH(g, scene0 - 10, 0, scene0 + 40, height, a(NIGHT, 120), a(NIGHT, 0));
        gradientH(g, scene1 - 40, 0, scene1 + 10, height, a(NIGHT, 0), a(NIGHT, 120));
        gradientH(g, scene1 + 10, 0, width, height, a(NIGHT, 120), a(NIGHT, 170));
        gradientV(g, 0, height - BARRE - 30, width, height, a(NIGHT, 0), a(NIGHT, 185));
    }

    private void entete(GuiGraphics g, int mx, int my) {
        gradientV(g, 0, 0, width, TETE, a(0x1B2A4A, 235), a(GLASS, 225));
        rect(g, 0, 0, width, px, a(SELECT, 255));
        rect(g, 0, TETE - px, width, TETE, a(WHITE, 26));
        text(g, font, titre, NAME, MARGE + 4, 14, a(LIGHT, 255), LEFT);
        if (premiereFois) {
            text(g, font, sousTitre, TEXT_9, MARGE + 12 + width(font, titre, NAME), 14.5F, a(MUTED, 255), LEFT);
        }
        float x = MARGE + 4;
        for (Onglet o : ONGLETS) {
            float w = largeursOnglets[o.ordinal()];
            boolean choisi = o == onglet, survol = dans(mx, my, x - 5, 24, w + 10, 20);
            caps(g, font, nomsOnglets[o.ordinal()], TEXT_BOLD, x, 33, 0.9F, a(choisi ? WHITE : survol ? LIGHT : MUTED, 255), LEFT);
            if (choisi) {
                rect(g, x - 2, TETE - 3, x + w + 2, TETE - 1, a(SELECT, 255));
            }
            x += w + 18;
        }
        if (!premiereFois) {
            Ui.croix(g, font, width - (int) MARGE - Ui.CROIX, 8, Ui.surCroix(mx, my, width - (int) MARGE - Ui.CROIX, 8));
        }
    }

    /** Un panneau de verre et ses blocs ; celui de droite défile à la molette quand ses vignettes ne tiennent pas. */
    private void panneau(GuiGraphics g, List<Bloc> blocs, float x, float w, int mx, int my, boolean defilant) {
        float y = TETE + 6, h = hauteurPanneau;
        rect(g, x, y, x + w, y + h, a(GLASS, 205));
        border(g, x, y, w, h, px, a(WHITE, 30));
        float contenu = 8;
        for (int i = 0; i < blocs.size(); i++) {
            contenu += blocs.get(i).hauteur(w - 20) + 8;
        }
        float decalage = 0;
        if (defilant) {
            defileMax = Math.max(0, contenu - h);
            defile = Mth.clamp(defile, 0, defileMax);
            decalage = defile;
        }
        g.enableScissor((int) x, (int) y + 1, (int) Math.ceil(x + w), (int) (y + h) - 1);
        float by = y + 8 - decalage;
        boolean dedans = dans(mx, my, x, y, w, h);
        for (int i = 0; i < blocs.size(); i++) {
            Bloc b = blocs.get(i);
            float bh = b.hauteur(w - 20);
            b.x = x + 10;
            b.y = by;
            b.w = w - 20;
            if (by + bh > y && by < y + h) {
                b.dessiner(g, dedans ? mx : -999, dedans ? my : -999);
            }
            by += bh + 8;
        }
        g.disableScissor();
        if (defilant && defileMax > 0) {
            float piste = h - 8, poignee = Math.max(18, piste * h / contenu);
            float haut = y + 4 + (piste - poignee) * defile / defileMax;
            rect(g, x + w - 4, y + 4, x + w - 2, y + 4 + piste, a(WHITE, 18));
            rect(g, x + w - 4, haut, x + w - 2, haut + poignee, a(WHITE, 90));
        }
    }

    private float yBarre() {
        return height - BARRE + 4;
    }

    private void barre(GuiGraphics g, int mx, int my) {
        float y = yBarre(), h = 22;
        float w1 = largeurHasard, w2 = GAUCHE - w1 - 4;
        bouton(g, MARGE, y, w1, h, texteHasard, dans(mx, my, MARGE, y, w1, h));
        bouton(g, MARGE + w1 + 4, y, w2, h, texteTout, dans(mx, my, MARGE + w1 + 4, y, w2, h));
        // tourner à gauche, tourner à droite, revenir en arrière
        for (int i = 0; i < 3; i++) {
            float bx = sceneCX - 35 + i * 24;
            boolean survol = dans(mx, my, bx, y, 22, h);
            boolean actif = i < 2 || !historique.isEmpty();
            rect(g, bx, y, bx + 22, y + h, a(GLASS, 215));
            border(g, bx, y, 22, h, px, a(WHITE, survol && actif ? 120 : 40));
            int couleur = a(actif ? survol ? WHITE : LIGHT : FAINT, actif ? 255 : 150);
            if (i < 2) {
                chevron(g, bx + 11, y + h / 2, 4, i == 0, 1.3F, couleur);
            } else {
                retour(g, bx + 11.5F, y + h / 2 + 0.5F, 4.4F, 1.3F, couleur);
                if (survol) {
                    infobulle = texteAnnuler;
                }
            }
        }
        float vx = width - MARGE - DROITE;
        golden(g, vx, y, DROITE, h, dans(mx, my, vx, y, DROITE, h) ? 1 : 0, px);
        caps(g, font, texteValider, TEXT_BOLD, vx + DROITE / 2, y + h / 2, 1.4F, a(ON_GOLD, 255), CENTRE);
        if (scene1 - scene0 > 190) {
            text(g, font, texteAide, TEXT_9, sceneCX, y - 8, a(LIGHT, 150), CENTRE);
        }
    }

    private void bouton(GuiGraphics g, float x, float y, float w, float h, String texte, boolean survol) {
        rect(g, x, y, x + w, y + h, a(GLASS, 215));
        border(g, x, y, w, h, px, a(WHITE, survol ? 120 : 40));
        text(g, font, texte, TEXT_BOLD, x + w / 2, y + h / 2, a(survol ? WHITE : LIGHT, 255), CENTRE);
    }

    /** Titre d'un bloc : capitales espacées, un filet, la valeur en cours à droite. */
    private void titre(GuiGraphics g, String nom, String valeur, float x, float y, float w) {
        float l = caps(g, font, nom, TEXT_9, x, y + 5, 0.9F, a(MUTED, 255), LEFT);
        float v = valeur == null ? 0 : width(font, valeur, BOLD_9) + 6;
        if (valeur != null) {
            text(g, font, valeur, BOLD_9, x + w, y + 5, a(LIGHT, 255), RIGHT);
        }
        if (w - l - v > 14) {
            rect(g, x + l + 6, y + 5, x + w - v, y + 5 + px, a(WHITE, 40));
        }
    }

    // ------------------------------------------------------------------------------------------- blocs

    private abstract class Bloc {
        float x, y, w;

        abstract float hauteur(float largeur);

        abstract void dessiner(GuiGraphics g, int mx, int my);

        /** Vrai si le clic était pour ce bloc. */
        abstract boolean clic(double mx, double my);

        void glisser(double mx) {
        }
    }

    /** Une palette : des pastilles rondes, celle choisie cerclée de blanc. */
    private final class Couleurs extends Bloc {
        private static final float PAS = 15.5F, RAYON = 5.5F;
        final Trait trait;
        final List<Swatch> palette;
        final String nom;
        final String[] noms;

        Couleurs(Trait trait) {
            this.trait = trait;
            this.palette = Catalog.palette(trait);
            this.nom = nomTrait(trait);
            this.noms = new String[palette.size()];
            for (int i = 0; i < noms.length; i++) {
                noms[i] = nomValeur(trait, i);
            }
        }

        int parRang(float largeur) {
            return Math.max(1, (int) ((largeur + PAS - 2 * RAYON) / PAS));
        }

        @Override
        float hauteur(float largeur) {
            return 15 + (float) Math.ceil(palette.size() / (float) parRang(largeur)) * PAS;
        }

        @Override
        void dessiner(GuiGraphics g, int mx, int my) {
            int choisi = courant.get(trait);
            int survol = sous(mx, my);
            int montre = survol >= 0 ? survol : choisi;
            titre(g, nom, montre < noms.length ? noms[montre] : null, x, y, w);
            int n = parRang(w);
            for (int i = 0; i < palette.size(); i++) {
                float cx = x + RAYON + 1 + i % n * PAS, cy = y + 15 + RAYON + 1 + i / n * PAS;
                if (i == choisi) {
                    disc(g, cx, cy, RAYON + 2.2F, a(WHITE, 255));
                    disc(g, cx, cy, RAYON + 1.0F, a(GLASS, 255));
                } else if (i == survol) {
                    disc(g, cx, cy, RAYON + 1.4F, a(WHITE, 130));
                }
                disc(g, cx, cy, RAYON, 0xFF000000 | palette.get(i).rgb());
            }
        }

        int sous(double mx, double my) {
            int n = parRang(w);
            for (int i = 0; i < palette.size(); i++) {
                float cx = x + RAYON + 1 + i % n * PAS, cy = y + 15 + RAYON + 1 + i / n * PAS;
                if (Math.abs(mx - cx) <= PAS / 2 && Math.abs(my - cy) <= PAS / 2) {
                    return i;
                }
            }
            return -1;
        }

        @Override
        boolean clic(double mx, double my) {
            int i = sous(mx, my);
            if (i < 0) {
                return false;
            }
            nouveauPas = true;
            changer(trait, i);
            SonsUi.clic(0.5F);
            return true;
        }
    }

    /** Un réglage à crans. */
    private class Curseur extends Bloc {
        final Trait trait;
        final int min, max;
        final String nom;
        private int vue = -1;
        private String texte = "";

        Curseur(Trait trait, String nom, int min, int max) {
            this.trait = trait;
            this.nom = nom;
            this.min = min;
            this.max = max;
        }

        /** Le texte d'une valeur (refait seulement quand elle change). */
        String valeur(int v) {
            return nomValeur(trait, v);
        }

        @Override
        float hauteur(float largeur) {
            return 23;
        }

        @Override
        void dessiner(GuiGraphics g, int mx, int my) {
            int v = courant.get(trait);
            if (v != vue) {
                vue = v;
                texte = valeur(v);
            }
            text(g, font, nom, TEXT_9, x, y + 5, a(MUTED, 255), LEFT);
            text(g, font, texte, BOLD_9, x + w, y + 5, a(LIGHT, 255), RIGHT);
            float x0 = x + 5, x1 = x + w - 5, cy = y + 16.5F;
            float bouton = x0 + (x1 - x0) * Mth.clamp(v - min, 0, max - min) / Math.max(1, max - min);
            slide(g, x0, x1, cy, x0, bouton, true, 1);
            if (max - min <= 8) {
                for (int i = 0; i <= max - min; i++) {
                    float cran = x0 + (x1 - x0) * i / (max - min);
                    rect(g, cran - px / 2, cy - 2.5F, cran + px / 2, cy + 2.5F, a(WHITE, 60));
                }
            }
            knob(g, bouton, cy, true, tenu == this || dans(mx, my, x, y + 10, w, 13) ? 1 : 0, 1);
        }

        @Override
        boolean clic(double mx, double my) {
            if (!dans(mx, my, x, y + 9, w, 14)) {
                return false;
            }
            tenu = this;
            nouveauPas = true;
            glisser(mx);
            return true;
        }

        @Override
        void glisser(double mx) {
            float x0 = x + 5, x1 = x + w - 5;
            regler(min + Math.round(Mth.clamp((float) (mx - x0) / (x1 - x0), 0, 1) * (max - min)));
        }

        void regler(int v) {
            if (v != courant.get(trait)) {
                changer(trait, v);
            }
        }
    }

    /** Les modèles d'un choix, en vignettes : le vrai personnage, cadré sur ce qui change. Les marques s'y cochent, plusieurs à la fois. */
    private final class Images extends Bloc {
        final Trait trait;
        final float tourne, milieu, hauteur;
        final int[] valeurs;
        final String nom;
        final String[] noms, courts;
        int premiere;

        Images(Trait trait, float tourne, float milieu, float hauteur) {
            this.trait = trait;
            this.tourne = tourne;
            this.milieu = milieu;
            this.hauteur = hauteur;
            this.nom = nomTrait(trait);
            List<Integer> offertes = new ArrayList<>();
            int n = trait == Trait.MARKS ? Catalog.MARKS.size() : Catalog.count(trait);
            for (int i = 0; i < n; i++) {
                if (trait == Trait.MARKS || Catalog.offered(trait, i)) {
                    offertes.add(i);
                }
            }
            valeurs = offertes.stream().mapToInt(Integer::intValue).toArray();
            noms = new String[valeurs.length];
            courts = new String[valeurs.length];
            for (int i = 0; i < valeurs.length; i++) {
                noms[i] = trait == Trait.MARKS ? tr("caracrea.marks." + Catalog.MARKS.get(valeurs[i]).id()) : nomValeur(trait, valeurs[i]);
                courts[i] = Ui.ellipsis(font, noms[i], BOLD_9, (int) celluleL + 3);
            }
        }

        /** Le personnage avec ce choix ({@code pourVignette} : une marque y est toujours montrée posée). */
        Appearance avec(int valeur, boolean pourVignette) {
            if (trait == Trait.MARKS) {
                return courant.withMark(1 << valeur, pourVignette || !courant.hasMark(1 << valeur));
            }
            return courant.with(trait, valeur);
        }

        boolean choisie(int valeur) {
            return trait == Trait.MARKS ? courant.hasMark(1 << valeur) : courant.get(trait) == valeur;
        }

        @Override
        float hauteur(float largeur) {
            return 15 + (float) Math.ceil(valeurs.length / (float) COLONNES) * (celluleH + 13) - 3;
        }

        float cx(int i) {
            return x + i % COLONNES * (celluleL + 4);
        }

        float cy(int i) {
            return y + 15 + i / COLONNES * (celluleH + 13);
        }

        int sous(double mx, double my) {
            for (int i = 0; i < valeurs.length; i++) {
                if (dans(mx, my, cx(i), cy(i), celluleL, celluleH + 10)) {
                    return i;
                }
            }
            return -1;
        }

        @Override
        void dessiner(GuiGraphics g, int mx, int my) {
            int survol = sous(mx, my);
            String valeur = survol >= 0 ? noms[survol] : null;
            if (valeur == null && trait != Trait.MARKS) {
                for (int i = 0; i < valeurs.length; i++) {
                    if (choisie(valeurs[i])) {
                        valeur = noms[i];
                    }
                }
            }
            titre(g, nom, valeur, x, y, w);
            for (int i = 0; i < valeurs.length; i++) {
                imageBack(g, cx(i), cy(i), celluleL, celluleH, choisie(valeurs[i]), i == survol ? 1 : 0, 1);
            }
            BufferBuilder b = images(g, vignettes.lieu());
            Matrix4f m = g.pose().last().pose();
            for (int i = 0; i < valeurs.length; i++) {
                int place = premiere + i;
                if (place < Vignettes2.PLACES && vignettes.prete(place)) {
                    image(b, m, cx(i), cy(i), cx(i) + celluleL, cy(i) + celluleH, vignettes.u0(place), vignettes.v0(place), vignettes.u1(place), vignettes.v1(place), 0xFFFFFFFF);
                }
            }
            finImages();
            for (int i = 0; i < valeurs.length; i++) {
                boolean on = choisie(valeurs[i]);
                imageFrame(g, cx(i), cy(i), celluleL, celluleH, px, on, i == survol ? 1 : 0, 1);
                text(g, font, courts[i], on ? BOLD_9 : TEXT_9, cx(i) + celluleL / 2, cy(i) + celluleH + 6, a(on ? WHITE : i == survol ? LIGHT : OPTION, 255), CENTRE);
                if (i == survol && !courts[i].equals(noms[i])) {
                    infobulle = noms[i];
                }
            }
        }

        @Override
        boolean clic(double mx, double my) {
            int i = sous(mx, my);
            if (i < 0) {
                return false;
            }
            nouveauPas = true;
            poser(avec(valeurs[i], false));
            SonsUi.clic(0.5F);
            return true;
        }
    }

    /** Trois vues toutes prêtes du personnage. */
    private final class Vues extends Bloc {
        private static final float[] ANGLES = {0, 90, 180};
        private final String nom = tr("caracrea.creator.views");
        private final String[] noms = {tr("caracrea.creator.view.front"), tr("caracrea.creator.view.side"), tr("caracrea.creator.view.back")};

        @Override
        float hauteur(float largeur) {
            return 15 + 18;
        }

        @Override
        void dessiner(GuiGraphics g, int mx, int my) {
            titre(g, nom, null, x, y, w);
            float l = (w - 8) / 3;
            for (int i = 0; i < 3; i++) {
                boolean on = Math.abs(Mth.wrapDegrees(angle - ANGLES[i])) < 20;
                option(g, font, x + i * (l + 4), y + 15, l, 18, px, noms[i], false, on, dans(mx, my, x + i * (l + 4), y + 15, l, 18) ? 1 : 0, 1);
            }
        }

        @Override
        boolean clic(double mx, double my) {
            float l = (w - 8) / 3;
            for (int i = 0; i < 3; i++) {
                if (dans(mx, my, x + i * (l + 4), y + 15, l, 18)) {
                    angle = angle - Mth.wrapDegrees(angle - ANGLES[i]);
                    SonsUi.clic(0.4F);
                    return true;
                }
            }
            return false;
        }
    }

    /** Les trois cicatrices libres : où (partie du corps, face ou dos, position), puis taille, courbure et orientation. */
    private final class Cicatrices extends Bloc {
        private static final String[] CLES = {"caracrea.creator.scar.across", "caracrea.creator.scar.down", "caracrea.scar.size", "caracrea.scar.bend", "caracrea.scar.angle"};
        private static final int[][] BORNES = {{Scar.X, 0, Scar.POSITIONS - 1}, {Scar.Y, 0, Scar.POSITIONS - 1}, {Scar.SIZE, 1, Scar.SIZES}, {Scar.BEND, 0, 2 * Scar.BENDS},
                {Scar.ANGLE, 0, Scar.ANGLES - 1}};
        private final Curseur[] reglages = new Curseur[5];
        private int preparee = -1;
        private final String nom = tr("caracrea.scar.title"), ajouter = tr("caracrea.creator.scar.add"), retirer = tr("caracrea.scar.remove");
        private final String[] fentes = new String[Scar.COUNT];
        private final List<FormattedCharSequence> alerte = font.split(Ui.tr(TEXT_9, "caracrea.scar.too_close"), (int) GAUCHE - 20);
        private String compte = "", zone = "";
        private int compteVu = -1, zoneVue = -1;

        Cicatrices() {
            for (int i = 0; i < fentes.length; i++) {
                fentes[i] = tr("caracrea.scar.slot", i + 1);
            }
        }

        Trait[] traits() {
            return Scar.traits(cicatrice);
        }

        boolean posee() {
            return courant.get(traits()[Scar.ZONE]) != 0;
        }

        /** Change un réglage de la cicatrice choisie, si elle reste à bonne distance des autres. */
        void essayer(Trait trait, int valeur) {
            Appearance suivant = courant.with(trait, valeur);
            tropPres = !Scar.valid(suivant);
            if (!tropPres) {
                poser(suivant);
            }
        }

        /** Les cinq réglages de la cicatrice choisie (refaits seulement quand on en choisit une autre). */
        void preparer() {
            if (preparee == cicatrice) {
                return;
            }
            preparee = cicatrice;
            Trait[] t = traits();
            for (int i = 0; i < 5; i++) {
                int champ = BORNES[i][0];
                reglages[i] = new Curseur(t[champ], tr(CLES[i]), BORNES[i][1], BORNES[i][2]) {
                    @Override
                    String valeur(int v) {
                        return switch (champ) {
                            case Scar.SIZE -> v + " / " + Scar.SIZES;
                            case Scar.BEND -> {
                                int d = Math.abs(v - Scar.BENDS);
                                yield tr(d == 0 ? "caracrea.scar.bend.none" : d <= Scar.BENDS / 2 ? "caracrea.scar.bend.light" : "caracrea.scar.bend.strong");
                            }
                            case Scar.ANGLE -> Math.round(v * 180F / Scar.ANGLES) + "°";
                            default -> Math.round(v * 100F / (Scar.POSITIONS - 1)) + " %";
                        };
                    }

                    @Override
                    void regler(int v) {
                        if (v != courant.get(trait)) {
                            essayer(trait, v);
                        }
                    }
                };
            }
        }

        @Override
        float hauteur(float largeur) {
            return 15 + 20 + (posee() ? 22 + 5 * 23 + 20 : 22) + (tropPres ? 20 : 0);
        }

        @Override
        void dessiner(GuiGraphics g, int mx, int my) {
            int n = Scar.of(courant).size();
            if (n != compteVu) {
                compteVu = n;
                compte = tr("caracrea.scar.count", n, Scar.COUNT);
            }
            titre(g, nom, compte, x, y, w);
            float l = (w - 8) / 3;
            for (int i = 0; i < Scar.COUNT; i++) {
                boolean posee = courant.get(Scar.traits(i)[Scar.ZONE]) != 0;
                option(g, font, x + i * (l + 4), y + 15, l, 16, px, fentes[i], false, i == cicatrice, dans(mx, my, x + i * (l + 4), y + 15, l, 16) ? 1 : 0, posee || i == cicatrice ? 1 : 0.6F);
            }
            float yy = y + 15 + 20;
            if (!posee()) {
                option(g, font, x, yy, w, 18, px, ajouter, false, false, dans(mx, my, x, yy, w, 18) ? 1 : 0, 1);
                yy += 22;
            } else {
                // partie du corps : flèches de chaque côté du nom
                int z = courant.get(traits()[Scar.ZONE]);
                if (z != zoneVue) {
                    zoneVue = z;
                    Scar.Zone lieu = Scar.Zone.VALUES[z - 1];
                    zone = tr("caracrea.creator.part." + lieu.part.name().toLowerCase(Locale.ROOT)) + ", " + tr(lieu.back ? "caracrea.scar.back" : "caracrea.scar.front").toLowerCase(Locale.ROOT);
                }
                boolean g0 = dans(mx, my, x, yy, w / 2, 18), g1 = dans(mx, my, x + w / 2, yy, w / 2, 18);
                optionBack(g, x, yy, w, 18, px, false, g0 || g1 ? 1 : 0, 1);
                chevron(g, x + 8, yy + 9, 3.4F, true, 1.2F, a(g0 ? WHITE : LIGHT, 255));
                chevron(g, x + w - 8, yy + 9, 3.4F, false, 1.2F, a(g1 ? WHITE : LIGHT, 255));
                text(g, font, zone, BOLD_9, x + w / 2, yy + 9, a(LIGHT, 255), CENTRE);
                yy += 22;
                preparer();
                for (Curseur c : reglages) {
                    c.x = x;
                    c.y = yy;
                    c.w = w;
                    c.dessiner(g, mx, my);
                    yy += 23;
                }
                boolean survol = dans(mx, my, x, yy, w, 16);
                rect(g, x, yy, x + w, yy + 16, a(DANGER, survol ? 60 : 26));
                border(g, x, yy, w, 16, px, a(DANGER, survol ? 220 : 120));
                text(g, font, retirer, BOLD_9, x + w / 2, yy + 8, a(survol ? WHITE : DANGER, 255), CENTRE);
                yy += 20;
            }
            if (tropPres) {
                for (int i = 0; i < alerte.size() && i < 2; i++) {
                    line(g, font, alerte.get(i), TEXT_9, x, yy + 4 + i * 9, a(SCAR, 255));
                }
            }
        }

        @Override
        boolean clic(double mx, double my) {
            float l = (w - 8) / 3;
            for (int i = 0; i < Scar.COUNT; i++) {
                if (dans(mx, my, x + i * (l + 4), y + 15, l, 16)) {
                    cicatrice = i;
                    tropPres = false;
                    zoneVue = -1;
                    SonsUi.clic(0.4F);
                    return true;
                }
            }
            float yy = y + 15 + 20;
            Trait[] t = traits();
            nouveauPas = true;
            if (!posee()) {
                if (dans(mx, my, x, yy, w, 18)) {
                    // sur la joue, la poitrine puis le bras : trois places qui ne se gênent pas
                    int[][] departs = {{1, 14, 44}, {5, 32, 40}, {7, 32, 40}, {9, 32, 30}, {11, 32, 30}};
                    for (int[] d : departs) {
                        Appearance suivant = courant.with(t[Scar.X], d[1]).with(t[Scar.Y], d[2]).with(t[Scar.ANGLE], 12).with(t[Scar.SIZE], 3).with(t[Scar.BEND], Scar.BENDS)
                                .with(t[Scar.ZONE], d[0]);
                        if (Scar.valid(suivant) && !suivant.equals(courant)) {
                            tropPres = false;
                            poser(suivant);
                            SonsUi.clic(0.5F);
                            return true;
                        }
                    }
                    tropPres = true;
                    return true;
                }
                return false;
            }
            if (dans(mx, my, x, yy, w, 18)) {
                int zones = Scar.Zone.VALUES.length;
                int z = courant.get(t[Scar.ZONE]) - 1;
                int sens = mx < x + w / 2 ? -1 : 1;
                for (int k = 1; k < zones; k++) {
                    int autre = Math.floorMod(z + sens * k, zones);
                    Appearance suivant = courant.with(t[Scar.ZONE], autre + 1);
                    // le torse est toujours sous un vêtement : une cicatrice n'y serait jamais vue
                    if (Scar.Zone.VALUES[autre].part != Scar.Part.BODY && Scar.valid(suivant)) {
                        tropPres = false;
                        poser(suivant);
                        SonsUi.clic(0.4F);
                        break;
                    }
                }
                return true;
            }
            yy += 22;
            preparer();
            for (Curseur c : reglages) {
                c.x = x;
                c.y = yy;
                c.w = w;
                if (c.clic(mx, my)) {
                    return true;
                }
                yy += 23;
            }
            if (dans(mx, my, x, yy, w, 16)) {
                tropPres = false;
                poser(courant.with(t[Scar.ZONE], 0));
                SonsUi.clic(0.5F);
                return true;
            }
            return false;
        }
    }

    // ------------------------------------------------------------------------------------------- souris et clavier

    @Override
    public boolean mouseClicked(double mx, double my, int bouton) {
        if (bouton != 0) {
            return super.mouseClicked(mx, my, bouton);
        }
        if (!premiereFois && Ui.surCroix(mx, my, width - (int) MARGE - Ui.CROIX, 8)) {
            SonsUi.fermer(0.6F);
            fermer();
            return true;
        }
        if (my < TETE) {
            float x = MARGE + 4;
            for (Onglet o : ONGLETS) {
                float w = largeursOnglets[o.ordinal()];
                if (dans(mx, my, x - 5, 22, w + 10, 22)) {
                    if (o != onglet) {
                        SonsUi.clic(0.5F);
                        zoom = 1;
                        ouvrir(o);
                    }
                    return true;
                }
                x += w + 18;
            }
            return true;
        }
        float y = yBarre();
        if (my >= y - 2) {
            float w1 = largeurHasard;
            if (dans(mx, my, MARGE, y, w1, 22)) {
                auHasard(false);
            } else if (dans(mx, my, MARGE + w1 + 4, y, GAUCHE - w1 - 4, 22)) {
                auHasard(true);
            } else if (dans(mx, my, width - MARGE - DROITE, y, DROITE, 22)) {
                valider();
            } else {
                for (int i = 0; i < 3; i++) {
                    if (dans(mx, my, sceneCX - 35 + i * 24, y, 22, 22)) {
                        if (i == 2) {
                            annuler();
                        } else {
                            angle += i == 0 ? -45 : 45;
                            SonsUi.clic(0.4F);
                        }
                    }
                }
            }
            return true;
        }
        boolean aGauche = mx < scene0, aDroite = mx >= scene1;
        if (aGauche || aDroite) {
            if (dans(mx, my, aGauche ? MARGE : width - MARGE - DROITE, TETE + 6, aGauche ? GAUCHE : DROITE, hauteurPanneau)) {
                for (Bloc b : aGauche ? gauche : droite) {
                    if (b.clic(mx, my)) {
                        break;
                    }
                }
            }
            return true;
        }
        glisse = true;
        return true;
    }

    @Override
    public boolean mouseDragged(double mx, double my, int bouton, double dx, double dy) {
        if (tenu != null) {
            tenu.glisser(mx);
            return true;
        }
        if (glisse) {
            angle += (float) dx * 1.1F;
            angleVu += (float) dx * 1.1F;       // sous le doigt, sans retard
            return true;
        }
        return super.mouseDragged(mx, my, bouton, dx, dy);
    }

    @Override
    public boolean mouseReleased(double mx, double my, int bouton) {
        glisse = false;
        if (tenu != null) {
            tenu = null;
            nouveauPas = true;
        }
        return super.mouseReleased(mx, my, bouton);
    }

    @Override
    public boolean mouseScrolled(double mx, double my, double delta) {
        if (mx >= scene1) {
            defile = Mth.clamp(defile - (float) delta * 26, 0, defileMax);
        } else if (mx >= scene0) {
            zoom = Mth.clamp(zoom * (delta > 0 ? 0.9F : 1.11F), 0.55F, 2.15F / onglet.cadre);
        }
        return true;
    }

    @Override
    public boolean keyPressed(int touche, int scan, int modifs) {
        boolean ctrl = (modifs & GLFW.GLFW_MOD_CONTROL) != 0;
        if (touche == GLFW.GLFW_KEY_ENTER || touche == GLFW.GLFW_KEY_KP_ENTER) {
            valider();
            return true;
        }
        if (touche == GLFW.GLFW_KEY_Z && ctrl) {
            annuler();
            return true;
        }
        if (touche == GLFW.GLFW_KEY_R && ctrl) {
            auHasard((modifs & GLFW.GLFW_MOD_SHIFT) != 0);
            return true;
        }
        if (touche == GLFW.GLFW_KEY_LEFT || touche == GLFW.GLFW_KEY_RIGHT) {
            angle += touche == GLFW.GLFW_KEY_LEFT ? -45 : 45;
            return true;
        }
        if (touche >= GLFW.GLFW_KEY_1 && touche < GLFW.GLFW_KEY_1 + ONGLETS.length) {
            zoom = 1;
            ouvrir(ONGLETS[touche - GLFW.GLFW_KEY_1]);
            return true;
        }
        if (touche == GLFW.GLFW_KEY_TAB) {
            zoom = 1;
            ouvrir(ONGLETS[Math.floorMod(onglet.ordinal() + ((modifs & GLFW.GLFW_MOD_SHIFT) != 0 ? -1 : 1), ONGLETS.length)]);
            return true;
        }
        return super.keyPressed(touche, scan, modifs);
    }
}
