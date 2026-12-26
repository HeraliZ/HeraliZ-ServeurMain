package fr.heralisz.utils.deco.ancien;

import fr.heralisz.utils.deco.CorpsAncien;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.NbtUtils;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

/** État de bloc lu seul (structure enregistrée, arène, bloc gardé par une entité) : même conversion ({@link CorpsAncien}). */
@Mixin(NbtUtils.class)
public abstract class CorpsEtatMixin {
    @ModifyVariable(method = "readBlockState", at = @At("HEAD"), argsOnly = true)
    private static CompoundTag heraliz$corpsAncien(CompoundTag etat) {
        CorpsAncien.etat(etat);
        return etat;
    }
}
