package net.minecraft.world.level.chunk.storage;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.world.level.ChunkPos;

import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Optional;
import java.util.concurrent.*;

/** Un tronçon enregistré puis redemandé aussitôt, des milliers de fois : écritures ratées et tronçons illisibles sur le disque. */
public class Essai {
   static CompoundTag troncon(int g, int coffres) {
      CompoundTag t = new CompoundTag();
      for (String k : new String[]{"DataVersion", "xPos", "zPos", "yPos", "LastUpdate", "InhabitedTime"}) t.putInt(k, g);
      t.putString("Status", "minecraft:full");
      ListTag l = new ListTag();
      for (int i = 0; i < coffres; i++) {
         CompoundTag b = new CompoundTag(); b.putString("id", "minecraft:chest"); b.putInt("x", i);
         ListTag o = new ListTag();
         for (int k = 0; k < 27; k++) { CompoundTag c = new CompoundTag(); c.putString("id", "minecraft:written_book"); c.putByte("Count", (byte) 1); c.putString("texte", "objet " + g + " " + i + " " + k); o.add(c); }
         b.put("Items", o); l.add(b);
      }
      t.put("block_entities", l);
      ListTag s = new ListTag();
      for (int i = 0; i < 24; i++) { CompoundTag c = new CompoundTag(); c.putByte("Y", (byte) i); c.putByteArray("BlockLight", new byte[2048]); c.putLongArray("data", new long[256]); s.add(c); }
      t.put("sections", s);
      for (String k : new String[]{"block_ticks", "fluid_ticks", "PostProcessing"}) t.put(k, new ListTag());
      for (String k : new String[]{"structures", "Heightmaps", "ForgeCaps", "ChunkBukkitValues"}) t.put(k, new CompoundTag());
      return t;
   }

   public static void main(String[] a) throws Exception {
      int n = Integer.parseInt(a[0]);
      Path d = Files.createTempDirectory("carte");
      IOWorker w = new IOWorker(d, false, "essai");
      ExecutorService fond = Executors.newFixedThreadPool(2);
      int rates = 0, illisibles = 0, faux = 0, relusFaux = 0;
      long debut = System.nanoTime();
      for (int i = 0; i < n; i++) {
         ChunkPos p = new ChunkPos(i % 256, i / 256 % 256);
         CompoundTag t = troncon(i, 40), attendu = t.copy();
         CompletableFuture<Void> ecrit = w.store(p, t);
         // comme ChunkMap.readChunk : la relecture est convertie sur un fil de fond (repère posé puis retiré)
         CompletableFuture<Boolean> relu = w.loadAsync(p).thenApplyAsync((Optional<CompoundTag> o) -> {
            CompoundTag c = o.orElseThrow(), repere = new CompoundTag();
            repere.putString("dimension", "minecraft:overworld");
            c.put("__context", repere);
            c.remove("__context");
            return c.equals(attendu);
         }, fond);
         try { ecrit.get(20, TimeUnit.SECONDS); } catch (ExecutionException ex) { rates++; }
         try { if (!relu.get(20, TimeUnit.SECONDS)) relusFaux++; } catch (ExecutionException ex) { relusFaux++; }
         try {
            Optional<CompoundTag> disque = w.loadAsync(p).get(20, TimeUnit.SECONDS);   // plus rien en attente : lu sur le disque
            if (disque.isEmpty() || !disque.get().equals(attendu)) faux++;
         } catch (ExecutionException ex) { illisibles++; }
      }
      System.out.printf("%d tronçons : %d écritures ratées, %d illisibles sur le disque, %d différents sur le disque, %d relectures fausses (%.1f s)%n", n, rates, illisibles, faux, relusFaux, (System.nanoTime() - debut) / 1e9);
      fond.shutdownNow();
      w.close();
      System.exit(0);
   }
}
