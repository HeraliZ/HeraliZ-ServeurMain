package fr.heraliz.crac.item;

import fr.heraliz.crac.build.geom.PieceShapes;
import fr.heraliz.crac.build.model.Piece;
import fr.heraliz.crac.build.model.PieceKind;
import fr.heraliz.crac.build.world.Occupant;
import fr.heraliz.crac.build.world.StructureBlockEntity;
import fr.heraliz.crac.pont.Serveur;
import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.world.InteractionHand;
import net.minecraft.world.InteractionResultHolder;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.item.Item.Properties;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.ClipContext;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.BlockHitResult;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

/** Window insert (glass pane or metal bars), fitted by right-clicking a window piece (see StructureService.onUse). */
public class GlassWindowItem extends Item {
    public GlassWindowItem() {
        super(new Properties().stacksTo(16));
    }

    /**
     * Clic dans l'ouverture d'une fenêtre (HeraliZ, 23/12, essai en vrai jeu) : le regard passe au travers et ne touchait rien,
     * il fallait viser le cadre. La fenêtre vide que le regard traverse répond comme à un clic sur son cadre.
     */
    @Override
    public InteractionResultHolder<ItemStack> use(Level level, Player player, InteractionHand hand) {
        ItemStack stack = player.getItemInHand(hand);
        BlockHitResult hit = hand == InteractionHand.MAIN_HAND ? ouverture(level, player) : null;
        if (hit == null) {
            return InteractionResultHolder.pass(stack);
        }
        if (level.isClientSide()) {
            return InteractionResultHolder.success(stack);
        }
        Serveur.Moteur m = Serveur.MOTEUR;
        boolean fait = m != null && m.structureUtiliser(level, hit.getBlockPos(), player, hand, hit).consumesAction();
        ItemStack reste = player.getItemInHand(hand);
        return fait ? InteractionResultHolder.consume(reste) : InteractionResultHolder.pass(reste);
    }

    /**
     * La fenêtre vide que le regard traverse, à portée de main et devant tout autre bloc, ou null. Son cadre compte aussi
     * (un cheveu plus loin que ce que le regard touche) : accroupi, un clic sur le cadre n'arrive qu'ici.
     */
    @Nullable
    public static BlockHitResult ouverture(Level level, Player player) {
        Vec3 oeil = player.getEyePosition(), regard = player.getLookAngle(), fin = oeil.add(regard.scale(player.getBlockReach()));
        fin = level.clip(new ClipContext(oeil, fin, ClipContext.Block.OUTLINE, ClipContext.Fluid.NONE, player)).getLocation();
        Vec3 bout = fin.add(regard.scale(0.01));
        return BlockGetter.traverseBlocks(oeil, bout, level, (l, pos) -> {
            if (l.getBlockEntity(pos) instanceof StructureBlockEntity be) {
                for (Occupant o : be.occupants()) {
                    if (o.key().kind() == PieceKind.WINDOW && (o.state() & Piece.INSERT_MASK) == 0) {
                        BlockHitResult h = PieceShapes.shape(o.key(), Piece.INSERT_BARS << Piece.INSERT_SHIFT, o.variant(), pos).clip(oeil, bout, pos);
                        if (h != null) {
                            return h;
                        }
                    }
                }
            }
            return null;
        }, l -> null);
    }

    @Override
    public void appendHoverText(ItemStack stack, Level level, List<Component> lines, TooltipFlag flag) {
        lines.add(Component.translatable("crac.tip.window1").withStyle(net.minecraft.ChatFormatting.GRAY));
        lines.add(Component.translatable("crac.tip.window2").withStyle(net.minecraft.ChatFormatting.DARK_GRAY));
    }
}
