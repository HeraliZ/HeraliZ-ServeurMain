package fr.heraliz.evenements.cargo;

import fr.heraliz.evenements.soldats.SupportMobile;
import net.minecraft.world.phys.Vec3;

/**
 * Le cargo à l'ancre pour ses gardes : ponts, murs et regards lus dans la grille du navire ({@link Coque}), la même des deux côtés. Il ne bouge pas : l'heure ne sert à rien ici. Repère :
 * x vers l'avant, y = 0 à la surface de la mer, z vers tribord.
 */
public final class SupportCargo implements SupportMobile {
    public static final String ID = "cargo";
    private final CargoAncre a;
    private final Coque c;

    public SupportCargo(CargoAncre a, Coque c) {
        this.a = a;
        this.c = c;
    }

    @Override
    public String id() {
        return ID;
    }

    @Override
    public Vec3 versMonde(double x, double y, double z, double temps) {
        return a.versMonde(x, y, z);
    }

    @Override
    public Vec3 versLocal(double x, double y, double z, double temps) {
        return a.versNavire(x, y, z);
    }

    /** Comme yRot : 0 = l'avant du repère (+x du navire) vers le sud. */
    @Override
    public float cap(double temps) {
        return a.quart() * 90 - 90;
    }

    /** Plus haut dessus de pont entre y - 1,1 et y + 1,1 sous ce point ; NaN : le vide, ou pas la place de se tenir debout. */
    @Override
    public double sol(double x, double y, double z) {
        int ix = floor(x), iz = floor(z);
        double sx = (x - ix) * 16, sz = (z - iz) * 16, haut = Double.NaN;
        for (int j = floor(y - 1.1) - 1; j <= floor(y + 1.1); j++) {
            byte[] b = c.boites(ix, j, iz);
            if (b == null) continue;
            for (int i = 0; i < b.length; i += 6) {
                if (sx < b[i] || sx >= b[i + 3] || sz < b[i + 2] || sz >= b[i + 5]) continue;
                double h = j + b[i + 4] / 16.0;
                if (h >= y - 1.1 && h <= y + 1.1 && !(h <= haut) && libre(x, h + .02, z, .05, 1.8)) haut = h;
            }
        }
        return haut;
    }

    /** Aucune matière dans la colonne de demi-largeur r, de y à y + h. */
    private boolean libre(double x, double y, double z, double r, double h) {
        for (int j = floor(y); j <= floor(y + h); j++) {
            for (int i = floor(x - r); i <= floor(x + r); i++) {
                for (int k = floor(z - r); k <= floor(z + r); k++) {
                    byte[] b = c.boites(i, j, k);
                    if (b == null) continue;
                    double x0 = (x - r - i) * 16, x1 = (x + r - i) * 16, y0 = (y - j) * 16, y1 = (y + h - j) * 16, z0 = (z - r - k) * 16, z1 = (z + r - k) * 16;
                    for (int q = 0; q < b.length; q += 6) {
                        if (x1 > b[q] && x0 < b[q + 3] && y1 > b[q + 1] && y0 < b[q + 4] && z1 > b[q + 2] && z0 < b[q + 5]) return false;
                    }
                }
            }
        }
        return true;
    }

    /** Un homme (60 cm de large) marche-t-il tout droit de l'un à l'autre ? Un pas tous les 25 cm, marches et escaliers compris. */
    @Override
    public boolean passe(double x0, double y0, double z0, double x1, double y1, double z1) {
        double dx = x1 - x0, dz = z1 - z0, l = Math.sqrt(dx * dx + dz * dz), y = y0;
        int n = Math.max(1, (int) Math.ceil(l / .25));
        for (int i = 1; i <= n; i++) {
            double f = (double) i / n, x = x0 + dx * f, z = z0 + dz * f, s = sol(x, y, z);
            if (Double.isNaN(s) || Math.abs(s - y) > .62 || !libre(x, s + .62, z, .28, 1.15)) return false;
            y = s;
        }
        return Math.abs(y - y1) < 1.1;
    }

    /** Fraction du trajet où la première matière l'arrête, -1 : libre. */
    @Override
    public double arret(double x0, double y0, double z0, double x1, double y1, double z1) {
        double dx = x1 - x0, dy = y1 - y0, dz = z1 - z0;
        int i = floor(x0), j = floor(y0), k = floor(z0), sx = dx > 0 ? 1 : -1, sy = dy > 0 ? 1 : -1, sz = dz > 0 ? 1 : -1;
        double tx = pas(x0, dx, i), ty = pas(y0, dy, j), tz = pas(z0, dz, k), px = Math.abs(1 / nn(dx)), py = Math.abs(1 / nn(dy)), pz = Math.abs(1 / nn(dz)), t = 0;
        for (int n = 0; n < 256 && t <= 1; n++) {
            byte[] b = c.boites(i, j, k);
            if (b != null) {
                double m = 2;
                for (int q = 0; q < b.length; q += 6) {
                    m = Math.min(m, boite(x0, y0, z0, dx, dy, dz, i + b[q] / 16.0, j + b[q + 1] / 16.0, k + b[q + 2] / 16.0, i + b[q + 3] / 16.0, j + b[q + 4] / 16.0, k + b[q + 5] / 16.0));
                }
                if (m <= 1) return m;
            }
            if (tx <= ty && tx <= tz) {
                t = tx;
                tx += px;
                i += sx;
            } else if (ty <= tz) {
                t = ty;
                ty += py;
                j += sy;
            } else {
                t = tz;
                tz += pz;
                k += sz;
            }
        }
        return -1;
    }

    private static double nn(double d) {
        return Math.abs(d) < 1e-9 ? 1e-9 : d;
    }

    private static double pas(double o, double d, int i) {
        return Math.abs(d) < 1e-9 ? 1e9 : d > 0 ? (i + 1 - o) / d : (i - o) / d;
    }

    private static double boite(double ox, double oy, double oz, double dx, double dy, double dz, double x0, double y0, double z0, double x1, double y1, double z1) {
        double ix = 1 / nn(dx), iy = 1 / nn(dy), iz = 1 / nn(dz);
        double a = (x0 - ox) * ix, b = (x1 - ox) * ix, t0 = Math.min(a, b), t1 = Math.max(a, b);
        a = (y0 - oy) * iy;
        b = (y1 - oy) * iy;
        t0 = Math.max(t0, Math.min(a, b));
        t1 = Math.min(t1, Math.max(a, b));
        a = (z0 - oz) * iz;
        b = (z1 - oz) * iz;
        t0 = Math.max(t0, Math.min(a, b));
        t1 = Math.min(t1, Math.max(a, b));
        return t1 >= Math.max(t0, 0) && t0 <= 1 ? Math.max(0, t0) : 2;
    }

    private static int floor(double v) {
        int i = (int) v;
        return v < i ? i - 1 : i;
    }
}
