package fr.heralisz.camo.mixin;

import com.tacz.guns.util.math.SecondOrderDynamics;
import net.minecraft.client.Minecraft;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Overwrite;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;

/**
 * Visée sans saccades (audit du 23/12). Le zoom de tout l'écran (visée, lunette, course), l'arme qui monte à l'œil et son
 * balancement au saut passent par ce lissage de TaCZ, calculé dans des fils de fond qui dorment 6 ms entre deux pas : selon
 * l'image, 0, 1, 2 ou 3 pas étaient passés. L'écran avançait donc par bonds inégaux à chaque visée (3 pixels en moyenne au
 * bord avec un viseur, 15 avec une lunette x4), même à 60 ou 100 images par seconde bien stables, et la visée ralentissait
 * quand le processeur était chargé (fils réveillés en retard).
 * <p>
 * Ici, le même calcul avance sur le fil d'affichage, à chaque image, du temps vraiment écoulé (les ticks et leur fraction,
 * comme tout ce qui bouge à l'écran). La visée dure autant qu'avant (à 5 ms près) ; plus aucun fil réveillé 140 fois par
 * seconde. Noms de TaCZ (non obfusqués) : remap = false.
 */
@Mixin(value = SecondOrderDynamics.class, remap = false)
public abstract class SecondOrderDynamicsMixin {
   /** Durée réelle d'un pas de TaCZ, en ticks : 6 ms de sommeil et le réveil du fil, soit 7 ms (la visée garde sa vitesse). */
   @Unique
   private static final double HERALISZ$PAS = 0.14;
   /** Pas « virtuel » du calcul de TaCZ. */
   @Unique
   private static final float HERALISZ$T = 0.05F;
   /** Pas refaits d'un coup au plus (2,8 s) : après une longue absence, le calcul est déjà arrivé à sa valeur. */
   @Unique
   private static final int HERALISZ$PAS_MAX = 400;

   @Shadow
   @Final
   private float k1;
   @Shadow
   @Final
   private float k2;
   @Shadow
   @Final
   private float k3;
   @Shadow
   private float py;
   @Shadow
   private float pyd;
   @Shadow
   private float px;
   @Shadow
   private float target;

   /** Moment du dernier calcul (ticks). */
   @Unique
   private double heralisz$dernier;

   /**
    * @author HeraliZ
    * @reason le calcul se fait à chaque image ({@link #get}) : le fil de fond s'arrête tout de suite
    */
   @Overwrite
   private void update() {
   }

   /**
    * Avance du temps écoulé vers la cible de l'image d'avant, puis retient la nouvelle : même ordre que TaCZ.
    * @author HeraliZ
    * @reason voir {@link #get}
    */
   @Overwrite
   public float update(float x) {
      float y = this.get();
      this.target = x;
      return y;
   }

   /**
    * @author HeraliZ
    * @reason mouvement régulier : autant de calcul que de temps écoulé depuis l'image d'avant (0 si déjà fait à cette image)
    */
   @Overwrite
   public float get() {
      Minecraft mc = Minecraft.getInstance();
      double t = mc.gui.getGuiTicks() + (double) mc.getFrameTime();
      double pas = (t - this.heralisz$dernier) / HERALISZ$PAS;
      this.heralisz$dernier = t;
      if (pas > 0.0) {
         int n = (int) Math.min(HERALISZ$PAS_MAX, Math.ceil(pas));
         float h = HERALISZ$T * (float) Math.min(1.0, pas / n);
         for (int i = 0; i < n; i++) {
            float y = this.py + h * this.pyd;
            this.pyd += (h * (this.px - this.py - this.k1 * this.pyd) + this.k3 * (this.target - this.px)) / this.k2;
            this.px = this.target;
            this.py = y;
         }
      }
      if (Float.isNaN(this.py)) {
         this.py = 0.0F;
      }
      if (Float.isNaN(this.pyd)) {
         this.pyd = 0.0F;
      }
      return this.py + HERALISZ$T * this.pyd;
   }
}
