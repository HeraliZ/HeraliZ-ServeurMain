package fr.heraliz.armory.client;

import com.mojang.blaze3d.platform.NativeImage;
import com.mojang.blaze3d.vertex.PoseStack;
import fr.heraliz.armory.HeralizArmory;
import java.io.IOException;
import java.io.InputStream;
import java.util.Arrays;
import java.util.BitSet;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.ResourceLocation;
import org.joml.Vector3f;
import org.joml.Vector4f;

/**
 * Faces d'armure que l'on ne voit jamais de dos (24/12, foule) : l'interieur d'une manche, d'une botte, d'une poche. Une piece se dessine des deux cotes (un
 * tissu ouvert se voit de l'interieur), donc la carte graphique peignait aussi le fond de chaque boite, cache par son devant. Ici, une face dont aucun rayon
 * parti du dos ne sort (les autres faces pleines de la meme partie et le corps du joueur l'arretent) n'est plus envoyee quand elle tourne le dos : la moitie
 * des faces des tenues, meme image. Calcule une fois par modele, en fond, a sa premiere apparition dans une foule ; en attendant, tout est dessine.
 */
final class FacesCachees {
    /** Le corps de chaque partie ({@link MeshArmorModel#PARTS}), en points, un peu rentre : le plus fin des corps de l'apparence, bras fins compris. */
    private static final float[][] CORPS = {{-3.8F, -7.8F, -3.8F, 3.8F, -0.2F, 3.8F}, {-3.8F, 0.2F, -1.95F, 3.8F, 11.8F, 1.95F}, {-1.8F, -1.8F, -1.7F, 0.6F, 9.8F, 1.7F},
            {-0.6F, -1.8F, -1.7F, 1.8F, 9.8F, 1.7F}, {-1.75F, 0.2F, -1.75F, 1.75F, 11.0F, 1.75F}, {-1.75F, 0.2F, -1.75F, 1.75F, 11.0F, 1.75F}};
    /** Un point de la face en essaie un quart, son voisin le quart suivant. */
    private static final float[][] DIRECTIONS = directions(1600);
    private static final int QUARTS = 4, COTE = 5;
    /** Depart d'un rayon derriere la face, et defaut de planeite accepte, en blocs ; bord commun de deux faces : le calcul n'y laisse pas de fente. */
    private static final double RECUL = 2.0E-4, PLAT = 1.0E-4, BORD = 1.0E-4;
    private static final ExecutorService FOND = Executors.newSingleThreadExecutor(r -> {
        Thread t = new Thread(r, "HeraliZ-armures-faces");
        t.setDaemon(true);
        t.setPriority(Thread.MIN_PRIORITY);
        return t;
    });
    /** Points pleins des images deja lues (fil de fond seulement) ; un rechargement des ressources les fait relire. */
    private static final Map<ResourceLocation, Masque> MASQUES = new HashMap<>();

    private record Masque(int l, int h, BitSet pleins) {
        boolean plein(double u, double v) {
            int x = Math.max(0, Math.min(l - 1, (int) (u * l))), y = Math.max(0, Math.min(h - 1, (int) (v * h)));
            return pleins.get(y * l + x);
        }
    }

    private FacesCachees() {
    }

    static void oublier() {
        FOND.execute(MASQUES::clear);
    }

    static void etudier(MeshArmorModel.Plat p, ResourceLocation image) {
        FOND.execute(() -> {
            try {
                Masque m = MASQUES.get(image);
                if (m == null) MASQUES.put(image, m = lire(image));
                p.plans = plans(p.blocs, m);
            } catch (IOException | RuntimeException e) {
                HeralizArmory.LOGGER.warn("Faces cachees de {} : toutes dessinees", image, e);
            }
        });
    }

    private static Masque lire(ResourceLocation image) throws IOException {
        try (InputStream in = Minecraft.getInstance().getResourceManager().open(image); NativeImage n = NativeImage.read(in)) {
            BitSet b = new BitSet(n.getWidth() * n.getHeight());
            for (int y = 0; y < n.getHeight(); y++) for (int x = 0; x < n.getWidth(); x++) if ((n.getPixelRGBA(x, y) >>> 24) >= 250) b.set(y * n.getWidth() + x);
            return new Masque(n.getWidth(), n.getHeight(), b);
        }
    }

    /** Plans des faces de chaque bloc : les faces d'une meme partie du corps se cachent entre elles, quel que soit leur bloc. */
    static float[][] plans(MeshArmorModel.Bloc[] blocs, Masque image) {
        float[][] plans = new float[blocs.length][];
        for (int i = 0; i < CORPS.length; i++) {
            int n = 0;
            for (MeshArmorModel.Bloc b : blocs) if (b.partie() == i) n += b.faces().length;
            float[] f = new float[n];
            n = 0;
            for (MeshArmorModel.Bloc b : blocs) {
                if (b.partie() != i) continue;
                deplacer(b, f, n);
                n += b.faces().length;
            }
            float[] tous = plans(f, CORPS[i], image);
            n = 0;
            for (int k = 0; k < blocs.length; k++) {
                if (blocs[k].partie() != i) continue;
                plans[k] = Arrays.copyOfRange(tous, n, n + blocs[k].sommets());   // quatre nombres par face, quatre sommets par face
                n += blocs[k].sommets();
            }
        }
        return plans;
    }

    /** Copie un bloc en o, dans le repere de sa partie du corps. */
    private static void deplacer(MeshArmorModel.Bloc b, float[] ou, int o) {
        System.arraycopy(b.faces(), 0, ou, o, b.faces().length);
        if (b.enfant() == null) return;
        PoseStack pose = new PoseStack();
        b.enfant().translateAndRotate(pose);
        Vector4f p = new Vector4f();
        Vector3f n = new Vector3f();
        for (int k = o; k < o + b.faces().length; k += MeshArmorModel.STRIDE) {
            pose.last().pose().transform(p.set(ou[k], ou[k + 1], ou[k + 2], 1.0F));
            pose.last().normal().transform(n.set(ou[k + 5], ou[k + 6], ou[k + 7]));
            ou[k] = p.x;
            ou[k + 1] = p.y;
            ou[k + 2] = p.z;
            ou[k + 5] = n.x;
            ou[k + 6] = n.y;
            ou[k + 7] = n.z;
        }
    }

    /**
     * Par face : plan {x, y, z, d} oriente comme elle, en blocs dans le repere de la partie ; {0, 0, 0, 1} si son dos peut se voir (jamais derriere ce plan-la).
     */
    static float[] plans(float[] f, float[] corps, Masque image) {
        int n = f.length / (4 * MeshArmorModel.STRIDE);
        double[][] coins = new double[n][];
        double[][] normales = new double[n][];
        for (int q = 0; q < n; q++) {
            double[] c = new double[20];
            for (int k = 0; k < 4; k++) for (int j = 0; j < 5; j++) c[k * 5 + j] = f[(q * 4 + k) * MeshArmorModel.STRIDE + j];
            coins[q] = c;
            double ax = c[10] - c[0], ay = c[11] - c[1], az = c[12] - c[2], bx = c[15] - c[5], by = c[16] - c[6], bz = c[17] - c[7];
            double nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx, l = Math.sqrt(nx * nx + ny * ny + nz * nz), s = 0;
            for (int k = 0; k < 4; k++) {
                int o = (q * 4 + k) * MeshArmorModel.STRIDE + 5;
                s += nx * f[o] + ny * f[o + 1] + nz * f[o + 2];
            }
            if (l < 1.0E-10 || s == 0) continue;   // face sans surface ou sans cote : toujours dessinee, et n'arrete aucun rayon
            if (s < 0) l = -l;
            normales[q] = new double[]{nx / l, ny / l, nz / l};
        }
        float[] plans = new float[n * 4];
        for (int q = 0; q < n; q++) {
            double[] c = coins[q], m = normales[q];
            plans[q * 4 + 3] = 1.0F;
            if (m == null || !plane(c, m) || dosVisible(q, coins, normales, corps, image)) continue;
            plans[q * 4] = (float) m[0];
            plans[q * 4 + 1] = (float) m[1];
            plans[q * 4 + 2] = (float) m[2];
            plans[q * 4 + 3] = (float) -(m[0] * c[0] + m[1] * c[1] + m[2] * c[2]);
        }
        return plans;
    }

    private static boolean plane(double[] c, double[] m) {
        for (int k = 5; k < 20; k += 5) if (Math.abs((c[k] - c[0]) * m[0] + (c[k + 1] - c[1]) * m[1] + (c[k + 2] - c[2]) * m[2]) > PLAT) return false;
        return true;
    }

    /** Vingt-cinq points de la face, dans tous les sens derriere elle : un seul rayon qui sort suffit. */
    private static boolean dosVisible(int q, double[][] coins, double[][] normales, float[] corps, Masque image) {
        double[] c = coins[q], m = normales[q];
        // ce qui a arrete un rayon arrete presque toujours celui du point voisin, dans le meme sens : essaye en premier
        int[] arrets = new int[DIRECTIONS.length];
        for (int p = 0; p < COTE * COTE; p++) {
            double a = 0.04 + 0.92 / (COTE - 1) * (p % COTE), b = 0.04 + 0.92 / (COTE - 1) * (p / COTE), p0 = (1 - a) * (1 - b), p1 = a * (1 - b), p2 = a * b, p3 = (1 - a) * b;
            double x = c[0] * p0 + c[5] * p1 + c[10] * p2 + c[15] * p3 - m[0] * RECUL;
            double y = c[1] * p0 + c[6] * p1 + c[11] * p2 + c[16] * p3 - m[1] * RECUL;
            double z = c[2] * p0 + c[7] * p1 + c[12] * p2 + c[17] * p3 - m[2] * RECUL;
            for (int i = p % QUARTS; i < DIRECTIONS.length; i += QUARTS) {
                float[] d = DIRECTIONS[i];
                if (d[0] * m[0] + d[1] * m[1] + d[2] * m[2] > -0.03 || dansLeCorps(x, y, z, d, corps)) continue;
                if (arrete(arrets[i], q, x, y, z, d, coins, normales, image)) continue;
                int f = 0;
                while (f < coins.length && !arrete(f, q, x, y, z, d, coins, normales, image)) f++;
                if (f == coins.length) return true;
                arrets[i] = f;
            }
        }
        return false;
    }

    private static boolean dansLeCorps(double x, double y, double z, float[] d, float[] b) {
        double t0 = 1.0E-4, t1 = 1.0E9;
        for (int k = 0; k < 3; k++) {
            double o = k == 0 ? x : k == 1 ? y : z, min = b[k] / 16.0, max = b[k + 3] / 16.0;
            if (Math.abs(d[k]) < 1.0E-9) {
                if (o < min || o > max) return false;
                continue;
            }
            double u = (min - o) / d[k], v = (max - o) / d[k];
            t0 = Math.max(t0, Math.min(u, v));
            t1 = Math.min(t1, Math.max(u, v));
        }
        return t0 < t1;
    }

    /** La face f arrete-t-elle ce rayon parti du dos de q, avec un point plein de son image ? */
    private static boolean arrete(int f, int q, double x, double y, double z, float[] d, double[][] coins, double[][] normales, Masque image) {
        double[] n = normales[f];
        if (f == q || n == null) return false;
        double den = d[0] * n[0] + d[1] * n[1] + d[2] * n[2];
        if (Math.abs(den) < 1.0E-7) return false;
        double[] c = coins[f];
        double t = ((c[0] - x) * n[0] + (c[1] - y) * n[1] + (c[2] - z) * n[2]) / den;
        if (t < 1.0E-5) return false;
        double hx = x + t * d[0] - c[0], hy = y + t * d[1] - c[1], hz = z + t * d[2] - c[2];
        // les deux triangles que la carte graphique dessine : coins 0 1 2 et 2 3 0
        for (int i = 5; i <= 10; i += 5) {
            int j = i + 5;
            double ax = c[i] - c[0], ay = c[i + 1] - c[1], az = c[i + 2] - c[2], bx = c[j] - c[0], by = c[j + 1] - c[1], bz = c[j + 2] - c[2];
            double aa = ax * ax + ay * ay + az * az, ab = ax * bx + ay * by + az * bz, bb = bx * bx + by * by + bz * bz, dd = aa * bb - ab * ab;
            if (dd <= 1.0E-16) continue;
            double ha = hx * ax + hy * ay + hz * az, hb = hx * bx + hy * by + hz * bz, s = (bb * ha - ab * hb) / dd, u = (aa * hb - ab * ha) / dd;
            if (s < -BORD || u < -BORD || s + u > 1 + BORD) continue;
            return image.plein(c[3] * (1 - s - u) + c[i + 3] * s + c[j + 3] * u, c[4] * (1 - s - u) + c[i + 4] * s + c[j + 4] * u);
        }
        return false;
    }

    /** Sens repartis regulierement sur une sphere. */
    private static float[][] directions(int n) {
        float[][] d = new float[n][];
        for (int i = 0; i < n; i++) {
            double y = 1 - 2 * (i + 0.5) / n, r = Math.sqrt(1 - y * y), a = Math.PI * (1 + Math.sqrt(5)) * (i + 0.5);
            d[i] = new float[]{(float) (r * Math.cos(a)), (float) y, (float) (r * Math.sin(a))};
        }
        return d;
    }

    /** Part des faces dont le dos ne se voit jamais (essais hors du jeu). */
    static int comptees(float[] plans) {
        int n = 0;
        for (int i = 0; i < plans.length; i += 4) if (plans[i] != 0 || plans[i + 1] != 0 || plans[i + 2] != 0) n++;
        return n;
    }
}
