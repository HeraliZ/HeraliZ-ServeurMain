package fr.heraliz.evenements.client;

import com.google.common.collect.ImmutableMap;
import com.mojang.blaze3d.platform.GlStateManager;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.shaders.Uniform;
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
import org.lwjgl.opengl.GL13;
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
 * ensuite sans rien recalculer. Programmes : {@code vehicule_opaque} pour les véhicules, {@code vehicule}
 * pour leurs vitres, leur ombre et les soldats.
 */
final class Tampons {
    private Tampons() {
    }

    @Nullable
    static ShaderInstance shader;
    /** Le même sans points vides à écarter (véhicules) : la carte graphique ne peint pas ce qui est caché. */
    @Nullable
    static ShaderInstance opaque;
    /** Celui des deux qui dessine en ce moment. */
    private static ShaderInstance courant;
    private static boolean ouvert;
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

    /** Texture choisie, avec ses réductions (faites une fois) : lissée pour un véhicule, à gros points pour un soldat. Programme déjà ouvert. */
    static void lier(ResourceLocation t, boolean lisse) {
        AbstractTexture x = Minecraft.getInstance().getTextureManager().getTexture(t);
        GlStateManager._activeTexture(GL13.GL_TEXTURE0);
        GlStateManager._bindTexture(x.getId());
        if (!PRETES.add(t)) return;
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL30.GL_TEXTURE_MAX_LEVEL, lisse ? 6 : 3);
        GL30.glGenerateMipmap(GL11.GL_TEXTURE_2D);
        // pas de filtre anisotrope : un quart du prix d'un véhicule vu de près, pour une différence qu'on ne voit pas (26/12)
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MIN_FILTER, lisse ? GL11.GL_LINEAR_MIPMAP_LINEAR : GL11.GL_NEAREST_MIPMAP_LINEAR);
        GlStateManager._texParameter(GL11.GL_TEXTURE_2D, GL11.GL_TEXTURE_MAG_FILTER, lisse ? GL11.GL_LINEAR : GL11.GL_NEAREST);
    }

    static boolean ouvrir(Matrix4f projection) {
        return ouvrir(shader, projection);
    }

    /**
     * Branche le programme une fois pour tout ce qui suit, jusqu'à {@link #fermer} (faux : programme absent, rien ne se dessine). VertexBuffer
     * .drawWithShader le rebranchait en entier à chaque morceau (12 textures cherchées par leur nom, tous les réglages, puis tout débranché),
     * environ 150 fois par image près d'un convoi. Mélange et dos des faces : à régler après, le programme peut les changer.
     */
    static boolean ouvrir(@Nullable ShaderInstance s, Matrix4f projection) {
        if (s == null) return false;
        if (ouvert) courant.clear();
        ouvert = true;
        courant = s;
        Minecraft.getInstance().gameRenderer.lightTexture().turnOnLightLayer();
        RenderSystem.enableDepthTest();
        s.setSampler("Sampler0", RenderSystem.getShaderTexture(0));
        s.setSampler("Sampler2", RenderSystem.getShaderTexture(2));
        if (s.PROJECTION_MATRIX != null) s.PROJECTION_MATRIX.set(projection);
        if (s.COLOR_MODULATOR != null) s.COLOR_MODULATOR.set(RenderSystem.getShaderColor());
        if (s.FOG_START != null) s.FOG_START.set(RenderSystem.getShaderFogStart());
        if (s.FOG_END != null) s.FOG_END.set(RenderSystem.getShaderFogEnd());
        if (s.FOG_COLOR != null) s.FOG_COLOR.set(RenderSystem.getShaderFogColor());
        RenderSystem.setupShaderLights(s);
        s.apply();
        return true;
    }

    static void lumiere(float bloc, float ciel) {
        Uniform u = courant.getUniform("Lumiere");
        if (u == null) return;
        u.set(bloc, ciel);
        u.upload();
    }

    static void matiere(float vitre, float brule, float rouge) {
        Uniform u = courant.getUniform("Matiere");
        if (u == null) return;
        u.set(vitre, brule, rouge);
        u.upload();
    }

    static void dessiner(VertexBuffer v, Matrix4f vue) {
        Uniform u = courant.MODEL_VIEW_MATRIX;
        if (u == null) return;
        u.set(vue);
        u.upload();
        v.bind();
        v.draw();
    }

    static void fermer() {
        ouvert = false;
        courant.clear();
        VertexBuffer.unbind();
        Minecraft.getInstance().gameRenderer.lightTexture().turnOffLightLayer();
    }

    /** Nouvelles ressources : les images sont à préparer de nouveau. */
    static void oublierImages() {
        PRETES.clear();
    }
}
