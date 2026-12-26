package fr.heraliz.noyau.client;

import fr.heraliz.noyau.AffichageConfig;
import it.unimi.dsi.fastutil.ints.Int2LongOpenHashMap;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.CopyOnWriteArrayList;
import java.util.function.BiPredicate;
import java.util.function.Predicate;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.HitResult;
import net.minecraft.world.phys.Vec3;

/**
 * Noms, losanges de clan et icônes de voix sur la carte de loot (24/12) : un joueur à l'affût n'est pas trahi par ce qui flotte au-dessus de sa tête. Le
 * serveur choisit ({@link AffichageConfig#nomsCarte}, clé {@code noms_carte}) ; {@code TOUS} : rien ne change. Partout ailleurs que sur la carte de loot, et
 * pour qui regarde en spectateur ou en créatif (staff), rien ne change non plus.
 * <p>Cette règle ne fait que cacher : elle s'ajoute à celles de Minecraft et des autres modules (accroupi, à terre, staff caché, cinématique). Côté serveur,
 * l'anti-triche ({@code antiEsp}) n'envoie déjà plus un joueur derrière un mur plein ; ici, on s'occupe du reste. Les noms se cachent au moment du dessin
 * ({@code NomsCarteMixin}) et pas par {@code RenderNameTagEvent} : le mod EntityCulling dessine le nom d'un joueur caché sans envoyer cet événement.
 * <p>Déjà là avant nous : geckolib222 (contenu ArkaniaZ, jar d'un autre auteur, {@code ApplyEntityFunctionsMixin}) ne laisse dessiner le nom d'un joueur qu'à
 * moins de 2 blocs, partout.
 * <p>Appelée par réflexion par le module voix : ne pas renommer. Fil de rendu seulement.
 */
public final class NomsCarte {
   /** Une ligne de vue calculée sert autant de ticks. */
   private static final int GARDE = 4;
   private static final List<Predicate<UUID>> ALLIES = new CopyOnWriteArrayList<>();
   /** Par joueur : deux fois le tick du calcul, plus un s'il est vu. */
   private static final Int2LongOpenHashMap VUS = new Int2LongOpenHashMap();
   private static Level niveau;

   private NomsCarte() {}

   /**
    * Un module dit qui est des nôtres (clan, groupe vocal). Rend la question à poser pour une icône : ce joueur, et vrai si elle dit qu'il parle (faux : elle
    * est toujours là, comme « voix coupée ») ; réponse vraie : ne pas la dessiner.
    */
   public static BiPredicate<Player, Boolean> brancher(Predicate<UUID> allie) {
      ALLIES.add(allie);
      return NomsCarte::iconeCachee;
   }

   /** Le nom de cet être ne se dessine pas. */
   public static boolean nomCache(Entity e) {
      AffichageConfig.Noms regle = AffichageConfig.nomsCarte;
      if (regle == AffichageConfig.Noms.TOUS || !(e instanceof Player j) || !concerne(j)) return false;
      return regle == AffichageConfig.Noms.AUCUN || !allie(j) || !vu(j);
   }

   /** Le losange de clan ou l'icône de voix de ce joueur ne se dessine pas. */
   public static boolean iconeCachee(Player j, boolean parle) {
      if (AffichageConfig.nomsCarte == AffichageConfig.Noms.TOUS || !concerne(j)) return false;
      return !parle && !allie(j) || !vu(j);
   }

   /** Un autre joueur du monde (pas un aperçu dans un écran), sur la carte de loot, vu par quelqu'un qui joue. */
   private static boolean concerne(Player j) {
      Minecraft mc = Minecraft.getInstance();
      LocalPlayer moi = mc.player;
      return moi != null && j != moi && mc.level != null && mc.level.dimension() == Level.OVERWORLD && !moi.isSpectator() && !moi.isCreative()
            && mc.level.getEntity(j.getId()) == j;
   }

   private static boolean allie(Player j) {
      for (Predicate<UUID> p : ALLIES) if (p.test(j.getUUID())) return true;
      return false;
   }

   /** Rien de solide entre l'œil (la caméra) et sa tête, ou sa poitrine. */
   private static boolean vu(Player j) {
      Minecraft mc = Minecraft.getInstance();
      if (niveau != mc.level || VUS.size() > 256) {
         niveau = mc.level;
         VUS.clear();
      }
      long t = mc.level.getGameTime(), v = VUS.getOrDefault(j.getId(), Long.MIN_VALUE);
      if (v != Long.MIN_VALUE && Math.abs(t - (v >> 1)) < GARDE) return (v & 1) != 0;
      Vec3 oeil = mc.gameRenderer.getMainCamera().getPosition();
      boolean vu = libre(oeil, j.getEyePosition(), j) || libre(oeil, j.position().add(0, j.getBbHeight() * 0.6, 0), j);
      VUS.put(j.getId(), t << 1 | (vu ? 1 : 0));
      return vu;
   }

   private static boolean libre(Vec3 de, Vec3 a, Entity qui) {
      return Minecraft.getInstance().level.clip(new ClipContext(de, a, ClipContext.Block.VISUAL, ClipContext.Fluid.NONE, qui)).getType() == HitResult.Type.MISS;
   }
}
