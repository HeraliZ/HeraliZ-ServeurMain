package fr.heraliz.evenements.serveur;

import fr.heraliz.evenements.HeralizEvenements;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.phys.AABB;

import javax.annotation.Nullable;
import java.lang.reflect.Method;
import java.util.List;
import java.util.function.Predicate;

/**
 * Caisses de butin d'un événement (26/12), posées par HeraliZ Loot (par réflexion) : coffre T7 et conteneurs T6 qui disparaissent
 * seuls après {@code presence} ticks, portent le numéro de l'événement et demandent à celui-ci s'ils s'ouvrent
 * ({@link Evenement#refusOuverture}). Même chemin que l'épave de l'hélicoptère.
 */
final class Caisses {
    private Caisses() {
    }

    @Nullable
    private static Method apparaitre, poser, retirer;
    private static boolean cherche;

    private static void chercher() {
        if (cherche) return;
        cherche = true;
        try {
            apparaitre = Class.forName("fr.heraliz.loot.PointsT7").getMethod("apparaitre", ServerLevel.class, BlockPos.class, Direction.class, String.class, int.class,
                    String.class, String.class);
            Class<?> c = Class.forName("fr.heraliz.loot.ConteneursEvenement");
            poser = c.getMethod("poser", ServerLevel.class, BlockPos.class, Direction.class, String.class, int.class, String.class, Predicate.class);
            retirer = c.getMethod("retirer", ServerLevel.class, String.class);
        } catch (ReflectiveOperationException | LinkageError e) {
            HeralizEvenements.LOG.warn("[evenements] HeraliZ Loot sans caisses d'evenement ({})", e.toString());
        }
    }

    static boolean t7(ServerLevel l, BlockPos p, Direction face, String type, int presence, String evenement) {
        chercher();
        try {
            return apparaitre != null && (boolean) apparaitre.invoke(null, l, p, face, type, presence, "", evenement);
        } catch (ReflectiveOperationException | RuntimeException e) {
            HeralizEvenements.LOG.warn("[evenements] {} : coffre T7 impossible ({})", evenement, e.toString());
            return false;
        }
    }

    static boolean t6(ServerLevel l, BlockPos p, Direction face, String nom, int presence, String evenement, Predicate<AABB> libre) {
        chercher();
        try {
            return poser != null && (boolean) poser.invoke(null, l, p, face, nom, presence, evenement, libre);
        } catch (ReflectiveOperationException | RuntimeException e) {
            HeralizEvenements.LOG.warn("[evenements] {} : conteneur {} impossible ({})", evenement, nom, e.toString());
            return false;
        }
    }

    /** Reprend les caisses de cet événement encore jamais ouvertes ; {@code t7} : places des coffres T7 posés. */
    static void retirer(ServerLevel l, String evenement, List<BlockPos> t7) {
        chercher();
        if (retirer != null) {
            try {
                retirer.invoke(null, l, evenement);
            } catch (ReflectiveOperationException | RuntimeException e) {
                HeralizEvenements.LOG.warn("[evenements] {} : conteneurs pas retires ({})", evenement, e.toString());
            }
        }
        for (BlockPos p : t7) {
            if (l.getChunkSource().getChunkNow(p.getX() >> 4, p.getZ() >> 4) == null) continue;
            BlockEntity be = l.getBlockEntity(p);
            if (be != null && evenement.equals(be.saveWithoutMetadata().getString("Evenement"))) l.removeBlock(p, false);
        }
    }
}
