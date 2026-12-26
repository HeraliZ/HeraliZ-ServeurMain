package fr.heraliz.armory.client;

import fr.heraliz.armory.HeralizArmory;
import fr.heraliz.noyau.client.EnvoisGroupes;
import it.unimi.dsi.fastutil.ints.IntOpenHashSet;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ViewportEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Distance entre la camera et une entite (niveau de detail des ghillies, animations coupees de loin). Cote client
 * seulement. Reprise de HeralisZ Armor (0.9.0). 24/12 : distance des tenues lointaines selon le champ de vision.
 */
@Mod.EventBusSubscriber(modid = HeralizArmory.MOD_ID, value = Dist.CLIENT)
public final class Lod {
    /** Au-dela de 20 blocs, les meches des ghillies ne balancent plus : on ne le verrait pas. */
    static final double ANIM_RANGE_SQR = 20 * 20;

    /** Champ de vision (degres) pour lequel la distance de {@link ArmorModels#LOD_DISTANCE_SQR} est reglee. */
    private static final double CHAMP_REGLE = 70.0;
    private static double champ = CHAMP_REGLE;
    private static double tenueSqr = ArmorModels.LOD_DISTANCE_SQR;

    private Lod() {
    }

    /** Faux : 24 blocs pour tout le monde, meme dans une foule (HeraliZ Capture mesure la difference). */
    public static boolean selonFoule = true;
    /** Tenues affichees a partir desquelles la version lointaine vient plus tot, sauf pour les plus proches, et jamais a moins de tant de blocs. */
    private static final int FOULE = 20, PROCHES = 10;
    private static final double AU_MOINS = 10.0;
    private static int passage = -1, affichees, avant;
    private static LivingEntity dernier;
    private static boolean dernierLoin;
    /** Entites vues de loin a l'image d'avant : elles n'en reviennent qu'un peu plus pres, sans aller-retour. */
    private static IntOpenHashSet loins = new IntOpenHashSet(), neufs = new IntOpenHashSet();

    /**
     * Cette tenue se dessine-t-elle en version lointaine ? Au-dela de 24 blocs, plus loin dans une lunette. Dans une foule de plus de {@link #FOULE} tenues a
     * l'ecran (24/12), plus tot : 16 blocs a trente, 12 a quarante, 10 a partir de quarante-huit. Les dix plus proches restent toujours entieres (les entites
     * arrivent de la plus proche a la plus lointaine, {@code EntitesTriees}) ; un duel ou un petit groupe ne change pas. Demande pour chaque piece, calcule une
     * fois par entite et par image.
     */
    static boolean loin(LivingEntity e, double distSqr) {
        if (!EnvoisGroupes.ouvert()) return distSqr > tenueSqr;
        if (passage != EnvoisGroupes.passage()) {
            passage = EnvoisGroupes.passage();
            avant = affichees;
            affichees = 0;
            dernier = null;
            IntOpenHashSet s = loins;
            loins = neufs;
            neufs = s;
            neufs.clear();
        }
        if (e == dernier) return dernierLoin;
        dernier = e;
        affichees++;
        double seuil = tenueSqr;
        if (selonFoule && avant > FOULE && affichees > PROCHES) {
            double k = Math.max(AU_MOINS * AU_MOINS / ArmorModels.LOD_DISTANCE_SQR, (double) FOULE * FOULE / ((double) avant * avant));
            seuil *= k;
        }
        dernierLoin = distSqr > (loins.contains(e.getId()) ? seuil * 0.85 : seuil);
        if (dernierLoin) neufs.add(e.getId());
        return dernierLoin;
    }

    /**
     * Dans une lunette x4, un joueur a 60 blocs se voit comme a 15 : il garde sa version de pres. TaCZ resserre le champ
     * de vision par ce meme evenement ; on le lit en dernier, et on ne recalcule que s'il a change. Jamais moins de 24 blocs.
     */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void onFov(ViewportEvent.ComputeFov event) {
        double f = event.getFOV();
        if (!event.usedConfiguredFov() || f == champ) return; // false : la main et l'arme, pas le monde
        champ = f;
        double k = Math.max(1.0, Math.tan(Math.toRadians(CHAMP_REGLE / 2)) / Math.tan(Math.toRadians(Math.max(1.0, f) / 2)));
        tenueSqr = ArmorModels.LOD_DISTANCE_SQR * k * k;
    }

    /** Distance ressentie (au carre) : dans une lunette, une ghillie lointaine garde ses meches comme si elle etait pres. */
    static double distVue(Entity entity) {
        return distSqr(entity) * (ArmorModels.LOD_DISTANCE_SQR / tenueSqr);
    }

    public static double distSqr(Entity entity) {
        if (entity == null) {
            return 0;
        }
        return Minecraft.getInstance().gameRenderer.getMainCamera().getPosition().distanceToSqr(entity.getX(), entity.getY(), entity.getZ());
    }
}
