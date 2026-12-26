package fr.heraliz.airstrike.client.fx;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import org.joml.Matrix4f;

import java.util.ArrayList;
import java.util.List;

/**
 * Traces laissées au sol, seulement dans le jeu du joueur (26/12) : terre brûlée sous une explosion, sillon labouré par l'hélicoptère. Rien de la
 * carte ne change. Une trace est posée sur le dessus de chaque bloc qu'elle couvre (elle suit les marches et les pentes) ; toutes les traces
 * tiennent dans un seul tampon de la carte graphique, refait seulement quand l'une arrive, pâlit ou s'en va.
 */
public final class Traces {
    private static final int MAX = 20, PALIR = 100;

    private static final class Trace {
        /** Carrés : x, y, z du coin, puis u et v des quatre coins ; onze nombres par carré. */
        float[] f;
        int n, couleur, lumiere;
        float force, pas;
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
        poser(l, x, y, z, rayon, rayon, NueeRendu.NUEE.r() * Mth.TWO_PI, Nuee.I_BRULURE, 0x1B1613, force, duree, lien);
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
        float[] f = new float[(x1 - x0 + 1) * (z1 - z0 + 1) * 11];
        int[] c = Nuee.CASES[image];
        float u0 = c[0] / 1024f, v0 = c[1] / 1024f, w = c[2] / 1024f, h = c[3] / 1024f;
        int n = 0;
        for (int bx = x0; bx <= x1; bx++) {
            for (int bz = z0; bz <= z1; bz++) {
                int k = n * 11;
                boolean dedans = false;
                for (int q = 0; q < 4; q++) {
                    float dx = (float) ((bx + (q == 2 || q == 3 ? 1 : 0)) * pas - x), dz = (float) ((bz + (q == 1 || q == 2 ? 1 : 0)) * pas - z);
                    float u = (dx * co + dz * si) / a * 0.5f + 0.5f, v = (-dx * si + dz * co) / b * 0.5f + 0.5f;
                    dedans |= u > 0f && u < 1f && v > 0f && v < 1f;
                    f[k + 3 + q * 2] = u;
                    f[k + 4 + q * 2] = v;
                }
                if (!dedans) continue;
                float s = NueeRendu.sol(l, (bx + 0.5) * pas, (bz + 0.5) * pas);
                if (Math.abs(s - y) > 3.2f) continue;      // toit, falaise : pas de trace
                f[k] = (float) (bx * pas - x);
                f[k + 1] = (float) (s - y);
                f[k + 2] = (float) (bz * pas - z);
                n++;
            }
        }
        if (n == 0) return;
        // coins ramenés dans la case de l'image : au-delà du bord, l'image est vide (marge transparente)
        for (int k = 0; k < n; k++) {
            for (int q = 0; q < 4; q++) {
                f[k * 11 + 3 + q * 2] = u0 + Mth.clamp(f[k * 11 + 3 + q * 2], 0.004f, 0.996f) * w;
                f[k * 11 + 4 + q * 2] = v0 + Mth.clamp(f[k * 11 + 4 + q * 2], 0.004f, 0.996f) * h;
            }
        }
        t.f = java.util.Arrays.copyOf(f, n * 11);
        t.n = n;
        t.pas = pas;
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
        if (TRACES.isEmpty() || !NueeRendu.pret()) return;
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
        bb.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.BLOCK);
        for (int i = 0; i < TRACES.size(); i++) {
            Trace t = TRACES.get(i);
            float a = t.force * Mth.clamp((t.fin - temps) / (float) PALIR, 0f, 1f);
            float r = (t.couleur >> 16 & 255) / 255f, g = (t.couleur >> 8 & 255) / 255f, b = (t.couleur & 255) / 255f;
            for (int k = 0; k < t.n; k++) {
                int q = k * 11;
                float x = (float) (t.x - ox) + t.f[q], y = (float) (t.y - oy) + t.f[q + 1] + 0.012f + i * 0.0007f, z = (float) (t.z - oz) + t.f[q + 2];
                for (int s = 0; s < 4; s++) {
                    bb.vertex(x + (s == 2 || s == 3 ? t.pas : 0f), y, z + (s == 1 || s == 2 ? t.pas : 0f), r, g, b, a, t.f[q + 3 + s * 2], t.f[q + 4 + s * 2],
                            OverlayTexture.NO_OVERLAY, t.lumiere, 0f, 0f, -1f);
                }
            }
        }
        if (tampon == null) tampon = new VertexBuffer(VertexBuffer.Usage.STATIC);
        tampon.bind();
        tampon.upload(bb.end());
        VertexBuffer.unbind();
    }
}
