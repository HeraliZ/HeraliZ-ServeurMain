package com.caracrea.paint;

import com.caracrea.character.Appearance;
import com.caracrea.model.BoxSpec;
import com.caracrea.model.CharacterModelSpec;
import com.caracrea.model.Material;
import com.caracrea.model.Slot;
import com.caracrea.paint.LimbPainter.Look;
import com.caracrea.paint.SkinLayout.Face;
import com.caracrea.paint.SkinLayout.Part;

/**
 * Peint l'atlas du corps 3D (sauf la tête, voir {@link SkinPainter}). Le torse, les bras et les jambes sont ceux de
 * {@link LimbPainter}, posés dépliés comme un skin ; ce fichier y ajoute les petites pièces : col, capuche, poche,
 * ceinture, pieds, semelles, et les cheveux de {@link HairPainter}. Huit points par unité partout.
 */
final class DetailPainter {
    private DetailPainter() {
    }

    /** Familles de morceaux : les vignettes du créateur ne repeignent que ce qu'un choix change. */
    static final int CHEVEUX = 1;
    static final int TORSE = 2;
    static final int BRAS = 4;
    static final int JAMBES = 8;

    static void paint(Canvas canvas, Appearance a) {
        paint(canvas, a, CHEVEUX | TORSE | BRAS | JAMBES);
    }

    static void paint(Canvas canvas, Appearance a, int quoi) {
        Look l = new Look(a);
        if ((quoi & TORSE) != 0) {
            depliee(canvas, l, Part.BODY, Slot.TORSO, 8);
        }
        if ((quoi & JAMBES) != 0) {
            depliee(canvas, l, Part.RIGHT_LEG, Slot.LEG_RIGHT, 4);
            depliee(canvas, l, Part.LEFT_LEG, Slot.LEG_LEFT, 4);
        }
        if ((quoi & BRAS) != 0) {
            bras(canvas, l, Part.RIGHT_ARM, Slot.ARM_RIGHT);
            bras(canvas, l, Part.LEFT_ARM, Slot.ARM_LEFT);
        }
        HairPainter.Coupe coupe = null;
        for (BoxSpec box : CharacterModelSpec.visible(a)) {
            if (box.material() == Material.HEAD || box.material() == Material.LIMB) {
                continue;
            }
            if ((quoi & (box.material() == Material.HAIR ? CHEVEUX : box.bone().isLeg() ? JAMBES : TORSE)) == 0) {
                continue;
            }
            for (Face face : Face.VALUES) {
                if ((box.faces() & bit(face)) == 0) {
                    continue;                          // jamais dessinée
                }
                Rect rect = rect(box, face);
                if (box.material() == Material.HAIR) {
                    if (coupe == null) {
                        coupe = new HairPainter.Coupe(a);
                    }
                    HairPainter.boite(canvas, coupe, box, face, rect);
                    continue;
                }
                Surface s = new Surface(rect.w(), rect.h(), Math.max(1, box.density() / 4));
                piece(s, l, box, face);
                s.ecrire(canvas, rect);
            }
        }
    }

    private static int bit(Face face) {
        return switch (face) {
            case TOP -> BoxSpec.TOP;
            case BOTTOM -> BoxSpec.BOTTOM;
            case RIGHT -> BoxSpec.RIGHT;
            case FRONT -> BoxSpec.FRONT;
            case LEFT -> BoxSpec.LEFT;
            case BACK -> BoxSpec.BACK;
        };
    }

    /** Rectangle d'une face d'une boîte dépliée, en points de l'atlas. */
    static Rect rect(BoxSpec box, Face face) {
        int k = box.density();
        int u = box.texU() * k;
        int v = box.texV() * k;
        int w = Math.round(box.texW() * k);
        int h = Math.round(box.texH() * k);
        int d = Math.round(box.texD() * k);
        return switch (face) {
            case RIGHT -> new Rect(u, v + d, d, h);
            case FRONT -> new Rect(u + d, v + d, w, h);
            case LEFT -> new Rect(u + d + w, v + d, d, h);
            case BACK -> new Rect(u + 2 * d + w, v + d, w, h);
            case TOP -> new Rect(u + d, v, w, d);
            case BOTTOM -> new Rect(u + d + w, v, w, d);
        };
    }

    // ------------------------------------------------------------ membres dépliés

    /** Torse ou jambe, dépliés comme un skin de Minecraft ({@code w} : largeur en unités, 4 de profondeur). */
    private static void depliee(Canvas canvas, Look l, Part part, Slot slot, int w) {
        int x = slot.u * Canvas.SCALE;
        int y = slot.v * Canvas.SCALE;
        int d = 32;
        int large = w * 8;
        for (Face face : Face.VALUES) {
            Surface s = LimbPainter.face(l, part, face, 2);
            switch (face) {
                case RIGHT -> copier(canvas, s, x, y + d, 0, s.h);
                case FRONT -> copier(canvas, s, x + d, y + d, 0, s.h);
                case LEFT -> copier(canvas, s, x + d + large, y + d, 0, s.h);
                case BACK -> copier(canvas, s, x + 2 * d + large, y + d, 0, s.h);
                case TOP -> copier(canvas, s, x + d, y, 0, s.h);
                case BOTTOM -> copier(canvas, s, x + d + large, y, 0, s.h);
            }
        }
    }

    /** Un bras en deux blocs : la manche, puis l'avant-bras et la main ; un bras nu d'une traite. */
    private static void bras(Canvas canvas, Look l, Part part, Slot slot) {
        float coupe = CharacterModelSpec.armSplit(l.shirt);
        int x = slot.u * Canvas.SCALE;
        int y = slot.v * Canvas.SCALE;
        int bas = y + CharacterModelSpec.armLowerRow(coupe) * 8;
        int lignes = Math.round(coupe * 8);
        boolean nu = coupe == CharacterModelSpec.WHOLE_ARM;
        for (Face face : Face.SIDES) {
            Surface s = LimbPainter.face(l, part, face, 2);
            int cx = x + 32 * face.ordinal();              // droite, devant, gauche, derrière : dans l'ordre du dépliage
            copier(canvas, s, cx, y + 32, 0, lignes);
            if (!nu) {
                copier(canvas, s, cx, bas + 32, lignes - Math.round(CharacterModelSpec.ARM_OVERLAP * 8), s.h);
            }
        }
        copier(canvas, LimbPainter.face(l, part, Face.TOP, 2), x + 32, y, 0, 32);
        copier(canvas, LimbPainter.face(l, part, Face.BOTTOM, 2), x + 64, nu ? y : bas, 0, 32);
        if (nu) {
            return;
        }
        // l'intérieur de la manche, à son bord
        Surface bord = new Surface(32, 32, 2);
        LimbPainter.uni(bord, l.haut, 0.42F);
        copier(canvas, bord, x + 64, y, 0, 32);
    }

    /**
     * Prolonge d'un point chaque face peinte du corps, là où l'atlas est vide autour d'elle : tout au bord d'une boîte, l'arrondi
     * de la carte graphique peut lire le point voisin, qui serait transparent. Pas les cheveux : leurs pointes sont découpées.
     */
    static void prolonger(Canvas canvas, Appearance a) {
        int bas = Slot.HAIR.v * Canvas.SCALE;
        for (BoxSpec box : CharacterModelSpec.visible(a)) {
            if (box.material() == Material.HAIR) {
                continue;
            }
            for (Face face : Face.VALUES) {
                if ((box.faces() & bit(face)) != 0) {
                    Rect r = rect(box, face);
                    int x1 = r.x() + r.w() - 1;
                    int y1 = r.y() + r.h() - 1;
                    for (int x = r.x(); x <= x1; x++) {
                        voisin(canvas, x, r.y(), x, r.y() - 1, bas);
                        voisin(canvas, x, y1, x, y1 + 1, bas);
                    }
                    for (int y = r.y(); y <= y1; y++) {
                        voisin(canvas, r.x(), y, r.x() - 1, y, bas);
                        voisin(canvas, x1, y, x1 + 1, y, bas);
                    }
                }
            }
        }
    }

    /** Copie un point dans la case voisine si elle existe et n'est à personne. */
    private static void voisin(Canvas canvas, int x, int y, int versX, int versY, int bas) {
        int cote = canvas.size();
        if (versX >= 0 && versY >= 0 && versX < cote && versY < bas) {
            int[] p = canvas.pixels();
            if (p[versY * cote + versX] >>> 24 == 0) {
                p[versY * cote + versX] = p[y * cote + x];
            }
        }
    }

    private static void copier(Canvas canvas, Surface s, int x, int y, int y0, int y1) {
        int[] pixels = canvas.pixels();
        for (int j = y0; j < y1; j++) {
            int o = (y + j - y0) * canvas.size() + x;
            for (int i = 0; i < s.w; i++) {
                pixels[o + i] = s.argb(j * s.w + i);
            }
        }
    }

    // ----------------------------------------------------------------- les pièces

    private static void piece(Surface s, Look l, BoxSpec box, Face face) {
        switch (box.material()) {
            case SHOE -> ShoePainter.pied(s, l, face);
            case SOLE -> ShoePainter.semelle(s, l, face);
            case BELT -> {
                if (face == Face.TOP || face == Face.BOTTOM) {
                    LimbPainter.uni(s, Colors.rgb(58, 40, 26), face == Face.TOP ? 1.15F : 0.70F);
                } else {
                    LimbPainter.ceinture(s, l, face, 0, s.h / (float) s.f);
                }
            }
            default -> garniture(s, l, box, face);
        }
    }

    /** Col, capuche, poche ventrale : la matière du haut, avec leurs plis et leurs coutures. */
    private static void garniture(Surface s, Look l, BoxSpec box, Face face) {
        int f = s.f;
        float w = s.w / (float) f;
        float h = s.h / (float) f;
        String nom = box.name();
        boolean col = nom.startsWith("collar");
        boolean carreaux = l.shirt.equals("flannel");
        for (int py = 0, i = 0; py < s.h; py++) {
            float y = (py + 0.5F) / f;
            for (int px = 0; px < s.w; px++, i++) {
                float x = (px + 0.5F) / f;
                float lum = face == Face.TOP ? 1.04F : face == Face.BOTTOM ? 0.84F : 1.0F;
                int rgb = carreaux ? LimbPainter.carreaux(l.haut, l.haut2, x + 3 + (nom.endsWith("left") ? 5 : 0), y + 5) : l.haut;
                if (col) {
                    rgb = Colors.lighten(rgb, 0.06F);
                    if (face == Face.FRONT) {
                        lum = 1.04F - 0.12F * FacePainter.pas(h - 2.2F, h, y);
                    }
                } else if (nom.equals("hood")) {
                    if (face == Face.BACK) {
                        // la capuche posée à plat dans le dos : bombée, avec sa couture au milieu
                        float c = x / w * 2 - 1;
                        lum = 1.04F - 0.07F * c * c * c * c - 0.09F * FacePainter.pas(h * 0.45F, h, y) - 0.03F * Relief.cloche((y - h * 0.40F) * (y - h * 0.40F) / 2.5F);
                    } else if (face == Face.TOP) {
                        lum = Math.abs(x / w - 0.5F) < 0.33F ? 0.52F : 0.92F;   // le creux de la capuche
                    }
                }
                LimbPainter.tisser(s, i, rgb, lum, LimbPainter.grain(l.tissuHaut, px, py, x, y, l.seed), 0, l.tissuHaut, 1);
            }
        }
        if (col && face == Face.FRONT) {
            // surpiqûre le long du bord
            s.trait(0, h - 0.9F, w, h - 0.9F, 0.30F, 0.82F);
            s.trait(0, h - 0.1F, w, h - 0.1F, 0.40F, 0.72F);
            float bord = nom.endsWith("right") ? w - 0.2F : 0.2F;
            s.trait(bord, 0, bord, h, 0.45F, 0.78F);
        } else if (nom.equals("hood") && face == Face.BACK) {
            s.trait(w / 2, 0, w / 2, h, 0.45F, 0.88F);
            s.trait(1.2F, h - 3.0F, w / 2, h - 0.8F, 0.7F, 0.92F);
            s.trait(w / 2, h - 0.8F, w - 1.2F, h - 3.0F, 0.7F, 0.92F);
        } else if (nom.equals("pocket") && face == Face.FRONT) {
            LimbPainter.pocheVentrale(s, 0.3F, 0.3F, w - 0.6F, h - 0.6F);
        }
        if (l.usure > 0) {
            for (int py = 0, i = 0; py < s.h; py++) {
                for (int px = 0; px < s.w; px++, i++) {
                    LimbPainter.salir(s, i, l, px, py, 90 + (px + 0.5F) / f, 20 + (py + 0.5F) / f, 0.35F, 0);
                }
            }
        }
    }

    /** La capuche en relief sur la couche « veste » de la peau de Minecraft (corps au sol, personnages). */
    static void capuche(Canvas skin, Look l, Appearance a) {
        if (!l.shirt.equals("hoodie")) {
            return;
        }
        Rect dos = SkinLayout.rect(Part.JACKET, Face.BACK, a.bodyType(), skin.scale());
        if (!skin.touches(dos)) {
            return;
        }
        for (BoxSpec box : CharacterModelSpec.boxes(a.bodyType())) {
            if (box.name().equals("hood")) {
                int f = Math.max(1, skin.scale() / Canvas.SCALE);
                Surface s = new Surface(30 * f, 14 * f, f);
                garniture(s, l, box, Face.BACK);
                s.ecrire(skin, new Rect(dos.x() + f, dos.y(), s.w, s.h));
                return;
            }
        }
    }
}
