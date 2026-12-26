package fr.heraliz.airstrike.client.fx;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import fr.heraliz.airstrike.client.ClientStrikes;
import fr.heraliz.airstrike.client.model.GeoModel;
import fr.heraliz.airstrike.client.model.ModModels;
import fr.heraliz.airstrike.client.render.ModRenderTypes;
import fr.heraliz.airstrike.strike.FlightPath;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;

/**
 * Traînées d'un avion de frappe (26/12) : gaz bruns des moteurs, et vapeur blanche au bout des ailes quand il tire sur le manche. Un point par tick et
 * par traînée, gardé dans des tableaux ; à l'image, un ruban doux par traînée. Avant : jusqu'à 400 particules à la fois, une à une.
 */
public final class Sillage {
    private static final int N = 44;
    private static final String[] JET = {"exhaust_r", "exhaust_l"}, CARGO = {"exhaust_0", "exhaust_1", "exhaust_2", "exhaust_3"};
    /** Bouts d'aile de l'avion d'attaque. */
    private static final double[] BOUT = {8.88, -0.12, 0.55};
    private static final double[] ORI = new double[3];

    private final boolean jet;
    private final int lignes;
    private final double[] px, py, pz;
    private final float[] force;
    private int tete, nombre;
    private double dernier = Double.NaN;

    public Sillage(boolean jet) {
        this.jet = jet;
        this.lignes = 4;
        this.px = new double[lignes * N];
        this.py = new double[lignes * N];
        this.pz = new double[lignes * N];
        this.force = new float[lignes * N];
    }

    /** Une fois par tick, l'avion en vol à l'heure {@code t}. */
    public void noter(ClientStrikes.ClientStrike cs, double t) {
        if (!(t - dernier > 0.2 && t - dernier < 3.0)) nombre = 0;      // reprise, saut de temps : on repart de zéro
        dernier = t;
        tete = (tete + 1) % N;
        if (nombre < N) nombre++;
        poser(cs, t, tete);
    }

    private void poser(ClientStrikes.ClientStrike cs, double t, int rang) {
        FlightPath path = cs.strike.path;
        Vec3 p = path.position(t);
        path.orientation(t, ORI);
        GeoModel m = jet ? ModModels.jet() : ModModels.cargo();
        double ech = jet ? 1.0 / 16.0 : 2.0 / 16.0;
        float tire = jet ? Mth.clamp(((float) Math.abs(ORI[2]) - 20f) / 25f, 0f, 1f) : 0f;
        for (int l = 0; l < lignes; l++) {
            Vec3 o;
            float f = 1f;
            if (jet && l >= 2) {
                o = FlightPath.rotate(l == 2 ? BOUT[0] : -BOUT[0], BOUT[1], BOUT[2], ORI[0], ORI[1], ORI[2]);
                f = tire;
            } else {
                Vec3 e = m.point(jet ? JET[l] : CARGO[l]);
                o = FlightPath.rotate(e.x * ech, e.y * ech, e.z * ech, ORI[0], ORI[1], ORI[2]);
            }
            int i = l * N + rang;
            px[i] = p.x + o.x;
            py[i] = p.y + o.y;
            pz[i] = p.z + o.z;
            force[i] = f;
        }
    }

    // bout du ruban au moment de l'image (pas encore noté)
    private final double[] bx = new double[4], by = new double[4], bz = new double[4];
    private final float[] bf = new float[4];

    public void dessiner(ClientStrikes.ClientStrike cs, double t, PoseStack ps, MultiBufferSource buffers, Vec3 cam, Frustum frustum, float ciel) {
        if (nombre < 2) return;
        double age0 = t - dernier;
        if (age0 > N || age0 < -1.5) return;
        boolean vole = t <= cs.strike.path.duration && age0 < 1.5;
        int vieux = (tete - nombre + 1 + N) % N;
        if (!frustum.isVisible(new AABB(px[tete], py[tete], pz[tete], px[vieux], py[vieux], pz[vieux]).inflate(24))) return;
        if (vole) {
            // place exacte des sorties à cette image, prise dans la case suivante (elle sera réécrite au prochain tick)
            int libre = (tete + 1) % N;
            for (int l = 0; l < lignes; l++) {
                int i = l * N + libre;
                bx[l] = px[i];
                by[l] = py[i];
                bz[l] = pz[i];
                bf[l] = force[i];
            }
            poser(cs, t, libre);
            for (int l = 0; l < lignes; l++) {
                int i = l * N + libre;
                double sx = px[i], sy = py[i], sz = pz[i];
                float sf = force[i];
                px[i] = bx[l];
                py[i] = by[l];
                pz[i] = bz[l];
                force[i] = bf[l];
                bx[l] = sx;
                by[l] = sy;
                bz[l] = sz;
                bf[l] = sf;
            }
        }
        VertexConsumer vc = buffers.getBuffer(ModRenderTypes.SMOKE);
        Matrix4f m = ps.last().pose();
        for (int l = 0; l < lignes; l++) {
            boolean vapeur = jet && l >= 2;
            float r = vapeur ? 0.95f : jet ? 0.30f : 0.24f, v = vapeur ? 0.96f : jet ? 0.27f : 0.22f, b = vapeur ? 0.98f : jet ? 0.24f : 0.20f;
            r *= 0.25f + 0.75f * ciel;
            v *= 0.25f + 0.75f * ciel;
            b *= 0.25f + 0.75f * ciel;
            double ax = 0, ay = 0, az = 0;
            float al = 0, aa = 0;
            boolean suite = false;
            int max = vapeur ? Math.min(nombre, 26) : nombre;
            for (int k = vole ? -1 : 0; k < max; k++) {
                double x, y, z;
                float f, age;
                if (k < 0) {
                    x = bx[l];
                    y = by[l];
                    z = bz[l];
                    f = bf[l];
                    age = 0f;
                } else {
                    int i = l * N + (tete - k + N) % N;
                    x = px[i];
                    y = py[i];
                    z = pz[i];
                    f = force[i];
                    age = (float) Math.max(0, k + age0);
                }
                float fin = 1f - age / (vapeur ? 26f : N);
                float larg = vapeur ? 0.05f + 0.028f * age : (jet ? 0.30f : 0.38f) + 0.045f * age;
                float alpha = fin <= 0f ? 0f : f * (vapeur ? 0.55f * fin * fin : (jet ? 0.30f : 0.34f) * fin * fin * Math.min(1f, 0.25f + age * 0.35f));
                x -= cam.x;
                y -= cam.y + (vapeur ? 0 : -0.012 * age);
                z -= cam.z;
                if (suite && (alpha > 0.004f || aa > 0.004f)) ruban(vc, m, ax, ay, az, al, aa, x, y, z, larg, alpha, r, v, b);
                ax = x;
                ay = y;
                az = z;
                al = larg;
                aa = alpha;
                suite = true;
            }
        }
    }

    /** Morceau de ruban face à la caméra, plein au milieu, transparent aux bords. */
    private static void ruban(VertexConsumer vc, Matrix4f m, double ax, double ay, double az, float la, float aa, double bx, double by, double bz, float lb, float ab,
                              float r, float v, float b) {
        double dx = bx - ax, dy = by - ay, dz = bz - az;
        double sx = dy * az - dz * ay, sy = dz * ax - dx * az, sz = dx * ay - dy * ax, l = Math.sqrt(sx * sx + sy * sy + sz * sz);
        if (l < 1e-6) return;
        sx /= l;
        sy /= l;
        sz /= l;
        float x0 = (float) (ax - sx * la), y0 = (float) (ay - sy * la), z0 = (float) (az - sz * la), x1 = (float) (bx - sx * lb), y1 = (float) (by - sy * lb), z1 = (float) (bz - sz * lb);
        float x2 = (float) (ax + sx * la), y2 = (float) (ay + sy * la), z2 = (float) (az + sz * la), x3 = (float) (bx + sx * lb), y3 = (float) (by + sy * lb), z3 = (float) (bz + sz * lb);
        float cx = (float) ax, cy = (float) ay, cz = (float) az, ex = (float) bx, ey = (float) by, ez = (float) bz;
        vc.vertex(m, x0, y0, z0).color(r, v, b, 0f).endVertex();
        vc.vertex(m, x1, y1, z1).color(r, v, b, 0f).endVertex();
        vc.vertex(m, ex, ey, ez).color(r, v, b, ab).endVertex();
        vc.vertex(m, cx, cy, cz).color(r, v, b, aa).endVertex();
        vc.vertex(m, cx, cy, cz).color(r, v, b, aa).endVertex();
        vc.vertex(m, ex, ey, ez).color(r, v, b, ab).endVertex();
        vc.vertex(m, x3, y3, z3).color(r, v, b, 0f).endVertex();
        vc.vertex(m, x2, y2, z2).color(r, v, b, 0f).endVertex();
    }
}
