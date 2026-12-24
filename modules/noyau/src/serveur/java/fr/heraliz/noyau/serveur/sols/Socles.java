package fr.heraliz.noyau.serveur.sols;

import fr.heraliz.noyau.api.Sols;
import fr.heraliz.noyau.api.Troncons;
import it.unimi.dsi.fastutil.longs.Long2ObjectMap;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import it.unimi.dsi.fastutil.objects.ObjectIterator;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.NbtUtils;
import net.minecraft.nbt.Tag;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.saveddata.SavedData;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;

/**
 * Socle d'un objet posé pour un temps sur une couche de sol (24/12, nouvelle île : {@link Sols#combler}) : un coffre d'épave,
 * une caisse parachutée ou un drapeau se pose sur la case entière et flottait jusqu'à 7/8 de bloc au-dessus d'une pente. La
 * couche dessous devient pleine le temps qu'il est là, puis redevient ce qu'elle était : l'état d'avant est gardé par monde
 * ({@code data/heraliz_socles.dat}), relu après un redémarrage.
 * <p>Relevé toutes les {@link #PERIODE} ticks, seulement s'il y a des socles et dans des tronçons complets : quelques blocs
 * lus, rien d'autre. Personne n'a à prévenir quand l'objet s'en va (ouvert, cassé, expiré, effacé par le staff).
 */
public final class Socles extends SavedData {
   private static final String FICHIER = "heraliz_socles";
   private static final int PERIODE = 100;

   private final Long2ObjectOpenHashMap<BlockState> avant = new Long2ObjectOpenHashMap<>();

   public static void enregistrer() {
      Sols.brancher(Socles::combler);
      MinecraftForge.EVENT_BUS.addListener((TickEvent.LevelTickEvent e) -> {
         if (e.phase == TickEvent.Phase.END && e.level instanceof ServerLevel l && l.getGameTime() % PERIODE == 0) {
            de(l).rendre(l);
         }
      });
   }

   private static Socles de(ServerLevel l) {
      return l.getDataStorage().computeIfAbsent(Socles::lire, Socles::new, FICHIER);
   }

   private static void combler(ServerLevel l, BlockPos sous) {
      if (!Troncons.charge(l, sous)) {
         return;
      }
      BlockState s = l.getBlockState(sous), plein = Sols.pleine(s);
      if (plein == s) {
         return;
      }
      Socles d = de(l);
      d.avant.put(sous.asLong(), s);
      d.setDirty();
      l.setBlock(sous, plein, Block.UPDATE_ALL);
   }

   /** Les couches dont l'objet est parti (rien au-dessus) reprennent leur niveau. */
   private void rendre(ServerLevel l) {
      if (avant.isEmpty()) {
         return;
      }
      for (ObjectIterator<Long2ObjectMap.Entry<BlockState>> it = avant.long2ObjectEntrySet().iterator(); it.hasNext(); ) {
         Long2ObjectMap.Entry<BlockState> e = it.next();
         BlockPos p = BlockPos.of(e.getLongKey());
         if (!Troncons.charge(l, p)) {
            continue;
         }
         BlockState dessus = l.getBlockState(p.above());
         if (!dessus.isAir() && !dessus.canBeReplaced()) {
            continue;
         }
         if (l.getBlockState(p) == Sols.pleine(e.getValue())) {   // changé entre-temps (staff) : laissé tel quel
            l.setBlock(p, e.getValue(), Block.UPDATE_ALL);
         }
         it.remove();
         setDirty();
      }
   }

   private static Socles lire(CompoundTag t) {
      Socles d = new Socles();
      for (Tag e : t.getList("Socles", Tag.TAG_COMPOUND)) {
         CompoundTag c = (CompoundTag) e;
         BlockState s = NbtUtils.readBlockState(BuiltInRegistries.BLOCK.asLookup(), c.getCompound("Etat"));
         if (!s.isAir()) {
            d.avant.put(c.getLong("Pos"), s);
         }
      }
      return d;
   }

   @Override
   public CompoundTag save(CompoundTag t) {
      ListTag l = new ListTag();
      for (Long2ObjectMap.Entry<BlockState> e : avant.long2ObjectEntrySet()) {
         CompoundTag c = new CompoundTag();
         c.putLong("Pos", e.getLongKey());
         c.put("Etat", NbtUtils.writeBlockState(e.getValue()));
         l.add(c);
      }
      t.put("Socles", l);
      return t;
   }
}
