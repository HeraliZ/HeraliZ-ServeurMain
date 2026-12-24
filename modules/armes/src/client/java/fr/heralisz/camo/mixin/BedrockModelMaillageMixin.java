package fr.heralisz.camo.mixin;

import com.tacz.guns.client.model.bedrock.BedrockModel;
import fr.heralisz.camo.client.maillage.Maillages;
import javax.annotation.Nullable;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;

/** Chaque modèle TaCZ garde son maillage ({@link Maillages}) : il s'en va avec lui (rechargement des ressources). */
@Mixin(value = BedrockModel.class, remap = false)
public abstract class BedrockModelMaillageMixin implements Maillages.Porteur {
   @Unique
   @Nullable
   private Maillages.Suivi heralisz$suivi;

   @Override
   @Nullable
   public Maillages.Suivi heralisz$suivi() {
      return this.heralisz$suivi;
   }

   @Override
   public void heralisz$suivre(@Nullable Maillages.Suivi suivi) {
      this.heralisz$suivi = suivi;
   }
}
