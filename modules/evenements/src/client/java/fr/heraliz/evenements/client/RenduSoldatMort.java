package fr.heraliz.evenements.client;

import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import fr.heraliz.evenements.soldats.SoldatMort;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.Vec3;

/** Le corps d'un soldat, couché sur le dos, bras écartés (26/12) ; chacun un peu différent (d'après son numéro). */
final class RenduSoldatMort extends EntityRenderer<SoldatMort> {
    private static final ModeleSoldat.Pose POSE = new ModeleSoldat.Pose();

    RenduSoldatMort(EntityRendererProvider.Context c) {
        super(c);
        shadowRadius = 0;
    }

    @Override
    public ResourceLocation getTextureLocation(SoldatMort s) {
        return ModeleSoldat.de(s.tenue()).image;
    }

    @Override
    public Vec3 getRenderOffset(SoldatMort s, float partiel) {
        Vec3 p = s.placeImage(partiel);
        return p == null ? Vec3.ZERO : new Vec3(p.x - Mth.lerp(partiel, s.xOld, s.getX()), p.y - Mth.lerp(partiel, s.yOld, s.getY()), p.z - Mth.lerp(partiel, s.zOld, s.getZ()));
    }

    @Override
    public void render(SoldatMort s, float lacet, float partiel, PoseStack ps, MultiBufferSource tampons, int lumiere) {
        int g = s.getId() * 7919;
        float a = (g & 15) - 7, b = (g >> 4 & 15) - 7, c = (g >> 8 & 15) - 7;
        POSE.vider();
        POSE.mettre(ModeleSoldat.TETE, 6, c * 5, b);
        POSE.mettre(ModeleSoldat.BRAS_D, 8 + a, 0, 34 + b * 3);
        POSE.mettre(ModeleSoldat.BRAS_G, 4 + b, 0, -26 + a * 3);
        POSE.mettre(ModeleSoldat.JAMBE_D, -2 + a, 8, 7 + b);
        POSE.mettre(ModeleSoldat.JAMBE_G, 2 + c, -8, -8 + a);
        ps.pushPose();
        ps.translate(0, 0.13, 0);
        ps.mulPose(Axis.YP.rotationDegrees(180 - s.getYRot()));
        ps.mulPose(Axis.XP.rotationDegrees(90));
        ps.translate(0, -0.9, 0);
        ps.scale(-RenduSoldat.ECHELLE, -RenduSoldat.ECHELLE, RenduSoldat.ECHELLE);
        ps.translate(0, -1.501f, 0);
        RenduSoldat.dessiner(s.tenue(), ps.last().pose(), POSE, entityRenderDispatcher.distanceToSqr(s) > 20 * 20, lumiere, 0, null);
        ps.popPose();
        super.render(s, lacet, partiel, ps, tampons, lumiere);
    }

    @Override
    protected boolean shouldShowName(SoldatMort s) {
        return false;
    }
}
