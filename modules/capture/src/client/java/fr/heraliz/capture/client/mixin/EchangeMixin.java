package fr.heraliz.capture.client.mixin;

import com.mojang.blaze3d.systems.RenderSystem;
import fr.heraliz.capture.client.SansPeinture;
import org.lwjgl.glfw.GLFW;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/** Rien de peint : rien à montrer non plus ({@link SansPeinture}) ; sans carte graphique, recopier l'image dans la fenêtre prend plusieurs millisecondes. */
@Mixin(value = RenderSystem.class, remap = false)
public abstract class EchangeMixin {
    @Redirect(method = "flipFrame", at = @At(value = "INVOKE", target = "Lorg/lwjgl/glfw/GLFW;glfwSwapBuffers(J)V", remap = false), require = 0)
    private static void heraliz$echanger(long fenetre) {
        if (!SansPeinture.actif()) GLFW.glfwSwapBuffers(fenetre);
    }
}
