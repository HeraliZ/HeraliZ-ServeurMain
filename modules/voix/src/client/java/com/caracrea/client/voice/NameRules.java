package com.caracrea.client.voice;

import com.caracrea.CaraCrea;
import net.minecraft.client.Minecraft;
import net.minecraft.world.entity.player.Player;

import java.util.UUID;
import java.util.function.BiPredicate;
import java.util.function.Predicate;

/**
 * The HeraliZ core's rule for what floats above heads on the loot map ({@code fr.heraliz.noyau.client.NomsCarte}, server setting {@code noms_carte}), found
 * by reflection once like {@link com.caracrea.client.gui.kit.Pictos}: the core learns who shares our voice group, and says which icons would give a hidden
 * player away. Without the core, every icon is drawn as before.
 */
public final class NameRules {
    private static BiPredicate<Player, Boolean> hidden;

    private NameRules() {
    }

    /** Client start. */
    @SuppressWarnings("unchecked")
    public static void connect() {
        try {
            hidden = (BiPredicate<Player, Boolean>) Class.forName("fr.heraliz.noyau.client.NomsCarte").getMethod("brancher", Predicate.class)
                    .invoke(null, (Predicate<UUID>) NameRules::sameGroup);
        } catch (ReflectiveOperationException | LinkageError e) {
            CaraCrea.LOGGER.debug("Core without name rules: {}", e.toString());
        }
    }

    /** Whether this player's icon must not be drawn; {@code talking}: it shows that they talk (not a lasting state such as "voice chat off"). */
    static boolean iconHidden(Player player, boolean talking) {
        return hidden != null && hidden.test(player, talking);
    }

    private static boolean sameGroup(UUID player) {
        Player me = Minecraft.getInstance().player;
        int group = VoiceClient.groupOf(player);
        return group != 0 && me != null && group == VoiceClient.groupOf(me.getUUID());
    }
}
