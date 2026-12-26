package fr.heralisz.utils.cine;

import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import fr.heralisz.utils.HeraliszUtils;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;

/**
 * Un mort sculpté (cine/mort_<nom>.bin, écrit par outils/zombie3d) : squelette de 19 os et maillage gardé dans la mémoire de la
 * carte graphique, plié par le shader « cine_mort ». Repère : le corps au repos regarde vers +z, sa gauche en +x, y vers le haut,
 * les pieds en 0. Format « HZS1 » : nombre d'os, puis nom, parent, pivot ; nombre de sommets (triangles), sommets de 36 octets.
 */
@OnlyIn(Dist.CLIENT)
final class MortModele {
    static final int OS = 19;
    private static final Map<String, MortModele> CACHE = new HashMap<>();
    /** Numéro de chaque os et son parent ; les mêmes pour tous. */
    final Map<String, Integer> numeros = new HashMap<>();
    final int[] parent = new int[OS];
    final float[] px = new float[OS], py = new float[OS], pz = new float[OS];
    final ResourceLocation image, normales;
    VertexBuffer tampon;
    int triangles;

    private MortModele(String nom) {
        image = new ResourceLocation(HeraliszUtils.MODID, "textures/cine/mort_" + nom + ".png");
        normales = new ResourceLocation(HeraliszUtils.MODID, "textures/cine/mort_" + nom + "_n.png");
    }

    static MortModele get(String nom) {
        return CACHE.computeIfAbsent(nom, MortModele::charger);
    }

    /** Fin de la cinématique : maillages et images rendus. */
    static void vider() {
        var tm = Minecraft.getInstance().getTextureManager();
        for (MortModele m : CACHE.values()) {
            if (m.tampon != null) {
                m.tampon.close();
            }
            tm.release(m.image);
            tm.release(m.normales);
        }
        CACHE.clear();
    }

    private static String mot(ByteBuffer b) {
        byte[] o = new byte[b.getShort() & 0xFFFF];
        b.get(o);
        return new String(o, StandardCharsets.UTF_8);
    }

    private static MortModele charger(String nom) {
        MortModele m = new MortModele(nom);
        ResourceLocation rl = new ResourceLocation(HeraliszUtils.MODID, "cine/mort_" + nom + ".bin");
        try (InputStream in = Minecraft.getInstance().getResourceManager().getResource(rl).orElseThrow().open()) {
            ByteBuffer b = ByteBuffer.wrap(in.readAllBytes()).order(ByteOrder.LITTLE_ENDIAN);
            byte[] magie = new byte[4];
            b.get(magie);
            int n = b.getInt();
            if (!"HZS1".equals(new String(magie, StandardCharsets.US_ASCII)) || n != OS) {
                throw new IllegalStateException("pas un mort HZS1 à " + OS + " os");
            }
            for (int i = 0; i < n; i++) {
                m.numeros.put(mot(b), i);
                m.parent[i] = b.get();
                m.px[i] = b.getFloat();
                m.py[i] = b.getFloat();
                m.pz[i] = b.getFloat();
            }
            int nv = b.getInt();
            BufferBuilder bb = new BufferBuilder(nv * 40);
            bb.begin(VertexFormat.Mode.TRIANGLES, DefaultVertexFormat.NEW_ENTITY);
            for (int i = 0; i < nv; i++) {
                float x = b.getFloat(), y = b.getFloat(), z = b.getFloat(), u = b.getFloat(), v = b.getFloat();
                int r = b.get() & 255, g = b.get() & 255, bl = b.get() & 255, a = b.get() & 255;
                float nx = b.get() / 127f, ny = b.get() / 127f, nz = b.get() / 127f;
                b.get();
                int o1 = b.get() & 255, o2 = b.get() & 255, part = b.get() & 255;
                b.get();
                bb.vertex(x, y, z).color(r, g, bl, a).uv(u, v).overlayCoords(o1, o2).uv2(part, 0).normal(nx, ny, nz).endVertex();
            }
            m.triangles = nv / 3;
            m.tampon = new VertexBuffer(VertexBuffer.Usage.STATIC);
            m.tampon.bind();
            m.tampon.upload(bb.end());
            VertexBuffer.unbind();
        } catch (Exception e) {
            HeraliszUtils.LOG.error("Mort de la cinématique illisible : {}", rl, e);
        }
        return m;
    }
}
