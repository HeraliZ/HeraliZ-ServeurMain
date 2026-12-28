package fr.heralisz.utils.zombies.client;

import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import fr.heraliz.noyau.AffichageConfig;
import fr.heralisz.utils.HeraliszUtils;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RegisterClientCommandsEvent;
import net.minecraftforge.client.event.ViewportEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Interrupteur des zombies du 28/12, pour comparer en jeu ou tout couper sans nouvelle version :
 * <ul>
 * <li>le serveur, pour tout le monde : {@code zombies_nouveaux} de heraliz_affichage-server.toml ; false s'impose à tous ;</li>
 * <li>le joueur, chez lui, pour la partie en cours : {@code /zombiesvus nouveaux|anciens} ; {@code /zombiesvus} seul : où il en est.</li>
 * </ul>
 * Aucun avantage : les anciens zombies ont la même taille, et les morceaux arrachés ne s'y voient pas.
 */
@Mod.EventBusSubscriber(modid = HeraliszUtils.MODID, value = Dist.CLIENT)
public final class ZombiesVus {
    private ZombiesVus() {
    }

    @SubscribeEvent
    public static void commandes(RegisterClientCommandsEvent e) {
        LiteralArgumentBuilder<CommandSourceStack> c = Commands.literal("zombiesvus").executes(x -> dire(x.getSource()));
        for (boolean choix : new boolean[]{true, false}) {
            c.then(Commands.literal(choix ? "nouveaux" : "anciens").executes(x -> {
                RenduZombies28.voulus = choix;
                return dire(x.getSource());
            }));
        }
        e.getDispatcher().register(c);
    }

    /** Le champ de vision de l'image, lunette comprise : il règle la finesse des zombies lointains (une lecture par image). */
    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void champ(ViewportEvent.ComputeFov e) {
        RenduZombies28.zoom = (float) Math.min(1.0, Math.max(0.05, e.getFOV() / 70.0));
    }

    private static int dire(CommandSourceStack s) {
        s.sendSuccess(() -> !AffichageConfig.zombiesNouveaux() ? texte("serveur", "Zombies : anciens, le serveur les garde pour tout le monde.")
                : RenduZombies28.voulus ? texte("nouveaux", "Zombies : nouveaux (famille du 28/12, morceaux qui partent).")
                : texte("anciens", "Zombies : anciens (corps de joueur)."), false);
        return 1;
    }

    private static Component texte(String cle, String francais) {
        return Component.translatableWithFallback("heralisz_utils.zombiesvus." + cle, francais);
    }
}
