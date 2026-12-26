package fr.heraliz.noyau.client.mixin;

import net.minecraft.client.multiplayer.MultiPlayerGameMode;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.ModifyVariable;

/**
 * Clic droit sur un meuble de plusieurs blocs (caisses, machines du casino, conteneurs de loot, recycleur) : chaque bloc du meuble porte le contour du
 * meuble entier, donc le point visé peut tomber à plus d'un bloc du centre du bloc annoncé. Le serveur de Minecraft refuse ce clic en silence
 * (« Rejecting UseItemOnPacket », vu le 24/12 : une caisse du spawn ne s'ouvrait pas quand on visait son pied). Le point est ramené au bord permis ; un clic
 * ordinaire n'est pas touché. Un petit calcul par clic. Facultatif : sans lui, comme Minecraft.
 */
@Mixin(MultiPlayerGameMode.class)
public abstract class ClicGrosBlocMixin {
    @ModifyVariable(method = "useItemOn", at = @At("HEAD"), argsOnly = true, require = 0)
    private BlockHitResult heraliz$pointPermis(BlockHitResult clic) {
        BlockPos b = clic.getBlockPos();
        Vec3 p = clic.getLocation();
        double x = permis(p.x, b.getX()), y = permis(p.y, b.getY()), z = permis(p.z, b.getZ());
        return x == p.x && y == p.y && z == p.z ? clic : new BlockHitResult(new Vec3(x, y, z), clic.getDirection(), b, clic.isInside());
    }

    /** Le serveur accepte un point à moins d'un bloc du centre du bloc, sur chaque axe (le paquet le transporte en nombre à virgule simple). */
    private static double permis(double v, int bloc) {
        return Mth.clamp(v, bloc - 0.499, bloc + 1.499);
    }
}
