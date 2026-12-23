package fr.heraliz.noyau.serveur.allege;

import fr.heraliz.noyau.NoyauConfig;
import fr.heraliz.noyau.serveur.perf.Allege;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.ai.village.poi.PoiManager;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.chunk.ChunkStatus;
import net.minecraft.world.level.chunk.ProtoChunk;
import net.minecraft.world.level.chunk.storage.ChunkSerializer;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Inject;
import org.spongepowered.asm.mixin.injection.callback.CallbackInfoReturnable;

/**
 * Tronçon relu du disque et jamais changé : pas réécrit (23/12, audit avant l'ouverture). En remettant ce qu'il vient de lire
 * (état, lumière, structures), {@code ChunkSerializer.read} marque lui-même le tronçon « à écrire ». Tout le bord de la zone de
 * chaque joueur (11 rangées autour des tronçons visibles) repart donc sur le disque à l'identique, à chaque passage : 452
 * tronçons sur 501 écrits pour un aller-retour de 3 × 3 tronçons dans un serveur de Minecraft seul ; au banc du 23/12, 12,5 % du
 * tick (3,4 ms) pour les écritures de tronçons.
 * <p>
 * Ici, la marque est retirée à la fin de la lecture : ce qui est en mémoire est ce qui est sur le disque. Tout vrai changement
 * qui suit (lumière, étape de création) marque le tronçon comme avant. Gardés tels quels : la demande de Minecraft « à
 * réécrire » ({@code shouldSave}), et un tronçon qui n'a pas encore sa lumière : ses voisins y posent encore leurs arbres, sans
 * le marquer ({@code ProtoChunk.setBlockState}) ; sans la marque de la lecture, des arbres coupés au bord. La lumière attend que
 * les huit voisins aient fini. Un tronçon d'une ancienne version du jeu est converti à chaque lecture tant qu'il n'a pas changé
 * (rien de perdu). Les tronçons complets restent marqués une fois par l'étape de la lumière.
 * </p>
 * Fil du serveur. Réglage {@code [perf] troncons_intacts} ; cible absente (require = 0) : comme Minecraft.
 */
@Mixin(ChunkSerializer.class)
public abstract class TronconIntactMixin {
   @Inject(method = "read(Lnet/minecraft/server/level/ServerLevel;Lnet/minecraft/world/entity/ai/village/poi/PoiManager;Lnet/minecraft/world/level/ChunkPos;Lnet/minecraft/nbt/CompoundTag;)Lnet/minecraft/world/level/chunk/ProtoChunk;",
         at = @At("RETURN"))
   private static void heraliz$pasAReecrire(ServerLevel niveau, PoiManager poi, ChunkPos pos, CompoundTag lu, CallbackInfoReturnable<ProtoChunk> cir) {
      ProtoChunk troncon = cir.getReturnValue();
      if (!NoyauConfig.tronconsIntacts || troncon == null || !troncon.isUnsaved() || lu.getBoolean("shouldSave")
            || !troncon.getStatus().isOrAfter(ChunkStatus.LIGHT)) {
         return;
      }
      troncon.setUnsaved(false);
      Allege.tronconsIntacts++;
   }
}
