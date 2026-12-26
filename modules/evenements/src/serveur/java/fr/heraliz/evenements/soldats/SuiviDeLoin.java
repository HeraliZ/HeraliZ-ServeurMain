package fr.heraliz.evenements.soldats;

import fr.heraliz.evenements.HeralizEvenements;
import net.minecraft.server.level.ChunkMap;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.Entity;

import javax.annotation.Nullable;
import java.lang.reflect.Field;

/**
 * Un soldat, ou la boîte d'un véhicule de convoi, se voit d'aussi loin que le terrain (26/12) : spigot.yml ({@code entity-tracking-range}) n'envoie une créature qu'à
 * 40 blocs (un autre objet : 51) ; un tireur à 60 blocs serait touché par quelqu'un d'invisible. Ce réglage ne bouge pas (perfs) : seule la portée des
 * quelques soldats et véhicules présents est agrandie, à leur arrivée. Le serveur la limite de toute façon à la distance de vue.
 */
public final class SuiviDeLoin {
    private SuiviDeLoin() {
    }

    @Nullable
    private static Field suivies, portee, activation;
    private static boolean cherche;

    public static void etendre(Entity e, int blocs) {
        if (!cherche) chercher(e);
        try {
            // jamais mis en pause loin des joueurs (portée d'activation de Spigot, comme fr.heraliz.noyau...EntitesToujoursActives)
            if (activation != null) activation.setLong(e, Long.MAX_VALUE);
            if (suivies == null || !(e.level() instanceof ServerLevel l)) return;
            Object s = ((it.unimi.dsi.fastutil.ints.Int2ObjectMap<?>) suivies.get(l.getChunkSource().chunkMap)).get(e.getId());
            if (s == null) return;
            if (portee == null) portee = seul(s.getClass(), int.class);
            if (portee.getInt(s) < blocs) portee.setInt(s, blocs);
        } catch (ReflectiveOperationException | RuntimeException x) {
            HeralizEvenements.LOG.warn("[evenements] soldats : portee de vue pas agrandie ({})", x.toString());
            suivies = null;
        }
    }

    /** Le seul champ de ce type de la classe (cherché par son type : aucun nom à suivre d'une version à l'autre). */
    private static Field seul(Class<?> c, Class<?> type) {
        Field trouve = null;
        for (Field f : c.getDeclaredFields()) {
            if (f.getType() != type || java.lang.reflect.Modifier.isStatic(f.getModifiers())) continue;
            if (trouve != null) throw new IllegalStateException("plusieurs " + type.getSimpleName() + " dans " + c.getName());
            trouve = f;
        }
        if (trouve == null) throw new IllegalStateException("aucun " + type.getSimpleName() + " dans " + c.getName());
        trouve.setAccessible(true);
        return trouve;
    }

    private static void chercher(Entity e) {
        cherche = true;
        try {
            suivies = seul(ChunkMap.class, it.unimi.dsi.fastutil.ints.Int2ObjectMap.class);
        } catch (RuntimeException x) {
            HeralizEvenements.LOG.warn("[evenements] soldats : liste des entites suivies introuvable ({})", x.toString());
        }
        try {
            Field f = Entity.class.getField("activatedTick");
            if (f.getType() == long.class) activation = f;
        } catch (ReflectiveOperationException | RuntimeException absent) {
            // Forge seul : pas de portée d'activation
        }
    }
}
