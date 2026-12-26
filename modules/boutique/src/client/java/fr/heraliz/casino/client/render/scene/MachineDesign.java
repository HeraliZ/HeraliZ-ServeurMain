package fr.heraliz.casino.client.render.scene;

import java.util.Random;

/**
 * Modele 3D d'une machine (Java pur : partage par le jeu et l'apercu hors-jeu).
 * Repere : pixels (1/16 bloc), origine au coin du bloc principal, face avant vers +Z, +X a droite du joueur.
 * La carrosserie (body) est fixe et "cuite" une fois ; les parties animees sont redessinees a chaque image
 * a partir de la "vue" de la machine (etat du jeu synchronise).
 *
 * @param <V> vue (etat du jeu) lue par le modele
 */
public abstract class MachineDesign<V> {
    /** Identifiant du modele (caches, reglages). */
    public final String id;
    /** Atlas de textures : textures/machine/&lt;atlas&gt;.png (+ _glow.png) ; le meme que l'identifiant, sauf atlas partage. */
    public final String atlas;
    public final int glow, accent;
    /** Niveau de detail (1 = plein, ~0.5 = eloigne). */
    public float detail = 1f;
    /** Hauteur du texte flottant (px). */
    public float labelY = 44;
    /** Echelle du modele dans l'inventaire (bloc = 1). */
    public float itemScale = 0.55f;

    private final Pose pose = new Pose();
    private volatile boolean built;

    protected MachineDesign(String id, int glow, int accent) {
        this(id, id, glow, accent);
    }

    /** Modele dont les textures sont dans un atlas partage avec d'autres (elements de decor). */
    protected MachineDesign(String id, String atlas, int glow, int accent) {
        this.id = id;
        this.atlas = atlas;
        this.glow = glow;
        this.accent = accent;
    }

    public final void ensureBuilt() {
        if (!built) {
            synchronized (this) {
                if (!built) {
                    build();
                    built = true;
                }
            }
        }
    }

    public boolean isBuilt() {
        return built;
    }

    /** Construit les maillages. */
    protected abstract void build();

    /** Carrosserie fixe. */
    protected abstract void body(Pose p, DrawList out);

    /** Parties animees (chaque image). */
    protected abstract void animate(Scene s, V v, Pose p, DrawList out);

    /** Vue de repos (inventaire, apercu, machine jamais utilisee). */
    public abstract V newView();

    /**
     * Apercu hors-jeu : vue d'une partie de demonstration commencee au tick DEMO_START (la scene est a DEMO_START + t).
     */
    public V demoView(float t) {
        return newView();
    }

    /** Duree de la demonstration (ticks). */
    public int demoLength() {
        return 100;
    }

    public static final long DEMO_START = 1000;

    /** Particules et sons (une fois par tick client). */
    public void tickFx(Scene s, V v, FxSink fx, Random r) {
    }

    // =================================================================== camera et zones cliquables
    /** Plans de camera demandes par l'ecran de jeu : attente / mises, partie en cours, resultat. */
    public static final int CAM_MENU = 0, CAM_PLAY = 1, CAM_RESULT = 2;

    /** Plan de camera (repere du modele, px) : position de l'oeil, point vise, champ de vision vertical (degres). */
    public static final class Shot {
        public float ex, ey, ez, tx, ty, tz, fov = 50;

        public Shot set(float ex, float ey, float ez, float tx, float ty, float tz, float fov) {
            this.ex = ex;
            this.ey = ey;
            this.ez = ez;
            this.tx = tx;
            this.ty = ty;
            this.tz = tz;
            this.fov = fov;
            return this;
        }
    }

    /** Camera du joueur quand il joue sur la machine. Par defaut : vue de face cadrant la machine. */
    public void camera(V v, Scene s, int mode, Shot out) {
        out.set(8, labelY * 0.6f, 12 + labelY * 1.05f, 8, labelY * 0.45f, 8, 50);
    }

    /** La camera est loin des yeux du joueur local et doit le montrer (duels : on se voit face a l'adversaire). */
    public boolean showsLocalPlayer(V v, Scene s) {
        return false;
    }

    /** La machine a un ecran qu'on peut agrandir (zoom du joueur). */
    public boolean zoomable() {
        return false;
    }

    /**
     * Image de l'ecran de la machine (repere du modele, px), face a +Z : {x0, y0, x1, y1, z}. Le zoom du joueur ("la
     * tete dans l'ecran") et l'intro la cadrent en entier dans l'image ; null si la machine n'a pas d'ecran ou si un
     * plan cinematique est en cours (roue, agrandissement...).
     */
    public float[] screenRect(V v, Scene s) {
        return null;
    }

    @SuppressWarnings("unchecked")
    public final float[] screenRectRaw(Object v, Scene s) {
        try {
            return screenRect((V) v, s);
        } catch (RuntimeException e) {
            return null;
        }
    }

    /** Cadrage de l'ecran impose par la machine (0..1) : l'intro de la machine se joue la camera devant l'ecran. */
    public float screenFocus(V v, Scene s) {
        return 0;
    }

    @SuppressWarnings("unchecked")
    public final float screenFocusRaw(Object v, Scene s) {
        try {
            return screenFocus((V) v, s);
        } catch (RuntimeException e) {
            return 0;
        }
    }

    /**
     * Ecran de fin de partie affiche (gain total d'un bonus), 0..1 : la partie se termine, les boutons du joueur
     * reviennent par-dessus. 0 par defaut.
     */
    public float summary(V v, Scene s) {
        return 0;
    }

    @SuppressWarnings("unchecked")
    public final float summaryRaw(Object v, Scene s) {
        try {
            return summary((V) v, s);
        } catch (RuntimeException e) {
            return 0;
        }
    }

    @SuppressWarnings("unchecked")
    public final boolean showsLocalPlayerRaw(Object v, Scene s) {
        return showsLocalPlayer((V) v, s);
    }

    /** Zones cliquables (cases, dalles, cartes...) ; aucune par defaut. */
    public void hotspots(V v, Scene s, Hotspots out) {
    }

    @SuppressWarnings("unchecked")
    public final void cameraRaw(Object v, Scene s, int mode, Shot out) {
        ensureBuilt();
        try {
            camera((V) v, s, mode, out);
        } catch (RuntimeException e) {
            // donnees de partie illisibles : camera par defaut plutot qu'un plantage
            out.set(8, 30, 60, 8, 20, 8, 50);
        }
    }

    @SuppressWarnings("unchecked")
    public final void hotspotsRaw(Object v, Scene s, Hotspots out) {
        out.clear();
        try {
            hotspots((V) v, s, out);
        } catch (RuntimeException e) {
            out.clear();
        }
    }

    // =================================================================== points d'entree
    public final void renderBody(DrawList out) {
        ensureBuilt();
        body(pose.reset(), out);
    }

    public final void renderAnimated(Scene s, V v, DrawList out) {
        ensureBuilt();
        animate(s, v, pose.reset(), out);
    }

    @SuppressWarnings("unchecked")
    public final void renderAnimatedRaw(Scene s, Object v, DrawList out) {
        renderAnimated(s, (V) v, out);
    }

    @SuppressWarnings("unchecked")
    public final void tickFxRaw(Scene s, Object v, FxSink fx, Random r) {
        try {
            tickFx(s, (V) v, fx, r);
        } catch (RuntimeException ignored) {
            // un effet rate ne doit jamais faire planter le jeu
        }
    }

    // =================================================================== utilitaires
    protected int seg(int n) {
        return Math.max(3, Math.round(n * detail));
    }

    protected static float rnd(Random r, float s) {
        return (r.nextFloat() - 0.5f) * 2 * s;
    }

    protected static void burst(FxSink fx, Random r, float x, float y, float z, int c1, int c2, int count, float speed, float size) {
        for (int i = 0; i < count; i++) {
            double th = r.nextDouble() * Math.PI * 2;
            double ph = Math.acos(2 * r.nextDouble() - 1);
            double sp = speed * (0.4 + r.nextDouble() * 0.8);
            fx.particle(FxSink.SPARK, x, y, z, (float) (Math.sin(ph) * Math.cos(th) * sp), (float) (Math.cos(ph) * sp),
                    (float) (Math.sin(ph) * Math.sin(th) * sp), r.nextInt(3) == 0 ? c2 : c1, size * (0.6f + r.nextFloat() * 0.8f), 18 + r.nextInt(16));
        }
    }

    /** Pluie de pieces / confettis au-dessus d'un point (gros gains). */
    protected static void fountain(FxSink fx, Random r, float x, float y, float z, int kind, int[] colors, int count, float up) {
        for (int i = 0; i < count; i++) {
            // confettis fins : la camera du joueur est tout pres de l'ecran de la machine
            fx.particle(kind, x + rnd(r, 2f), y, z + rnd(r, 2f), rnd(r, 0.5f), up * (0.6f + r.nextFloat() * 0.6f), rnd(r, 0.5f),
                    colors[r.nextInt(colors.length)], 0.45f + r.nextFloat() * 0.45f, 30 + r.nextInt(25));
        }
    }

    /** Evenement ponctuel : vrai au tick "k" (entier) de l'animation. */
    protected static boolean at(float t, int k) {
        return t >= k && t < k + 1;
    }

    /**
     * Textes de la scene (24/12) : Oswald grasse condensee, dessinee par le jeu ({@code render/TexteScene}). GRAND : ses
     * capitales sont un peu plus hautes que la taille demandee (elle est bien plus etroite que l'ancienne police pixel, sur
     * laquelle les modeles ont ete regles) ; CONDENSE : un texte russe se resserre, son alphabet est plus large.
     */
    public static final float GRAND = 1.15f, CONDENSE = 0.8f;

    /** Texte qui contient du cyrillique. */
    public static boolean cyrillique(String s) {
        for (int i = 0; i < s.length(); i++) if (s.charAt(i) >= 0x400 && s.charAt(i) < 0x460) return true;
        return false;
    }

    /**
     * Largeur d'un texte, telle qu'elle est dessinee, pour une taille de 7 (hauteur demandee des capitales). Une seule
     * graisse : {@code bold} est garde pour les modeles, il ne change plus la largeur.
     */
    public static float textUnits(String s, boolean bold) {
        int w = 0;
        for (int i = 0; i < s.length(); i++) {
            int l = largeur(s.charAt(i));
            w += l > 0 ? l : 700;
        }
        return w * (7 * GRAND / 1000f) * (cyrillique(s) ? CONDENSE : 1);
    }

    private static int largeur(char c) {
        if (c >= 0x20 && c < 0x180) return LATIN[c - 0x20];
        if (c >= 0x400 && c < 0x460) return CYRILLIQUE[c - 0x400];
        return switch (c) {
            case '–' -> SIGNES[0];
            case '—' -> SIGNES[1];
            case '‘' -> SIGNES[2];
            case '’' -> SIGNES[3];
            case '“' -> SIGNES[4];
            case '”' -> SIGNES[5];
            case '•' -> SIGNES[6];
            case '…' -> SIGNES[7];
            case '›' -> SIGNES[8];
            case '‹' -> SIGNES[9];
            case '−' -> SIGNES[10];
            default -> 700;
        };
    }

    // <largeurs> table ecrite par modules/boutique/outils/largeurs_scene.py --installer
    private static final short[] LATIN = {
            316, 317, 444, 659, 599, 1242, 704, 210, 417, 405, 522, 554, 294, 400, 301, 521, 679, 475, 635, 635, 647, 628, 664, 542, 643, 664, 343,
            352, 491, 546, 491, 596, 1173, 680, 726, 695, 723, 552, 536, 719, 753, 372, 431, 700, 547, 869, 693, 723, 705, 723, 741, 635, 549, 726,
            649, 860, 636, 609, 535, 410, 521, 400, 588, 454, 379, 568, 625, 578, 621, 580, 395, 620, 628, 327, 332, 630, 338, 930, 626, 596, 623,
            622, 473, 523, 433, 622, 520, 737, 546, 553, 484, 462, 323, 468, 594, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 316, 293, 564, 605, 685, 586, 268, 584, 525, 1091, 543, 602, 616, 0, 1099, 454, 667, 554, 585, 585, 379,
            606, 643, 279, 436, 464, 533, 610, 1052, 1105, 1138, 595, 680, 680, 680, 680, 680, 680, 874, 695, 552, 552, 552, 552, 372, 372, 372, 372,
            695, 693, 723, 723, 723, 723, 723, 600, 706, 726, 726, 726, 726, 609, 694, 669, 568, 568, 568, 568, 568, 568, 837, 578, 580, 580, 580,
            580, 346, 346, 346, 346, 642, 626, 596, 596, 596, 596, 596, 563, 589, 622, 622, 622, 622, 553, 610, 553, 0, 0, 680, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 346, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 886, 870, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
            0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0};
    private static final short[] CYRILLIQUE = {
            0, 877, 1061, 823, 1013, 932, 414, 414, 825, 1418, 1477, 1061, 951, 0, 914, 1020, 1004, 956, 956, 823, 1040, 877, 1340, 927, 1065, 1065,
            951, 990, 1273, 1049, 1092, 1042, 919, 1017, 840, 914, 1229, 945, 1049, 969, 1405, 1434, 1061, 1271, 935, 1014, 1432, 992, 802, 856, 798,
            634, 880, 812, 1140, 750, 864, 864, 806, 812, 1028, 832, 846, 831, 876, 794, 706, 805, 1092, 791, 862, 771, 1178, 1210, 839, 1052, 773,
            785, 1154, 808, 0, 812, 855, 634, 784, 725, 379, 355, 379, 1165, 1202, 855, 806, 0, 818, 826};
    private static final short[] SIGNES = {
            689, 1298, 252, 252, 504, 496, 590, 820, 341, 356, 584};
    // </largeurs>

    /** Taille (hauteur des capitales, px) pour que le texte tienne dans "maxWidth" px. */
    public static float fit(String s, float size, float maxWidth, boolean bold) {
        float w = textUnits(s, bold) * size / 7f;
        return w <= maxWidth ? size : size * maxWidth / w;
    }

    /** Texte des montants : 12500 -> "12 500". */
    public static String fmt(long n) {
        String s = Long.toString(Math.abs(n));
        StringBuilder b = new StringBuilder();
        int len = s.length();
        for (int i = 0; i < len; i++) {
            b.append(s.charAt(i));
            int left = len - i - 1;
            if (left > 0 && left % 3 == 0) b.append(' ');
        }
        return (n < 0 ? "-" : "") + b;
    }
}
