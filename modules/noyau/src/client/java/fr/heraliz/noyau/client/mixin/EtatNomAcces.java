package fr.heraliz.noyau.client.mixin;

import net.minecraft.client.renderer.RenderStateShard;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** Nom d'un type de rendu, sans fabriquer sa description entière ({@code EnvoisGroupes}). */
@Mixin(RenderStateShard.class)
public interface EtatNomAcces {
    @Accessor("name")
    String heraliz$nom();
}
