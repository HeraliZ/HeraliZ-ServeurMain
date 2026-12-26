package com.caracrea.paint;

import com.caracrea.character.Appearance;
import com.caracrea.character.Catalog;
import com.caracrea.character.Trait;
import com.caracrea.model.BoxSpec;
import com.caracrea.model.CharacterModelSpec;
import com.caracrea.model.CharacterModelSpec.HairShape;
import com.caracrea.paint.SkinLayout.Face;
import com.caracrea.paint.SkinLayout.Part;

/**
 * Les cheveux : les mêmes coupes qu'avant (longueurs, sens des mèches, raies), peintes mèche par mèche en haute
 * définition. Trois endroits, un seul dessin : les boîtes du corps 3D (coque aux pointes découpées et volumes), la tête
 * elle-même sous la coque (les racines, dans l'ombre), et la peau de Minecraft avec sa couche « chapeau » (corps au sol,
 * personnages). Repère : unités du modèle, comme les boîtes (haut du crâne à y = -8).
 */
final class HairPainter {
    private HairPainter() {
    }

    /** How a cut is painted: lock width and tips, how messy, the slant of the fringe, the flow on top, the shine. */
    private record HairLook(float lock, float tip, float messy, float sweep, Flow flow, float sheen, Kind kind, float fringeTip) {
        enum Flow { CROWN, PART, MIDDLE, BACK }

        enum Kind { STRAIGHT, CURLY, DREADS }

        static HairLook of(String id) {
            return switch (id) {
                case "crew" -> new HairLook(0.70F, 0.30F, 0.22F, 0.1F, Flow.CROWN, 0.10F, Kind.STRAIGHT, 0.26F);
                case "short_messy" -> new HairLook(0.95F, 0.80F, 0.60F, 0.25F, Flow.CROWN, 0.12F, Kind.STRAIGHT, 0.80F);
                case "side_part" -> new HairLook(1.10F, 0.45F, 0.15F, 0.75F, Flow.PART, 0.16F, Kind.STRAIGHT, 0.50F);
                case "quiff" -> new HairLook(1.00F, 0.36F, 0.18F, 0, Flow.BACK, 0.16F, Kind.STRAIGHT, 0.28F);
                case "slicked_back" -> new HairLook(1.20F, 0.30F, 0.05F, 0, Flow.BACK, 0.22F, Kind.STRAIGHT, 0.20F);
                case "undercut" -> new HairLook(1.10F, 0.55F, 0.22F, 0.65F, Flow.PART, 0.15F, Kind.STRAIGHT, 0.60F);
                case "fade" -> new HairLook(0.70F, 0.28F, 0.15F, 0, Flow.CROWN, 0.10F, Kind.STRAIGHT, 0.24F);
                case "curly_short", "afro" -> new HairLook(0.80F, 0.30F, 0.28F, 0, Flow.CROWN, 0.10F, Kind.CURLY, 0.32F);
                case "dreads" -> new HairLook(1.10F, 0.40F, 0.30F, 0, Flow.CROWN, 0.08F, Kind.DREADS, 0.40F);
                case "shoulder_length" -> new HairLook(1.15F, 0.70F, 0.28F, 0, Flow.MIDDLE, 0.15F, Kind.STRAIGHT, 0.30F);
                default -> new HairLook(0.90F, 0.40F, 0.20F, 0, Flow.CROWN, 0.12F, Kind.STRAIGHT, 0.40F);
            };
        }
    }

    /** Une coiffure prête à peindre. */
    static final class Coupe {
        final String id;
        final HairShape shape;
        final HairLook look;
        final long seed;
        final int base;
        final int skin;
        private final Colonne colonne = new Colonne();
        /** Les tons des cheveux, de l'ombre entre les mèches (0) au reflet (255) : calculés une fois. */
        final int[] tons = new int[256];

        Coupe(Appearance a) {
            this.id = Catalog.hair(a).id();
            this.shape = CharacterModelSpec.hairShape(id);
            this.look = HairLook.of(id);
            this.seed = a.seed(Trait.HAIR_STYLE) + 510;
            this.base = Catalog.swatch(a, Trait.HAIR_COLOR).argb();
            this.skin = BodyPainter.skinColor(a);
            int[] ramp = hairRamp(base);
            for (int i = 0; i < tons.length; i++) {
                float v = i / 255F * (ramp.length - 1);
                int k = Math.min(ramp.length - 2, (int) v);
                tons[i] = Colors.lerp(ramp[k], ramp[k + 1], v - k);
            }
        }

        /** La teinte pour une valeur de 0 (ombre) à 1 (reflet) ; 0,5 est la couleur choisie. */
        int ton(float value) {
            int i = (int) (value * 255 + 0.5F);
            return tons[i < 0 ? 0 : Math.min(255, i)];
        }
    }

    private static float pas(float a, float b, float x) {
        return FacePainter.pas(a, b, x);
    }

    /** Five tones of a hair colour, from the deep shadow between locks to the highlight. */
    private static int[] hairRamp(int base) {
        float lum = Colors.luminance(base);
        // Dark hair gets a cool, visible sheen; light hair keeps its warmth in the shadows.
        int highlight = lum < 0.25F ? Colors.lerp(base, Colors.rgb(150, 150, 160), 0.36F) : Colors.lighten(base, 0.30F);
        return new int[]{
                Colors.shade(base, 0.44F),
                Colors.shade(base, 0.72F),
                base,
                Colors.lerp(base, highlight, 0.45F),
                highlight};
    }

    // --------------------------------------------------------------- le corps 3D

    /** Une face d'une boîte de cheveux, dans l'atlas. */
    static void boite(Canvas atlas, Coupe c, BoxSpec box, Face face, Rect rect) {
        float k = box.density();
        // la texture peut être un peu plus petite que la boîte (voir BoxSpec)
        boolean plat = face == Face.TOP || face == Face.BOTTOM;
        boolean cote = face == Face.RIGHT || face == Face.LEFT;
        float kx = (cote ? box.d() / box.texD() : box.w() / box.texW()) / k;
        float ky = (plat ? box.d() / box.texD() : box.h() / box.texH()) / k;
        boolean coque = box.name().startsWith("hair_shell");
        // sous la calotte, le dessus de la coque ne se voit jamais : seul son tour est peint
        boolean cache = coque && face == Face.TOP;
        boolean bas = box.name().startsWith("hair_afro") || box.name().startsWith("hair_quiff");
        for (int py = 0; py < rect.h(); py++) {
            float fy = (py + 0.5F) * ky;
            for (int px = 0; px < rect.w(); px++) {
                float fx = (px + 0.5F) * kx;
                float lx;
                float ly;
                float lz;
                switch (face) {
                    case FRONT -> { lx = fx; ly = fy; lz = 0; }
                    case BACK -> { lx = box.w() - fx; ly = fy; lz = box.d(); }
                    case RIGHT -> { lx = 0; ly = fy; lz = box.d() - fx; }
                    case LEFT -> { lx = box.w(); ly = fy; lz = fx; }
                    case TOP -> { lx = fx; ly = 0; lz = box.d() - fy; }
                    default -> { lx = fx; ly = box.h(); lz = box.d() - fy; }
                }
                float hx = box.x() + lx;
                float hy = box.y() + ly;
                float hz = box.z() + lz;
                int color;
                if (cache && Math.abs(hx) < 3.5F && Math.abs(hz) < 3.5F) {
                    continue;
                }
                if (face == Face.TOP) {
                    float bord = Math.max(Math.abs(lx / box.w() * 2 - 1), Math.abs(lz / box.d() * 2 - 1));
                    color = dessus(c, hx, hz, bord, bas);
                } else if (face == Face.BOTTOM) {
                    color = c.ton(0.14F);
                } else if (coque) {
                    color = meche(c, face, hx, hy, hz, 0, 0);
                } else {
                    color = flanc(c, face, hx, hy, hz, ly, box.h(), bas);
                }
                if (Colors.alpha(color) != 0) {
                    atlas.set(rect.x() + px, rect.y() + py, color);
                }
            }
        }
    }

    // ---------------------------------------------------------------- les mèches

    /**
     * Un point de la coque sur un côté de la tête. 0 là où elle est découpée (sous les pointes des mèches), un peu
     * transparent au bord même d'une pointe. {@code retrait} raccourcit la coupe et {@code ombre} l'assombrit : c'est la
     * couche des racines, peinte sur la tête.
     */
    private static int meche(Coupe c, Face face, float hx, float hy, float hz, float retrait, float ombre) {
        HairLook look = c.look;
        boolean fringe = face == Face.FRONT;
        Colonne k = c.colonne;
        float position = fringe || face == Face.BACK ? hx : hz;
        if (k.face != face || k.position != position) {
            k.face = face;
            k.position = position;
            k.limite = longueur(c, face, hx, hz);
            k.meche = Integer.MIN_VALUE;
            k.across = Float.NaN;
        }
        // rien sous la plus longue des pointes possibles
        if (k.limite <= 0 || hy + 8 > k.limite + look.messy() * 0.8F + 1 - retrait) {
            return 0;
        }
        float across = position;
        float down = hy + 8.45F;
        if (fringe) {
            // The fringe: the locks slant towards one side, or part in the middle and open outwards.
            float below = Math.max(0, hy + 8.15F);
            across += look.flow() == HairLook.Flow.MIDDLE ? Math.signum(hx) * 0.55F * below : -look.sweep() * below;
        }
        if (across != k.across) {
            k.across = across;
            k.poser(c, fringe);
        }
        // Coverage: the bottom edge follows the tips of the locks.
        float tipDepth = k.limite + k.pointe - retrait - (hy + 8);
        if (tipDepth <= 0) {
            return 0;
        }
        float value = valeur(c, across, down, k.t, k.ton, k.meche, 0.35F + 0.65F * pas(0.2F, 1.6F, down));
        // Lighter on top, darker towards the tips.
        value += 0.07F - 0.14F * Colors.clamp01(down / 6);
        value -= 0.07F * (1 - pas(0, 0.35F, tipDepth));       // a fine dark line along the tips
        value += lustre(c, down, k.t, k.meche);
        value -= ombre;
        int color = c.ton(value);
        return tipDepth >= 0.13F ? color : Colors.fade(color, tipDepth / 0.13F);
    }

    /** Ce qui ne change pas le long d'une colonne de cheveux : sa mèche, la place dans la mèche, la longueur, la pointe. */
    private static final class Colonne {
        Face face;
        float position;
        float across;
        float limite;
        float pointe;
        float t;
        float ton;
        int meche;

        void poser(Coupe c, boolean fringe) {
            HairLook look = c.look;
            // Locks of uneven widths: the position across them is warped by a slow noise.
            float warp = across / look.lock() + 0.45F * (Noise.smooth(across / look.lock() * 0.8F, 0, 1, c.seed + 1) - 0.5F) * 2;
            meche = (int) Math.floor(warp);
            t = warp - meche;                                // 0..1 across the lock
            ton = Noise.signed(meche, 3, c.seed);
            float u = Math.abs(2 * t - 1);
            float variation = look.messy() * Noise.signed(meche, 7, c.seed) * (fringe && look.flow() == HairLook.Flow.MIDDLE ? 0.3F : 0.8F);
            float tip = look.kind() == HairLook.Kind.CURLY
                    ? 0.35F * (float) Math.sqrt(Math.max(0, 1 - u * u))
                    : (fringe ? look.fringeTip() : look.tip()) * (1 - u * (float) Math.sqrt(u));
            // de fines mèches folles au bout de chaque mèche
            float fil = look.kind() == HairLook.Kind.STRAIGHT ? 0.16F * (Noise.hash((int) Math.floor(across * 8), 5, c.seed) - 0.5F) : 0;
            pointe = variation + tip + fil;
        }
    }

    /** Clair-obscur d'une mèche : chaque mèche recouvre la suivante, et l'on voit ses cheveux. */
    private static float valeur(Coupe c, float across, float down, float t, float lockTone, int lockIndex, float contrast) {
        long seed = c.seed;
        switch (c.look.kind()) {
            case CURLY -> {
                return boucles(across, down, seed, c.id.equals("afro"));
            }
            case DREADS -> {
                float rope = 1 - (2 * t - 1) * (2 * t - 1);
                float twist = down * 2.2F + t * 1.4F;
                twist -= (float) Math.floor(twist);
                return 0.24F + 0.30F * rope + 0.09F * (pas(0, 0.3F, twist) * pas(1, 0.6F, twist) - 0.5F) * rope + 0.04F * lockTone;
            }
            default -> {
                float lit = 1 - pas(0.0F, 0.55F, t);
                float shadow = pas(0.60F, 1.0F, t);
                float brin = Noise.smooth(across * 7.5F + lockIndex * 3.1F, down * 0.55F, 1, seed + 21) - 0.5F;
                float brin2 = Noise.smooth(across * 3.4F, down * 0.30F, 1, seed + 22) - 0.5F;
                return 0.5F + contrast * (0.10F * lit - 0.19F * shadow + 0.05F * lockTone) + 0.15F * brin + 0.08F * brin2;
            }
        }
    }

    /** Sheen: a soft band just under the top of the head, with strokes along the lit locks. */
    private static float lustre(Coupe c, float down, float t, int lockIndex) {
        float band = 1 - Math.min(1, Math.abs(down - 1.1F) / 0.85F);
        band = band * band * (3 - 2 * band);
        if (c.look.kind() != HairLook.Kind.STRAIGHT) {
            return c.look.sheen() * 0.8F * band;
        }
        float brille = 0.35F + 0.65F * Noise.hash(lockIndex, 13, c.seed);
        float stroke = 1 - Math.min(1, Math.abs(t - 0.32F) / 0.34F);
        return c.look.sheen() * band * (0.45F + 1.55F * brille * stroke);
    }

    /**
     * Des boucles serrées : un relief de petites touffes éclairé d'en haut à gauche (la pente du bruit, pas le bruit), et
     * quelques masses plus sombres dessous. Ni rangées ni damier.
     */
    private static float boucles(float across, float along, long seed, boolean afro) {
        float s = afro ? 0.46F : 0.66F;
        float d = 0.10F;
        float haut = 0.65F * Noise.smooth(across - d, along - d, s, seed + 5) + 0.35F * Noise.smooth(across - d, along - d, s * 0.5F, seed + 6);
        float bas = 0.65F * Noise.smooth(across + d, along + d, s, seed + 5) + 0.35F * Noise.smooth(across + d, along + d, s * 0.5F, seed + 6);
        float masse = Noise.smooth(across, along, afro ? 2.6F : 1.9F, seed + 8) - 0.5F;
        return 0.44F + (afro ? 0.42F : 0.50F) * (bas - haut) + 0.24F * ((haut + bas) / 2 - 0.5F) + 0.14F * masse;
    }

    /** Le côté d'un volume (calotte, toupet) : les mèches y passent, plus sombres vers le bas. */
    private static int flanc(Coupe c, Face face, float hx, float hy, float hz, float ly, float h, boolean grand) {
        HairLook look = c.look;
        float across = face == Face.FRONT || face == Face.BACK ? hx : hz;
        if (face == Face.FRONT && look.flow() != HairLook.Flow.MIDDLE) {
            across -= look.sweep() * ly;
        }
        float warp = across / look.lock() + 0.45F * (Noise.smooth(across / look.lock() * 0.8F, 0, 1, c.seed + 1) - 0.5F) * 2;
        int lockIndex = (int) Math.floor(warp);
        float t = warp - lockIndex;
        float lockTone = Noise.signed(lockIndex, 3, c.seed);
        float value = valeur(c, across, hy + 12, t, lockTone, lockIndex, 0.75F);
        float v = ly / h;
        if (c.id.equals("afro")) {
            // une grosse masse ronde : éclairée d'en haut, sombre dessous
            value += 0.12F - 0.24F * pas(-10.6F, -4.4F, hy);
        } else {
            value += 0.09F - (grand ? 0.20F : 0.12F) * pas(0.35F, 1, v);
        }
        return c.ton(value);
    }

    /**
     * The top of the head: one calm mass, combed in the direction of the cut, a sheen where the light catches the curve of
     * the head, darker as it rolls over the edges; the parting for the cuts that have one.
     */
    private static int dessus(Coupe c, float hx, float hz, float bord, boolean volume) {
        HairLook look = c.look;
        long seed = c.seed;
        float across;
        float along;
        switch (look.flow()) {
            case BACK -> {
                across = hx;
                along = hz + 4.5F;
            }
            case PART, MIDDLE -> {
                float part = look.flow() == HairLook.Flow.PART ? 1.6F : 0;
                across = hz + (hx > part ? 20 : 0);
                along = Math.abs(hx - part);
            }
            default -> {
                // Radiating from the crown, at the back of the head, with a little twist.
                float cz = hz - 1.8F;
                float r = (float) Math.sqrt(hx * hx + cz * cz);
                across = ((float) Math.atan2(cz, hx) + 0.7F / (r + 0.8F)) * 2.2F;
                along = r;
            }
        }
        float value;
        if (look.kind() == HairLook.Kind.CURLY) {
            value = 0.05F + boucles(hx, hz, seed, c.id.equals("afro"));
        } else {
            float warp = across / look.lock() + 0.45F * (Noise.smooth(across / look.lock() * 0.8F, 0, 1, seed + 1) - 0.5F) * 2;
            int lockIndex = (int) Math.floor(warp);
            float t = warp - lockIndex;
            float strokes = 0.06F * (1 - pas(0, 0.55F, t)) - 0.10F * pas(0.62F, 1, t) + 0.03F * Noise.signed(lockIndex, 3, seed);
            float brin = 0.13F * (Noise.smooth(across * 7.5F + lockIndex * 3.1F, along * 0.5F, 1, seed + 21) - 0.5F);
            float calme = look.flow() == HairLook.Flow.CROWN ? pas(0.3F, 2.2F, along) : 1;   // calm around the crown
            value = 0.54F + (strokes + brin) * calme;
        }
        // Sheen across the front half of the top.
        float sheen = 1 - Math.min(1, Math.abs(hz + 1.2F) / 2.4F);
        value += look.sheen() * 1.2F * sheen * sheen;
        value -= 0.07F * pas(0.72F, 1.0F, bord);              // rolling over the edges
        if (look.flow() == HairLook.Flow.PART || look.flow() == HairLook.Flow.MIDDLE) {
            value -= 0.24F * (1 - pas(0.04F, 0.20F, along));   // the parting: a thin line where the scalp shows
        }
        if (volume) {
            value += 0.05F;
        }
        return c.ton(value);
    }

    /**
     * How far down the hair goes at a point of a side of the head, in model units from the top of the head (the painted
     * locks add their tips below this).
     */
    private static float longueur(Coupe c, Face face, float hx, float hz) {
        HairShape shape = c.shape;
        if (face == Face.FRONT) {
            float ax = Math.abs(hx);
            float length = shape.front();
            // Framing the face: the fringe joins the temples at its ends.
            if (ax > 3.4F) {
                length = Math.max(length, shape.temple() * pas(3.4F, 4.4F, ax));
            }
            if (c.look.flow() == HairLook.Flow.MIDDLE) {
                length *= 0.55F + 0.45F * pas(0, 2.8F, ax);
            }
            return length;
        }
        if (face == Face.BACK) {
            // The nape: a little rounded.
            float ax = Math.abs(hx) / 4.4F;
            return shape.back() - 0.5F * ax * ax;
        }
        // Sides: shorter by the face (temple), longer behind the ear.
        float front = Colors.clamp01((-hz + 4.4F) / 8.8F);   // 1 at the face, 0 at the back
        return shape.side() + (shape.temple() - shape.side()) * pas(0.55F, 0.85F, front);
    }

    // ------------------------------------------------------------- la tête elle-même

    /** Un cheveu peint sur la tête : les racines sous la coque, une tempe rasée, un crâne tondu. 0 : la peau. */
    private static int racine(Coupe c, Face face, float hx, float hy, float hz, int px, int py) {
        if (c.id.equals("bald") || face == Face.BOTTOM) {
            return 0;
        }
        if (c.id.equals("buzz")) {
            return tondu(c, face, hx, hy, hz, px, py);
        }
        if (face == Face.TOP) {
            return c.ton(0.30F);
        }
        float y = hy + 8;
        int rase = 0;
        if (c.id.equals("undercut") || c.id.equals("fade")) {
            // les côtés rasés : une ombre de cheveux qui s'efface vers le bas
            float fin = c.id.equals("fade") ? 3.9F : 4.6F;
            float haut = c.id.equals("fade") ? 0.86F : 0.62F;
            float tempe = face == Face.FRONT ? pas(3.2F, 3.9F, Math.abs(hx)) * pas(2.6F, 1.8F, y) : 1;
            float k = haut * tempe * pas(fin, 0.6F, y) * contour(face, hz, y);
            rase = piquer(c, k, px, py);
        }
        if (Colors.alpha(rase) == 0 && c.shape != null && c.shape.back() < 7) {
            float bas = face == Face.BACK ? c.shape.back() : c.shape.side();
            float k = face == Face.BACK ? 1 - 0.30F * pas(2.4F, 4, Math.abs(hx)) : face == Face.FRONT ? 0 : 0.70F * pas(1.2F, 3.2F, hz);
            rase = piquer(c, 0.52F * k * pas(bas + 2.9F, bas + 0.1F, y), px, py);
        }
        int m = c.shape == null ? 0 : meche(c, face, hx, hy, hz, 0.30F, 0.15F);
        return Colors.alpha(m) == 0 ? rase : Colors.alpha(rase) == 0 ? m : Colors.over(rase, m);
    }

    /** Contour des tempes d'une coupe rase : la ligne des cheveux passe au-dessus de l'oreille. */
    private static float contour(Face face, float hz, float y) {
        if (face == Face.FRONT || face == Face.BACK) {
            return 1;
        }
        float avant = pas(-3.9F, -3.3F, hz);                                 // un peu en retrait du visage
        float oreille = (float) Math.sqrt((hz - 0.3F) * (hz - 0.3F) / 1.0F + (y - 4.9F) * (y - 4.9F) / 1.5F);
        return Math.max(avant, pas(1.6F, 0.8F, y)) * pas(0.85F, 1.15F, oreille);
    }

    /** Des cheveux ras : une teinte entre la peau et les cheveux, piquée de points. */
    private static int piquer(Coupe c, float k, int px, int py) {
        if (k <= 0.01F) {
            return 0;
        }
        float n = Noise.hash(px, py, c.seed + 30);
        return Colors.fade(Colors.shade(Colors.lerp(c.skin, c.base, 0.80F), 0.92F + 0.16F * n), k * (0.80F + 0.20F * n));
    }

    private static int tondu(Coupe c, Face face, float hx, float hy, float hz, int px, int py) {
        float y = hy + 8;
        float k;
        switch (face) {
            case TOP -> k = 1;
            case FRONT -> {
                // la ligne des cheveux : haute au milieu, un peu dégagée aux tempes, puis les pattes
                float ax = Math.abs(hx);
                float ligne = 0.82F + 0.05F * (float) Math.cos(hx * 1.5F) - 0.08F * pas(1.8F, 2.9F, ax) + 2.0F * pas(3.15F, 3.95F, ax);
                k = pas(ligne + 0.14F, ligne - 0.14F, y);
            }
            case BACK -> k = pas(3.3F, 2.7F, y);
            default -> {
                float ligne = 2.6F + 0.4F * pas(-1.5F, -3.0F, hz) + 0.2F * pas(1, 3, hz);
                k = pas(ligne + 0.3F, ligne - 0.3F, y);
            }
        }
        float lum = 1.02F - 0.10F * y / 4 + (face == Face.TOP ? 0.05F : 0);
        int p = piquer(c, 0.97F * k, px, py);
        return Colors.alpha(p) == 0 ? 0 : Colors.shade(p, lum);
    }

    /** Peint les cheveux de la tête sur une toile au format Minecraft, et sa couche « chapeau » sur la peau (4 points par carreau). */
    static void paint(Canvas canvas, Appearance a) {
        Coupe c = new Coupe(a);
        if (c.id.equals("bald")) {
            return;
        }
        int k = canvas.scale();
        for (Face face : Face.VALUES) {
            Rect rect = SkinLayout.rect(Part.HEAD, face, a.bodyType(), k);
            if (canvas.touches(rect)) {
                couche(canvas, c, face, rect, k, false);
            }
            Rect chapeau = SkinLayout.rect(Part.HAT, face, a.bodyType(), k);
            if (c.shape != null && canvas.touches(chapeau)) {
                couche(canvas, c, face, chapeau, k, true);
            }
        }
    }

    private static void couche(Canvas canvas, Coupe c, Face face, Rect rect, int k, boolean chapeau) {
        for (int py = 0; py < rect.h(); py++) {
            float fy = (py + 0.5F) / k;
            for (int px = 0; px < rect.w(); px++) {
                if (!canvas.inClip(rect.x() + px, rect.y() + py)) {
                    continue;
                }
                float fx = (px + 0.5F) / k;
                float hx;
                float hy = -8 + fy;
                float hz;
                switch (face) {
                    case FRONT -> { hx = -4 + fx; hz = -4; }
                    case BACK -> { hx = 4 - fx; hz = 4; }
                    case RIGHT -> { hx = -4; hz = 4 - fx; }
                    case LEFT -> { hx = 4; hz = -4 + fx; }
                    default -> { hx = -4 + fx; hy = -8; hz = 4 - fy; }
                }
                int color;
                if (!chapeau) {
                    color = racine(c, face, hx, hy, hz, px, py);
                } else if (face == Face.TOP) {
                    color = dessus(c, hx, hz, Math.max(Math.abs(hx), Math.abs(hz)) / 4, false);
                } else {
                    color = face == Face.BOTTOM ? 0 : meche(c, face, hx, hy, hz, 0, 0);
                }
                if (Colors.alpha(color) != 0) {
                    canvas.blend(rect.x() + px, rect.y() + py, color);
                }
            }
        }
    }
}
