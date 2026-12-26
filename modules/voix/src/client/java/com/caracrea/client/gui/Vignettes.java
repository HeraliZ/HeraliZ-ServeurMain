package com.caracrea.client.gui;

import com.caracrea.CaraCrea;
import com.caracrea.character.Appearance;
import com.caracrea.character.Catalog;
import com.caracrea.character.FaceState;
import com.caracrea.character.Trait;
import com.caracrea.paint.Canvas;
import com.caracrea.paint.Portrait;
import com.caracrea.paint.SkinPainter;
import net.minecraft.client.gui.GuiGraphics;

import java.util.ArrayList;
import java.util.List;
import java.util.Queue;
import java.util.concurrent.ConcurrentLinkedQueue;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

/**
 * Les vignettes du créateur : le personnage du joueur avec chaque choix possible ({@link Vue}). Elles sont peintes et
 * dessinées sur un fil d'arrière-plan peu prioritaire, celles de la page ouverte d'abord, puis celles des autres pages : on
 * passe d'une page à l'autre sans attendre. Quand le personnage change, seules les vignettes concernées sont refaites, et
 * l'ancienne image reste affichée en attendant. Le fil qui affiche n'envoie que quelques petits morceaux de texture par image.
 */
final class Vignettes {
    /** Au plus fin : 4 pixels par point du canevas (écran 2560 x 1440) ; au-delà, l'image est agrandie. */
    private static final float FINESSE_MAX = 4;
    private static final int LARGEUR = 2048;
    /** Entre deux vignettes : le bord transparent de chacune. */
    private static final int MARGE = 2 * PlancheGui.BORD;
    /** Vignettes envoyées à la carte graphique par image affichée, au plus. */
    private static final int ENVOIS = 4;

    private static final ExecutorService PEINTRE = Executors.newSingleThreadExecutor(r -> {
        Thread fil = new Thread(r, "CaraCrea thumbnails");
        fil.setDaemon(true);
        fil.setPriority(Thread.MIN_PRIORITY + 1);
        return fil;
    });

    /** Une vignette et sa place dans la texture. */
    private static final class Case {
        final Vue vue;
        final int valeur;
        int x;
        int y;
        int w;
        int h;
        /** Ce que montre la dernière image peinte (lu et écrit par le peintre seulement). */
        long peinte;
        /** L'image est dans la texture. */
        boolean prete;
        float apparition;

        Case(Vue vue, int valeur) {
            this.vue = vue;
            this.valeur = valeur;
        }
    }

    private record Image(Case place, int[] pixels) {
    }

    private final Case[][] cases = new Case[Vue.TOUTES.length][];
    private final List<Case> ordre = new ArrayList<>();
    private final Queue<Image> pretes = new ConcurrentLinkedQueue<>();
    private final PlancheGui planche;
    private volatile Appearance voulue;
    private volatile long changeLe;
    private volatile Trait[] page = {};
    private volatile boolean fermee;
    private boolean auTravail;

    // Au peintre seulement.
    private final Portrait portrait = new Portrait();
    private final Canvas atlas = new Canvas(Canvas.DETAIL_SIZE);
    private Canvas fond;
    private Appearance fondDe;

    /** Une case du panneau, en points du canevas. */
    interface Taille {
        float largeur(Vue vue);

        float hauteur(Vue vue);
    }

    /** {@code echelle} : pixels de l'écran par point du canevas. */
    Vignettes(float echelle, Taille taille) {
        float k = Math.min(FINESSE_MAX, echelle);
        int x = PlancheGui.BORD;
        int y = PlancheGui.BORD;
        int ligne = 0;
        for (Vue vue : Vue.TOUTES) {
            List<Case> liste = new ArrayList<>();
            int w = Math.round(taille.largeur(vue) * k);
            int h = Math.round(taille.hauteur(vue) * k);
            for (int v = 0; v < Catalog.count(vue.trait); v++) {
                if (!Catalog.offered(vue.trait, v)) {
                    continue;
                }
                Case c = new Case(vue, v);
                if (x + w + PlancheGui.BORD > LARGEUR) {
                    x = PlancheGui.BORD;
                    y += ligne + MARGE;
                    ligne = 0;
                }
                c.x = x;
                c.y = y;
                c.w = w;
                c.h = h;
                x += w + MARGE;
                ligne = Math.max(ligne, h);
                liste.add(c);
            }
            cases[vue.ordinal()] = liste.toArray(new Case[0]);
            ordre.addAll(liste);
        }
        y += ligne + MARGE;
        x = PlancheGui.BORD;
        ligne = 0;
        for (Rond rond : Rond.values()) {
            for (int i = 0; i < RONDS; i++) {
                int cote = rond.cote(i, k);
                ronds[rond.ordinal()][i] = new int[]{x, y, cote};
                x += cote + MARGE;
                ligne = Math.max(ligne, cote);
            }
        }
        finesse = k;
        planche = new PlancheGui("createur/vignettes", LARGEUR, y + ligne + PlancheGui.BORD);
        for (Rond rond : Rond.values()) {
            for (int i = 0; i < RONDS; i++) {
                int[] r = ronds[rond.ordinal()][i];
                planche.poser(r[0], r[1], r[2], r[2], rond.image(i, k));
            }
        }
    }

    /**
     * Les pastilles de couleur, à leur vraie taille : une image blanche teintée, au lieu de centaines de triangles pour un
     * cercle lisse (la page des hauts en montre une quarantaine).
     */
    enum Rond {
        GRAND(25), PETIT(15.5F), POINT(8.8F);

        final float diametre;

        Rond(float diametre) {
            this.diametre = diametre;
        }

        /** Rayons intérieur et extérieur, en points du canevas : disque plein, trait de son bord, anneau de ce qui est choisi. */
        private float dedans(int quoi, float k) {
            return switch (quoi) {
                case DISQUE -> -1;
                case BORD -> diametre / 2 - 1 / k;
                default -> diametre / 2 + 1.2F;
            };
        }

        private float dehors(int quoi) {
            return quoi == ANNEAU ? diametre / 2 + 2.6F : diametre / 2;
        }

        int cote(int quoi, float k) {
            return 2 * (int) Math.ceil(dehors(quoi) * k) + 2;
        }

        int[] image(int quoi, float k) {
            int cote = cote(quoi, k);
            int[] pixels = new int[cote * cote];
            float dehors = dehors(quoi) * k;
            float dedans = dedans(quoi, k) * k;
            for (int y = 0; y < cote; y++) {
                for (int x = 0; x < cote; x++) {
                    float d = (float) Math.hypot(x + 0.5F - cote / 2F, y + 0.5F - cote / 2F);
                    float plein = Math.max(0, Math.min(1, dehors - d + 0.5F)) * (dedans < 0 ? 1 : Math.max(0, Math.min(1, d - dedans + 0.5F)));
                    pixels[y * cote + x] = Math.round(255 * plein) << 24 | 0xFFFFFF;
                }
            }
            return pixels;
        }
    }

    static final int DISQUE = 0;
    static final int BORD = 1;
    static final int ANNEAU = 2;
    private static final int RONDS = 3;
    private final int[][][] ronds = new int[Rond.values().length][RONDS][];
    private final float finesse;

    /** Un rond centré en ({@code cx}, {@code cy}), agrandi {@code taille} fois (1 : net au pixel près), de cette couleur. */
    void rond(GuiGraphics g, Rond rond, int quoi, float cx, float cy, float taille, int argb) {
        int[] r = ronds[rond.ordinal()][quoi];
        float c = r[2] / finesse * taille;
        float x = cx - c / 2;
        float y = cy - c / 2;
        if (taille == 1) {
            x = CreatorUi.snapX(g, x);
            y = CreatorUi.snapY(g, y);
        }
        planche.dessiner(x, y, x + c, y + c, r[0], r[1], r[2], r[2], argb);
    }

    /** Le personnage à montrer, et les choix de la page ouverte (peints d'abord). */
    void montrer(Appearance personnage, Trait[] traits) {
        page = traits;
        if (!personnage.equals(voulue)) {
            changeLe = System.nanoTime();
        }
        voulue = personnage;
        synchronized (this) {
            if (auTravail || fermee) {
                return;
            }
            auTravail = true;
        }
        PEINTRE.execute(this::peindre);
    }

    private void peindre() {
        try {
            boucle();
        } catch (Throwable t) {
            // mémoire pleine, par exemple : les vignettes s'arrêtent là, l'écran continue, et le prochain choix réessaie
            CaraCrea.LOGGER.warn("Vignettes du créateur arrêtées : {}", t.toString());
            synchronized (this) {
                auTravail = false;
            }
        }
    }

    private void boucle() {
        while (!fermee) {
            Appearance a = voulue;
            Case c = prochaine(a);
            if (c != null && !montree(c) && System.nanoTime() - changeLe < CALME) {
                attendre();
                continue;                              // le personnage ou la page a pu changer entre-temps
            }
            if (c == null) {
                synchronized (this) {
                    if (voulue == a) {
                        auTravail = false;
                        return;
                    }
                }
                continue;
            }
            try {
                pretes.add(new Image(c, image(a, c)));
            } catch (RuntimeException e) {
                CaraCrea.LOGGER.warn("Vignette {} {} : {}", c.vue, c.valeur, e.toString());   // sa case reste vide, les autres continuent
            }
            c.peinte = cle(a, c);
        }
    }

    /** Les autres pages attendent que le joueur ait fini de régler celle-ci. */
    private static final long CALME = 400_000_000L;

    private static void attendre() {
        try {
            Thread.sleep(40);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    /** La prochaine vignette à refaire, ou null quand tout est à jour. */
    private Case prochaine(Appearance a) {
        for (Trait trait : page) {
            Vue vue = Vue.de(trait);
            if (vue != null) {
                for (Case c : cases[vue.ordinal()]) {
                    if (c.peinte != cle(a, c)) {
                        return c;
                    }
                }
            }
        }
        for (Case c : ordre) {
            if (c.peinte != cle(a, c)) {
                return c;
            }
        }
        return null;
    }

    private boolean montree(Case c) {
        for (Trait trait : page) {
            if (trait == c.vue.trait) {
                return true;
            }
        }
        return false;
    }

    /** Résumé de tout ce que montre une vignette : deux fois le même, c'est la même image. */
    private static long cle(Appearance a, Case c) {
        long n = 7;
        for (Trait trait : c.vue.comptent()) {
            n = n * 1_000_003L + (trait == c.vue.trait ? c.valeur : a.get(trait)) + 1;
        }
        return n;
    }

    private int[] image(Appearance a, Case c) {
        if (fond == null || !a.equals(fondDe)) {
            fond = SkinPainter.paintDetail(a, FaceState.NEUTRAL);
            fondDe = a;
        }
        Appearance avec = a.with(c.vue.trait, c.valeur);
        if (c.vue.sansFrange()) {
            avec = avec.with(Trait.HAIR_STYLE, 0);     // « chauve »
        }
        if (c.vue.sansBarbe()) {
            avec = avec.with(Trait.FACIAL_HAIR, 0);    // « aucune »
        }
        Canvas peint = atlas;
        if (c.vue.zone == null) {
            peint = SkinPainter.paintDetail(avec, FaceState.NEUTRAL);
        } else {
            System.arraycopy(fond.pixels(), 0, atlas.pixels(), 0, atlas.pixels().length);
            SkinPainter.repaint(atlas, avec, c.vue.zone);
        }
        return portrait.dessiner(avec, peint, c.vue.cadre, c.w, c.h);
    }

    /** Reçoit les vignettes prêtes, quelques-unes par image ; {@code pas} : durée de l'image, en soixantièmes de seconde. */
    void recevoir(float pas) {
        for (int i = 0; i < ENVOIS; i++) {
            Image image = pretes.poll();
            if (image == null) {
                break;
            }
            Case c = image.place;
            planche.poser(c.x, c.y, c.w, c.h, image.pixels);
            c.prete = true;
        }
        for (Case c : ordre) {
            if (c.prete && c.apparition < 1) {
                c.apparition = Math.min(1, c.apparition + 0.12F * pas);
            }
        }
    }

    void commencer(GuiGraphics g) {
        planche.commencer(g);
    }

    /** La {@code n}-ième vignette d'une vue, sur ce rectangle ; rien tant qu'elle n'est pas prête. */
    void dessiner(Vue vue, int n, float x0, float y0, float x1, float y1, float alpha) {
        Case c = cases[vue.ordinal()][n];
        if (c.apparition > 0) {
            planche.dessiner(x0, y0, x1, y1, c.x, c.y, c.w, c.h, CreatorUi.a(0xFFFFFF, 255 * alpha * c.apparition));
        }
    }

    void finir() {
        planche.finir();
    }

    void fermer() {
        fermee = true;
        planche.fermer();
    }
}
