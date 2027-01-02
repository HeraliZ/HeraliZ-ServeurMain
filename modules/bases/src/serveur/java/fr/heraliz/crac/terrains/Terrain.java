package fr.heraliz.crac.terrains;

import fr.heraliz.crac.claim.Claim;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Rotation;

/**
 * Un terrain de clan : carré de {@link #cote} blocs de côté autour de {@code centre} (le bloc de sol du milieu : y 0 du terrain), entrée
 * du côté {@code sens}. Repère local : x et z de 0 à {@code cote() - 1}, entrée au sud (z le plus grand), comme les dessins des bâtiments.
 */
public record Terrain(String id, BlockPos centre, Direction sens) {
    static final int COTE_DEFAUT = 31;
    private static final int MIN = 21, MAX = 63;
    /** Hauteur protégée, au-dessus et au-dessous du sol. */
    public static final int HAUTEUR = 40;

    public Terrain {
        centre = centre.immutable();
        if (sens.getAxis().isVertical()) {
            sens = Direction.SOUTH;
        }
    }

    /** Du bloc du milieu au bord. */
    public static int rayon() {
        return Claim.rayonTerrain();
    }

    /** Côté de tous les terrains, bord compris (toujours impair) : {@code cote} de {@code terrains.json}, {@value #COTE_DEFAUT} sans elle. */
    public static int cote() {
        return 2 * rayon() + 1;
    }

    /** Faux si ce côté ne convient pas (le côté d'avant reste). Au démarrage du serveur seulement : les bases posées gardent leurs blocs. */
    static boolean cote(int cote) {
        if (cote % 2 == 0 || cote < MIN || cote > MAX) {
            return false;
        }
        Claim.rayonTerrain(cote / 2);
        return true;
    }

    public boolean contient(BlockPos p) {
        return this.contient(p.getX(), p.getY(), p.getZ());
    }

    public boolean contient(int x, int y, int z) {
        int r = rayon();
        return Math.abs(x - this.centre.getX()) <= r && Math.abs(z - this.centre.getZ()) <= r && Math.abs(y - this.centre.getY()) <= HAUTEUR;
    }

    /** Le quart de tour qui mène du repère local (entrée au sud) au monde. */
    public Rotation rotation() {
        return tourner(Direction.SOUTH, this.sens);
    }

    /** Rotation qui amène la direction {@code de} sur {@code vers} (horizontales). */
    static Rotation tourner(Direction de, Direction vers) {
        for (Rotation r : Rotation.values()) {
            if (r.rotate(de) == vers) {
                return r;
            }
        }
        return Rotation.NONE;
    }

    /** Position du monde d'une case du repère local. */
    public BlockPos monde(int lx, int ly, int lz) {
        int dx = lx - rayon(), dz = lz - rayon();
        return switch (this.sens) {
            case WEST -> this.centre.offset(-dz, ly, dx);
            case NORTH -> this.centre.offset(-dx, ly, -dz);
            case EAST -> this.centre.offset(dz, ly, -dx);
            default -> this.centre.offset(dx, ly, dz);
        };
    }

    public BlockPos monde(BlockPos local) {
        return this.monde(local.getX(), local.getY(), local.getZ());
    }

    /** L'inverse de {@link #monde}. */
    public BlockPos local(BlockPos p) {
        int r = rayon(), dx = p.getX() - this.centre.getX(), dy = p.getY() - this.centre.getY(), dz = p.getZ() - this.centre.getZ();
        return switch (this.sens) {
            case WEST -> new BlockPos(dz + r, dy, -dx + r);
            case NORTH -> new BlockPos(-dx + r, dy, -dz + r);
            case EAST -> new BlockPos(-dz + r, dy, dx + r);
            default -> new BlockPos(dx + r, dy, dz + r);
        };
    }

    public Direction monde(Direction local) {
        return local.getAxis().isVertical() ? local : this.rotation().rotate(local);
    }
}
