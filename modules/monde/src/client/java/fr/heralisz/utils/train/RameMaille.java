package fr.heralisz.utils.train;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import fr.heralisz.utils.HeraliszUtils;
import java.io.IOException;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.Comparator;
import java.util.List;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.ResourceLocation;
import org.joml.FrustumIntersection;
import org.lwjgl.opengl.GL11;

/**
 * Faces d'un véhicule réunies dans un seul tampon et rangées pour n'envoyer que celles qui peuvent se voir (26/12 : le train coûtait 29 ms par image à quai).
 * Ordre : étage (0 : meubles et caisse, 1 : murs, sol et plafond, peints après puisque les meubles les cachent), tranche de longueur, puis côté (tournées
 * vers -z, ni l'un ni l'autre, tournées vers +z). Vu de dehors, tout ce qui regarde de l'autre côté est sauté ; une tranche hors du champ aussi.
 */
final class RameMaille {
    static final int TRANCHES = 6;
    private static final float BORD = 11.4f, PAS = 2 * BORD / TRANCHES;
    /** Au-delà (z du véhicule), la caméra est dehors, d'un côté : les faces tournées de l'autre ne se voient pas. */
    static final float FLANC = 2.4f;

    /** Groupe d'un fichier HZT1 (ModeleTrain) : ses faces, 4 sommets de 28 octets chacune. */
    record Groupe(String nom, ResourceLocation texture, int nature, float gx, float gy, float gz, int porte, ByteBuffer octets, int debut, int faces) {
        float f(int face, int sommet, int champ) {
            return octets.getFloat(debut + (face * 4 + sommet) * 28 + champ * 4);
        }
    }

    final ResourceLocation texture;
    private final VertexBuffer vbo;
    /** Première face de chaque case (étage, tranche, côté) ; une de plus pour la fin. */
    private final int[] debuts = new int[2 * TRANCHES * 3 + 1];
    private final float[] bas = new float[TRANCHES * 3], haut = new float[TRANCHES * 3];
    private final boolean[] pleine = new boolean[TRANCHES], vue = new boolean[TRANCHES];
    /** Faces envoyées depuis le début de l'image (journal, essais). */
    static int envoyees;

    static List<Groupe> lire(String nom) {
        ResourceLocation rl = new ResourceLocation(HeraliszUtils.MODID, "train/" + nom + ".bin");
        List<Groupe> l = new ArrayList<>();
        try (InputStream in = Minecraft.getInstance().getResourceManager().open(rl)) {
            ByteBuffer b = ByteBuffer.wrap(in.readAllBytes()).order(ByteOrder.LITTLE_ENDIAN);
            if (b.getInt() != 0x31545A48) throw new IOException("pas un modèle HZT1");
            for (int n = b.getInt(); n > 0; n--) {
                String g = chaine(b);
                ResourceLocation tex = new ResourceLocation(chaine(b));
                int nature = b.get();
                float gx = b.getFloat(), gy = b.getFloat(), gz = b.getFloat();
                int porte = b.getInt(), nv = b.getInt();
                l.add(new Groupe(g, tex, nature, gx, gy, gz, porte, b, b.position(), nv / 4));
                b.position(b.position() + nv * 28);
            }
        } catch (IOException | RuntimeException ex) {
            HeraliszUtils.LOG.error("Modèle de train illisible : {}", rl, ex);
        }
        return l;
    }

    private static String chaine(ByteBuffer b) {
        byte[] o = new byte[b.getShort() & 0xFFFF];
        b.get(o);
        return new String(o, StandardCharsets.UTF_8);
    }

    /** Lumière que prend un groupe, écrite dans l'opacité de ses sommets (train.vsh) : 255 la caisse, 128 l'intérieur éclairé, 0 ce qui brille seul. */
    static int lumiere(Groupe g) {
        return g.nature == ModeleTrain.INTERIEUR || g.nom.equals("taches") ? 128 : g.nature == ModeleTrain.LUMIERE || g.nature == ModeleTrain.FAISCEAU ? 0 : 255;
    }

    static void ajouter(BufferBuilder bb, Groupe g, int face, int lumiere) {
        ByteBuffer b = g.octets;
        for (int s = 0; s < 4; s++) {
            int o = g.debut + (face * 4 + s) * 28;
            bb.vertex(b.getFloat(o), b.getFloat(o + 4), b.getFloat(o + 8)).uv(b.getFloat(o + 12), b.getFloat(o + 16))
                    .color(b.get(o + 20) & 255, b.get(o + 21) & 255, b.get(o + 22) & 255, lumiere).normal(b.get(o + 24) / 127f, b.get(o + 25) / 127f, b.get(o + 26) / 127f).endVertex();
        }
    }

    static VertexBuffer tampon(BufferBuilder bb) {
        VertexBuffer v = new VertexBuffer(VertexBuffer.Usage.STATIC);
        v.bind();
        v.upload(bb.end());
        VertexBuffer.unbind();
        return v;
    }

    /** interieur : meubles d'abord, puis murs, sol et plafond ; sinon, dans chaque case, la face la plus au dehors d'abord (la porte ouverte cache la caisse). */
    RameMaille(List<Groupe> groupes, boolean interieur, BufferBuilder bb) {
        texture = groupes.get(0).texture;
        record Face(Groupe g, int i, int cle, float rang) {}
        List<Face> l = new ArrayList<>();
        Arrays.fill(bas, 1e9f);
        Arrays.fill(haut, -1e9f);
        for (Groupe g : groupes) {
            for (int i = 0; i < g.faces; i++) {
                float ax = g.f(i, 2, 0) - g.f(i, 0, 0), ay = g.f(i, 2, 1) - g.f(i, 0, 1), az = g.f(i, 2, 2) - g.f(i, 0, 2);
                float bx = g.f(i, 3, 0) - g.f(i, 1, 0), by = g.f(i, 3, 1) - g.f(i, 1, 1), bz = g.f(i, 3, 2) - g.f(i, 1, 2);
                float nx = ay * bz - az * by, ny = az * bx - ax * bz, nz = ax * by - ay * bx, n = (float) Math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-12f;
                int cote = nz / n < -0.9999f ? 0 : nz / n > 0.9999f ? 2 : 1;
                float x = 0, y = 0, z = 0, zm = 0;
                for (int s = 0; s < 4; s++) {
                    x += g.f(i, s, 0) / 4;
                    y += g.f(i, s, 1) / 4;
                    z += Math.abs(g.f(i, s, 2)) / 4;
                    zm = Math.max(zm, Math.abs(g.f(i, s, 2)));
                }
                int t = Math.max(0, Math.min(TRANCHES - 1, (int) ((x + BORD) / PAS)));
                pleine[t] = true;
                for (int s = 0; s < 4; s++) {
                    for (int a = 0; a < 3; a++) {
                        bas[t * 3 + a] = Math.min(bas[t * 3 + a], g.f(i, s, a));
                        haut[t * 3 + a] = Math.max(haut[t * 3 + a], g.f(i, s, a));
                    }
                }
                boolean plat = Math.abs(ny / n) > 0.7f;
                int etage = interieur && (zm > 1.93f || plat && (y < 1.2f || y > 4.1f)) ? 1 : 0;
                l.add(new Face(g, i, (etage * TRANCHES + t) * 3 + cote, interieur ? plat ? 9 : z : -z));
            }
        }
        l.sort(Comparator.comparingInt(Face::cle).thenComparingDouble(Face::rang));
        bb.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.POSITION_TEX_COLOR_NORMAL);
        int[] n = new int[debuts.length];
        for (Face f : l) {
            ajouter(bb, f.g, f.i, lumiere(f.g));
            n[f.cle + 1]++;
        }
        for (int i = 1; i < n.length; i++) debuts[i] = debuts[i - 1] + n[i];
        vbo = tampon(bb);
    }

    void fermer() {
        vbo.close();
    }

    /** Envoie ce qui peut se voir ; champ : le champ de vision dans le repère du véhicule ; cx, cz : la caméra dans ce repère. Tampon et image déjà liés par RameRendu. */
    void dessiner(FrustumIntersection champ, double cx, double cz) {
        int n = 0;
        for (int t = 0; t < TRANCHES; t++) {
            vue[t] = pleine[t] && champ.testAab(bas[t * 3], bas[t * 3 + 1], bas[t * 3 + 2], haut[t * 3], haut[t * 3 + 1], haut[t * 3 + 2]);
            if (vue[t]) n++;
        }
        if (n == 0) return;
        vbo.bind();
        int c0 = cz > FLANC ? 1 : 0, c1 = cz < -FLANC ? 2 : 3, ici = Math.max(0, Math.min(TRANCHES - 1, (int) ((cx + BORD) / PAS)));
        for (int etage = 0; etage < 2; etage++) {                            // de la tranche la plus proche à la plus lointaine
            for (int k = 0; k < TRANCHES; k++) {
                if (ici + k < TRANCHES && vue[ici + k]) tranche(etage, ici + k, c0, c1);
                if (k > 0 && ici - k >= 0 && vue[ici - k]) tranche(etage, ici - k, c0, c1);
            }
        }
    }

    /** Tout le modèle, sauf les faces tournées de l'autre côté : bogies et essieux, déjà jugés dans le champ. */
    void dessinerCote(double cz) {
        vbo.bind();
        int c0 = cz > FLANC ? 1 : 0, c1 = cz < -FLANC ? 2 : 3;
        for (int t = 0; t < TRANCHES; t++) if (pleine[t]) tranche(0, t, c0, c1);
    }

    private void tranche(int etage, int t, int c0, int c1) {
        int k = (etage * TRANCHES + t) * 3;
        faces(debuts[k + c0], debuts[k + c1]);
    }

    /** Faces a à b (b exclue) du tampon lié. */
    static void faces(int a, int b) {
        if (b <= a) return;
        envoyees += b - a;
        VertexFormat.IndexType type = RenderSystem.getSequentialBuffer(VertexFormat.Mode.QUADS).type();
        GlStateManager._drawElements(GL11.GL_TRIANGLES, (b - a) * 6, type.asGLType, (long) a * 6 * type.bytes);
    }
}
