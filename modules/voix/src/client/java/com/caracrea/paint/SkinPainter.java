package com.caracrea.paint;

import com.caracrea.character.Appearance;
import com.caracrea.character.BodyType;
import com.caracrea.character.FaceState;
import com.caracrea.model.Slot;

/**
 * Paints a character. Painting is deterministic, so every client produces
 * the same textures for the same appearance, and it uses no shared state,
 * so it runs on a background thread.
 *
 * <ul>
 *   <li>The skin: the vanilla 64x64 layout at 4x, read by the tab list, the
 *   first-person hands, corpses, characters of other mods and the classic cubic body.</li>
 *   <li>The detail atlas of the 3D body, painted at 8x: head, body, arms,
 *   hands, legs and hair in high definition.</li>
 *   <li>The face in its 24 states (3 for the eyes, 8 mouth shapes),
 *   painted once, so blinking and talking only swap pixels in game.</li>
 * </ul>
 */
public final class SkinPainter {
    /** Number of face states: {@link FaceState#EYES_OPEN} + 1 eye levels times the mouth levels. */
    public static final int FACE_STATES = (FaceState.EYES_OPEN + 1) * FaceState.MOUTH_SHAPES;

    /** The head in the vanilla layout at 8x: texels 0..32 x 0..16, also its place in the atlas. */
    public static final Rect HD_HEAD = new Rect(0, 0, 32 * Canvas.HD_SCALE, 16 * Canvas.HD_SCALE);

    private SkinPainter() {
    }

    /** Both textures of a character. */
    public record Painted(Canvas skin, Canvas detail) {
    }

    /**
     * The face in every state: {@code hd[state]} is the front of the head in
     * the atlas ({@link #hdFaceRect()}), {@code flat[state][region]} the
     * {@link #faceRegions()} of the skin.
     */
    public record FaceVariants(int[][] hd, int[][][] flat) {
    }

    public static int index(FaceState state) {
        return state.eyes() * FaceState.MOUTH_SHAPES + state.mouth();
    }

    public static FaceState state(int index) {
        return new FaceState(index / FaceState.MOUTH_SHAPES, index % FaceState.MOUTH_SHAPES);
    }

    public static Painted paint(Appearance appearance, FaceState state) {
        return new Painted(paintSkin(appearance, state), paintDetail(appearance, state));
    }

    /** The skin, vanilla layout: body, clothes, face, marks, beard, then hair. */
    public static Canvas paintSkin(Appearance appearance, FaceState state) {
        Canvas canvas = new Canvas(Canvas.SKIN_SIZE);
        LimbPainter.Look look = new LimbPainter.Look(appearance);
        BodyType type = appearance.bodyType();
        for (SkinLayout.Part part : MEMBRES) {
            for (SkinLayout.Face face : SkinLayout.Face.VALUES) {
                LimbPainter.face(look, part, face, 1).ecrire(canvas, SkinLayout.rect(part, face, type));
            }
        }
        DetailPainter.capuche(canvas, look, appearance);
        paintHead(canvas, appearance, state);
        return canvas;
    }

    private static final SkinLayout.Part[] MEMBRES = {SkinLayout.Part.BODY, SkinLayout.Part.RIGHT_ARM, SkinLayout.Part.LEFT_ARM,
            SkinLayout.Part.RIGHT_LEG, SkinLayout.Part.LEFT_LEG};

    /** The detail atlas, with the high-definition head in its corner. */
    public static Canvas paintDetail(Appearance appearance, FaceState state) {
        Canvas canvas = new Canvas(Canvas.DETAIL_SIZE);
        DetailPainter.paint(canvas, appearance);
        tete(canvas, appearance, state);
        DetailPainter.prolonger(canvas, appearance);
        return canvas;
    }

    /** Ce qu'une vignette du créateur montre : la tête, le haut ou le bas du corps. */
    public enum Zone { TETE, HAUT, BAS }

    /** Repeint, dans un atlas déjà peint, seulement la zone que change un choix ({@code appearance} : avec ce choix). */
    public static void repaint(Canvas atlas, Appearance appearance, Zone zone) {
        switch (zone) {
            case TETE -> {
                // chaque coiffure range ses boîtes à sa façon : la place des cheveux d'avant est rendue vide
                int[] pixels = atlas.pixels();
                int y0 = Slot.HAIR.v * Canvas.SCALE;
                for (int y = y0; y < y0 + Slot.HAIR.height * Canvas.SCALE; y++) {
                    int o = y * Canvas.DETAIL_SIZE + Slot.HAIR.u * Canvas.SCALE;
                    java.util.Arrays.fill(pixels, o, o + Slot.HAIR.width * Canvas.SCALE, 0);
                }
                DetailPainter.paint(atlas, appearance, DetailPainter.CHEVEUX);
                tete(atlas, appearance, FaceState.NEUTRAL);
            }
            case HAUT -> DetailPainter.paint(atlas, appearance, DetailPainter.TORSE | DetailPainter.BRAS);
            case BAS -> DetailPainter.paint(atlas, appearance, DetailPainter.TORSE | DetailPainter.JAMBES);
        }
    }

    /** La tête en haute définition, dans son coin de l'atlas. */
    private static void tete(Canvas canvas, Appearance appearance, FaceState state) {
        Canvas head = new Canvas(64 * Canvas.HD_SCALE, Canvas.HD_SCALE, HD_HEAD);
        paintHead(head, appearance, state);
        // The atlas and the 8x layout share the same pixel coordinates for the head.
        int[] from = head.pixels();
        int[] to = canvas.pixels();
        for (int y = 0; y < HD_HEAD.h(); y++) {
            System.arraycopy(from, y * HD_HEAD.w(), to, y * Canvas.DETAIL_SIZE, HD_HEAD.w());
        }
    }

    private static void paintHead(Canvas canvas, Appearance appearance, FaceState state) {
        FacePainter.paint(canvas, appearance, state);
        HairPainter.paint(canvas, appearance);
    }

    /** The front of the head in the atlas. */
    public static Rect hdFaceRect() {
        return SkinLayout.faceRect(Canvas.HD_SCALE);
    }

    /** The regions of the skin that depend on the face state: the front of the head. */
    public static Rect[] faceRegions() {
        return new Rect[]{SkinLayout.faceRect()};
    }

    /**
     * Paints the face in all its states. Le fond (peau, sourcils, cheveux) n'est peint qu'une fois ; les yeux (3 états) et
     * la bouche (8 formes) occupent des lignes différentes du visage : on peint chacun à part, puis on assemble les 24.
     */
    public static FaceVariants paintFaceVariants(Appearance appearance) {
        int[][] hd = etats(appearance, Canvas.HD_SCALE / Canvas.SCALE);
        int[][] flat = etats(appearance, 1);
        int[][][] regions = new int[FACE_STATES][][];
        for (int i = 0; i < FACE_STATES; i++) {
            regions[i] = new int[][]{flat[i]};
        }
        return new FaceVariants(hd, regions);
    }

    private static int[][] etats(Appearance a, int f) {
        int w = 32 * f;
        Surface fond = FacePainter.fond(a, f);
        // les cheveux passent par-dessus tout
        Rect face = SkinLayout.faceRect(Canvas.SCALE * f);
        Canvas devant = new Canvas(64 * Canvas.SCALE * f, Canvas.SCALE * f, face);
        HairPainter.paint(devant, a);
        int[] cheveux = devant.pixels();
        int[] lignes = FacePainter.lignesYeux(a);
        int yeux0 = lignes[0] * f;
        int bouche0 = FacePainter.ligneBouche(a) * f;
        int[] base = pixels(fond, cheveux, 0, w);
        int[][] yeux = new int[FaceState.EYES_OPEN + 1][];
        for (int e = 0; e < yeux.length; e++) {
            Surface s = new Surface(w, w, f);
            s.copier(fond, yeux0, bouche0);
            FacePainter.yeux(s, a, new FaceState(e, FaceState.MOUTH_REST));
            yeux[e] = pixels(s, cheveux, yeux0, bouche0);
        }
        int[][] out = new int[FACE_STATES][];
        for (int m = 0; m < FaceState.MOUTH_SHAPES; m++) {
            Surface s = new Surface(w, w, f);
            s.copier(fond, bouche0, w);
            BeardPainter.devant(s, a, new FaceState(FaceState.EYES_OPEN, m));
            int[] bouche = pixels(s, cheveux, bouche0, w);
            for (int e = 0; e < yeux.length; e++) {
                int[] tout = base.clone();
                System.arraycopy(yeux[e], 0, tout, yeux0 * w, yeux[e].length);
                System.arraycopy(bouche, 0, tout, bouche0 * w, bouche.length);
                out[index(new FaceState(e, m))] = tout;
            }
        }
        return out;
    }

    /** Lignes {@code y0} à {@code y1} d'un visage, cheveux posés dessus. */
    private static int[] pixels(Surface s, int[] cheveux, int y0, int y1) {
        int[] p = new int[(y1 - y0) * s.w];
        for (int i = 0, o = y0 * s.w; i < p.length; i++, o++) {
            p[i] = Colors.over(s.argb(o), cheveux[o]);
        }
        return p;
    }
}
