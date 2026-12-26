package fr.heralisz.utils.ambiance.mixin;

import fr.heralisz.utils.ambiance.Caches;
import me.jellysquid.mods.sodium.client.render.chunk.RenderSection;
import me.jellysquid.mods.sodium.client.render.chunk.lists.VisibleChunkCollector;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.Redirect;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/**
 * Un morceau caché derrière des murs n'entre pas dans la liste de dessin ({@link Caches}). Le parcours d'Embeddium, les morceaux à construire et ce qu'il dit visible aux
 * joueurs et aux zombies ne changent pas. Un morceau qui porte des blocs animés (coffres, panneaux) garde sa place : eux peuvent dépasser de beaucoup.
 */
@Mixin(value = VisibleChunkCollector.class, remap = false)
public abstract class ListeMorceauxMixin {
    @Inject(method = "<init>", at = @At("RETURN"), remap = false)
    private void heraliz$nouvelle(int image, CallbackInfo ci) {
        Caches.nouvelleListe();
    }

    @Redirect(method = "visit", remap = false, at = @At(value = "INVOKE", remap = false, target = "Lme/jellysquid/mods/sodium/client/render/chunk/RenderSection;getFlags()I"))
    private int heraliz$cacher(RenderSection s) {
        int f = s.getFlags();
        return f != 0 && (f & 2) == 0 && Caches.cache(s.getChunkX(), s.getChunkY(), s.getChunkZ()) ? 0 : f;
    }
}
