package fr.heraliz.crac.terrains;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.block.Rotation;

/**
 * Un terrain de clan : carré de 31 × 31 blocs autour de {@code centre} (le bloc de sol du milieu : y 0 du terrain), entrée
 * du côté {@code sens}. Repère local : x et z de 0 à 30, entrée au sud (z 30), comme les dessins des bâtiments.
 */
public record Terrain(String id, BlockPos centre, Direction sens) {
    public static final int COTE = 31, RAYON = 15;
    /** Hauteur protégée, au-dessus et au-dessous du sol. */
    public static final int HAUTEUR = 40;

    public Terrain {
        centre = centre.immutable();
        if (sens.getAxis().isVertical()) {
            sens = Direction.SOUTH;
        }
    }

    public boolean contient(BlockPos p) {
        return this.contient(p.getX(), p.getY(), p.getZ());
    }

    public boolean contient(int x, int y, int z) {
        return Math.abs(x - this.centre.getX()) <= RAYON && Math.abs(z - this.centre.getZ()) <= RAYON && Math.abs(y - this.centre.getY()) <= HAUTEUR;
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
        int dx = lx - RAYON, dz = lz - RAYON;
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
        int dx = p.getX() - this.centre.getX(), dy = p.getY() - this.centre.getY(), dz = p.getZ() - this.centre.getZ();
        return switch (this.sens) {
            case WEST -> new BlockPos(dz + RAYON, dy, -dx + RAYON);
            case NORTH -> new BlockPos(-dx + RAYON, dy, -dz + RAYON);
            case EAST -> new BlockPos(-dz + RAYON, dy, dx + RAYON);
            default -> new BlockPos(dx + RAYON, dy, dz + RAYON);
        };
    }

    public Direction monde(Direction local) {
        return local.getAxis().isVertical() ? local : this.rotation().rotate(local);
    }
}
