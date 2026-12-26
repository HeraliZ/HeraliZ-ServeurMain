package com.caracrea.paint;

import com.caracrea.character.Appearance;
import com.caracrea.character.BodyType;
import com.caracrea.character.Catalog;
import com.caracrea.character.FaceState;
import com.caracrea.character.Trait;
import com.caracrea.paint.SkinLayout.Face;
import com.caracrea.paint.SkinLayout.Part;

/**
 * Le visage. On modèle d'abord la tête comme un relief (front, arcades, orbites, nez, pommettes, plis, menton, mâchoire)
 * d'où sortent la lumière et les creux, puis on pose les teintes (zones rouges, ombre de la barbe), les sourcils, les
 * yeux et la bouche. Chaque choix du joueur sculpte sa propre zone : un nez pointu est busqué, des sourcils froncés
 * creusent la ride du lion, une bouche sévère marque les plis.
 *
 * <p>Repère : unités de 1/4 de carreau (la face de la tête fait 32 de large), quelle que soit la finesse. Les yeux sont
 * vers y = 18, comme sur un skin de Minecraft.
 */
public final class FacePainter {
    private FacePainter() {
    }

    /** Géométrie des yeux, partagée avec les sourcils et les marques ({@code centerX} : l'œil côté gauche de l'image). */
    record Eyes(float centerX, float centerY, float halfWidth, float halfHeight, float irisRadius) {
    }

    /** Position de la bouche, lue aussi par les barbes. */
    public record Mouth(float centerX, float lineY, float halfWidth, float opening, float upperThickness, float lowerThickness,
                        float roundness, int teeth, float smile, float lift) {
        /** Bottom edge of the upper lip at the middle: above the resting line when the mouth opens round. */
        public float upperEdge() {
            return lineY - lift * opening;
        }

        public float top() {
            return upperEdge() - upperThickness - 1.5F;
        }

        public float bottom() {
            return lineY + opening * (1 - lift) + lowerThickness + 1.0F;
        }
    }

    // Par forme d'yeux : ronds, amande, étroits, paupières lourdes, relevés, tombants.
    private static final float[] PAUPIERE_HAUT = {1.00F, 0.96F, 0.68F, 0.80F, 0.98F, 0.98F};
    private static final float[] PAUPIERE_BAS = {0.80F, 0.70F, 0.54F, 0.68F, 0.78F, 0.80F};
    private static final float[] PENTE = {0, 0, 0, 0, -0.75F, 0.70F};
    private static final float[] POCHES = {0.12F, 0.08F, 0.14F, 0.42F, 0.06F, 0.34F};
    private static final float[] POMMETTES = {0.75F, 1.05F, 1.15F, 0.85F, 1.20F, 0.70F};
    // Par sourcils : naturels, épais, fins, arqués, droits, froncés.
    private static final float[] SOURCIL_EPAISSEUR = {1.80F, 2.40F, 1.00F, 1.50F, 1.80F, 1.80F};
    private static final float[] SOURCIL_ARC = {0.80F, 0.60F, 1.00F, 1.90F, 0.00F, 0.00F};
    private static final float[] SOURCIL_PENTE = {0, 0, 0, 0, 0, 1.10F};
    private static final float[] ARCADE = {0.42F, 0.60F, 0.28F, 0.34F, 0.50F, 0.70F};
    /** Une ride ne vient que d'un choix du joueur : sourcils froncés (lion, front), bouche sévère. */
    private static final float[] RIDE_LION = {0, 0, 0, 0, 0, 0.26F};
    // Par nez : petit, moyen, large, pointu.
    private static final float[] NEZ_LARGEUR = {3.1F, 4.0F, 5.4F, 3.5F};
    private static final float[] NEZ_BOUT = {22.9F, 23.4F, 23.7F, 24.0F};
    private static final float[] NEZ_ARETE = {0.80F, 1.05F, 0.90F, 1.40F};
    private static final float[] NEZ_FINESSE = {1.00F, 1.10F, 1.55F, 0.85F};
    // Par bouche : neutre, charnue, fine, souriante, sévère.
    private static final float[] PLIS = {0, 0, 0, 0.16F, 0.18F};
    private static final float[] LEVRE_HAUT = {1.00F, 1.50F, 0.62F, 0.90F, 1.00F};
    private static final float[] LEVRE_BAS = {1.50F, 2.15F, 0.92F, 1.50F, 1.40F};
    private static final float[] COINS = {0.02F, 0.02F, 0.02F, -1.00F, 0.70F};

    static Eyes eyes(Appearance a) {
        float size = a.get(Trait.EYE_SIZE);
        float offset = 5.5F + 0.75F * a.get(Trait.EYE_SPACING);
        float centerY = 18.0F + (a.get(Trait.EYE_HEIGHT) - 2) * 0.75F;
        return new Eyes(16 - offset, centerY, 3.0F + 0.5F * size, 1.6F + 0.29F * size, 1.5F + 0.3F * a.get(Trait.IRIS_SIZE));
    }

    public static Mouth mouth(Appearance a, FaceState state) {
        int style = a.get(Trait.MOUTH_STYLE);
        float halfWidth = (7.2F + a.get(Trait.MOUTH_WIDTH)) / 2F;
        float lips = state.lipScale();
        return new Mouth(16, 26.2F, halfWidth * state.mouthWidth(), state.mouthOpening(), LEVRE_HAUT[style] * lips, LEVRE_BAS[style] * lips,
                state.mouthRoundness(), state.mouthTeeth(), state.mouthSmile(), state.lipLift());
    }

    // ------------------------------------------------------------------ teintes

    /** La peau du personnage et ce qu'on en déduit : ombre chaude, reflet, rougeurs. */
    static final class Peau {
        final float r;
        final float g;
        final float b;
        /** 0 (ébène) à 1 (porcelaine). */
        final float clair;

        Peau(int rgb) {
            r = (rgb >> 16) & 255;
            g = (rgb >> 8) & 255;
            b = rgb & 255;
            clair = Math.max(0, Math.min(1, (Colors.luminance(rgb) - 0.17F) / 0.72F));
        }

        /** Peau éclairée : une ombre se réchauffe (le sang sous la peau), un reflet s'éclaircit vers la couleur du soleil. */
        void poser(Surface s, int i, float lumiere, float rouge, float grain) {
            float kr = lumiere * grain;
            float kg = kr;
            float kb = kr;
            if (lumiere < 1) {
                float d = 1 - lumiere;
                kr += d * (0.17F + 0.19F * clair);
                kg += d * (0.13F * clair - 0.05F);
                kb += d * (0.04F * clair - 0.09F);
            }
            float c = 0.45F + 0.55F * clair;
            kr *= 1 + 0.018F * rouge * c;
            kg *= 1 - 0.075F * rouge * c;
            kb *= 1 - 0.060F * rouge * c;
            float pr = r * kr;
            float pg = g * kg;
            float pb = b * kb;
            if (lumiere > 1) {
                float t = Math.min(0.5F, (lumiere - 1) * (0.62F + 1.15F * (1 - clair)));
                pr += (255 - pr) * t * 0.55F;
                pg += (238 - pg) * t * 0.50F;
                pb += (216 - pb) * t * 0.46F;
            }
            s.poser(i, pr, pg, pb);
        }
    }

    private static float cloche(float x, float y, float cx, float cy, float sx, float sy) {
        float dx = (x - cx) / sx;
        float dy = (y - cy) / sy;
        float d = dx * dx + dy * dy;
        return d > 8 ? 0 : Relief.cloche(0.5F * d);
    }

    /** Transition douce de 0 (à {@code a}) à 1 (à {@code b}) ; marche aussi à l'envers. */
    static float pas(float a, float b, float x) {
        float t = (x - a) / (b - a);
        t = t <= 0 ? 0 : t >= 1 ? 1 : t;
        return t * t * (3 - 2 * t);
    }

    // ------------------------------------------------------------ le fond du visage

    /** Tout ce qui ne bouge pas sur le devant de la tête : peau, relief, nez, sourcils, marques. */
    static Surface fond(Appearance a, int f) {
        Surface s = new Surface(32 * f, 32 * f, f);
        Peau peau = new Peau(BodyPainter.skinColor(a));
        Eyes e = eyes(a);
        int oeil = a.get(Trait.EYE_SHAPE);
        int sourcil = a.get(Trait.BROW_STYLE);
        int nez = a.get(Trait.NOSE_STYLE);
        int bouche = a.get(Trait.MOUTH_STYLE);
        float large = a.get(Trait.MOUTH_WIDTH) - 2;           // mâchoire plus ou moins large
        Mouth m = mouth(a, FaceState.NEUTRAL);
        float dx = 16 - e.centerX();
        float yb = sourcilY(e);

        Relief z = new Relief(s.w, s.h, f);
        // le crâne : la face d'un visage tourne vers les tempes et la mâchoire
        float machoire = 13.2F + 0.75F * large;
        z.ajouter((x, y) -> {
            float ax = Math.abs(x - 16);
            float bord = ax / 17.5F;
            float haut = Math.max(0, (6 - y) / 14F);
            float t = Math.max(0, (y - 22) / 10F);
            float bas = Math.max(0, ax - (machoire - 4.6F * t * t)) / 5F;
            return -5.4F * bord * bord * bord * bord - 3.0F * haut * haut - 0.9F * Math.min(1, bas) * t;
        });
        z.paire(5.5F, 8.5F, 4.5F, 3.2F, 0.50F);                                        // bosses du front
        z.paire(dx - 0.4F, yb + 0.9F, 4.4F, 1.15F, ARCADE[sourcil]);                   // arcades sourcilières
        z.bosse(16, yb + 1.0F, 1.7F, 1.6F, 0.35F * ARCADE[sourcil]);
        z.paire(dx, e.centerY() - 0.3F, 3.9F, 2.2F, -1.20F);                           // orbites
        z.paire(dx - 3.6F, e.centerY() - 1.2F, 1.5F, 1.9F, -0.55F);                    // creux contre le nez
        z.paire(dx, e.centerY(), e.halfWidth() * 0.62F, e.halfHeight() * 0.85F, 1.05F); // globe de l'œil
        z.paire(dx + 0.3F, e.centerY() + e.halfHeight() + 1.0F, 2.7F, 0.75F, 0.42F * POCHES[oeil]);
        z.paire(9.4F, 21.4F, 3.6F, 2.2F, 0.80F * POMMETTES[oeil]);                     // pommettes
        z.paire(10.4F, 26.2F, 3.1F, 3.0F, -0.26F * POMMETTES[oeil]);                    // sous la pommette
        z.bosse(16, 25.6F, 4.6F, 3.0F, 1.05F);                                         // autour de la bouche
        z.bosse(16, 30.1F, 3.4F + 0.35F * large, 1.75F, 1.15F);                        // menton
        z.bosse(16, m.lineY() + m.lowerThickness() + 0.95F, 3.3F, 0.70F, -0.36F);      // creux sous la lèvre
        // le nez : arête, bout, ailes ; rien sous la base, qui tombe net
        float bout = NEZ_BOUT[nez];
        float demi = NEZ_LARGEUR[nez] / 2;
        float racine = e.centerY() - 1.2F;
        float arete = NEZ_ARETE[nez];
        float finesse = NEZ_FINESSE[nez];
        z.ajouter((x, y) -> {
            if (y < racine - 3 || y > bout + 1.2F) {
                return 0;
            }
            float t = (y - racine) / (bout - racine);
            float haut = t < 0 ? Math.max(0, 1 + t * 1.9F) * 0.28F : 0.28F + 0.72F * t * t * (1.6F - 0.6F * t);
            float busque = nez == 3 ? 0.30F * cloche(t, 0, 0.42F, 0, 0.17F, 1) : nez == 1 ? 0.10F * cloche(t, 0, 0.40F, 0, 0.15F, 1) : 0;
            float coupe = y > bout - 0.4F ? 1 - (y - bout + 0.4F) / 1.6F : 1;
            float larg = finesse * (0.86F + 0.42F * Math.max(0, t));
            float d = (x - 16) / larg;
            return arete * (haut + busque) * coupe * Relief.cloche(0.5F * d * d);
        });
        z.bosse(16, bout - 1.0F, 0.80F + 0.20F * demi, 0.95F, 1.05F);
        z.paire(demi - 0.45F, bout - 0.55F, 0.62F, 0.78F, 0.80F);
        z.pli(16 - demi - 0.25F, bout - 1.5F, 16 - demi - 0.75F, bout - 0.5F, 16 - demi + 0.25F, bout + 0.35F, 0.34F, -0.42F);
        z.pli(16 + demi + 0.25F, bout - 1.5F, 16 + demi + 0.75F, bout - 0.5F, 16 + demi - 0.25F, bout + 0.35F, 0.34F, -0.42F);
        // sillon sous le nez, plis de part et d'autre de la bouche
        z.pli(16, bout + 0.9F, 16, bout + 1.4F, 16, m.lineY() - m.upperThickness() - 0.1F, 0.45F, -0.30F);
        float pli = PLIS[bouche];
        float coin = m.halfWidth() + 1.3F;
        z.pli(16 - demi - 0.5F, bout - 0.9F, 16 - coin - 0.9F, bout + 0.9F, 16 - coin - 0.5F, m.lineY() + 1.5F, 0.55F, -pli);
        z.pli(16 + demi + 0.5F, bout - 0.9F, 16 + coin + 0.9F, bout + 0.9F, 16 + coin + 0.5F, m.lineY() + 1.5F, 0.55F, -pli);
        // rides : du lion entre les sourcils, du front
        float lion = RIDE_LION[sourcil];
        if (lion > 0) {
            z.pli(14.7F, yb - 0.9F, 14.5F, yb + 0.7F, 14.9F, yb + 2.1F, 0.34F, -lion);
            z.pli(17.3F, yb - 0.9F, 17.5F, yb + 0.7F, 17.1F, yb + 2.1F, 0.34F, -lion);
        }
        float front = sourcil == 5 ? 0.07F : 0;
        z.pli(9.5F, yb - 3.4F, 16, yb - 4.2F, 22.5F, yb - 3.4F, 0.36F, -front);
        z.pli(10.8F, yb - 5.2F, 16, yb - 5.9F, 21.4F, yb - 5.2F, 0.36F, -front * 0.7F);

        float contraste = 0.25F + 0.14F * (1 - peau.clair);
        float[] lum = z.lumiere(contraste, 0.10F + 0.03F * (1 - peau.clair));
        long seed = a.seed(Trait.SKIN_TONE, Trait.NOSE_STYLE);
        boolean barbe = a.get(Trait.FACIAL_HAIR) != 0;
        float rase = barbe ? 0 : 0.35F + 0.65F * (1 - Colors.luminance(Catalog.swatch(a, Trait.HAIR_COLOR).argb()));
        float ax2 = dx;
        for (int py = 0, i = 0; py < s.h; py++) {
            float y = (py + 0.5F) / f;
            for (int px = 0; px < s.w; px++, i++) {
                float x = (px + 0.5F) / f;
                float ax = Math.abs(x - 16);
                // sous la mâchoire, le visage tourne vers le cou : une ombre qui ne remonte pas
                float mt = Math.max(0, (y - 21.5F) / 10.5F);
                float ml = ax - (machoire - 4.2F * mt * mt * mt);
                if (ml > -1.6F && mt > 0) {
                    lum[i] *= 1 - (0.17F - 0.06F * peau.clair) * pas(-1.8F, 4.0F, ml) * pas(0, 0.65F, mt);
                }
                float rouge = 0.34F * cloche(ax, y, 9.0F, 22.4F, 3.8F, 2.5F) + (0.45F - 0.25F * peau.clair) * cloche(ax, y, 0, bout - 0.9F, 2.0F, 1.5F)
                        + 0.35F * cloche(ax, y, 0, 30.2F, 3.2F, 1.5F) - 0.35F * cloche(ax, y, 0, 8, 9, 4);
                rouge += 0.35F * (Noise.fbm(x, y, 5.5F, seed) - 0.5F) * 2;
                float grain = 1 + 0.020F * (Noise.smooth(x, y, 3.2F, seed + 3) - 0.5F) * 2 + 0.010F * Noise.signed(px, py, seed + 5);
                peau.poser(s, i, lum[i], rouge, grain);
                // cernes et ombre de la barbe rasée
                float cerne = 0.10F * cloche(ax, y, ax2 - 0.6F, e.centerY() + e.halfHeight() + 0.7F, 2.7F, 1.0F) * (0.6F + POCHES[oeil]);
                if (cerne > 0.004F) {
                    s.multiplier(i, 1 - cerne, 1 - cerne * 1.25F, 1 - cerne * 0.85F);
                }
                if (rase > 0 && y > 21) {
                    float o = rase * 0.034F * machoireMasque(ax, y);
                    s.multiplier(i, 1 - o * 1.25F, 1 - o, 1 - o * 0.55F);
                }
            }
        }
        // narines et ombre du nez sur la lèvre
        narines(s, peau, demi, bout);
        MarksPainter.sous(s, a, e);
        sourcils(s, a, e, peau);
        MarksPainter.sur(s, a, e);
        BeardPainter.fixe(s, a);
        return s;
    }

    /** Où la barbe pousse, sans la bouche : 0 à 1. */
    static float machoireMasque(float ax, float y) {
        float ligne = 25.0F - 3.2F * pas(8.0F, 15.0F, ax);
        float joue = pas(ligne - 1.1F, ligne + 1.3F, y);
        float moustache = pas(23.6F, 24.4F, y) * pas(7.6F, 6.2F, ax);
        return Math.max(joue, moustache);
    }

    private static void narines(Surface s, Peau peau, float demi, float bout) {
        int f = s.f;
        int y0 = (int) ((bout - 1.2F) * f);
        int y1 = Math.min(s.h, (int) ((bout + 2.2F) * f) + 1);
        int x0 = (int) ((16 - demi - 1.5F) * f);
        int x1 = (int) ((16 + demi + 1.5F) * f) + 1;
        for (int py = y0; py < y1; py++) {
            float y = (py + 0.5F) / f;
            for (int px = x0; px < x1; px++) {
                float ax = Math.abs((px + 0.5F) / f - 16);
                int i = py * s.w + px;
                // ombre portée, plus large que les narines, qui s'efface vers la lèvre
                float o = 0.17F * pas(bout + 0.2F, bout + 0.8F, y) * pas(bout + 2.0F, bout + 0.8F, y) * pas(demi + 0.4F, demi - 1.1F, ax);
                s.multiplier(i, 1 - o * 0.80F, 1 - o, 1 - o * 1.05F);
                // la base du nez est rosée, les narines deux petites ombres écartées
                float base = (0.30F - 0.12F * peau.clair) * pas(bout - 0.5F, bout + 0.1F, y) * pas(bout + 1.0F, bout + 0.3F, y) * pas(demi + 0.1F, demi - 0.5F, ax);
                s.fondre(i, peau.r * 0.80F, peau.g * 0.62F, peau.b * 0.58F, base);
                float nx = (ax - 0.62F * demi) / (0.21F * demi + 0.10F);
                float ny = (y - (bout + 0.12F) + 0.16F * nx) / 0.34F;
                float d = nx * nx + ny * ny;
                float n = (0.44F + 0.10F * peau.clair) * pas(1.8F, 0.1F, d);
                s.fondre(i, peau.r * 0.30F, peau.g * 0.19F, peau.b * 0.17F, n);
            }
        }
    }

    // ------------------------------------------------------------------- sourcils

    /** Hauteur du milieu des sourcils. */
    private static float sourcilY(Eyes e) {
        return e.centerY() - e.halfHeight() - 2.6F;
    }

    private static void sourcils(Surface s, Appearance a, Eyes e, Peau peau) {
        int style = a.get(Trait.BROW_STYLE);
        int cheveux = Catalog.swatch(a, Trait.HAIR_COLOR).argb();
        int skin = BodyPainter.skinColor(a);
        // plus foncés que les cheveux, et toujours plus foncés que la peau
        int ton = Colors.lerp(Colors.shade(cheveux, 0.74F), Colors.rgb(46, 32, 24), 0.30F);
        for (int i = 0; i < 7 && Colors.luminance(ton) > Colors.luminance(skin) * 0.62F; i++) {
            ton = Colors.shade(ton, 0.84F);
        }
        float tr = Colors.red(ton);
        float tg = Colors.green(ton);
        float tb = Colors.blue(ton);
        float epais = SOURCIL_EPAISSEUR[style];
        float arc = SOURCIL_ARC[style];
        float pente = SOURCIL_PENTE[style];
        float hw = e.halfWidth() + 1.2F;
        float by = sourcilY(e);
        long seed = a.seed(Trait.BROW_STYLE);
        int f = s.f;
        for (int cote = 0; cote < 2; cote++) {
            float m = cote == 0 ? 1 : -1;
            float xc = 16 - m * (16 - e.centerX());
            int x0 = Math.max(0, (int) ((xc - hw - 0.6F) * f));
            int x1 = Math.min(s.w, (int) ((xc + hw + 0.6F) * f) + 1);
            int y0 = Math.max(0, (int) ((by - arc - epais - 1) * f));
            int y1 = Math.min(s.h, (int) ((by + epais + pente + 1) * f) + 1);
            for (int px = x0; px < x1; px++) {
                float x = (px + 0.5F) / f;
                float v = 0.5F - m * (x - xc) / (2 * hw);        // 0 près du nez, 1 au bout
                if (v < -0.05F || v > 1.05F) {
                    continue;
                }
                float t = (v - 0.60F) / 0.62F;
                float milieu = by - arc * Math.max(-0.35F, 1 - t * t) - pente * (v - 0.45F);
                float larg = epais * (0.78F + 0.34F * pas(0, 0.34F, v)) * (1 - 0.72F * pas(0.52F, 1.04F, v));
                float dens = (0.42F + 0.58F * pas(-0.04F, 0.24F, v)) * pas(1.05F, 0.92F, v) * pas(-0.06F, 0.05F, v);
                // sens des poils : vers le haut près du nez, puis couchés vers la tempe
                float angle = 1.15F - 1.45F * pas(0, 0.62F, v);
                float ca = (float) Math.cos(angle);
                float sa = (float) Math.sin(angle);
                for (int py = y0; py < y1; py++) {
                    float y = (py + 0.5F) / f;
                    float d = Math.abs(y - milieu) - larg / 2;
                    if (d > 0.42F) {
                        continue;
                    }
                    float bord = pas(0.42F, -0.38F, d);
                    float travers = v * 2 * hw * sa + y * ca;
                    float poil = Noise.smooth(travers * 2.3F, v * 5.5F, 1, seed + cote);
                    float k = dens * bord * (0.62F + 0.50F * poil);
                    float ton2 = 0.86F + 0.34F * poil;
                    s.fondre(py * s.w + px, tr * ton2, tg * ton2, tb * ton2, Math.min(0.94F, k));
                }
            }
        }
    }

    // ----------------------------------------------------------------------- yeux

    /** Lignes de la face que les yeux peuvent changer en clignant : {première, dernière + 1}, en unités. */
    static int[] lignesYeux(Appearance a) {
        Eyes e = eyes(a);
        return new int[]{Math.max(0, (int) Math.floor(e.centerY() - e.halfHeight() - 2.4F)),
                Math.min(32, (int) Math.ceil(e.centerY() + e.halfHeight() + 1.6F))};
    }

    /** Une goutte de couleur : les couches d'un échantillon, l'une sur l'autre. */
    private static final class Goutte {
        float r;
        float g;
        float b;
        float a;

        void vider() {
            r = 0;
            g = 0;
            b = 0;
            a = 0;
        }

        void plein(float cr, float cg, float cb) {
            r = cr;
            g = cg;
            b = cb;
            a = 1;
        }

        void sur(float cr, float cg, float cb, float t) {
            if (t <= 0) {
                return;
            }
            float k = t > 1 ? 1 : t;
            float reste = a * (1 - k);
            float n = k + reste;
            r = (cr * k + r * reste) / n;
            g = (cg * k + g * reste) / n;
            b = (cb * k + b * reste) / n;
            a = n;
        }
    }

    /** Les deux yeux dans l'état demandé, par-dessus le fond. */
    static void yeux(Surface s, Appearance a, FaceState state) {
        Eyes e = eyes(a);
        int forme = a.get(Trait.EYE_SHAPE);
        Peau peau = new Peau(BodyPainter.skinColor(a));
        float ouvert = state.eyeOpenness();
        boolean ferme = ouvert < 0.15F;
        float cy = e.centerY();
        float hw = e.halfWidth();
        float hh = e.halfHeight();
        float haut = hh * PAUPIERE_HAUT[forme];
        float bas = hh * PAUPIERE_BAS[forme];
        float pente = PENTE[forme];
        boolean lourd = forme == 3;
        int iris = Catalog.swatch(a, Trait.EYE_COLOR).argb();
        float ir = Colors.red(iris);
        float ig = Colors.green(iris);
        float ib = Colors.blue(iris);
        boolean clairs = Colors.luminance(iris) > 0.30F;
        // l'iris touche presque les deux paupières, comme sur un visage détendu
        float rayon = Math.max(e.irisRadius(), (haut + bas) * 0.47F);
        float iy = cy + bas - rayon * 0.93F;
        float pupille = rayon * 0.40F;
        // trait de la paupière : un brun tiré de la peau (pas de trait noir, qui ferait maquillé)
        float cr = 20 + peau.r * 0.17F;
        float cg = 12 + peau.g * 0.11F;
        float cb = 9 + peau.b * 0.09F;
        int f = s.f;
        Goutte q = new Goutte();
        int[] lignes = lignesYeux(a);
        int y0 = lignes[0] * f;
        int y1 = lignes[1] * f;
        float[] acc = new float[(y1 - y0) * 4];
        for (int cote = 0; cote < 2; cote++) {
            float m = cote == 0 ? 1 : -1;
            float xc = 16 - m * (16 - e.centerX());
            float ix = xc + m * 0.10F;
            int x0 = Math.max(0, (int) ((xc - hw - 1.4F) * f));
            int x1 = Math.min(s.w, (int) ((xc + hw + 1.4F) * f) + 1);
            for (int px = x0; px < x1; px++) {
                java.util.Arrays.fill(acc, 0);
                for (int sx = 0; sx < 2; sx++) {
                    float x = (px + 0.25F + 0.5F * sx) / f;
                    float u = m * (x - xc) / hw;               // -1 au coin extérieur, 1 près du nez
                    float au = Math.abs(u);
                    float base = cy - pente * u * 0.8F;
                    float uh = u - 0.16F * (1 - u * u);
                    float ub = u + 0.20F * (1 - u * u);
                    float ph = (float) Math.pow(Math.max(0, 1 - Math.pow(Math.abs(uh), 2.3)), forme == 1 || forme == 4 ? 0.78 : 0.64);
                    float pb = (float) Math.pow(Math.max(0, 1 - ub * ub), 0.80);
                    float yh = ferme ? base + bas * pb * 0.62F : base - haut * ph * ouvert + bas * pb * (1 - ouvert) * 0.35F;
                    float yl = base + bas * pb * (0.55F + 0.45F * ouvert);
                    float ext = au > 1 ? (au - 1) * hw : 0;
                    float yOuvert = base - haut * ph;          // là où reste le pli quand l'œil se ferme
                    for (int py = y0; py < y1; py++) {
                        for (int sy = 0; sy < 2; sy++) {
                            float y = (py + 0.25F + 0.5F * sy) / f;
                            q.vider();
                            if (!ferme && au <= 1 && y >= yh && y <= yl) {
                                globe(q, x, y, u, au, yh, yl, ix, iy, rayon, pupille, ir, ig, ib, clairs, lourd);
                            }
                            if (au <= 1.12F) {
                                // pli de la paupière et paupière elle-même
                                float dc = lourd ? 0.55F : 0.95F + 0.25F * haut;
                                float yc = yOuvert - dc * (1 - 0.45F * au * au);
                                float c = (y - yc) / 0.36F;
                                q.sur(peau.r * 0.60F, peau.g * 0.44F, peau.b * 0.40F,
                                        (lourd ? 0.50F : 0.40F) * (0.45F + 0.55F * ouvert) * Relief.cloche(c * c) * (1 - 0.55F * au * au * au));
                                if (y > yc && y < yh) {
                                    float t = (y - yc) / Math.max(0.3F, yh - yc);
                                    float bombe = (float) Math.sin(Math.PI * Math.min(1, t)) * (1 - au * au);
                                    q.sur(Math.min(255, peau.r * 1.10F), peau.g * 1.03F, peau.b * 0.98F, 0.24F * Math.max(0, bombe));
                                }
                                // paupière du bas : un liseré clair, puis l'ombre de la poche
                                if (!ferme && au < 1) {
                                    float l = (y - (yl + 0.24F)) / 0.24F;
                                    q.sur(Math.min(255, peau.r * 1.05F), peau.g * 0.90F, peau.b * 0.84F, 0.42F * Relief.cloche(l * l) * (1 - au * au));
                                }
                                float p = (y - (base + bas + 1.15F - 0.5F * au * au)) / 0.40F;
                                q.sur(peau.r * 0.66F, peau.g * 0.50F, peau.b * 0.48F, 0.30F * POCHES[forme] * Relief.cloche(p * p) * (1 - au * au * 0.8F));
                            }
                            // bord de la paupière et cils : un trait qui s'épaissit vers l'extérieur
                            if (ext < 0.55F) {
                                float dehors = Math.max(0, -u);
                                float trait = 0.32F + 0.14F * dehors + (ferme ? -0.04F : 0);
                                float ytr = au > 1 ? base - pente * 0.1F + (u < 0 ? 0.10F : 0.22F) * ext : yh;
                                float d = y - (ytr - trait * 0.42F);
                                float k = pas(trait * 0.62F + 0.18F, trait * 0.62F - 0.12F, Math.abs(d)) * pas(0.55F, 0.05F, ext);
                                q.sur(cr, cg, cb, 0.84F * k * (u > 0.72F ? 1 - 0.55F * (u - 0.72F) / 0.28F : 1));
                                if (!ferme && au <= 1) {
                                    float l = Math.abs(y - (yl + 0.06F));
                                    q.sur(cr + 34, cg + 20, cb + 17, (0.16F + 0.16F * dehors) * pas(0.30F, 0.06F, l));
                                }
                            }
                            if (q.a > 0) {
                                int o = (py - y0) * 4;
                                acc[o] += q.r * q.a;
                                acc[o + 1] += q.g * q.a;
                                acc[o + 2] += q.b * q.a;
                                acc[o + 3] += q.a;
                            }
                        }
                    }
                }
                for (int py = y0; py < y1; py++) {
                    int o = (py - y0) * 4;
                    float al = acc[o + 3];
                    if (al > 0) {
                        s.fondre(py * s.w + px, acc[o] / al, acc[o + 1] / al, acc[o + 2] / al, al / 4);
                    }
                }
            }
        }
    }

    /** Le globe : blanc ombré par la paupière, iris profond, pupille, reflet (du même côté dans les deux yeux). */
    private static void globe(Goutte q, float x, float y, float u, float au, float yh, float yl, float ix, float iy, float rayon,
                              float pupille, float ir, float ig, float ib, boolean clairs, boolean lourd) {
        float d = y - yh;
        float ombre = 1 - (lourd ? 0.46F : 0.38F) * Relief.cloche(d / 0.60F);
        float coin = au > 0.55F ? (au - 0.55F) / 0.45F : 0;
        float k = ombre * (1 - 0.30F * coin * coin) * (1 - 0.10F * Math.max(0, 1 - (yl - y) / 0.6F));
        float br = 233 * k;
        float bg = 228 * k;
        float bb = 222 * k;
        if (u > 0.66F) {
            // la caroncule, au coin du nez
            float t = 0.75F * (u - 0.66F) / 0.34F;
            br += (188 * ombre - br) * t;
            bg += (112 * ombre - bg) * t;
            bb += (104 * ombre - bb) * t;
        }
        float dx = x - ix;
        float dy = y - iy;
        float dist = (float) Math.sqrt(dx * dx + dy * dy);
        if (dist < rayon + 0.12F) {
            float t = dist / rayon;
            // plus clair en bas (la lumière traverse l'iris), sombre au bord et sous la paupière
            float bas = dy / rayon;
            float l = 1.00F + 0.30F * Math.max(0, bas) * (1 - t * 0.4F) + (clairs ? 0.14F : 0.30F) * Math.max(0, 0.75F - t);
            if (t > 0.70F) {
                l *= 1 - 0.55F * pas(0.70F, 1.02F, t);
            }
            float angle = (float) Math.atan2(dy, dx);
            l *= 1 + 0.09F * (float) Math.sin(angle * 11) * pas(0.3F, 0.6F, t);
            l *= 1 - 0.34F * Relief.cloche(d / 0.65F);
            float c = clairs ? 0.26F * pas(0.72F, 0.42F, t) : 0;   // un cœur plus chaud autour de la pupille
            float jr = (ir + (168 - ir) * c) * l;
            float jg = (ig + (124 - ig) * c) * l;
            float jb = (ib + (70 - ib) * c) * l;
            float p = pas(pupille + 0.16F, pupille - 0.14F, dist);
            jr += (10 - jr) * p;
            jg += (8 - jg) * p;
            jb += (10 - jb) * p;
            float bord = pas(rayon + 0.12F, rayon - 0.16F, dist);
            br += (jr - br) * bord;
            bg += (jg - bg) * bord;
            bb += (jb - bb) * bord;
            // reflet du ciel en haut à gauche, et un écho faible à l'opposé
            float hx = x - (ix - rayon * 0.34F);
            float hy = y - Math.max(yh + 0.42F, iy - rayon * 0.42F);
            float h = pas(0.46F, 0.16F, (float) Math.sqrt(hx * hx + hy * hy));
            br += (255 - br) * 0.92F * h;
            bg += (253 - bg) * 0.92F * h;
            bb += (248 - bb) * 0.92F * h;
            float ex = x - (ix + rayon * 0.42F);
            float ey = y - (iy + rayon * 0.42F);
            float e = 0.22F * pas(0.55F, 0.10F, (float) Math.sqrt(ex * ex + ey * ey));
            br += (235 - br) * e;
            bg += (235 - bg) * e;
            bb += (240 - bb) * e;
        }
        q.plein(br, bg, bb);
    }

    // --------------------------------------------------------------------- bouche

    /** Première ligne (en unités) que la bouche et les poils autour peuvent changer en parlant. */
    static int ligneBouche(Appearance a) {
        return Math.max(lignesYeux(a)[1], 22);
    }

    static void bouche(Surface s, Appearance a, FaceState state) {
        Mouth m = mouth(a, state);
        int style = a.get(Trait.MOUTH_STYLE);
        Peau peau = new Peau(BodyPainter.skinColor(a));
        float courbe = COINS[style] - m.smile();
        int choix = a.get(Trait.LIP_COLOR);
        float lr;
        float lg;
        float lb;
        if (choix == 0) {
            float t = 0.24F + 0.07F * peau.clair;
            lr = peau.r * 0.88F + (174 - peau.r * 0.88F) * t;
            lg = peau.g * 0.80F + (84 - peau.g * 0.80F) * t;
            lb = peau.b * 0.80F + (80 - peau.b * 0.80F) * t;
        } else {
            int c = Catalog.LIP_COLORS.get(choix).argb();
            lr = peau.r * 0.2F + Colors.red(c) * 0.8F;
            lg = peau.g * 0.2F + Colors.green(c) * 0.8F;
            lb = peau.b * 0.2F + Colors.blue(c) * 0.8F;
        }
        float ouverture = m.opening();
        float hw = m.halfWidth();
        int f = s.f;
        int x0 = Math.max(0, (int) ((16 - hw - 1.6F) * f));
        int x1 = Math.min(s.w, (int) ((16 + hw + 1.6F) * f) + 1);
        int y0 = Math.max(ligneBouche(a) * f, (int) ((m.top() - 1) * f));
        int y1 = Math.min(s.h, (int) ((m.bottom() + 1.6F) * f) + 1);
        Goutte q = new Goutte();
        for (int px = x0; px < x1; px++) {
            for (int py = y0; py < y1; py++) {
                float r = 0;
                float g = 0;
                float b = 0;
                float al = 0;
                for (int e = 0; e < 4; e++) {
                    float x = (px + ((e & 1) == 0 ? 0.25F : 0.75F)) / f;
                    float y = (py + ((e & 2) == 0 ? 0.25F : 0.75F)) / f;
                    q.vider();
                    levres(q, m, x, y, (x - 16) / hw, courbe, ouverture, lr, lg, lb, peau);
                    r += q.r * q.a;
                    g += q.g * q.a;
                    b += q.b * q.a;
                    al += q.a;
                }
                if (al > 0) {
                    s.fondre(py * s.w + px, r / al, g / al, b / al, al / 4);
                }
            }
        }
    }

    private static void levres(Goutte q, Mouth m, float x, float y, float t, float courbe, float ouverture, float lr, float lg, float lb, Peau peau) {
        float at = Math.abs(t);
        if (at > 1.22F) {
            return;
        }
        float dedans = Math.max(0, 1 - t * t);
        float trou = ouverture * (float) Math.pow(dedans, m.roundness());
        float ligne = m.lineY() + courbe * t * t - m.lift() * trou - 0.10F * Relief.cloche(t * t * 40) + 0.10F * Relief.cloche((at - 0.3F) * (at - 0.3F) * 30);
        if (at > 1) {
            // le coin de la bouche : une petite ombre
            float dx = (at - 1) * m.halfWidth();
            float dy = y - (m.lineY() + courbe);
            float o = Relief.cloche((dx * dx * 3.2F + dy * dy * 5.5F));
            q.sur(peau.r * 0.58F, peau.g * 0.42F, peau.b * 0.39F, 0.38F * o);
            return;
        }
        // arc de Cupidon : deux pointes, un creux au milieu
        float arc = (float) Math.pow(dedans, 0.80) * (1 + 0.16F * Relief.cloche((at - 0.24F) * (at - 0.24F) * 34) - 0.24F * Relief.cloche(t * t * 55));
        float hautLevre = ligne - m.upperThickness() * arc;
        float basTrou = ligne + trou;
        float basLevre = basTrou + m.lowerThickness() * (float) Math.pow(dedans, 0.62) * (1 - 0.06F * Relief.cloche(t * t * 30));
        if (y >= hautLevre && y < ligne) {
            // la lèvre du haut regarde vers le bas : dans l'ombre
            float v = (y - hautLevre) / Math.max(0.2F, ligne - hautLevre);
            float k = 0.98F - 0.20F * v;
            q.sur(lr * k, lg * k * 0.95F, lb * k * 0.96F, 0.92F * pas(0, 0.30F, y - hautLevre + 0.08F) * (0.55F + 0.45F * pas(1, 0.82F, at)));
        } else if (y >= ligne && y < basTrou && trou > 0.4F) {
            float ir = 38;
            float ig = 14;
            float ib = 16;
            float d = y - ligne;
            if (m.teeth() == 2) {
                float mi = ligne + trou * 0.5F;
                float k = (Math.abs(y - mi) < 0.20F ? 0.45F : 0.86F) * (1 - 0.8F * Math.max(0, at - 0.5F) / 0.5F) * (0.72F + 0.28F * pas(0, 0.5F, d));
                ir += (224 - ir) * k;
                ig += (214 - ig) * k;
                ib += (200 - ib) * k;
            } else if (m.teeth() == 1 && d < Math.min(1.05F, trou * 0.55F)) {
                float k = 0.84F * (1 - 0.7F * at * at) * (0.65F + 0.35F * pas(0, 0.5F, d));
                ir += (228 - ir) * k;
                ig += (218 - ig) * k;
                ib += (204 - ib) * k;
            } else if (trou >= 2.2F) {
                float k = 0.75F * pas(basTrou - 1.5F, basTrou - 0.3F, y) * (1 - at);
                ir += (142 - ir) * k;
                ig += (58 - ig) * k;
                ib += (60 - ib) * k;
            }
            q.plein(ir, ig, ib);
        } else if (y >= basTrou && y < basLevre) {
            // la lèvre du bas prend la lumière
            float v = (y - basTrou) / Math.max(0.2F, basLevre - basTrou);
            float k = 1.00F - 0.18F * v * v - 0.10F * pas(0.22F, 0, v);
            float c = 0.13F * Relief.cloche((v - 0.38F) * (v - 0.38F) * 16) * Relief.cloche(t * t * 6);
            q.sur(lr * k + (255 - lr * k) * c, lg * k + (226 - lg * k) * c, lb * k + (214 - lb * k) * c,
                    0.90F * pas(basLevre + 0.05F, basLevre - 0.45F, y) * (0.50F + 0.50F * pas(1, 0.80F, at)));
        }
        // le trait entre les lèvres (ou les bords de l'ouverture)
        float d = Math.abs(y - ligne);
        if (trou <= 0.4F) {
            float ep = 0.30F - 0.10F * at * at;
            q.sur(lr * 0.42F, lg * 0.29F, lb * 0.28F, 0.80F * pas(ep + 0.24F, ep - 0.18F, d) * (1 - 0.45F * pas(0.70F, 1, at)));
        } else {
            float bord = Math.min(d, Math.abs(y - basTrou));
            q.sur(lr * 0.34F, lg * 0.22F, lb * 0.22F, 0.66F * pas(0.36F, 0.10F, bord));
        }
    }

    // ---------------------------------------------------------------- toute la tête

    /** Le devant du visage dans un état, sans les cheveux. */
    static Surface devant(Appearance a, FaceState state, int f) {
        Surface s = fond(a, f);
        yeux(s, a, state);
        BeardPainter.devant(s, a, state);
        return s;
    }

    static void paint(Canvas canvas, Appearance a, FaceState state) {
        int f = Math.max(1, canvas.scale() / Canvas.SCALE);
        BodyType type = a.bodyType();
        Rect face = SkinLayout.rect(Part.HEAD, Face.FRONT, type, canvas.scale());
        if (canvas.touches(face)) {
            devant(a, state, f).ecrire(canvas, face);
        }
        for (Face cote : new Face[]{Face.RIGHT, Face.LEFT}) {
            Rect r = SkinLayout.rect(Part.HEAD, cote, type, canvas.scale());
            if (canvas.touches(r)) {
                cote(a, cote == Face.RIGHT, f).ecrire(canvas, r);
            }
        }
        for (Face autre : new Face[]{Face.BACK, Face.TOP, Face.BOTTOM}) {
            Rect r = SkinLayout.rect(Part.HEAD, autre, type, canvas.scale());
            if (canvas.touches(r)) {
                autre(a, autre, f).ecrire(canvas, r);
            }
        }
    }

    /** Un côté de la tête : tempe, pommette, oreille, mâchoire et cou. {@code v} : distance depuis le visage. */
    private static Surface cote(Appearance a, boolean droit, int f) {
        Surface s = new Surface(32 * f, 32 * f, f);
        Peau peau = new Peau(BodyPainter.skinColor(a));
        Eyes e = eyes(a);
        float pommette = POMMETTES[a.get(Trait.EYE_SHAPE)];
        float large = a.get(Trait.MOUTH_WIDTH) - 2;
        // x du relief = distance depuis le visage (0) vers la nuque (32)
        Relief z = new Relief(s.w, s.h, f);
        float ox = 17.4F;
        float oy = 19.6F;
        z.ajouter((v, y) -> {
            float bord = Math.max(0, (3.5F - v) / 6F);
            float nuque = Math.max(0, (v - 24) / 10F);
            float haut = Math.max(0, (6 - y) / 14F);
            // la mâchoire : une arête du lobe de l'oreille au menton ; dessous, le cou est en retrait
            float arete = 31.2F + 0.12F * large - Math.max(0, v - 3) * 0.10F - 5.4F * pas(8, 17.5F, v);
            float cou = pas(arete - 1.4F, arete + 2.6F, y) * pas(26, 19, v) + 0.55F * pas(24, 28, y) * pas(18, 22, v);
            return -2.2F * bord * bord - 1.8F * nuque * nuque - 3.0F * haut * haut - 1.35F * cou;
        });
        z.bosse(5.0F, 14.0F, 3.4F, 3.2F, -0.75F);                             // tempe
        z.bosse(3.0F, 21.0F, 4.6F, 1.5F, 0.85F * pommette);                   // pommette, qui file vers l'oreille
        z.bosse(9.5F, 20.4F, 4.0F, 1.0F, 0.45F * pommette);
        z.bosse(6.2F, 25.0F, 4.2F, 2.4F, -0.75F * pommette);                  // joue
        z.bosse(12.5F, 25.6F, 2.6F, 2.2F, 0.45F);                             // muscle de la mâchoire
        z.bosse(22.0F, 20.0F, 2.0F, 3.4F, -0.55F);                            // derrière l'oreille
        // l'oreille : ourlet, creux de la conque, anthélix, tragus, lobe
        z.ajouter((v, y) -> {
            float dx = (v - ox) / 2.75F;
            float dy = (y - oy) / (y < oy ? 4.1F : 4.3F);
            dx += 0.22F * dy;                                                 // un peu couchée vers l'arrière
            float etroit = y > oy ? 1 + 0.32F * dy * dy : 1;
            float d = (float) Math.sqrt(dx * dx * etroit + dy * dy);
            if (d > 1.5F) {
                return 0;
            }
            float corps = 1.35F * pas(1.10F, 0.90F, d);
            float ourlet = 0.75F * Relief.cloche((d - 0.84F) * (d - 0.84F) * 60) * pas(-0.9F, -0.2F, dx + (y < oy ? 0.9F : 0));
            float conque = -1.65F * cloche(v, y, ox - 0.45F, oy + 0.75F, 0.95F, 1.25F);
            float fosse = -0.75F * cloche(v, y, ox + 0.35F, oy - 1.95F, 1.0F, 0.75F);
            return corps + ourlet + conque + fosse;
        });
        z.bosse(ox - 1.95F, oy + 0.75F, 0.50F, 0.75F, 0.75F);                 // tragus
        z.bosse(ox - 0.7F, oy + 3.35F, 0.95F, 0.75F, 0.40F);                  // lobe
        float[] lum = z.lumiere(0.28F, 0.12F);
        long seed = a.seed(Trait.SKIN_TONE, Trait.NOSE_STYLE) + (droit ? 11 : 12);
        boolean barbe = a.get(Trait.FACIAL_HAIR) != 0;
        float rase = barbe ? 0 : 0.35F + 0.65F * (1 - Colors.luminance(Catalog.swatch(a, Trait.HAIR_COLOR).argb()));
        for (int py = 0; py < s.h; py++) {
            float y = (py + 0.5F) / f;
            for (int px = 0; px < s.w; px++) {
                int pv = droit ? s.w - 1 - px : px;
                float v = (pv + 0.5F) / f;
                int i = py * s.w + px;
                float oreille = pas(1.15F, 0.85F, (float) Math.sqrt((v - ox) * (v - ox) / 7.5F + (y - oy) * (y - oy) / 17.0F));
                float rouge = 0.75F * oreille + 0.55F * cloche(v, y, 1.5F, 22.6F, 3.2F, 2.2F)
                        + 0.35F * (Noise.fbm(v, y, 5.5F, seed) - 0.5F) * 2;
                float grain = 1 + 0.020F * (Noise.smooth(v, y, 3.2F, seed + 3) - 0.5F) * 2 + 0.010F * Noise.signed(px, py, seed + 5);
                peau.poser(s, i, lum[py * s.w + pv], rouge, grain);
                if (rase > 0 && y > 19) {
                    float ligne = 21.8F + 0.05F * v + 2.4F * pas(2, 9, v);
                    float o = rase * 0.030F * pas(ligne - 1, ligne + 1.5F, y) * pas(15.5F, 12, v);
                    s.multiplier(i, 1 - o * 1.25F, 1 - o, 1 - o * 0.55F);
                }
            }
        }
        MarksPainter.cote(s, a, droit);
        BeardPainter.cote(s, a, droit);
        return s;
    }

    /** L'arrière, le dessus et le dessous de la tête. */
    private static Surface autre(Appearance a, Face face, int f) {
        Surface s = new Surface(32 * f, 32 * f, f);
        if (face == Face.TOP && !Catalog.hair(a).id().equals("bald")) {
            return s;                                                         // les cheveux le couvrent en entier
        }
        Peau peau = new Peau(BodyPainter.skinColor(a));
        Relief z = new Relief(s.w, s.h, f);
        if (face == Face.BACK) {
            z.ajouter((x, y) -> {
                float ax = Math.abs(x - 16);
                float bord = ax / 17.5F;
                float haut = Math.max(0, (6 - y) / 14F);
                float cou = pas(22, 27, y);
                return -4.6F * bord * bord * bord * bord - 3.0F * haut * haut - 0.9F * cou - 1.0F * cou * pas(8.5F, 14, ax);
            });
            z.bosse(16, 18, 7, 4, 0.7F);                                      // l'occiput
            z.bosse(16, 28, 1.6F, 4.4F, -0.65F);                              // le creux de la nuque
            z.paire(4.8F, 28.5F, 2.3F, 4.6F, 0.50F);
        } else if (face == Face.TOP) {
            z.ajouter((x, y) -> {
                float dx = (x - 16) / 17F;
                float dy = (y - 16) / 17F;
                float d = dx * dx + dy * dy;
                return -3.2F * d * d;
            });
        }
        float[] lum = z.lumiere(0.28F, face == Face.BACK ? 0.12F : 0);
        long seed = a.seed(Trait.SKIN_TONE) + 21 + face.ordinal();
        for (int py = 0, i = 0; py < s.h; py++) {
            float y = (py + 0.5F) / f;
            for (int px = 0; px < s.w; px++, i++) {
                float x = (px + 0.5F) / f;
                float l = lum[i];
                if (face == Face.TOP) {
                    l *= 1 + 0.10F * cloche(x, y, 13.5F, 19, 6, 4.5F);        // un reflet sur le crâne
                } else if (face == Face.BOTTOM) {
                    l = 0.74F + 0.12F * pas(18, 32, y);
                }
                float rouge = 0.30F * (Noise.fbm(x, y, 5.5F, seed) - 0.5F) * 2;
                if (face == Face.BACK) {
                    l *= 1 - 0.10F * pas(24, 32, y);                          // la nuque, à l'ombre de la tête
                }
                float grain = 1 + 0.018F * (Noise.smooth(x, y, 3.2F, seed + 3) - 0.5F) * 2 + 0.010F * Noise.signed(px, py, seed + 5);
                peau.poser(s, i, l, rouge, grain);
            }
        }
        if (face == Face.BACK) {
            ScarPainter.tete(s, a, true);
        }
        return s;
    }
}
