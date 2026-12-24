package fr.heralisz.utils.deco.ancien;

import fr.heralisz.utils.deco.CorpsAncien;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.level.chunk.storage.ChunkSerializer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

/**
 * Tronçon lu sur le disque : ses corps de décor à l'ancienne écriture sont convertis avant que Minecraft le décode
 * ({@link CorpsAncien}). Obligatoire : sans lui, une ancienne carte perdrait ses formes sans rien dire.
 */
@Mixin(ChunkSerializer.class)
public abstract class CorpsTronconMixin {
    @ModifyVariable(method = "read", at = @At("HEAD"), argsOnly = true)
    private static CompoundTag heraliz$corpsAncien(CompoundTag troncon) {
        CorpsAncien.troncon(troncon);
        return troncon;
    }
}
