package fr.heraliz.evenements.soldats;

import net.minecraft.world.phys.Vec3;

import java.util.List;

/**
 * Place d'un soldat quand tout est calme : un point et un cap (degrés de Minecraft), ou une ronde de point en point, en boucle.
 * Repère de l'objet mobile s'il y en a un, sinon du monde.
 */
public record Poste(Vec3 point, float cap, Role role, List<Vec3> ronde) {
    public static Poste garde(Vec3 point, float cap, Role role) {
        return new Poste(point, cap, role, List.of());
    }

    public static Poste ronde(List<Vec3> points, Role role) {
        return new Poste(points.get(0), 0f, role, List.copyOf(points));
    }
}
