package com.dayzhotbar.client;

import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.util.FormattedCharSequence;

/**
 * Vie et nourriture en deux barres (28/12, demande du propriétaire : « un truc plus propre »), posées sur la barre d'objets et penchées comme ses cases :
 * même largeur, même pente. Un cœur ou une boîte de conserve dit ce que c'est, le nombre dit combien. Armure et air : un trait fin juste au-dessus. Ce
 * que la vie vient de perdre reste en pâle une seconde. Aucune image ni objet créé à chaque image du jeu ; tout part dans l'envoi de {@link Pixels}.
 */
final class Barres {
    /** Hauteur d'une barre, écart entre les deux, écart avec les cases, demi-largeur de la barre d'objets (neuf cases de 20 et huit écarts de 2). */
    private static final int HAUT = 9, MILIEU = 8, SOUS = 3, DEMI = 98;
    private static final int FOND = 0x0B0C0E, PERTE = 0xF3D6C6, FAIM = 0xC98A2C, FAIM_MALADE = 0x7F8A35, ARMURE = 0x9DB4CC, AIR = 0x58C6E8, OR = 0xE8BE4C;
    /** Couleur de la vie par état, mêmes numéros que {@link Coeurs} : normale, poison, flétri, gelé, saignement. */
    private static final int[] VIE = {0xB52A22, 0x71862A, 0x5A5558, 0x7FBCD9, 0x8A1512};

    private Barres() {
    }

    /** Parts de 0 à 1 ; -1 : pas montré. Rangée du haut des cases : {@code cases}. À appeler entre Pixels.debut et Pixels.fin. */
    static void dessiner(int milieu, int cases, float pente, float vie, float avant, float or, float faim, float armure, float air, int etat, boolean malade, boolean blanc) {
        float axe = cases + 10f;
        int y1 = cases - SOUS, y0 = y1 - HAUT, g0 = milieu - DEMI, g1 = milieu - MILIEU / 2, d0 = milieu + MILIEU / 2, d1 = milieu + DEMI;
        if (vie >= 0f) {
            cadre(g0, y0, g1, y1, pente, axe, blanc);
            float l = g1 - g0 - 2;
            if (avant > vie) Pixels.penche(g0 + 1 + l * vie, y0 + 1, g0 + 1 + l * avant, y1 - 1, pente, axe, argb(PERTE, 0.80f), argb(PERTE, 0.55f));
            plein(g0 + 1, y0 + 1, g0 + 1 + l * vie, y1 - 1, pente, axe, VIE[etat]);
            if (or > 0f) plein(g0 + 1, y0 + 1, g0 + 1 + l * or, y0 + 3, pente, axe, OR);
            quarts(g0 + 1, y0 + 1, l, y1 - 1, pente, axe);
            Pixels.poser(Math.round(g0 + pente * (axe - y0 - 4.5f)) - 4, y0, blanc ? 9 : 0, 0, 9, 9);
            Pixels.poser(Math.round(g0 + pente * (axe - y0 - 4.5f)) - 4, y0, etat * 9, 9, 9, 9);
        }
        if (faim >= 0f) {
            cadre(d0, y0, d1, y1, pente, axe, false);
            float l = d1 - d0 - 2;
            plein(d1 - 1 - l * faim, y0 + 1, d1 - 1, y1 - 1, pente, axe, malade ? FAIM_MALADE : FAIM);
            quarts(d0 + 1, y0 + 1, l, y1 - 1, pente, axe);
            Pixels.poser(Math.round(d1 + pente * (axe - y0 - 4.5f)) - 5, y0, 18, 0, 9, 9);
            Pixels.poser(Math.round(d1 + pente * (axe - y0 - 4.5f)) - 5, y0, malade ? 72 : 63, 9, 9, 9);
        }
        if (armure > 0f) trait(g0, y0 - 4, g1, armure, true, pente, axe, ARMURE);
        if (air >= 0f) trait(d0, y0 - 4, d1, air, false, pente, axe, AIR);
    }

    /** Les nombres, après Pixels.fin : au milieu de chaque barre, contour noir (lisibles sur la neige comme la nuit). */
    static void nombres(GuiGraphics g, Font font, int milieu, int cases, int vie, int faim, int couleurVie, int couleurFaim) {
        int y = cases - SOUS - HAUT + 1, demi = (DEMI + MILIEU / 2) / 2 + 1;
        if (vie >= 0) centrer(g, font, vie, milieu - demi + 3, y, couleurVie);
        if (faim >= 0) centrer(g, font, faim, milieu + demi, y, couleurFaim);
    }

    private static void centrer(GuiGraphics g, Font font, int n, int x, int y, int couleur) {
        FormattedCharSequence t = Nombres.texte(n);
        Nombres.ecrire(g, font, t, x - font.width(t) / 2, y, couleur);
    }

    private static void cadre(float x0, float y0, float x1, float y1, float pente, float axe, boolean blanc) {
        int c = blanc ? 0xE6FFFFFF : argb(FOND, 0.90f);
        Pixels.penche(x0, y0, x1, y1, pente, axe, c, c);
        if (blanc) Pixels.penche(x0 + 1, y0 + 1, x1 - 1, y1 - 1, pente, axe, argb(FOND, 1f), argb(FOND, 1f));
        else Pixels.penche(x0 + 1, y0 + 1, x1 - 1, y1 - 1, pente, axe, 0xFF1D1A1A, 0xFF292525);
    }

    private static void plein(float x0, float y0, float x1, float y1, float pente, float axe, int c) {
        if (x1 - x0 < 0.25f) return;
        Pixels.penche(x0, y0, x1, y1, pente, axe, argb(melange(c, 0xFFFFFF, 0.12f), 1f), argb(melange(c, 0, 0.28f), 1f));
        Pixels.penche(x0, y0, x1, y0 + 1, pente, axe, argb(melange(c, 0xFFFFFF, 0.38f), 1f), argb(melange(c, 0xFFFFFF, 0.30f), 1f));
    }

    /** Trois repères discrets : 25, 50 et 75. */
    private static void quarts(float x0, float y0, float l, float y1, float pente, float axe) {
        for (int i = 1; i < 4; i++) {
            float x = x0 + l * i / 4f;
            Pixels.penche(x - 0.5f, y0, x + 0.5f, y1, pente, axe, 0x38000000, 0x50000000);
        }
    }

    private static void trait(float x0, float y0, float x1, float part, boolean gauche, float pente, float axe, int c) {
        Pixels.penche(x0, y0, x1, y0 + 3, pente, axe, argb(FOND, 0.85f), argb(FOND, 0.85f));
        float l = (x1 - x0 - 2) * Math.min(1f, part);
        int a = argb(melange(c, 0xFFFFFF, 0.10f), 1f), b = argb(melange(c, 0, 0.15f), 1f);
        if (gauche) Pixels.penche(x0 + 1, y0 + 1, x0 + 1 + l, y0 + 2, pente, axe, a, b);
        else Pixels.penche(x1 - 1 - l, y0 + 1, x1 - 1, y0 + 2, pente, axe, a, b);
    }

    private static int melange(int a, int b, float t) {
        int r = Math.round((a >> 16 & 255) + ((b >> 16 & 255) - (a >> 16 & 255)) * t), v = Math.round((a >> 8 & 255) + ((b >> 8 & 255) - (a >> 8 & 255)) * t);
        return r << 16 | v << 8 | Math.round((a & 255) + ((b & 255) - (a & 255)) * t);
    }

    private static int argb(int rgb, float a) {
        return Math.round(a * 255) << 24 | rgb & 0xFFFFFF;
    }
}
