package fr.heraliz.tactique.client.corps;

import dev.kosmx.playerAnim.api.layered.IAnimation;
import dev.kosmx.playerAnim.api.layered.ModifierLayer;

import java.util.Map;
import java.util.WeakHashMap;

/**
 * Corps tourné des joueurs armés vus de l'extérieur (24/12, images par seconde). TaCZ relance son animation de rotation à CHAQUE
 * image, pour chaque joueur armé visible, sans regarder si elle joue déjà ; chaque relance empile chez Player Animator un fondu
 * de 8 ticks : 26 fondus par joueur à 60 images par seconde, 62 à 144, tous calculés pour chaque partie du corps. Plus la
 * machine est rapide, plus chaque image coûtait.
 * <p>L'animation est immobile et tourne en boucle : la relancer ne change pas la pose. Mais un fondu au moins doit toujours
 * être en cours : sans lui, Player Animator atténue la rotation selon l'avancement de l'animation et le corps tremblerait.
 * D'où une relance tous les {@value #TICKS} ticks, moitié de la vie d'un fondu : deux ou trois fondus en tout.
 */
public final class FonduRotation {
   private static final int TICKS = 4;
   /** Dernière relance de chaque joueur (tick du joueur) ; oubliée avec lui. */
   private static final Map<ModifierLayer<?>, Integer> RELANCES = new WeakHashMap<>();

   private FonduRotation() {
   }

   /**
    * Vrai si TaCZ peut se passer de relancer l'animation à cette image.
    * @param tick âge du joueur en ticks (ses fondus vieillissent avec lui)
    */
   public static boolean inutile(ModifierLayer<?> couche, int tick) {
      IAnimation anim = couche.getAnimation();
      if (anim == null || !anim.isActive()) {
         return false;   // pas lancée, ou arrêtée : à TaCZ de le faire
      }
      Integer avant = RELANCES.get(couche);
      if (avant != null && tick >= avant && tick - avant < TICKS) {
         return true;
      }
      RELANCES.put(couche, tick);
      return false;
   }
}
