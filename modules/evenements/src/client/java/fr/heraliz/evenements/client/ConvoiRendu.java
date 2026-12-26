package fr.heraliz.evenements.client;

import com.mojang.blaze3d.systems.RenderSystem;
import com.mojang.blaze3d.vertex.PoseStack;
import fr.heraliz.evenements.convoi.EtatConvoi;
import fr.heraliz.evenements.convoi.EtatsConvoi;
import fr.heraliz.evenements.convoi.Trajets;
import fr.heraliz.evenements.convoi.Vehicule;
import fr.heraliz.evenements.soldats.Heure;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.culling.Frustum;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.LightLayer;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import org.joml.Matrix4f;

/**
 * Les véhicules du convoi (26/12), dessinés d'après le trajet et l'heure, d'aussi loin que la carte se voit : aucune entité à
 * recevoir. Carrosserie qui plonge au freinage, roues qui tournent et braquent, tourelle qui suit son tireur, soldats assis,
 * vitres dessinées après le reste. Sans convoi : un test par image.
 */
final class ConvoiRendu {
    private ConvoiRendu() {
    }

    private static final Matrix4f M = new Matrix4f(), G = new Matrix4f(), S = new Matrix4f(), TOURELLE = new Matrix4f();
    private static final net.minecraft.resources.ResourceLocation OMBRE = Tampons.de("textures/vehicules/ombre.png");
    private static final Trajets.Place P = new Trajets.Place();
    private static final double[] T = new double[3];
    private static final ModeleSoldat.Pose ASSIS = new ModeleSoldat.Pose(), VOLANT = new ModeleSoldat.Pose();

    static {
        ASSIS.mettre(ModeleSoldat.TETE, 4, -8, 0);
        ASSIS.mettre(ModeleSoldat.BRAS_D, -38, -8, 4);
        ASSIS.mettre(ModeleSoldat.BRAS_G, -34, 12, -4);
        ASSIS.mettre(ModeleSoldat.JAMBE_D, -84, 10, 3);
        ASSIS.mettre(ModeleSoldat.JAMBE_G, -84, -10, -3);
        VOLANT.mettre(ModeleSoldat.TETE, 3, 5, 0);
        VOLANT.mettre(ModeleSoldat.BRAS_D, -66, -12, 0);
        VOLANT.mettre(ModeleSoldat.BRAS_G, -66, 12, 0);
        VOLANT.mettre(ModeleSoldat.JAMBE_D, -84, 8, 3);
        VOLANT.mettre(ModeleSoldat.JAMBE_G, -80, -8, -3);
    }

    /** Places assises (repère du véhicule : avant, haut des pieds « debout », droite ; tournés de tant de degrés) : le conducteur d'abord. */
    private static final float[][][] SIEGES = {
            {{-0.13f, 0.24f, -0.53f, 0}, {-0.13f, 0.24f, 0.53f, 0}, {-0.83f, 0.24f, -0.56f, 0}},
            {{2.86f, 0.78f, -0.48f, 0}, {2.86f, 0.78f, 0.48f, 0}, {-3.2f, 1.15f, -0.86f, -90}, {-2.4f, 1.15f, 0.86f, 90}, {-1.6f, 1.15f, -0.86f, -90}, {-3.2f, 1.15f, 0.86f, 90},
                    {-2.4f, 1.15f, -0.86f, -90}, {-1.6f, 1.15f, 0.86f, 90}},
            {}};

    /** Distances (blocs) : cabine et soldats assis dessinés en deçà ; version légère et vitres pleines au-delà. */
    private static final double CABINE = 26, LOIN = 48;

    static void vider() {
        ModeleVehicule.vider();
        ModeleSoldat.vider();
        Tampons.oublierImages();
    }

    static void dessiner(PoseStack ps, Matrix4f projection, Vec3 cam, Frustum champ, float partiel, boolean vitres) {
        ClientLevel l = Minecraft.getInstance().level;
        if (l == null || !Tampons.ouvrir()) return;
        double t = Heure.image(l, partiel), portee = Minecraft.getInstance().options.getEffectiveRenderDistance() * 16.0 + 24;
        if (vitres) {
            RenderSystem.enableBlend();
            RenderSystem.defaultBlendFunc();
            RenderSystem.depthMask(false);
        } else {
            RenderSystem.disableBlend();
            RenderSystem.depthMask(true);
        }
        RenderSystem.disableCull();
        float jour = l.getSkyDarken(partiel);
        for (EtatConvoi e : EtatsConvoi.tous(true)) {
            double v = e.allure.vitesse(t), elan = v - e.allure.vitesse(t - 1);
            for (int i = 0; i < e.membres.length; i++) vehicule(e, i, t, v, elan, ps, projection, cam, champ, l, portee, jour, partiel, vitres);
        }
        RenderSystem.enableCull();
        RenderSystem.depthMask(true);
        RenderSystem.disableBlend();
        Tampons.fermer();
    }

    private static void vehicule(EtatConvoi e, int i, double t, double v, double elan, PoseStack ps, Matrix4f projection, Vec3 cam, Frustum champ, ClientLevel l, double portee, float jour,
                                 float partiel, boolean vitres) {
        EtatConvoi.Membre m = e.membres[i];
        Vehicule q = m.type;
        e.placer(i, t, P, T);
        double dx = P.x - cam.x, dy = P.y - cam.y, dz = P.z - cam.z, d2 = dx * dx + dy * dy + dz * dz;
        boolean loin = d2 > LOIN * LOIN;
        if (d2 > portee * portee || vitres && loin) return;
        if (!champ.isVisible(new AABB(P.x - 5.5, P.y - 1, P.z - 5.5, P.x + 5.5, P.y + 5, P.z + 5.5))) return;
        ModeleVehicule modele = ModeleVehicule.de(q.nom);
        BlockPos bp = BlockPos.containing(P.x, P.y + 2.2, P.z);
        float bloc = l.getBrightness(LightLayer.BLOCK, bp), ciel = l.getBrightness(LightLayer.SKY, bp);
        boolean detruit = m.etat == EtatConvoi.DETRUIT;
        // carrosserie : elle plonge au freinage, se cabre au départ, tremble à peine en roulant ; couchée sur ses jantes, détruite
        double s = P.s, tremble = v > 0.02 ? Math.sin(s * 2.3 + i) * 0.0035 + Math.sin(s * 5.1) * 0.002 : 0;
        M.set(ps.last().pose()).translate((float) dx, (float) dy, (float) dz).rotateY((float) -P.cap).rotateZ((float) P.pente);
        G.set(M);
        if (detruit) G.translate(0, -0.16f, 0).rotateX(0.045f).rotateZ(-0.03f);
        else G.translate(0, (float) (tremble * 2), 0).rotateZ((float) (elan * 3.2 + tremble)).rotateX((float) (tremble * 0.8 - P.braquage * v * 0.12));
        S.set(G);
        if (vitres) {                                         // ombre au sol, avant les vitres
            Tampons.lier(OMBRE, true);
            Tampons.lumiere(15, 15);
            Tampons.matiere(2, 0, 0);
            Tampons.dessiner(Tampons.carre(), TOURELLE.set(M).translate((q.avant - q.arriere) / 2, 0.035f, 0).scale((q.avant + q.arriere) / 2 + 0.35f, 1, q == Vehicule.QUATRE ? 1.55f : 1.7f), projection);
        }
        Tampons.lier(modele.image, true);
        Tampons.lumiere(bloc, ciel);
        Tampons.matiere(vitres ? 1 : 0, detruit ? 1 : 0, 0);
        boolean nuit = !detruit && !e.alerte && (jour < 0.55f || ciel < 6);
        for (ModeleVehicule.Groupe g : modele.groupes) {
            boolean verre = g.nature == ModeleVehicule.VERRE;
            if (g.nature == ModeleVehicule.ROUE || g.loin != loin && !verre || verre != vitres && !(verre && loin) || g.nature == ModeleVehicule.DEDANS && d2 > CABINE * CABINE) continue;
            Matrix4f mg = G;
            boolean lampe = nuit && g.nature == ModeleVehicule.PHARE || g.nature == ModeleVehicule.FEU && !detruit && (nuit || elan < -1e-4);
            if (g.nature == ModeleVehicule.TOURELLE) {
                float cap = 0;
                if (m.tireur != 0 && l.getEntity(m.tireur) instanceof LivingEntity x) cap = Mth.wrapDegrees(Mth.rotLerp(partiel, x.yHeadRotO, x.yHeadRot) - P.lacet());
                else if (detruit) cap = 37;
                mg = TOURELLE.set(G).translate(g.px, g.py, g.pz).rotateY(-cap * Mth.DEG_TO_RAD).translate(-g.px, -g.py, -g.pz);
            }
            if (lampe) Tampons.lumiere(15, 15);
            if (verre && loin) Tampons.matiere(3, detruit ? 1 : 0, 0);        // de loin : vitre pleine et sombre, avec le reste
            Tampons.dessiner(g.tampon, mg, projection);
            if (verre && loin) Tampons.matiere(0, detruit ? 1 : 0, 0);
            if (lampe) Tampons.lumiere(bloc, ciel);
        }
        if (vitres) return;
        for (ModeleVehicule.Groupe g : modele.groupes) {
            if (g.nature != ModeleVehicule.ROUE || g.loin != loin) continue;
            float angle = (float) (s / q.rayonRoue);
            for (int r = 0; r < q.roues.length; r++) {
                for (int c = -1; c <= 1; c += 2) {
                    G.set(M).translate(q.roues[r][0], q.rayonRoue - (detruit ? 0.13f : 0), q.roues[r][1] * c);
                    if (r == 0 || q == Vehicule.BLINDE && r == 1) G.rotateY((float) -P.braquage * (r == 0 ? 1 : 0.6f));
                    if (c > 0) G.rotateY((float) Math.PI).rotateZ(angle);
                    else G.rotateZ(-angle);
                    Tampons.dessiner(g.tampon, G, projection);
                }
            }
        }
        if (detruit || m.aBord <= 0 || d2 > CABINE * CABINE) return;
        // les soldats assis, vus par les vitres
        float[][] l2 = SIEGES[q.ordinal()];
        Tampons.matiere(0, 0, 0);
        for (int k = 0; k < Math.min(m.aBord, l2.length); k++) {
            float[] a = l2[k];
            G.set(S).translate(a[0], a[1], a[2]).rotateY((a[3] - 90) * Mth.DEG_TO_RAD).rotateZ((float) Math.PI).scale(RenduSoldat.ECHELLE * 0.93f).translate(0, -1.501f, 0);
            ModeleSoldat.de((e.id + i + k) % 3 == 0 && k == 1 ? 2 : (i + k) & 1).dessiner(G, projection, k == 0 ? VOLANT : ASSIS, d2 > 14 * 14);
        }
    }
}
