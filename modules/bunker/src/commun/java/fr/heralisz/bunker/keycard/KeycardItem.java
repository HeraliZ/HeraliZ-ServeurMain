package fr.heralisz.bunker.keycard;

import net.minecraft.sounds.SoundSource;
import net.minecraft.sounds.SoundEvents;
import fr.heralisz.bunker.salle.SallesPont;
import net.minecraft.ChatFormatting;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.InteractionResult;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.context.UseOnContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;

import javax.annotation.Nullable;
import java.util.List;

/**
 * Carte d'accès. Clic droit sur un lecteur = on glisse la carte (cinématique) ; le lecteur décide. Les passages réussis
 * usent la carte (compteur NBT « Uses », limite réglée par le serveur : ReglagesCartes) ; elle casse au dernier passage.
 * 18/11 (demande du propriétaire) : verte 4 passages, bleue 3, rouge 2, cartes des bunkers 2 ; au dernier, la carte
 * disparaît de l'inventaire et se casse dans le lecteur à la fin de la lecture, comme un outil de Minecraft (bruit et
 * éclats : CardReaderBlock). Jamais réparable : ce n'est pas un objet à durabilité de Minecraft (enclume, Raccommodage,
 * meule, kits de réparation n'y touchent pas) et le recycleur la refuse.
 */
public class KeycardItem extends Item {
   private static final String USES = "Uses";
   public final AccessLevel level;

   public KeycardItem(AccessLevel level) {
      super(new Properties().stacksTo(1));
      this.level = level;
   }

   @Override
   public InteractionResult useOn(UseOnContext ctx) {
      Level world = ctx.getLevel();
      BlockState state = world.getBlockState(ctx.getClickedPos());
      if (!(state.getBlock() instanceof CardReaderBlock reader) || ctx.getPlayer() == null) {
         return InteractionResult.PASS;
      }
      if (state.getValue(CardReaderBlock.STATUS) != CardReaderBlock.Status.IDLE) {
         // 23/12 : passage en cours, refusé ; lecteur resté bloqué sans minuterie, remis en attente puis la carte passe (le
         // clic arrive au serveur même si le joueur voit encore un lecteur occupé)
         state = world instanceof ServerLevel sl ? reader.debloquer(sl, ctx.getClickedPos(), state) : null;
         if (state == null) {
            return InteractionResult.FAIL;
         }
      }
      Player player = ctx.getPlayer();
      Direction facing = state.getValue(CardReaderBlock.FACING);
      if (!ReaderGeometry.inReach(player, ctx.getClickedPos(), facing)) {
         if (world.isClientSide) {
            player.displayClientMessage(Component.translatable("msg.heralisz_bunker.keycard.closer").withStyle(ChatFormatting.YELLOW), true);
         }
         return InteractionResult.FAIL;
      }
      // 26/12 (choix du propriétaire) : salle déjà fouillée, pas encore rechargée -> la carte n'est ni lue ni usée
      Component refus = world.isClientSide || reader.level != this.level || player.getAbilities().instabuild ? null : SallesPont.refus(world, ctx.getClickedPos(), this.level);
      if (refus != null) {
         player.getCooldowns().addCooldown(this, 20);
         world.playSound(null, ctx.getClickedPos(), SoundEvents.NOTE_BLOCK_BASS.value(), SoundSource.BLOCKS, 0.8F, 0.8F);
         player.displayClientMessage(refus, true);
         return InteractionResult.FAIL;
      }
      player.getCooldowns().addCooldown(this, CardReaderBlock.READ_TICKS + 20);
      if (!world.isClientSide) {
         reader.swipe(world, ctx.getClickedPos(), state, player, ctx.getItemInHand(), this.level);   // cinématique envoyée par le serveur
      }
      return InteractionResult.sidedSuccess(world.isClientSide);
   }

   /**
    * Un passage réussi : +1 usage (0 = illimitée, créatif : rien). Au dernier, la carte est détruite tout de suite (plus
    * moyen de la garder) et sa copie est rendue, pour la casser dans le lecteur à la fin de la lecture ; sinon EMPTY.
    */
   public ItemStack consumeUse(ItemStack stack, Player player) {
      int max = ReglagesCartes.passages(this.level);
      if (max <= 0 || player.getAbilities().instabuild) {
         return ItemStack.EMPTY;
      }
      CompoundTag tag = stack.getOrCreateTag();
      int used = tag.getInt(USES) + 1;
      if (used >= max) {
         ItemStack copie = stack.copyWithCount(1);
         stack.shrink(1);
         return copie;
      }
      tag.putInt(USES, used);
      return ItemStack.EMPTY;
   }

   /** Passages restants (jamais moins de 0 : carte usée sous une ancienne limite plus haute), -1 : illimitée. */
   private int remaining(ItemStack stack) {
      int max = ReglagesCartes.passages(this.level);
      return max <= 0 ? -1 : Math.max(0, max - (stack.hasTag() ? stack.getTag().getInt(USES) : 0));
   }

   @Override
   public boolean isBarVisible(ItemStack stack) {
      return stack.hasTag() && stack.getTag().getInt(USES) > 0 && ReglagesCartes.passages(this.level) > 0;
   }

   @Override
   public int getBarWidth(ItemStack stack) {
      int max = ReglagesCartes.passages(this.level);
      return max <= 0 ? 13 : Math.round(13.0F * this.remaining(stack) / max);
   }

   @Override
   public int getBarColor(ItemStack stack) {
      int max = ReglagesCartes.passages(this.level);
      float f = max <= 0 ? 1.0F : Math.max(0.0F, (float) this.remaining(stack) / max);
      return Mth.hsvToRgb(f / 3.0F, 1.0F, 1.0F);
   }

   // Nom (11/11, retour du propriétaire) : plus de couleur propre (verte, bleue ou rouge comme la carte, Minecraft) ; il
   // prend la couleur de la rareté de la carte, comme ses fragments (HeraliZ Loot, raretes.json : verte Rare donc nom bleu,
   // bleue Épique violet, rouge Légendaire or). La ligne « Ouvre les lecteurs … » garde la couleur de la carte.

   @Override
   public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> tooltip, TooltipFlag flag) {
      tooltip.add(Component.translatable("item.heralisz_bunker.keycard.desc", Component.translatable("keycard.heralisz_bunker." + this.level.id)
         .withStyle(this.level.color)).withStyle(ChatFormatting.GRAY));
      int left = this.remaining(stack);
      tooltip.add(left < 0 ? Component.translatable("item.heralisz_bunker.keycard.unlimited").withStyle(ChatFormatting.DARK_GRAY)
         : Component.translatable("item.heralisz_bunker.keycard.uses", left).withStyle(ChatFormatting.DARK_GRAY));
   }
}
