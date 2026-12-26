package fr.heralisz.utils.mixin;

import fr.heraliz.vehicules.client.JaugesABord;
import net.minecraft.resources.ResourceLocation;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.ywzj.vehicle.client.handler.OverlayHandler;

import java.util.Set;

/**
 * À bord, Limitless Vehicle cache d'un bloc la barre d'objets, le viseur, la vie et la faim ; ici, il laisse les calques de {@link JaugesABord} (24/12). Sa
 * liste n'est lue qu'à bord : rien de plus à pied. remap = false (noms d'ywzj), require = 0 : si ywzj change cette méthode, rien ne plante, les jauges sont
 * cachées comme avant.
 */
@Mixin(value = OverlayHandler.class, remap = false)
public abstract class JaugesABordMixin {
    @Redirect(method = "onRenderOverlay(Lnet/minecraftforge/client/event/RenderGuiOverlayEvent$Pre;)V",
            at = @At(value = "INVOKE", target = "Ljava/util/Set;contains(Ljava/lang/Object;)Z"), require = 0)
    private static boolean heralizVehicules$laisserLesJauges(Set<ResourceLocation> caches, Object calque) {
        return caches.contains(calque) && !JaugesABord.garder((ResourceLocation) calque);
    }
}
