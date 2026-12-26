import fr.heraliz.airstrike.client.fx.*;
import java.awt.image.BufferedImage;
import java.util.*;
/**
 * Ce que l'écran de fumée et le gaz cachent, avant (BigSmokeParticle d'origine) et maintenant (Nuee) : part cachée le long du regard, pour des pieds, un
 * torse et une tête, à 5, 20 et 60 blocs, de dehors vers dedans, de dedans vers dehors et à travers ; puis le contour du nuage. Le brouillard quand on
 * est dedans (CloudFog) s'ajoute, il n'est pas compté. Lancé par opacite.py, qui met ici les réglages lus dans NueeRendu.
 */
public class Opacite {
    static BufferedImage neuve; static BufferedImage[] vieilles = new BufferedImage[4];
    static double[] lire(BufferedImage im, double u, double v) {            // bilinéaire : r g b a
        double x = Math.max(0, Math.min(im.getWidth() - 1.001, u * im.getWidth() - 0.5)), y = Math.max(0, Math.min(im.getHeight() - 1.001, v * im.getHeight() - 0.5));
        int i = (int) x, j = (int) y; double fx = x - i, fy = y - j; double[] r = new double[4];
        for (int k = 0; k < 4; k++) { int c = i + (k & 1), l = j + (k >> 1); double w = ((k & 1) == 0 ? 1 - fx : fx) * ((k >> 1) == 0 ? 1 - fy : fy); int p = im.getRGB(c, l); r[0] += w * (p >> 16 & 255); r[1] += w * (p >> 8 & 255); r[2] += w * (p & 255); r[3] += w * (p >>> 24); }
        for (int k = 0; k < 4; k++) r[k] /= 255; return r; }
    static final class V { double x, y, z, xo, yo, zo, vx, vy, vz, base, roll, rise, max; int age, vie, im; }
    static List<V> vieux = new ArrayList<>(); static Random R = new Random(5);
    static void naitreV(double x, double y, double z, double vx, double vy, double vz, double size, int vie, double rise, double a) { V p = new V(); p.x = p.xo = x; p.y = p.yo = y; p.z = p.zo = z; p.vx = vx; p.vy = vy; p.vz = vz; p.base = size; p.rise = rise; p.max = a; p.vie = Math.max(4, (int) (vie * (0.85 + R.nextFloat() * 0.3))); p.roll = R.nextFloat() * 6.283; p.im = R.nextInt(4); vieux.add(p); }
    static void bouffeeN(Nuee n, double x, double y, double z, double vx, double vy, double vz, double size, int life, double rise, double al) {
        int vie = Math.max(4, (int) (life * (0.85f + n.r() * 0.3f)));
        int i = n.naitre(Nuee.BOUFFEE, Nuee.I_BOUFFEE + (int) (n.r() * 8), Nuee.FUMEE, x, y, z, vx, vy, vz, vie, true);
        REGLAGE
    }
    static double ax, ay, az, lx, lz, hx, hy, hz, dx, dy, dz, portee, reste; static double[] q = new double[4 * 9]; static int k;
    static void sommet(float x, float y, float z, float al, float u, float v, float us) {
        int o = k * 9; q[o] = x; q[o + 1] = y; q[o + 2] = z; q[o + 3] = al; q[o + 4] = u; q[o + 5] = v; q[o + 6] = us; if (++k < 4) return; k = 0;
        for (int t = 0; t < 2; t++) {
            int a = 0, b = t == 0 ? 9 : 18, c = t == 0 ? 18 : 27;
            double e1x = q[b] - q[a], e1y = q[b + 1] - q[a + 1], e1z = q[b + 2] - q[a + 2], e2x = q[c] - q[a], e2y = q[c + 1] - q[a + 1], e2z = q[c + 2] - q[a + 2];
            double px = dy * e2z - dz * e2y, py = dz * e2x - dx * e2z, pz = dx * e2y - dy * e2x, det = e1x * px + e1y * py + e1z * pz; if (Math.abs(det) < 1e-12) continue;
            double tx = -q[a], ty = -q[a + 1], tz = -q[a + 2], uu = (tx * px + ty * py + tz * pz) / det; if (uu < 0 || uu > 1) continue;
            double qx = ty * e1z - tz * e1y, qy = tz * e1x - tx * e1z, qz = tx * e1y - ty * e1x, vv = (dx * qx + dy * qy + dz * qz) / det; if (vv < 0 || uu + vv > 1) continue;
            double s = (e2x * qx + e2y * qy + e2z * qz) / det; if (s <= 0.05 || s > portee) continue;
            double w = 1 - uu - vv, alp = q[a + 3] * w + q[b + 3] * uu + q[c + 3] * vv, tu = q[a + 4] * w + q[b + 4] * uu + q[c + 4] * vv, tv = q[a + 5] * w + q[b + 5] * uu + q[c + 5] * vv;
            double[] t4 = lire(neuve, tu, tv); double moy = (t4[0] + t4[1] + t4[2]) / 3, u0 = q[6], usb = u0 > 0.004 ? 0.5 * (1 - u0) - u0 / 0.34 : 10;
            reste *= 1 - t4[3] * alp * Math.max(0, Math.min(1, t4[3] * (0.88 + 3.38 * moy) + usb)); return;
        }
    }
    static double[] mesure(boolean gaz, Nuee n, double ex, double ey, double ez, double cx, double cy, double cz) {
        dx = cx - ex; dy = cy - ey; dz = cz - ez; portee = Math.sqrt(dx * dx + dy * dy + dz * dz); dx /= portee; dy /= portee; dz /= portee;
        // la caméra regarde le torse
        double tx = cx - ex, ty = 1.1 - ey, tz = cz - ez, l = Math.sqrt(tx * tx + ty * ty + tz * tz); ax = tx / l; ay = ty / l; az = tz / l; double h = Math.hypot(ax, az); lx = az / h; lz = -ax / h; hx = ay * lz; hy = az * lx - ax * lz; hz = -ay * lx;
        reste = 1;
        for (V p : vieux) {
            double px = (p.x + p.xo) / 2 - ex, py = (p.y + p.yo) / 2 - ey, pz = (p.z + p.zo) / 2 - ez, d = Math.sqrt(px * px + py * py + pz * pz), t = p.age / (double) p.vie, g = 1 - (1 - t) * (1 - t), qs = p.base * (0.45 + 0.75 * g);
            double near = Math.max(0, Math.min(1, (d - qs * 0.35) / (qs * 0.8))); if (near <= 0.02) continue;
            double al = p.max * Math.min(1, t / 0.08) * Math.max(0, Math.min(1, (1 - t) / 0.55)) * near * near * (3 - 2 * near);
            double s = (px * ax + py * ay + pz * az) / (dx * ax + dy * ay + dz * az); if (s <= 0.05 || s > portee) continue;
            double rx = dx * s - px, ry = dy * s - py, rz = dz * s - pz, X = -(rx * lx + rz * lz), Y = rx * hx + ry * hy + rz * hz, c = Math.cos(p.roll), si = Math.sin(p.roll), A = (X * c + Y * si) / qs, B = (-X * si + Y * c) / qs;
            if (Math.abs(A) > 1 || Math.abs(B) > 1) continue; double a = al * lire(vieilles[p.im], A * 0.5 + 0.5, 0.5 - B * 0.5)[3]; if (a >= 0.1) reste *= 1 - a;
        }
        double avant = 1 - reste; reste = 1; k = 0;
        List<float[]> v = new ArrayList<>();
        n.dessiner(ex, ey, ez, (float) ax, (float) ay, (float) az, (float) lx, 0f, (float) lz, (float) hx, (float) hy, (float) hz, 0.5f, (x, y, z, r, g, b, al, u, w, bl, ci, ch, us, pe, co, sn) -> v.add(new float[]{x, y, z, al, u, w, us}));
        n.plaques((x, y, z, r, g, b, al, u, w, bl, ci, ch, us, pe, co, sn) -> v.add(new float[]{x, y, z, al, u, w, us}));
        for (float[] p : v) sommet(p[0], p[1], p[2], p[3], p[4], p[5], p[6]);
        return new double[]{avant, 1 - reste};
    }
    public static void main(String[] a) throws Exception {
        neuve = javax.imageio.ImageIO.read(new java.io.File(a[0])); for (int i = 0; i < 4; i++) vieilles[i] = javax.imageio.ImageIO.read(new java.io.File(a[1] + "/smoke_" + i + ".png"));
        int pire = 0;
        for (boolean gaz : new boolean[]{false, true}) {
            Nuee n = new Nuee(); vieux.clear(); double rayon = gaz ? 7.5 : 6.5;
            Map<String, List<double[]>> m = new LinkedHashMap<>();
            Nuee.Decor dec = new Nuee.Decor() { public float sol(double x, double y, double z) { return 0f; } public int lumiere(double x, double y, double z) { return 15; } };
            for (int t = 0; t < 900; t++) {
                double r = gaz ? rayon * (0.45 + 0.55 * Math.min(1, t / 120.0)) : rayon, kk = Math.min(1, t / (gaz ? 60.0 : 10.0));
                if (R.nextFloat() < (gaz ? 0.36 : 0.42)) {
                    double an = R.nextDouble() * 6.2832, d = (gaz ? r : r * 0.9) * Math.sqrt(R.nextDouble()), x = Math.cos(an) * d, z = Math.sin(an) * d, y = gaz ? 0.3 + R.nextFloat() * 1.2 : 0.6 + R.nextFloat() * 3.6, sz = gaz ? 3.6 + R.nextFloat() * 3 : 4.2 + R.nextFloat() * 2.6, e = gaz ? 0.02 : 0.03;
                    int v = gaz ? 150 + R.nextInt(70) : 200 + R.nextInt(80); double wx = (R.nextFloat() - 0.5) * e, wz = (R.nextFloat() - 0.5) * e, ri = gaz ? 0.003 : 0.01, al = (gaz ? 0.78 : 0.95) * kk;
                    naitreV(x, y, z, wx, 0, wz, sz, v, ri, al); bouffeeN(n, x, y, z, wx, 0, wz, sz, v, ri, al);
                }
                for (Iterator<V> it = vieux.iterator(); it.hasNext(); ) { V p = it.next(); p.xo = p.x; p.yo = p.y; p.zo = p.z; if (p.age++ >= p.vie) { it.remove(); continue; } p.vy += p.rise * 0.05; p.vx *= 0.96; p.vy *= 0.96; p.vz *= 0.96; p.x += p.vx; p.y += p.vy; p.z += p.vz; }
                n.tick(dec);
                if (t < 260 || t % 20 != 0) continue;
                for (double dist : new double[]{5, 20, 60}) for (int az_ = 0; az_ < 12; az_++) {
                    double an = az_ * Math.PI / 6 + 0.1;
                    for (int c = 0; c < 3; c++) {          // cible au milieu du nuage ; juste derrière lui ; l'oeil au milieu, la cible dehors
                        double tx = c == 0 ? 0 : c == 1 ? -Math.cos(an) * (rayon + 1) : Math.cos(an) * dist, tz = c == 0 ? 0 : c == 1 ? -Math.sin(an) * (rayon + 1) : Math.sin(an) * dist, ex = c == 2 ? 0 : tx + Math.cos(an) * dist, ez = c == 2 ? 0 : tz + Math.sin(an) * dist;
                        for (double h : new double[]{0.12, 1.1, 1.7}) m.computeIfAbsent((gaz ? "gaz   " : "fumée ") + (c == 0 ? "vers dedans  " : c == 1 ? "à travers    " : "de l'intérieur ") + String.format("%2.0f blocs ", dist) + (h < 0.5 ? "pieds" : h < 1.5 ? "torse" : "tête "), q0 -> new ArrayList<>()).add(mesure(gaz, n, ex, 1.62, ez, tx, h, tz));
                    }
                }
            }
            // contour du nuage : cible décalée de côté, vue à 20 et 60 blocs
            for (double dist : new double[]{20, 60}) { StringBuilder b = new StringBuilder((gaz ? "gaz" : "fumée") + " vu de côté à " + (int) dist + " blocs, torse, écart au centre : ");
                for (double cote : new double[]{4, 6, 7, 8, 9, 10, 12}) { double sv = 0, sn = 0; for (int az_ = 0; az_ < 12; az_++) { double an = az_ * Math.PI / 6; double tx = -Math.sin(an) * cote, tz = Math.cos(an) * cote; double[] w = mesure(gaz, n, tx + Math.cos(an) * dist, 1.62, tz + Math.sin(an) * dist, tx, 1.1, tz); sv += w[0]; sn += w[1]; } b.append(String.format("%.0f: %.2f/%.2f  ", cote, sv / 12, sn / 12)); }
                System.out.println(b); }
            for (var e : m.entrySet()) {
                double[] v = new double[e.getValue().size()], w = new double[v.length]; double mv = 0, mw = 0; for (int i = 0; i < v.length; i++) { v[i] = e.getValue().get(i)[0]; w[i] = e.getValue().get(i)[1]; mv += v[i]; mw += w[i]; } Arrays.sort(v); Arrays.sort(w); int c = v.length / 10;
                boolean ok = mw / w.length >= mv / v.length - 0.002 && w[c] >= v[c] - 0.005; if (!ok) pire++;
                System.out.printf("%s caché : avant %.3f, maintenant %.3f ; dans les 10 %% pires cas : %.3f, %.3f %s%n", e.getKey(), mv / v.length, mw / w.length, v[c], w[c], ok ? "ok" : "MOINS QU'AVANT");
            }
        }
        System.out.println(pire + " cas moins opaques qu'avant");
    }
}
