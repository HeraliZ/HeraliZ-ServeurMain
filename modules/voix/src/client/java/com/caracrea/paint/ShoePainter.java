package com.caracrea.paint;

import com.caracrea.paint.LimbPainter.Look;
import com.caracrea.paint.LimbPainter.Tissu;
import com.caracrea.paint.SkinLayout.Face;

/**
 * Les chaussures : la tige des bottes sur le bas de la jambe (mêmes lignes que sur un skin de Minecraft), et le pied et
 * la semelle du corps 3D. Mêmes modèles et mêmes couleurs qu'avant, avec de vrais lacets croisés, des coutures et la
 * brillance de chaque matière. Unités de 1/4 de carreau, comme {@link LimbPainter}.
 */
final class ShoePainter {
    private static final int LACET = Colors.rgb(228, 226, 220);
    private static final int BOUCLE = Colors.rgb(196, 176, 124);

    private ShoePainter() {
    }

    private static float pas(float a, float b, float x) {
        return FacePainter.pas(a, b, x);
    }

    private static int semelleCouleur(String shoes) {
        return switch (shoes) {
            case "sneakers" -> Colors.rgb(222, 220, 214);
            case "hiking_boots" -> Colors.rgb(92, 80, 68);
            case "dress_shoes" -> Colors.rgb(52, 40, 34);
            case "sandals" -> Colors.rgb(150, 120, 82);
            default -> Colors.rgb(38, 34, 32);
        };
    }

    private static int cuir(Look l) {
        return l.shoes.equals("dress_shoes") ? Colors.shade(l.chaussure, 0.75F) : l.chaussure;
    }

    private static boolean nu(Look l) {
        return l.shoes.equals("barefoot");
    }

    /** Ligne où commence la chaussure sur la jambe : la tige d'une botte, ou le dessus d'une chaussure basse. */
    private static float haut(Look l) {
        return switch (l.shoes) {
            case "sneakers" -> 41.4F;
            case "dress_shoes" -> 43;
            case "sandals", "barefoot" -> 48;
            default -> l.tige;
        };
    }

    /** La chaussure sur le bas d'une face de la jambe. */
    static void surJambe(Surface s, Look l, Face face) {
        if (nu(l)) {
            orteils(s, face, 43.4F, 48);
            return;
        }
        if (l.shoes.equals("sandals")) {
            sandale(s, l, face, 43, 48);
            return;
        }
        float y0 = haut(l);
        matiere(s, l, face, y0, 46.4F);
        switch (l.shoes) {
            case "boots", "hiking_boots" -> {
                if (face == Face.FRONT) {
                    lacer(s, 8, y0 + 1.6F, 43.4F, 2.9F, 1.75F, LACET, Colors.shade(cuir(l), 0.45F));
                } else if (face == Face.BACK) {
                    s.trait(8, y0 + 2, 8, 45, 0.5F, 0.74F);
                    s.trait(6.6F, y0 + 0.4F, 6.6F, y0 + 3, 0.45F, 0.78F);
                    s.trait(9.4F, y0 + 0.4F, 9.4F, y0 + 3, 0.45F, 0.78F);
                } else {
                    // quartier et contrefort surpiqués
                    float av = face == Face.RIGHT ? 1 : -1;
                    s.trait(8 + av * 3.4F, y0 + 1.6F, 8 + av * 5.0F, 45.6F, 0.45F, 0.74F);
                    s.trait(8 - av * 7.6F, 39.6F, 8 - av * 2.2F, 45.8F, 0.45F, 0.76F);
                }
                // col rembourré
                bande(s, y0, y0 + 1.7F, 0.82F);
                s.trait(0, y0 + 1.8F, 16, y0 + 1.8F, 0.45F, 0.74F);
                if (l.shoes.equals("hiking_boots")) {
                    ombrer(s, 43.4F, 46.4F, 0.76F);
                    s.trait(0, 43.4F, 16, 43.4F, 0.40F, 0.72F);
                }
            }
            case "combat_boots" -> {
                if (face == Face.FRONT) {
                    lacer(s, 8, y0 + 4.0F, 43.6F, 2.9F, 1.75F, Colors.lerp(Colors.shade(cuir(l), 1.5F), Colors.rgb(74, 72, 70), 0.55F),
                            Colors.lerp(cuir(l), BOUCLE, 0.75F));
                } else if (face == Face.BACK) {
                    s.trait(8, y0 + 3, 8, 45, 0.5F, 0.74F);
                } else {
                    float av = face == Face.RIGHT ? 1 : -1;
                    s.trait(8 + av * 3.4F, y0 + 3, 8 + av * 4.6F, 45.6F, 0.45F, 0.74F);
                    s.trait(8 - av * 7.6F, 39.6F, 8 - av * 2.2F, 45.8F, 0.45F, 0.76F);
                }
                // la bride du haut et sa boucle
                bande(s, y0 + 0.3F, y0 + 2.6F, 0.74F);
                s.trait(0, y0 + 2.8F, 16, y0 + 2.8F, 0.45F, 0.66F);
                s.trait(0, y0 + 0.7F, 16, y0 + 0.7F, 0.30F, 1.20F);
                if (face == Face.FRONT) {
                    s.trait(2.2F, y0 + 0.4F, 2.2F, y0 + 2.4F, 0.42F, BOUCLE, 0.95F, 0);
                    s.trait(4.4F, y0 + 0.4F, 4.4F, y0 + 2.4F, 0.42F, BOUCLE, 0.95F, 0);
                    s.trait(2.2F, y0 + 0.4F, 4.4F, y0 + 0.4F, 0.42F, BOUCLE, 0.95F, 0);
                    s.trait(2.2F, y0 + 2.4F, 4.4F, y0 + 2.4F, 0.42F, BOUCLE, 0.95F, 0);
                }
            }
            case "rain_boots" -> {
                bande(s, y0, y0 + 1.4F, 0.84F);
                s.trait(0, y0 + 1.5F, 16, y0 + 1.5F, 0.40F, 0.74F);
                s.trait(0, 43.8F, 16, 43.8F, 0.50F, 0.80F);
            }
            case "sneakers" -> {
                if (face == Face.FRONT) {
                    lacer(s, 8, 42.2F, 44.6F, 2.6F, 1.5F, LACET, Colors.shade(cuir(l), 0.62F));
                }
                s.trait(0, y0 + 0.3F, 16, y0 + 0.3F, 0.7F, 0.80F);
            }
            default -> s.trait(0, y0 + 0.3F, 16, y0 + 0.3F, 0.6F, 0.74F);
        }
        semelleBord(s, l, 46.4F, 48);
        if (l.usure > 0) {
            salir(s, l, y0, 48, 40);
        }
    }

    /** Le cuir, la toile ou le caoutchouc de la chaussure, éclairé comme un volume rond. */
    private static void matiere(Surface s, Look l, Face face, float y0, float y1) {
        int f = s.f;
        int rgb = cuir(l);
        boolean pluie = l.shoes.equals("rain_boots");
        boolean ville = l.shoes.equals("dress_shoes");
        boolean basket = l.shoes.equals("sneakers");
        float larg = s.w / (float) f;
        for (int py = (int) (y0 * f); py < Math.min(s.h, (int) Math.ceil(y1 * f)); py++) {
            float y = (py + 0.5F) / f;
            for (int px = 0; px < s.w; px++) {
                float x = (px + 0.5F) / f;
                float c = x / larg * 2 - 1;
                float lum = 1.03F - 0.17F * c * c * c * c - 0.10F * pas(y1 - 2.0F, y1, y);
                float gr = 1 + 0.040F * (Noise.smooth(x, y, 1.4F, l.seed + 60) - 0.5F) * 2 + 0.05F * (Noise.smooth(x, y, 5, l.seed + 61) - 0.5F) * 2;
                int i = py * s.w + px;
                LimbPainter.tisser(s, i, rgb, lum, pluie || ville ? 1 : gr, 0, Tissu.COTON, 1);
                // reflet : large et doux sur le cuir, net sur le caoutchouc et le cuir ciré
                float r = Relief.cloche((c + 0.36F) * (c + 0.36F) * (pluie ? 34 : ville ? 20 : 7));
                float k = pluie ? 0.34F : ville ? 0.26F : basket ? 0.05F : 0.10F;
                s.fondre(i, 255, 250, 240, k * r * (pluie ? 0.75F + 0.25F * pas(y0, y0 + 5, y) : 1));
                if (pluie) {
                    s.fondre(i, 255, 250, 240, 0.10F * Relief.cloche((c - 0.62F) * (c - 0.62F) * 60));
                }
            }
        }
    }

    /** Lacets croisés entre deux rangées d'œillets. */
    private static void lacer(Surface s, float x, float y0, float y1, float ecart, float pasLacet, int lacet, int oeillet) {
        // la languette, un peu en retrait
        int f = s.f;
        for (int py = (int) ((y0 - 0.8F) * f); py < Math.min(s.h, (int) ((y1 + 0.6F) * f)); py++) {
            for (int px = (int) ((x - ecart + 0.2F) * f); px < (int) ((x + ecart - 0.2F) * f); px++) {
                s.teinter(py * s.w + px, 0.80F);
            }
        }
        s.trait(x - ecart, y0 - 1, x - ecart, y1 + 0.6F, 0.40F, 0.72F);
        s.trait(x + ecart, y0 - 1, x + ecart, y1 + 0.6F, 0.40F, 0.72F);
        for (float y = y0; y <= y1; y += pasLacet) {
            float bas = Math.min(y1 + 0.3F, y + pasLacet);
            s.trait(x - ecart + 0.2F, y + 0.25F, x + ecart - 0.2F, bas + 0.25F, 0.72F, 0.70F);
            s.trait(x - ecart + 0.2F, y, x + ecart - 0.2F, bas, 0.50F, lacet, 0.95F, 0);
            s.trait(x + ecart - 0.2F, y, x - ecart + 0.2F, bas, 0.50F, lacet, 0.95F, 0);
            s.trait(x - ecart - 0.35F, y, x - ecart - 0.30F, y, 0.75F, oeillet, 0.95F, 0);
            s.trait(x + ecart + 0.30F, y, x + ecart + 0.35F, y, 0.75F, oeillet, 0.95F, 0);
        }
    }

    private static void bande(Surface s, float y0, float y1, float k) {
        ombrer(s, y0, y1, k);
    }

    private static void ombrer(Surface s, float y0, float y1, float k) {
        int f = s.f;
        for (int py = (int) (y0 * f); py < Math.min(s.h, (int) (y1 * f)); py++) {
            for (int px = 0; px < s.w; px++) {
                s.teinter(py * s.w + px, k);
            }
        }
    }

    /** La tranche de la semelle sur une bande horizontale, avec ses crans. */
    private static void semelleBord(Surface s, Look l, float y0, float y1) {
        int f = s.f;
        int rgb = semelleCouleur(l.shoes);
        boolean crans = l.shoes.endsWith("boots");
        for (int py = (int) (y0 * f); py < Math.min(s.h, (int) Math.ceil(y1 * f)); py++) {
            float y = (py + 0.5F) / f;
            for (int px = 0; px < s.w; px++) {
                float x = (px + 0.5F) / f;
                float k = 1 + 0.03F * Noise.signed(px, py, l.seed + 62);
                k *= y < y0 + 0.5F ? 0.78F : 1;
                if (crans && y > y1 - 0.8F && x - 2 * (float) Math.floor(x / 2) < 0.9F) {
                    k *= 0.72F;
                }
                s.poser(py * s.w + px, Colors.red(rgb) * k, Colors.green(rgb) * k, Colors.blue(rgb) * k);
            }
        }
        if (l.shoes.equals("sneakers")) {
            s.trait(0, y1 - 0.55F, s.w / (float) f, y1 - 0.55F, 0.35F, 0.84F);
        }
    }

    private static void salir(Surface s, Look l, float y0, float y1, float u) {
        if (l.usure < 1) {
            return;
        }
        int f = s.f;
        for (int py = (int) (y0 * f); py < Math.min(s.h, (int) Math.ceil(y1 * f)); py++) {
            float y = (py + 0.5F) / f;
            for (int px = 0; px < s.w; px++) {
                LimbPainter.salir(s, py * s.w + px, l, px, py, u + (px + 0.5F) / f, y, 0.55F + 0.45F * (y - y0) / (y1 - y0), 0);
            }
        }
    }

    // ------------------------------------------------------------------ pied nu, sandales

    private static void orteils(Surface s, Face face, float y0, float y1) {
        if (face != Face.FRONT) {
            return;
        }
        for (int i = 1; i < 5; i++) {
            float x = i == 1 ? 4.4F : 4.4F + (i - 1) * 2.9F;
            s.trait(x, y0 + 0.8F, x, y1, 0.40F, 0.78F);
        }
        s.trait(0.6F, y0, 15.4F, y0, 0.8F, 0.94F);
    }

    private static void sandale(Surface s, Look l, Face face, float y0, float y1) {
        orteils(s, face, y0, y1);
        int c = l.chaussure;
        float m = (y0 + y1) / 2 - 0.4F;
        s.trait(0, m + 0.5F, s.w / (float) s.f, m + 0.5F, 1.9F, 0.80F);
        s.trait(0, m, s.w / (float) s.f, m, 1.7F, c, 1, 0);
        s.trait(0, m - 0.6F, s.w / (float) s.f, m - 0.6F, 0.35F, 1.16F);
        if (face == Face.FRONT) {
            s.trait(8, y0 - 1.5F, 8, m, 1.5F, c, 1, 0);
        }
        semelleBord(s, l, y1 - 1.6F, y1);
    }

    /** Le dessous de la jambe : la semelle et ses crans, ou la plante du pied. */
    static void dessous(Surface s, Look l) {
        if (nu(l)) {
            int f = s.f;
            for (int py = 0, i = 0; py < s.h; py++) {
                for (int px = 0; px < s.w; px++, i++) {
                    float c = Math.abs((px + 0.5F) / f / 8 - 1);
                    l.peau.poser(s, i, 0.92F - 0.12F * c * c, 0.55F, 1 + 0.01F * Noise.signed(px, py, l.seed));
                }
            }
            return;
        }
        LimbPainter.uni(s, semelleCouleur(l.shoes), 0.88F);
        float n = s.h / (float) s.f;
        for (float y = 1; y < n; y += 2) {
            s.trait(1.4F, y, s.w / (float) s.f - 1.4F, y + 0.3F, 0.8F, 0.74F);
        }
    }

    // --------------------------------------------------------------- le pied du corps 3D

    /**
     * Une face du pied : {@code s} a la taille de la face, dessus compris (le haut de la face est alors le talon). La
     * tige et la semelle le touchent : on ne peint que la matière, le bout et les coutures.
     */
    static void pied(Surface s, Look l, Face face) {
        int f = s.f;
        float h = s.h / (float) f;
        float w = s.w / (float) f;
        if (nu(l) || l.shoes.equals("sandals")) {
            for (int py = 0, i = 0; py < s.h; py++) {
                float y = (py + 0.5F) / f;
                for (int px = 0; px < s.w; px++, i++) {
                    float c = Math.abs((px + 0.5F) / f / w * 2 - 1);
                    float lum = face == Face.BOTTOM ? 0.90F : face == Face.TOP ? 1.03F : 1.02F - 0.12F * c * c * c - 0.08F * pas(h - 1.5F, h, y);
                    l.peau.poser(s, i, lum, 0.25F, 1 + 0.01F * Noise.signed(px, py, l.seed));
                }
            }
            if (face == Face.TOP) {
                // les orteils, vus de dessus, dépassent à peine de la jambe
                for (int i = 1; i < 5; i++) {
                    float x = (i == 1 ? 0.27F : 0.27F + (i - 1) * 0.18F) * w;
                    s.trait(x, h - 3.4F, x, h, 0.40F, 0.80F);
                }
                if (!nu(l)) {
                    s.trait(0, h * 0.62F, w, h * 0.62F, 2.4F, l.chaussure, 1, 0);
                    s.trait(w / 2, h * 0.62F, w / 2, h, 1.3F, l.chaussure, 1, 0);
                }
                return;
            }
            if (nu(l)) {
                orteils(s, face, 0.3F, h);
            } else if (face != Face.BOTTOM) {
                orteils(s, face, 0.2F, h);
                s.trait(0, h * 0.40F + 0.5F, w, h * 0.40F + 0.5F, 1.7F, 0.82F);
                s.trait(0, h * 0.40F, w, h * 0.40F, 1.5F, l.chaussure, 1, 0);
            }
            return;
        }
        matiere(s, l, face, 0, h);
        if (face == Face.TOP) {
            if (l.shoes.equals("sneakers")) {
                s.trait(0, h - 1, w, h - 1, 2.2F, Colors.lerp(cuir(l), Colors.rgb(240, 238, 232), 0.55F), 1, 0);
            } else {
                s.trait(0, h - 1.8F, w, h - 1.8F, 0.40F, 0.76F);
            }
            return;
        }
        boolean devant = face == Face.FRONT;
        float av = face == Face.RIGHT ? w : 0;                 // le côté de la pointe
        float m = face == Face.RIGHT ? -1 : 1;
        switch (l.shoes) {
            case "sneakers" -> {
                int gomme = Colors.lerp(cuir(l), Colors.rgb(240, 238, 232), 0.52F);
                if (devant) {
                    // bout de caoutchouc, comme avant : clair, avec son bourrelet
                    ovale(s, w / 2, h + 0.6F, 6.6F, 2.7F, gomme);
                    s.trait(w / 2 - 3.2F, 0.4F, w / 2 - 2.6F, 2.0F, 0.45F, 0.74F);
                    s.trait(w / 2 + 3.2F, 0.4F, w / 2 + 2.6F, 2.0F, 0.45F, 0.74F);
                } else if (face == Face.BACK) {
                    s.trait(w / 2 - 2, 0, w / 2 - 2, h - 0.4F, 0.45F, 0.76F);
                    s.trait(w / 2 + 2, 0, w / 2 + 2, h - 0.4F, 0.45F, 0.76F);
                } else {
                    ovale(s, av, h + 0.5F, 2.6F, 2.5F, gomme);
                    int clair = Colors.luminance(cuir(l)) > 0.62F ? Colors.shade(cuir(l), 0.62F) : LACET;
                    s.trait(av + m * 6.6F, h - 1.0F, av + m * 9.4F, 0.6F, 0.85F, clair, 0.85F, 0);
                    s.trait(av + m * 9.0F, h - 1.0F, av + m * 11.8F, 0.6F, 0.85F, clair, 0.85F, 0);
                }
            }
            case "dress_shoes" -> {
                if (devant) {
                    s.trait(1.4F, 0.9F, w / 2, 1.7F, 0.40F, 0.62F);
                    s.trait(w / 2, 1.7F, w - 1.4F, 0.9F, 0.40F, 0.62F);
                    s.trait(w / 2 - 3, h - 1.9F, w / 2 - 0.4F, h - 1.9F, 0.8F, Colors.lighten(cuir(l), 0.45F), 0.55F, 0);
                }
            }
            case "rain_boots" -> s.trait(0, h - 1.2F, w, h - 1.2F, 0.45F, 0.80F);
            default -> {
                boolean rando = l.shoes.equals("hiking_boots");
                if (devant) {
                    // bout renforcé
                    if (rando) {
                        ovale(s, w / 2, h + 1, 7.4F, 4.4F, Colors.shade(cuir(l), 0.70F));
                    }
                    s.trait(1.0F, 1.9F, w / 2, 1.1F, 0.40F, 0.72F);
                    s.trait(w / 2, 1.1F, w - 1.0F, 1.9F, 0.40F, 0.72F);
                } else if (face != Face.BACK) {
                    s.trait(av + m * 5.4F, 0, av + m * 4.2F, h, 0.45F, 0.74F);
                    s.trait(av + m * 12.6F, 0, av + m * 11.0F, h, 0.45F, 0.76F);
                }
                if (rando) {
                    s.trait(0, h - 0.5F, w, h - 0.5F, 0.9F, 0.76F);
                }
            }
        }
        s.trait(0, h - 0.15F, w, h - 0.15F, 0.5F, 0.74F);
        if (l.usure > 1) {
            salir(s, l, 0, h, 60);
        }
    }

    private static void ovale(Surface s, float cx, float cy, float rx, float ry, int rgb) {
        int f = s.f;
        for (int py = 0, i = 0; py < s.h; py++) {
            for (int px = 0; px < s.w; px++, i++) {
                float dx = ((px + 0.5F) / f - cx) / rx;
                float dy = ((py + 0.5F) / f - cy) / ry;
                float d = (float) Math.sqrt(dx * dx + dy * dy);
                s.teinter(i, 1 - 0.28F * pas(1.16F, 1.0F, d) * pas(0.94F, 1.0F, d));
                float k = pas(1.02F, 0.92F, d);
                if (k > 0) {
                    float v = 1.02F - 0.10F * dx * dx;
                    s.fondre(i, Colors.red(rgb) * v, Colors.green(rgb) * v, Colors.blue(rgb) * v, k);
                }
            }
        }
    }

    /** Une face de la semelle du corps 3D. */
    static void semelle(Surface s, Look l, Face face) {
        if (face == Face.BOTTOM) {
            dessous(s, l);
        } else if (face == Face.TOP) {
            LimbPainter.uni(s, semelleCouleur(l.shoes), 0.92F);
        } else {
            semelleBord(s, l, 0, s.h / (float) s.f);
        }
        if (l.usure > 1) {
            salir(s, l, 0, s.h / (float) s.f, 80);
        }
    }
}
