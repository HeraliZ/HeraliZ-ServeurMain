package fr.heraliz.tactique.serveur;

import com.electronwill.nightconfig.core.CommentedConfig;
import com.electronwill.nightconfig.core.file.FileNotFoundAction;
import com.electronwill.nightconfig.toml.TomlFormat;
import com.mojang.logging.LogUtils;
import com.tacz.guns.config.common.OtherConfig;
import fr.heralisz.tactical.config.ServerConfig;
import fr.heraliz.noyau.api.Fuites;
import fr.heraliz.tactique.hitbox.HistoriqueCorps;
import java.lang.invoke.MethodHandle;
import java.lang.invoke.MethodHandles;
import java.lang.invoke.MethodType;
import java.util.function.ToIntFunction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.EntityType;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.event.server.ServerStartedEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.fml.ModList;
import net.minecraftforge.fml.config.ConfigTracker;
import net.minecraftforge.fml.config.ModConfig;
import net.minecraftforge.registries.ForgeRegistries;
import org.slf4j.Logger;

/**
 * Tient à jour {@link HistoriqueCorps} (places des joueurs pour juger les balles, 23/12) : notées au début de chaque tick du
 * serveur, réglages relus une fois par seconde, oubliées au départ du joueur. Le ping du tireur est celui de Spartan
 * ({@code com.Spartan.check.movement.LatenceCheck.pourRecul(ServerPlayer)}, par réflexion : ne pas le renommer), qui coupe les
 * « faux lag » ; sans Spartan, celui de Minecraft.
 */
public final class HistoriqueCorpsServeur {
   private static final Logger LOG = LogUtils.getLogger();
   /** Réglages relus une fois par seconde (ForgeConfigSpec.get() n'est pas gratuit). */
   private static final int RELECTURE = 20;
   private static int horloge;

   private HistoriqueCorpsServeur() {
   }

   static void brancher() {
      MinecraftForge.EVENT_BUS.addListener(HistoriqueCorpsServeur::demarre);
      MinecraftForge.EVENT_BUS.addListener(HistoriqueCorpsServeur::debutTick);
      MinecraftForge.EVENT_BUS.addListener((PlayerEvent.PlayerLoggedOutEvent e) -> HistoriqueCorps.oublier(e.getEntity().getUUID()));
      MinecraftForge.EVENT_BUS.addListener((ServerStoppedEvent e) -> HistoriqueCorps.vider());
      Fuites.surveiller("Tactique : places des joueurs (balles)", HistoriqueCorps::taille);
   }

   /**
    * {@code /recharger armes} : [balles] places_vues et retard_image_ms, [affichage] dessin_armes relus dans le fichier
    * du monde, sans redémarrer (Forge ne le relit pas tout seul : ModernFix), pour pouvoir revenir au calcul de TaCZ en pleine
    * partie. Fichier illisible ou valeur fausse : rien ne change. Le fichier est récrit avec ces valeurs, sinon l'arrêt du
    * serveur remettrait les anciennes.
    */
   public static boolean relire() {
      ModConfig fichier = ConfigTracker.INSTANCE.fileMap().get("heralisz_tactical-server.toml");
      if (fichier == null || fichier.getConfigData() == null) return false;
      try {
         CommentedConfig lus = TomlFormat.instance().createParser().parse(fichier.getFullPath(), FileNotFoundAction.THROW_ERROR);
         Object vues = lus.get(ServerConfig.BALLES_PLACES_VUES.getPath()), retard = lus.get(ServerConfig.BALLES_RETARD_IMAGE.getPath());
         if (!(vues instanceof Boolean v) || !(retard instanceof Integer r) || r < 0 || r > 500) return false;
         if (!v.equals(ServerConfig.BALLES_PLACES_VUES.get())) ServerConfig.BALLES_PLACES_VUES.set(v);
         if (!r.equals(ServerConfig.BALLES_RETARD_IMAGE.get())) ServerConfig.BALLES_RETARD_IMAGE.set(r);
         // dessin des armes chez les joueurs : même fichier, chaque joueur le reçoit à sa connexion
         ServerConfig.DessinArmes dessin = lus.getEnumOrElse(ServerConfig.DESSIN_ARMES.getPath(), ServerConfig.DESSIN_ARMES.get());
         if (dessin != ServerConfig.DESSIN_ARMES.get()) ServerConfig.DESSIN_ARMES.set(dessin);
      } catch (RuntimeException e) {
         LOG.warn("[heraliz_tactique] réglages des balles illisibles : {}", e.toString());
         return false;
      }
      horloge = 0;
      return true;
   }

   private static void demarre(ServerStartedEvent e) {
      EntityType<?> voyageur = ForgeRegistries.ENTITY_TYPES.getValue(new ResourceLocation("heralisz_utils", "voyageur"));
      // registre à valeur par défaut (cochon) : absent, aucun véhicule n'est le train
      HistoriqueCorps.brancher(ping(), voyageur == EntityType.PIG ? null : voyageur);
      horloge = 0;
   }

   private static ToIntFunction<ServerPlayer> ping() {
      if (ModList.get().isLoaded("spartan")) {
         try {
            MethodHandle m = MethodHandles.publicLookup().findStatic(Class.forName("com.Spartan.check.movement.LatenceCheck"), "pourRecul",
               MethodType.methodType(int.class, ServerPlayer.class));
            return p -> {
               try {
                  return (int) m.invokeExact(p);
               } catch (Throwable ex) {
                  return p.latency;
               }
            };
         } catch (ReflectiveOperationException | LinkageError ex) {
            LOG.warn("[heraliz_tactique] Spartan sans LatenceCheck.pourRecul : les balles suivent le ping de Minecraft ({})", ex.toString());
         }
      }
      return p -> p.latency;
   }

   private static void debutTick(TickEvent.ServerTickEvent e) {
      if (e.phase != TickEvent.Phase.START) return;
      if (--horloge <= 0) {
         horloge = RELECTURE;
         HistoriqueCorps.regler(ServerConfig.BALLES_PLACES_VUES.get() && OtherConfig.SERVER_HITBOX_LATENCY_FIX.get(),
            ServerConfig.BALLES_RETARD_IMAGE.get(), OtherConfig.SERVER_HITBOX_LATENCY_MAX_SAVE_MS.get().intValue());
      }
      HistoriqueCorps.noter(e.getServer().getPlayerList().getPlayers());
   }
}
