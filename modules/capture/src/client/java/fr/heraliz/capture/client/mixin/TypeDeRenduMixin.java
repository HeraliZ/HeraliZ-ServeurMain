package fr.heraliz.capture.client.mixin;

import com.mojang.blaze3d.vertex.BufferBuilder;
import com.mojang.blaze3d.vertex.VertexSorting;
import fr.heraliz.capture.client.Envois;
import net.minecraft.client.renderer.RenderType;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

/** Dit à quel type de rendu (donc à quelle image) appartient chaque envoi ({@link Envois}). */
@Mixin(RenderType.class)
public abstract class TypeDeRenduMixin {
    @Inject(method = "end", at = @At("HEAD"))
    private void heraliz$avant(BufferBuilder tampon, VertexSorting tri, CallbackInfo ci) {
        Envois.type(this);
    }

    @Inject(method = "end", at = @At("RETURN"))
    private void heraliz$apres(BufferBuilder tampon, VertexSorting tri, CallbackInfo ci) {
        Envois.type(null);
    }
}
