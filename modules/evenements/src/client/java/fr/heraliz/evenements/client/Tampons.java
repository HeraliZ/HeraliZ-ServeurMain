package fr.heraliz.evenements.client;

import com.google.common.collect.ImmutableMap;
import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.DefaultVertexFormat;
import com.mojang.blaze3d.vertex.VertexBuffer;
import com.mojang.blaze3d.vertex.VertexFormat;
import com.mojang.blaze3d.vertex.VertexFormatElement;
import fr.heraliz.evenements.HeralizEvenements;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.ShaderInstance;
import net.minecraft.client.renderer.texture.AbstractTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.packs.resources.Resource;
import org.joml.Matrix4f;
import org.lwjgl.opengl.GL11;
import org.lwjgl.opengl.GL30;

import javax.annotation.Nullable;
import java.io.IOException;
import java.io.InputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.util.HashSet;
import java.util.Optional;
import java.util.Set;

/**
 * Les modèles des événements dans la mémoire de la carte graphique (26/12) : chargés la première fois qu'on en a besoin, dessinés
 * ensuite sans rien recalculer. Un seul programme de dessin ({@code vehicule}) pour les véhicules, leurs vitres et les soldats.
 */
final class Tampons {
    private Tampons() {
    }

    @Nullable
    static ShaderInstance shader;
    /** Place, image, normale : 24 octets par point. */
    static final VertexFormat FORMAT = new VertexFormat(ImmutableMap.<String, VertexFormatElement>builder().put("Position", DefaultVertexFormat.ELEMENT_POSITION)
            .put("UV0", DefaultVertexFormat.ELEMENT_UV0).put("Normal", DefaultVertexFormat.ELEMENT_NORMAL).put("Padding", DefaultVertexFormat.ELEMENT_PADDING).build());
    private static final Set<ResourceLocation> PRETES = new HashSet<>();

    static ResourceLocation de(String chemin) {
        return new ResourceLocation(HeralizEvenements.MODID, chemin);
    }

    /** Fichier entier du jar ; null : absent (noté une fois par l'appelant). */
    @Nullable
    static ByteBuffer lire(ResourceLocation f) {
        Optional<Resource> r = Minecraft.getInstance().getResourceManager().getResource(f);
        if (r.isEmpty()) return null;
        try (InputStream in = r.get().open()) {
            return ByteBuffer.wrap(in.readAllBytes()).order(ByteOrder.LITTLE_ENDIAN);
        } catch (IOException e) {
            HeralizEvenements.LOG.error("[evenements] modele illisible : {}", f, e);
            return null;
        }
    }

    static BufferBuilder commencer(BufferBuilder b) {
        b.begin(VertexFormat.Mode.QUADS, FORMAT);
        return b;
    }

    static VertexBuffer finir(BufferBuilder b) {
        VertexBuffer v = new VertexBuffer(VertexBuffer.Usage.STATIC);
        v.bind();
        v.upload(b.end());
        VertexBuffer.unbind();
        return v;
    }

    @Nullable
    private static VertexBuffer carre;

    /** Carré couché de -1 à 1 (ombre au sol). */
    static VertexBuffer carre() {
        if (carre == null) {
            BufferBuilder b = commencer(new BufferBuilder(256));
            b.vertex(-1, 0, -1).uv(0, 0).normal(0, 1, 0).endVertex();
            b.vertex(-1, 0, 1).uv(0, 1).normal(0, 1, 0).endVertex();
            b.vertex(1, 0, 1).uv(1, 1).normal(0, 1, 0).endVertex();
            b.vertex(1, 0, -1).uv(1, 0).normal(0, 1, 0).endVertex();
            carre = finir(b);
        }
        return carre;
    }

    /** Texture choisie, avec ses réductions (faites une fois) : lissée pour un véhicule, à gros points pour un soldat. */
    static void lier(ResourceLocation t, boolean lisse) {
        RenderSystem.setShaderTexture(0, t);
        if (!PRETES.add(t)) return;
        AbstractTexture x = Minecraft.getInstance().getTextureManager().getTexture(t);
        GlStateManager._bindTexture(x.getId());
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL30.GL_TEXTURE_MAX_LEVEL, lisse ? 6 : 3);
        GL30.glGenerateMipmap(GL11.GL_TEXTURE_2D);
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MIN_FILTER, lisse ? GL11.GL_LINEAR_MIPMAP_LINEAR : GL11.GL_NEAREST_MIPMAP_LINEAR);
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MAG_FILTER, lisse ? GL11.GL_LINEAR : GL11.GL_NEAREST);
        if (lisse && org.lwjgl.opengl.GL.getCapabilities().GL_EXT_texture_filter_anisotropic) {
            GlStateManager._texParameter(GL11.GL_TEXTURE_2D, org.lwjgl.opengl.EXTTextureFilterAnisotropic.GL_TEXTURE_MAX_ANISOTROPY_EXT, 4);
        }
    }

    /** Prêt à dessiner (faux : programme absent, rien ne se dessine). */
    static boolean ouvrir() {
        ShaderInstance s = shader;
        if (s == null) return false;
        RenderSystem.setShader(() -> s);
        Minecraft.getInstance().gameRenderer.lightTexture().turnOnLightLayer();
        RenderSystem.enableDepthTest();
        return true;
    }

    static void lumiere(float bloc, float ciel) {
        shader.safeGetUniform("Lumiere").set(bloc, ciel);
    }

    static void matiere(float vitre, float brule, float rouge) {
        shader.safeGetUniform("Matiere").set(vitre, brule, rouge);
    }

    static void dessiner(VertexBuffer v, Matrix4f vue, Matrix4f projection) {
        v.bind();
        v.drawWithShader(vue, projection, shader);
    }

    static void fermer() {
        VertexBuffer.unbind();
        Minecraft.getInstance().gameRenderer.lightTexture().turnOffLightLayer();
    }

    /** Nouvelles ressources : les images sont à préparer de nouveau. */
    static void oublierImages() {
        PRETES.clear();
    }
}
