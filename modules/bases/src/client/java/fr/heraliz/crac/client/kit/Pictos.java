package fr.heraliz.crac.client.kit;

import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.noyau.client.kit.Formes;
import org.joml.Matrix4f;

/**
 * Pictogrammes des écrans des bases (23/12) : porte, coffre, marteau, bouclier, horloge, terrain, joueurs, croix. Tracés en
 * formes (nets à toutes les échelles, aucune image), centrés en (cx, cy) dans un carré de {@code t} de côté, d'une seule
 * couleur. Envoyés au tampon des formes du noyau ({@link Formes#tampon}) sans le vider.
 */
public final class Pictos {
    private Pictos() {
    }

    /** Porte entrouverte : cadre, battant plein, poignée. */
    public static void porte(VertexConsumer vc, Matrix4f m, float cx, float cy, float t, int argb) {
        float e = t * 0.1F, x0 = cx - t * 0.34F, x1 = cx + t * 0.34F, y0 = cy - t * 0.48F, y1 = cy + t * 0.48F;
        Formes.rect(vc, m, x0, y0, x0 + e, y1, argb);
        Formes.rect(vc, m, x0 + e, y0, x1, y0 + e, argb);
        Formes.rect(vc, m, x1 - e, y0 + e, x1, y1, argb);
        // battant : un quadrilatère en perspective, moins vif que le cadre
        int b = attenue(argb, 0.55F);
        float d = t * 0.1F;
        Formes.quad(vc, m, x0 + e, y0 + e, b, x0 + e, y1, b, x1 - e - t * 0.16F, y1 + d * 0.4F, b, x1 - e - t * 0.16F, y0 + e + d, b);
        Formes.disque(vc, m, x1 - e - t * 0.24F, cy + t * 0.05F, t * 0.055F, argb, Formes.pixel());
    }

    /** Coffre : cuve, couvercle, serrure. */
    public static void coffre(VertexConsumer vc, Matrix4f m, float cx, float cy, float t, int argb) {
        float x0 = cx - t * 0.48F, x1 = cx + t * 0.48F, y0 = cy - t * 0.36F, y1 = cy + t * 0.38F, l = y0 + t * 0.27F, j = t * 0.07F;
        int c = attenue(argb, 0.6F);
        Formes.rect(vc, m, x0 + j, y0, x1 - j, y0 + j, argb);
        Formes.rect(vc, m, x0, y0 + j, x1, l, argb);
        Formes.rect(vc, m, x0, l + j, cx - t * 0.12F, y1, c);
        Formes.rect(vc, m, cx + t * 0.12F, l + j, x1, y1, c);
        Formes.rect(vc, m, cx - t * 0.12F, l + t * 0.27F, cx + t * 0.12F, y1, c);
        Formes.rect(vc, m, cx - t * 0.07F, l, cx + t * 0.07F, l + t * 0.2F, argb);
    }

    /** Marteau : manche en diagonale, tête en travers. */
    public static void marteau(VertexConsumer vc, Matrix4f m, float cx, float cy, float t, int argb) {
        Formes.segment(vc, m, cx - t * 0.36F, cy + t * 0.38F, cx + t * 0.14F, cy - t * 0.12F, t * 0.13F, attenue(argb, 0.75F));
        Formes.segment(vc, m, cx - t * 0.12F, cy - t * 0.32F, cx + t * 0.34F, cy + t * 0.14F, t * 0.24F, argb);
    }

    /** Bouclier plein ; {@code fendu} : traversé d'une fente (base sans protection). */
    public static void bouclier(VertexConsumer vc, Matrix4f m, float cx, float cy, float t, int argb, boolean fendu) {
        float w = t * 0.4F, h = t * 0.48F;
        int b = attenue(argb, 0.7F);
        // moitié gauche plus claire que la droite : le volume se lit même en petit
        Formes.quad(vc, m, cx - w, cy - h * 0.72F, argb, cx - w, cy + h * 0.1F, argb, cx, cy + h * 0.28F, argb, cx, cy - h, argb);
        Formes.quad(vc, m, cx, cy - h, b, cx, cy + h * 0.28F, b, cx + w, cy + h * 0.1F, b, cx + w, cy - h * 0.72F, b);
        Formes.quad(vc, m, cx - w, cy + h * 0.1F, argb, cx - w * 0.62F, cy + h * 0.6F, argb, cx, cy + h, argb, cx, cy + h * 0.28F, argb);
        Formes.quad(vc, m, cx, cy + h * 0.28F, b, cx, cy + h, b, cx + w * 0.62F, cy + h * 0.6F, b, cx + w, cy + h * 0.1F, b);
        if (fendu) {
            int f = 0xFF14161C;
            float e = t * 0.085F;
            Formes.segment(vc, m, cx + w * 0.3F, cy - h * 0.98F, cx - w * 0.22F, cy - h * 0.2F, e, f);
            Formes.segment(vc, m, cx - w * 0.22F, cy - h * 0.2F, cx + w * 0.24F, cy + h * 0.12F, e, f);
            Formes.segment(vc, m, cx + w * 0.24F, cy + h * 0.12F, cx - w * 0.12F, cy + h * 0.95F, e, f);
        }
    }

    /** Horloge : cadran et aiguilles. */
    public static void horloge(VertexConsumer vc, Matrix4f m, float cx, float cy, float t, int argb) {
        float r = t * 0.46F, e = t * 0.1F;
        Formes.arc(vc, m, cx, cy, r - e, r, 0F, 1F, argb, Formes.pixel());
        Formes.segment(vc, m, cx, cy, cx, cy - r * 0.52F, e, argb);
        Formes.segment(vc, m, cx, cy, cx + r * 0.4F, cy + r * 0.22F, e, argb);
    }

    /** Terrain : les quatre coins d'un carré et un point au milieu (l'armoire). */
    public static void terrain(VertexConsumer vc, Matrix4f m, float cx, float cy, float t, int argb) {
        float r = t * 0.46F, l = t * 0.26F, e = t * 0.09F;
        for (int i = -1; i <= 1; i += 2) {
            for (int k = -1; k <= 1; k += 2) {
                float x = cx + i * r, y = cy + k * r;
                Formes.rect(vc, m, Math.min(x, x - i * l), Math.min(y, y - k * e), Math.max(x, x - i * l), Math.max(y, y - k * e), argb);
                Formes.rect(vc, m, Math.min(x, x - i * e), Math.min(y - k * e, y - k * l), Math.max(x, x - i * e), Math.max(y - k * e, y - k * l), argb);
            }
        }
        Formes.disque(vc, m, cx, cy, t * 0.11F, argb, Formes.pixel());
    }

    /** Deux joueurs (buste). */
    public static void joueurs(VertexConsumer vc, Matrix4f m, float cx, float cy, float t, int argb) {
        joueur(vc, m, cx + t * 0.2F, cy - t * 0.04F, t * 0.82F, attenue(argb, 0.5F));
        joueur(vc, m, cx - t * 0.12F, cy + t * 0.04F, t, argb);
    }

    private static void joueur(VertexConsumer vc, Matrix4f m, float cx, float cy, float t, int argb) {
        float px = Formes.pixel();
        Formes.disque(vc, m, cx, cy - t * 0.22F, t * 0.17F, argb, px);
        Formes.arc(vc, m, cx, cy + t * 0.38F, 0F, t * 0.32F, 0.75F, 1F, argb, px);
        Formes.arc(vc, m, cx, cy + t * 0.38F, 0F, t * 0.32F, 0F, 0.25F, argb, px);
    }

    /** Couleur moins opaque. */
    public static int attenue(int argb, float k) {
        return Math.round((argb >>> 24) * k) << 24 | argb & 0xFFFFFF;
    }
}
