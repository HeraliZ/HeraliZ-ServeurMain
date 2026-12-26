package com.caracrea.paint;

import com.caracrea.character.Appearance;
import com.caracrea.character.Catalog;
import com.caracrea.character.Trait;

/** Taches de rousseur, grain de beauté, anciennes cicatrices, saleté et sang sur le visage. */
final class MarksPainter {
    private MarksPainter() {
    }

    private static float pas(float a, float b, float x) {
        return FacePainter.pas(a, b, x);
    }

    /** Ce qui se peint sur la peau nue, sous les sourcils : cicatrices placées par le joueur, taches de rousseur. */
    static void sous(Surface s, Appearance a, FacePainter.Eyes yeux) {
        ScarPainter.tete(s, a, false);
        if (a.hasMark(Catalog.MARK_FRECKLES)) {
            rousseurs(s, a, yeux);
        }
        int skin = BodyPainter.skinColor(a);
        if (a.hasMark(Catalog.MARK_SCAR_LEFT)) {
            cicatrice(s, skin, 24.5F, 19.0F, 21.0F, 26.5F);
        }
        if (a.hasMark(Catalog.MARK_SCAR_RIGHT)) {
            cicatrice(s, skin, 6.0F, 20.5F, 10.5F, 27.0F);
        }
    }

    /** Ce qui passe par-dessus les sourcils : cicatrice au sourcil, grain de beauté, saleté, sang. */
    static void sur(Surface s, Appearance a, FacePainter.Eyes yeux) {
        int marks = a.get(Trait.MARKS);
        if (marks == 0) {
            return;
        }
        int skin = BodyPainter.skinColor(a);
        long seed = a.seed(Trait.MARKS) + 200;
        if (a.hasMark(Catalog.MARK_SCAR_BROW)) {
            float x = yeux.centerX() + 1.5F;
            float y = yeux.centerY() - yeux.halfHeight();
            cicatrice(s, skin, x - 0.8F, y - 5.2F, x + 0.5F, y - 1.0F);
        }
        if (a.hasMark(Catalog.MARK_MOLE)) {
            disque(s, 20.7F, 25.0F, 0.52F, Colors.shade(skin, 0.42F), 0.88F);
            disque(s, 20.5F, 24.8F, 0.20F, Colors.shade(skin, 0.80F), 0.35F);
        }
        if (a.hasMark(Catalog.MARK_DIRT)) {
            salete(s, seed, 0);
        }
        if (a.hasMark(Catalog.MARK_BLOOD)) {
            sang(s, seed);
        }
    }

    /** La saleté continue sur les côtés de la tête. */
    static void cote(Surface s, Appearance a, boolean droit) {
        if (a.hasMark(Catalog.MARK_DIRT)) {
            salete(s, a.seed(Trait.MARKS) + 200, droit ? -32 : 32);
        }
    }

    private static void disque(Surface s, float x, float y, float rayon, int rgb, float force) {
        int f = s.f;
        int x0 = Math.max(0, (int) ((x - rayon - 0.5F) * f));
        int x1 = Math.min(s.w - 1, (int) ((x + rayon + 0.5F) * f));
        int y0 = Math.max(0, (int) ((y - rayon - 0.5F) * f));
        int y1 = Math.min(s.h - 1, (int) ((y + rayon + 0.5F) * f));
        for (int py = y0; py <= y1; py++) {
            for (int px = x0; px <= x1; px++) {
                float dx = (px + 0.5F) / f - x;
                float dy = (py + 0.5F) / f - y;
                float d = (float) Math.sqrt(dx * dx + dy * dy);
                s.fondre(py * s.w + px, rgb, force * pas(rayon + 0.30F, rayon - 0.20F, d));
            }
        }
    }

    private static void rousseurs(Surface s, Appearance a, FacePainter.Eyes yeux) {
        int skin = BodyPainter.skinColor(a);
        int ton = Colors.tint(Colors.shade(skin, 0.72F), Colors.rgb(176, 98, 58), 0.50F);
        long seed = a.seed(Trait.MARKS) + 200;
        float pasGrille = 1.12F;
        for (int j = 0; j < 12; j++) {
            for (int i = 0; i < 24; i++) {
                float x = 3 + (i + 0.15F + 0.7F * Noise.hash(i, j, seed)) * pasGrille;
                float y = 17.4F + (j + 0.15F + 0.7F * Noise.hash(i, j, seed + 1)) * pasGrille;
                float ax = Math.abs(x - 16);
                float dj = (ax - 7.8F) / 5.6F;
                float dy = (y - (yeux.centerY() + 4.0F)) / 2.9F;
                float m = Math.max(Relief.cloche(1.2F * (dj * dj + dy * dy)), 0.9F * Relief.cloche((ax * ax / 5 + (y - 21) * (y - 21) / 5)));
                if (Noise.hash(i, j, seed + 2) > m * 0.92F || y < yeux.centerY() + yeux.halfHeight() + 0.8F && ax > 2.6F) {
                    continue;
                }
                float t = Noise.hash(i, j, seed + 3);
                disque(s, x, y, 0.10F + 0.24F * t * t, ton, 0.28F + 0.34F * t);
            }
        }
    }

    private static void salete(Surface s, long seed, float decale) {
        int f = s.f;
        for (int py = 0; py < s.h; py++) {
            float y = (py + 0.5F) / f;
            for (int px = 0; px < s.w; px++) {
                float x = (px + 0.5F) / f;
                float n = 0.62F * Noise.smooth(x + decale, y, 6.5F, seed + 4) + 0.38F * Noise.smooth(x + decale, y, 2.3F, seed + 5);
                float t = pas(0.50F, 0.86F, n) * 0.62F;
                float ax = Math.abs(x - 16);
                if (decale == 0 && y >= 14 && y <= 21 && ax > 2 && ax < 12) {
                    t *= 0.35F;                                                  // on s'essuie les yeux
                }
                t *= 0.72F + 0.45F * Noise.hash(px, py, seed + 6);
                s.fondre(py * s.w + px, 58, 43, 30, t);
            }
        }
    }

    private static void sang(Surface s, long seed) {
        int f = s.f;
        // une coulure depuis la racine des cheveux, des éclaboussures sur une joue
        float gx = 20.6F + 2.6F * Noise.hash(1, 1, seed + 5);
        for (int py = 0; py < 15 * f; py++) {
            float y = (py + 0.5F) / f;
            float axe = gx + 0.55F * (float) Math.sin(y * 0.62F);
            float larg = y < 2.4F ? 1.15F - 0.18F * y : 0.34F + 0.10F * (float) Math.sin(y * 1.9F) + (y > 12.6F ? 0.18F : 0);
            float fin = pas(14.6F, 13.6F, y);
            for (int px = (int) ((axe - 2) * f); px < (axe + 2) * f; px++) {
                float d = Math.abs((px + 0.5F) / f - axe);
                float k = pas(larg + 0.22F, larg - 0.16F, d) * fin;
                float centre = pas(larg, 0, d);
                s.fondre(py * s.w + px, 92 + 44 * centre, 10 + 6 * centre, 12 + 5 * centre, 0.88F * k);
            }
        }
        for (int i = 0; i < 26; i++) {
            float x = 2.0F + 12.5F * Noise.hash(i, 1, seed + 6);
            float y = 17.5F + 12.5F * Noise.hash(i, 2, seed + 6);
            float t = Noise.hash(i, 3, seed + 6);
            disque(s, x, y, 0.08F + 0.62F * t * t * t, Colors.rgb(98 + Math.round(26 * t), 12, 14), 0.62F + 0.28F * t);
        }
    }

    /** Une ancienne cicatrice : un trait pâle et rosé, bordé d'ombre, traversé de points de suture effacés. */
    private static void cicatrice(Surface s, int skin, float x0, float y0, float x1, float y1) {
        int f = s.f;
        int pale = Colors.tint(Colors.shade(skin, 1.10F), Colors.rgb(226, 140, 132), 0.45F);
        int ombre = Colors.shade(skin, 0.62F);
        float dx = x1 - x0;
        float dy = y1 - y0;
        float len = (float) Math.sqrt(dx * dx + dy * dy);
        int px0 = Math.max(0, (int) ((Math.min(x0, x1) - 1.5F) * f));
        int px1 = Math.min(s.w - 1, (int) ((Math.max(x0, x1) + 1.5F) * f));
        int py0 = Math.max(0, (int) ((Math.min(y0, y1) - 1.5F) * f));
        int py1 = Math.min(s.h - 1, (int) ((Math.max(y0, y1) + 1.5F) * f));
        for (int py = py0; py <= py1; py++) {
            for (int px = px0; px <= px1; px++) {
                float ax = (px + 0.5F) / f - x0;
                float ay = (py + 0.5F) / f - y0;
                float t = (ax * dx + ay * dy) / (len * len);
                if (t < -0.02F || t > 1.02F) {
                    continue;
                }
                float travers = (-ax * dy + ay * dx) / len + 0.28F * (float) Math.sin(t * 7);
                float at = Math.abs(travers);
                float bout = 1 - (float) Math.pow(Math.abs(2 * t - 1), 5);
                int i = py * s.w + px;
                s.fondre(i, ombre, 0.40F * bout * pas(0.85F, 0.35F, at));
                s.fondre(i, pale, 0.88F * bout * pas(0.42F, 0.10F, Math.abs(travers + 0.08F)));
                float point = (t * len) % 1.9F;
                if (point < 0.42F) {
                    s.fondre(i, ombre, 0.26F * pas(1.25F, 0.6F, at));
                }
            }
        }
    }
}
