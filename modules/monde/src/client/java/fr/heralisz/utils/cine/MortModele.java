package fr.heralisz.utils.cine;

import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import fr.heralisz.utils.HeraliszUtils;
import java.util.HashMap;
import java.util.Map;
import net.minecraft.resources.ResourceLocation;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.api.distmarker.OnlyIn;

/**
 * Les morts de la cinématique : les zombies de l'île, sans rien changer (même corps en blocs, calques compris, même mâchoire, mêmes
 * images : zombies/client/ZombiesSurvieClient, textures/entity/zombies). Un seul maillage pour tous, gardé dans la mémoire de la carte
 * graphique : 78 faces et 6 pour la mâchoire, porté pièce par pièce par le programme « cine_mort », qui leur donne la lumière de la scène.
 * Repère : le corps au repos regarde vers +z, sa gauche en +x, y vers le haut, les pieds en 0. Une unité du modèle : 1/16 de bloc x 0,9375.
 */
@OnlyIn(Dist.CLIENT)
final class MortModele {
    static final int OS = 8, HANCHES = 0, TORSE = 1, TETE = 2, MACHOIRE = 3, BRAS_G = 4, BRAS_D = 5, JAMBE_G = 6, JAMBE_D = 7;
    static final float U = 0.9375f / 16f;
    static final Map<String, Integer> NUMEROS = Map.of("hanches", HANCHES, "torse", TORSE, "tete", TETE, "machoire", MACHOIRE, "bras_g", BRAS_G,
            "bras_d", BRAS_D, "jambe_g", JAMBE_G, "jambe_d", JAMBE_D);
    static final int[] PARENT = {-1, HANCHES, TORSE, TETE, TORSE, TORSE, HANCHES, HANCHES};
    /** Articulations (unités du modèle). */
    static final float[][] PIVOT = {{0, 12, 0}, {0, 12, 0}, {0, 24, 0}, {0, 25.6f, 1.2f}, {5, 22, 0}, {-5, 22, 0}, {2, 12, 0}, {-2, 12, 0}};
    /** Pièces : os, coin bas, taille, place dans l'image 64 x 64, gonflement (corps, puis calque du dessus). */
    private static final float[][] PIECES = {{TETE, -4, 24, -4, 8, 8, 8, 0, 0, 0}, {TETE, -4, 24, -4, 8, 8, 8, 32, 0, 0.5f}, {TORSE, -4, 12, -2, 8, 12, 4, 16, 16, 0},
            {TORSE, -4, 12, -2, 8, 12, 4, 16, 32, 0.25f}, {BRAS_D, -8, 12, -2, 4, 12, 4, 40, 16, 0}, {BRAS_D, -8, 12, -2, 4, 12, 4, 40, 32, 0.25f},
            {BRAS_G, 4, 12, -2, 4, 12, 4, 32, 48, 0}, {BRAS_G, 4, 12, -2, 4, 12, 4, 48, 48, 0.25f}, {JAMBE_D, -4, 0, -2, 4, 12, 4, 0, 16, 0},
            {JAMBE_D, -4, 0, -2, 4, 12, 4, 0, 32, 0.25f}, {JAMBE_G, 0, 0, -2, 4, 12, 4, 16, 48, 0}, {JAMBE_G, 0, 0, -2, 4, 12, 4, 0, 48, 0.25f}};
    /** Le cou tranché (mêmes chiffres, image « chair » : chair en haut, os en bas) : sous la tête, puis sur les épaules. */
    private static final float[][] COU = {{TETE, -2.3f, 22.6f, -2.3f, 4.6f, 1.6f, 4.6f, 0, 0, 0}, {TETE, -2f, 21.6f, 0.2f, 1.2f, 1.2f, 1.2f, 20, 0, 0},
            {TETE, -0.8f, 20.8f, -0.8f, 1.6f, 2f, 1.6f, 0, 16, 0}, {TORSE, -2.6f, 23.9f, -1.9f, 5.2f, 0.8f, 3.8f, 0, 0, 0}, {TORSE, -0.8f, 24.5f, -0.8f, 1.6f, 1.1f, 1.6f, 8, 16, 0}};
    private static VertexBuffer corps, machoire, cou;
    private static final Map<String, ResourceLocation> IMAGES = new HashMap<>();

    private MortModele() {}

    static ResourceLocation image(String nom) {
        return IMAGES.computeIfAbsent(nom, n -> new ResourceLocation(HeraliszUtils.MODID, "textures/entity/zombies/" + n + ".png"));
    }

    static VertexBuffer corps() {
        if (corps == null) {
            BufferBuilder b = new BufferBuilder(PIECES.length * 24 * 40);
            b.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.NEW_ENTITY);
            for (float[] p : PIECES) {
                pave(b, (int) p[0], p[1], p[2], p[3], p[4], p[5], p[6], p[7], p[8], p[9], 64f);
            }
            corps = envoyer(b);
        }
        return corps;
    }

    static VertexBuffer machoire() {
        if (machoire == null) {
            BufferBuilder b = new BufferBuilder(24 * 40);
            b.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.NEW_ENTITY);
            pave(b, MACHOIRE, -3, 24, 1.35f, 6, 2, 3, 0, 0, 0, 32f);
            machoire = envoyer(b);
        }
        return machoire;
    }

    static VertexBuffer cou() {
        if (cou == null) {
            BufferBuilder b = new BufferBuilder(COU.length * 24 * 40);
            b.begin(VertexFormat.Mode.QUADS, DefaultVertexFormat.NEW_ENTITY);
            for (float[] p : COU) {
                pave(b, (int) p[0], p[1], p[2], p[3], p[4], p[5], p[6], p[7], p[8], p[9], 32f);
            }
            cou = envoyer(b);
        }
        return cou;
    }

    private static VertexBuffer envoyer(BufferBuilder b) {
        VertexBuffer v = new VertexBuffer(VertexBuffer.Usage.STATIC);
        v.bind();
        v.upload(b.end());
        VertexBuffer.unbind();
        return v;
    }

    /** Fin de la cinématique : les tampons rendus (les images sont celles des zombies de l'île : on n'y touche pas). */
    static void vider() {
        if (corps != null) {
            corps.close();
        }
        if (machoire != null) {
            machoire.close();
        }
        if (cou != null) {
            cou.close();
        }
        corps = machoire = cou = null;
    }

    /** Un pavé découpé comme ceux de Minecraft : coin bas (x, y, z), taille, coin de son image, gonflement (calques), côté de l'image. */
    private static void pave(BufferBuilder b, int os, float x, float y, float z, float dx, float dy, float dz, float u, float v, float g, float cote) {
        float x0 = (x - g) * U, y0 = (y - g) * U, z0 = (z - g) * U, x1 = (x + dx + g) * U, y1 = (y + dy + g) * U, z1 = (z + dz + g) * U;
        // chaque face : quatre coins, vus de l'extérieur, depuis le haut à gauche de son image ; sa zone de l'image ; sa normale
        face(b, os, x0, y1, z1, x1, y1, z1, x1, y0, z1, x0, y0, z1, u + dz, v + dz, dx, dy, cote, 0, 0, 1);
        face(b, os, x1, y1, z0, x0, y1, z0, x0, y0, z0, x1, y0, z0, u + 2 * dz + dx, v + dz, dx, dy, cote, 0, 0, -1);
        face(b, os, x0, y1, z0, x0, y1, z1, x0, y0, z1, x0, y0, z0, u, v + dz, dz, dy, cote, -1, 0, 0);
        face(b, os, x1, y1, z1, x1, y1, z0, x1, y0, z0, x1, y0, z1, u + dz + dx, v + dz, dz, dy, cote, 1, 0, 0);
        face(b, os, x0, y1, z0, x1, y1, z0, x1, y1, z1, x0, y1, z1, u + dz, v, dx, dz, cote, 0, 1, 0);
        face(b, os, x0, y0, z1, x1, y0, z1, x1, y0, z0, x0, y0, z0, u + dz + dx, v, dx, dz, cote, 0, -1, 0);
    }

    private static void face(BufferBuilder b, int os, float ax, float ay, float az, float bx, float by, float bz, float cx, float cy, float cz, float dx, float dy,
                             float dz, float u, float v, float l, float h, float cote, int nx, int ny, int nz) {
        float u0 = u / cote, u1 = (u + l) / cote, v0 = v / cote, v1 = (v + h) / cote;
        sommet(b, os, ax, ay, az, u0, v0, nx, ny, nz);
        sommet(b, os, dx, dy, dz, u0, v1, nx, ny, nz);
        sommet(b, os, cx, cy, cz, u1, v1, nx, ny, nz);
        sommet(b, os, bx, by, bz, u1, v0, nx, ny, nz);
    }

    private static void sommet(BufferBuilder b, int os, float x, float y, float z, float u, float v, int nx, int ny, int nz) {
        b.vertex(x, y, z).color(255, 255, 255, 255).uv(u, v).overlayCoords(os, 0).uv2(0, 0).normal(nx, ny, nz).endVertex();
    }
}
