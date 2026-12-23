package fr.heralisz.bunker.serveur;

import com.mojang.logging.LogUtils;
import fr.heralisz.bunker.keycard.CardReaderBlock;
import fr.heralisz.bunker.keycard.KeycardItem;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.player.PlayerInteractEvent;
import net.minecraftforge.eventbus.api.Event;
import net.minecraftforge.eventbus.api.EventPriority;
import org.slf4j.Logger;

import javax.annotation.Nullable;
import java.lang.reflect.Method;

/**
 * Carte d'accès glissée dans un lecteur par un joueur sans droits de staff (23/12, relecture avant l'ouverture).
 * <p><b>Cause</b> (Mohist, WorldGuard 7.0.9) : la carte agit sur le bloc visé ({@code KeycardItem.useOn}), et WorldGuard
 * ne connaît pas les objets des mods : il la juge comme un objet qui CONSTRUIT, refusé partout où la région de la carte
 * interdit de construire. Le clic s'arrêtait là : aucune salle à carte, aucun bunker ne s'ouvrait pour un joueur (les op,
 * si). Et même ce clic permis, le lecteur qui change d'état pendant l'usage de l'objet compte pour Forge comme un bloc
 * posé par le joueur ({@code BlockPlaceEvent}) : refusé aussi, lecteur remis comme avant.</p>
 * <p><b>Correction</b> : le passage de la carte se fait ici, sur l'événement de Forge, avant que les plugins ne voient le
 * clic, comme la fouille avec un objet en main (HeraliZ Loot) et la pose des objets de base (CRac). En dernier (LOWEST) et
 * jamais sur un clic refusé : joueur à terre, match, base d'un autre clan... restent refusés. Un joueur qui n'a pas fait
 * son {@code /login} (AuthMe) n'a rien de plus qu'avant. Rien d'autre ne change : le lecteur décide ({@code KeycardItem},
 * {@code CardReaderBlock}), seul un lecteur visé avec une carte en main passe ici.</p>
 */
final class LecteursServeur {
   private static final Logger LOG = LogUtils.getLogger();
   /** HeraliZ Grades : joueur connecté sur AuthMe (par réflexion : Bunker ne dépend pas de Grades). */
   @Nullable
   private static Method authentifie;
   private static boolean authCherche;

   private LecteursServeur() {}

   static void brancher() {
      MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, false, PlayerInteractEvent.RightClickBlock.class, LecteursServeur::clic);
   }

   private static void clic(PlayerInteractEvent.RightClickBlock e) {
      if (!(e.getEntity() instanceof ServerPlayer p) || !(e.getItemStack().getItem() instanceof KeycardItem carte)) return;
      if (!(e.getLevel().getBlockState(e.getPos()).getBlock() instanceof CardReaderBlock)) return;
      if (p.isSpectator() || e.getUseItem() == Event.Result.DENY || p.getCooldowns().isOnCooldown(carte) || !authentifie(p)) return;
      InteractionResult r = carte.useOn(new UseOnContext(p, e.getHand(), e.getHitVec()));
      if (r == InteractionResult.PASS) return;
      e.setCancellationResult(r);
      e.setCanceled(true);
   }

   /** Joueur connecté sur AuthMe (serveur cracké ; toujours vrai sinon). Grades absent ou muet : faux, le clic suit son chemin habituel. */
   private static boolean authentifie(ServerPlayer p) {
      if (!p.server.isDedicatedServer() || p.server.usesAuthentication()) return true;
      if (!authCherche) {
         authCherche = true;
         try {
            authentifie = Class.forName("fr.heraliz.grades.serveur.GradesApi").getMethod("authentifie", ServerPlayer.class);
         } catch (ReflectiveOperationException | LinkageError ex) {
            LOG.warn("[bunker] HeraliZ Grades (AuthMe) injoignable : cartes d'accès jugées par WorldGuard, refusées aux joueurs ({})", ex.toString());
         }
      }
      if (authentifie == null) return false;
      try {
         return Boolean.TRUE.equals(authentifie.invoke(null, p));
      } catch (ReflectiveOperationException | RuntimeException ex) {
         return false;
      }
   }
}
