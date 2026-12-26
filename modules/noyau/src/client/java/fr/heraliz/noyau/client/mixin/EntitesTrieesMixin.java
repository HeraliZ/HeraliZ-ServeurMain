package fr.heraliz.noyau.client.mixin;

import fr.heraliz.noyau.client.EntitesTriees;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.client.renderer.LevelRenderer;
import net.minecraft.world.entity.Entity;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Voir {@link EntitesTriees}. Facultatif : absent, Minecraft garde son ordre. */
@Mixin(LevelRenderer.class)
public abstract class EntitesTrieesMixin {
    @Redirect(method = "renderLevel", at = @At(value = "INVOKE", target = "Lnet/minecraft/client/multiplayer/ClientLevel;entitiesForRendering()Ljava/lang/Iterable;"),
            require = 0)
    private Iterable<Entity> heraliz$plusProchesDAbord(ClientLevel monde) {
        return EntitesTriees.de(monde);
    }
}
