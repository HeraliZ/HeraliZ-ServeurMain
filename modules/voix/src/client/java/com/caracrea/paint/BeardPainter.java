package com.caracrea.paint;

import com.caracrea.character.Appearance;
import com.caracrea.character.Catalog;
import com.caracrea.character.FaceState;
import com.caracrea.character.Trait;

/**
 * Barbes et moustaches, poil par poil : des mèches qui suivent la joue vers le menton, plus rares au bord (la ligne de la
 * barbe s'efface au lieu d'être découpée), plus sombres dans les creux. La bouche se peint par-dessus la barbe, la
 * moustache par-dessus la lèvre du haut : les lèvres restent visibles, même en parlant.
 */
final class BeardPainter {
    private static final int RASE = 1;
    private static final int MOUSTACHE = 2;
    private static final int BOUC = 3;
    private static final int COLLIER = 4;
    private static final int COURTE = 5;
    private static final int FOURNIE = 6;

    private BeardPainter() {
    }

    private static float pas(float a, float b, float x) {
        return FacePainter.pas(a, b, x);
    }

    /** Teintes du poil : sombre, moyen, clair. */
    private static float[] teintes(Appearance a) {
        int c = Catalog.swatch(a, Trait.HAIR_COLOR).argb();
        int peau = BodyPainter.skinColor(a);
        c = Colors.shade(c, 0.86F);
        // une barbe se voit toujours sur la peau (cheveux blonds sur peau claire, noirs sur peau noire)
        if (Math.abs(Colors.luminance(c) - Colors.luminance(peau)) < 0.10F) {
            c = Colors.shade(c, Colors.luminance(peau) > 0.35F ? 0.78F : 0.60F);
        }
        return new float[]{Colors.red(c), Colors.green(c), Colors.blue(c), Colors.luminance(c)};
    }

    /** Une mèche en un point : 0 (creux entre deux poils) à 1 (poil qui prend la lumière). {@code p} en travers, {@code q} le long. */
    private static float poil(float p, float q, long seed) {
        return 0.68F * Noise.smooth(p, q, 1, seed) + 0.32F * Noise.smooth(p * 2.1F + 7, q * 1.7F, 1, seed + 1);
    }

    private static void poser(Surface s, int i, float[] t, float dens, float n, float lum) {
        // clairsemé au bord : on y voit d'abord les poils les plus nets
        float k = dens >= 0.98F ? 0.96F : Math.min(0.96F, dens * (0.45F + 1.05F * n) * 1.05F);
        float ton = (0.74F + 0.46F * n) * lum;
        float clair = t[3] < 0.2F ? 9 * n : 0;                     // un poil noir garde un reflet froid
        s.fondre(i, t[0] * ton + clair, t[1] * ton + clair, t[2] * ton + clair * 1.2F, k);
    }

    // -------------------------------------------------------------------- devant

    /** Ligne haute de la barbe sur la joue, à {@code ax} du milieu du visage. */
    private static float joue(float ax, float milieu, float cote) {
        return milieu - (milieu - cote) * pas(7.0F, 15.5F, ax);
    }

    /** Le bas du visage dans un état de la bouche : barbe, lèvres, puis moustache (lignes sous {@link FacePainter#ligneBouche}). */
    static void devant(Surface s, Appearance a, FaceState state) {
        int style = a.get(Trait.FACIAL_HAIR);
        FacePainter.Mouth m = FacePainter.mouth(a, state);
        int y0 = FacePainter.ligneBouche(a);
        if (style != 0) {
            poils(s, a, m, style, false, y0, 32);
        }
        FacePainter.bouche(s, a, state);
        if (style != 0 && style != COLLIER) {
            poils(s, a, m, style, true, y0, 32);
        }
    }

    /** Ce qui ne bouge jamais : les favoris et le haut de la barbe, à hauteur des yeux. */
    static void fixe(Surface s, Appearance a) {
        int style = a.get(Trait.FACIAL_HAIR);
        if (style != 0) {
            FacePainter.Mouth m = FacePainter.mouth(a, FaceState.NEUTRAL);
            poils(s, a, m, style, false, 18, FacePainter.ligneBouche(a));
            if (style != COLLIER) {
                poils(s, a, m, style, true, 20, FacePainter.ligneBouche(a));
            }
        }
    }

    private static void poils(Surface s, Appearance a, FacePainter.Mouth m, int style, boolean moustache, int de, int a1) {
        float[] t = teintes(a);
        long seed = a.seed(Trait.FACIAL_HAIR) + 100;
        int f = s.f;
        for (int py = de * f; py < a1 * f; py++) {
            float y = (py + 0.5F) / f;
            for (int px = 0; px < s.w; px++) {
                float x = (px + 0.5F) / f;
                float ax = Math.abs(x - 16);
                float d = moustache ? moustache(m, ax, y, style) : barbe(m, ax, y, style);
                if (d <= 0.01F) {
                    continue;
                }
                int i = py * s.w + px;
                if (style == RASE) {
                    // barbe de trois jours : une ombre, piquée de points fins
                    float n = Noise.hash(px, py, seed);
                    float k = d * (0.20F + 0.34F * n * n);
                    s.fondre(i, t[0] * 0.92F, t[1] * 0.92F, t[2] * 0.95F, k);
                    continue;
                }
                float cote = x < 16 ? -1 : 1;
                float n;
                float lum;
                if (moustache) {
                    // les poils partent du nez vers les coins
                    float p = y * 2.1F - ax * 0.62F;
                    float q = ax * 0.62F + y * 0.3F;
                    n = poil(p * 1.15F, q + 9 * cote, seed + 3);
                    lum = 1.02F - 0.16F * pas(m.upperEdge() - 1.8F, m.upperEdge() + 0.6F, y);
                } else {
                    float p = (x - 16) * 2.35F - cote * (y - 22) * 0.42F;
                    n = poil(p, y * 0.72F, seed);
                    float longue = style == FOURNIE ? 1 : 0.55F;
                    lum = 1.04F + 0.14F * Relief.cloche(((x - 14.6F) * (x - 14.6F) / 9 + (y - 29.2F) * (y - 29.2F) / 2.2F)) * longue
                            - 0.20F * longue * Relief.cloche(((ax - 0) * (ax - 0) / 16 + (y - m.bottom() + 0.2F) * (y - m.bottom() + 0.2F) / 0.7F))
                            - 0.16F * longue * pas(11.5F, 16, ax) - 0.12F * pas(30.6F, 32, y);
                }
                poser(s, i, t, d, n, lum);
            }
        }
    }

    /** Densité de la barbe (hors moustache) sur le devant. */
    private static float barbe(FacePainter.Mouth m, float ax, float y, int style) {
        // un peu de peau nue autour des lèvres
        float bx = ax / (m.halfWidth() + 0.7F);
        float by = (y - (m.lineY() + 0.20F)) / (m.lowerThickness() + (style == RASE ? 0.75F : 0.30F));
        float bouche = style == RASE ? pas(0.86F, 1.30F, (float) Math.sqrt(bx * bx + by * by)) : pas(0.74F, 1.00F, (float) Math.sqrt(bx * bx + by * by));
        switch (style) {
            case RASE -> {
                float l = joue(ax, 25.2F, 22.6F);
                return Math.max(pas(l - 1.6F, l + 1.8F, y) * bouche, moustache(m, ax, y, RASE)) * 0.95F;
            }
            case MOUSTACHE -> {
                return 0;
            }
            case BOUC -> {
                float bas = m.bottom() - 0.2F;
                float demi = 3.5F + 0.7F * pas(bas, bas + 3, y);
                float menton = pas(bas + 0.1F + 0.5F * (ax / demi) * (ax / demi), bas + 1.2F, y) * pas(demi + 0.7F, demi - 0.7F, ax);
                float mouche = 0.85F * pas(1.05F, 0.35F, ax) * pas(bas - 1.0F, bas - 0.3F, y);
                float coin = m.halfWidth() + 1.05F;
                float lien = 0.92F * pas(1.0F, 0.30F, Math.abs(ax - coin + 0.10F * (y - m.lineY()))) * pas(m.lineY() - 1.6F, m.lineY() - 0.4F, y)
                        * pas(bas + 3.4F, bas + 1.6F, y);
                return Math.max(menton, Math.max(mouche * bouche, lien));
            }
            case COLLIER -> {
                float ligne = 29.5F - 7.6F * pas(9.5F, 15.6F, ax) * pas(9.5F, 15.6F, ax);
                return pas(ligne - 0.5F, ligne + 0.7F, y) * 0.97F;
            }
            case COURTE -> {
                float l = joue(ax, 25.8F, 22.7F);
                return pas(l - 1.3F, l + 1.5F, y) * bouche * 0.93F;
            }
            default -> {
                float l = joue(ax, 25.0F, 21.6F);
                return Math.min(1, pas(l - 1.1F, l + 1.0F, y) * bouche * 1.02F);
            }
        }
    }

    /** Densité de la moustache : deux ailes qui partent du creux sous le nez et retombent aux coins. */
    private static float moustache(FacePainter.Mouth m, float ax, float y, int style) {
        if (style == COLLIER) {
            return 0;
        }
        float epais = style == FOURNIE ? 1.35F : style == RASE ? 0.75F : style == MOUSTACHE ? 1.15F : 1.0F;
        float demi = m.halfWidth() + 1.25F * epais;
        if (ax > demi + 0.4F) {
            return 0;
        }
        float t = ax / demi;
        float levre = m.upperEdge() - m.upperThickness();
        float haut = levre - 0.75F - 1.55F * epais * (1 - 0.55F * t * t) + 0.75F * Relief.cloche(ax * ax * 1.6F);
        float bas = levre + 0.62F + 1.45F * t * t * t;
        float bord = style == RASE ? 0.8F : 0.42F;
        return pas(haut - bord, haut + bord, y) * pas(bas + bord, bas - bord * 0.6F, y) * pas(demi + 0.35F, demi - 0.9F, ax);
    }

    // ----------------------------------------------------------------- les côtés

    /** Favoris, joue et mâchoire sur un côté de la tête ({@code v} : distance depuis le visage). */
    static void cote(Surface s, Appearance a, boolean droit) {
        int style = a.get(Trait.FACIAL_HAIR);
        if (style == 0 || style == MOUSTACHE || style == BOUC) {
            return;
        }
        float[] t = teintes(a);
        // sans cheveux au-dessus, le favori s'efface au lieu de s'arrêter net
        String coupe = Catalog.hair(a).id();
        float sommet = coupe.equals("bald") || coupe.equals("undercut") || coupe.equals("fade") ? 15 : 8;
        long seed = a.seed(Trait.FACIAL_HAIR) + 160 + (droit ? 1 : 0);
        int f = s.f;
        for (int py = 9 * f; py < s.h; py++) {
            float y = (py + 0.5F) / f;
            for (int px = 0; px < 18 * f; px++) {
                float v = (px + 0.5F) / f;
                float d = densiteCote(style, v, y, sommet);
                if (d <= 0.01F) {
                    continue;
                }
                int i = py * s.w + (droit ? s.w - 1 - px : px);
                if (style == RASE) {
                    float n = Noise.hash(px, py, seed);
                    s.fondre(i, t[0] * 0.92F, t[1] * 0.92F, t[2] * 0.95F, d * (0.20F + 0.34F * n * n));
                    continue;
                }
                float n = poil(v * 2.35F + (y - 22) * 0.5F, y * 0.72F, seed);
                float lum = 1.02F - 0.20F * pas(28, 32, y) - 0.10F * pas(10, 15, v);
                poser(s, i, t, d, n, lum);
            }
        }
    }

    private static float densiteCote(int style, float v, float y, float sommet) {
        float favoris = pas(7.6F, 9.0F, v) * pas(14.6F, 13.2F, v) * pas(sommet, sommet + 4.5F, y);
        float fin = pas(16.6F - 0.20F * (y - 24), 14.2F - 0.20F * (y - 24), v);       // s'arrête sous l'oreille
        if (style == COLLIER) {
            float l = 23.5F + 5.3F * pas(11, 1.5F, v);
            return 0.97F * Math.max(favoris * pas(31, 26, y), pas(l - 0.5F, l + 0.7F, y) * fin * pas(8.5F - 12 * pas(26, 29, y), 9.5F - 12 * pas(26, 29, y), v));
        }
        float haut = style == FOURNIE ? 21.4F : style == COURTE ? 22.5F : 22.4F;
        float l = haut - (haut - 15.5F) * pas(0.5F, 9.5F, v);
        float bord = style == FOURNIE ? 1.0F : style == COURTE ? 1.3F : 1.6F;
        float joue = pas(l - bord, l + bord, y) * fin * (style == FOURNIE ? 1 : pas(33, 29.5F, y));
        return Math.max(joue, favoris * (style == RASE ? 0.9F : 0.96F)) * (style == RASE ? 0.95F : style == COURTE ? 0.93F : 1.02F);
    }
}
