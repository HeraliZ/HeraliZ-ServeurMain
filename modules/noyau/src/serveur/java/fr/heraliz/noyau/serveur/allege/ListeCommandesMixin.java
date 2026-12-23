package fr.heraliz.noyau.serveur.allege;

import fr.heraliz.noyau.serveur.perf.ListesCommandes;
import net.minecraft.commands.Commands;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.players.PlayerList;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.injection.At;
import org.spongepowered.asm.mixin.injection.Redirect;

/**
 * Liste des commandes pas renvoyée pour rien (23/12, audit avant l'ouverture ; voir {@link ListesCommandes}) : Minecraft la
 * refait et la renvoie à chaque réapparition et à chaque changement de monde. Le niveau d'opérateur part toujours. Réglage
 * coupé ou cible absente (require = 0) : comme Minecraft.
 */
@Mixin(PlayerList.class)
public abstract class ListeCommandesMixin {
   @Redirect(method = "sendPlayerPermissionLevel(Lnet/minecraft/server/level/ServerPlayer;I)V",
         at = @At(value = "INVOKE", target = "Lnet/minecraft/commands/Commands;sendCommands(Lnet/minecraft/server/level/ServerPlayer;)V"))
   private void heraliz$listeDejaEnvoyee(Commands commandes, ServerPlayer destinataire, ServerPlayer joueur, int niveau) {
      if (!ListesCommandes.dejaEnvoyee(destinataire, niveau)) {
         commandes.sendCommands(destinataire);
      }
   }
}
