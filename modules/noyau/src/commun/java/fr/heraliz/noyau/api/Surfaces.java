package fr.heraliz.noyau.api;

import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.BiFunction;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import org.jetbrains.annotations.Nullable;

/**
 * Vraie surface d'un bloc (24/12). Les collisions de Minecraft ne sont faites que de boîtes droites : un tir sur un mur de base
 * en biais touche une petite dent, tournée vers un point cardinal, un peu devant le mur qu'on voit. Un mod qui a de tels blocs
 * donne ici le vrai plan du mur ; lu pour poser un impact de balle à plat dessus (Tactique, {@code client/impacts}).
 * <p>Déclarer, sans dépendre du noyau à la compilation (réflexion, comme {@link Portes}) :
 * {@code Class.forName("fr.heraliz.noyau.api.Surfaces").getMethod("ajouter", BiFunction.class).invoke(null, f)}. Ne jamais
 * renommer cette classe ni {@link #ajouter}.</p>
 */
public final class Surfaces {
   private static final List<BiFunction<Level, BlockHitResult, double[]>> AUTRES = new CopyOnWriteArrayList<>();

   private Surfaces() {
   }

   /**
    * Déclare les surfaces d'un mod (appelé une fois). {@code f} rend {@code {nx, ny, nz, x, y, z}} : la normale du vrai plan
    * (longueur 1, vers le dehors) et le point touché ramené dessus ; null si la face touchée est déjà la bonne.
    */
   public static void ajouter(BiFunction<Level, BlockHitResult, double[]> f) {
      if (f != null) AUTRES.add(f);
   }

   /** La vraie surface touchée, ou null : celle du bloc. */
   @Nullable
   public static double[] vraie(Level level, BlockHitResult hit) {
      for (BiFunction<Level, BlockHitResult, double[]> f : AUTRES) {
         double[] s = f.apply(level, hit);
         if (s != null) return s;
      }
      return null;
   }
}
