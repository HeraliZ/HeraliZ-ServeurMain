package fr.heraliz.armory.client;

import fr.heraliz.armory.HeralizArmory;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.Entity;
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
    /** Au-dela de 20 blocs, les meches ne s'animent plus : on ne le verrait pas. */
    public static final double ANIM_RANGE_SQR = 20 * 20;

    /** Champ de vision (degres) pour lequel la distance de {@link ArmorModels#LOD_DISTANCE_SQR} est reglee. */
    private static final double CHAMP_REGLE = 70.0;
    private static double champ = CHAMP_REGLE;
    private static double tenueSqr = ArmorModels.LOD_DISTANCE_SQR;

    private Lod() {
    }

    /** Distance, au carre, au-dela de laquelle une tenue se dessine en version lointaine. */
    public static double tenueSqr() {
        return tenueSqr;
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

    public static double distSqr(Entity entity) {
        if (entity == null) {
            return 0;
        }
        return Minecraft.getInstance().gameRenderer.getMainCamera().getPosition().distanceToSqr(entity.getX(), entity.getY(), entity.getZ());
    }
}
