package fr.heraliz.armory.mixin.client;

import com.mojang.blaze3d.vertex.PoseStack;
import fr.heraliz.armory.client.SetArmorLayer;
import fr.heraliz.armory.item.SetArmorItem;
import net.minecraft.client.model.HumanoidModel;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.entity.layers.HumanoidArmorLayer;
import net.minecraft.world.entity.EquipmentSlot;
import net.minecraft.world.entity.LivingEntity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Nos pieces sont dessinees par {@link SetArmorLayer} : la couche d'armure de Minecraft les parcourait quand meme, avec un modele vide (nom d'image
 * fabrique et cherche, etat de la carte graphique change pour rien, quatre fois par joueur et par image). Facultatif : absent, rien ne change a l'ecran.
 */
@Mixin(value = HumanoidArmorLayer.class, remap = false)
public abstract class CoucheArmureMixin {
    @Inject(method = {"renderArmorPiece", "m_117118_"}, at = @At("HEAD"), cancellable = true, remap = false, require = 0)
    private void heraliz$dejaDessinee(PoseStack pose, MultiBufferSource buffers, LivingEntity entity, EquipmentSlot slot, int light, HumanoidModel<?> model,
                                      CallbackInfo ci) {
        if (SetArmorLayer.seule && entity.getItemBySlot(slot).getItem() instanceof SetArmorItem && SetArmorLayer.handles(entity)) ci.cancel();
    }
}
