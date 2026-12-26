package fr.heralisz.camo.mixin;

import net.minecraft.client.renderer.RenderType;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** Rendu dont Minecraft trie les faces avant l'envoi (transparence) : pas pour les armes gardées dans la carte graphique. */
@Mixin(RenderType.class)
public interface RenderTypeAccessor {
   @Accessor("sortOnUpload")
   boolean heralisz$trie();
}
