package fr.heraliz.evenements.cargo;

import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Le cargo à l'ancre : son milieu (coin de bloc) et son cap en quarts de tour (0 : l'avant vers l'est, 1 : le sud, 2 : l'ouest, 3 : le nord). Un seul à la fois ; posé avant ses blocs chez
 * le serveur, dès l'annonce chez les joueurs (les formes sont connues avant que les tronçons n'arrivent).
 */
public record CargoAncre(int x, int z, int quart) {
    /** Celui de ce jeu (serveur ou joueur) ; null : aucun. */
    public static volatile CargoAncre actif;

    public static CargoAncre de(Trajet t) {
        return new CargoAncre(t.x, t.z, t.cap / 90 & 3);
    }

    /** Point du navire -> monde. */
    public Vec3 versMonde(double lx, double ly, double lz) {
        return switch (quart) {
            case 1 -> new Vec3(x - lz, Coque.NIVEAU + ly, z + lx);
            case 2 -> new Vec3(x - lx, Coque.NIVEAU + ly, z - lz);
            case 3 -> new Vec3(x + lz, Coque.NIVEAU + ly, z - lx);
            default -> new Vec3(x + lx, Coque.NIVEAU + ly, z + lz);
        };
    }

    /** Point du monde -> navire. */
    public Vec3 versNavire(double wx, double wy, double wz) {
        double y = wy - Coque.NIVEAU;
        return switch (quart) {
            case 1 -> new Vec3(wz - z, y, x - wx);
            case 2 -> new Vec3(x - wx, y, z - wz);
            case 3 -> new Vec3(z - wz, y, wx - x);
            default -> new Vec3(wx - x, y, wz - z);
        };
    }

    /** Boîte du monde qui contient le navire, élargie de « marge ». */
    public AABB boite(double marge) {
        return new AABB(versMonde(-55, -8, -9.5), versMonde(55.5, 30, 9.5)).inflate(marge);
    }

    /** Ce point est-il à bord (dans la coque, sur un pont, sur une coursive) ? */
    public boolean aBord(double wx, double wy, double wz) {
        Vec3 p = versNavire(wx, wy, wz);
        return p.x > -54.6 && p.x < 55 && Math.abs(p.z) < 9.2 && p.y > -5.6 && p.y < 28 && (p.y > .9 || Math.abs(p.z) < 7.4);
    }
}
