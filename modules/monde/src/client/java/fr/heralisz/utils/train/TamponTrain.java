package fr.heralisz.utils.train;

import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferUploader;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexFormat;
import java.nio.ByteBuffer;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL15;
import org.lwjgl.system.MemoryUtil;

/**
 * Faces d'un modèle du train, remplies hors du fil d'affichage puis envoyées à la carte graphique en une fois (26/12 : préparées sur l'image où le train
 * apparaissait, elles figeaient le jeu). Même format que les fichiers HZT1 : 28 octets par sommet, position, uv, couleur, normale
 * (DefaultVertexFormat.POSITION_TEX_COLOR_NORMAL). La mémoire de préparation est rendue dès l'envoi.
 */
final class TamponTrain {
    private static final int SOMMET = 28;
    private ByteBuffer octets;
    private int faces, tableau, sommets;

    TamponTrain(int maximum) {
        octets = MemoryUtil.memAlloc(Math.max(1, maximum) * 4 * SOMMET);
    }

    int faces() {
        return faces;
    }

    /** Une face du fichier ; lumiere : opacité de ses sommets (RameMaille.lumiere) ; sens : sa direction, ou null pour garder celles du fichier. */
    void ajouter(RameMaille.Groupe g, int face, int lumiere, float[] sens) {
        int o = faces++ * 4 * SOMMET;
        octets.put(o, g.octets(), g.debut() + face * 4 * SOMMET, 4 * SOMMET);
        for (int s = 0; s < 4; s++, o += SOMMET) {
            octets.put(o + 23, (byte) lumiere);
            if (sens != null) for (int k = 0; k < 3; k++) octets.put(o + 24 + k, (byte) Math.round(sens[k] * 127f));
        }
    }

    /** Fil d'affichage : à la carte graphique (moins d'un demi-mégaoctet le plus souvent) ; sans effet la seconde fois. */
    void envoyer() {
        if (octets == null) return;
        BufferUploader.invalidate();
        if (faces > 0) {
            tableau = GlStateManager._glGenVertexArrays();
            sommets = GlStateManager._glGenBuffers();
            GlStateManager._glBindVertexArray(tableau);
            GlStateManager._glBindBuffer(GL15.GL_ARRAY_BUFFER, sommets);
            octets.position(0).limit(faces * 4 * SOMMET);
            GlStateManager._glBufferData(GL15.GL_ARRAY_BUFFER, octets, GL15.GL_STATIC_DRAW);
            DefaultVertexFormat.POSITION_TEX_COLOR_NORMAL.setupBufferState();
            RenderSystem.getSequentialBuffer(VertexFormat.Mode.QUADS).bind(faces * 6);
            GlStateManager._glBindVertexArray(0);
        }
        MemoryUtil.memFree(octets);
        octets = null;
    }

    boolean envoye() {
        return octets == null;
    }

    void lier() {
        envoyer();
        BufferUploader.invalidate();
        GlStateManager._glBindVertexArray(tableau);
    }

    /** Fil d'affichage si le tampon a été envoyé, n'importe lequel sinon. */
    void fermer() {
        if (octets != null) MemoryUtil.memFree(octets);
        octets = null;
        if (tableau != 0) GlStateManager._glDeleteVertexArrays(tableau);
        if (sommets != 0) GlStateManager._glDeleteBuffers(sommets);
        tableau = sommets = 0;
    }

    /** Faces a à b (b exclue) du tampon lié. */
    static void faces(int a, int b) {
        if (b <= a) return;
        VertexFormat.IndexType type = RenderSystem.getSequentialBuffer(VertexFormat.Mode.QUADS).type();
        GlStateManager._drawElements(GL11.GL_TRIANGLES, (b - a) * 6, type.asGLType, (long) a * 6 * type.bytes);
    }
}
