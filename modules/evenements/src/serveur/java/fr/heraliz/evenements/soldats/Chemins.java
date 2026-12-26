package fr.heraliz.evenements.soldats;

import net.minecraft.world.phys.Vec3;

import java.util.List;

/** Chemins tout faits d'une pièce à l'autre, demandés au changement de but seulement, quand le but n'est pas en ligne droite. */
@FunctionalInterface
public interface Chemins {
    /** Points suivis tout droit l'un après l'autre ; liste vide : le soldat reste où il est. */
    List<Vec3> trajet(Vec3 de, Vec3 vers);
}
