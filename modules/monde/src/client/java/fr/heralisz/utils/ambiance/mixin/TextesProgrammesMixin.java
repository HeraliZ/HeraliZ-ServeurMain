package fr.heralisz.utils.ambiance.mixin;

import com.mojang.blaze3d.shaders.Program;
import fr.heralisz.utils.ambiance.ProgrammesEntites;
import java.util.List;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyArg;

/** Programmes de Minecraft : leur texte passe par {@link ProgrammesEntites#texte} avant d'être donné à la carte graphique (au chargement seulement). */
@Mixin(Program.class)
public abstract class TextesProgrammesMixin {
    @ModifyArg(method = "compileShaderInternal", index = 1,
            at = @At(value = "INVOKE", target = "Lcom/mojang/blaze3d/platform/GlStateManager;glShaderSource(ILjava/util/List;)V"))
    private static List<String> heraliz$lumiere(List<String> texte) {
        return ProgrammesEntites.texte(texte);
    }
}
