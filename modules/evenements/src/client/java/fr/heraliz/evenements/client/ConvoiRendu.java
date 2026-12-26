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

import javax.annotation.Nullable;

/**
 * Les véhicules du convoi (26/12), dessinés d'après le trajet et l'heure, d'aussi loin que la carte se voit : aucune entité à
 * recevoir. Carrosserie qui plonge au freinage, roues qui tournent et braquent, tourelle qui suit son tireur, soldats assis,
 * vitres dessinées après le reste. Sans convoi : un test par image.
 */
final class ConvoiRendu {
    private ConvoiRendu() {
    }

    private static final Matrix4f M = new Matrix4f(), G = new Matrix4f(), S = new Matrix4f(), TOURELLE = new Matrix4f();
    static final net.minecraft.resources.ResourceLocation OMBRE = Tampons.de("textures/vehicules/ombre.png");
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

    /**
     * Distances (blocs, à travers une lunette : divisées par son grossissement). En deçà de CABINE : habitacle, soldats assis et vitres
     * transparentes ; au-delà, vitres pleines et sombres. Au-delà de LOIN : version légère.
     */
    private static final double CABINE = 20, LOIN = 36;
    /** Projection au champ de vision normal (70°) : 1 / tan(35°). */
    private static final float CHAMP_NORMAL = 1.428f;
    /**
     * Interrupteurs des essais (HeraliZ Capture). {@code avantTerrain} : les véhicules sont dessinés avant le terrain, comme le train, pour que le sol
     * et les arbres qu'ils cachent ne soient pas peints pour rien ; {@code transparentes} : vitres transparentes et habitacle de près.
     */
    static boolean visible = true, avantTerrain = true, transparentes = true;

    static void vider() {
        ModeleVehicule.vider();
        ModeleSoldat.vider();
        Tampons.oublierImages();
    }

    static void dessiner(PoseStack ps, Matrix4f projection, Vec3 cam, Frustum champ, float partiel, boolean vitres, @Nullable Runnable brume) {
        ClientLevel l = Minecraft.getInstance().level;
        if (l == null || !visible || vitres && !verres) return;
        double t = Heure.image(l, partiel), portee = Minecraft.getInstance().options.getEffectiveRenderDistance() * 16.0 + 24;
        double grossit = Math.max(1, projection.m11() / CHAMP_NORMAL);
        if (!vitres && !enVue(t, cam, champ, portee, grossit * grossit)) return;
        if (brume != null) brume.run();
        if (!Tampons.ouvrir(vitres ? Tampons.shader : Tampons.opaque, projection)) return;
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
        assis = false;
        for (EtatConvoi e : EtatsConvoi.tous(true)) {
            double v = e.allure.vitesse(t), elan = v - e.allure.vitesse(t - 1);
            int n = e.membres.length;
            e.placer(0, t, P, T);
            double tete = cam.distanceToSqr(P.x, P.y, P.z);
            e.placer(n - 1, t, P, T);
            boolean devant = tete <= cam.distanceToSqr(P.x, P.y, P.z);        // le plus proche d'abord : ce qu'il cache n'est pas peint
            for (int k = 0; k < n; k++) vehicule(e, devant ? k : n - 1 - k, t, v, elan, ps, cam, champ, l, portee, jour, partiel, vitres, grossit * grossit);
        }
        if (assis && Tampons.ouvrir(projection)) {
            RenderSystem.disableBlend();
            RenderSystem.enableCull();
            for (EtatConvoi e : EtatsConvoi.tous(true)) {
                double v = e.allure.vitesse(t), elan = v - e.allure.vitesse(t - 1);
                for (int i = 0; i < e.membres.length; i++) equipage(e, i, t, v, elan, ps, cam, champ, l, grossit * grossit);
            }
        }
        RenderSystem.enableCull();
        RenderSystem.depthMask(true);
        RenderSystem.disableBlend();
        Tampons.fermer();
    }

    /** Des vitres ou une ombre à dessiner à cette image (réglé par la passe opaque). */
    private static boolean verres;

    /** Un véhicule au moins est dans le champ ; sinon rien n'est branché. */
    private static boolean enVue(double t, Vec3 cam, Frustum champ, double portee, double grossit2) {
        verres = false;
        boolean oui = false;
        for (EtatConvoi e : EtatsConvoi.tous(true)) {
            for (int i = 0; i < e.membres.length; i++) {
                e.placer(i, t, P, T);
                double d2 = cam.distanceToSqr(P.x, P.y, P.z);
                if (d2 > portee * portee || !champ.isVisible(boite())) continue;
                oui = true;
                verres |= d2 <= LOIN * LOIN * grossit2;
            }
        }
        return oui;
    }

    /** Volume du véhicule placé dans P. */
    private static AABB boite() {
        return new AABB(P.x - 5.5, P.y - 1, P.z - 5.5, P.x + 5.5, P.y + 5, P.z + 5.5);
    }

    /** Carrosserie (place dans P) : elle plonge au freinage, se cabre au départ, tremble à peine en roulant ; couchée sur ses jantes, détruite. */
    private static void balancer(Matrix4f o, int i, double v, double elan, boolean detruit) {
        double tremble = v > 0.02 ? Math.sin(P.s * 2.3 + i) * 0.0035 + Math.sin(P.s * 5.1) * 0.002 : 0;
        if (detruit) o.translate(0, -0.16f, 0).rotateX(0.045f).rotateZ(-0.03f);
        else o.translate(0, (float) (tremble * 2), 0).rotateZ((float) (elan * 3.2 + tremble)).rotateX((float) (tremble * 0.8 - P.braquage * v * 0.12));
    }

    private static void vehicule(EtatConvoi e, int i, double t, double v, double elan, PoseStack ps, Vec3 cam, Frustum champ, ClientLevel l, double portee, float jour,
                                 float partiel, boolean vitres, double grossit2) {
        EtatConvoi.Membre m = e.membres[i];
        Vehicule q = m.type;
        e.placer(i, t, P, T);
        double dx = P.x - cam.x, dy = P.y - cam.y, dz = P.z - cam.z, d2 = dx * dx + dy * dy + dz * dz;
        boolean loin = d2 > LOIN * LOIN * grossit2, pleines = !transparentes || d2 > CABINE * CABINE * grossit2;
        if (d2 > portee * portee || vitres && loin) return;
        if (!champ.isVisible(boite())) return;
        ModeleVehicule modele = ModeleVehicule.de(q.nom);
        BlockPos bp = BlockPos.containing(P.x, P.y + 2.2, P.z);
        float bloc = l.getBrightness(LightLayer.BLOCK, bp), ciel = l.getBrightness(LightLayer.SKY, bp);
        boolean detruit = m.etat == EtatConvoi.DETRUIT;
        double s = P.s;
        M.set(ps.last().pose()).translate((float) dx, (float) dy, (float) dz).rotateY((float) -P.cap).rotateZ((float) P.pente);
        balancer(G.set(M), i, v, elan, detruit);
        if (!vitres && !pleines && !detruit && m.aBord > 0) assis = true;
        if (vitres) {                                         // ombre au sol, avant les vitres
            Tampons.lier(OMBRE, true);
            Tampons.lumiere(15, 15);
            Tampons.matiere(2, 0, 0);
            RenderSystem.disableCull();
            Tampons.dessiner(Tampons.carre(), TOURELLE.set(M).translate((q.avant - q.arriere) / 2, 0.035f, 0).scale((q.avant + q.arriere) / 2 + 0.35f, 1, q == Vehicule.QUATRE ? 1.55f : 1.7f));
        }
        if (vitres && (pleines || detruit)) return;
        Tampons.lier(modele.image, true);
        Tampons.lumiere(bloc, ciel);
        Tampons.matiere(vitres ? 1 : 0, detruit ? 1 : 0, 0);
        boolean nuit = !detruit && !e.alerte && (jour < 0.55f || ciel < 6);
        for (ModeleVehicule.Groupe g : modele.groupes) {
            boolean verre = g.nature == ModeleVehicule.VERRE;
            if (g.nature == ModeleVehicule.ROUE || g.loin != loin && !verre || verre != vitres && !(verre && pleines) || g.nature == ModeleVehicule.DEDANS && pleines) continue;
            Matrix4f mg = G;
            boolean lampe = nuit && g.nature == ModeleVehicule.PHARE || g.nature == ModeleVehicule.FEU && !detruit && (nuit || elan < -1e-4);
            if (g.nature == ModeleVehicule.TOURELLE) {
                float cap = 0;
                if (m.tireur != 0 && l.getEntity(m.tireur) instanceof LivingEntity x) cap = Mth.wrapDegrees(Mth.rotLerp(partiel, x.yHeadRotO, x.yHeadRot) - P.lacet());
                else if (detruit) cap = 37;
                mg = TOURELLE.set(G).translate(g.px, g.py, g.pz).rotateY(-cap * Mth.DEG_TO_RAD).translate(-g.px, -g.py, -g.pz);
            }
            if (lampe) Tampons.lumiere(15, 15);
            if (verre && pleines) Tampons.matiere(3, detruit ? 1 : 0, 0);     // de loin : vitre pleine et sombre, avec le reste
            if (g.deuxCotes) RenderSystem.disableCull();
            else RenderSystem.enableCull();
            Tampons.dessiner(g.tampon, mg);
            if (verre && pleines) Tampons.matiere(0, detruit ? 1 : 0, 0);
            if (lampe) Tampons.lumiere(bloc, ciel);
        }
        if (vitres) return;
        RenderSystem.disableCull();
        for (ModeleVehicule.Groupe g : modele.groupes) {
            if (g.nature != ModeleVehicule.ROUE || g.loin != loin) continue;
            float angle = (float) (s / q.rayonRoue);
            for (int r = 0; r < q.roues.length; r++) {
                for (int c = -1; c <= 1; c += 2) {
                    G.set(M).translate(q.roues[r][0], q.rayonRoue - (detruit ? 0.13f : 0), q.roues[r][1] * c);
                    if (r == 0 || q == Vehicule.BLINDE && r == 1) G.rotateY((float) -P.braquage * (r == 0 ? 1 : 0.6f));
                    if (c > 0) G.rotateY((float) Math.PI).rotateZ(angle);
                    else G.rotateZ(-angle);
                    Tampons.dessiner(g.tampon, G);
                }
            }
        }
    }

    /** Un véhicule au moins montre son équipage à cette image. */
    private static boolean assis;

    /** Les soldats assis, vus par les vitres (après tous les véhicules : un autre programme de dessin). */
    private static void equipage(EtatConvoi e, int i, double t, double v, double elan, PoseStack ps, Vec3 cam, Frustum champ, ClientLevel l,
                                 double grossit2) {
        EtatConvoi.Membre m = e.membres[i];
        if (m.etat == EtatConvoi.DETRUIT || m.aBord <= 0) return;
        Vehicule q = m.type;
        e.placer(i, t, P, T);
        double dx = P.x - cam.x, dy = P.y - cam.y, dz = P.z - cam.z, d2 = dx * dx + dy * dy + dz * dz;
        if (d2 > CABINE * CABINE * grossit2 || !champ.isVisible(boite())) return;
        BlockPos bp = BlockPos.containing(P.x, P.y + 2.2, P.z);
        Tampons.lumiere(l.getBrightness(LightLayer.BLOCK, bp), l.getBrightness(LightLayer.SKY, bp));
        S.set(ps.last().pose()).translate((float) dx, (float) dy, (float) dz).rotateY((float) -P.cap).rotateZ((float) P.pente);
        balancer(S, i, v, elan, false);
        float[][] l2 = SIEGES[q.ordinal()];
        Tampons.matiere(0, 0, 0);
        for (int k = 0; k < Math.min(m.aBord, l2.length); k++) {
            float[] a = l2[k];
            G.set(S).translate(a[0], a[1], a[2]).rotateY((a[3] - 90) * Mth.DEG_TO_RAD).rotateZ((float) Math.PI).scale(RenduSoldat.ECHELLE * 0.93f).translate(0, -1.501f, 0);
            ModeleSoldat.de((e.id + i + k) % 3 == 0 && k == 1 ? 2 : (i + k) & 1).dessiner(G, k == 0 ? VOLANT : ASSIS, d2 > 14 * 14);
        }
    }
}
