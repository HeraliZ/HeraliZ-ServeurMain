import fr.heraliz.casino.client.render.mesh.Mat;
import fr.heraliz.casino.client.render.mesh.Mesh;
import fr.heraliz.casino.client.render.mesh.MeshBuilder;
import fr.heraliz.casino.client.render.scene.Designs;
import fr.heraliz.casino.client.render.scene.DrawList;
import fr.heraliz.casino.client.render.scene.MachineDesign;
import fr.heraliz.casino.client.render.scene.Pose;
import fr.heraliz.casino.client.render.scene.Scene;
import fr.heraliz.casino.client.render.scene.Sprite;
import org.joml.Matrix3f;
import org.joml.Matrix4f;
import org.joml.Vector3f;
import org.joml.Vector4f;

import javax.imageio.ImageIO;
import java.awt.Color;
import java.awt.Font;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.font.GlyphVector;
import java.awt.image.BufferedImage;
import java.io.File;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.stream.IntStream;

/**
 * Apercu fidele des machines et du decor du casino, hors du jeu : le vrai modele, les vraies textures, et les memes regles
 * que le rendu du jeu (StaticModel / SceneRenderer) : eclairage des entites de Minecraft (deux directions, 0,4 + 0,6),
 * decoupe alpha a 0,1, puis verre, puis calque lumineux additif, puis lueurs, puis textes ; textures lues avec leurs
 * reductions (HDTexture). Aucune retouche de couleur. Lance par outils/apercu_bornes.py.
 * <p>Usage : ApercuBornes ressources police.ttf travaux.txt ; une ligne par image :
 * identifiant sortie.png largeur hauteur cle=valeur...
 * <br>cam=menu | jeu | zoom | x,y,z,vx,vy,vz,champ ; t=ticks de la demonstration (absent : repos) ; fond=salle | noir ;
 * face=0..270 (orientation du bloc) ; d.nom=valeur (propriete lue par demoView) ; v.champ=valeur (etat de la machine) ;
 * ss=2 ; joueur=x,z ; texte=0
 * <br>Une ligne "faces identifiant" ecrit le nombre de faces (de pres, de loin, animees au repos).
 * <br>Une ligne "piece sortie.png largeur hauteur cam=... sol=bloc mur=bloc cote=bloc plafond=bloc boite=x0,x1,prof,haut
 * objets=id@x,y,z,face[,t]+id@..." montre plusieurs objets reunis dans une piece (blocs du casino, lumiere simplifiee).
 */
public final class ApercuBornes {
    static int W, H, ss;
    static float[] col, zb;
    static Path res;
    static Font police;
    static MachineDesign<?> design;
    static final Map<String, Tex> TEXTURES = new HashMap<>();
    static final Matrix4f VIEW = new Matrix4f(), PROJ = new Matrix4f(), VP = new Matrix4f();
    static final Vector3f CAM = new Vector3f();
    /** Eclairage des entites (directions monde), comme StaticModel. */
    static final Vector3f L0 = new Vector3f(0.2f, 1f, -0.7f).normalize(), L1 = new Vector3f(-0.2f, 1f, 0.7f).normalize();
    static final Matrix3f YROT = new Matrix3f();
    static final int BANDES = 16;

    public static void main(String[] a) throws Exception {
        res = Path.of(a[0]);
        police = Font.createFont(Font.TRUETYPE_FONT, new File(a[1]));
        for (String l : Files.readAllLines(Path.of(a[2]))) {
            l = l.trim();
            if (l.isEmpty() || l.startsWith("#")) continue;
            String[] p = l.split("\\s+");
            if (p[0].equals("faces")) faces(p[1]);
            else if (p[0].equals("piece")) piece(p);
            else image(p);
        }
    }

    static int quads(DrawList l, boolean glow) {
        int n = 0;
        for (int i = 0; i < l.size(); i++) {
            DrawList.Op o = l.get(i);
            if (o.mesh != null && (!glow || o.glow > 0.003f || o.type == DrawList.ADDITIVE)) n += o.mesh.vertexCount() / 4;
        }
        return n;
    }

    static int appels(DrawList l) {
        java.util.Set<String> s = new java.util.HashSet<>();
        for (int i = 0; i < l.size(); i++) {
            DrawList.Op o = l.get(i);
            if (o.mesh != null) s.add(o.sheet + "|" + o.type);
        }
        return s.size();
    }

    static void faces(String id) {
        MachineDesign<?> d = Designs.create(id), loin = Designs.create(id, Designs.LOD_DETAIL);
        DrawList b = new DrawList(), bl = new DrawList(), an = new DrawList();
        d.renderBody(b);
        loin.renderBody(bl);
        d.renderAnimatedRaw(Scene.rest(false), d.newView(), an);
        System.out.println("FACES " + id + " pres=" + quads(b, false) + " loin=" + quads(bl, false) + " animees=" + quads(an, false) + " appels=" + (appels(b) + appels(an)));
    }

    static void image(String[] p) throws Exception {
        String id = p[0], out = p[1];
        int ow = Integer.parseInt(p[2]), oh = Integer.parseInt(p[3]);
        Map<String, String> o = new HashMap<>();
        for (int i = 4; i < p.length; i++) {
            int k = p[i].indexOf('=');
            o.put(p[i].substring(0, k), p[i].substring(k + 1));
        }
        for (Map.Entry<String, String> e : o.entrySet()) if (e.getKey().startsWith("d.")) System.setProperty(e.getKey().substring(2), e.getValue());
        ss = Integer.parseInt(o.getOrDefault("ss", "2"));
        W = ow * ss;
        H = oh * ss;
        design = Designs.create(id, Float.parseFloat(o.getOrDefault("detail", "1")));
        float t = Float.parseFloat(o.getOrDefault("t", "-1"));
        Scene s = t < 0 ? Scene.rest(false) : new Scene().set(MachineDesign.DEMO_START + (long) t, t - (long) t);
        s.seed = 0.37f;
        Object v = t < 0 ? design.newView() : design.demoView(t);
        for (Map.Entry<String, String> e : o.entrySet()) {
            if (!e.getKey().startsWith("v.")) continue;
            java.lang.reflect.Field f = v.getClass().getField(e.getKey().substring(2));
            if (f.getType() == int.class) f.setInt(v, Integer.parseInt(e.getValue()));
            else if (f.getType() == float.class) f.setFloat(v, Float.parseFloat(e.getValue()));
            else if (f.getType() == boolean.class) f.setBoolean(v, Boolean.parseBoolean(e.getValue()));
        }
        float face = Float.parseFloat(o.getOrDefault("face", "0"));
        YROT.identity().rotateY((float) Math.toRadians(face));
        DrawList list = new DrawList();
        String fond = o.getOrDefault("fond", "salle");
        if (fond.equals("salle")) salle(list);
        if (o.containsKey("joueur")) joueur(list, o.get("joueur"));
        design.renderBody(list);
        design.renderAnimatedRaw(s, v, list);
        float[] c;
        String cam = o.getOrDefault("cam", "menu");
        if (cam.equals("menu") || cam.equals("jeu") || cam.equals("zoom")) {
            MachineDesign.Shot shot = new MachineDesign.Shot();
            design.cameraRaw(v, s, cam.equals("menu") ? MachineDesign.CAM_MENU : MachineDesign.CAM_PLAY, shot);
            c = new float[]{shot.ex, shot.ey, shot.ez, shot.tx, shot.ty, shot.tz, shot.fov};
            float[] r = design.screenRectRaw(v, s);
            if (cam.equals("zoom") && r != null) {
                // meme cadrage que CasinoCamera.fitScreen (interface a l'echelle 3 : 360 de haut, 5 de marge)
                double tan = Math.tan(Math.toRadians(40) / 2), asp = ow / (double) oh, top = 5 / 360.0, band = 1 - 2 * top;
                double dist = Math.max((r[3] - r[1]) * 1.01 / (2 * tan * band), (r[2] - r[0]) * 1.02 / (2 * tan * asp));
                float cx = (r[0] + r[2]) / 2, cy = (r[1] + r[3]) / 2;
                c = new float[]{cx, cy, r[4] + (float) dist, cx, cy, r[4], 40};
            }
        } else {
            String[] q = cam.split(",");
            c = new float[7];
            for (int i = 0; i < 7; i++) c[i] = Float.parseFloat(q[i]);
        }
        viser(c);
        List<List<Tri>> l = passes();
        amasser(list, !"0".equals(o.get("texte")), l);
        peindre(l);
        ecrire(out, ow, oh);
    }

    static void viser(float[] c) {
        CAM.set(c[0], c[1], c[2]);
        VIEW.setLookAt(c[0], c[1], c[2], c[3], c[4], c[5], 0, 1, 0);
        PROJ.setPerspective((float) Math.toRadians(c[6]), W / (float) H, 0.8f, 4000f);
        PROJ.mul(VIEW, VP);
        col = new float[W * H * 3];
        zb = new float[W * H];
        Arrays.fill(zb, Float.MAX_VALUE);
    }

    static float[] nombres(String s) {
        String[] q = s.split(",");
        float[] r = new float[q.length];
        for (int i = 0; i < r.length; i++) r[i] = Float.parseFloat(q[i]);
        return r;
    }

    /** Plusieurs objets reunis dans une piece faite des blocs du casino. */
    static void piece(String[] p) throws Exception {
        int ow = Integer.parseInt(p[2]), oh = Integer.parseInt(p[3]);
        Map<String, String> o = new HashMap<>();
        for (int i = 4; i < p.length; i++) {
            int k = p[i].indexOf('=');
            o.put(p[i].substring(0, k), p[i].substring(k + 1));
        }
        ss = Integer.parseInt(o.getOrDefault("ss", "2"));
        W = ow * ss;
        H = oh * ss;
        YROT.identity();
        viser(nombres(o.get("cam")));
        List<List<Tri>> l = passes();
        design = Designs.create("plinko");
        float[] b = nombres(o.getOrDefault("boite", "-128,144,160,80"));
        amasser(murs(o, b), false, l);
        for (String e : o.get("objets").split("\\+")) {
            int k = e.indexOf('@');
            float[] q = nombres(e.substring(k + 1));
            design = Designs.create(e.substring(0, k));
            float t = q.length > 4 ? q[4] : -1;
            Scene s = new Scene().set(MachineDesign.DEMO_START + 40 + (long) Math.max(0, t), 0);
            s.seed = 0.37f + 0.13f * (k % 5);
            DrawList list = new DrawList();
            design.renderBody(list);
            design.renderAnimatedRaw(s, t < 0 ? design.newView() : design.demoView(t), list);
            Matrix4f m = new Matrix4f().translate(q[0] + 8, q[1], q[2] + 8).rotateY((float) Math.toRadians(q[3])).translate(-8, 0, -8);
            for (int i = 0; i < list.size(); i++) list.get(i).m.mulLocal(m);
            amasser(list, true, l);
        }
        peindre(l);
        ecrire(p[1], ow, oh);
    }

    static DrawList murs(Map<String, String> o, float[] b) {
        DrawList list = new DrawList();
        Mat m = Mat.fit(-1.5f, -1.5f, 1027, 1027);
        String[] noms = {"sol", "mur", "cote", "plafond"};
        for (int f = 0; f < 4; f++) {
            if (!o.containsKey(noms[f])) continue;
            MeshBuilder k = new MeshBuilder();
            if (f == 0 || f == 3) {
                float y = f == 0 ? 0 : b[3], n = f == 0 ? 1 : -1;
                k.color(f == 0 ? 0.80f : 1.05f);
                for (float x = b[0]; x < b[1]; x += 16) for (float z = 0; z < b[2]; z += 16) k.face(m, MeshBuilder.v(0, n, 0), MeshBuilder.p(x, y, z + 16), MeshBuilder.p(x + 16, y, z + 16), MeshBuilder.p(x + 16, y, z), MeshBuilder.p(x, y, z));
            } else if (f == 1) {
                k.color(0.92f);
                for (float x = b[0]; x < b[1]; x += 16) for (float y = 0; y < b[3]; y += 16) k.face(m, MeshBuilder.v(0, 0, 1), MeshBuilder.p(x, y, 0), MeshBuilder.p(x + 16, y, 0), MeshBuilder.p(x + 16, y + 16, 0), MeshBuilder.p(x, y + 16, 0));
            } else {
                k.color(1.0f);
                for (float z = 0; z < b[2]; z += 16) {
                    for (float y = 0; y < b[3]; y += 16) {
                        k.face(m, MeshBuilder.v(1, 0, 0), MeshBuilder.p(b[0], y, z + 16), MeshBuilder.p(b[0], y, z), MeshBuilder.p(b[0], y + 16, z), MeshBuilder.p(b[0], y + 16, z + 16));
                        k.face(m, MeshBuilder.v(-1, 0, 0), MeshBuilder.p(b[1], y, z), MeshBuilder.p(b[1], y, z + 16), MeshBuilder.p(b[1], y + 16, z + 16), MeshBuilder.p(b[1], y + 16, z));
                    }
                }
            }
            list.sheet("/../block/" + o.get(noms[f]));
            list.solid(new Pose(), k.build(), 0);
        }
        list.sheet(null);
        return list;
    }

    static void ecrire(String out, int ow, int oh) throws Exception {
        BufferedImage img = new BufferedImage(ow, oh, BufferedImage.TYPE_INT_RGB);
        int[] px = new int[ow * oh];
        IntStream.range(0, oh).parallel().forEach(y -> {
            for (int x = 0; x < ow; x++) {
                float r = 0, g = 0, b = 0;
                for (int dy = 0; dy < ss; dy++) {
                    for (int dx = 0; dx < ss; dx++) {
                        int i = ((y * ss + dy) * W + x * ss + dx) * 3;
                        r += Math.min(1, col[i]);
                        g += Math.min(1, col[i + 1]);
                        b += Math.min(1, col[i + 2]);
                    }
                }
                float n = ss * ss;
                px[y * ow + x] = (b8(r / n) << 16) | (b8(g / n) << 8) | b8(b / n);
            }
        });
        img.setRGB(0, 0, ow, oh, px, 0, ow);
        new File(out).getAbsoluteFile().getParentFile().mkdirs();
        ImageIO.write(img, "png", new File(out));
        System.out.println("ecrit " + out);
    }

    static int b8(float v) {
        return Math.max(0, Math.min(255, Math.round(v * 255)));
    }

    // =================================================================== decor de la salle
    /** Sol, mur du fond et plafond de beton, assez sombres : la machine est vue dans une salle, comme en jeu. */
    static void salle(DrawList list) {
        Mat beton = Mat.tri(384, 256, 128, 128, 16);
        MeshBuilder b = new MeshBuilder();
        for (int x = -160; x < 176; x += 16) {
            for (int z = -48; z < 160; z += 16) {
                b.color(0.30f + 0.03f * (((x >> 4) + (z >> 4)) & 1));
                b.box(x, -1, z, x + 16, 0, z + 16, beton);
            }
            for (int y = 0; y < 80; y += 16) {
                b.color(0.36f + 0.03f * (((x >> 4) + (y >> 4)) & 1));
                b.box(x, y, -20, x + 16, y + 16, -16, beton);
            }
        }
        list.sheet("/recup");
        list.solid(new Pose(), b.build(), 0);
        list.sheet(null);
    }

    /** Silhouette d'un joueur (1,8 bloc), pour l'echelle. */
    static void joueur(DrawList list, String ou) {
        String[] q = ou.split(",");
        Mat m = Mat.tri(256, 384, 128, 128, 16);
        MeshBuilder b = new MeshBuilder();
        b.push().translate(Float.parseFloat(q[0]), 0, Float.parseFloat(q[1])).scale(0.9f);
        b.bevelBox(-4, 0, -2, 0, 12, 2, 0.2f, m);
        b.bevelBox(0, 0, -2, 4, 12, 2, 0.2f, m);
        b.bevelBox(-4, 12, -2, 4, 24, 2, 0.2f, m);
        b.bevelBox(-8, 12, -2, -4, 24, 2, 0.2f, m);
        b.bevelBox(4, 12, -2, 8, 24, 2, 0.2f, m);
        b.bevelBox(-4, 24, -4, 4, 32, 4, 0.3f, m);
        b.pop();
        list.sheet("/recup");
        list.solidTinted(new Pose(), b.build(), 0, 0.55f, 0.57f, 0.6f);
        list.sheet(null);
    }

    // =================================================================== textures (reductions comme HDTexture)
    static final class Tex {
        int[] w, h;
        float[][] d;

        Tex(BufferedImage im) {
            int lv = 0, min = Math.min(im.getWidth(), im.getHeight());
            while (lv < 4 && (min >> (lv + 1)) >= 8) lv++;
            w = new int[lv + 1];
            h = new int[lv + 1];
            d = new float[lv + 1][];
            w[0] = im.getWidth();
            h[0] = im.getHeight();
            d[0] = new float[w[0] * h[0] * 4];
            int[] px = im.getRGB(0, 0, w[0], h[0], null, 0, w[0]);
            for (int i = 0; i < px.length; i++) {
                d[0][i * 4] = ((px[i] >> 16) & 255) / 255f;
                d[0][i * 4 + 1] = ((px[i] >> 8) & 255) / 255f;
                d[0][i * 4 + 2] = (px[i] & 255) / 255f;
                d[0][i * 4 + 3] = (px[i] >>> 24) / 255f;
            }
            for (int l = 1; l <= lv; l++) {
                w[l] = w[l - 1] / 2;
                h[l] = h[l - 1] / 2;
                d[l] = new float[w[l] * h[l] * 4];
                for (int y = 0; y < h[l]; y++) {
                    for (int x = 0; x < w[l]; x++) {
                        for (int k = 0; k < 4; k++) {
                            float[] s = d[l - 1];
                            int ww = w[l - 1];
                            d[l][(y * w[l] + x) * 4 + k] = (s[(2 * y * ww + 2 * x) * 4 + k] + s[(2 * y * ww + 2 * x + 1) * 4 + k] + s[((2 * y + 1) * ww + 2 * x) * 4 + k]
                                    + s[((2 * y + 1) * ww + 2 * x + 1) * 4 + k]) / 4;
                        }
                    }
                }
            }
        }

        void bil(int l, float u, float v, float k, float[] o) {
            int ww = w[l], hh = h[l];
            float x = u * ww - 0.5f, y = v * hh - 0.5f;
            int x0 = (int) Math.floor(x), y0 = (int) Math.floor(y);
            float fx = x - x0, fy = y - y0;
            int xa = Math.floorMod(x0, ww), xb = Math.floorMod(x0 + 1, ww), ya = Math.floorMod(y0, hh) * ww, yb = Math.floorMod(y0 + 1, hh) * ww;
            float[] s = d[l];
            float w00 = (1 - fx) * (1 - fy) * k, w10 = fx * (1 - fy) * k, w01 = (1 - fx) * fy * k, w11 = fx * fy * k;
            for (int c = 0; c < 4; c++) o[c] += s[(ya + xa) * 4 + c] * w00 + s[(ya + xb) * 4 + c] * w10 + s[(yb + xa) * 4 + c] * w01 + s[(yb + xb) * 4 + c] * w11;
        }

        void lire(float u, float v, float lod, float[] o) {
            o[0] = o[1] = o[2] = o[3] = 0;
            int max = d.length - 1;
            if (lod <= 0) {
                bil(0, u, v, 1, o);
                return;
            }
            if (lod >= max) {
                bil(max, u, v, 1, o);
                return;
            }
            int l = (int) lod;
            float f = lod - l;
            bil(l, u, v, 1 - f, o);
            bil(l + 1, u, v, f, o);
        }
    }

    static Tex tex(String nom) {
        return TEXTURES.computeIfAbsent(nom, f -> {
            try {
                Path p = res.resolve(f);
                return Files.exists(p) ? new Tex(ImageIO.read(p.toFile())) : null;
            } catch (Exception e) {
                throw new RuntimeException(f, e);
            }
        });
    }

    static Tex feuille(String sheet, boolean glow) {
        String base = sheet == null ? design.atlas : sheet.startsWith("/") ? sheet.substring(1) : design.atlas + "_" + sheet;
        return tex("textures/machine/" + base + (glow ? "_glow" : "") + ".png");
    }

    // =================================================================== passes
    /** Triangle pret a remplir : 3 sommets x (sx, sy, 1/w, z, u/w, v/w, r/w, g/w, b/w). */
    static final class Tri {
        float[] a, b, c;
        Tex t;
        /** 0 opaque, 1 translucide, 2 additif (rgb x a), 3 additif de sprite (rgb x alpha de la texture). */
        int mode;
        float r = 1, g = 1, bl = 1, al = 1;
        float dist;
    }

    /** Listes de triangles, dans l'ordre du jeu : opaque, translucide, lumiere, textes. */
    static List<List<Tri>> passes() {
        List<List<Tri>> l = new ArrayList<>();
        for (int i = 0; i < 4; i++) l.add(new ArrayList<>());
        return l;
    }

    static void amasser(DrawList list, boolean textes, List<List<Tri>> l) {
        List<Tri> opaque = l.get(0), trans = l.get(1), add = l.get(2), txt = l.get(3);
        for (int i = 0; i < list.size(); i++) {
            DrawList.Op o = list.get(i);
            switch (o.type) {
                case DrawList.SOLID -> {
                    mesh(o, 0, opaque);
                    if (o.glow > 0.003f) mesh(o, 4, add);
                }
                case DrawList.TRANSLUCENT -> mesh(o, 1, trans);
                case DrawList.ADDITIVE -> mesh(o, 2, add);
                case DrawList.BILLBOARD, DrawList.QUAD -> sprite(o, add);
                case DrawList.TEXT -> {
                    if (textes) texte(o, txt);
                }
                default -> {
                }
            }
        }
    }

    static void peindre(List<List<Tri>> passes) {
        // verre et liquides : du plus loin au plus proche (tri du jeu)
        passes.get(1).sort((x, y) -> Float.compare(y.dist, x.dist));
        for (List<Tri> l : passes) {
            int n = (H + BANDES - 1) / BANDES;
            IntStream.range(0, BANDES).parallel().forEach(k -> {
                float[] s = new float[4];
                for (Tri t : l) remplir(t, k * n, Math.min(H, (k + 1) * n), s);
            });
        }
    }

    static float[] sommet(Matrix4f m, float x, float y, float z, float u, float v, float r, float g, float b) {
        Vector4f p = m.transform(new Vector4f(x, y, z, 1));
        VP.transform(p);
        return new float[]{p.x, p.y, p.z, p.w, u, v, r, g, b};
    }

    static void mesh(DrawList.Op o, int mode, List<Tri> out) {
        if (o.mesh == null) return;
        boolean lueur = mode == 2 || mode == 4;
        Tex t = feuille(o.sheet, lueur);
        if (t == null) return;
        float[] d = o.mesh.data();
        Matrix3f nm = o.m.normal(new Matrix3f());
        Vector3f n = new Vector3f(), ce = new Vector3f();
        for (int q = 0; q + 3 < o.mesh.vertexCount(); q += 4) {
            float[][] s = new float[4][];
            ce.zero();
            for (int j = 0; j < 4; j++) {
                int k = (q + j) * Mesh.STRIDE;
                float l = 1;
                if (!lueur) {
                    nm.transform(n.set(d[k + 5], d[k + 6], d[k + 7]));
                    YROT.transform(n);
                    if (n.lengthSquared() > 1e-8f) n.normalize();
                    l = Math.min(1f, 0.4f + 0.6f * (Math.max(0f, n.dot(L0)) + Math.max(0f, n.dot(L1))));
                }
                float r = o.r, g = o.g, b = o.b;
                if (mode == 4) r = g = b = Math.min(1f, o.glow);
                else {
                    r *= d[k + 8];
                    g *= d[k + 9];
                    b *= d[k + 10];
                }
                s[j] = sommet(o.m, d[k], d[k + 1], d[k + 2], d[k + 3], d[k + 4], Math.min(1, r) * l, Math.min(1, g) * l, Math.min(1, b) * l);
                ce.add(o.m.transformPosition(new Vector3f(d[k], d[k + 1], d[k + 2])));
            }
            ce.div(4);
            float dist = ce.distance(CAM);
            quad(s, t, mode == 4 ? 2 : mode, o.type == DrawList.ADDITIVE || mode == 1 ? o.a : 1, dist, out);
        }
    }

    static void quad(float[][] s, Tex t, int mode, float a, float dist, List<Tri> out) {
        couper(s[0], s[1], s[2], t, mode, a, dist, out);
        couper(s[0], s[2], s[3], t, mode, a, dist, out);
    }

    /** Coupe au plan proche, puis projette. */
    static void couper(float[] a, float[] b, float[] c, Tex t, int mode, float al, float dist, List<Tri> out) {
        float[][] in = {a, b, c};
        List<float[]> poly = new ArrayList<>(4);
        float near = 0.8f;
        for (int i = 0; i < 3; i++) {
            float[] p = in[i], q = in[(i + 1) % 3];
            boolean ip = p[3] >= near, iq = q[3] >= near;
            if (ip) poly.add(p);
            if (ip != iq) {
                float k = (near - p[3]) / (q[3] - p[3]);
                float[] m = new float[9];
                for (int j = 0; j < 9; j++) m[j] = p[j] + (q[j] - p[j]) * k;
                poly.add(m);
            }
        }
        for (int i = 1; i + 1 < poly.size(); i++) {
            Tri tr = new Tri();
            tr.a = ecran(poly.get(0));
            tr.b = ecran(poly.get(i));
            tr.c = ecran(poly.get(i + 1));
            tr.t = t;
            tr.mode = mode;
            tr.al = al;
            tr.dist = dist;
            out.add(tr);
        }
    }

    static float[] ecran(float[] p) {
        float iw = 1 / p[3];
        return new float[]{(p[0] * iw * 0.5f + 0.5f) * W, (0.5f - p[1] * iw * 0.5f) * H, iw, p[2] * iw, p[4] * iw, p[5] * iw, p[6] * iw, p[7] * iw, p[8] * iw};
    }

    static void remplir(Tri t, int ya, int yb, float[] s) {
        float[] a = t.a, b = t.b, c = t.c;
        float area = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]);
        if (Math.abs(area) < 1e-7f) return;
        int y0 = Math.max(ya, (int) Math.floor(Math.min(a[1], Math.min(b[1], c[1])))), y1 = Math.min(yb - 1, (int) Math.ceil(Math.max(a[1], Math.max(b[1], c[1]))));
        if (y0 > y1) return;
        int x0 = Math.max(0, (int) Math.floor(Math.min(a[0], Math.min(b[0], c[0])))), x1 = Math.min(W - 1, (int) Math.ceil(Math.max(a[0], Math.max(b[0], c[0]))));
        if (x0 > x1) return;
        float inv = 1 / area;
        // derivees des poids le long de x et y
        float w0x = -(c[1] - b[1]) * inv, w0y = (c[0] - b[0]) * inv, w1x = -(a[1] - c[1]) * inv, w1y = (a[0] - c[0]) * inv;
        float w2x = -w0x - w1x, w2y = -w0y - w1y;
        int tw = t.t.w[0], th = t.t.h[0];
        for (int y = y0; y <= y1; y++) {
            float py = y + 0.5f;
            for (int x = x0; x <= x1; x++) {
                float px = x + 0.5f;
                float w0 = ((b[0] - px) * (c[1] - py) - (c[0] - px) * (b[1] - py)) * inv;
                float w1 = ((c[0] - px) * (a[1] - py) - (a[0] - px) * (c[1] - py)) * inv;
                float w2 = 1 - w0 - w1;
                if (w0 < 0 || w1 < 0 || w2 < 0) continue;
                int i = y * W + x;
                float z = w0 * a[3] + w1 * b[3] + w2 * c[3];
                if (z > zb[i] + (t.mode == 0 ? 0 : 1e-6f)) continue;
                float iw = w0 * a[2] + w1 * b[2] + w2 * c[2], w = 1 / iw;
                float uw = w0 * a[4] + w1 * b[4] + w2 * c[4], vw = w0 * a[5] + w1 * b[5] + w2 * c[5];
                float u = uw * w, v = vw * w;
                // niveau de reduction (filtrage anisotrope x8 : on garde le plus petit des deux axes)
                float iwx = w0x * a[2] + w1x * b[2] + w2x * c[2], iwy = w0y * a[2] + w1y * b[2] + w2y * c[2];
                float ux = (w0x * a[4] + w1x * b[4] + w2x * c[4] - u * iwx) * w * tw, uy = (w0y * a[4] + w1y * b[4] + w2y * c[4] - u * iwy) * w * tw;
                float vx = (w0x * a[5] + w1x * b[5] + w2x * c[5] - v * iwx) * w * th, vy = (w0y * a[5] + w1y * b[5] + w2y * c[5] - v * iwy) * w * th;
                float lx = ux * ux + vx * vx, ly = uy * uy + vy * vy, mx = Math.max(lx, ly), mn = Math.max(Math.min(lx, ly), mx / 64f);
                float lod = 0.5f * (float) (Math.log(Math.max(1e-12f, mn)) / Math.log(2));
                t.t.lire(u, v, lod, s);
                float r = (w0 * a[6] + w1 * b[6] + w2 * c[6]) * w, g = (w0 * a[7] + w1 * b[7] + w2 * c[7]) * w, bl = (w0 * a[8] + w1 * b[8] + w2 * c[8]) * w;
                int k = i * 3;
                switch (t.mode) {
                    case 0 -> {
                        if (s[3] < 0.1f) continue;
                        col[k] = s[0] * r;
                        col[k + 1] = s[1] * g;
                        col[k + 2] = s[2] * bl;
                        zb[i] = z;
                    }
                    case 1 -> {
                        float al = s[3] * t.al;
                        if (al < 0.004f) continue;
                        col[k] = col[k] * (1 - al) + s[0] * r * al;
                        col[k + 1] = col[k + 1] * (1 - al) + s[1] * g * al;
                        col[k + 2] = col[k + 2] * (1 - al) + s[2] * bl * al;
                    }
                    case 2 -> {
                        col[k] = Math.min(1, col[k] + s[0] * r * t.al);
                        col[k + 1] = Math.min(1, col[k + 1] + s[1] * g * t.al);
                        col[k + 2] = Math.min(1, col[k + 2] + s[2] * bl * t.al);
                    }
                    default -> {
                        float al = s[3] * t.al;
                        col[k] = Math.min(1, col[k] + s[0] * r * al);
                        col[k + 1] = Math.min(1, col[k + 1] + s[1] * g * al);
                        col[k + 2] = Math.min(1, col[k + 2] + s[2] * bl * al);
                    }
                }
            }
        }
    }

    // =================================================================== lueurs et textes
    static void sprite(DrawList.Op o, List<Tri> out) {
        Tex t = tex(o.sprite.path());
        if (t == null) return;
        float[][] s = new float[4][];
        float[][] uv = {{0, 1}, {1, 1}, {1, 0}, {0, 0}};
        if (o.type == DrawList.QUAD) {
            float[][] q = {{o.x, o.y}, {o.x1, o.y}, {o.x1, o.y1}, {o.x, o.y1}};
            for (int j = 0; j < 4; j++) s[j] = sommet(o.m, q[j][0], q[j][1], 0, uv[j][0], uv[j][1], o.r, o.g, o.b);
        } else {
            Vector3f c = o.m.transformPosition(new Vector3f(o.x, o.y, o.z));
            // axes de la camera
            Vector3f r = new Vector3f(VIEW.m00(), VIEW.m10(), VIEW.m20()), u = new Vector3f(VIEW.m01(), VIEW.m11(), VIEW.m21());
            double a = Math.toRadians(o.rot);
            float cs = (float) Math.cos(a) * o.size, sn = (float) Math.sin(a) * o.size;
            float[][] q = {{-1, -1}, {1, -1}, {1, 1}, {-1, 1}};
            Matrix4f id = new Matrix4f();
            for (int j = 0; j < 4; j++) {
                float x = q[j][0] * cs - q[j][1] * sn, y = q[j][0] * sn + q[j][1] * cs;
                s[j] = sommet(id, c.x + r.x * x + u.x * y, c.y + r.y * x + u.y * y, c.z + r.z * x + u.z * y, uv[j][0], uv[j][1], o.r, o.g, o.b);
            }
        }
        quad(s, t, 3, o.a, 0, out);
    }

    /** Texte dans le plan de la pose, comme TexteScene : Oswald grasse, capitales un peu plus hautes que la taille demandee. */
    static void texte(DrawList.Op o, List<Tri> out) {
        if (o.text == null || (o.flags & DrawList.T_BILLBOARD) != 0) return;
        boolean gras = (o.flags & DrawList.T_BOLD) != 0, contour = (o.flags & DrawList.T_OUTLINE) != 0;
        float cap = 64;
        Font f = police.deriveFont(cap / 0.81f);
        BufferedImage tmp = new BufferedImage(8, 8, BufferedImage.TYPE_INT_ARGB);
        GlyphVector gv = f.createGlyphVector(tmp.createGraphics().getFontRenderContext(), o.text);
        float w = (float) gv.getLogicalBounds().getWidth(), max = MachineDesign.textUnits(o.text, gras) / 7f / MachineDesign.GRAND * cap;
        float sq = Math.min(1, max / w);
        int pad = 20, iw = (int) (w + 2 * pad), ih = (int) (cap * 1.6f + 2 * pad);
        BufferedImage im = new BufferedImage(iw, ih, BufferedImage.TYPE_INT_ARGB);
        Graphics2D g = im.createGraphics();
        g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
        float base = pad + cap * 1.2f;
        java.awt.Shape sh = gv.getOutline(pad, base);
        if (contour) {
            g.setColor(new Color(o.outline & 0xFFFFFF));
            g.setStroke(new java.awt.BasicStroke(cap * 0.19f, java.awt.BasicStroke.CAP_ROUND, java.awt.BasicStroke.JOIN_ROUND));
            g.draw(sh);
        }
        g.setColor(new Color(o.r, o.g, o.b));
        g.fill(sh);
        // bords sans frange noire
        for (int y = 0; y < ih; y++) for (int x = 0; x < iw; x++) if ((im.getRGB(x, y) >>> 24) == 0) im.setRGB(x, y, contour ? (o.outline & 0xFFFFFF) : new Color(o.r, o.g, o.b).getRGB() & 0xFFFFFF);
        float taille = o.size * MachineDesign.GRAND, k = taille / cap, lw = w * sq * k;
        float x0 = (o.flags & DrawList.T_CENTER) != 0 ? o.x - lw / 2 : (o.flags & DrawList.T_RIGHT) != 0 ? o.x - lw : o.x;
        float yb = o.y - taille / 2;
        float xa = x0 - pad * k * sq, xb = x0 + (w + pad) * k * sq, y0 = yb - (ih - base) * k, y1 = yb + base * k;
        float[][] q = {{xa, y0, 0, 1}, {xb, y0, 1, 1}, {xb, y1, 1, 0}, {xa, y1, 0, 0}};
        float[][] s = new float[4][];
        for (int j = 0; j < 4; j++) s[j] = sommet(o.m, q[j][0], q[j][1], o.z + 0.02f, q[j][2], q[j][3], 1, 1, 1);
        quad(s, new Tex(im), 1, o.a, 0, out);
    }
}
