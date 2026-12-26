package fr.heralisz.camo.mixin;

import com.tacz.guns.client.model.IFunctionalRenderer;
import com.tacz.guns.client.model.bedrock.BedrockModel;
import fr.heralisz.camo.client.maillage.Maillages;
import java.util.List;
import javax.annotation.Nullable;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;

/** Chaque modèle TaCZ garde son maillage ({@link Maillages}) : il s'en va avec lui (rechargement des ressources). */
@Mixin(value = BedrockModel.class, remap = false)
public abstract class BedrockModelMaillageMixin implements Maillages.Porteur {
   @Shadow
   private List<IFunctionalRenderer> delegateRenderers;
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

   @Override
   public int heralisz$delegues() {
      return this.delegateRenderers.size();
   }

   @Override
   public void heralisz$oublierDelegues(int gardes) {
      while (this.delegateRenderers.size() > gardes) this.delegateRenderers.remove(this.delegateRenderers.size() - 1);
   }
}
