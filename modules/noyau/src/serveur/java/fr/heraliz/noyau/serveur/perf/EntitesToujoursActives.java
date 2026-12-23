package fr.heraliz.noyau.serveur.perf;

import com.mojang.logging.LogUtils;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.event.server.ServerAboutToStartEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.registries.ForgeRegistries;
import org.slf4j.Logger;

import javax.annotation.Nullable;
import java.lang.reflect.Field;
import java.lang.reflect.Modifier;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Set;

/**
 * Entités de nos mods qui bougent loin des joueurs (hélicoptère, épave, avion et caisses sous parachute, grenades lancées,
 * nuages, terminal d'extraction) : jamais mises en pause par la portée d'activation de Spigot (23/12, audit avant ouverture).
 * <p><b>Avant</b> : à plus de 16 blocs de tout joueur ({@code entity-activation-range: misc} de spigot.yml), Mohist ne fait
 * tourner une entité que si son activation n'a pas expiré ; en l'air, elle est redonnée pour 20 ticks, mais seulement au
 * tick exact où elle expire ({@code (currentTick - activatedTick - 1) % 20 == 0}). Or {@code currentTick} de Mohist est
 * l'horloge / 50 ms : après un tick trop long il saute une valeur ; l'instant est manqué une fois sur vingt et l'entité
 * s'arrête en l'air jusqu'au multiple suivant, près d'une seconde. Même cause que les balles de TaCZ (01/11,
 * {@code BallesEnVol} du module armes), qui étaient les seules corrigées.
 * <p><b>Ici</b> : à leur arrivée dans le monde, leur champ {@code activatedTick} (Mohist) est mis au maximum, comme pour les
 * balles. Quelques entités à la fois sur toute la carte, qui tournaient déjà à chaque tick : aucun coût de plus. Les autres
 * entités (corps, porte-armures, PNJ, arbres...) gardent la règle de Spigot. Sans Mohist, le champ n'existe pas : rien.
 */
public final class EntitesToujoursActives {
   private static final Logger LOG = LogUtils.getLogger();
   /** Identifiants figés ; un mod absent est ignoré, dit une fois au démarrage. */
   private static final List<String> IDENTIFIANTS = List.of(
      "airstrike:helicopter", "airstrike:helicopter_wreck", "airstrike:supply_crate", "airstrike:effect_cloud",
      "heralisz_clans:avion", "heralisz_clans:caisse_parachute",
      "heraliz_extraction:extraction_terminal",
      "heralisz_tactical:explode_grenade", "heralisz_tactical:sticky_grenade_entity", "heralisz_tactical:smoke_grenade",
      "heralisz_tactical:stun_grenade", "heralisz_tactical:effect_grenade", "heralisz_tactical:sp_effect_cloud");
   private static final Set<EntityType<?>> TYPES = new HashSet<>();
   /** {@code Entity.activatedTick} de Mohist (public long), null sans lui. */
   @Nullable
   private static Field activation;

   private EntitesToujoursActives() {
   }

   public static void enregistrer() {
      activation = champ();
      if (activation == null) {
         return;
      }
      MinecraftForge.EVENT_BUS.addListener(EntitesToujoursActives::demarrage);
      // LOWEST : seulement les entités vraiment ajoutées au monde (pas annulées par un autre mod)
      MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, EntitesToujoursActives::arrivee);
   }

   private static void demarrage(ServerAboutToStartEvent e) {
      TYPES.clear();
      List<String> absents = new ArrayList<>();
      for (String id : IDENTIFIANTS) {
         ResourceLocation cle = ResourceLocation.tryParse(id);
         if (cle != null && ForgeRegistries.ENTITY_TYPES.containsKey(cle)) {
            TYPES.add(ForgeRegistries.ENTITY_TYPES.getValue(cle));
         } else {
            absents.add(id);
         }
      }
      LOG.info("[noyau] Entités jamais mises en pause loin des joueurs : {} genre(s){}", TYPES.size(),
         absents.isEmpty() ? "" : ", introuvables : " + absents);
   }

   private static void arrivee(EntityJoinLevelEvent e) {
      Field f = activation;
      if (f == null || e.getLevel().isClientSide() || !TYPES.contains(e.getEntity().getType())) {
         return;
      }
      try {
         f.setLong(e.getEntity(), Long.MAX_VALUE);
      } catch (IllegalAccessException | RuntimeException ex) {
         activation = null;
         LOG.warn("[noyau] activation de Spigot pas modifiable ({}) : ces entités sont laissées à Spigot", ex.toString());
      }
   }

   @Nullable
   private static Field champ() {
      try {
         Field f = Entity.class.getField("activatedTick");
         int m = f.getModifiers();
         if (f.getType() == long.class && !Modifier.isStatic(m) && !Modifier.isFinal(m)) {
            return f;
         }
      } catch (ReflectiveOperationException | RuntimeException | LinkageError absent) {
         // Forge seul : pas de portée d'activation de Spigot
      }
      return null;
   }
}
