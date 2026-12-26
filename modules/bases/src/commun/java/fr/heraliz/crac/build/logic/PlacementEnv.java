package fr.heraliz.crac.build.logic;

import net.minecraft.core.BlockPos;
import net.minecraft.world.phys.AABB;

/** World queries the placement rules need, beyond the pieces themselves. */
public interface PlacementEnv {
    /**
     * Air or a replaceable block that is not a structure block (grass, flowers, snow layer...). HeraliZ (24/12) : a layer of
     * ground too (1/8 to 7/8 of a block, {@code Sols.couche}): the piece takes its place, the layer comes back with it gone.
     */
    boolean isFree(BlockPos pos);

    /** One of the mod's structure blocks. */
    boolean isStructure(BlockPos pos);

    /** A structure block still holding v2 data (an old building kept as it is): no new piece may share it. */
    default boolean holdsOldData(BlockPos pos) {
        return false;
    }

    /** Sturdy terrain a foundation can rest on. Structure blocks never count. */
    boolean isGround(BlockPos pos);

    /**
     * Natural solid terrain a wall half may be buried in: a full block that is not a structure block, a placable, the
     * Claim Block or any block with a block entity (the wall would show a hole once it is gone).
     */
    boolean isTerrain(BlockPos pos);

    /**
     * HeraliZ (24/12, demande du propriétaire : « construire simplement ») : a full block of natural ground (grass, sand, snow, rock...) that a
     * foundation may cut into, one block deep; it comes back when the foundation goes. Never a road, a building or a tree.
     */
    default boolean isDiggable(BlockPos pos) {
        return false;
    }

    /** HeraliZ (24/12) : the trunk of one of the island's trees, felled with an axe. */
    default boolean isTree(BlockPos pos) {
        return false;
    }

    /** Un rocher ou un gros tronc du décor : rien ne l'enlève (24/12) : dit au joueur de construire à côté. */
    default boolean isRock(BlockPos pos) {
        return false;
    }

    /** Dans ce volume, seulement le joueur qui pose (24/12) : « recule un peu », pas « quelqu'un gêne ». */
    default boolean placeurSeul(AABB box) {
        return false;
    }

    /** {@link #placeurSeul}, et il tient debout sur ce plancher : la fondation se pose, il monte dessus. */
    default boolean monte(AABB box, double plancher) {
        return false;
    }

    /**
     * An object meant to stand against a wall ({@code Adosse.Adossable}: the Claim Block and its top, the metal crate).
     * A wall on the edge of the foundation it stands on only needs the outer half of that block: the object closes the
     * inner half (HeraliZ, 26/10: walls could not be built around a Claim Block placed first in a corner).
     */
    default boolean isAdossable(BlockPos pos) {
        return false;
    }

    /** A living entity (player, mob...) overlaps this world-space box. */
    boolean entityIn(AABB box);
}
