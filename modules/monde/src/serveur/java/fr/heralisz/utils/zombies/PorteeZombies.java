package fr.heralisz.utils.zombies;

import fr.heralisz.utils.HeraliszUtils;
import it.unimi.dsi.fastutil.ints.Int2ObjectMap;
import net.minecraft.server.level.ChunkMap;
import net.minecraft.server.level.ServerLevel;
import org.jetbrains.annotations.Nullable;

import java.lang.reflect.Field;
import java.lang.reflect.Modifier;

/**
 * Jusqu'où le jeu d'un joueur affiche un zombie (26/12). Le serveur ne l'annonce qu'à 48 blocs (spigot.yml, tous les monstres) fois 80 %
 * (server.properties) : 38 blocs, et il surgit d'un coup à cette distance, bien visible dans une lunette. Le réglage
 * {@code [peuplement] affichage} agrandit la portée des seuls zombies HeraliZ, un par un à leur arrivée ; les autres créatures, les joueurs
 * et les objets ne changent pas. 0 : rien n'est touché. Même méthode que les soldats des événements ({@code SuiviDeLoin}).
 */
public final class PorteeZombies {
    private PorteeZombies() {
    }

    @Nullable
    private static Field suivis, portee;
    private static boolean cherche, mort;

    /** Un zombie (ou un animal zombie) du peuplement vient d'entrer dans le monde. */
    static void arrivee(net.minecraft.world.entity.Entity z) {
        int blocs = ZombiesConfig.AFFICHAGE.get();
        if (blocs > 0) regler(z, blocs);
    }

    /** Portée affichée voulue, en blocs ; vraie portée du serveur : avant la réduction de server.properties. 0 : celle de spigot.yml. */
    public static void regler(net.minecraft.world.entity.Entity z, int blocs) {
        if (mort || !(z.level() instanceof ServerLevel l)) return;
        try {
            if (!cherche) {
                cherche = true;
                suivis = seul(ChunkMap.class, Int2ObjectMap.class);
            }
            if (suivis == null) return;
            Object s = ((Int2ObjectMap<?>) suivis.get(l.getChunkSource().chunkMap)).get(z.getId());
            if (s == null) return;
            if (portee == null) portee = seul(s.getClass(), int.class);
            int pct = Math.max(1, l.getServer().getScaledTrackingDistance(100));
            portee.setInt(s, blocs > 0 ? (blocs * 100 + pct - 1) / pct : 48);
        } catch (ReflectiveOperationException | RuntimeException ex) {
            mort = true;
            HeraliszUtils.LOG.warn("[zombies] portee d'affichage pas changee : {}", ex.toString());
        }
    }

    /** Le seul champ de ce type (cherché par son type : aucun nom à suivre d'une version à l'autre). */
    private static Field seul(Class<?> c, Class<?> type) {
        Field trouve = null;
        for (Field f : c.getDeclaredFields()) {
            if (f.getType() != type || Modifier.isStatic(f.getModifiers())) continue;
            if (trouve != null) throw new IllegalStateException("plusieurs " + type.getSimpleName() + " dans " + c.getName());
            trouve = f;
        }
        if (trouve == null) throw new IllegalStateException("aucun " + type.getSimpleName() + " dans " + c.getName());
        trouve.setAccessible(true);
        return trouve;
    }
}
