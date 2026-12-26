package fr.heralisz.utils.ambiance.mixin;

import fr.heralisz.utils.ambiance.Terrain;
import java.util.HashMap;
import java.util.IdentityHashMap;
import java.util.Map;
import me.jellysquid.mods.sodium.client.gl.device.CommandList;
import me.jellysquid.mods.sodium.client.gl.shader.GlProgram;
import me.jellysquid.mods.sodium.client.render.chunk.ShaderChunkRenderer;
import me.jellysquid.mods.sodium.client.render.chunk.shader.ChunkShaderInterface;
import me.jellysquid.mods.sodium.client.render.chunk.shader.ChunkShaderOptions;
import me.jellysquid.mods.sodium.client.render.chunk.terrain.DefaultTerrainRenderPasses;
import me.jellysquid.mods.sodium.client.render.chunk.terrain.TerrainRenderPass;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Mutable;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Embeddium garde un programme par passe du terrain ; il en garde maintenant deux jeux, le sien et le nôtre ({@link Terrain}), échangés d'une image à l'autre
 * selon les interrupteurs. Facultatif (config sans « required ») : s'il ne s'applique pas, le terrain garde le dessin d'Embeddium.
 */
@Mixin(value = ShaderChunkRenderer.class, remap = false)
public abstract class ProgrammesTerrainMixin {
    @Shadow
    @Final
    @Mutable
    private Map<ChunkShaderOptions, GlProgram<ChunkShaderInterface>> programs;
    @Shadow
    protected GlProgram<ChunkShaderInterface> activeProgram;
    /** L'autre jeu : le nôtre quand Embeddium se sert du sien, et inversement. */
    @Unique
    private Map<ChunkShaderOptions, GlProgram<ChunkShaderInterface>> heraliz$autres = new HashMap<>();
    @Unique
    private final Map<GlProgram<ChunkShaderInterface>, Terrain.Reglages> heraliz$reglages = new IdentityHashMap<>();
    @Unique
    private boolean heraliz$nous;

    @Inject(method = "compileProgram", at = @At("HEAD"), remap = false)
    private void heraliz$choisir(ChunkShaderOptions options, CallbackInfoReturnable<GlProgram<ChunkShaderInterface>> cir) {
        boolean voulu = Terrain.actif();
        if (voulu != this.heraliz$nous) {
            Map<ChunkShaderOptions, GlProgram<ChunkShaderInterface>> m = this.programs;
            this.programs = this.heraliz$autres;
            this.heraliz$autres = m;
            this.heraliz$nous = voulu;
        }
        Terrain.fabrication(voulu, options.pass() == DefaultTerrainRenderPasses.TRANSLUCENT);
    }

    @Inject(method = "compileProgram", at = @At("RETURN"), remap = false)
    private void heraliz$fini(ChunkShaderOptions options, CallbackInfoReturnable<GlProgram<ChunkShaderInterface>> cir) {
        Terrain.fabrication(false, false);
    }

    @Inject(method = "begin", at = @At("TAIL"), remap = false)
    private void heraliz$regler(TerrainRenderPass passe, CallbackInfo ci) {
        if (!this.heraliz$nous) return;
        Terrain.Reglages r = this.heraliz$reglages.get(this.activeProgram);
        if (r == null) this.heraliz$reglages.put(this.activeProgram, r = new Terrain.Reglages(this.activeProgram.handle()));
        r.poser();
    }

    @Inject(method = "delete", at = @At("HEAD"), remap = false)
    private void heraliz$supprimer(CommandList l, CallbackInfo ci) {
        this.heraliz$autres.values().forEach(GlProgram::delete);
        this.heraliz$autres.clear();
        this.heraliz$reglages.clear();
    }
}
