package fr.heraliz.crac.client;

import fr.heraliz.crac.build.geom.GlisseBiais;
import fr.heraliz.crac.build.world.StructureBlockEntity;
import java.util.function.BiFunction;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;

/**
 * Vraie surface des murs de base en biais, déclarée au noyau ({@code fr.heraliz.noyau.api.Surfaces}, 24/12) : un impact de balle
 * se pose à plat sur le mur qu'on voit, pas sur une dent de sa collision ({@link GlisseBiais#surface}).
 */
final class SurfacesCrac {
    private SurfacesCrac() {
    }

    /** Déclaration au noyau, par réflexion (CRac ne dépend pas du noyau à la compilation) ; sans noyau : rien. */
    static void declarer() {
        BiFunction<Level, BlockHitResult, double[]> f = SurfacesCrac::vraie;
        try {
            Class.forName("fr.heraliz.noyau.api.Surfaces").getMethod("ajouter", BiFunction.class).invoke(null, f);
        } catch (ReflectiveOperationException | LinkageError ex) {
            // noyau absent ou ancien : les impacts restent sur les dents
        }
    }

    private static double[] vraie(Level level, BlockHitResult hit) {
        return level.getBlockEntity(hit.getBlockPos()) instanceof StructureBlockEntity be
            ? GlisseBiais.surface(be.occupants(), hit.getLocation(), hit.getDirection().getStepX(), hit.getDirection().getStepZ()) : null;
    }
}
