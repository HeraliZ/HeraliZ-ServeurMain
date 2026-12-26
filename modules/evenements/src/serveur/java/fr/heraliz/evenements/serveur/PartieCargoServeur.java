package fr.heraliz.evenements.serveur;

import com.mojang.brigadier.builder.LiteralArgumentBuilder;
import fr.heraliz.evenements.pont.Partie;
import fr.heraliz.evenements.cargo.Rescapes;
import net.minecraft.commands.CommandSourceStack;
import net.minecraft.commands.Commands;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.RegisterCommandsEvent;
import net.minecraftforge.eventbus.api.IEventBus;

/** Partie serveur du cargo : l'événement au Directeur, les retours de joueurs et de corps, et {@code /event cargo …} (ajouté à {@code /event}, mêmes droits). */
public final class PartieCargoServeur implements Partie {
    @Override
    public void init(IEventBus bus) {
        Directeur.enregistrer(new Cargo());
        MinecraftForge.EVENT_BUS.register(new Rescapes(Cargo.ETAPES));
        MinecraftForge.EVENT_BUS.addListener(PartieCargoServeur::commandes);
    }

    private static void commandes(RegisterCommandsEvent e) {
        LiteralArgumentBuilder<CommandSourceStack> event = Commands.literal("event").requires(s -> s.hasPermission(2));
        e.getDispatcher().register(event.then(Cargo.commande()));
    }
}
