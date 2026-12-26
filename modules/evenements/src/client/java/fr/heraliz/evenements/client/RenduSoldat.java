package fr.heraliz.evenements.client;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.PoseStack;
import com.mojang.math.Axis;
import fr.heraliz.evenements.convoi.SupportVehicule;
import fr.heraliz.evenements.soldats.Soldat;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.LightTexture;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.EntityRenderer;
import net.minecraft.client.renderer.entity.EntityRendererProvider;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemDisplayContext;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;

import javax.annotation.Nullable;

/**
 * Un soldat debout, en marche, accroupi, qui vise ou recharge (26/12). Six morceaux déjà dans la carte graphique, une matrice
 * chacun ; au-delà de 18 blocs, la version légère. Son arme est la vraie arme TaCZ, dessinée par TaCZ.
 */
final class RenduSoldat extends EntityRenderer<Soldat> {
    private static final ModeleSoldat.Pose POSE = new ModeleSoldat.Pose();
    private static final Matrix4f CORPS = new Matrix4f(), MAIN = new Matrix4f(), OMBRE = new Matrix4f();
    /** Interrupteurs des essais (HeraliZ Capture) : soldats et armes dessinés ou non. */
    static boolean visible = true, armes = true;
    /** Échelle des joueurs de Minecraft. */
    static final float ECHELLE = 0.9375f;

    RenduSoldat(EntityRendererProvider.Context c) {
        super(c);
        shadowRadius = 0;                       // son ombre est dessinée ici (celle de Minecraft suit une option éteinte dans notre réglage de base)
    }

    @Override
    public ResourceLocation getTextureLocation(Soldat s) {
        return ModeleSoldat.de(s.tenue()).image;
    }

    /** Sur un objet mobile : la place exacte à cette image, pas celle, un peu en retard, de l'entité. */
    @Override
    public Vec3 getRenderOffset(Soldat s, float partiel) {
        Vec3 p = s.placeImage(partiel);
        if (p == null) return Vec3.ZERO;
        return new Vec3(p.x - Mth.lerp(partiel, s.xOld, s.getX()), p.y - Mth.lerp(partiel, s.yOld, s.getY()), p.z - Mth.lerp(partiel, s.zOld, s.getZ()));
    }

    /** Attitude de ce soldat à cette image. */
    static void attitude(Soldat s, float partiel, ModeleSoldat.Pose p, boolean tourelle) {
        p.vider();
        float corps = Mth.rotLerp(partiel, s.yBodyRotO, s.yBodyRot), tete = Mth.rotLerp(partiel, s.yHeadRotO, s.yHeadRot) - corps, haut = Mth.lerp(partiel, s.xRotO, s.getXRot());
        tete = Mth.clamp(Mth.wrapDegrees(tete), -70, 70);
        float bas = Mth.lerp(partiel, s.basO, s.bas), vise = Mth.lerp(partiel, s.viseO, s.vise), rech = Mth.lerp(partiel, s.rechargeO, s.recharge);
        float pas = Math.min(1f, s.walkAnimation.speed(partiel)), cycle = s.walkAnimation.position(partiel) * 0.6662f, souffle = Mth.sin((s.tickCount + partiel) * 0.07f) * 1.4f;
        p.mettre(ModeleSoldat.TETE, haut, tete, 0);
        if (tourelle) {
            // debout dans la trappe, les deux mains sur la mitrailleuse
            p.mettre(ModeleSoldat.BRAS_D, -72 + haut * 0.5f, -14, 0);
            p.mettre(ModeleSoldat.BRAS_G, -72 + haut * 0.5f, 14, 0);
            return;
        }
        // arme basse, en travers du corps
        p.mettre(ModeleSoldat.BRAS_D, -38 + souffle, -24, 0);
        p.mettre(ModeleSoldat.BRAS_G, -56 + souffle, 42, 0);
        // en joue : l'arme suit le regard
        p.vers(ModeleSoldat.BRAS_D, -88 + haut, tete - 8, 0, vise);
        p.vers(ModeleSoldat.BRAS_G, -90 + haut, tete + 42, 0, vise);
        // recharge : l'arme se relève, la main gauche va au gilet et revient
        if (rech > 0) {
            float m = Mth.sin((s.tickCount + partiel) * 0.28f);
            p.vers(ModeleSoldat.BRAS_D, -62, -30, 0, rech);
            p.vers(ModeleSoldat.BRAS_G, -44 + 24 * m, 30, 0, rech);
        }
        float jambe = Mth.cos(cycle) * 62 * pas;
        p.mettre(ModeleSoldat.JAMBE_D, jambe, 0, vise * 3);
        p.mettre(ModeleSoldat.JAMBE_G, -jambe, 0, -vise * 3);
        if (vise > 0 && pas < 0.1f) {
            p.vers(ModeleSoldat.JAMBE_D, 16, 0, 4, vise * (1 - bas));
            p.vers(ModeleSoldat.JAMBE_G, -14, 0, -4, vise * (1 - bas));
        }
        if (bas > 0) {                                                                 // un genou à terre
            p.descente = 5 * bas;
            p.vers(ModeleSoldat.JAMBE_D, 38, 0, 3, bas);
            p.vers(ModeleSoldat.JAMBE_G, -70, 0, -2, bas);
        }
    }

    @Override
    public void render(Soldat s, float lacet, float partiel, PoseStack ps, MultiBufferSource tampons, int lumiere) {
        if (s.isInvisible() || !visible) return;
        double d = entityRenderDispatcher.distanceToSqr(s);
        boolean tourelle = s.support() instanceof SupportVehicule;
        attitude(s, partiel, POSE, tourelle);
        boolean ombre = d < 24 * 24 && !tourelle && (s.onGround() || s.support() != null);
        if (ombre) OMBRE.set(ps.last().pose()).translate(0, 0.02f, 0).scale(0.5f, 1, 0.5f);
        ps.pushPose();
        ps.mulPose(Axis.YP.rotationDegrees(180 - Mth.rotLerp(partiel, s.yBodyRotO, s.yBodyRot)));
        ps.scale(-ECHELLE, -ECHELLE, ECHELLE);
        ps.translate(0, -1.501f, 0);
        CORPS.set(ps.last().pose());
        dessiner(s.tenue(), CORPS, POSE, d > 18 * 18, lumiere, s.hurtTime > 0 || s.deathTime > 0 ? 1f : 0f, ombre ? OMBRE : null);
        ItemStack arme = s.getMainHandItem();
        if (armes && !tourelle && !arme.isEmpty() && d < 48 * 48) {
            ModeleSoldat.placer(CORPS, POSE, ModeleSoldat.BRAS_D, MAIN);
            ps.pushPose();
            ps.last().pose().set(MAIN);
            ps.last().normal().set(new org.joml.Matrix3f(MAIN).normal());
            ps.mulPose(Axis.XP.rotationDegrees(-90));
            ps.mulPose(Axis.YP.rotationDegrees(180));
            ps.translate(1 / 16f, 0.125f, -0.625f);
            Minecraft.getInstance().getEntityRenderDispatcher().getItemInHandRenderer().renderItem(s, arme, ItemDisplayContext.THIRD_PERSON_RIGHT_HAND, false, ps, tampons, lumiere);
            ps.popPose();
        }
        ps.popPose();
        super.render(s, lacet, partiel, ps, tampons, lumiere);
    }

    /** Morceaux d'un soldat (et son ombre au sol, {@code ombre} : place du carré), avec l'éclairage du lieu ; commun aux vivants, aux morts et à ceux assis dans les véhicules. */
    static void dessiner(int tenue, Matrix4f corps, ModeleSoldat.Pose p, boolean loin, int lumiere, float rouge, @Nullable Matrix4f ombre) {
        if (!Tampons.ouvrir(RenderSystem.getProjectionMatrix())) return;
        if (ombre != null) {
            RenderSystem.enableBlend();
            RenderSystem.defaultBlendFunc();
            RenderSystem.depthMask(false);
            RenderSystem.disableCull();
            Tampons.lier(ConvoiRendu.OMBRE, true);
            Tampons.matiere(2, 0, 0);
            Tampons.dessiner(Tampons.carre(), ombre);
        }
        RenderSystem.disableBlend();
        RenderSystem.depthMask(true);
        RenderSystem.enableCull();
        Tampons.lumiere(LightTexture.block(lumiere), LightTexture.sky(lumiere));
        Tampons.matiere(0, 0, rouge);
        ModeleSoldat.de(tenue).dessiner(corps, p, loin);
        Tampons.fermer();
    }

    @Override
    protected boolean shouldShowName(Soldat s) {
        return false;
    }
}
