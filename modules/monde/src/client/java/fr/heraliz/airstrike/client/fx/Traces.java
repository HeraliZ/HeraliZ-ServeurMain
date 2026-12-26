package fr.heraliz.airstrike.client.fx;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import fr.heraliz.noyau.api.Sols;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.util.Mth;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import org.joml.Matrix4f;

import java.util.ArrayList;
import java.util.List;

/**
 * Traces laissées au sol, seulement dans le jeu du joueur (26/12) : terre brûlée sous une explosion, sillon labouré par l'hélicoptère. Rien de la
 * carte ne change. Une trace est posée sur le dessus et sur les côtés des marches de chaque bloc qu'elle couvre (les collines de l'île sont en marches de 1/8 de bloc :
 * sans leurs côtés, la tache se voyait en damier) ; toutes les traces
 * tiennent dans un seul tampon de la carte graphique, refait seulement quand l'une arrive, pâlit ou s'en va.
 */
public final class Traces {
    private static final int MAX = 20, PALIR = 100;

    private static final class Trace {
        /** Vingt nombres par carré : x, y, z des quatre coins, puis u et v des quatre coins. */
        float[] f;
        int n, couleur, lumiere;
        float force;
        long fin;
        int lien = -1;
        double x, y, z, rayon;
    }

    private static final List<Trace> TRACES = new ArrayList<>();
    private static VertexBuffer tampon;
    private static double ox, oy, oz;
    private static boolean refaire;
    private static long temps;
    private static final Matrix4f M = new Matrix4f();

    private Traces() {
    }

    /** Terre brûlée ronde ; {@code lien} : entité dont la trace partage la vie (−1 : {@code duree} ticks). */
    public static void brulure(ClientLevel l, double x, double y, double z, float rayon, float force, int duree, int lien) {
        poser(l, x, y, z, rayon, rayon, NueeRendu.NUEE.r() * Mth.TWO_PI, Nuee.I_BRULURE, 0x231B15, force, duree, lien);
    }

    /** Sillon de terre labourée, long selon {@code angle} (radians, sens du nez). */
    public static void sillon(ClientLevel l, double x, double y, double z, float demiLargeur, float demiLongueur, float angle, int terre, int lien) {
        poser(l, x, y, z, demiLargeur, demiLongueur, angle, Nuee.I_SILLON, terre, 0.95f, 0, lien);
    }

    private static void poser(ClientLevel l, double x, double y, double z, float a, float b, float angle, int image, int couleur, float force, int duree, int lien) {
        if (!NueeRendu.pret()) return;
        Trace t = new Trace();
        float co = Mth.cos(angle), si = Mth.sin(angle), r = Math.max(a, b);
        // une trace étroite est découpée plus fin que les blocs : son image reste droite
        float pas = Math.min(a, b) < 3f ? 0.25f : 1f;
        int x0 = Mth.floor((x - r) / pas), x1 = Mth.floor((x + r) / pas), z0 = Mth.floor((z - r) / pas), z1 = Mth.floor((z + r) / pas);
        int[] c = Nuee.CASES[image];
        float u0 = c[0] / 1024f, v0 = c[1] / 1024f, w = c[2] / 1024f, h = c[3] / 1024f;
        // hauteur du sol, une fois par bloc
        int bx0 = Mth.floor(x0 * pas) - 1, bz0 = Mth.floor(z0 * pas) - 1, lx = Mth.floor(x1 * pas) + 2 - bx0, lz = Mth.floor(z1 * pas) + 2 - bz0;
        float[] sols = new float[lx * lz];
        java.util.Arrays.fill(sols, Float.NaN);
        float[] f = new float[256 * 20];
        int n = 0;
        for (int bx = x0; bx <= x1; bx++) {
            for (int bz = z0; bz <= z1; bz++) {
                double xa = bx * pas, za = bz * pas;
                boolean dedans = false;
                for (int q = 0; q < 4 && !dedans; q++) {
                    float dx = (float) (xa + (q >= 2 ? pas : 0) - x), dz = (float) (za + (q == 1 || q == 2 ? pas : 0) - z);
                    dedans = Math.abs(dx * co + dz * si) < a && Math.abs(-dx * si + dz * co) < b;
                }
                if (!dedans) continue;
                // la brûlure est ronde : ses coins vides ne sont pas dessinés (un quart de la surface)
                if (image == Nuee.I_BRULURE && Math.hypot(xa + pas * 0.5 - x, za + pas * 0.5 - z) > r * 0.93 + pas * 0.71) continue;
                float s = sol(l, sols, bx0, bz0, lx, lz, xa + pas * 0.5, za + pas * 0.5);
                if (Math.abs(s - y) > 3.2f) continue;      // toit, falaise : pas de trace
                if (n + 5 > f.length / 20) f = java.util.Arrays.copyOf(f, f.length * 2);
                float gx = (float) (xa - x), gz = (float) (za - z), gy = (float) (s - y) + 0.012f;
                n = carre(f, n, gx, gz, gy, gx, gz + pas, gy, gx + pas, gz + pas, gy, gx + pas, gz, gy);
                // côtés des marches qui descendent
                for (int q = 0; q < 4; q++) {
                    int vx = q == 0 ? -1 : q == 1 ? 1 : 0, vz = q == 2 ? -1 : q == 3 ? 1 : 0;
                    float bas = sol(l, sols, bx0, bz0, lx, lz, xa + pas * (0.5 + vx), za + pas * (0.5 + vz));
                    if (bas > s - 0.01f || bas < s - 1.1f) continue;
                    float e = 0.012f, py = (float) (bas - y) + 0.012f;
                    float ax = gx + (vx > 0 ? pas + e : vx < 0 ? -e : 0), az = gz + (vz > 0 ? pas + e : vz < 0 ? -e : 0);
                    float cx = vx != 0 ? ax : gx + pas, cz = vz != 0 ? az : gz + pas;
                    n = carre(f, n, ax, az, gy, ax, az, py, cx, cz, py, cx, cz, gy);
                }
            }
        }
        if (n == 0) return;
        // place dans l'image de chaque coin, d'après sa place au sol ; au-delà du bord, l'image est vide (marge transparente)
        for (int k = 0; k < n; k++) {
            for (int q = 0; q < 4; q++) {
                float dx = f[k * 20 + q * 3], dz = f[k * 20 + q * 3 + 2];
                f[k * 20 + 12 + q * 2] = u0 + Mth.clamp((dx * co + dz * si) / a * 0.5f + 0.5f, 0.004f, 0.996f) * w;
                f[k * 20 + 13 + q * 2] = v0 + Mth.clamp((-dx * si + dz * co) / b * 0.5f + 0.5f, 0.004f, 0.996f) * h;
            }
        }
        t.f = java.util.Arrays.copyOf(f, n * 20);
        t.n = n;
        t.x = x;
        t.y = y;
        t.z = z;
        t.rayon = r;
        t.couleur = couleur;
        t.force = force;
        t.fin = duree > 0 ? temps + duree : Long.MAX_VALUE;
        t.lien = lien;
        BlockPos p = BlockPos.containing(x, y + 1, z);
        t.lumiere = Math.max(0, l.getBrightness(LightLayer.BLOCK, p)) << 4 | l.getBrightness(LightLayer.SKY, p) << 20;
        if (TRACES.size() >= MAX) {
            for (int i = 0; i < TRACES.size(); i++) {
                if (TRACES.get(i).lien < 0) {
                    TRACES.remove(i);
                    break;
                }
            }
        }
        TRACES.add(t);
        refaire = true;
    }

    private static int carre(float[] f, int n, float x0, float z0, float y0, float x1, float z1, float y1, float x2, float z2, float y2, float x3, float z3, float y3) {
        int k = n * 20;
        f[k] = x0;
        f[k + 1] = y0;
        f[k + 2] = z0;
        f[k + 3] = x1;
        f[k + 4] = y1;
        f[k + 5] = z1;
        f[k + 6] = x2;
        f[k + 7] = y2;
        f[k + 8] = z2;
        f[k + 9] = x3;
        f[k + 10] = y3;
        f[k + 11] = z3;
        return n + 1;
    }

    /** Hauteur du sol sous ce point, lue une seule fois par bloc. */
    private static float sol(ClientLevel l, float[] sols, int bx0, int bz0, int lx, int lz, double x, double z) {
        int i = Mth.floor(x) - bx0, j = Mth.floor(z) - bz0;
        if (i < 0 || j < 0 || i >= lx || j >= lz) return terrain(l, Mth.floor(x), Mth.floor(z));
        float s = sols[i * lz + j];
        if (Float.isNaN(s)) sols[i * lz + j] = s = terrain(l, Mth.floor(x), Mth.floor(z));
        return s;
    }

    private static final BlockPos.MutableBlockPos P = new BlockPos.MutableBlockPos();
    private static final int CREUSER = 8;

    /**
     * Le vrai sol sous ce point : on traverse les décors. Leur volume (celui que les joueurs heurtent) est une boîte invisible autour du modèle : posée
     * dessus, la trace flottait en pans sombres autour d'un avion garé. Sol : bloc plein, couche de l'île, bloc de Minecraft où l'on marche.
     */
    private static float terrain(ClientLevel l, int x, int z) {
        int h = l.getHeight(Heightmap.Types.MOTION_BLOCKING, x, z);
        for (int k = 0; k < CREUSER; k++) {
            BlockState s = l.getBlockState(P.set(x, h - 1 - k, z));
            if (s.isSolidRender(l, P) || s.is(Sols.COUCHES) || l.getBlockState(P.move(0, 1, 0)).is(Sols.COUCHES)
                    || s.getRenderShape() != RenderShape.INVISIBLE && !s.hasBlockEntity() && BuiltInRegistries.BLOCK.getKey(s.getBlock()).getNamespace().equals("minecraft")
                    && !s.getCollisionShape(l, P.set(x, h - 1 - k, z)).isEmpty()) {
                return (float) Sols.dessus(l, x, h - k, z);
            }
        }
        return -1e6f;
    }

    /** Une grande trace couvre-t-elle déjà cet endroit (feu de l'épave sous sa propre trace) ? Une couche de moins à peindre. */
    public static boolean couverte(double x, double z, float rayon) {
        for (int i = 0; i < TRACES.size(); i++) {
            Trace t = TRACES.get(i);
            if (t.lien >= 0 && t.rayon >= rayon && (t.x - x) * (t.x - x) + (t.z - z) * (t.z - z) < 9) return true;
        }
        return false;
    }

    /** Une entité a-t-elle déjà ses traces ? */
    public static boolean liee(int entite) {
        for (int i = 0; i < TRACES.size(); i++) if (TRACES.get(i).lien == entite) return true;
        return false;
    }

    public static void tick() {
        temps++;
        if (TRACES.isEmpty()) return;
        ClientLevel l = Minecraft.getInstance().level;
        if (l == null) {
            vider();
            return;
        }
        for (int i = TRACES.size() - 1; i >= 0; i--) {
            Trace t = TRACES.get(i);
            if (t.lien >= 0 && t.fin == Long.MAX_VALUE && l.getEntity(t.lien) == null) t.fin = temps + PALIR;
            if (temps >= t.fin) {
                TRACES.remove(i);
                refaire = true;
            } else if (t.fin - temps < PALIR && temps % 5 == 0) {
                refaire = true;
            }
        }
    }

    public static void vider() {
        TRACES.clear();
        refaire = true;
    }

    /** Après le terrain plein, avant les entités : une commande. */
    public static void dessiner(RenderLevelStageEvent e) {
        if (TRACES.isEmpty() || !NueeRendu.pret() || !Reglage.fumee()) return;
        Vec3 o = e.getCamera().getPosition();
        boolean vue = false;
        for (int i = 0; i < TRACES.size() && !vue; i++) {
            Trace t = TRACES.get(i);
            vue = o.distanceToSqr(t.x, t.y, t.z) < 128 * 128 && e.getFrustum().isVisible(new AABB(t.x - t.rayon, t.y - 3, t.z - t.rayon, t.x + t.rayon, t.y + 4, t.z + t.rayon));
        }
        if (!vue) return;
        if (refaire || tampon == null) envoyer();
        Matrix4f m = e.getPoseStack().last().pose();
        ShaderInstance s = NueeRendu.etat(m, o, e.getPartialTick());
        RenderSystem.enablePolygonOffset();
        RenderSystem.polygonOffset(-2f, -6f);
        tampon.bind();
        tampon.drawWithShader(M.set(m).translate((float) (ox - o.x), (float) (oy - o.y), (float) (oz - o.z)), e.getProjectionMatrix(), s);
        RenderSystem.polygonOffset(0f, 0f);
        RenderSystem.disablePolygonOffset();
        NueeRendu.fini();
    }

    private static void envoyer() {
        refaire = false;
        Trace p = TRACES.get(0);
        ox = Math.floor(p.x);
        oy = Math.floor(p.y);
        oz = Math.floor(p.z);
        BufferBuilder bb = new BufferBuilder(1 << 14);
        bb.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.NEW_ENTITY);
        for (int i = 0; i < TRACES.size(); i++) {
            Trace t = TRACES.get(i);
            float a = t.force * Mth.clamp((t.fin - temps) / (float) PALIR, 0f, 1f);
            float r = (t.couleur >> 16 & 255) / 255f, g = (t.couleur >> 8 & 255) / 255f, b = (t.couleur & 255) / 255f;
            float x = (float) (t.x - ox), y = (float) (t.y - oy) + i * 0.0007f, z = (float) (t.z - oz);
            for (int k = 0; k < t.n; k++) {
                for (int s = 0; s < 4; s++) {
                    int q = k * 20 + s * 3, m = k * 20 + 12 + s * 2;
                    bb.vertex(x + t.f[q], y + t.f[q + 1], z + t.f[q + 2], r, g, b, a, t.f[m], t.f[m + 1], OverlayTexture.NO_OVERLAY, t.lumiere, 0f, 0f, -1f);
                }
            }
        }
        if (tampon == null) tampon = new VertexBuffer(VertexBuffer.Usage.STATIC);
        tampon.bind();
        tampon.upload(bb.end());
        VertexBuffer.unbind();
    }
}
