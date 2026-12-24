package com.caracrea.paint;

import com.caracrea.character.Appearance;
import com.caracrea.character.BodyType;
import com.caracrea.model.Bone;
import com.caracrea.model.BoxSpec;
import com.caracrea.model.CharacterModelSpec;
import com.caracrea.model.Slot;
import com.caracrea.model.StudioLight;

import java.util.Arrays;

/**
 * Petit rendu du personnage sans carte graphique, pour les vignettes du créateur : mêmes boîtes, même atlas et même lumière
 * que le personnage au milieu de l'écran, donc chaque vignette montre le vrai résultat. Tourne sur un fil d'arrière-plan
 * et ne crée rien : ses tableaux servent d'une vignette à l'autre.
 *
 * <p>Sans perspective, chaque face d'une boîte est un parallélogramme : un seul calcul par pixel donne sa place sur la face,
 * sa profondeur et son point de texture.
 */
public final class Portrait {
    /**
     * Ce qu'on voit : le personnage tourné de {@code yaw} degrés et vu de {@code pitch} degrés au-dessus ; le centre de
     * l'image est à {@code y} unités du modèle (0 : les épaules, vers le bas), et {@code hauteur} unités tiennent dedans.
     */
    public record Cadre(float yaw, float pitch, float x, float y, float hauteur) {
    }

    /** Points calculés par pixel, en largeur et en hauteur : des bords lisses. */
    private static final int FINESSE = 2;

    private float[] profondeur = new float[0];
    private int[] couleur = new int[0];
    private final float[] lumiere = new float[3];
    private final float[] lumiere2 = new float[3];
    private final float[] p = new float[3];
    private final float[] o = new float[3];
    private final float[] s = new float[3];
    private final float[] t = new float[3];
    private float cy;
    private float sy;
    private float cp;
    private float sp;

    /** L'image ({@code w} x {@code h}, ARGB, fond transparent) du personnage dont {@code atlas} est peint. */
    public int[] dessiner(Appearance a, Canvas atlas, Cadre cadre, int w, int h) {
        int large = w * FINESSE;
        int haut = h * FINESSE;
        int n = large * haut;
        if (profondeur.length < n) {
            profondeur = new float[n];
            couleur = new int[n];
        }
        Arrays.fill(profondeur, 0, n, Float.MAX_VALUE);
        Arrays.fill(couleur, 0, n, 0);
        double yaw = Math.toRadians(cadre.yaw);
        double pitch = Math.toRadians(cadre.pitch);
        cy = (float) Math.cos(yaw);
        sy = (float) Math.sin(yaw);
        cp = (float) Math.cos(pitch);
        sp = (float) Math.sin(pitch);
        float k = haut / cadre.hauteur;
        BodyType type = a.bodyType();
        for (BoxSpec box : CharacterModelSpec.visible(a)) {
            boite(box, type, atlas, cadre, k, large, haut);
        }
        return reduire(w, h, large);
    }

    private void boite(BoxSpec b, BodyType type, Canvas atlas, Cadre cadre, float k, int large, int haut) {
        float x0 = b.x();
        float y0 = b.y();
        float z0 = b.z();
        float x1 = x0 + b.w();
        float y1 = y0 + b.h();
        float z1 = z0 + b.d();
        float d = b.density();
        float u = b.texU() * d;
        float v = b.texV() * d;
        float w = b.texW() * d;
        float h = b.texH() * d;
        float e = b.texD() * d;
        // origine, vers la fin de la texture en largeur, puis en hauteur : le dépliage des boîtes de Minecraft
        if ((b.faces() & BoxSpec.TOP) != 0) {
            face(b, type, atlas, cadre, k, large, haut, x0, y0, z1, x1, y0, z1, x0, y0, z0, u + e, v, w, e);
        }
        if ((b.faces() & BoxSpec.BOTTOM) != 0) {
            face(b, type, atlas, cadre, k, large, haut, x0, y1, z0, x1, y1, z0, x0, y1, z1, u + e + w, v + e, w, -e);
        }
        if ((b.faces() & BoxSpec.RIGHT) != 0) {
            face(b, type, atlas, cadre, k, large, haut, x0, y0, z1, x0, y0, z0, x0, y1, z1, u, v + e, e, h);
        }
        if ((b.faces() & BoxSpec.FRONT) != 0) {
            face(b, type, atlas, cadre, k, large, haut, x0, y0, z0, x1, y0, z0, x0, y1, z0, u + e, v + e, w, h);
        }
        if ((b.faces() & BoxSpec.LEFT) != 0) {
            face(b, type, atlas, cadre, k, large, haut, x1, y0, z0, x1, y0, z1, x1, y1, z0, u + e + w, v + e, e, h);
        }
        if ((b.faces() & BoxSpec.BACK) != 0) {
            face(b, type, atlas, cadre, k, large, haut, x1, y0, z1, x0, y0, z1, x1, y1, z1, u + 2 * e + w, v + e, w, h);
        }
    }

    /** Un sommet du modèle, tourné et posé sur l'image. */
    private void poser(BoxSpec b, BodyType type, Cadre cadre, float k, int large, int haut, float x, float y, float z, float[] vers) {
        p[0] = x - b.pivotX();
        p[1] = y - b.pivotY();
        p[2] = z - b.pivotZ();
        if (b.isRotated()) {
            tourner(b.rotX(), b.rotY(), b.rotZ());
        }
        p[0] += b.pivotX();
        p[1] += b.pivotY();
        p[2] += b.pivotZ();
        Bone bone = b.bone();
        if (bone.isArm()) {
            tourner(0, 0, bone.isLeft() ? -0.04F : 0.04F);
        }
        float mx = p[0] + bone.pivotX() - cadre.x;
        float my = p[1] + bone.pivotY(type) - cadre.y;
        float mz = p[2] + bone.pivotZ();
        float ex = mx * cy + mz * sy;
        float ez = -mx * sy + mz * cy;
        vers[0] = large / 2F + ex * k;
        vers[1] = haut / 2F + (my * cp - ez * sp) * k;
        vers[2] = (my * sp + ez * cp) * k;
    }

    private void tourner(float rx, float ry, float rz) {
        float x = p[0];
        float y = p[1];
        float z = p[2];
        float c = (float) Math.cos(rx);
        float n = (float) Math.sin(rx);
        float y2 = y * c - z * n;
        z = y * n + z * c;
        c = (float) Math.cos(ry);
        n = (float) Math.sin(ry);
        float x2 = x * c + z * n;
        p[2] = -x * n + z * c;
        c = (float) Math.cos(rz);
        n = (float) Math.sin(rz);
        p[0] = x2 * c - y2 * n;
        p[1] = x2 * n + y2 * c;
    }

    private void face(BoxSpec b, BodyType type, Canvas atlas, Cadre cadre, float k, int large, int haut,
                      float ox, float oy, float oz, float sx, float syy, float sz, float tx, float ty, float tz,
                      float u, float v, float du, float dv) {
        poser(b, type, cadre, k, large, haut, ox, oy, oz, o);
        poser(b, type, cadre, k, large, haut, sx, syy, sz, s);
        poser(b, type, cadre, k, large, haut, tx, ty, tz, t);
        float ax = s[0] - o[0];
        float ay = s[1] - o[1];
        float az = s[2] - o[2];
        float bx = t[0] - o[0];
        float by = t[1] - o[1];
        float bz = t[2] - o[2];
        float det = ax * by - ay * bx;
        if (det < 0.5F) {
            return;                                    // de dos ou par la tranche
        }
        // la normale, vers l'extérieur
        float nx = ay * bz - az * by;
        float ny = az * bx - ax * bz;
        float nz = -det;
        float l = (float) Math.sqrt(nx * nx + ny * ny + nz * nz);
        // lumière à un bout et à l'autre de la face : elle baisse vers les pieds sans marche entre deux boîtes
        eclairer(-nx / l, -ny / l, nz / l, o[1] + ay / 2, cadre, k, haut, lumiere);
        eclairer(-nx / l, -ny / l, nz / l, o[1] + ay / 2 + by, cadre, k, haut, lumiere2);
        float minX = o[0] + Math.min(0, ax) + Math.min(0, bx);
        float maxX = o[0] + Math.max(0, ax) + Math.max(0, bx);
        float minY = o[1] + Math.min(0, ay) + Math.min(0, by);
        float maxY = o[1] + Math.max(0, ay) + Math.max(0, by);
        int x0 = Math.max(0, (int) Math.floor(minX));
        int x1 = Math.min(large - 1, (int) Math.ceil(maxX));
        int y0 = Math.max(0, (int) Math.floor(minY));
        int y1 = Math.min(haut - 1, (int) Math.ceil(maxY));
        float ix = by / det;
        float iy = -bx / det;
        float jx = -ay / det;
        float jy = ax / det;
        int[] texture = atlas.pixels();
        int taille = Canvas.DETAIL_SIZE;
        int uMin = (int) Math.floor(Math.min(u, u + du) + 0.01F);
        int uMax = (int) Math.ceil(Math.max(u, u + du) - 0.01F) - 1;
        int vMin = (int) Math.floor(Math.min(v, v + dv) + 0.01F);
        int vMax = (int) Math.ceil(Math.max(v, v + dv) - 0.01F) - 1;
        for (int y = y0; y <= y1; y++) {
            float py = y + 0.5F - o[1];
            for (int x = x0; x <= x1; x++) {
                float px = x + 0.5F - o[0];
                float q = px * ix + py * iy;
                float r = px * jx + py * jy;
                if (q < 0 || q > 1 || r < 0 || r > 1) {
                    continue;
                }
                int i = y * large + x;
                float z = o[2] + q * az + r * bz;
                if (z >= profondeur[i]) {
                    continue;
                }
                int tu = Math.max(uMin, Math.min(uMax, (int) (u + q * du)));
                int tv = Math.max(vMin, Math.min(vMax, (int) (v + r * dv)));
                int c = texture[tv * taille + tu];
                if (c >>> 24 < 26) {
                    continue;
                }
                profondeur[i] = z;
                couleur[i] = 0xFF000000
                        | Math.min(255, (int) ((c >> 16 & 255) * (lumiere[0] + (lumiere2[0] - lumiere[0]) * r))) << 16
                        | Math.min(255, (int) ((c >> 8 & 255) * (lumiere[1] + (lumiere2[1] - lumiere[1]) * r))) << 8
                        | Math.min(255, (int) ((c & 255) * (lumiere[2] + (lumiere2[2] - lumiere[2]) * r)));
            }
        }
    }

    /** La lumière d'une face à la ligne {@code y} de l'image (17,07 unités du modèle par bloc, les pieds à 24). */
    private static void eclairer(float nx, float ny, float nz, float y, Cadre cadre, float k, int haut, float[] rgb) {
        StudioLight.eclairer(nx, ny, nz, (24 - ((y - haut / 2F) / k + cadre.y)) / 17.07F, rgb);
    }

    /** Moyenne des points de chaque pixel ; le bord du personnage devient transparent petit à petit. */
    private int[] reduire(int w, int h, int large) {
        int[] image = new int[w * h];
        for (int y = 0; y < h; y++) {
            for (int x = 0; x < w; x++) {
                int r = 0;
                int g = 0;
                int b = 0;
                int plein = 0;
                for (int j = 0; j < FINESSE; j++) {
                    int i = (y * FINESSE + j) * large + x * FINESSE;
                    for (int q = 0; q < FINESSE; q++) {
                        int c = couleur[i + q];
                        if (c != 0) {
                            plein++;
                            r += c >> 16 & 255;
                            g += c >> 8 & 255;
                            b += c & 255;
                        }
                    }
                }
                if (plein > 0) {
                    image[y * w + x] = 255 * plein / (FINESSE * FINESSE) << 24 | r / plein << 16 | g / plein << 8 | b / plein;
                }
            }
        }
        return image;
    }
}
