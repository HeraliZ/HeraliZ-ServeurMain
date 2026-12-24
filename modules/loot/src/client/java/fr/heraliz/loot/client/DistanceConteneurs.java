package fr.heraliz.loot.client;

import java.util.Iterator;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.client.model.data.ModelData;
import net.minecraftforge.client.model.data.ModelProperty;

/**
 * Près ou loin ? (24/12, chantier « plus beau mais aussi moins lourd ») Les conteneurs de loot sont cuits dans le terrain : la
 * version dessinée est choisie quand leur morceau de carte (16 blocs) se construit. Ici on retient ce choix par morceau, et on
 * demande la reconstruction de ceux dont le joueur s'est approché ou éloigné : les plus proches tout de suite, les autres quand
 * il y a le temps, jamais plus de quelques-uns à la fois (faite par les fils d'arrière-plan d'Embeddium, sans arrêter l'image).
 * <p>
 * Distance : réglage {@code conteneurs_loin} (40 blocs, moitié plus en graphismes « Détaillés »), mesurée jusqu'au bord le plus
 * proche du morceau. {@link #MARGE} blocs d'écart entre l'aller et le retour : marcher sur la limite ne fait rien clignoter.
 */
final class DistanceConteneurs {
    static final ModelProperty<Boolean> DE_LOIN = new ModelProperty<>();
    static final ModelData LOIN = ModelData.builder().with(DE_LOIN, true).build();

    private static final int MARGE = 8;
    /** Reconstructions demandées au plus à chaque passage (tous les 2 ticks). */
    private static final int VERS_PRES = 8, VERS_LOIN = 4;

    /** Morceaux de carte qui ont un conteneur : dessinés de loin ? Rempli par les fils qui construisent le terrain. */
    private static final Map<Long, Boolean> MORCEAUX = new ConcurrentHashMap<>();
    private static ClientLevel monde;
    private static int ticks;

    private DistanceConteneurs() {
    }

    private static int distance() {
        int d = ConfigLootClient.loin();
        return d > 0 && Minecraft.useFancyGraphics() ? d + d / 2 : d;
    }

    /** Appelé pour chaque conteneur d'un morceau en construction (fils d'arrière-plan). */
    static boolean deLoin(BlockPos pos) {
        int d = distance();
        if (d <= 0) return false;
        long s = SectionPos.asLong(pos);
        Boolean avant = MORCEAUX.get(s);
        Vec3 oeil = Minecraft.getInstance().gameRenderer.getMainCamera().getPosition();
        boolean l = choisir(avant, carre(s, oeil), d);
        if (avant == null || avant != l) MORCEAUX.put(s, l);
        return l;
    }

    private static boolean choisir(Boolean avant, double carre, int d) {
        if (avant == null) return carre > (d + MARGE / 2.0) * (d + MARGE / 2.0);
        return avant ? carre > (double) d * d : carre > (double) (d + MARGE) * (d + MARGE);
    }

    /** Carré de la distance entre l'oeil et le bord le plus proche du morceau. */
    private static double carre(long s, Vec3 o) {
        double x = ecart(o.x, SectionPos.x(s) << 4), y = ecart(o.y, SectionPos.y(s) << 4), z = ecart(o.z, SectionPos.z(s) << 4);
        return x * x + y * y + z * z;
    }

    private static double ecart(double v, int min) {
        return v < min ? min - v : v > min + 16 ? v - min - 16 : 0;
    }

    /** À chaque tick du joueur. */
    static void tick() {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level != monde) {
            monde = mc.level;
            // des morceaux du nouveau monde sont peut-être déjà construits et notés ici : les oublier les laisserait pour toujours
            // dans leur version de loin ; ceux de l'ancien monde partent plus bas, avec les morceaux déchargés
            if (monde == null) MORCEAUX.clear();
        }
        if (monde == null || ++ticks % 2 != 0 || MORCEAUX.isEmpty()) return;
        int d = distance(), pres = VERS_PRES, loin = VERS_LOIN;
        Vec3 oeil = mc.gameRenderer.getMainCamera().getPosition();
        for (Iterator<Map.Entry<Long, Boolean>> it = MORCEAUX.entrySet().iterator(); it.hasNext(); ) {
            Map.Entry<Long, Boolean> e = it.next();
            long s = e.getKey();
            boolean avant = e.getValue();
            double carre = carre(s, oeil);
            boolean l = d > 0 && choisir(avant, carre, d);
            if (l == avant) {
                // morceau déchargé : oublié (il sera de nouveau compté à sa prochaine construction)
                if (carre > 128 * 128 && !monde.getChunkSource().hasChunk(SectionPos.x(s), SectionPos.z(s))) it.remove();
                continue;
            }
            if (l ? loin-- <= 0 : pres-- <= 0) continue;
            e.setValue(l);
            mc.levelRenderer.setSectionDirty(SectionPos.x(s), SectionPos.y(s), SectionPos.z(s));
        }
    }
}
