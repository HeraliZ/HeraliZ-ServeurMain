package fr.heraliz.noyau.client.mixin;

import com.mojang.blaze3d.vertex.BufferBuilder;
import java.util.Map;
import net.minecraft.client.renderer.MultiBufferSource;
import net.minecraft.client.renderer.RenderType;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** Rendus à qui Minecraft garde un tampon à eux ({@code EnvoisGroupes}). */
@Mixin(MultiBufferSource.BufferSource.class)
public interface TamponsAcces {
    @Accessor("fixedBuffers")
    Map<RenderType, BufferBuilder> heraliz$gardes();
}
