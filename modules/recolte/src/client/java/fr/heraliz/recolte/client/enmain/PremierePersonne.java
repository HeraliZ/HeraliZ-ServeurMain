package fr.heraliz.recolte.client.enmain;

import com.mojang.blaze3d.vertex.PoseStack;
import fr.heraliz.recolte.client.modeles.Maillage;
import fr.heraliz.recolte.client.modeles.ModeleCuit;
import fr.heraliz.recolte.client.modeles.ModelesRecolte;
import fr.heraliz.recolte.objets.OutilRecolte;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.AbstractClientPlayer;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.player.PlayerRenderer;
import net.minecraft.client.renderer.texture.OverlayTexture;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraftforge.client.event.RenderHandEvent;
import org.joml.Matrix3f;
import org.joml.Matrix4f;

/**
 * Outil de récolte en main, à la première personne : les DEUX mains du personnage, avec son skin ({@code PlayerRenderer.
 * renderRightHand / renderLeftHand} : manches de l'Armurerie et personnage du créateur compris), tiennent le manche du modèle.
 * Où tout se trouve à chaque image : {@link Attitude} (gestes : {@link GestesOutils} ; bras : {@link Bras}) ; ce que fait le
 * joueur : {@link CoupClient}. Joueur gaucher : tout en miroir. Rien n'est dessiné pour l'autre main de Minecraft.
 * <p>Pendant le dessin des bras, la pose de bras de l'outil ({@link VueDesAutres}) ne laisse aucune rotation sur les bras
 * ({@link #dessinEnCours}) : seul reste le balancement au repos de Minecraft, annulé ici autour de l'épaule.</p>
 */
public final class PremierePersonne {
    /** Vrai pendant que les bras sont dessinés ici (lu par la pose de bras, {@link VueDesAutres}). */
    static boolean dessinEnCours;

    /** Balancement du bras au repos laissé par Minecraft en dessinant la main (radians, AnimationUtils.bobModelPart). */
    private static final float BALANCEMENT = 0.1F;
    /** Pas de la marche gardés quand le balancement de la vue est coupé dans les options. */
    private static final float SANS_BALANCEMENT = 0.35F;

    static final Attitude ATTITUDE = new Attitude();
    static final Allure ALLURE = new Allure();
    private static final Matrix3f R = new Matrix3f(), N = new Matrix3f();
    private static final Matrix4f M = new Matrix4f(), A = new Matrix4f();

    private PremierePersonne() {
    }

    /** Outil tenu en main principale : c'est lui qui est dessiné, et rien de Minecraft. */
    static void mains(RenderHandEvent e) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer joueur = mc.player;
        if (joueur == null || !(joueur.getMainHandItem().getItem() instanceof OutilRecolte outil)) {
            return;
        }
        // les deux mains sont sur le manche : rien de Minecraft pour l'une ni pour l'autre
        e.setCanceled(true);
        if (e.getHand() != InteractionHand.MAIN_HAND) {
            return;
        }
        float partiel = e.getPartialTick();
        GestesOutils.Jeu jeu = GestesOutils.jeu(outil.id());
        Geste geste = CoupClient.geste();
        float age = CoupClient.ageGeste(partiel);
        dessiner(e, mc, joueur, outil, jeu, geste, age, libre(geste, age), partiel);
    }

    /**
     * Outil tout juste rangé : tant que Minecraft baisse l'ancien objet (3 ticks), l'outil et les mains descendent ensemble. Les
     * armes et couteaux (dessinés par TaCZ avant d'arriver ici) sortent tout de suite, comme avant.
     */
    static void rangement(RenderHandEvent e) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer joueur = mc.player;
        if (joueur == null || e.getHand() != InteractionHand.MAIN_HAND || !(e.getItemStack().getItem() instanceof OutilRecolte outil)
                || joueur.getMainHandItem().getItem() instanceof OutilRecolte) {
            return;
        }
        e.setCanceled(true);
        GestesOutils.Jeu jeu = GestesOutils.jeu(outil.id());
        dessiner(e, mc, joueur, outil, jeu, jeu.rangement, Mth.clamp(e.getEquipProgress(), 0.0F, 1.0F) * jeu.rangement.duree, 0.0F, e.getPartialTick());
    }

    /** Part de vie laissée à l'outil : entière au repos, presque nulle au milieu d'un geste, sans saut à ses bouts. */
    static float libre(Geste g, float age) {
        if (g == null) {
            return 1.0F;
        }
        float k = Math.min(1.0F, Math.min(age / 0.15F, (g.duree - age) / 0.25F));
        return 1.0F - 0.85F * Mth.clamp(k, 0.0F, 1.0F);
    }

    private static void dessiner(RenderHandEvent e, Minecraft mc, LocalPlayer joueur, OutilRecolte outil, GestesOutils.Jeu jeu, Geste geste, float age, float libre,
                                 float partiel) {
        boolean gaucher = joueur.getMainArm() == HumanoidArm.LEFT;
        Attitude a = ATTITUDE;
        a.temps = CoupClient.temps(partiel);
        a.pas = (joueur.walkDist + (joueur.walkDist - joueur.walkDistO) * partiel) * Mth.PI;
        a.marche = Mth.clamp(Mth.lerp(partiel, joueur.oBob, joueur.bob) * 10.0F, 0.0F, 1.0F) * (mc.options.bobView().get() ? 1.0F : SANS_BALANCEMENT);
        a.retardLacet = (joueur.getViewYRot(partiel) - Mth.lerp(partiel, joueur.yBobO, joueur.yBob)) * (gaucher ? -1.0F : 1.0F);
        a.retardTangage = joueur.getViewXRot(partiel) - Mth.lerp(partiel, joueur.xBobO, joueur.xBob);
        ALLURE.lire(a, partiel);
        a.calculer(jeu, geste, age, libre, gaucher);

        PoseStack pose = e.getPoseStack();
        MultiBufferSource tampons = e.getMultiBufferSource();
        int lumiere = e.getPackedLight();
        ModeleCuit modele = ModelesRecolte.outil(outil.id());
        // texture lue en arrière-plan la première fois (prete) : pas d'à-coup, l'outil n'est pas encore entré dans l'image
        if (modele != null && modele.prete()) {
            M.set(pose.last().pose()).mul(a.outil(A));
            N.set(pose.last().normal()).mul(a.r);
            Maillage.dessiner(modele.tout, M, N, tampons.getBuffer(modele.decoupe()), 1.0F, lumiere, OverlayTexture.NO_OVERLAY);
        }
        if (joueur.isInvisible()) {
            return;
        }
        // la main principale tient le manche sous la tête de l'outil (elle glisse), l'autre au bout du manche
        HumanoidArm principale = gaucher ? HumanoidArm.LEFT : HumanoidArm.RIGHT;
        bras(mc, joueur, pose, tampons, lumiere, principale, a.prise1, a.coude1, a.r, true);
        bras(mc, joueur, pose, tampons, lumiere, principale.getOpposite(), a.prise2, a.coude2, a.r, false);
    }

    /** Un bras du joueur à sa place ({@link Bras}) ; ce que Minecraft lui ajoute en le dessinant (pivot, balancement) est défait. */
    private static void bras(Minecraft mc, AbstractClientPlayer joueur, PoseStack pose, MultiBufferSource tampons, int lumiere, HumanoidArm cote, float[] prise, float[] coude,
                             Matrix3f outil, boolean haut) {
        boolean droit = cote == HumanoidArm.RIGHT;
        float f = droit ? 1.0F : -1.0F;
        if (!Bras.poser(prise, coude, outil.m10, outil.m11, outil.m12, haut, droit, "slim".equals(joueur.getModelName()), A, R)) {
            return;
        }
        A.rotateZ(-BALANCEMENT * f).translate(5.0F * f / 16.0F, -2.0F / 16.0F, 0.0F);
        pose.pushPose();
        pose.last().pose().mul(A);
        // normales : la rotation seule, elles restent unitaires malgré la taille du bras
        pose.last().normal().mul(R.rotateZ(-BALANCEMENT * f));
        dessinEnCours = true;
        try {
            // Forge lance l'évènement du bras (RenderArmEvent) dans renderRightHand / renderLeftHand : manches de
            // l'Armurerie et skin du créateur de personnage comme pour les mains de Minecraft
            if (mc.getEntityRenderDispatcher().<AbstractClientPlayer>getRenderer(joueur) instanceof PlayerRenderer rendu) {
                if (droit) {
                    rendu.renderRightHand(pose, tampons, lumiere, joueur);
                } else {
                    rendu.renderLeftHand(pose, tampons, lumiere, joueur);
                }
            }
        } finally {
            dessinEnCours = false;
            pose.popPose();
        }
    }
}
