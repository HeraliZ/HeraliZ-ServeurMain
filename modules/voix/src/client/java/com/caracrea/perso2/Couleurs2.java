package com.caracrea.perso2;

import com.caracrea.character.Appearance;
import com.caracrea.character.Catalog;
import com.caracrea.character.Trait;

/**
 * Les couleurs de base d'un personnage (peau, iris, lèvres, cheveux, vêtements), à partir desquelles les dessins calculent toutes les autres
 * (ombres, lumières, mélanges : mêmes formules que les maquettes, {@code moteur2.py} et {@code coiffures2.py}).
 */
public final class Couleurs2 {
    /** Mêmes noms que dans generer.py (V("peau")...). L'ordre ne compte que dans cette classe. */
    private static final String[] NOMS = {"peau", "iris", "levres", "sourcils", "ch_n", "ch_o", "ch_c", "ch_l", "ch_ll", "c1", "c2", "c3", "c3b", "c4"};
    public static final int PEAU = 0, IRIS = 1, LEVRES = 2, SOURCILS = 3, CH_N = 4, CH_O = 5, CH_C = 6, CH_L = 7, CH_LL = 8, C1 = 9, C2 = 10, C3 = 11, C3B = 12, C4 = 13;
    public static final int NOMBRE = NOMS.length;

    private Couleurs2() {
    }

    static int numero(String nom) {
        for (int i = 0; i < NOMS.length; i++) {
            if (NOMS[i].equals(nom)) {
                return i;
            }
        }
        throw new IllegalArgumentException("couleur de base inconnue : " + nom);
    }

    static int rgb(float r, float g, float b) {
        return canal(r) << 16 | canal(g) << 8 | canal(b);
    }

    private static int canal(float v) {
        return Math.max(0, Math.min(255, Math.round(v)));
    }

    public static float[] de(int rgb) {
        return new float[]{rgb >> 16 & 255, rgb >> 8 & 255, rgb & 255};
    }

    /** Plus sombre, tiré vers le violet (som de moteur2.py). */
    public static float[] sombre(float[] c, float k) {
        return new float[]{c[0] * (1 - k * 0.95F), c[1] * (1 - k * 1.05F), c[2] * (1 - k * 0.82F)};
    }

    /** Plus clair, tiré vers le jaune (cla de moteur2.py). */
    public static float[] clair(float[] c, float k) {
        return new float[]{c[0] + (255 - c[0]) * k, c[1] + (255 - c[1]) * k * 0.95F, c[2] + (255 - c[2]) * k * 0.78F};
    }

    public static float[] melange(float[] a, float[] b, float k) {
        return new float[]{a[0] * (1 - k) + b[0] * k, a[1] * (1 - k) + b[1] * k, a[2] * (1 - k) + b[2] * k};
    }

    private static final float[] TERRE = {112, 96, 76};

    /**
     * Une couleur qui a vécu (28/12) : un peu passée ({@code terne} : part de gris) et tirée vers la terre ({@code terre}). Les tissus neufs
     * et vifs faisaient « dessin animé propre » ; les PNJ y passent aussi.
     */
    public static float[] vecu(float[] c, float terne, float terre) {
        float gris = c[0] * 0.30F + c[1] * 0.59F + c[2] * 0.11F;
        return melange(new float[]{c[0] + (gris - c[0]) * terne, c[1] + (gris - c[1]) * terne, c[2] + (gris - c[2]) * terne}, TERRE, terre);
    }

    /** Les couleurs de base d'un PNJ : seule sa peau compte (ses mains sont celles du joueur), ses habits ont leurs couleurs à eux. */
    public static float[][] pnj(float[] peau) {
        float[][] b = new float[NOMBRE][];
        java.util.Arrays.fill(b, new float[]{128, 128, 128});
        b[PEAU] = Atelier2.vecu ? vecu(peau, 0.07F, 0.03F) : peau;
        b[LEVRES] = melange(peau, new float[]{peau[0], peau[1] * 0.68F, peau[2] * 0.62F}, 0.6F);
        return b;
    }

    /** Les couleurs de base d'une apparence, dans l'ordre de cette classe. */
    public static float[][] bases(Appearance a) {
        float[][] b = new float[NOMBRE][];
        float[] peau = de(Catalog.swatch(a, Trait.SKIN_TONE).rgb());
        b[PEAU] = peau;
        b[IRIS] = de(Catalog.swatch(a, Trait.EYE_COLOR).rgb());
        if (a.get(Trait.LIP_COLOR) == 0) {
            // lèvres au naturel : entre l'ombre chaude de la peau et sa rougeur
            float[] ombre = {peau[0] * 0.87F, peau[1] * 0.75F, peau[2] * 0.71F};
            float[] rouge = {peau[0], peau[1] * 0.68F, peau[2] * 0.62F};
            b[LEVRES] = melange(ombre, rouge, 0.7F);
        } else {
            b[LEVRES] = de(Catalog.swatch(a, Trait.LIP_COLOR).rgb());
        }
        float[] cheveux = de(Catalog.swatch(a, Trait.HAIR_COLOR).rgb());
        float moyenne = (cheveux[0] + cheveux[1] + cheveux[2]) / 3;
        boolean noirs = moyenne < 60;
        b[SOURCILS] = sombre(cheveux, moyenne < 170 ? 0.12F : 0.42F);
        b[CH_N] = sombre(cheveux, 0.50F);
        b[CH_O] = sombre(cheveux, 0.27F);
        b[CH_C] = cheveux;
        b[CH_L] = clair(cheveux, noirs ? 0.13F : 0.22F);
        b[CH_LL] = clair(cheveux, noirs ? 0.26F : 0.44F);
        b[C1] = de(Catalog.swatch(a, Trait.SHIRT_COLOR).rgb());
        b[C2] = de(Catalog.swatch(a, Trait.SHIRT_COLOR2).rgb());
        b[C3] = de(Catalog.swatch(a, Trait.PANTS_COLOR).rgb());
        b[C3B] = sombre(b[C3], 0.45F);
        b[C4] = de(Catalog.swatch(a, Trait.SHOES_COLOR).rgb());
        if (Atelier2.vecu) {
            for (int i : new int[]{C1, C2, C3, C3B, C4}) {
                b[i] = vecu(b[i], 0.20F, 0.09F);
            }
            b[PEAU] = vecu(peau, 0.07F, 0.03F);
        }
        return b;
    }
}
