package fr.heraliz.noyau.serveur.mixin;

import com.mojang.datafixers.util.Either;
import fr.heraliz.noyau.serveur.perf.EcritureTroncons;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.storage.IOWorker;
import org.spongepowered.asm.mixin.Final;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

import java.util.Map;
import java.util.Optional;
import java.util.concurrent.CompletableFuture;
import java.util.function.Supplier;

/**
 * Relire un tronçon qui attend encore son écriture rend une copie, jamais l'objet en cours d'écriture (24/12) : voir
 * {@link EcritureTroncons}. Un tronçon lu sur le disque n'est pas copié. Tout se passe dans la tâche du fil d'écriture, comme
 * la lecture de Minecraft : la liste des attentes n'est jamais regardée d'ailleurs.
 */
@Mixin(IOWorker.class)
public abstract class TronconEnAttenteMixin {
   @Shadow
   @Final
   private Map<ChunkPos, ?> pendingWrites;

   @Shadow
   private <T> CompletableFuture<T> submitTask(Supplier<Either<T, Exception>> tache) {
      throw new AssertionError();
   }

   @Redirect(method = "loadAsync", at = @At(value = "INVOKE",
         target = "Lnet/minecraft/world/level/chunk/storage/IOWorker;submitTask(Ljava/util/function/Supplier;)Ljava/util/concurrent/CompletableFuture;"))
   private CompletableFuture<Optional<CompoundTag>> heraliz$copieDeLAttente(IOWorker fil, Supplier<Either<Optional<CompoundTag>, Exception>> lecture, ChunkPos pos) {
      return this.submitTask(() -> {
         boolean attend = this.pendingWrites.containsKey(pos);
         Either<Optional<CompoundTag>, Exception> lu = lecture.get();
         return attend ? lu.mapLeft(t -> t.map(EcritureTroncons::copier)) : lu;
      });
   }
}
