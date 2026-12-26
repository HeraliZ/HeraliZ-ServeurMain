package fr.heraliz.armory.item;

import fr.heraliz.armory.armor.GearDef;
import net.minecraft.network.chat.Component;
import net.minecraft.sounds.SoundEvents;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.TooltipFlag;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;
import software.bernie.geckolib.animatable.GeoItem;
import software.bernie.geckolib.core.animatable.instance.AnimatableInstanceCache;
import software.bernie.geckolib.core.animation.AnimatableManager;
import software.bernie.geckolib.util.GeckoLibUtil;
import top.theillusivec4.curios.api.SlotContext;
import top.theillusivec4.curios.api.type.capability.ICurio;
import top.theillusivec4.curios.api.type.capability.ICurioItem;

import java.util.List;

/**
 * Objet Curios repris de HeralisZ Armor (HzCurioItem) : ghillie (slot body), brassard (bracelet), masque a gaz (mask),
 * pattes d'araignee (body). Ce n'est pas une armure vanilla. Rendu GeckoLib enregistre dans client.ClientSetup.
 */
public class GearCurioItem extends Item implements GeoItem, ICurioItem, GearItem {
    private final AnimatableInstanceCache cache = GeckoLibUtil.createInstanceCache(this);
    private final GearDef gear;

    public GearCurioItem(GearDef gear) {
        super(new Properties().durability(gear.durability()));
        this.gear = gear;
    }

    @Override
    public GearDef gear() {
        return gear;
    }

    @Override
    public boolean canEquip(SlotContext slotContext, ItemStack stack) {
        return slotContext.identifier().equals(gear.curio());
    }

    @Override
    public Component getName(ItemStack stack) {
        return super.getName(stack).copy().withStyle(GearItem.rarityStyle(gear.rarity()));
    }

    @Override
    public void appendHoverText(ItemStack stack, @Nullable Level level, List<Component> lines, TooltipFlag flag) {
        GearItem.appendTooltip(gear, lines);
        if (gear.gas()) GearItem.appendUsure(stack, lines);
    }

    @Override
    public boolean canEquipFromUse(SlotContext slotContext, ItemStack stack) {
        return true;
    }

    @Override
    public ICurio.SoundInfo getEquipSound(SlotContext slotContext, ItemStack stack) {
        return new ICurio.SoundInfo(SoundEvents.ARMOR_EQUIP_LEATHER, 1.0F, 1.0F);
    }

    /** Rien d'anime ici : les meches des ghillies balancent dans client.GearRenderer (26/12), sans calcul d'animation. */
    @Override
    public void registerControllers(AnimatableManager.ControllerRegistrar controllers) {
    }

    @Override
    public AnimatableInstanceCache getAnimatableInstanceCache() {
        return cache;
    }
}
