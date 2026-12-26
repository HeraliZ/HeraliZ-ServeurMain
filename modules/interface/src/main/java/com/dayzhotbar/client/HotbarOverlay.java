package com.dayzhotbar.client;

import net.minecraft.Util;
import net.minecraft.client.AttackIndicatorStatus;
import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.Font;
import net.minecraft.client.gui.GuiGraphics;
import net.minecraft.util.FormattedCharSequence;
import net.minecraft.world.entity.HumanoidArm;
import net.minecraft.world.entity.player.Inventory;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.client.event.RenderGuiOverlayEvent;
import net.minecraftforge.client.gui.overlay.ForgeGui;
import net.minecraftforge.client.gui.overlay.IGuiOverlay;
import net.minecraftforge.client.gui.overlay.VanillaGuiOverlay;
import net.minecraftforge.common.MinecraftForge;

/**
 * La barre d'objets, en vrais pixels de Minecraft (24/12, choix du propriétaire) : même place, mêmes cases et même taille que celle du jeu, dessinée par nous
 * ({@link Pixels}), avec le numéro de chaque case dans son coin et la couleur de rareté HeraliZ sous l'objet. Case de l'autre main et jauge d'attaque aux
 * mêmes endroits que Minecraft.
 */
public final class HotbarOverlay implements IGuiOverlay {
    /** Demi-largeur de la barre, pas des cases, écart et largeur de la case de l'autre main, jauge d'attaque. */
    private static final int DEMI = 91, CASE = 20, ECART_MAIN = 7, MAIN = 22, ECART_JAUGE = 6, JAUGE = 4;
    private static final int NUMERO = 0xE6E1D3, VERT = 0x55E07A;
    /** Slot (0-8) another mod asks to point out, -1 for none (CRac's bases tutorial: "take the plan in hand"). */
    private static volatile int hinted = -1;

    private boolean frameRequested;

    /**
     * Points a hotbar slot out with a green frame that pulses, until called again with -1. Called by reflection
     * (CRac's bases tutorial): keep its name and signature.
     */
    public static void surligner(int slot) {
        hinted = slot >= 0 && slot < 9 ? slot : -1;
    }

    /**
     * Real right edge of everything the bar draws, in GUI units, for a screen {@code largeur} wide: the nine slots, plus
     * the offhand slot (left-handed player) or the attack gauge (attack indicator in the hotbar) when they sit on the
     * right. Called by reflection (HeraliZ Monde, weapon wear indicator, 25/10): keep its name and signature.
     */
    public static float bordDroit(int largeur) {
        Minecraft mc = Minecraft.getInstance();
        int bord = largeur / 2 + DEMI;
        if (mc.options.mainHand().get() == HumanoidArm.LEFT) return bord + ECART_MAIN + MAIN;
        return mc.options.attackIndicator().get() == AttackIndicatorStatus.HOTBAR ? bord + ECART_JAUGE + JAUGE : bord;
    }

    /** Called when the vanilla hotbar was cancelled in its place this frame. */
    void requestFrame() {
        frameRequested = true;
    }

    @Override
    public void render(ForgeGui gui, GuiGraphics g, float partialTick, int width, int height) {
        if (!frameRequested) {
            return;
        }
        frameRequested = false;
        try {
            draw(gui, g, partialTick, width, height);
        } finally {
            // Cancelling the vanilla hotbar's Pre event also skips its Post event, where other mods draw next to the
            // hotbar (Simple Voice Chat's microphone icon, the zombiemod HUD...): it is sent here instead, right after
            // our hotbar, as vanilla would.
            MinecraftForge.EVENT_BUS.post(new RenderGuiOverlayEvent.Post(gui.getMinecraft().getWindow(), g, partialTick,
                    VanillaGuiOverlay.HOTBAR.type()));
        }
    }

    private void draw(ForgeGui gui, GuiGraphics g, float partialTick, int width, int height) {
        Minecraft mc = gui.getMinecraft();
        if (mc.options.hideGui || !(mc.getCameraEntity() instanceof Player player)) {
            return;
        }
        gui.setupOverlayRenderState(true, false);
        Inventory inv = player.getInventory();
        int gauche = width / 2 - DEMI, haut = height - 22;
        ItemStack autre = player.getOffhandItem();
        boolean autreAGauche = player.getMainArm() == HumanoidArm.RIGHT;
        int xAutre = autreAGauche ? gauche - ECART_MAIN - MAIN : gauche + 2 * DEMI + ECART_MAIN;

        Pixels.debut(g);
        for (int i = 0; i < 9; i++) Pixels.poser(gauche + 1 + i * CASE, haut, 0, 32, CASE, 22);
        Pixels.poser(gauche, haut, 20, 32, 1, 22);
        Pixels.poser(gauche + 1 + 9 * CASE, haut, 20, 32, 1, 22);
        for (int i = 0; i < 9; i++) rarity(inv.items.get(i), gauche + 3 + i * CASE, haut + 3);
        if (!autre.isEmpty()) {
            Pixels.poser(xAutre, haut, 24, 32, MAIN, 22);
            rarity(autre, xAutre + 3, haut + 3);
        }
        int hint = hinted;
        if (hint >= 0) {
            int x = gauche + 1 + hint * CASE, c = argb(VERT, 0.35f + 0.55f * (0.5f + 0.5f * (float) Math.sin(Util.getMillis() / 160.0)));
            Pixels.aplat(x, haut + 1, x + CASE, haut + 3, c);
            Pixels.aplat(x, haut + 19, x + CASE, haut + 21, c);
            Pixels.aplat(x, haut + 3, x + 2, haut + 19, c);
            Pixels.aplat(x + CASE - 2, haut + 3, x + CASE, haut + 19, c);
        }
        Pixels.poser(gauche - 1 + inv.selected * CASE, haut - 1, 48, 32, 24, 24);
        if (mc.options.attackIndicator().get() == AttackIndicatorStatus.HOTBAR && mc.player != null) {
            float force = mc.player.getAttackStrengthScale(0f);
            if (force < 1f) {
                int x = autreAGauche ? gauche + 2 * DEMI + ECART_JAUGE : gauche - ECART_JAUGE - JAUGE, plein = Math.round(18 * force);
                Pixels.aplat(x, haut + 1, x + JAUGE, haut + 21, 0xFF120F0F);
                Pixels.aplat(x + 1, haut + 20 - plein, x + JAUGE - 1, haut + 20, 0xFFF1EEE8);
            }
        }
        Pixels.fin();

        int seed = 1;
        for (int i = 0; i < 9; i++) {
            renderItem(g, mc.font, player, partialTick, inv.items.get(i), gauche + 3 + i * CASE, haut + 3, seed++);
        }
        if (!autre.isEmpty()) {
            renderItem(g, mc.font, player, partialTick, autre, xAutre + 3, haut + 3, seed);
        }
        // par-dessus les objets : numéros des cases, puis quantités (un seul envoi chacun)
        g.pose().pushPose();
        g.pose().translate(0f, 0f, 200f);
        if (HotbarConfig.NUMBERS.get()) {
            Pixels.debut(g);
            for (int i = 0; i < 9; i++) {
                // à moitié transparent sur un objet, pour ne pas le cacher
                int x = gauche + 4 + i * CASE, y = haut + 4, u = 100 + 4 * (i + 1);
                float a = (inv.items.get(i).isEmpty() ? 1f : 0.5f) * (i == inv.selected ? 1f : 0.75f);
                Pixels.poser(x + 1, y + 1, u, 9, 3, 5, argb(0, 0.7f * a));
                Pixels.poser(x, y, u, 9, 3, 5, argb(NUMERO, a));
            }
            Pixels.fin();
        }
        for (int i = 0; i < 9; i++) {
            count(g, mc.font, inv.items.get(i), gauche + 3 + i * CASE, haut + 3);
        }
        count(g, mc.font, autre, xAutre + 3, haut + 3);
        g.flush();
        g.pose().popPose();
    }

    /** Quantité de la pile, dans le coin de la case, contour compris. */
    private static void count(GuiGraphics g, Font font, ItemStack stack, int x, int y) {
        if (stack.isEmpty() || stack.getCount() == 1) {
            return;
        }
        FormattedCharSequence t = Nombres.texte(stack.getCount());
        Nombres.ecrire(g, font, t, x + 16 - font.width(t), y + 7, 0xFFFFFFFF);
    }

    private static java.lang.invoke.MethodHandle rarityColour;
    private static boolean raritySearched;

    /** RGB colour of the item's rarity from HeraliZ Loot (soft dependency, read by reflection), -1 when none. */
    private static int rarityColour(ItemStack stack) {
        if (!raritySearched) {
            raritySearched = true;
            try {
                Class<?> c = Class.forName("fr.heraliz.loot.client.RaretesClient");
                rarityColour = java.lang.invoke.MethodHandles.publicLookup().findStatic(c, "couleur",
                        java.lang.invoke.MethodType.methodType(int.class, ItemStack.class));
            } catch (ReflectiveOperationException | LinkageError | RuntimeException e) {
                rarityColour = null;
            }
        }
        if (rarityColour == null || stack.isEmpty()) {
            return -1;
        }
        try {
            return (int) rarityColour.invokeExact(stack);
        } catch (Throwable t) {
            return -1;
        }
    }

    /** Rarity of the item, under it: a soft tint of the slot and a line at its bottom. */
    private static void rarity(ItemStack stack, int x, int y) {
        int c = rarityColour(stack);
        if (c < 0) {
            return;
        }
        Pixels.aplat(x, y, x + 16, y + 15, argb(c, 0.20f));
        Pixels.aplat(x, y + 15, x + 16, y + 16, argb(c, 0.95f));
    }

    /** Same as the vanilla hotbar slot, including the squash when an item is picked up. */
    private static void renderItem(GuiGraphics g, Font font, Player player, float partialTick, ItemStack stack, int x, int y, int seed) {
        if (stack.isEmpty()) {
            return;
        }
        float pop = stack.getPopTime() - partialTick;
        if (pop > 0) {
            float s = 1 + pop / 5;
            g.pose().pushPose();
            g.pose().translate(x + 8, y + 12, 0);
            g.pose().scale(1 / s, (s + 1) / 2, 1);
            g.pose().translate(-(x + 8), -(y + 12), 0);
        }
        g.renderItem(player, stack, x, y, seed);
        if (pop > 0) {
            g.pose().popPose();
        }
        // An empty text replaces the count, drawn by count(); the durability bar, cooldown and Forge decorators are kept.
        g.renderItemDecorations(font, stack, x, y, "");
    }

    private static int argb(int rgb, float alpha) {
        return Math.max(0, Math.min(255, Math.round(alpha * 255))) << 24 | rgb & 0xFFFFFF;
    }
}
