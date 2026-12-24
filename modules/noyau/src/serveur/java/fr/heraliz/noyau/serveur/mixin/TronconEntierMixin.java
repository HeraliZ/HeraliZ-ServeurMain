package fr.heraliz.noyau.serveur.mixin;

import fr.heraliz.noyau.serveur.perf.EcritureTroncons;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.storage.RegionFile;
import net.minecraft.world.level.chunk.storage.RegionFileStorage;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

import java.io.DataOutput;
import java.io.DataOutputStream;
import java.io.IOException;

/**
 * Un tronçon n'est posé sur le disque que complet (24/12) : voir {@link EcritureTroncons}. Écrit en mémoire AVANT d'ouvrir sa
 * place dans le fichier (une erreur ici : rien n'est ouvert, l'ancien tronçon reste), puis recopié d'un coup. Les deux appels
 * sont obligatoires ensemble (un seul des deux = le serveur refuse de démarrer).
 */
@Mixin(RegionFileStorage.class)
public abstract class TronconEntierMixin {
   @Unique
   private EcritureTroncons.Tampon heraliz$pret;

   @Redirect(method = "write", at = @At(value = "INVOKE",
         target = "Lnet/minecraft/world/level/chunk/storage/RegionFile;getChunkDataOutputStream(Lnet/minecraft/world/level/ChunkPos;)Ljava/io/DataOutputStream;"))
   private DataOutputStream heraliz$preparer(RegionFile fichier, ChunkPos place, ChunkPos pos, CompoundTag contenu) throws IOException {
      this.heraliz$pret = EcritureTroncons.preparer(contenu, this.heraliz$pret);
      return fichier.getChunkDataOutputStream(place);
   }

   @Redirect(method = "write", at = @At(value = "INVOKE",
         target = "Lnet/minecraft/nbt/NbtIo;write(Lnet/minecraft/nbt/CompoundTag;Ljava/io/DataOutput;)V"))
   private void heraliz$poser(CompoundTag contenu, DataOutput sortie) throws IOException {
      this.heraliz$pret.verser(sortie);
   }
}
