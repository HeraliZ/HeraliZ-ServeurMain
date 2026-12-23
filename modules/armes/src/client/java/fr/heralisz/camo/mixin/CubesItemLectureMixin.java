package fr.heralisz.camo.mixin;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.tacz.guns.client.resource.pojo.model.CubesItem;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Lecture des modèles 3D de TaCZ (armes, accessoires, douilles) : TaCZ fabrique un lecteur JSON neuf pour CHAQUE cube du
 * modèle, et un deuxième pour chaque cube à UV par face ; c'est l'essentiel du temps de lecture. Ces deux lecteurs sont
 * gardés : mêmes réglages, donc mêmes modèles (comparés un par un sur les 477 fichiers du serveur), lus 3,6 fois plus vite.
 * Une arme jamais vue se lit parfois sur le fil d'affichage : l'à-coup passe d'environ 15 à 5 ms (les plus lourdes, de 89 à
 * 38 ms). Un lecteur Gson peut servir à plusieurs fils en même temps (TaCZ lit aussi en fond).
 */
@Mixin(value = CubesItem.Deserializer.class, remap = false)
public abstract class CubesItemLectureMixin {
   @Unique
   private static final Gson HERALISZ$CUBE = new GsonBuilder().excludeFieldsWithoutExposeAnnotation().create();
   @Unique
   private static final Gson HERALISZ$FACES = new Gson();

   @Redirect(method = "deserialize(Lcom/google/gson/JsonElement;Ljava/lang/reflect/Type;Lcom/google/gson/JsonDeserializationContext;)Lcom/tacz/guns/client/resource/pojo/model/CubesItem;",
      at = @At(value = "INVOKE", target = "Lcom/google/gson/GsonBuilder;create()Lcom/google/gson/Gson;"))
   private Gson heralisz$lecteurCube(GsonBuilder reglages) {
      return HERALISZ$CUBE;
   }

   @Redirect(method = "deserialize(Lcom/google/gson/JsonElement;Ljava/lang/reflect/Type;Lcom/google/gson/JsonDeserializationContext;)Lcom/tacz/guns/client/resource/pojo/model/CubesItem;",
      at = @At(value = "NEW", target = "()Lcom/google/gson/Gson;"))
   private Gson heralisz$lecteurFaces() {
      return HERALISZ$FACES;
   }
}
