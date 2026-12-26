package fr.heraliz.capture.client.mixin;

import net.minecraft.client.MouseHandler;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.gen.Accessor;

/** Place de la souris lue par Minecraft pour dessiner les écrans : sans fenêtre active (machines de GitHub), GLFW ne la dit pas au jeu (étape « souris »). */
@Mixin(MouseHandler.class)
public interface SourisAcces {
    @Accessor("xpos")
    void heraliz$x(double x);

    @Accessor("ypos")
    void heraliz$y(double y);
}
