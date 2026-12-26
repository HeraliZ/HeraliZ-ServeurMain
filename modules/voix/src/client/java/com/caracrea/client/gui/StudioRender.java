package com.caracrea.client.gui;

import com.caracrea.model.StudioLight;
import com.mojang.blaze3d.platform.Lighting;
import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.blaze3d.vertex.VertexConsumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderDispatcher;
import org.joml.Matrix4f;
import org.joml.Quaternionf;
import org.joml.Vector3f;
import org.lwjgl.opengl.GL11;

/**
 * Dessine le personnage du créateur : le vrai rendu d'un joueur (mêmes modèles, mêmes textures), avec la lumière du décor
 * ({@link StudioLight}) à la place de celle, blanche et plate, des inventaires de Minecraft.
 */
final class StudioRender {
    /** Les deux lampes de Minecraft et la normale de tous les sommets : son propre éclairage ne change alors plus rien. */
    private static final Vector3f NEUTRE = new Vector3f(0, 1, 0);

    private StudioRender() {
    }

    /**
     * {@code x}, {@code pieds} : où sont ses pieds sur l'écran ; {@code echelle} : points par bloc ; {@code souffle} : étirement
     * de la respiration (1 : aucun) ; {@code pitch} : la vue, en degrés au-dessus.
     */
    static void dessiner(GuiGraphics g, PreviewPlayer personnage, float x, float pieds, float echelle, float souffle, float pitch, float partiel) {
        g.flush();
        PoseStack pose = g.pose();
        pose.pushPose();
        pose.translate(x, pieds, 50);
        pose.mulPoseMatrix(new Matrix4f().scaling(echelle, echelle * souffle, -echelle));
        // dans ce repère, un angle positif montrerait le dessous des semelles
        Quaternionf vue = new Quaternionf().rotateX((float) Math.toRadians(-pitch));
        pose.mulPose(new Quaternionf().rotateZ((float) Math.PI).mul(vue));
        EntityRenderDispatcher rendu = Minecraft.getInstance().getEntityRenderDispatcher();
        rendu.overrideCameraOrientation(vue.conjugate());
        rendu.setRenderShadow(false);
        RenderSystem.setShaderLights(NEUTRE, NEUTRE);
        // une couleur de sommet ne dépasse pas 1 : le reste de la lumière passe par la teinte générale
        RenderSystem.setShaderColor(StudioLight.MAX, StudioLight.MAX, StudioLight.MAX, 1);
        MultiBufferSource.BufferSource tampons = g.bufferSource();
        MultiBufferSource eclaire = type -> new Sommets(tampons.getBuffer(type), pieds, echelle);
        RenderSystem.runAsFancy(() -> rendu.render(personnage, 0, 0, 0, 0, partiel, pose, eclaire, LightTexture.FULL_BRIGHT));
        g.flush();
        RenderSystem.setShaderColor(1, 1, 1, 1);
        rendu.setRenderShadow(true);
        pose.popPose();
        Lighting.setupFor3DItems();
        // les panneaux et les voiles, dessinés ensuite, passent devant lui (il est en volume, eux sont à plat)
        RenderSystem.clear(GL11.GL_DEPTH_BUFFER_BIT, Minecraft.ON_OSX);
    }

    /** Colore chaque sommet selon l'orientation de sa face et sa hauteur. */
    private static final class Sommets implements VertexConsumer {
        private final VertexConsumer vers;
        private final float pieds;
        private final float echelle;
        private final float[] lumiere = new float[3];
        private float x;
        private float y;
        private float z;
        private float r = 1;
        private float v = 1;
        private float b = 1;
        private float a = 1;
        private float tu;
        private float tv;
        private int teinte;
        private int clarte;
        private float nx;
        private float ny;
        private float nz;

        Sommets(VertexConsumer vers, float pieds, float echelle) {
            this.vers = vers;
            this.pieds = pieds;
            this.echelle = echelle;
        }

        @Override
        public void vertex(float x, float y, float z, float r, float v, float b, float a, float tu, float tv, int teinte, int clarte, float nx, float ny, float nz) {
            StudioLight.eclairer(nx, ny, nz, (pieds - y) / echelle, lumiere);
            vers.vertex(x, y, z, r * lumiere[0] / StudioLight.MAX, v * lumiere[1] / StudioLight.MAX, b * lumiere[2] / StudioLight.MAX, a, tu, tv, teinte, clarte,
                    0, 1, 0);
        }

        @Override
        public VertexConsumer vertex(double x, double y, double z) {
            this.x = (float) x;
            this.y = (float) y;
            this.z = (float) z;
            return this;
        }

        @Override
        public VertexConsumer color(int r, int v, int b, int a) {
            this.r = r / 255F;
            this.v = v / 255F;
            this.b = b / 255F;
            this.a = a / 255F;
            return this;
        }

        @Override
        public VertexConsumer uv(float tu, float tv) {
            this.tu = tu;
            this.tv = tv;
            return this;
        }

        @Override
        public VertexConsumer overlayCoords(int u, int v) {
            teinte = u & 0xFFFF | v << 16;
            return this;
        }

        @Override
        public VertexConsumer uv2(int u, int v) {
            clarte = u & 0xFFFF | v << 16;
            return this;
        }

        @Override
        public VertexConsumer normal(float x, float y, float z) {
            nx = x;
            ny = y;
            nz = z;
            return this;
        }

        @Override
        public void endVertex() {
            vertex(x, y, z, r, v, b, a, tu, tv, teinte, clarte, nx, ny, nz);
        }

        @Override
        public void defaultColor(int r, int v, int b, int a) {
            vers.defaultColor(r, v, b, a);
        }

        @Override
        public void unsetDefaultColor() {
            vers.unsetDefaultColor();
        }
    }
}
