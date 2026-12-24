import fr.heraliz.casino.client.render.mesh.Mat;
import fr.heraliz.casino.client.render.mesh.Mesh;
import fr.heraliz.casino.client.render.mesh.MeshBuilder;
import fr.heraliz.casino.client.render.scene.DrawList;
import fr.heraliz.casino.client.render.scene.MachineDesign;
import fr.heraliz.casino.client.render.scene.Pose;
import fr.heraliz.casino.client.render.scene.Scene;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.joml.Vector4f;

import javax.imageio.ImageIO;
import java.awt.Font;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.image.BufferedImage;
import java.io.File;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Apercu des tables du casino hors du jeu, au plus pres du rendu du jeu : vrais modeles (MachineDesign), vraies textures,
 * meme eclairage (deux lumieres des entites de Minecraft, plein eclat), meme lissage des textures (reductions, trilineaire,
 * anisotrope), meme camera (celle de MachineDesign.camera, comme CasinoCamera). Lance par outils/apercu_tables.py.
 * <p>Arguments : ressources (assets/heralizcasino), fichier des vues. Une vue par ligne, champs separes par des points-virgules :
 * sortie.png ; classe ; temps (ticks, -1 = repos) ; "jeu:MODE" ou "vue:ex,ey,ez,tx,ty,tz,champ" ; largeur ; hauteur ; options (mots separes
 * par des espaces : sol, mur, pixel ou net (police des textes : celle du jeu, ou Oswald gras), detail=0.5, corps (carrosserie seule), separe (blackjack : deux mains)).
 * "compter;classe" ecrit le nombre de faces (carrosserie pleine, allegee au-dela de 24 blocs, pieces animees).
 * "controler;classe" cherche les faces visibles posees l'une sur l'autre (elles scintilleraient dans le jeu).
 */
public final class ApercuTables {
    static final int SS = 2;
    static int W, H;
    static float[] col, zb;
    static Path res;
    static String atlasName;
    static final Map<String, Tex> IMAGES = new HashMap<>();
    static final Matrix4f VP = new Matrix4f();
    static final Vector3f CAM = new Vector3f();
    static final Vector3f L0 = new Vector3f(0.2f, 1f, -0.7f).normalize(), L1 = new Vector3f(-0.2f, 1f, 0.7f).normalize();

    /** Image et ses reductions (comme HDTexture : quatre au plus). */
    static final class Tex {
        final int[][] mips;
        final int w, h;

        Tex(BufferedImage im, int levels) {
            w = im.getWidth();
            h = im.getHeight();
            List<int[]> out = new ArrayList<>();
            out.add(im.getRGB(0, 0, w, h, null, 0, w));
            int cw = w, ch = h;
            while (out.size() <= levels && Math.min(cw, ch) >> 1 >= 8) {
                int[] s = out.get(out.size() - 1);
                int nw = cw >> 1, nh = ch >> 1;
                int[] d = new int[nw * nh];
                for (int y = 0; y < nh; y++) {
                    for (int x = 0; x < nw; x++) {
                        int a = s[y * 2 * cw + x * 2], b = s[y * 2 * cw + x * 2 + 1], c = s[(y * 2 + 1) * cw + x * 2], e = s[(y * 2 + 1) * cw + x * 2 + 1];
                        int o = 0;
                        for (int k = 0; k < 32; k += 8) o |= ((((a >>> k) & 255) + ((b >>> k) & 255) + ((c >>> k) & 255) + ((e >>> k) & 255) + 2) >> 2) << k;
                        d[y * nw + x] = o;
                    }
                }
                out.add(d);
                cw = nw;
                ch = nh;
            }
            mips = out.toArray(new int[0][]);
        }

        /** Echantillon bilineaire du niveau l, ajoute a out avec le poids k. */
        void bilinear(float u, float v, int l, float k, float[] out) {
            int cw = w >> l, ch = h >> l;
            float x = u * cw - 0.5f, y = v * ch - 0.5f;
            int x0 = (int) Math.floor(x), y0 = (int) Math.floor(y);
            float fx = x - x0, fy = y - y0;
            int[] m = mips[l];
            int xa = Math.max(0, Math.min(cw - 1, x0)), xb = Math.max(0, Math.min(cw - 1, x0 + 1));
            int ya = Math.max(0, Math.min(ch - 1, y0)), yb = Math.max(0, Math.min(ch - 1, y0 + 1));
            add(m[ya * cw + xa], k * (1 - fx) * (1 - fy), out);
            add(m[ya * cw + xb], k * fx * (1 - fy), out);
            add(m[yb * cw + xa], k * (1 - fx) * fy, out);
            add(m[yb * cw + xb], k * fx * fy, out);
        }

        private static void add(int c, float k, float[] out) {
            out[0] += ((c >> 16) & 255) * k;
            out[1] += ((c >> 8) & 255) * k;
            out[2] += (c & 255) * k;
            out[3] += (c >>> 24) * k;
        }

        /** Trilineaire + anisotrope (4 echantillons au plus), derivees en unites de texture par pixel d'ecran. */
        void sample(float u, float v, float dux, float dvx, float duy, float dvy, float[] out) {
            out[0] = out[1] = out[2] = out[3] = 0;
            float ax = dux * w, ay = dvx * h, bx = duy * w, by = dvy * h;
            float la = (float) Math.sqrt(ax * ax + ay * ay), lb = (float) Math.sqrt(bx * bx + by * by);
            float mx = Math.max(la, lb), mn = Math.max(Math.min(la, lb), mx / 8f);
            int n = mn < 1e-6f ? 1 : Math.max(1, Math.min(4, Math.round(mx / mn)));
            float lod = (float) (Math.log(Math.max(1e-6f, mx / n)) / Math.log(2));
            lod = Math.max(0, Math.min(mips.length - 1, lod));
            int l0 = (int) lod, l1 = Math.min(mips.length - 1, l0 + 1);
            float f = lod - l0;
            float du = la >= lb ? dux : duy, dv = la >= lb ? dvx : dvy;
            for (int i = 0; i < n; i++) {
                float t = (i + 0.5f) / n - 0.5f;
                bilinear(u + du * t, v + dv * t, l0, (1 - f) / n, out);
                if (f > 0.01f) bilinear(u + du * t, v + dv * t, l1, f / n, out);
            }
            for (int i = 0; i < 4; i++) out[i] /= 255f;
        }
    }

    public static void main(String[] a) throws Exception {
        res = Path.of(a[0]);
        for (String line : Files.readAllLines(Path.of(a[1]))) {
            if (line.isBlank() || line.startsWith("#")) continue;
            String[] f = line.split(";");
            for (int i = 0; i < f.length; i++) f[i] = f[i].trim();
            if (f[0].equals("compter")) compter(f[1]);
            else if (f[0].equals("controler")) controler(f[1]);
            else vue(f);
        }
    }

    static MachineDesign<?> design(String cls, float detail) throws Exception {
        String[] c = cls.split(":");
        Class<?> k = Class.forName("fr.heraliz.casino.client.render.scene." + (c[0].contains(".") ? c[0] : "machines." + c[0]));
        MachineDesign<?> d = c.length > 1 ? (MachineDesign<?>) k.getConstructor(int.class).newInstance(Integer.parseInt(c[1])) : (MachineDesign<?>) k.getConstructor().newInstance();
        d.detail = detail;
        return d;
    }

    static int faces(DrawList l) {
        int n = 0;
        for (int i = 0; i < l.size(); i++) if (l.get(i).mesh != null) n += l.get(i).mesh.vertexCount() / 4;
        return n;
    }

    static int textes(DrawList l) {
        int n = 0;
        for (int i = 0; i < l.size(); i++) if (l.get(i).type == DrawList.TEXT) n += l.get(i).text.length() * ((l.get(i).flags & DrawList.T_BOLD) != 0 ? 2 : 1);
        return n;
    }

    static void compter(String cls) throws Exception {
        int[] body = new int[2], repos = new int[2], jeu = new int[2], tx = new int[2];
        for (int i = 0; i < 2; i++) {
            MachineDesign<?> d = design(cls, i == 0 ? 1f : 0.5f);
            DrawList l = new DrawList();
            d.renderBody(l);
            body[i] = faces(l);
            l.clear();
            d.renderAnimatedRaw(Scene.rest(false), d.newView(), l);
            repos[i] = faces(l);
            tx[i] = textes(l);
            for (int t = 0; t < d.demoLength(); t += 10) {
                l.clear();
                d.renderAnimatedRaw(new Scene().set(MachineDesign.DEMO_START + t, 0), d.demoView(t), l);
                jeu[i] = Math.max(jeu[i], faces(l));
            }
        }
        System.out.printf("FACES %-18s carrosserie %5d (loin %5d) | animees au repos %5d (loin %5d) | animees en jeu au plus %5d | lettres au repos %d%n", cls, body[0], body[1],
                repos[0], repos[1], jeu[0], tx[0]);
    }

    /** Une face opaque dans le repere de la machine : sommets, normale, plan, zone de texture (centre). */
    record Face(Vector3f[] p, Vector3f n, float d, float u, float v, String feuille) {
    }

    /** Ecart (1/16 de bloc) sous lequel deux faces paralleles se disputent l'ecran, a une dizaine de blocs. */
    static final float ECART = 0.004f;

    static void controler(String cls) throws Exception {
        MachineDesign<?> d = design(cls, 1f);
        int total = 0;
        java.util.Set<String> vus = new java.util.TreeSet<>();
        for (int t = -1; t < d.demoLength(); t += t < 0 ? 6 : 25) {
            DrawList l = new DrawList();
            d.renderBody(l);
            d.renderAnimatedRaw(t < 0 ? Scene.rest(false) : new Scene().set(MachineDesign.DEMO_START + t, 0), t < 0 ? d.newView() : d.demoView(t), l);
            List<Face> fs = new ArrayList<>();
            for (int i = 0; i < l.size(); i++) if (l.get(i).type == DrawList.SOLID && l.get(i).mesh != null) faces(l.get(i), fs);
            fs.sort((a, b) -> Float.compare(Math.abs(a.d), Math.abs(b.d)));
            for (int i = 0; i < fs.size(); i++) {
                Face a = fs.get(i);
                for (int j = i + 1; j < fs.size() && Math.abs(fs.get(j).d) - Math.abs(a.d) < 0.05f; j++) {
                    Face b = fs.get(j);
                    if (Math.abs(a.n.dot(b.n)) < 0.99995f) continue;
                    float e = 0;
                    for (Vector3f q : b.p) e = Math.max(e, Math.abs(a.n.dot(q) - a.d));
                    if (e > ECART) continue;
                    List<Vector3f> c = commun(a, b);
                    float aire = aire(c, a.n);
                    if (aire < 0.02f) continue;
                    Vector3f m = new Vector3f();
                    for (Vector3f q : c) m.add(q);
                    m.div(c.size());
                    if (!visible(m, a.n, fs) && !visible(m, new Vector3f(a.n).negate(), fs)) continue;
                    String x = String.format("(%.1f %.1f %.1f)", m.x, m.y, m.z);
                    if (vus.add(x)) System.out.printf("SUPERPOSEES %s t=%d : %.2f de surface en %s, normale (%.1f %.1f %.1f), ecart %.4f, textures %s(%.0f,%.0f) et %s(%.0f,%.0f)%n", cls, t, aire, x,
                            a.n.x, a.n.y, a.n.z, e, a.feuille, a.u * 1024, a.v * 1024, b.feuille, b.u * 1024, b.v * 1024);
                    total++;
                }
            }
        }
        System.out.println("CONTROLE " + cls + " : " + vus.size() + " endroit(s) a corriger");
    }

    static void faces(DrawList.Op o, List<Face> out) {
        float[] v = o.mesh.data();
        for (int k = 0; k + 3 < o.mesh.vertexCount(); k += 4) {
            Vector3f[] p = new Vector3f[4];
            float u = 0, w = 0;
            for (int j = 0; j < 4; j++) {
                int b = (k + j) * Mesh.STRIDE;
                p[j] = o.m.transformPosition(new Vector3f(v[b], v[b + 1], v[b + 2]));
                u += v[b + 3] / 4;
                w += v[b + 4] / 4;
            }
            Vector3f n = new Vector3f(p[2]).sub(p[0]).cross(new Vector3f(p[3]).sub(p[1]));
            if (n.lengthSquared() < 1e-8f) continue;
            n.normalize();
            out.add(new Face(p, n, n.dot(p[0]), u, w, o.sheet == null ? "" : o.sheet));
        }
    }

    /** Partie commune de deux faces du meme plan (la seconde decoupee par les bords de la premiere). */
    static List<Vector3f> commun(Face a, Face b) {
        List<Vector3f> c = new ArrayList<>(List.of(b.p));
        for (int i = 0; i < 4 && !c.isEmpty(); i++) {
            Vector3f o = a.p[i], e = new Vector3f(a.p[(i + 1) % 4]).sub(o);
            if (e.lengthSquared() < 1e-8f) continue;
            Vector3f dedans = new Vector3f(a.n).cross(e).normalize();
            List<Vector3f> r = new ArrayList<>();
            for (int j = 0; j < c.size(); j++) {
                Vector3f p = c.get(j), q = c.get((j + 1) % c.size());
                float dp = new Vector3f(p).sub(o).dot(dedans), dq = new Vector3f(q).sub(o).dot(dedans);
                if (dp >= 0) r.add(p);
                if (dp >= 0 != dq >= 0) r.add(new Vector3f(p).lerp(q, dp / (dp - dq)));
            }
            c = r;
        }
        return c;
    }

    static float aire(List<Vector3f> c, Vector3f n) {
        Vector3f s = new Vector3f();
        for (int i = 1; i + 1 < c.size(); i++) s.add(new Vector3f(c.get(i)).sub(c.get(0)).cross(new Vector3f(c.get(i + 1)).sub(c.get(0))));
        return Math.abs(s.dot(n)) / 2;
    }

    /** Un joueur debout autour de la machine (a 3 blocs, yeux entre 1 et 2,2 blocs) voit-il ce point, du cote n ? */
    static boolean visible(Vector3f m, Vector3f n, List<Face> fs) {
        Vector3f o = new Vector3f(n).mul(0.03f).add(m);
        for (int k = 0; k < 24; k++) {
            double a = Math.toRadians(k * 30 + (k / 12) * 15);
            Vector3f oeil = new Vector3f(8 + 48 * (float) Math.sin(a), k < 12 ? 35 : 18, 8 + 48 * (float) Math.cos(a)), r = new Vector3f(oeil).sub(o);
            if (r.dot(n) <= 0.02f * r.length()) continue;
            boolean libre = true;
            for (Face f : fs) {
                float dn = f.n.dot(r);
                if (Math.abs(dn) < 1e-6f) continue;
                float t = (f.d - f.n.dot(o)) / dn;
                if (t <= 1e-4f || t >= 1) continue;
                Vector3f h = new Vector3f(r).mul(t).add(o);
                boolean plus = true, moins = true;
                for (int i = 0; i < 4; i++) {
                    float c = new Vector3f(f.p[(i + 1) % 4]).sub(f.p[i]).cross(new Vector3f(h).sub(f.p[i])).dot(f.n);
                    plus &= c >= -1e-6f;
                    moins &= c <= 1e-6f;
                }
                if (plus || moins) {
                    libre = false;
                    break;
                }
            }
            if (libre) return true;
        }
        return false;
    }

    static void vue(String[] f) throws Exception {
        String opts = " " + (f.length > 6 ? f[6] : "") + " ";
        float detail = opts.contains(" detail=0.5 ") ? 0.5f : 1f;
        MachineDesign<?> d = design(f[1], detail);
        float t = Float.parseFloat(f[2]);
        int ow = Integer.parseInt(f[4]), oh = Integer.parseInt(f[5]);
        W = ow * SS;
        H = oh * SS;
        atlasName = d.atlas;
        Scene s = t < 0 ? Scene.rest(false) : new Scene().set(MachineDesign.DEMO_START + (long) t, t - (long) t);
        Object v = opts.contains(" separe ") ? mainsSeparees() : t < 0 ? d.newView() : d.demoView(t);
        DrawList list = new DrawList();
        MachineDesign.Shot shot = new MachineDesign.Shot();
        if (f[3].startsWith("jeu:")) {
            d.cameraRaw(v, s, Integer.parseInt(f[3].substring(4)), shot);
        } else {
            String[] q = f[3].substring(4).split(",");
            float[] e = new float[7];
            for (int i = 0; i < 7; i++) e[i] = Float.parseFloat(q[i]);
            shot.set(e[0], e[1], e[2], e[3], e[4], e[5], e[6]);
        }
        s.camX = shot.ex;
        s.camY = shot.ey;
        s.camZ = shot.ez;
        d.renderBody(list);
        if (!opts.contains(" corps ")) d.renderAnimatedRaw(s, v, list);
        CAM.set(shot.ex, shot.ey, shot.ez);
        float fov = shot.fov;
        VP.setPerspective((float) Math.toRadians(fov), W / (float) H, 0.8f, 2000f).lookAt(CAM.x, CAM.y, CAM.z, shot.tx, shot.ty, shot.tz, 0, 1, 0);
        col = new float[W * H * 3];
        zb = new float[W * H];
        java.util.Arrays.fill(zb, Float.MAX_VALUE);
        for (int i = 0; i < W * H; i++) {
            col[i * 3] = 0.03f;
            col[i * 3 + 1] = 0.03f;
            col[i * 3 + 2] = 0.045f;
        }
        List<Mesh> sols = new ArrayList<>();
        if (opts.contains(" sol ")) sols.add(sol(opts.contains(" mur ")));
        // chaque fil dessine sa bande de l'image (toutes les faces, dans l'ordre)
        int fils = Math.max(1, Integer.getInteger("fils", 2));
        Thread[] th = new Thread[fils];
        String style = opts.contains(" net ") ? "net" : "pixel";
        // textures et textes prepares avant (un seul fil)
        List<Tex> txt = new ArrayList<>();
        for (int i = 0; i < list.size(); i++) {
            DrawList.Op o = list.get(i);
            if (o.mesh != null) {
                image(o.sheet, false);
                image(o.sheet, true);
            }
            if (o.sprite != null) sprite(o);
            txt.add(o.type == DrawList.TEXT ? texte(o, style) : null);
        }
        if (!sols.isEmpty()) fichier(System.getProperty("sol", ""), 5);
        for (int k = 0; k < fils; k++) {
            int y0 = H * k / fils, y1 = H * (k + 1) / fils;
            th[k] = new Thread(() -> new Band(y0, y1).draw(list, sols, txt));
            th[k].start();
        }
        for (Thread x : th) x.join();
        BufferedImage img = new BufferedImage(ow, oh, BufferedImage.TYPE_INT_RGB);
        for (int y = 0; y < oh; y++) {
            for (int x = 0; x < ow; x++) {
                float r = 0, g = 0, b = 0;
                for (int dy = 0; dy < SS; dy++) {
                    for (int dx = 0; dx < SS; dx++) {
                        int i = ((y * SS + dy) * W + x * SS + dx) * 3;
                        r += Math.min(1, col[i]);
                        g += Math.min(1, col[i + 1]);
                        b += Math.min(1, col[i + 2]);
                    }
                }
                float n = SS * SS;
                img.setRGB(x, y, (b8(r / n) << 16) | (b8(g / n) << 8) | b8(b / n));
            }
        }
        File out = new File(f[0]);
        if (out.getParentFile() != null) out.getParentFile().mkdirs();
        ImageIO.write(img, "png", out);
        System.out.println("ecrit " + out);
    }

    /** Blackjack, option "separe" : deux huit separes, trois cartes par main, le croupier saute (place des totaux et resultats). */
    static Object mainsSeparees() {
        fr.heraliz.casino.client.render.scene.machines.BlackjackView v = new fr.heraliz.casino.client.render.scene.machines.BlackjackView();
        int[] deck = {7, 18, 20, 50, 2, 16, 21, 34, 9, 22, 35};
        int[] k = {0};
        java.util.function.IntSupplier pioche = () -> deck[k[0]++ % deck.length];
        long t0 = MachineDesign.DEMO_START;
        v.table.start(250, t0, pioche);
        v.table.split(t0 + 45, pioche);
        v.table.hit(t0 + 70, pioche);
        v.table.stand(t0 + 90, pioche);
        v.table.hit(t0 + 110, pioche);
        v.table.stand(t0 + 130, pioche);
        return v;
    }

    static int b8(float v) {
        return Math.max(0, Math.min(255, Math.round(v * 255)));
    }

    /** Sol en dalles de 16 px (et mur du fond), eclaires par la lampe de la machine : seulement pour situer la machine. */
    static Mesh sol(boolean mur) {
        MeshBuilder b = new MeshBuilder();
        Mat m = Mat.fit(-1.5f, -1.5f, 1027, 1027);
        int st = 8;
        for (int x = -160; x < 176; x += st) {
            for (int z = mur ? -24 : -160; z < 128; z += st) {
                float u0 = Math.floorMod(x, 64) / 64f, v0 = Math.floorMod(z, 64) / 64f, u1 = u0 + st / 64f, v1 = v0 + st / 64f;
                float[][] c = {l(x, z + st), l(x + st, z + st), l(x + st, z), l(x, z)};
                b.polyColored(new float[][]{{x, 0, z + st}, {x + st, 0, z + st}, {x + st, 0, z}, {x, 0, z}},
                        new float[][]{{m.u(u0), m.v(v1)}, {m.u(u1), m.v(v1)}, {m.u(u1), m.v(v0)}, {m.u(u0), m.v(v0)}}, null, new float[]{0, 1, 0}, c);
            }
            if (mur) {
                for (int y = 0; y < 96; y += st) {
                    float u0 = Math.floorMod(x, 64) / 64f, v0 = 1 - Math.floorMod(y, 64) / 64f, u1 = u0 + st / 64f, v1 = v0 - st / 64f;
                    float k = 0.62f;
                    float[][] c = {lm(x, y, k), lm(x + st, y, k), lm(x + st, y + st, k), lm(x, y + st, k)};
                    b.polyColored(new float[][]{{x, y, -24}, {x + st, y, -24}, {x + st, y + st, -24}, {x, y + st, -24}},
                            new float[][]{{m.u(u0), m.v(v0)}, {m.u(u1), m.v(v0)}, {m.u(u1), m.v(v1)}, {m.u(u0), m.v(v1)}}, null, new float[]{0, 0, 1}, c);
                }
            }
        }
        return b.build();
    }

    static float[] l(float x, float z) {
        float d = (float) Math.hypot(x - 8, (z - 4) * 1.1f);
        float k = 0.12f + 0.5f * (float) Math.exp(-d * d / (70f * 70f));
        return new float[]{k, k * 0.96f, k * 0.9f};
    }

    static float[] lm(float x, float y, float q) {
        float d = (float) Math.hypot(x - 8, (y - 26) * 1.2f);
        float k = q * (0.1f + 0.4f * (float) Math.exp(-d * d / (60f * 60f)));
        return new float[]{k, k * 0.95f, k * 0.9f};
    }

    static Tex fichier(String chemin, int levels) {
        return IMAGES.computeIfAbsent("@" + chemin, f -> {
            try {
                Path p = Path.of(chemin);
                return !chemin.isEmpty() && Files.isRegularFile(p) ? new Tex(ImageIO.read(p.toFile()), levels) : null;
            } catch (IOException e) {
                return null;
            }
        });
    }

    /** Atlas de la machine (null), feuille commune ("/recup") ou feuille de la machine ("nom"), et son calque _glow. */
    static Tex image(String sheet, boolean glow) {
        String base = sheet == null ? atlasName : sheet.startsWith("/") ? sheet.substring(1) : atlasName + "_" + sheet;
        return fichier(res.resolve("textures/machine/" + base + (glow ? "_glow" : "") + ".png").toString(), 4);
    }

    static Tex sprite(DrawList.Op o) {
        return fichier(res.resolve(o.sprite.path()).toString(), 4);
    }

    // =================================================================== textes
    static BufferedImage ascii;
    static Font net;
    /** Un texte dessine : finesse (points de texture par unite de police). */
    static final int TS = 8;

    /** Texte en image : police du jeu (pixel) ou celle de -Dpolice (net). La largeur est rangee dans o.len, la hauteur dans o.width. */
    static Tex texte(DrawList.Op o, String style) {
        try {
            boolean bold = (o.flags & DrawList.T_BOLD) != 0, outline = (o.flags & DrawList.T_OUTLINE) != 0;
            int c = 0xFF000000 | ((int) (o.r * 255) << 16) | ((int) (o.g * 255) << 8) | (int) (o.b * 255), oc = 0xFF000000 | o.outline;
            String s = o.text;
            if (style.equals("net")) {
                if (net == null) net = Font.createFont(Font.TRUETYPE_FONT, new File(System.getProperty("police")));
                // capitales de 7 unites, comme la police du jeu
                double cap = net.deriveFont(100f).createGlyphVector(new java.awt.font.FontRenderContext(null, true, true), "H").getVisualBounds().getHeight();
                Font f = net.deriveFont((float) (7 * grand() * TS * 100 / cap));
                BufferedImage tmp = new BufferedImage(8, 8, BufferedImage.TYPE_INT_ARGB);
                Graphics2D g = tmp.createGraphics();
                g.setFont(f);
                int w = g.getFontMetrics().stringWidth(s);
                g.dispose();
                int pad = 2 * TS;
                // capitales centrees 3,5 unites sous le haut de la ligne, accents et jambages compris dans l'image
                int base = pad + Math.round((3.5f + 3.5f * grand()) * TS);
                BufferedImage im = new BufferedImage(w + 2 * pad, 14 * TS + 2 * pad, BufferedImage.TYPE_INT_ARGB);
                g = im.createGraphics();
                g.setRenderingHint(RenderingHints.KEY_TEXT_ANTIALIASING, RenderingHints.VALUE_TEXT_ANTIALIAS_ON);
                g.setRenderingHint(RenderingHints.KEY_FRACTIONALMETRICS, RenderingHints.VALUE_FRACTIONALMETRICS_ON);
                g.setFont(f);
                if (outline) {
                    g.setColor(new java.awt.Color(oc));
                    for (int dx = -1; dx <= 1; dx++) for (int dy = -1; dy <= 1; dy++) g.drawString(s, pad + dx * TS * 0.7f, base + dy * TS * 0.7f);
                }
                g.setColor(new java.awt.Color(c));
                g.drawString(s, pad, base);
                g.dispose();
                o.len = w / (float) TS;
                o.width = 14;
                return new Tex(im, 5);
            }
            if (ascii == null) ascii = ImageIO.read(new File(System.getProperty("ascii")));
            int w = 0;
            for (int i = 0; i < s.length(); i++) w += adv(s.charAt(i)) + (bold ? 1 : 0);
            int k = 4, pad = 2;
            BufferedImage im = new BufferedImage((w + 2 * pad) * k, (12 + 2 * pad) * k, BufferedImage.TYPE_INT_ARGB);
            for (int pass = outline ? 0 : 1; pass < 2; pass++) {
                int x = pad;
                for (int i = 0; i < s.length(); i++) {
                    char ch = s.charAt(i);
                    if (pass == 0) {
                        for (int dx = -1; dx <= 1; dx++) for (int dy = -1; dy <= 1; dy++) glyph(im, ch, x + dx, pad + dy, oc, k, bold);
                    } else glyph(im, ch, x, pad, c, k, bold);
                    x += adv(ch) + (bold ? 1 : 0);
                }
            }
            o.len = w;
            o.width = 12;
            return new Tex(im, 3);
        } catch (Exception e) {
            throw new RuntimeException(e);
        }
    }

    /** Hauteur des capitales du jeu par rapport a la taille demandee (MachineDesign.GRAND, si cette version des sources l'a). */
    static float grand() {
        try {
            return MachineDesign.class.getField("GRAND").getFloat(null);
        } catch (ReflectiveOperationException e) {
            return 1;
        }
    }

    static final String ACC = "ÀÁÂÈÉÊËÌÍÎÏÒÓÔÙÚÛÇàáâèéêëìíîïòóôùúûç", BASE = "AAAEEEEIIIIOOOUUUCaaaeeeeiiiiooouuuc";

    static char base(char c) {
        int i = ACC.indexOf(c);
        return i >= 0 ? BASE.charAt(i) : c > 126 ? '-' : c;
    }

    static int adv(char c) {
        c = base(c);
        if (c == ' ') return 4;
        int gx = (c & 15) * 8, gy = (c >> 4) * 8, w = 0;
        for (int x = 0; x < 8; x++) for (int y = 0; y < 8; y++) if ((ascii.getRGB(gx + x, gy + y) >>> 24) > 20) w = x + 1;
        return w + 1;
    }

    static void glyph(BufferedImage im, char c0, int px, int py, int rgb, int k, boolean bold) {
        char c = base(c0);
        int gx = (c & 15) * 8, gy = (c >> 4) * 8;
        for (int b = 0; b < (bold ? 2 : 1); b++) {
            for (int x = 0; x < 8; x++) {
                for (int y = 0; y < 8; y++) {
                    if ((ascii.getRGB(gx + x, gy + y) >>> 24) < 20) continue;
                    point(im, px + x + b, py + y, rgb, k);
                }
            }
            if (c != c0 && Character.isUpperCase(c)) {
                point(im, px + 2 + b, py - 2, rgb, k);
                point(im, px + 3 + b, py - 3, rgb, k);
            }
        }
    }

    private static void point(BufferedImage im, int x, int y, int rgb, int k) {
        for (int i = 0; i < k; i++) {
            for (int j = 0; j < k; j++) {
                int xx = x * k + i, yy = y * k + j;
                if (xx >= 0 && yy >= 0 && xx < im.getWidth() && yy < im.getHeight()) im.setRGB(xx, yy, rgb);
            }
        }
    }

    // =================================================================== dessin d'une bande de l'image
    static final class Band {
        final int yMin, yMax;
        final float[] smp = new float[4];

        Band(int a, int b) {
            yMin = a;
            yMax = b;
        }

        void draw(DrawList list, List<Mesh> sols, List<Tex> txt) {
            for (Mesh m : sols) {
                DrawList l = new DrawList();
                l.solid(new Pose(), m, 0);
                mesh(l.get(0), 0, fichier(System.getProperty("sol", ""), 5), null);
            }
            for (int pass = 0; pass < 5; pass++) {
                for (int i = 0; i < list.size(); i++) {
                    DrawList.Op o = list.get(i);
                    switch (pass) {
                        case 0 -> {
                            if (o.type == DrawList.SOLID) mesh(o, 0, image(o.sheet, false), null);
                        }
                        case 1 -> {
                            if (o.type == DrawList.TRANSLUCENT) mesh(o, 1, image(o.sheet, false), null);
                        }
                        case 2 -> {
                            if (o.type == DrawList.SOLID && o.glow > 0.003f) mesh(o, 3, null, image(o.sheet, true));
                            else if (o.type == DrawList.ADDITIVE) mesh(o, 2, null, image(o.sheet, true));
                        }
                        case 3 -> {
                            if (o.type == DrawList.BILLBOARD) billboard(o);
                            else if (o.type == DrawList.QUAD) quad(o);
                        }
                        default -> {
                            if (o.type == DrawList.TEXT) text(o, txt.get(i));
                        }
                    }
                }
            }
        }

        /** mode 0 opaque, 1 translucide, 2 additif teinte, 3 calque lumineux d'un maillage opaque. */
        void mesh(DrawList.Op o, int mode, Tex tex, Tex glow) {
            Mesh mesh = o.mesh;
            if (mesh == null) return;
            Tex t = mode >= 2 ? glow : tex;
            if (t == null && mode >= 2) return;
            float[] v = mesh.data();
            Matrix3f nm = new Matrix3f();
            o.m.normal(nm);
            Matrix4f m = new Matrix4f(VP).mul(o.m);
            Vector4f p = new Vector4f();
            Vector3f n = new Vector3f();
            float gk = Math.min(1f, o.glow);
            for (int k = 0; k + 3 < mesh.vertexCount(); k += 4) {
                float[][] sv = new float[4][];
                for (int j = 0; j < 4; j++) {
                    int b = (k + j) * Mesh.STRIDE;
                    m.transform(p.set(v[b], v[b + 1], v[b + 2], 1));
                    nm.transform(n.set(v[b + 5], v[b + 6], v[b + 7]));
                    if (n.lengthSquared() > 1e-8f) n.normalize();
                    float sh = mode <= 1 ? Math.min(1f, 0.4f + 0.6f * (Math.max(0, n.dot(L0)) + Math.max(0, n.dot(L1)))) : 1;
                    if (mode == 3) sv[j] = new float[]{p.x, p.y, p.w, v[b + 3], v[b + 4], gk, gk, gk};
                    else sv[j] = new float[]{p.x, p.y, p.w, v[b + 3], v[b + 4], Math.min(1, v[b + 8] * o.r) * sh, Math.min(1, v[b + 9] * o.g) * sh, Math.min(1, v[b + 10] * o.b) * sh};
                }
                poly(new float[][]{sv[0], sv[1], sv[2]}, t, mode, mode == 2 || mode == 1 ? o.a : 1, 0);
                poly(new float[][]{sv[0], sv[2], sv[3]}, t, mode, mode == 2 || mode == 1 ? o.a : 1, 0);
            }
        }

        void billboard(DrawList.Op o) {
            Vector3f c = o.m.transformPosition(new Vector3f(o.x, o.y, o.z));
            Vector3f f = new Vector3f(CAM).sub(c).normalize();
            Vector3f r = new Vector3f(0, 1, 0).cross(f).normalize(), u = new Vector3f(f).cross(r).normalize();
            double a = Math.toRadians(o.rot);
            Vector3f rr = new Vector3f(r).mul((float) Math.cos(a)).add(new Vector3f(u).mul((float) Math.sin(a))), uu = new Vector3f(u).mul((float) Math.cos(a)).sub(new Vector3f(r).mul((float) Math.sin(a)));
            float h = o.size;
            sprite4(o, new Vector3f(c).sub(new Vector3f(rr).mul(h)).sub(new Vector3f(uu).mul(h)), new Vector3f(c).add(new Vector3f(rr).mul(h)).sub(new Vector3f(uu).mul(h)),
                    new Vector3f(c).add(new Vector3f(rr).mul(h)).add(new Vector3f(uu).mul(h)), new Vector3f(c).sub(new Vector3f(rr).mul(h)).add(new Vector3f(uu).mul(h)));
        }

        void quad(DrawList.Op o) {
            sprite4(o, o.m.transformPosition(new Vector3f(o.x, o.y, 0)), o.m.transformPosition(new Vector3f(o.x1, o.y, 0)), o.m.transformPosition(new Vector3f(o.x1, o.y1, 0)),
                    o.m.transformPosition(new Vector3f(o.x, o.y1, 0)));
        }

        void sprite4(DrawList.Op o, Vector3f... q) {
            Tex sp = ApercuTables.sprite(o);
            if (sp == null) return;
            float[][] uv = {{0, 1}, {1, 1}, {1, 0}, {0, 0}};
            float[][] sv = new float[4][];
            Vector4f p = new Vector4f();
            for (int j = 0; j < 4; j++) {
                VP.transform(p.set(q[j].x, q[j].y, q[j].z, 1));
                sv[j] = new float[]{p.x, p.y, p.w, uv[j][0], uv[j][1], o.r, o.g, o.b};
            }
            poly(new float[][]{sv[0], sv[1], sv[2]}, sp, 4, o.a, 0);
            poly(new float[][]{sv[0], sv[2], sv[3]}, sp, 4, o.a, 0);
        }

        void text(DrawList.Op o, Tex t) {
            if (t == null) return;
            float k = o.size / 7f, w = o.len;
            float x0 = (o.flags & DrawList.T_CENTER) != 0 ? -w / 2f : (o.flags & DrawList.T_RIGHT) != 0 ? -w : 0;
            float pad = 2, hh = o.width + 2 * pad;
            Matrix4f m = new Matrix4f(VP);
            if ((o.flags & DrawList.T_BILLBOARD) != 0) {
                Vector3f c = o.m.transformPosition(new Vector3f(o.x, o.y, o.z));
                Matrix4f look = new Matrix4f().lookAt(CAM.x, CAM.y, CAM.z, c.x, c.y, c.z, 0, 1, 0).invert();
                look.setTranslation(c.x, c.y, c.z);
                m.mul(look);
            } else {
                m.mul(o.m).translate(o.x, o.y, o.z);
            }
            float ax = (x0 - pad) * k, bx = (x0 + w + pad) * k, ay = (3.5f + pad) * k, by = ay - hh * k;
            float[][] q = {{ax, by, 0, 1}, {bx, by, 1, 1}, {bx, ay, 1, 0}, {ax, ay, 0, 0}};
            float[][] sv = new float[4][];
            Vector4f p = new Vector4f();
            for (int j = 0; j < 4; j++) {
                m.transform(p.set(q[j][0], q[j][1], 0, 1));
                sv[j] = new float[]{p.x, p.y, p.w, q[j][2], q[j][3], 1, 1, 1};
            }
            poly(new float[][]{sv[0], sv[1], sv[2]}, t, 5, o.a, 0.06f);
            poly(new float[][]{sv[0], sv[2], sv[3]}, t, 5, o.a, 0.06f);
        }

        /** Coupe au plan proche puis dessine en eventail. Sommet : x, y, w (projetes), u, v, r, g, b. */
        void poly(float[][] in, Tex t, int mode, float alpha, float bias) {
            final float near = 0.8f;
            List<float[]> out = new ArrayList<>(5);
            for (int i = 0; i < in.length; i++) {
                float[] a = in[i], b = in[(i + 1) % in.length];
                boolean ia = a[2] > near, ib = b[2] > near;
                if (ia) out.add(a);
                if (ia != ib) {
                    float k = (near - a[2]) / (b[2] - a[2]);
                    float[] c = new float[a.length];
                    for (int j = 0; j < c.length; j++) c[j] = a[j] + (b[j] - a[j]) * k;
                    out.add(c);
                }
            }
            for (int i = 1; i + 1 < out.size(); i++) tri(out.get(0), out.get(i), out.get(i + 1), t, mode, alpha, bias);
        }

        void tri(float[] a, float[] b, float[] c, Tex t, int mode, float alpha, float bias) {
            float ia = 1 / a[2], ib = 1 / b[2], ic = 1 / c[2];
            float ax = (a[0] * ia * 0.5f + 0.5f) * W, ay = (0.5f - a[1] * ia * 0.5f) * H, bx = (b[0] * ib * 0.5f + 0.5f) * W, by = (0.5f - b[1] * ib * 0.5f) * H;
            float cx = (c[0] * ic * 0.5f + 0.5f) * W, cy = (0.5f - c[1] * ic * 0.5f) * H;
            float area = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay);
            if (Math.abs(area) < 1e-6f) return;
            int x0 = Math.max(0, (int) Math.floor(Math.min(ax, Math.min(bx, cx)))), x1 = Math.min(W - 1, (int) Math.ceil(Math.max(ax, Math.max(bx, cx))));
            int y0 = Math.max(yMin, (int) Math.floor(Math.min(ay, Math.min(by, cy)))), y1 = Math.min(yMax - 1, (int) Math.ceil(Math.max(ay, Math.max(by, cy))));
            if (x0 > x1 || y0 > y1) return;
            // plans affines : poids barycentriques, 1/w, u/w, v/w
            float w0x = -(cy - by) / area, w0y = (cx - bx) / area, w1x = -(ay - cy) / area, w1y = (ax - cx) / area;
            float w0c = ((bx) * (cy) - (cx) * (by)) / area, w1c = ((cx) * (ay) - (ax) * (cy)) / area;
            float qx = w0x * ia + w1x * ib - (w0x + w1x) * ic, qy = w0y * ia + w1y * ib - (w0y + w1y) * ic;
            float ux = w0x * a[3] * ia + w1x * b[3] * ib - (w0x + w1x) * c[3] * ic, uy = w0y * a[3] * ia + w1y * b[3] * ib - (w0y + w1y) * c[3] * ic;
            float vx = w0x * a[4] * ia + w1x * b[4] * ib - (w0x + w1x) * c[4] * ic, vy = w0y * a[4] * ia + w1y * b[4] * ib - (w0y + w1y) * c[4] * ic;
            for (int y = y0; y <= y1; y++) {
                float py = y + 0.5f;
                for (int x = x0; x <= x1; x++) {
                    float px = x + 0.5f;
                    float w0 = w0c + w0x * px + w0y * py, w1 = w1c + w1x * px + w1y * py, w2 = 1 - w0 - w1;
                    if (w0 < 0 || w1 < 0 || w2 < 0) continue;
                    float q = w0 * ia + w1 * ib + w2 * ic, z = 1 / q;
                    int i = y * W + x;
                    if (mode == 0 ? z >= zb[i] : z > zb[i] + 0.002f + bias) continue;
                    float k0 = w0 * ia * z, k1 = w1 * ib * z, k2 = 1 - k0 - k1;
                    float u = k0 * a[3] + k1 * b[3] + k2 * c[3], v = k0 * a[4] + k1 * b[4] + k2 * c[4];
                    float r = k0 * a[5] + k1 * b[5] + k2 * c[5], g = k0 * a[6] + k1 * b[6] + k2 * c[6], bl = k0 * a[7] + k1 * b[7] + k2 * c[7];
                    if (t == null) {
                        smp[0] = smp[1] = smp[2] = 0.5f;
                        smp[3] = 1;
                    } else {
                        t.sample(u, v, (ux - u * qx) * z, (vx - v * qx) * z, (uy - u * qy) * z, (vy - v * qy) * z, smp);
                    }
                    int i3 = i * 3;
                    switch (mode) {
                        case 0 -> {
                            if (smp[3] < 0.1f) continue;
                            col[i3] = smp[0] * r;
                            col[i3 + 1] = smp[1] * g;
                            col[i3 + 2] = smp[2] * bl;
                            zb[i] = z;
                        }
                        case 1, 5 -> {
                            float al = smp[3] * alpha;
                            col[i3] = col[i3] * (1 - al) + smp[0] * r * al;
                            col[i3 + 1] = col[i3 + 1] * (1 - al) + smp[1] * g * al;
                            col[i3 + 2] = col[i3 + 2] * (1 - al) + smp[2] * bl * al;
                        }
                        default -> {
                            float al = (mode == 4 ? smp[3] : 1) * alpha;
                            col[i3] += smp[0] * r * al;
                            col[i3 + 1] += smp[1] * g * al;
                            col[i3 + 2] += smp[2] * bl * al;
                        }
                    }
                }
            }
        }
    }
}
