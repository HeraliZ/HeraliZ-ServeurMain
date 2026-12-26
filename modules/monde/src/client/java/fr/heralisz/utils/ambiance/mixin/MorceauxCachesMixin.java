package fr.heralisz.utils.ambiance.mixin;

import fr.heralisz.utils.ambiance.Caches;
import fr.heralisz.utils.ambiance.MasqueMorceau;
import me.jellysquid.mods.sodium.client.gl.device.CommandList;
import me.jellysquid.mods.sodium.client.render.chunk.RenderSection;
import me.jellysquid.mods.sodium.client.render.chunk.RenderSectionManager;
import me.jellysquid.mods.sodium.client.render.chunk.data.BuiltSectionInfo;
import net.minecraft.client.multiplayer.ClientLevel;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Le dessin d'un morceau de carte vient de changer, ou le morceau est retiré : ses cubes pleins aussi ({@link Caches}). */
@Mixin(value = RenderSectionManager.class, remap = false)
public abstract class MorceauxCachesMixin {
    @Inject(method = "<init>", at = @At("RETURN"), remap = false)
    private void heraliz$nouveau(ClientLevel monde, int distance, CommandList commandes, CallbackInfo ci) {
        Caches.vider();
    }

    @Inject(method = "updateSectionInfo", at = @At("HEAD"), remap = false)
    private void heraliz$changer(RenderSection s, BuiltSectionInfo fiche, CallbackInfo ci) {
        Caches.morceau(s.getChunkX(), s.getChunkY(), s.getChunkZ(), (Object) fiche instanceof MasqueMorceau m ? m.heraliz$masque() : null);
    }
}
