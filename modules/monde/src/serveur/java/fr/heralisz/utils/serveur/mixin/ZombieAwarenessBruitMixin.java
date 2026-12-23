package fr.heralisz.utils.serveur.mixin;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.level.Level;
import org.spongepowered.asm.mixin.Mixin;
import org.spongepowered.asm.mixin.Pseudo;

/**
 * Zombie Awareness (Corosus, mod d'un autre auteur, jar intact) : chaque bruit (porte, coffre, bloc posé ou cassé,
 * explosion...) laisse 30 s une entité invisible {@code EntityScent} que les zombies viennent voir. Elle compte ses ticks
 * dans une donnée envoyée aux joueurs : un paquet par tick (20 par seconde) à chaque joueur à moins de 51 blocs, alors que
 * leur jeu n'en fait rien (il ne dessine que les traces de sang, coupées par {@code awareness_Scent = false}). Relevés du
 * serveur : 8 à 23 de ces entités pour 1 ou 2 joueurs, 104 juste après l'essai de charge du 27/10.
 * <p>Ici, elle n'est plus montrée à aucun joueur (23/12) : plus aucun paquet. Elle vit toujours sur le serveur, les zombies
 * l'entendent comme avant ({@link ZombieAwarenessSensMixin}). Si le sang ({@code awareness_Scent}) est rallumé un jour,
 * retirer ce mixin : ses traces ne se verraient pas. Config de mixins non obligatoire : si le mod change ou manque, rien
 * ne plante, l'entité est de nouveau envoyée.
 */
@Pseudo
@Mixin(targets = "com.corosus.zombieawareness.EntityScent", remap = false)
public abstract class ZombieAwarenessBruitMixin extends Entity {
    protected ZombieAwarenessBruitMixin(EntityType<?> type, Level niveau) {
        super(type, niveau);
    }

    /** Question posée par le suivi des entités (Minecraft et noyau) avant de montrer celle-ci à un joueur : jamais. */
    @Override
    public boolean broadcastToPlayer(ServerPlayer joueur) {
        return false;
    }
}
