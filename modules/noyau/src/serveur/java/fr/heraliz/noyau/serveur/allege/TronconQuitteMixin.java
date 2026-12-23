package fr.heraliz.noyau.serveur.allege;

import com.mojang.datafixers.util.Either;
import fr.heraliz.noyau.NoyauConfig;
import fr.heraliz.noyau.serveur.perf.Allege;
import net.minecraft.server.level.ChunkHolder;
import net.minecraft.server.level.ChunkLevel;
import net.minecraft.server.level.ChunkMap;
import net.minecraft.server.level.FullChunkStatus;
import net.minecraft.world.level.chunk.LevelChunk;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Shadow;
import org.spongepowered.asm.mixin.Unique;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfo;

import java.util.concurrent.CompletableFuture;
import java.util.concurrent.Executor;

/**
 * Tronçon quitté par les joueurs sans avoir changé : pas réécrit (23/12, audit avant l'ouverture ; voir
 * {@link TronconIntactMixin}). Quand un tronçon n'est plus « complet » (un joueur avance de 16 blocs, la rangée du bout de sa
 * vue le perd : 13 tronçons avec une vue de 4, 21 avec une vue de 8), Mohist le marque toujours « à écrire », au cas où ses
 * tics en attente (eau, redstone, pousse) auraient changé. Un joueur qui va et vient dans sa parcelle du tutoriel faisait donc
 * réécrire sans fin les mêmes tronçons, sans aucun chargement visible.
 * <p>
 * Ici, la marque de ce seul passage est retirée si le tronçon ne l'avait pas avant, n'a aucun tic en attente et ne contient que
 * du terrain. Avec un tic en attente, un bloc-entité (coffre, machine, pièce de base... : même s'il oubliait de se dire changé,
 * il reste enregistré ici) ou déjà marqué par un vrai changement : comme Mohist.
 * </p>
 * Fil du serveur. Réglage {@code [perf] troncons_intacts} ; cible absente (require = 0) : comme Mohist.
 */
@Mixin(ChunkHolder.class)
public abstract class TronconQuitteMixin {
   @Shadow
   private int oldTicketLevel;
   @Shadow
   private int ticketLevel;

   @Shadow
   public abstract CompletableFuture<Either<LevelChunk, ChunkHolder.ChunkLoadingFailure>> getFullChunkFuture();

   /** Tronçon pas marqué au début du passage en cours (fil du serveur ; vidé à la fin : jamais gardé en mémoire). */
   @Unique
   private static LevelChunk heraliz$intact;

   @Inject(method = "updateFutures", at = @At("HEAD"))
   private void heraliz$avant(ChunkMap carte, Executor fil, CallbackInfo ci) {
      heraliz$intact = null;
      if (!NoyauConfig.tronconsIntacts || !heraliz$complet(this.oldTicketLevel) || heraliz$complet(this.ticketLevel)) {
         return;
      }
      CompletableFuture<Either<LevelChunk, ChunkHolder.ChunkLoadingFailure>> demande = this.getFullChunkFuture();
      if (demande.isCompletedExceptionally()) {
         return;   // lecture ratée : Minecraft s'en occupe, getNow lèverait l'erreur ici
      }
      Either<LevelChunk, ChunkHolder.ChunkLoadingFailure> pret = demande.getNow(null);
      LevelChunk troncon = pret == null ? null : pret.left().orElse(null);
      if (troncon != null && !troncon.isUnsaved()) {
         heraliz$intact = troncon;
      }
   }

   @Inject(method = "updateFutures", at = @At("RETURN"))
   private void heraliz$apres(ChunkMap carte, Executor fil, CallbackInfo ci) {
      LevelChunk troncon = heraliz$intact;
      heraliz$intact = null;
      if (troncon != null && troncon.isUnsaved() && troncon.getBlockEntities().isEmpty()
            && troncon.getBlockTicks().count() == 0 && troncon.getFluidTicks().count() == 0) {
         troncon.setUnsaved(false);
         Allege.tronconsIntacts++;
      }
   }

   @Unique
   private static boolean heraliz$complet(int niveau) {
      return ChunkLevel.fullStatus(niveau).isOrAfter(FullChunkStatus.FULL);
   }
}
