package fr.heraliz.tactique.mixin.client;

import com.google.gson.JsonParseException;
import com.tacz.guns.GunMod;
import com.tacz.guns.resource.network.CommonNetworkCache;
import com.tacz.guns.resource.network.DataType;
import java.util.Map;
import net.minecraft.resources.ResourceLocation;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Connexion au serveur sans gel (audit du 23/12). À chaque connexion (et à chaque {@code /reload} du serveur), le serveur
 * envoie les données des armes, et TaCZ lit les listes d'accessoires permis dans une boucle qui les relit TOUTES pour
 * chacune : 351 listes, donc 123 201 lectures au lieu de 351, sur le fil d'affichage. Mesuré hors du jeu avec le code de
 * TaCZ et les listes du serveur : environ 2 s d'image figée à la première connexion, 0,8 s aux suivantes ; en une seule
 * lecture, 0,5 s au pire (Java tout juste lancé), puis quelques millisecondes. Résultat identique : les listes vont dans des
 * ensembles, les relire n'ajoute rien.
 * <p>
 * Ici, elles sont lues une seule fois ; les autres données (armes, accessoires, munitions, recettes) suivent le code de TaCZ,
 * inchangé. Une liste illisible donne le même avertissement que chez TaCZ, une fois au lieu de 351. Noms de TaCZ (non
 * obfusqués) : remap = false. Chez le joueur seulement ; {@code require = 0} : si TaCZ change cette méthode, rien ne plante
 * (le gel revient).
 */
@Mixin(value = CommonNetworkCache.class, remap = false)
public abstract class TaczListesConnexionMixin {
   @Shadow
   protected abstract void resolveAttachmentTags(Map<ResourceLocation, String> data);

   @Inject(method = "fromNetwork(Lcom/tacz/guns/resource/network/DataType;Ljava/util/Map;)V", at = @At("HEAD"),
           cancellable = true, require = 0)
   private void heraliz$listesUneSeuleFois(DataType type, Map<ResourceLocation, String> data, CallbackInfo ci) {
      if (type != DataType.ATTACHMENT_TAGS) return;
      ci.cancel();
      try {
         this.resolveAttachmentTags(data);
      } catch (JsonParseException | IllegalArgumentException ex) {
         GunMod.LOGGER.warn("Failed to parse data from network for {}", type, ex);
      }
   }
}
