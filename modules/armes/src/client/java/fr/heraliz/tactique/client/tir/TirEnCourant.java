package fr.heraliz.tactique.client.tir;

import com.tacz.guns.api.TimelessAPI;
import com.tacz.guns.api.entity.ShootResult;
import com.tacz.guns.api.item.IGun;
import com.tacz.guns.client.input.ShootKey;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.item.ItemStack;

/**
 * Tirer en avançant avec la touche de course tenue, ou avec « Sprint en un appui » (23/12). TaCZ relançait la course
 * entre deux clics : l'arme redescendait à chaque fois et le clic suivant ne donnait rien, ou partait à blanc (le jeu du
 * joueur jouait le tir, le serveur le refusait : « encore en course »). Chez le joueur, maintenant :
 * <ul>
 *    <li>la course ne reprend que {@link #REPRISE_MS} après la touche de tir ({@code LocalPlayerSprintTirMixin}) ;</li>
 *    <li>un clic fait pendant que l'arme se relève est gardé {@link #CLIC_GARDE_MS} : le tir part dès qu'elle est prête,
 *    même si la touche est déjà relâchée ({@code ShootKeyCourseMixin}) ;</li>
 *    <li>l'arme est prête après son propre temps (« sprint_time » du gunpack), compté ici avec la règle de TaCZ
 *    (LivingEntityAim.tickSprint), sans attendre en plus un aller-retour avec le serveur
 *    ({@code LocalPlayerShootCourseMixin}). L'arrêt de la course part toujours avant le tir : le serveur accepte le tir dès
 *    qu'il sait la course finie ({@code mixin.commun.TaczCourseFinieMixin}) ;</li>
 *    <li>recharge cartouche par cartouche (M870, Stakeout) : seuls un tir ou une nouvelle pression de la touche de course
 *    l'annulent. TaCZ l'annulait à chaque tick tant que la touche était tenue : en avançant, aucune cartouche n'entrait
 *    ({@code LocalPlayerReloadCourseMixin}).</li>
 * </ul>
 * Couteaux : rien ne change (on peut courir entre deux coups). Fil du jeu seulement.
 */
public final class TirEnCourant {
   /** Après la touche de tir, la course attend ce temps (ms) avant de reprendre : plus long qu'entre deux clics. */
   private static final long REPRISE_MS = 400L;
   /** Un clic refusé parce que l'arme se relève est gardé ce temps (ms) : plus long que le plus long « sprint_time » (0,5 s). */
   private static final long CLIC_GARDE_MS = 600L;
   /**
    * Arme suivie sans trou depuis moins que ce temps (ms). TaCZ ne regarde la touche qu'une fois par tick (50 ms) : un clic
    * plus bref que cela pouvait passer entre deux regards et ne faire partir aucun tir (23/12).
    */
   private static final long SUIVI_MS = 150L;
   /** Reste de course (s) compté comme nul : sinon un tick en avance de quelques ms faisait attendre 50 ms de plus. */
   private static final float MARGE_S = 0.02F;
   /** Une pression de la touche de course plus récente que ce temps (ms) est une vraie demande de courir. */
   private static final long APPUI_COURSE_MS = 150L;

   /** Heure (ms) du dernier passage de {@link #suivre}. */
   private static long dernierPassage;
   /** Temps (s) avant que l'arme soit prête, comme « sprintTimeS » de TaCZ sur le serveur. */
   private static float reste;
   /** Heure (ms) à partir de laquelle la course peut reprendre. */
   private static long repriseA;
   /** Heure (ms) du dernier clic refusé parce que l'arme se relevait ; 0 : aucun. */
   private static long clicGarde;
   /** Vrai si la demande de tir de ce tick vient de la touche, faux si elle vient du clic gardé. */
   private static boolean toucheEnfoncee;
   /** Vrai pendant l'appel du tir de TaCZ : il annule lui aussi la recharge, et doit toujours pouvoir le faire. */
   private static boolean tirEnCours;
   /** Touche de course tenue (ou bloquée par « Sprint en un appui ») au dernier tick, et heure (ms) de sa pression. */
   private static boolean courseTenue;
   private static long appuiCourse;

   private TirEnCourant() {
   }

   /** À chaque tick, arme TaCZ en main : le temps de course monte en courant et redescend sinon, borné par celui de l'arme. */
   private static void suivre(LocalPlayer joueur) {
      long t = System.currentTimeMillis();
      float ecoule = Math.max(0L, t - dernierPassage) / 1000.0F;
      dernierPassage = t;
      boolean court = joueur.isSprinting() && !joueur.isCrouching();
      reste = Mth.clamp(court ? reste + ecoule : reste - ecoule, 0.0F, tempsDeLArme(joueur.getMainHandItem()));
   }

   private static float tempsDeLArme(ItemStack arme) {
      IGun ig = IGun.getIGunOrNull(arme);
      return ig == null ? 0.0F
         : TimelessAPI.getCommonGunIndex(ig.getGunId(arme)).map(i -> i.getGunData().getSprintTime()).orElse(0.0F);
   }

   /** Demande de tir de ce tick (touche de TaCZ) : aussi vraie pour un clic gardé, ou enfoncé et relâché entre deux ticks. */
   public static boolean demande(boolean touche) {
      // arme en main au tick d'avant aussi : les clics donnés sans arme (coups de poing, menus) ne font pas partir un tir
      boolean suivi = System.currentTimeMillis() - dernierPassage < SUIVI_MS;
      boolean clic = false;
      while (ShootKey.SHOOT_KEY.consumeClick()) {
         clic = suivi;
      }
      LocalPlayer joueur = Minecraft.getInstance().player;
      if (joueur != null) {
         suivre(joueur);
      }
      toucheEnfoncee = touche || clic;
      return toucheEnfoncee || clicGarde != 0L && System.currentTimeMillis() - clicGarde < CLIC_GARDE_MS;
   }

   /** Juste avant l'appel du tir de TaCZ ; {@link #resultat} vient juste après. */
   public static void avantLeTir() {
      tirEnCours = true;
   }

   /** Résultat de la demande : clic gardé tant que l'arme se relève, oublié dès que le tir part ou est refusé autrement. */
   public static void resultat(ShootResult r) {
      tirEnCours = false;
      if (r == ShootResult.IS_SPRINTING) {
         if (toucheEnfoncee) {
            clicGarde = System.currentTimeMillis();
         }
      } else if (r != ShootResult.COOL_DOWN) {
         clicGarde = 0L;
      }
   }

   /** Temps (s) avant que l'arme soit prête, 0 : prête (à la place de la valeur renvoyée par le serveur). */
   public static float reste(LocalPlayer joueur) {
      suivre(joueur);
      return reste <= MARGE_S ? 0.0F : reste;
   }

   /** Vrai si la course doit attendre ; {@code tir} : la touche de tir est enfoncée (LocalPlayerSprint.stopSprint). */
   public static boolean courseRetenue(boolean tir) {
      long t = System.currentTimeMillis();
      if (tir) {
         repriseA = t + REPRISE_MS;
         return true;
      }
      return t < repriseA;
   }

   /** À chaque tick : note quand la touche de course vient d'être enfoncée. */
   public static void suivreToucheCourse() {
      boolean tenue = Minecraft.getInstance().options.keySprint.isDown();
      if (tenue && !courseTenue) {
         appuiCourse = System.currentTimeMillis();
      }
      courseTenue = tenue;
   }

   /**
    * Vrai si la recharge peut être annulée : par un tir, une nouvelle pression de la touche de course ou un double appui sur
    * avancer. Faux si la course n'est redemandée que parce que la touche est restée tenue.
    */
   public static boolean annulationVoulue() {
      return tirEnCours || !courseTenue || System.currentTimeMillis() - appuiCourse < APPUI_COURSE_MS;
   }
}
