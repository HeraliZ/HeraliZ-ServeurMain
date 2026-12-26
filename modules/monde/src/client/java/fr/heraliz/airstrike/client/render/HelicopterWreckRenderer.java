package fr.heraliz.airstrike.client.render;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import fr.heraliz.airstrike.client.fx.Reglage;
import fr.heraliz.airstrike.client.gpu.Aeronef;
import fr.heraliz.airstrike.client.gpu.Maille;
import fr.heraliz.airstrike.client.model.GeoModel;
import fr.heraliz.airstrike.client.model.ModModels;
import fr.heraliz.airstrike.entity.HelicopterWreck;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import org.joml.Matrix4f;

/**
 * Épave de l'hélicoptère (modèle {@code helicopter_wreck}), immobile, tournée comme l'hélicoptère à l'impact, éclairée
 * par la lumière du monde et, tant qu'elle brûle, par son propre feu. Un seul tampon de la carte graphique, une commande par image
 * (26/12) ; au-delà de {@link #LOIN} blocs, la version légère. Flammes et fumée : {@code HelicoClient.epave}.
 */
public class HelicopterWreckRenderer extends EntityRenderer<HelicopterWreck> {
    private static final ResourceLocation TEXTURE = ModModels.texture("helicopter_wreck");
    private static final double LOIN = 60;
    private static final Matrix4f BASE = new Matrix4f();

    public HelicopterWreckRenderer(EntityRendererProvider.Context ctx) {
        super(ctx);
        this.shadowRadius = 0f;
    }

    @Override
    public void render(HelicopterWreck w, float yaw, float pt, PoseStack ps, MultiBufferSource buffers, int light) {
        if (!Reglage.modeles()) return;
        if (Aeronef.pret()) {
            double d2 = Minecraft.getInstance().gameRenderer.getMainCamera().getPosition().distanceToSqr(w.getX(), w.getY(), w.getZ());
            Maille m = ModModels.maille(d2 > LOIN * LOIN ? ModModels.EPAVE_LOIN : ModModels.EPAVE);
            Matrix4f vue = ps.last().pose();
            m.placer(Aeronef.poser(BASE, vue, 0, 0, 0, w.getYRot(), 0f, 0f, 0f, 0f, 0f, 1f));
            Aeronef.commencer(vue, TEXTURE, LightTexture.block(light), LightTexture.sky(light), pt);
            if (w.enFeu()) {
                float t = w.tickCount + pt;
                Aeronef.chaleur(1f, 0.44f, 0.14f, 0.85f + 0.25f * Mth.sin(t * 0.9f) * Mth.sin(t * 2.3f) + 0.12f * Mth.sin(t * 4.7f));
            }
            Aeronef.dessiner(m.piece("body"));
            Aeronef.finir();
        } else {
            GeoModel m = ModModels.helicopterWreck();
            if (!m.topLevel.isEmpty()) {
                ps.pushPose();
                ps.mulPose(Axis.YP.rotationDegrees(180f - w.getYRot()));
                ps.scale(-1f, -1f, 1f);
                m.renderList(m.solid, ps, buffers.getBuffer(RenderType.entitySolid(TEXTURE)), light, OverlayTexture.NO_OVERLAY, 1, 1, 1, 1);
                ps.popPose();
            }
        }
        super.render(w, yaw, pt, ps, buffers, light);
    }

    @Override
    public ResourceLocation getTextureLocation(HelicopterWreck w) {
        return TEXTURE;
    }
}
