package fr.heraliz.evenements.soldats;

import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/** Endroit qu'ils ne quittent pas (repère de l'objet mobile s'il y en a un, sinon du monde). */
@FunctionalInterface
public interface Zone {
    boolean contient(double x, double y, double z);

    static Zone boite(AABB b) {
        return b::contains;
    }

    static Zone cylindre(Vec3 centre, double rayon, double bas, double haut) {
        double r2 = rayon * rayon;
        return (x, y, z) -> y >= bas && y <= haut && (x - centre.x) * (x - centre.x) + (z - centre.z) * (z - centre.z) <= r2;
    }

    static Zone partout() {
        return (x, y, z) -> true;
    }
}
