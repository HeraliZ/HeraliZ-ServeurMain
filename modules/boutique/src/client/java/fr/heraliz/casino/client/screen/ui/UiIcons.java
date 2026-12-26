package fr.heraliz.casino.client.screen.ui;

import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.noyau.client.kit.Formes;
import net.minecraft.client.gui.GuiGraphics;
import org.joml.Matrix4f;

/**
 * Icones des boutons des machines, tracees en formes aux bords adoucis d'un pixel d'ecran : nettes a toutes les echelles
 * (avant le 24/12 : petits dessins pixel par pixel). Envoyees au tampon des formes sans le vider ; rien n'est alloue.
 */
public final class UiIcons {
    private UiIcons() {
    }

    public static final int SPEAKER = 0, MUTED = 1, EXPAND = 2, SHRINK = 3, INFO = 4, CLOSE = 5, MINUS = 6, PLUS = 7;

    /** Dessin en cours (fil de rendu seulement). */
    private static VertexConsumer vc;
    private static Matrix4f m;
    private static float ox, oy, k, px;
    private static int c;

    /** Dessine l'icone centree en (cx, cy) ; {@code taille} : cote de la grille de 12 sur laquelle elle est tracee. */
    public static void draw(GuiGraphics g, int icone, float cx, float cy, float taille, int argb) {
        if ((argb >>> 24) == 0) return;
        vc = Formes.tampon(g);
        m = g.pose().last().pose();
        px = Formes.pixel();
        k = taille / 12f;
        ox = cx;
        oy = cy;
        c = argb;
        switch (icone) {
            case SPEAKER, MUTED -> {
                rect(-5.2f, -1.7f, -2.8f, 1.7f);
                quatre(-3f, -1.7f, -3f, 1.7f, 0f, 4.4f, 0f, -4.4f);
                if (icone == SPEAKER) {
                    arc(0.2f, 2.6f);
                    arc(0.2f, 4.9f);
                } else {
                    trait(2f, -1.9f, 5.6f, 1.9f, 1f);
                    trait(5.6f, -1.9f, 2f, 1.9f, 1f);
                }
            }
            case EXPAND, SHRINK -> {
                // quatre coins, vers l'exterieur (agrandir) ou vers l'interieur (revenir)
                float b = icone == EXPAND ? 4.5f : 1.3f, l = icone == EXPAND ? -3f : 3f;
                for (int sx = -1; sx <= 1; sx += 2) {
                    for (int sy = -1; sy <= 1; sy += 2) {
                        float x = sx * b, y = sy * b;
                        rect(Math.min(x, x + sx * l) - (l * sx > 0 ? 0.5f : 0), y - 0.5f, Math.max(x, x + sx * l) + (l * sx > 0 ? 0 : 0.5f), y + 0.5f);
                        rect(x - 0.5f, Math.min(y, y + sy * l), x + 0.5f, Math.max(y, y + sy * l));
                    }
                }
            }
            case INFO -> {
                Formes.disque(vc, m, ox, oy - 3.6f * k, 0.95f * k, c, px);
                rect(-0.7f, -1.6f, 0.7f, 4.4f);
            }
            case CLOSE -> {
                trait(-3f, -3f, 3f, 3f, 1.15f);
                trait(3f, -3f, -3f, 3f, 1.15f);
            }
            case PLUS -> {
                rect(-3f, -0.55f, 3f, 0.55f);
                rect(-0.55f, -3f, 0.55f, -0.55f);
                rect(-0.55f, 0.55f, 0.55f, 3f);
            }
            default -> rect(-3f, -0.55f, 3f, 0.55f);
        }
        vc = null;
    }

    /** Onde du haut-parleur : arc de 96 degres ouvert vers la droite. */
    private static void arc(float x, float r) {
        Formes.arc(vc, m, ox + x * k, oy, (r - 0.5f) * k, (r + 0.5f) * k, 0.25f - 0.134f, 0.25f + 0.134f, c, px);
    }

    /** Rectangle cale sur les pixels de l'ecran (jamais plus fin qu'un pixel). */
    private static void rect(float x0, float y0, float x1, float y1) {
        float a = Formes.caler(ox + x0 * k), b = Formes.caler(oy + y0 * k), d = Formes.caler(ox + x1 * k), e = Formes.caler(oy + y1 * k);
        Formes.rect(vc, m, a, b, Math.max(d, a + px), Math.max(e, b + px), c);
    }

    private static void trait(float x0, float y0, float x1, float y1, float e) {
        float dx = x1 - x0, dy = y1 - y0, l = (float) Math.sqrt(dx * dx + dy * dy);
        float ux = dx / l * e / 2f, uy = dy / l * e / 2f, ax = x0 - ux * 0.6f, ay = y0 - uy * 0.6f, bx = x1 + ux * 0.6f, by = y1 + uy * 0.6f;
        quatre(ax - uy, ay + ux, ax + uy, ay - ux, bx + uy, by - ux, bx - uy, by + ux);
    }

    /** Quadrilatere convexe aux bords adoucis d'un pixel d'ecran vers l'exterieur. */
    private static void quatre(float x0, float y0, float x1, float y1, float x2, float y2, float x3, float y3) {
        float ax = ox + x0 * k, ay = oy + y0 * k, bx = ox + x1 * k, by = oy + y1 * k, dx = ox + x2 * k, dy = oy + y2 * k, ex = ox + x3 * k, ey = oy + y3 * k;
        Formes.quad(vc, m, ax, ay, c, bx, by, c, dx, dy, c, ex, ey, c);
        float mx = (ax + bx + dx + ex) / 4f, my = (ay + by + dy + ey) / 4f;
        bord(ax, ay, bx, by, mx, my);
        bord(bx, by, dx, dy, mx, my);
        bord(dx, dy, ex, ey, mx, my);
        bord(ex, ey, ax, ay, mx, my);
    }

    private static void bord(float x0, float y0, float x1, float y1, float mx, float my) {
        float dx = x1 - x0, dy = y1 - y0, l = (float) Math.sqrt(dx * dx + dy * dy);
        if (l < 1e-3f) return;
        float nx = -dy / l * px * 0.8f, ny = dx / l * px * 0.8f;
        if ((mx - x0) * nx + (my - y0) * ny > 0) {
            nx = -nx;
            ny = -ny;
        }
        int vide = c & 0xFFFFFF;
        Formes.quad(vc, m, x0, y0, c, x1, y1, c, x1 + nx, y1 + ny, vide, x0 + nx, y0 + ny, vide);
    }
}
