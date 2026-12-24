package fr.heralisz.utils.ambiance;

import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import fr.heralisz.utils.HeraliszUtils;
import fr.heraliz.noyau.AffichageConfig;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraft.world.level.Level;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.client.event.RegisterClientCommandsEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;

/**
 * Interrupteur des nouveaux arbres (vraies branches {@link Branches} et vraies feuilles {@link Feuillage}, 24/12), pour comparer en jeu ou
 * tout couper sans nouvelle version :
 * <ul>
 * <li>le serveur, pour tout le monde : {@code arbres_nouveaux} de heraliz_affichage-server.toml, reçu à la connexion ; false s'impose à
 * tous ;</li>
 * <li>le joueur, chez lui : {@code /arbres nouveaux|anciens}, gardé d'une partie à l'autre ; la carte autour de lui est refaite
 * aussitôt. {@code /arbres} seul : où il en est.</li>
 * </ul>
 * Aucun avantage à choisir les anciens : leurs cubes pleins cachent la vue à celui qui les garde.
 */
@Mod.EventBusSubscriber(modid = HeraliszUtils.MODID, value = Dist.CLIENT)
public final class Arbres {
    /** Lu pour chaque bloc d'arbre quand un morceau de carte se construit, jamais à chaque image. */
    private static volatile boolean nouveaux = true;

    private Arbres() {}

    /** Nouveaux arbres demandés, et seulement sur la carte de loot (monde principal) : spawn, casino, arènes et tutoriel ne changent pas. */
    static boolean nouveauxIci() {
        if (!nouveaux) return false;
        ClientLevel l = Minecraft.getInstance().level;
        return l != null && l.dimension() == Level.OVERWORLD;
    }

    /** Relit les deux réglages ; renvoie vrai si le dessin change. */
    private static boolean appliquer() {
        boolean avant = nouveaux;
        nouveaux = AffichageConfig.arbresNouveaux() && AmbianceConfig.arbresNouveaux();
        return nouveaux != avant;
    }

    @SubscribeEvent
    public static void connexion(ClientPlayerNetworkEvent.LoggingIn e) {
        appliquer();                                                     // avant le premier morceau de carte : rien à refaire
    }

    @SubscribeEvent
    public static void commandes(RegisterClientCommandsEvent e) {
        LiteralArgumentBuilder<CommandSourceStack> c = Commands.literal("arbres").executes(x -> dire(x.getSource()));
        for (boolean choix : new boolean[]{true, false}) {
            c.then(Commands.literal(choix ? "nouveaux" : "anciens").executes(x -> {
                AmbianceConfig.arbresNouveaux(choix);
                if (appliquer()) Minecraft.getInstance().levelRenderer.allChanged();
                return dire(x.getSource());
            }));
        }
        e.getDispatcher().register(c);
    }

    private static int dire(CommandSourceStack s) {
        s.sendSuccess(() -> !AffichageConfig.arbresNouveaux() ? texte("serveur", "Arbres : anciens, le serveur les garde pour tout le monde.")
                : nouveaux ? texte("nouveaux", "Arbres : nouveaux (vraies branches et feuilles ajourées).")
                : texte("anciens", "Arbres : anciens (cubes de feuilles)."), false);
        return 1;
    }

    private static Component texte(String cle, String francais) {
        return Component.translatableWithFallback("heralisz_utils.arbres." + cle, francais);
    }
}
