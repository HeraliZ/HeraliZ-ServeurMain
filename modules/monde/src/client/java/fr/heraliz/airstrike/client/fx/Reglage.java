package fr.heraliz.airstrike.client.fx;

import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraft.network.chat.Component;
import net.minecraftforge.client.event.RegisterClientCommandsEvent;

/**
 * Interrupteurs des appareils et de leurs effets, chez un joueur ({@code /appareils}, 26/12) : revenir à l'ancien dessin par le processeur sans nouvelle
 * version, et mesurer « avec » et « sans » au même endroit de la même partie (scripts {@code ci_helico_2.json}, {@code ci_frappes_1.json}).
 */
public final class Reglage {
    /** Appareils dessinés par la carte graphique (sinon : par le processeur, comme avant). */
    public static boolean carte = true;
    /** Fumées, feux, explosions et traces au sol dessinés. */
    public static boolean fumee = true;
    /** Appareils et épaves dessinés. */
    public static boolean modeles = true;

    private Reglage() {
    }

    public static void commandes(RegisterClientCommandsEvent e) {
        LiteralArgumentBuilder<CommandSourceStack> c = Commands.literal("appareils").executes(x -> dire(x.getSource()));
        for (String quoi : new String[]{"carte", "fumee", "modeles"}) {
            LiteralArgumentBuilder<CommandSourceStack> q = Commands.literal(quoi);
            for (boolean oui : new boolean[]{true, false}) {
                q.then(Commands.literal(oui ? "oui" : "non").executes(x -> {
                    if (quoi.equals("carte")) carte = oui;
                    else if (quoi.equals("fumee")) fumee = oui;
                    else modeles = oui;
                    return dire(x.getSource());
                }));
            }
            c.then(q);
        }
        e.getDispatcher().register(c);
    }

    private static int dire(CommandSourceStack s) {
        s.sendSuccess(() -> Component.translatableWithFallback("airstrike.appareils.etat", "Appareils : carte graphique %s, fumées et feux %s, modèles %s.", etat(carte), etat(fumee), etat(modeles)), false);
        return 1;
    }

    private static Component etat(boolean oui) {
        return oui ? Component.translatableWithFallback("airstrike.appareils.oui", "oui") : Component.translatableWithFallback("airstrike.appareils.non", "non");
    }
}
