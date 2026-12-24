package fr.heralisz.camo.client;

import com.tacz.guns.client.model.bedrock.BedrockModel;
import fr.heralisz.camo.HeraliszCamo;
import fr.heralisz.camo.knife.KnifeFinish;
import fr.heralisz.camo.knife.KnifeType;
import fr.heralisz.tactical.api.client.HeraliszTacticalClientAPI;
import fr.heralisz.tactical.api.client.MeleeRenderHooks;
import fr.heralisz.tactical.client.resource.display.MeleeDisplayInstance;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.event.lifecycle.FMLClientSetupEvent;

import java.util.Set;

/**
 * Skins animés (shader) des armes de mêlée HeralisZ Tactical : une arme « heralisz_melee:&lt;arme&gt;__&lt;finition&gt; »
 * est dessinée avec la finition sur la lame (rôles des pièces : KnifeType), le manche garde sa texture.
 */
@Mod.EventBusSubscriber(modid = HeraliszCamo.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class MeleeCamo {
   private static final String NAMESPACE = "heralisz_melee";
   /** Kukri et Katana sans skin : la texture porte l'éclat du métal, dessiné par {@link AcierOrigine} quand le joueur a l'arme en main. */
   private static final Set<String> LAMES_NUES = Set.of(NAMESPACE + ":kukri", NAMESPACE + ":katana");

   private MeleeCamo() {
   }

   @SubscribeEvent
   public static void onClientSetup(FMLClientSetupEvent event) {
      MeleeRenderHooks.set((stack, model, texture, original, enMain) -> {
         Skin skin = of(stack);
         if (skin == null) {
            return enMain && nue(stack) ? AcierOrigine.rendu(texture, original) : original;
         }
         if (CamoShaders.get(skin.finish.shaderId) == null) {
            return original;
         }
         PosMap map = PosMapCache.get(model, skin.knife);
         // apparition des armes à feu, lue par le shader au dessin : sinon la lame reprenait celle de la dernière arme TaCZ
         // dessinée (bandes d'hologramme sur une partie de la lame)
         CamoFx.pendingReveal = -1;
         return map == null ? original
            : CamoRenderType.get(texture, map.glId, skin.finish.shaderId, 15 | ((skin.knife.ordinal() + 1) << 4));
      });
   }

   /**
    * Préchauffage (PrechauffageCamo) : demande la carte de la lame d'une arme de mêlée skinnée, sur le modèle que dessine
    * MeleeItemRenderer (celui de son affichage). Vrai si une demande est partie.
    */
   static boolean prechauffer(ItemStack stack) {
      Skin skin = of(stack);
      if (skin == null || CamoShaders.get(skin.finish.shaderId) == null) {
         return false;
      }
      BedrockModel model = HeraliszTacticalClientAPI.getMeleeDisplay(stack).map(MeleeDisplayInstance::getModel).orElse(null);
      return model != null && PosMapCache.prechauffer(model, skin.knife, null);
   }

   private static boolean nue(ItemStack stack) {
      CompoundTag tag = stack.getTag();
      return tag != null && LAMES_NUES.contains(tag.getString("MeleeWeaponId"));
   }

   private record Skin(KnifeType knife, KnifeFinish finish) {}

   private static Skin of(ItemStack stack) {
      CompoundTag tag = stack.getTag();
      if (tag == null || !tag.contains("MeleeWeaponId", 8)) {
         return null;
      }
      ResourceLocation id = ResourceLocation.tryParse(tag.getString("MeleeWeaponId"));
      if (id == null || !NAMESPACE.equals(id.getNamespace())) {
         return null;
      }
      // HeraliZ (opti) : indexOf au lieu de split("__") (séparateur de 2 lettres : une expression régulière compilée à
      // chaque appel, c'est-à-dire à chaque image pour chaque arme skinnée dessinée) ; même découpage
      String chemin = id.getPath();
      int sep = chemin.indexOf("__");
      if (sep < 0) {
         return null;
      }
      KnifeType knife = KnifeType.byId(chemin.substring(0, sep));
      KnifeFinish finish = KnifeFinish.byId(chemin.substring(sep + 2));
      return knife == null || finish == null ? null : new Skin(knife, finish);
   }
}
