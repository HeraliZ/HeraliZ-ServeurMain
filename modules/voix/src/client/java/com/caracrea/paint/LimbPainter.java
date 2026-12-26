package com.caracrea.paint;

import com.caracrea.character.Appearance;
import com.caracrea.character.Catalog;
import com.caracrea.character.Scar;
import com.caracrea.character.Trait;
import com.caracrea.model.CharacterModelSpec;
import com.caracrea.paint.FacePainter.Peau;
import com.caracrea.paint.SkinLayout.Face;
import com.caracrea.paint.SkinLayout.Part;

import java.util.List;

/**
 * Le torse, les bras et les jambes, dépliés comme un skin de Minecraft : la peau (muscles, mains, genoux) et les
 * vêtements par-dessus. Mêmes motifs et mêmes couleurs qu'avant ; chaque tissu a en plus ses plis (modelés en relief,
 * comme le visage), son grain et ses coutures. Le même programme peint le corps en haute définition et la peau de
 * Minecraft (vue à la première personne, corps au sol, personnages) : ils vont toujours ensemble.
 *
 * <p>Repère : unités de 1/4 de carreau (torse 32 x 48, bras et jambes 16 x 48).
 */
final class LimbPainter {
    private LimbPainter() {
    }

    enum Tissu { COTON, MAILLE, MOLLETON, CUIR, POPELINE, DENIM, TOILE, LAINE, SPORT }

    /** Le personnage vu par le peintre du corps. */
    static final class Look {
        final Appearance a;
        final Peau peau;
        final int skin;
        final long seed;
        final String shirt;
        final String pants;
        final String shoes;
        final int haut;
        final int haut2;
        final int bas;
        final int chaussure;
        final int usure;
        /** Bas de la manche, haut des bottes, bas de la jambe du pantalon, en unités du peintre. */
        final float manche;
        final float tige;
        final float jambe;
        final Tissu tissuHaut;
        final Tissu tissuBas;

        Look(Appearance a) {
            this.a = a;
            this.skin = BodyPainter.skinColor(a);
            this.peau = new Peau(skin);
            this.seed = a.seed(Trait.SHIRT_STYLE, Trait.PANTS_STYLE, Trait.SHOES_STYLE, Trait.WEAR) + 300;
            this.shirt = Catalog.optionId(a, Trait.SHIRT_STYLE);
            this.pants = Catalog.optionId(a, Trait.PANTS_STYLE);
            this.shoes = Catalog.optionId(a, Trait.SHOES_STYLE);
            this.haut = Catalog.swatch(a, Trait.SHIRT_COLOR).argb();
            this.haut2 = Catalog.swatch(a, Trait.SHIRT_COLOR2).argb();
            this.bas = Catalog.swatch(a, Trait.PANTS_COLOR).argb();
            this.chaussure = Catalog.swatch(a, Trait.SHOES_COLOR).argb();
            this.usure = a.get(Trait.WEAR);
            this.manche = CharacterModelSpec.sleeve(shirt) * 4;
            this.tige = CharacterModelSpec.bootTop(shoes) * 4;
            this.jambe = switch (pants) {
                case "shorts" -> 24;
                case "skirt" -> 20;
                case "joggers", "track" -> 45;
                default -> 48;
            };
            this.tissuHaut = switch (shirt) {
                case "sweater" -> Tissu.MAILLE;
                case "hoodie" -> Tissu.MOLLETON;
                case "jacket" -> Tissu.CUIR;
                case "dress_shirt", "flannel" -> Tissu.POPELINE;
                default -> Tissu.COTON;
            };
            this.tissuBas = switch (pants) {
                case "jeans", "ripped_jeans" -> Tissu.DENIM;
                case "trousers" -> Tissu.LAINE;
                case "joggers" -> Tissu.MOLLETON;
                case "track", "leggings" -> Tissu.SPORT;
                default -> Tissu.TOILE;
            };
        }
    }

    private static float pas(float a, float b, float x) {
        return FacePainter.pas(a, b, x);
    }

    /** Une face d'un membre, à {@code f} points par unité. */
    static Surface face(Look l, Part part, Face face, int f) {
        if (part == Part.BODY) {
            return torse(l, face, f);
        }
        return part.isArm() ? bras(l, part, face, f) : jambe(l, part, face, f);
    }

    // ------------------------------------------------------------------ tissus

    /** Couleur du haut en un point ({@code u} : abscisse continue autour du corps), avant la lumière. */
    static int motif(Look l, boolean manche, float u, float y) {
        switch (l.shirt) {
            case "camo" -> {
                return camo(l.haut, l.haut2, u, y, l.seed);
            }
            case "flannel" -> {
                return carreaux(l.haut, l.haut2, u, y);
            }
            case "striped" -> {
                float p = y / 6.4F - (float) Math.floor(y / 6.4F);
                return Colors.lerp(l.haut, l.haut2, 0.9F * pas(0.47F, 0.53F, p) * pas(1.0F, 0.95F, p));
            }
            case "jacket" -> {
                return manche ? l.haut : l.haut2;
            }
            default -> {
                return l.haut;
            }
        }
    }

    /** Les quatre tons du camouflage d'origine, aux bords lissés. */
    private static int camo(int base, int alt, float u, float y, long seed) {
        float n1 = Noise.fbm(u, y, 6.5F, seed + 2);
        int c = base;
        if (n1 > 0.38F && n1 < 0.65F) {
            c = Colors.lerp(base, alt, pas(0.565F, 0.595F, Noise.smooth(u, y, 3.8F, seed + 3)));
        }
        if (n1 < 0.42F) {
            c = Colors.lerp(Colors.shade(base, 0.62F), c, pas(0.388F, 0.412F, n1));
        } else if (n1 > 0.61F) {
            c = Colors.lerp(c, Colors.lighten(base, 0.22F), pas(0.618F, 0.642F, n1));
        }
        return c;
    }

    /** Les carreaux d'origine (bandes de 3 tous les 9, filet clair), aux bords lissés. */
    static int carreaux(int c, int second, float u, float y) {
        float a = u - 9 * (float) Math.floor(u / 9);
        float b = y - 9 * (float) Math.floor(y / 9);
        float v = pas(-0.25F, 0.25F, a) * pas(3.25F, 2.75F, a) + pas(8.75F, 9.25F, a);
        float h = pas(-0.25F, 0.25F, b) * pas(3.25F, 2.75F, b) + pas(8.75F, 9.25F, b);
        int r = Colors.lerp(c, second, 0.55F * Math.max(v, h) + 0.30F * v * h);
        float filet = Math.max(pas(0.75F, 0.35F, Math.abs(a - 6.5F)), pas(0.75F, 0.35F, Math.abs(b - 6.5F)));
        return Colors.lerp(r, Colors.rgb(230, 226, 214), 0.24F * filet);
    }

    /** Le grain d'un tissu : multiplie la couleur. */
    static float grain(Tissu t, int px, int py, float x, float y, long seed) {
        switch (t) {
            case MAILLE -> {
                // côtes verticales tricotées en V
                float c = x - (float) Math.floor(x);
                float v = y * 1.0F + Math.abs(c - 0.5F) * 1.1F;
                float m = v - (float) Math.floor(v);
                return 0.985F + 0.055F * pas(0.0F, 0.45F, m) * pas(1.05F, 0.55F, m) - (c < 0.18F ? 0.045F : 0) + 0.012F * Noise.signed(px, py, seed);
            }
            case MOLLETON -> {
                return 1 + 0.024F * (Noise.smooth(x, y, 1.6F, seed) - 0.5F) * 2 + 0.014F * Noise.signed(px, py, seed + 1);
            }
            case CUIR -> {
                return 1 + 0.045F * (Noise.smooth(x, y, 1.1F, seed) - 0.5F) * 2 + 0.040F * (Noise.smooth(x, y, 6, seed + 1) - 0.5F) * 2;
            }
            case DENIM -> {
                // sergé : diagonales fines, et des fils verticaux un peu irréguliers
                float fil = Noise.smooth(x * 2.6F, y * 0.16F, 1, seed) - 0.5F;
                return 1 + (Math.floorMod(px + py, 3) == 0 ? -0.026F : 0.013F) + 0.065F * fil + 0.012F * Noise.signed(px, py, seed + 1);
            }
            case TOILE -> {
                return 1 + ((px + py & 1) == 0 ? 0.010F : -0.010F) + 0.030F * (Noise.smooth(x, y, 5, seed) - 0.5F) * 2 + 0.010F * Noise.signed(px, py, seed + 1);
            }
            case SPORT -> {
                return 1 + 0.010F * Noise.signed(px, py, seed);
            }
            default -> {
                return 1 + 0.022F * (Noise.smooth(x, y, 4, seed) - 0.5F) * 2 + 0.012F * Noise.signed(px, py, seed + 1);
            }
        }
    }

    /** Pose le tissu éclairé : ombres un peu froides, arêtes un peu délavées (jean) ou luisantes (veste, sport). */
    static void tisser(Surface s, int i, int rgb, float lum, float grain, float arete, Tissu t, float couvre) {
        float d = lum < 1 ? 1 - lum : 0;
        float haut = lum > 1 ? lum - 1 : 0;
        float r = Colors.red(rgb) * grain * (lum - 0.02F * d);
        float g = Colors.green(rgb) * grain * lum;
        float b = Colors.blue(rgb) * grain * (lum + 0.10F * d);
        float blanc = haut * 0.50F;
        if (t == Tissu.DENIM) {
            // le jean s'use sur les arêtes : plus clair, moins bleu
            float us = Math.max(0, Math.min(0.30F, arete * 0.42F));
            r += (206 - r) * us;
            g += (214 - g) * us;
            b += (222 - b) * us;
        } else if (t == Tissu.CUIR) {
            float l = Math.max(0, Math.min(0.40F, haut * 1.7F + Math.max(0, arete - 0.10F) * 0.45F));
            r += (238 - r) * l * 0.42F;
            g += (226 - g) * l * 0.40F;
            b += (210 - b) * l * 0.38F;
            blanc = 0;
        } else if (t == Tissu.SPORT) {
            blanc = haut * 1.2F + Math.max(0, arete) * 0.08F;
        }
        if (blanc > 0) {
            float w = Math.min(0.35F, blanc);
            r += (255 - r) * w;
            g += (252 - g) * w;
            b += (246 - b) * w;
        }
        s.fondre(i, r, g, b, couvre);
    }

    // ------------------------------------------------------------------- torse

    /** Part du torse couverte par le haut (1), ou la peau dessous (0). */
    private static float couvre(Look l, Face face, float x, float y) {
        float c = Math.abs(x - 16);
        boolean dos = face == Face.BACK;
        if (face == Face.RIGHT || face == Face.LEFT) {
            return l.shirt.equals("tank_top") ? pas(11.4F, 12.2F, y - 0.05F * (x - 8) * (x - 8)) : 1;
        }
        if (y > 14) {
            return 1;
        }
        switch (l.shirt) {
            case "tank_top" -> {
                float col = dos ? 3.6F : 5.2F;
                float encolure = c < 5.6F ? col * (float) Math.sqrt(Math.max(0, 1 - c * c / 31.4F)) : 0;
                float t = y / 12;
                float emmanchure = y < 12 ? 9.8F + 6.4F * t * t * t : 17;
                return pas(encolure - 0.3F, encolure + 0.4F, y + (c > 5.4F ? 9 : 0)) * pas(emmanchure + 0.3F, emmanchure - 0.4F, c);
            }
            case "vneck" -> {
                float v = dos ? 1.0F * (1 - c * c / 22) : 7.8F - c * 1.50F;
                return c < 5.2F ? pas(v - 0.3F, v + 0.4F, y) : 1;
            }
            case "polo", "dress_shirt", "flannel", "henley", "jacket" -> {
                float rond = c < 4.8F ? (dos ? 0.8F : 1.6F) * (1 - c * c / 23) : 0;
                float v = dos ? 0 : 4.2F * (1 - c / 2.0F);
                return pas(Math.max(rond, v) - 0.3F, Math.max(rond, v) + 0.4F, y);
            }
            default -> {
                float rond = c < 5.0F ? (dos ? 1.0F : 2.5F) * (float) Math.sqrt(Math.max(0, 1 - c * c / 25)) : 0;
                return pas(rond - 0.3F, rond + 0.4F, y);
            }
        }
    }

    /** Ampleur des plis du haut (discrets : on doit reconnaître le vêtement au premier regard). */
    private static float ampleur(Look l) {
        return switch (l.shirt) {
            case "tank_top" -> 0.42F;
            case "sweater" -> 0.75F;
            case "hoodie" -> 0.85F;
            case "jacket" -> 0.90F;
            case "dress_shirt" -> 0.62F;
            default -> 0.68F;
        };
    }

    private static float jet(long seed, int k) {
        return Noise.signed(k, 5, seed);
    }

    /** Les plis d'un haut porté : tirés depuis les aisselles, tombant sur la poitrine, ramassés à la taille. */
    private static void plisTorse(Relief z, Look l, Face face) {
        float a = ampleur(l);
        long s = l.seed + 40 + face.ordinal();
        float g = l.shirt.equals("hoodie") || l.shirt.equals("sweater") ? 1.35F : 1;
        if (face == Face.FRONT) {
            z.paire(7.4F, 13.5F, 5.6F, 4.4F, 0.95F);                                  // pectoraux
            z.pli(16, 7, 16.2F, 14, 16, 21, 1.7F, -0.34F);
            z.bosse(16, 32, 9, 7, 0.50F);                                             // ventre
            for (int c = 0; c < 2; c++) {
                float m = c == 0 ? 1 : -1;
                float o = 16 - m * 16;
                int k = c * 20;
                z.pli(o + m * 0.6F, 8, o + m * 5.5F, 11 + jet(s, k), o + m * (10.5F + jet(s, k + 1)), 17.5F + 2 * jet(s, k + 2), 0.95F * g, -0.95F * a);
                z.pli(o + m * 0.4F, 10.6F, o + m * 4.6F, 13.6F + jet(s, k), o + m * 9.6F, 21 + 2 * jet(s, k + 3), 0.90F * g, 0.55F * a);
                z.pli(o + m * 0.4F, 13.5F, o + m * 4.2F, 18 + jet(s, k + 4), o + m * 7.6F, 26 + 2 * jet(s, k + 5), 0.90F * g, -0.72F * a);
                z.pli(o + m * 1.2F, 35 + jet(s, k + 6), o + m * 6, 38 + jet(s, k + 7), o + m * (13 + 2 * jet(s, k + 8)), 36.5F + jet(s, k + 9), 0.95F * g, -0.85F * a);
                z.pli(o + m * 0.6F, 38.2F + jet(s, k + 6), o + m * 8, 41.4F, o + m * 15.5F, 39.6F + jet(s, k + 10), 1.0F * g, 0.70F * a);
                z.pli(o + m * (8.6F + jet(s, k + 13)), 21, o + m * (7.2F + jet(s, k + 14)), 29, o + m * (9.4F + jet(s, k + 15)), 37, 1.35F * g, -0.42F * a);
            }
        } else if (face == Face.BACK) {
            z.paire(7.2F, 12.5F, 5.0F, 5.0F, 0.85F);                                  // omoplates
            z.pli(16, 3, 16.2F, 22, 16, 42, 1.7F, -0.42F);
            for (int c = 0; c < 2; c++) {
                float m = c == 0 ? 1 : -1;
                float o = 16 - m * 16;
                int k = c * 20;
                z.pli(o + m * 0.6F, 9, o + m * 6, 14.5F + jet(s, k), o + m * 11, 24 + 2 * jet(s, k + 1), 1.0F * g, -0.85F * a);
                z.pli(o + m * 0.8F, 13.5F, o + m * 5.4F, 20 + jet(s, k + 2), o + m * 8.4F, 29 + 2 * jet(s, k + 3), 0.95F * g, 0.50F * a);
                z.pli(o + m * 0.8F, 36 + jet(s, k + 4), o + m * 7, 39.4F, o + m * 15, 38 + jet(s, k + 5), 1.0F * g, -0.90F * a);
                z.pli(o + m * 2, 31 + jet(s, k + 8), o + m * 7, 33.4F, o + m * 12, 32 + jet(s, k + 9), 0.95F * g, -0.50F * a);
            }
        } else {
            z.bosse(8, 14, 6, 6, 0.6F);
            z.pli(1.5F, 7.5F, 6, 13, 13, 19 + jet(s, 1), 1.0F * g, -0.85F * a);
            z.pli(0.8F, 14, 5, 20, 12.5F, 27 + jet(s, 2), 1.0F * g, -0.60F * a);
            z.pli(0.5F, 37 + jet(s, 3), 8, 40.6F, 15.5F, 37.6F + jet(s, 4), 0.95F * g, -0.90F * a);
            z.pli(2, 30, 8, 33 + jet(s, 6), 14, 30.6F, 1.0F * g, -0.50F * a);
        }
    }

    private static final float CONTRASTE = 0.34F;

    private static Surface torse(Look l, Face face, int f) {
        boolean plat = face == Face.TOP || face == Face.BOTTOM;
        boolean cote = face == Face.RIGHT || face == Face.LEFT;
        Surface s = new Surface((cote ? 16 : 32) * f, (plat ? 16 : 48) * f, f);
        if (plat) {
            // la tête couvre le dessus du torse, les jambes le dessous : un aplat suffit
            uni(s, face == Face.TOP ? l.haut : l.bas, face == Face.TOP ? 0.90F : 0.62F);
            return s;
        }
        // la peau, là où elle peut se voir
        peauTorse(s, l, face, l.shirt.equals("tank_top") ? 20 : 10);
        float larg = s.w / (float) f;
        Relief z = new Relief(s.w, s.h, f);
        z.ajouter((x, y) -> {
            float c = Math.abs(x / larg * 2 - 1);
            float epaule = Math.max(0, (2.6F - y) / 2.6F);
            return -1.6F * c * c * c * c * c - 1.2F * epaule * epaule;
        });
        plisTorse(z, l, face);
        float[] lum = z.lumiere(CONTRASTE, 0.16F, 1.8F);
        float u0 = switch (face) {
            case RIGHT -> 0;
            case FRONT -> 16;
            case LEFT -> 48;
            default -> 64;
        };
        boolean veste = l.shirt.equals("jacket");
        boolean raye = l.shirt.equals("striped");
        boolean uni = !raye && !l.shirt.equals("camo") && !l.shirt.equals("flannel");
        for (int py = 0, i = 0; py < s.h; py++) {
            float y = (py + 0.5F) / f;
            float haut = (1.03F - 0.05F * y / 48) * (cote ? 1 - 0.20F * pas(14, 2, y) : 1);
            for (int px = 0; px < s.w; px++, i++) {
                float x = (px + 0.5F) / f;
                float k = couvre(l, face, x, y);
                if (k <= 0) {
                    continue;
                }
                float h = z.aretes[i];
                float v = lum[i] * haut;
                if (!cote && y < 3.4F) {
                    v *= 1 - 0.22F * pas(3.4F, 0, y) * pas(12.5F, 6, Math.abs(x - 16));   // sous le menton
                }
                float gr = grain(l.tissuHaut, px, py, x, y, l.seed);
                if (veste && face == Face.FRONT) {
                    // veste ouverte sur un t-shirt, comme avant
                    float ouvert = 5.2F - 0.050F * Math.min(y, 40);
                    float c = Math.abs(x - 16);
                    float pan = pas(ouvert - 0.3F, ouvert + 0.3F, c);
                    if (pan < 1) {
                        float o = v * (1 - 0.34F * pas(2.4F, 0, ouvert - c));
                        tisser(s, i, l.haut2, o, grain(Tissu.COTON, px, py, x, y, l.seed), 0, Tissu.COTON, k);
                    }
                    if (pan > 0) {
                        tisser(s, i, l.haut, v, gr, h, l.tissuHaut, pan);
                    }
                    continue;
                }
                int rgb = uni ? l.haut : motif(l, false, u0 + x, y + (raye ? 0.5F * h : 0));
                tisser(s, i, rgb, v, gr, h, l.tissuHaut, k);
            }
        }
        detailsTorse(s, l, face);
        if (ceinture(l)) {
            ceinture(s, l, face, 42.2F, 46.6F);
            // sous la ceinture, le haut du pantalon
            for (int i = Math.round(46.6F * f) * s.w; i < s.r.length; i++) {
                s.poser(i, Colors.red(l.bas) * 0.90F, Colors.green(l.bas) * 0.90F, Colors.blue(l.bas) * 0.90F);
            }
        }
        if (l.usure > 0) {
            for (int py = 0, i = 0; py < s.h; py++) {
                float y = (py + 0.5F) / f;
                for (int px = 0; px < s.w; px++, i++) {
                    float x = (px + 0.5F) / f;
                    if (couvre(l, face, x, y) > 0.5F) {
                        salir(s, i, l, px, py, u0 + x, y, 0.30F + 0.30F * y / 48, z.aretes[i]);
                    }
                }
            }
        }
        return s;
    }

    static void uni(Surface s, int rgb, float k) {
        for (int i = 0; i < s.r.length; i++) {
            s.poser(i, Colors.red(rgb) * k, Colors.green(rgb) * k, Colors.blue(rgb) * k);
        }
    }

    private static float grainPeau(Look l, int px, int py, float x, float y) {
        return 1 + 0.018F * (Noise.smooth(x, y, 3.2F, l.seed + 9) - 0.5F) * 2 + 0.008F * Noise.signed(px, py, l.seed + 8);
    }

    private static void peauTorse(Surface s, Look l, Face face, float bas) {
        int f = s.f;
        int n = Math.min(s.h, Math.round(bas * f));
        Relief z = new Relief(s.w, n, f);
        float larg = s.w / (float) f;
        z.ajouter((x, y) -> {
            float c = Math.abs(x / larg * 2 - 1);
            return -1.8F * c * c * c * c;
        });
        if (face == Face.FRONT) {
            z.pli(3.5F, 4.6F, 9, 3.6F, 14.4F, 5.4F, 0.62F, 0.42F);                    // clavicules
            z.pli(17.6F, 5.4F, 23, 3.6F, 28.5F, 4.6F, 0.62F, 0.42F);
            z.bosse(16, 3.4F, 1.5F, 1.3F, -0.50F);                                    // creux du cou
            z.paire(7.2F, 13.5F, 5.4F, 4.0F, 1.1F);
            z.pli(16, 7, 16, 14, 16, 22, 1.0F, -0.45F);
        } else if (face == Face.BACK) {
            z.pli(16, 0, 16, 10, 16, 24, 1.1F, -0.45F);
            z.paire(7, 10, 5, 5, 0.9F);
        }
        float[] lum = z.lumiere(0.30F, 0.12F, 1.8F);
        for (int py = 0, i = 0; py < n; py++) {
            float y = (py + 0.5F) / f;
            for (int px = 0; px < s.w; px++, i++) {
                float x = (px + 0.5F) / f;
                float v = lum[i];
                if (face == Face.FRONT || face == Face.BACK) {
                    v *= 1 - 0.28F * pas(5.0F, 0, y) * pas(13, 5, Math.abs(x - 16));       // l'ombre du menton
                } else {
                    v *= 1 - 0.18F * pas(14, 2, y);
                }
                l.peau.poser(s, i, v, 0.05F, grainPeau(l, px, py, x, y));
            }
        }
        cicatrices(s, l, Part.BODY, face, 0, n);
    }

    /** Les cicatrices posées par le joueur sur la peau nue d'un membre (devant et derrière). */
    private static void cicatrices(Surface s, Look l, Part part, Face face, int y0, int y1) {
        if (face != Face.FRONT && face != Face.BACK) {
            return;
        }
        List<ScarPainter.Line> lignes = ScarPainter.lines(l.a);
        if (lignes.isEmpty()) {
            return;
        }
        boolean dos = face == Face.BACK;
        Scar.Part os = Scar.Part.valueOf(part.name());
        float[] cube = Scar.cube(os, l.a.bodyType());
        for (int py = y0; py < y1; py++) {
            float by = cube[1] + (py + 0.5F) / s.f / 4;
            for (int px = 0; px < s.w; px++) {
                float t = (px + 0.5F) / s.w * cube[3];
                int i = py * s.w + px;
                int avant = s.argb(i);
                int apres = ScarPainter.apply(avant, l.skin, lignes, os, dos, dos ? cube[0] + cube[3] - t : cube[0] + t, by);
                if (apres != avant) {
                    s.poser(i, Colors.red(apres), Colors.green(apres), Colors.blue(apres));
                }
            }
        }
    }

    static final int BOUTON = Colors.rgb(232, 228, 216);
    static final int METAL = Colors.rgb(178, 174, 164);

    /** Encolure, boutonnière, poches, coutures et bord du bas. */
    private static void detailsTorse(Surface s, Look l, Face face) {
        int f = s.f;
        boolean devant = face == Face.FRONT;
        boolean dos = face == Face.BACK;
        String id = l.shirt;
        // couture de côté, couture d'épaule
        if (!devant && !dos) {
            s.trait(8, 12, 8, 44, 0.35F, 0.88F);
        } else if (!id.equals("tank_top")) {
            s.trait(0, 1.2F, 32, 1.2F, 0.35F, 0.90F);
        }
        // bord du bas (sous la ceinture le plus souvent)
        if (id.equals("sweater") || id.equals("hoodie")) {
            cotes(s, 0, 44.6F, s.w / (float) f, 48, true);
        } else {
            s.trait(0, 46.6F, 32, 46.6F, 0.4F, 0.82F);
        }
        if (!devant && !dos) {
            return;
        }
        switch (id) {
            case "tshirt", "striped", "camo", "long_sleeve", "sweater", "hoodie" ->
                    arc(s, 5.0F, dos ? 1.0F : 2.5F, id.equals("sweater") || id.equals("hoodie") ? 1.6F : 1.1F);
            case "vneck" -> {
                if (devant) {
                    s.trait(10.9F, 0.2F, 16, 8.5F, 0.9F, 1.06F);
                    s.trait(21.1F, 0.2F, 16, 8.5F, 0.9F, 1.06F);
                    s.trait(10.2F, 0.4F, 16, 9.7F, 0.35F, 0.80F);
                    s.trait(21.8F, 0.4F, 16, 9.7F, 0.35F, 0.80F);
                } else {
                    arc(s, 5.2F, 1.0F, 1.1F);
                }
            }
            case "henley" -> {
                arc(s, 4.8F, dos ? 0.8F : 1.6F, 1.1F);
                if (devant) {
                    patte(s, 1.7F, 4.0F, 13.4F);
                    boutons(s, 5.6F, 3.4F, 3, BOUTON);
                }
            }
            case "polo" -> {
                if (devant) {
                    patte(s, 1.7F, 4.0F, 12.0F);
                    boutons(s, 6.0F, 3.6F, 2, BOUTON);
                }
                col(s, l, dos);
            }
            case "dress_shirt", "flannel" -> {
                if (devant) {
                    patte(s, 1.8F, 3.4F, 48);
                    boutons(s, 6.0F, 6.8F, 6, BOUTON);
                    poche(s, 20.4F, 11.4F, 6.8F, 7.6F);
                } else {
                    s.trait(0, 7.2F, 32, 7.2F, 0.35F, 0.84F);                     // empiècement
                }
                col(s, l, dos);
            }
            case "jacket" -> veste(s, devant);
            case "tank_top" -> {
                for (int py = 0, i = 0; py < Math.min(s.h, 14 * f); py++) {
                    float y = (py + 0.5F) / f;
                    for (int px = 0; px < s.w; px++, i++) {
                        float x = (px + 0.5F) / f;
                        // liseré : là où la couverture change vite
                        if (couvre(l, face, x, y) > 0.55F && Math.min(Math.min(couvre(l, face, x - 0.8F, y), couvre(l, face, x + 0.8F, y)),
                                couvre(l, face, x, y - 0.8F)) < 0.5F) {
                            s.teinter(i, 0.88F);
                        }
                    }
                }
            }
            default -> {
            }
        }
        if (id.equals("hoodie") && devant) {
            int cordon = Colors.lighten(l.haut, 0.42F);
            for (int c = 0; c < 2; c++) {
                float x = c == 0 ? 13.0F : 19.0F;
                float fin = c == 0 ? 13.0F : 12.2F;
                s.trait(x + 0.35F, 2.6F, x + 0.45F, fin, 0.75F, 0.72F);
                s.trait(x, 2.4F, x + 0.1F, fin - 0.4F, 0.62F, cordon, 0.96F, 0);
                s.trait(x + 0.1F, fin - 1.1F, x + 0.12F, fin + 0.4F, 0.80F, Colors.rgb(205, 205, 200), 0.92F, 0);
            }
            pocheVentrale(s, 4.8F, 28, 22.4F, 12);
        }
    }

    /** La poche ventrale du sweat, dessinée dans un cadre (le torse d'un skin, ou la poche en volume du corps 3D). */
    static void pocheVentrale(Surface s, float x, float y, float w, float h) {
        s.trait(x, y, x + w, y, 0.55F, 0.74F);
        s.trait(x, y + h, x + w, y + h, 0.55F, 0.76F);
        for (int c = 0; c < 2; c++) {
            float o = c == 0 ? x : x + w;
            float m = c == 0 ? 1 : -1;
            // l'entrée des mains, en biais
            s.trait(o + m * 3.4F, y + 0.4F, o + m * 0.5F, y + h * 0.62F, 0.95F, 0.64F);
            s.trait(o + m * 4.1F, y + 0.5F, o + m * 1.1F, y + h * 0.66F, 0.35F, 1.10F);
            s.trait(o + m * 0.3F, y + h * 0.62F, o + m * 0.3F, y + h, 0.45F, 0.76F);
        }
    }

    private static final int CUIR_CEINTURE = Colors.rgb(58, 40, 26);
    private static final int BOUCLE = Colors.rgb(196, 176, 124);

    static boolean ceinture(Look l) {
        return switch (l.pants) {
            case "jeans", "cargo", "trousers", "ripped_jeans", "shorts" -> true;
            default -> false;
        };
    }

    /** La ceinture entre deux lignes d'une face : cuir surpiqué, passants du pantalon, boucle devant. */
    static void ceinture(Surface s, Look l, Face face, float y0, float y1) {
        int f = s.f;
        float larg = s.w / (float) f;
        for (int py = Math.round(y0 * f); py < Math.min(s.h, Math.round(y1 * f)); py++) {
            float y = (py + 0.5F) / f;
            float v = (y - y0) / (y1 - y0);
            float bombe = 1.10F - 0.34F * (v - 0.35F) * (v - 0.35F) * 4 * 0.5F;
            for (int px = 0; px < s.w; px++) {
                float x = (px + 0.5F) / f;
                float c = x / larg * 2 - 1;
                float k = bombe * (1 - 0.12F * c * c * c * c) * (1 + 0.05F * (Noise.smooth(x, y, 1.6F, l.seed + 12) - 0.5F) * 2);
                s.poser(py * s.w + px, Colors.red(CUIR_CEINTURE) * k, Colors.green(CUIR_CEINTURE) * k, Colors.blue(CUIR_CEINTURE) * k);
            }
        }
        s.trait(0, y0 + 0.75F, larg, y0 + 0.75F, 0.28F, Colors.rgb(118, 88, 60), 0.60F, 0.9F);
        s.trait(0, y1 - 0.75F, larg, y1 - 0.75F, 0.28F, Colors.rgb(118, 88, 60), 0.60F, 0.9F);
        s.trait(0, y1 - 0.1F, larg, y1 - 0.1F, 0.45F, 0.66F);
        // passants
        float milieu = larg / 2;
        for (float d = face == Face.FRONT ? 8.2F : face == Face.BACK ? 0 : 0; d < milieu; d += 7.2F) {
            for (int c = 0; c < (d == 0 ? 1 : 2); c++) {
                float x = milieu + (c == 0 ? d : -d);
                s.trait(x + 0.35F, y0, x + 0.35F, y1, 1.4F, 0.66F);
                s.trait(x, y0 - 0.2F, x, y1 + 0.2F, 1.15F, Colors.shade(l.bas, 0.86F), 1, 0);
            }
        }
        if (face == Face.FRONT) {
            // la boucle : un cadre de laiton, l'ardillon
            float h = y1 - y0;
            s.trait(milieu, y0 + h / 2 + 0.35F, milieu + 0.01F, y0 + h / 2 + 0.35F, h + 0.6F, 0.70F);
            float a = 2.6F;
            float b0 = y0 + 0.35F;
            float b1 = y1 - 0.35F;
            s.trait(milieu - a, b0, milieu + a, b0, 0.75F, BOUCLE, 1, 0);
            s.trait(milieu - a, b1, milieu + a, b1, 0.75F, Colors.shade(BOUCLE, 0.80F), 1, 0);
            s.trait(milieu - a, b0, milieu - a, b1, 0.75F, BOUCLE, 1, 0);
            s.trait(milieu + a, b0, milieu + a, b1, 0.75F, Colors.shade(BOUCLE, 0.82F), 1, 0);
            s.trait(milieu - 0.4F, (b0 + b1) / 2, milieu + a - 0.3F, (b0 + b1) / 2, 0.55F, Colors.shade(BOUCLE, 0.92F), 1, 0);
            s.trait(milieu - a, b0 - 0.05F, milieu + a, b0 - 0.05F, 0.25F, Colors.rgb(255, 246, 214), 0.65F, 0);
        }
    }

    private static void boutons(Surface s, float y, float ecart, int n, int rgb) {
        for (int i = 0; i < n; i++) {
            s.bouton(16, y + ecart * i, 0.52F, rgb);
        }
    }

    /** Le bord-côte arrondi d'une encolure : une bande un peu plus claire, son ombre dessous. */
    private static void arc(Surface s, float demi, float prof, float ep) {
        int f = s.f;
        float r = demi + ep;
        for (int py = 0; py < Math.min(s.h, (int) ((prof + ep + 2) * f)); py++) {
            float y = (py + 0.5F) / f;
            for (int px = 0; px < s.w; px++) {
                float x = (px + 0.5F) / f - 16;
                float c = Math.abs(x);
                if (c > r + 0.8F) {
                    continue;
                }
                float y0 = c < demi ? prof * (float) Math.sqrt(Math.max(0, 1 - c * c / (demi * demi))) : 0;
                float y1 = c < r ? (prof + ep) * (float) Math.sqrt(Math.max(0, 1 - c * c / (r * r))) : 0;
                int i = py * s.w + px;
                if (y > y0 && y < y1) {
                    s.teinter(i, 1.05F + 0.035F * (float) Math.sin(Math.atan2(y, x) * 26));
                }
                s.teinter(i, 1 - 0.22F * pas(0.62F, 0.05F, Math.abs(y - y1 - 0.15F)));
            }
        }
    }

    /** Une patte de boutonnage au milieu de la poitrine. */
    private static void patte(Surface s, float demi, float y0, float y1) {
        s.trait(16 - demi, y0, 16 - demi, y1, 0.35F, 0.86F);
        s.trait(16 + demi, y0, 16 + demi, y1, 0.45F, 0.78F);
        if (y1 < 40) {
            s.trait(16 - demi, y1, 16 + demi, y1, 0.4F, 0.80F);
        }
    }

    /** Un col rabattu peint à plat (sous le col en volume du corps 3D, seul sur la peau de Minecraft). */
    private static void col(Surface s, Look l, boolean dos) {
        int f = s.f;
        for (int py = 0; py < 7 * f; py++) {
            float y = (py + 0.5F) / f;
            for (int px = 0; px < s.w; px++) {
                float x = (px + 0.5F) / f;
                float c = Math.abs(x - 16);
                float bas = dos ? 3.0F : 5.0F;
                float bord = pas(13.4F, 12.6F, c) * (dos ? 1 : pas(1.4F, 2.0F, c - 0.25F * y));
                int i = py * s.w + px;
                float k = bord * pas(bas + 0.3F, bas - 0.3F, y);
                if (k > 0) {
                    int rgb = Colors.lighten(l.shirt.equals("flannel") ? carreaux(l.haut, l.haut2, x + 3, y + 5) : l.haut, 0.06F);
                    float v = 1.02F - 0.10F * pas(bas - 1.4F, bas, y);
                    s.fondre(i, Colors.red(rgb) * v, Colors.green(rgb) * v, Colors.blue(rgb) * v, k);
                }
                s.teinter(i, 1 - 0.26F * bord * pas(bas + 1.3F, bas + 0.2F, y) * pas(bas - 0.2F, bas + 0.2F, y));
            }
        }
    }

    /** Une poche plaquée sur la poitrine. */
    private static void poche(Surface s, float x, float y, float w, float h) {
        s.trait(x, y, x, y + h - 1, 0.35F, 0.82F);
        s.trait(x + w, y, x + w, y + h - 1, 0.42F, 0.78F);
        s.trait(x, y + h - 1, x + w / 2, y + h, 0.42F, 0.80F);
        s.trait(x + w / 2, y + h, x + w, y + h - 1, 0.42F, 0.80F);
        s.trait(x, y, x + w, y, 0.5F, 0.76F);
        s.trait(x + 0.3F, y + 0.9F, x + w - 0.3F, y + 0.9F, 0.3F, 0.92F);
    }

    /** La veste : fermeture à glissière le long de l'ouverture, poches et leurs rabats, surpiqûres. */
    private static void veste(Surface s, boolean devant) {
        if (!devant) {
            s.trait(0, 8, 32, 8, 0.4F, 0.80F);
            s.trait(16, 8.4F, 16, 44, 0.4F, 0.86F);
            s.trait(0, 43.4F, 32, 43.4F, 0.4F, 0.80F);
            return;
        }
        int sombre = Colors.rgb(74, 72, 68);
        for (int c = 0; c < 2; c++) {
            float m = c == 0 ? -1 : 1;
            float x0 = 16 + m * 5.55F;
            float x1 = 16 + m * 3.55F;
            s.trait(x0 + m * 1.0F, 2, x1 + m * 1.0F, 47, 1.3F, 0.84F);
            s.trait(x0, 1.5F, x1, 47.5F, 0.72F, METAL, 0.92F, 0);
            s.trait(x0, 1.5F, x1, 47.5F, 0.72F, sombre, 0.70F, 0.9F);
            float px = 16 + m * 7.6F;
            s.trait(px, 29.4F, px + m * 6.6F, 29.4F, 0.95F, 0.66F);
            s.trait(px, 30.3F, px + m * 6.6F, 30.3F, 0.35F, 1.12F);
        }
        s.trait(0, 43.4F, 11, 43.4F, 0.4F, 0.80F);
        s.trait(21, 43.4F, 32, 43.4F, 0.4F, 0.80F);
    }

    /** Côtes d'un bord élastique (poignet, bas de pull, bas de jogging). */
    private static void cotes(Surface s, float x0, float y0, float x1, float y1, boolean couture) {
        int f = s.f;
        for (int py = Math.max(0, (int) (y0 * f)); py < Math.min(s.h, (int) (y1 * f)); py++) {
            for (int px = (int) (x0 * f); px < Math.min(s.w, (int) (x1 * f)); px++) {
                float x = (px + 0.5F) / f;
                s.teinter(py * s.w + px, x - (float) Math.floor(x) < 0.42F ? 0.87F : 1.01F);
            }
        }
        if (couture) {
            s.trait(x0, y0, x1, y0, 0.5F, 0.80F);
        }
    }

    // -------------------------------------------------------------------- bras

    private static Surface bras(Look l, Part part, Face face, int f) {
        boolean gauche = part.isLeft();
        boolean plat = face == Face.TOP || face == Face.BOTTOM;
        Surface s = new Surface(16 * f, (plat ? 16 : 48) * f, f);
        if (face == Face.BOTTOM) {
            boutDesDoigts(s, l);
            return s;
        }
        boolean dedans = gauche ? face == Face.RIGHT : face == Face.LEFT;
        boolean dehors = gauche ? face == Face.LEFT : face == Face.RIGHT;
        float manche = plat ? l.manche > 0 ? 16 : 0 : l.manche;
        long seed = l.seed + 60 + face.ordinal() + (gauche ? 10 : 0);
        if (manche < s.h / (float) f) {
            peauBras(s, l, part, face, dedans, dehors, manche);
        }
        if (manche <= 0) {
            return s;
        }
        int n = Math.min(s.h, Math.round(manche * f));
        Relief z = new Relief(s.w, n, f);
        z.ajouter((x, y) -> {
            float c = Math.abs(x / 8 - 1);
            float epaule = plat ? 0 : Math.max(0, (3 - y) / 3);
            return -1.7F * c * c * c * c - 1.1F * epaule * epaule + (plat ? -0.9F * (y / 8 - 1) * (y / 8 - 1) : 0);
        });
        float a = ampleur(l);
        if (!plat) {
            z.bosse(8, 7, 6, 5, 0.50F);
            plisManche(z, l, face, ampleur(l), seed);
        }
        float[] lum = z.lumiere(CONTRASTE, 0.16F, 1.8F);
        // les motifs se suivent autour du bras (carreaux : mêmes lignes que sur le torse)
        float u0 = switch (face) {
            case RIGHT -> 0;
            case FRONT, TOP -> 16;
            case LEFT -> 32;
            default -> 48;
        } + (gauche ? 7 : 103);
        boolean raye = l.shirt.equals("striped");
        boolean uni = !raye && !l.shirt.equals("camo") && !l.shirt.equals("flannel");
        for (int py = 0, i = 0; py < n; py++) {
            float y = (py + 0.5F) / f;
            float haut = (1.03F - 0.05F * y / 48) * (dedans ? 0.90F : 1);
            for (int px = 0; px < s.w; px++, i++) {
                float x = (px + 0.5F) / f;
                float h = z.aretes[i];
                int rgb = uni ? l.haut : motif(l, true, u0 + x, y + (raye ? 0.5F * h : 0));
                tisser(s, i, rgb, lum[i] * haut, grain(l.tissuHaut, px, py, x, y, l.seed), h, l.tissuHaut, 1);
            }
        }
        if (!plat) {
            detailsManche(s, l, face, dehors);
        }
        if (l.usure > 0) {
            for (int py = 0, i = 0; py < n; py++) {
                float y = (py + 0.5F) / f;
                for (int px = 0; px < s.w; px++, i++) {
                    salir(s, i, l, px, py, u0 + (px + 0.5F) / f, y, 0.25F + 0.45F * (y / 40) * (y / 40), z.aretes[i]);
                }
            }
        }
        return s;
    }

    /** Les plis d'une manche : en biais, tirés vers le pli du coude, jamais deux fois les mêmes d'une face à l'autre. */
    private static void plisManche(Relief z, Look l, Face face, float a, long s) {
        if (l.manche < 20) {
            if (face == Face.FRONT || face == Face.BACK) {
                z.pli(1, 9.5F + jet(s, 1), 7, 12.6F + jet(s, 2), 15, 13.4F + jet(s, 3), 1.0F, -0.50F * a);
            } else {
                z.pli(1, 13.4F + jet(s, 1), 8, 12 + jet(s, 2), 14.5F, 9.4F + jet(s, 3), 1.0F, -0.42F * a);
            }
            return;
        }
        boolean longue = l.manche > 34;
        switch (face) {
            case FRONT -> {
                z.pli(1, 13 + jet(s, 1), 6, 17 + jet(s, 2), 9.5F, 21, 1.1F, -0.40F * a);
                z.pli(0.6F, 19 + jet(s, 3), 7, 22.6F, 15.4F, 23.4F + jet(s, 4), 0.95F, -0.70F * a);
                z.pli(1, 26.4F + jet(s, 5), 8, 25 + jet(s, 6), 15.4F, 27.6F, 0.90F, -0.60F * a);
                if (longue) {
                    z.pli(2, 31 + jet(s, 7), 9, 33.4F, 14.6F, 31.6F + jet(s, 8), 0.90F, -0.42F * a);
                }
            }
            case BACK -> {
                z.bosse(8, 23.6F, 3.4F, 2.6F, 0.40F);                              // le coude
                z.pli(1.6F, 19.4F + jet(s, 1), 6, 18.4F, 13, 20.6F + jet(s, 2), 1.0F, -0.36F * a);
                z.pli(2.4F, 27.6F + jet(s, 3), 8, 29.4F, 14, 27.2F + jet(s, 4), 0.95F, -0.48F * a);
                if (longue) {
                    z.pli(1.4F, 33.6F + jet(s, 5), 7, 32.4F, 12.6F, 33.8F, 0.85F, -0.34F * a);
                }
            }
            default -> {
                // le pli part du creux du coude, devant
                float av = face == Face.RIGHT ? 15.4F : 0.6F;
                float ar = 16 - av;
                float m = av > 8 ? -1 : 1;
                z.pli(av, 22.4F + jet(s, 1), av + m * 6, 20.4F + jet(s, 2), ar - m, 16.4F + jet(s, 3), 1.0F, -0.52F * a);
                z.pli(av, 24.6F, av + m * 6.5F, 26 + jet(s, 4), ar - m * 2, 25.4F + jet(s, 5), 0.95F, -0.60F * a);
                if (longue) {
                    z.pli(av, 30.4F + jet(s, 6), av + m * 6, 32.6F, ar - m * 2, 32 + jet(s, 7), 0.90F, -0.40F * a);
                }
            }
        }
    }

    private static void detailsManche(Surface s, Look l, Face face, boolean dehors) {
        float m = l.manche;
        s.trait(0, 0.6F, 16, 0.6F, 0.5F, 0.86F);                                   // couture d'épaule
        switch (l.shirt) {
            case "sweater", "hoodie" -> cotes(s, 0, m - 3.6F, 16, m, true);
            case "jacket", "long_sleeve", "henley" -> cotes(s, 0, m - 2.6F, 16, m, true);
            case "dress_shirt" -> {
                s.trait(0, m - 4.4F, 16, m - 4.4F, 0.5F, 0.80F);
                s.trait(0, m - 0.8F, 16, m - 0.8F, 0.3F, 0.90F);
                if (face == Face.BACK) {
                    s.trait(8, m - 7, 8, m, 0.4F, 0.80F);
                    s.bouton(6.6F, m - 2.5F, 0.5F, BOUTON);
                }
            }
            case "flannel" -> {
                // manche retroussée
                s.trait(0, m - 4.0F, 16, m - 3.8F, 0.6F, 0.74F);
                s.trait(0, m - 3.2F, 16, m - 3.0F, 0.4F, 1.07F);
                s.trait(0, m - 0.3F, 16, m - 0.3F, 0.6F, 0.78F);
            }
            default -> {
                s.trait(0, m - 1.8F, 16, m - 1.8F, 0.35F, 0.84F);
                s.trait(0, m - 0.2F, 16, m - 0.2F, 0.5F, 0.84F);
            }
        }
    }

    /** Bras nu, poignet et main ({@code haut} : là où la manche s'arrête, qui fait son ombre). */
    private static void peauBras(Surface s, Look l, Part part, Face face, boolean dedans, boolean dehors, float haut) {
        int f = s.f;
        boolean plat = face == Face.TOP;
        Relief z = new Relief(s.w, s.h, f);
        z.ajouter((x, y) -> {
            float c = Math.abs(x / 8 - 1);
            float epaule = plat ? 0 : Math.max(0, (3 - y) / 3);
            return -2.0F * c * c * c * c - 1.2F * epaule * epaule + (plat ? -0.9F * (y / 8 - 1) * (y / 8 - 1) : 0);
        });
        if (!plat) {
            z.bosse(8, 6.5F, 5.5F, 4.6F, 0.95F);                                   // épaule
            if (face == Face.FRONT) {
                z.bosse(8.4F, 15.5F, 3.8F, 4.6F, 0.70F);                           // biceps
                z.pli(2.5F, 22.6F, 8, 24.4F, 13.5F, 22.6F, 0.75F, -0.40F);         // pli du coude
            } else if (face == Face.BACK) {
                z.bosse(8, 14.5F, 4.2F, 5.2F, 0.65F);
                z.bosse(8, 24, 2.0F, 1.7F, 0.50F);                                 // la pointe du coude
            }
            z.bosse(8, 29, 5.2F, 4.4F, 0.60F);                                     // avant-bras
            z.pli(0, 37.2F, 8, 37.8F, 16, 37.2F, 0.75F, -0.42F);                   // poignet
            main(z, dedans, dehors, face);
        }
        float[] lum = z.lumiere(0.30F, 0.14F, 1.7F);
        int y0 = Math.max(0, (int) (haut * f));
        for (int py = y0; py < s.h; py++) {
            float y = (py + 0.5F) / f;
            float ombre = (dedans ? 0.93F : 1) * (haut > 0 ? 1 - 0.26F * pas(haut + 2.0F, haut, y) : 1)     // l'ombre de la manche
                    * (dedans && !plat && y > 40 && y < 44 ? 1.05F : 1);                                    // la paume, plus claire
            for (int px = 0; px < s.w; px++) {
                float x = (px + 0.5F) / f;
                float rouge = plat || y < 40 ? 0.10F : 0.35F + (dedans ? 0.20F : 0);
                l.peau.poser(s, py * s.w + px, lum[py * s.w + px] * ombre, rouge, grainPeau(l, px, py, x, y));
            }
        }
        cicatrices(s, l, part, face, y0, s.h);
        int rose = Colors.lerp(Colors.lighten(l.skin, 0.20F), Colors.rgb(236, 190, 178), 0.40F);
        if (face == Face.FRONT) {
            s.trait(7.7F, 45.4F, 7.6F, 45.7F, 1.5F, rose, 0.55F, 0);
        }
        if (dehors) {
            // les ongles se voient au bout des doigts, sur le dos de la main
            for (float d : DOIGT) {
                float x = face == Face.RIGHT ? 16 - d : d;
                s.trait(x - 0.35F, 47.2F, x + 0.35F, 47.2F, 1.0F, rose, 0.50F, 0);
            }
        }
    }

    /** Milieu des quatre doigts, de l'avant (index) à l'arrière (auriculaire), et là où chacun commence. */
    private static final float[] DOIGT = {2.3F, 6.1F, 9.9F, 13.7F};
    private static final float[] JOINTURE = {42.0F, 41.5F, 41.8F, 42.6F};

    private static void main(Relief z, boolean dedans, boolean dehors, Face face) {
        if (!dehors && !dedans) {
            z.pli(8, 38, 8, 43, 8, 48.5F, 3.4F, 0.50F);
            if (face == Face.FRONT) {
                // le pouce, posé devant l'index
                z.pli(8.6F, 38.6F, 8.8F, 42, 7.6F, 46.4F, 1.35F, 0.85F);
                z.pli(6.0F, 40.6F, 6.1F, 43.4F, 5.4F, 46.6F, 0.42F, -0.55F);
                z.pli(11.2F, 40.2F, 11.3F, 43.4F, 10.0F, 47.0F, 0.42F, -0.55F);
                z.pli(6.9F, 43.4F, 8.2F, 43.7F, 9.7F, 43.3F, 0.32F, -0.22F);
            }
            return;
        }
        // le devant de la main est du côté du visage : x croît vers l'avant sur la face droite
        boolean inverse = face == Face.RIGHT;
        for (int d = 0; d < 4; d++) {
            float x = inverse ? 16 - DOIGT[d] : DOIGT[d];
            z.pli(x, JOINTURE[d] - 0.4F, x, 45, x, 48.6F, 1.05F, 0.80F);
            if (dehors) {
                z.bosse(x, JOINTURE[d] + 0.1F, 1.15F, 0.85F, 0.42F);               // jointure
                z.pli(x - 1.2F, 45.2F, x, 45.5F, x + 1.2F, 45.2F, 0.32F, -0.28F);
            } else {
                z.pli(x - 1.3F, 44.9F, x, 45.1F, x + 1.3F, 44.9F, 0.34F, -0.26F);
            }
            if (d < 3) {
                float g = (DOIGT[d] + DOIGT[d + 1]) / 2;
                g = inverse ? 16 - g : g;
                z.pli(g, 42.6F, g, 45.5F, g, 48.8F, 0.38F, -1.10F);
            }
        }
        if (dedans) {
            z.bosse(8, 40.4F, 4, 1.6F, -0.40F);
            z.pli(3, 41.4F, 8, 40.2F, 13, 42, 0.36F, -0.26F);
        }
    }

    private static void boutDesDoigts(Surface s, Look l) {
        int f = s.f;
        // quatre bouts de doigts de l'avant (bas de la face) à l'arrière
        for (int py = 0, i = 0; py < s.h; py++) {
            float y = 16 - (py + 0.5F) / f;
            float creux = 0;
            for (int d = 0; d < 3; d++) {
                creux = Math.max(creux, pas(0.62F, 0.05F, Math.abs(y - (DOIGT[d] + DOIGT[d + 1]) / 2)));
            }
            for (int px = 0; px < s.w; px++, i++) {
                float c = Math.abs((px + 0.5F) / f / 8 - 1);
                l.peau.poser(s, i, (0.90F - 0.14F * c * c) * (1 - 0.36F * creux), 0.5F, 1 + 0.01F * Noise.signed(px, py, l.seed));
            }
        }
    }

    // ------------------------------------------------------------------ jambes

    private static Surface jambe(Look l, Part part, Face face, int f) {
        boolean gauche = part.isLeft();
        boolean plat = face == Face.TOP || face == Face.BOTTOM;
        Surface s = new Surface(16 * f, (plat ? 16 : 48) * f, f);
        if (plat) {
            if (face == Face.BOTTOM) {
                ShoePainter.dessous(s, l);
            } else {
                uni(s, l.bas, 0.80F);
            }
            return s;
        }
        boolean dedans = gauche ? face == Face.RIGHT : face == Face.LEFT;
        boolean dehors = gauche ? face == Face.LEFT : face == Face.RIGHT;
        if (l.jambe < 44) {
            peauJambe(s, l, part, face, dedans, l.jambe);
        } else if (l.jambe < 48) {
            uni(s, l.bas, 0.6F);
        }
        pantalon(s, l, face, gauche, dedans, dehors, l.jambe);
        ShoePainter.surJambe(s, l, face);
        return s;
    }

    private static void peauJambe(Surface s, Look l, Part part, Face face, boolean dedans, float haut) {
        int f = s.f;
        Relief z = new Relief(s.w, s.h, f);
        z.ajouter((x, y) -> {
            float c = Math.abs(x / 8 - 1);
            return -2.0F * c * c * c * c;
        });
        if (face == Face.FRONT) {
            z.bosse(8, 24.6F, 3.4F, 2.5F, 0.85F);                                  // rotule
            z.pli(4.4F, 27.4F, 8, 28.6F, 11.6F, 27.4F, 0.7F, -0.40F);
            z.pli(8.4F, 29, 8, 36, 8.2F, 44, 0.9F, 0.45F);                         // tibia
        } else if (face == Face.BACK) {
            z.pli(2.5F, 24, 8, 25, 13.5F, 24, 0.8F, -0.50F);
            z.bosse(5.4F, 31, 2.6F, 4.6F, 0.70F);                                  // mollet
            z.bosse(10.8F, 30.4F, 2.6F, 4.2F, 0.70F);
            z.pli(8, 36, 8, 40, 8, 45, 0.9F, 0.40F);
        } else {
            z.bosse(face == Face.RIGHT ? 5 : 11, 31, 3.4F, 4.8F, 0.55F);
            z.bosse(8, 43.6F, 1.5F, 1.4F, 0.60F);                                  // cheville
        }
        float[] lum = z.lumiere(0.30F, 0.14F, 1.7F);
        int y0 = (int) (haut * f);
        for (int py = y0; py < s.h; py++) {
            float y = (py + 0.5F) / f;
            float ombre = (dedans ? 0.90F : 1) * (1 - 0.30F * pas(haut + 2.6F, haut, y));
            for (int px = 0; px < s.w; px++) {
                float x = (px + 0.5F) / f;
                l.peau.poser(s, py * s.w + px, lum[py * s.w + px] * ombre, 0.08F, grainPeau(l, px, py, x, y));
            }
        }
        cicatrices(s, l, part, face, y0, s.h);
    }

    /** Les plis d'un pantalon : tirés depuis l'entrejambe, cassés au genou, tassés sur la chaussure. */
    private static void plisJambe(Relief z, Look l, Face face, boolean gauche, float bas) {
        float a = switch (l.pants) {
            case "leggings" -> 0.12F;
            case "trousers" -> 0.38F;
            case "joggers" -> 0.62F;
            case "shorts", "skirt" -> 0.48F;
            default -> 0.54F;
        };
        long s = l.seed + 80 + face.ordinal() + (gauche ? 10 : 0);
        // m : vers l'extérieur de la jambe depuis son bord intérieur o
        boolean interieurDroite = face == Face.FRONT ? !gauche : gauche;
        float o = interieurDroite ? 16 : 0;
        float m = interieurDroite ? -1 : 1;
        if (face == Face.FRONT) {
            z.bosse(8, 9, 5, 7, 0.45F);                                            // cuisse
            z.bosse(8, 24, 3.8F, 3.0F, 0.52F);                                     // genou
            z.pli(o, 1.2F, o + m * 6, 3.4F + jet(s, 1), o + m * 13, 2.6F + jet(s, 2), 0.75F, -0.70F * a);
            z.pli(o, 3.4F, o + m * 5, 6.6F + jet(s, 3), o + m * 12, 7 + jet(s, 4), 0.80F, -0.62F * a);
            z.pli(1, 19.6F + jet(s, 6), 8, 21 + jet(s, 7), 15, 18.8F + jet(s, 8), 0.75F, -0.62F * a);
            z.pli(0.8F, 27.6F + jet(s, 9), 7, 26.8F, 14, 29 + jet(s, 10), 0.80F, -0.85F * a);
            z.pli(1.6F, 30.4F + jet(s, 11), 9, 29.6F, 15.4F, 32.2F + jet(s, 12), 0.80F, 0.55F * a);
            z.pli(3, 33.4F, 7, 37, 5.4F, 42, 1.0F, -0.36F * a);
        } else if (face == Face.BACK) {
            z.bosse(8, 5, 5, 4.4F, 0.65F);                                         // fesse
            z.pli(0.6F, 9.6F, 8, 11.4F + jet(s, 1), 15.4F, 9.4F, 0.85F, -0.80F * a);
            z.pli(0.6F, 21.4F + jet(s, 3), 8, 23.6F, 15.4F, 21 + jet(s, 4), 0.75F, -0.98F * a);
            z.pli(0.6F, 23.8F, 8, 25.6F, 15.4F, 23.6F, 0.65F, 0.80F * a);
            z.pli(0.6F, 26.4F + jet(s, 5), 8, 27.4F, 15.4F, 25.8F + jet(s, 6), 0.75F, -0.95F * a);
            z.bosse(8, 33, 5, 5, 0.50F);                                           // mollet
        } else {
            z.pli(0.8F, 20 + jet(s, 1), 8, 23 + jet(s, 2), 15.2F, 21.6F, 0.85F, -0.72F * a);
            z.pli(0.8F, 26.6F, 8, 25.6F + jet(s, 3), 15.2F, 28 + jet(s, 4), 0.80F, -0.70F * a);
            z.pli(5, 30, 7.5F, 35, 6, 41, 1.0F, -0.34F * a);
        }
        if (bas > 40 && l.tige > 40 && !l.pants.equals("leggings")) {
            // la jambe se casse sur la chaussure (ou se resserre dans le bord élastique)
            z.pli(0.5F, 38.6F + jet(s, 14), 8, 40.6F, 15.5F, 38.2F + jet(s, 15), 0.75F, -0.75F * a);
            z.pli(0.5F, 40.8F, 8, 42.4F + jet(s, 16), 15.5F, 40.6F + jet(s, 17), 0.65F, 0.62F * a);
        }
    }

    private static void pantalon(Surface s, Look l, Face face, boolean gauche, boolean dedans, boolean dehors, float bas) {
        int f = s.f;
        // sous une botte haute, rien à peindre
        int n = Math.min(s.h, Math.round(Math.min(bas, l.tige + 1) * f));
        Relief z = new Relief(s.w, n, f);
        float rond = l.pants.equals("leggings") ? 1.9F : 1.5F;
        z.ajouter((x, y) -> {
            float c = Math.abs(x / 8 - 1);
            return -rond * c * c * c * c;
        });
        plisJambe(z, l, face, gauche, bas);
        float[] lum = z.lumiere(CONTRASTE, 0.16F, 1.7F);
        boolean camo = l.pants.equals("camo");
        int sombre = Colors.shade(l.bas, 0.5F);
        float u0 = (gauche ? 160 : 230) + face.ordinal() * 16;
        boolean jean = l.tissuBas == Tissu.DENIM && !dedans && !dehors;
        int delave = Colors.lerp(l.bas, Colors.rgb(196, 208, 222), 0.75F);
        for (int py = 0, i = 0; py < n; py++) {
            float y = (py + 0.5F) / f;
            float haut = (1.03F - 0.06F * y / 48) * (dedans ? 0.88F : 1) * (1 - 0.12F * pas(2.4F, 0, y));
            for (int px = 0; px < s.w; px++, i++) {
                float x = (px + 0.5F) / f;
                int rgb = camo ? camo(l.bas, sombre, u0 + x, y, l.seed + 30) : l.bas;
                if (jean) {
                    // délavage léger : le devant de la cuisse et le genou, les fesses
                    float c = (x - 8) * (x - 8);
                    float d = face == Face.FRONT ? 0.17F * Relief.cloche((c / 22 + (y - 18) * (y - 18) / 110))
                            : 0.10F * Relief.cloche((c / 22 + (y - 6) * (y - 6) / 24));
                    rgb = Colors.lerp(rgb, delave, d);
                }
                tisser(s, i, rgb, lum[i] * haut, grain(l.tissuBas, px, py, x, y, l.seed + 4), z.aretes[i], l.tissuBas, 1);
            }
        }
        detailsJambe(s, l, face, gauche, dedans, dehors, bas);
        if (l.pants.equals("ripped_jeans") && face == Face.FRONT) {
            // les deux trous d'origine : un genou, un tibia
            if (gauche) {
                trou(s, l, 7.8F, 22.8F, 5.2F, 3.0F, 1);
            } else {
                trou(s, l, 8.0F, 31.6F, 4.2F, 1.7F, 3);
            }
        }
        if (l.usure > 0) {
            for (int py = 0, i = 0; py < n; py++) {
                float y = (py + 0.5F) / f;
                float genou = face == Face.FRONT ? 0.45F * Relief.cloche((y - 25) * (y - 25) / 14) : 0;
                for (int px = 0; px < s.w; px++, i++) {
                    salir(s, i, l, px, py, u0 + (px + 0.5F) / f, y, 0.25F + 0.65F * (y / 48) * (y / 48) + genou, z.aretes[i]);
                }
            }
        }
    }

    private static final int FIL = Colors.rgb(196, 138, 70);

    private static void detailsJambe(Surface s, Look l, Face face, boolean gauche, boolean dedans, boolean dehors, float bas) {
        // o : bord intérieur, m : vers l'extérieur
        boolean interieurDroite = face == Face.FRONT ? !gauche : gauche;
        float o = interieurDroite ? 16 : 0;
        float m = interieurDroite ? -1 : 1;
        boolean devant = face == Face.FRONT;
        boolean derriere = face == Face.BACK;
        switch (l.pants) {
            case "jeans", "ripped_jeans" -> {
                if (dehors) {
                    s.trait(8, 0, 8, 48, 0.45F, 0.78F);
                    s.trait(8.9F, 0, 8.9F, 48, 0.30F, FIL, 0.45F, 1.1F);
                } else if (dedans) {
                    s.trait(8, 0, 8, 48, 0.45F, 0.80F);
                }
                if (devant) {
                    // braguette surpiquée, poche arrondie
                    s.trait(o + m * 0.2F, 0, o + m * 0.2F, 9.5F, 0.55F, 0.76F);
                    if (!gauche) {
                        s.trait(o + m * 2.7F, 0, o + m * 2.6F, 6.6F, 0.30F, FIL, 0.45F, 1.0F);
                        s.trait(o + m * 2.6F, 6.6F, o + m * 0.5F, 9.2F, 0.30F, FIL, 0.45F, 1.0F);
                    }
                    s.trait(o + m * 8.6F, 0, o + m * 11.0F, 4.2F, 0.55F, 0.70F);
                    s.trait(o + m * 11.0F, 4.2F, o + m * 15.8F, 5.6F, 0.55F, 0.70F);
                    s.trait(o + m * 7.9F, 0, o + m * 10.5F, 4.8F, 0.30F, FIL, 0.45F, 1.0F);
                    s.trait(o + m * 10.5F, 4.8F, o + m * 15.8F, 6.4F, 0.30F, FIL, 0.45F, 1.0F);
                }
                if (derriere) {
                    pocheArriere(s, o + m * 8, 3.2F, true);
                }
                if (bas >= 48) {
                    s.trait(0, 40.6F, 16, 40.6F, 0.3F, FIL, 0.40F, 1.1F);
                }
            }
            case "cargo" -> {
                pocheDevant(s, o, m, devant);
                if (dehors) {
                    // grande poche à rabat, comme avant, avec son soufflet et son bouton
                    ombrer(s, 2.2F, 13, 13.8F, 23.4F, 1.04F);
                    s.trait(2.2F, 13, 2.2F, 23.4F, 0.55F, 0.72F);
                    s.trait(13.8F, 13, 13.8F, 23.4F, 0.65F, 0.66F);
                    s.trait(2.2F, 23.4F, 13.8F, 23.4F, 0.70F, 0.66F);
                    s.trait(8, 16.8F, 8, 23, 0.45F, 0.84F);
                    s.trait(1.8F, 13, 14.2F, 13, 0.45F, 0.80F);
                    s.trait(1.8F, 16.4F, 14.2F, 16.4F, 0.80F, 0.62F);
                    s.bouton(8, 14.9F, 0.50F, Colors.shade(l.bas, 0.62F));
                } else if (dedans) {
                    s.trait(8, 0, 8, 48, 0.40F, 0.84F);
                }
                if (derriere) {
                    pocheArriere(s, o + m * 8, 3.4F, false);
                }
                s.trait(0, 40.6F, 16, 40.6F, 0.35F, 0.84F);
            }
            case "camo", "shorts" -> {
                pocheDevant(s, o, m, devant);
                if (dehors || dedans) {
                    s.trait(8, 0, 8, bas, 0.40F, 0.84F);
                }
                if (derriere) {
                    pocheArriere(s, o + m * 8, 3.4F, false);
                }
                if (bas < 30) {
                    s.trait(0, bas - 2.4F, 16, bas - 2.4F, 0.35F, 0.84F);
                    s.trait(0, bas - 0.3F, 16, bas - 0.3F, 0.7F, 0.76F);
                }
            }
            case "trousers" -> {
                if (devant || derriere) {
                    // le pli repassé
                    s.trait(8, 0, 8, 48, 0.55F, 1.12F);
                    s.trait(8.7F, 0, 8.7F, 48, 0.45F, 0.90F);
                }
                if (devant) {
                    s.trait(o + m * 0.2F, 0, o + m * 0.2F, 9, 0.50F, 0.80F);
                    s.trait(o + m * 11.2F, 0, o + m * 15.6F, 8.0F, 0.50F, 0.72F);
                }
                if (derriere) {
                    s.trait(o + m * 4, 5.4F, o + m * 12, 5.4F, 0.65F, 0.68F);
                }
            }
            case "joggers", "track" -> {
                if (l.pants.equals("track") && dehors) {
                    // les deux bandes d'origine
                    int blanc = Colors.rgb(236, 236, 230);
                    s.trait(5.6F, 0, 5.6F, bas - 4, 1.9F, blanc, 0.90F, 0);
                    s.trait(10.4F, 0, 10.4F, bas - 4, 1.9F, blanc, 0.90F, 0);
                }
                if (devant) {
                    s.trait(o + m * 10.6F, 0, o + m * 15.4F, 8.6F, 0.60F, 0.70F);
                    // cordon de serrage
                    s.trait(o + m * 1.2F, 0, o + m * 1.5F, 5.4F, 0.62F, Colors.lighten(l.bas, 0.55F), 0.90F, 0);
                }
                cotes(s, 0, 0, 16, 1.6F, false);
                cotes(s, 0, bas - 4.0F, 16, bas, true);
            }
            case "leggings" -> {
                if (dehors) {
                    s.trait(8, 0, 8, 48, 0.40F, 1.12F);
                }
            }
            default -> {
            }
        }
    }

    private static void pocheDevant(Surface s, float o, float m, boolean devant) {
        if (devant) {
            s.trait(o + m * 0.2F, 0, o + m * 0.2F, 9, 0.55F, 0.78F);
            s.trait(o + m * 9.6F, 0, o + m * 15.6F, 7.2F, 0.55F, 0.72F);
            s.trait(o + m * 8.9F, 0, o + m * 15.4F, 8.0F, 0.30F, 1.07F);
        }
    }

    private static void ombrer(Surface s, float x0, float y0, float x1, float y1, float k) {
        int f = s.f;
        for (int py = (int) (y0 * f); py < y1 * f; py++) {
            for (int px = (int) (x0 * f); px < x1 * f; px++) {
                s.teinter(py * s.w + px, k);
            }
        }
    }

    private static void pocheArriere(Surface s, float x, float y, boolean jean) {
        float d = 4.4F;
        float h = 8.6F;
        ombrer(s, x - d, y, x + d, y + h - 1.4F, 1.03F);
        s.trait(x - d, y, x + d, y, 0.60F, 0.70F);
        s.trait(x - d, y, x - d + 0.4F, y + h - 1.8F, 0.45F, 0.76F);
        s.trait(x + d, y, x + d - 0.4F, y + h - 1.8F, 0.45F, 0.74F);
        s.trait(x - d + 0.4F, y + h - 1.8F, x, y + h, 0.50F, 0.72F);
        s.trait(x, y + h, x + d - 0.4F, y + h - 1.8F, 0.50F, 0.72F);
        if (jean) {
            s.trait(x - d + 0.6F, y + 1.0F, x + d - 0.6F, y + 1.0F, 0.30F, FIL, 0.45F, 1.0F);
            s.trait(x - d + 0.8F, y + 3.8F, x, y + 5.4F, 0.30F, FIL, 0.45F, 1.0F);
            s.trait(x, y + 5.4F, x + d - 0.8F, y + 3.8F, 0.30F, FIL, 0.45F, 1.0F);
        }
    }

    /** Une déchirure de jean : la peau derrière quelques fils blancs, le bord effiloché. */
    private static void trou(Surface s, Look l, float x, float y, float rx, float ry, int k) {
        int f = s.f;
        if (y + ry > l.tige) {
            return;
        }
        for (int py = Math.max(0, (int) ((y - ry - 1.5F) * f)); py < Math.min(s.h, (y + ry + 1.5F) * f); py++) {
            float fy = (py + 0.5F) / f;
            float fil = Noise.hash(py, k, l.seed + 51);
            for (int px = 0; px < s.w; px++) {
                float fx = (px + 0.5F) / f;
                float dx = (fx - x) / rx;
                float dy = (fy - y) / ry;
                float d = (float) Math.sqrt(dx * dx + dy * dy) + 0.30F * (Noise.smooth(fx, fy, 1.5F, l.seed + 50 + k) - 0.5F);
                int i = py * s.w + px;
                float trou = pas(1.02F, 0.88F, d);
                if (trou > 0) {
                    float ombre = 0.95F - 0.32F * pas(0.35F, -0.75F, dy + 0.2F * dx);
                    s.fondre(i, l.peau.r * ombre, l.peau.g * ombre * 0.95F, l.peau.b * ombre * 0.92F, trou);
                    // fils de trame restés en travers
                    if (fil < 0.40F) {
                        s.fondre(i, 214, 216, 218, trou * (0.50F + 0.35F * Noise.hash(px / 3, py, l.seed + 52)));
                    }
                }
                float bord = pas(1.30F, 1.05F, d) * (1 - trou);
                if (bord > 0) {
                    s.fondre(i, Colors.lighten(l.bas, 0.45F), 0.70F * bord * (0.4F + 0.6F * Noise.hash(px, py, l.seed + 53)));
                }
            }
        }
    }

    // ------------------------------------------------------------------- usure

    /** Poussière, boue ou sang sur un point de tissu ; {@code expose} : 0 (abrité) à 1 (près du sol, aux genoux). */
    static void salir(Surface s, int i, Look l, int px, int py, float u, float y, float expose, float arete) {
        if (l.usure == 1) {
            float n = pas(0.42F, 0.80F, Noise.fbm(u, y, 7, l.seed + 20));
            s.fondre(i, 200, 188, 164, (0.07F + 0.22F * n) * (0.45F + 0.75F * expose) + Math.max(0, arete) * 0.08F);
            return;
        }
        float n = pas(0.46F, 0.74F, Noise.fbm(u, y, 6, l.seed + 21));
        float k = n * (0.24F + 0.50F * expose) + 0.08F * expose;
        k *= 0.80F + 0.30F * Noise.smooth(u, y, 1.1F, l.seed + 22);
        s.fondre(i, 60, 46, 31, Math.min(0.72F, k));
        if (Noise.hash(px, py, l.seed + 23) < 0.012F) {
            s.fondre(i, 44, 33, 22, 0.45F);
        }
        if (l.usure == 3) {
            // éclaboussures : une grosse tache par endroits, des gouttes autour, des coulures
            float t = Noise.fbm(u, y * 0.85F, 5.5F, l.seed + 24);
            float tache = pas(0.640F, 0.690F, t);
            float coule = pas(0.70F, 0.76F, Noise.fbm(u, (y - 4) * 0.35F, 2.4F, l.seed + 25)) * pas(0.55F, 0.64F, Noise.fbm(u, (y - 5) * 0.85F, 5.5F, l.seed + 24));
            float goutte = pas(0.80F, 0.86F, Noise.smooth(u, y, 1.5F, l.seed + 26)) * pas(0.50F, 0.62F, t);
            float b = Math.max(tache, Math.max(0.85F * coule, 0.9F * goutte));
            float frais = pas(0.66F, 0.74F, t);
            s.fondre(i, 78 + 32 * frais, 11 + 2 * frais, 13 + 2 * frais, 0.84F * b);
        }
    }
}
