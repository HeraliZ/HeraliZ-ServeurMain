package fr.heralisz.utils.ambiance;

import com.mojang.blaze3d.shaders.FogShape;
import fr.heralisz.utils.BorderFog;
import fr.heralisz.utils.HeraliszUtils;
import net.minecraft.client.Camera;
import net.minecraft.client.renderer.FogRenderer;
import net.minecraft.util.Mth;
import net.minecraft.world.effect.MobEffects;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.material.FogType;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ViewportEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Brouillard d'ambiance : voile de distance le jour (les lointains se perdent, plus vite par temps couvert), brume
 * épaisse certains matins, rideau de pluie, nuit qui avale l'horizon ; couleur assortie au ciel (même teinte, voir
 * {@link Ambiance#teinte}). Atténué sous la roche et dans les bâtiments (grottes, faille, intérieurs).
 * <p>
 * Passe en dernier : si un autre réglage a déjà pris la main (tempête du désert, arènes des boss), on n'y touche pas.
 * La brume de bordure de la map ({@link BorderFog}) s'ajoute par-dessus dans tous les cas.
 * <p>
 * 24/12 : de jour, la couleur de départ de la brume est celle du bas du ciel en dégradé dans la direction regardée
 * ({@link PaletteCiel}) ; les zones (radiation, gaz, froid), la fumée et le désert la teintent ensuite comme avant.
 */
@Mod.EventBusSubscriber(modid = HeraliszUtils.MODID, value = Dist.CLIENT)
public final class Brouillard {
    /** Le dernier brouillard de terrain a été réglé par un autre (désert, boss) : sa couleur n'est pas retouchée. */
    private static boolean externe;
    private static final float[] C = new float[3];
    /** Couleur de brume voulue par le ciel en dégradé, avant les zones et la fumée ; voulueOk : réglée pour cette image. */
    private static final float[] VOULUE = new float[3];
    private static boolean voulueOk;
    private static final float[] MATIN = new float[3], DORE = new float[3];
    /** 0 : la brume a la couleur du ciel .. 1 : une zone ou une fumée lui a donné la sienne (lu par {@link Ciel}). */
    static float ecart;
    /** Dernière brume du terrain : début, fin et distance de vue, en blocs (épaisseur de la brume du ciel). */
    static float debut = 60f, fin = 96f, vue = 96f;

    private Brouillard() {}

    @SubscribeEvent(priority = EventPriority.LOWEST, receiveCanceled = true)
    public static void fog(ViewportEvent.RenderFog e) {
        boolean terrain = e.getMode() == FogRenderer.FogMode.FOG_TERRAIN;
        if (fr.heralisz.utils.cine.Cinematique.actif()) {                // la cinématique règle sa propre brume
            fr.heralisz.utils.cine.Cinematique.brume(e);
            return;
        }
        if (brumeSpawn(e)) {
            return;
        }
        if (terrain) {
            externe = e.isCanceled();
        }
        if (!e.isCanceled() && Ambiance.actif && libre(e.getCamera(), e.getType())) {
            float far = e.getFarPlaneDistance();
            float cache = Math.max(Ambiance.brume, Ambiance.pluie * 0.7f);
            if (terrain) {
                // 24/12 : le voile commence plus loin (0,62 et 0,36 avant) : immeubles et joueurs au loin restent nets, même temps voilé
                float debut = far * Mth.lerp(Ambiance.nuages, 0.72f, 0.52f);
                float fin = far;
                debut = Mth.lerp(Ambiance.nuit, debut, far * 0.10f);
                fin = Mth.lerp(Ambiance.nuit, fin, far * 0.88f);
                debut = Mth.lerp(Ambiance.pluie, debut, 12f);
                fin = Mth.lerp(Ambiance.pluie, fin, Math.min(fin, 140f));
                debut = Mth.lerp(Ambiance.brume, debut, 0f);
                fin = Mth.lerp(Ambiance.brume, fin, Math.min(fin, 72f));
                // sous la roche / à l'intérieur : on revient au réglage d'origine
                e.setNearPlaneDistance(Mth.lerp(Ambiance.abri, debut, e.getNearPlaneDistance()));
                e.setFarPlaneDistance(Mth.lerp(Ambiance.abri, fin, e.getFarPlaneDistance()));
                e.setFogShape(FogShape.SPHERE);
                e.setCanceled(true);
            } else if (cache > 0.01f) {
                // ciel : la brume et la pluie le noient aussi (sinon il resterait net au-dessus d'un sol embrumé)
                e.setFarPlaneDistance(Mth.lerp(cache * (1f - Ambiance.abri), far, 22f));
                e.setCanceled(true);
            }
        }
        if (terrain) {
            BorderFog.appliquer(e);
            debut = e.getNearPlaneDistance();
            fin = e.getFarPlaneDistance();
            vue = Math.max(32f, e.getRenderer().getRenderDistance());
        }
    }

    /** Avant tous les autres : la couleur de départ devient celle du bas du ciel en dégradé (la nuit : inchangée). */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void couleurDuCiel(ViewportEvent.ComputeFogColor e) {
        voulueOk = false;
        ecart = 0f;
        if (!Ambiance.actif || !Ciel.degradeActif() || fr.heralisz.utils.cine.Cinematique.actif()
                || !libre(e.getCamera(), e.getCamera().getFluidInCamera())) {
            return;
        }
        VOULUE[0] = e.getRed();
        VOULUE[1] = e.getGreen();
        VOULUE[2] = e.getBlue();
        if (!externe) {
            Ambiance.teinte(VOULUE);                                     // la couleur d'avant (reste celle de la nuit)
        }
        if (!Ciel.palette(e.getCamera(), (float) e.getPartialTick())) {
            return;
        }
        org.joml.Vector3f regard = e.getCamera().getLookVector();
        PaletteCiel.basVers(regard.x(), regard.z(), C);
        for (int k = 0; k < 3; k++) {
            VOULUE[k] = Mth.lerp(Ambiance.nuit, C[k], VOULUE[k]);
            C[k] = VOULUE[k];
        }
        if (!externe) {
            Ambiance.sansTeinte(C);                                      // la teinte d'ambiance repasse en dernier (couleur)
        }
        e.setRed(C[0]);
        e.setGreen(C[1]);
        e.setBlue(C[2]);
        voulueOk = true;
    }

    /** À la fin : de combien les autres (zones, fumée, désert) ont changé la couleur. */
    private static void mesurerEcart(ViewportEvent.ComputeFogColor e) {
        if (!voulueOk) return;
        float d = Math.max(Math.abs(e.getRed() - VOULUE[0]), Math.max(Math.abs(e.getGreen() - VOULUE[1]), Math.abs(e.getBlue() - VOULUE[2])));
        ecart = Mth.clamp((d - 0.06f) / 0.20f, 0f, 1f) * (1f - Ambiance.brume) * (1f - 0.75f * Ambiance.froid);
    }

    /** Pays froids, soleil bas : la brume blanche prend un peu du rose et de l'or du ciel dans la direction regardée. */
    private static void dorerFroid(ViewportEvent.ComputeFogColor e) {
        if (!voulueOk || Ambiance.froid < 0.01f) return;
        float k = PaletteCiel.FROID_DORE * Ambiance.froid * (1f - Lumiere.lisse(0.20f, 0.55f, Math.max(0f, Ambiance.soleil)))
                * (1f - Ambiance.nuit) * (1f - Ambiance.nuages);
        e.setRed(Mth.lerp(k, e.getRed(), VOULUE[0]));
        e.setGreen(Mth.lerp(k, e.getGreen(), VOULUE[1]));
        e.setBlue(Mth.lerp(k, e.getBlue(), VOULUE[2]));
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void couleur(ViewportEvent.ComputeFogColor e) {
        if (fr.heralisz.utils.cine.Cinematique.actif()) {
            fr.heralisz.utils.cine.Cinematique.couleurBrume(e);
            return;
        }
        if (sousEau(e)) {
            return;
        }
        if (externe || !Ambiance.actif || !libre(e.getCamera(), e.getCamera().getFluidInCamera())) {
            dorerFroid(e);
            mesurerEcart(e);
            return;
        }
        C[0] = e.getRed();
        C[1] = e.getGreen();
        C[2] = e.getBlue();
        Ambiance.teinte(C);
        // brume du matin : blanc grisâtre (sombre avant l'aube)
        if (Ambiance.brume > 0.01f) {
            float j = Mth.lerp(Ambiance.nuit, 0.78f, 0.16f);
            float k = Ambiance.brume * 0.75f;
            MATIN[0] = 0.92f * j;
            MATIN[1] = 0.94f * j;
            MATIN[2] = 0.97f * j;
            if (voulueOk) {                                              // 24/12 : dorée face au soleil levant, blanc cassé dans son dos
                org.joml.Vector3f regard = e.getCamera().getLookVector();
                PaletteCiel.matinVers(regard.x(), regard.z(), 1f, DORE);
                for (int i = 0; i < 3; i++) {
                    MATIN[i] = Mth.lerp(Ambiance.nuit, DORE[i], MATIN[i]);
                }
            }
            C[0] = Mth.lerp(k, C[0], MATIN[0]);
            C[1] = Mth.lerp(k, C[1], MATIN[1]);
            C[2] = Mth.lerp(k, C[2], MATIN[2]);
        }
        e.setRed(C[0]);
        e.setGreen(C[1]);
        e.setBlue(C[2]);
        mesurerEcart(e);
    }

    /** Couleur de l'eau vue de dedans : près de la surface, et au fond ou dans le noir. */
    private static final float[] EAU_CLAIRE = {0.17f, 0.37f, 0.42f}, EAU_SOMBRE = {0.05f, 0.13f, 0.18f};
    /** Clarté de l'eau autour des yeux, 0 à 1, adoucie d'une image à l'autre ; -1 : hors de l'eau. */
    private static float clarte = -1f;

    /**
     * Sous l'eau (24/12) : vert bleu profond, qui s'assombrit avec la profondeur et la nuit et s'éclaire près des lampes. Minecraft ramène la
     * couleur du biome à sa teinte la plus vive, d'où un bleu criard (photo du laboratoire sous-marin).
     */
    private static boolean sousEau(ViewportEvent.ComputeFogColor e) {
        var l = net.minecraft.client.Minecraft.getInstance().level;
        if (e.getCamera().getFluidInCamera() != FogType.WATER || l == null || aveugle(e.getCamera())) {
            clarte = -1f;
            return false;
        }
        net.minecraft.core.BlockPos p = e.getCamera().getBlockPosition();
        float ciel = l.getBrightness(net.minecraft.world.level.LightLayer.SKY, p) / 15f * l.getSkyDarken((float) e.getPartialTick());
        float lampes = l.getBrightness(net.minecraft.world.level.LightLayer.BLOCK, p) / 15f * 0.7f;
        float voulue = Math.max(ciel, lampes);
        clarte = clarte < 0f ? voulue : clarte + (voulue - clarte) * 0.06f;
        e.setRed(Mth.lerp(clarte, EAU_SOMBRE[0], EAU_CLAIRE[0]));
        e.setGreen(Mth.lerp(clarte, EAU_SOMBRE[1], EAU_CLAIRE[1]));
        e.setBlue(Mth.lerp(clarte, EAU_SOMBRE[2], EAU_CLAIRE[2]));
        return true;
    }

    /** Monde du spawn : aucun brouillard (18/10, demande du propriétaire), ni celui de Minecraft au bout de la vue, ni
     *  celui de la bordure du monde, ni le brouillard dynamique de Décors ; avant, brume épaisse (2 à 40 blocs) dès que le
     *  ciel était visible. Dans l'eau, la lave ou la neige poudreuse : comme ailleurs. */
    private static boolean brumeSpawn(ViewportEvent.RenderFog e) {
        var l = net.minecraft.client.Minecraft.getInstance().level;
        if (l == null || !l.dimension().location().equals(fr.heralisz.utils.cine.CineDecor.SPAWN)
                || e.getType() != FogType.NONE) {
            return false;
        }
        e.setNearPlaneDistance(SANS_BRUME);
        e.setFarPlaneDistance(SANS_BRUME + 1f);
        e.setCanceled(true);
        return true;
    }

    /** Début du brouillard bien au-delà de toute distance de vue : rien n'est embrumé. */
    private static final float SANS_BRUME = 100_000f;

    /** Pas dans l'eau, la lave ou la neige poudreuse, pas aveuglé : le brouillard d'ambiance s'applique. */
    private static boolean libre(Camera cam, FogType type) {
        return type == FogType.NONE && !aveugle(cam);
    }

    private static boolean aveugle(Camera cam) {
        return cam.getEntity() instanceof LivingEntity le && (le.hasEffect(MobEffects.BLINDNESS) || le.hasEffect(MobEffects.DARKNESS));
    }
}
