package fr.heraliz.crac.bases;

import fr.heraliz.crac.terrains.Essai;
import fr.heraliz.crac.terrains.Terrain;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTest;
import net.minecraft.gametest.framework.GameTestAssertException;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.gametest.GameTestHolder;
import net.minecraftforge.gametest.PrefixGameTestTemplate;

/** /rtp avec des terrains de clan. */
@GameTestHolder("crac_terrains")
@PrefixGameTestTemplate(false)
public final class VersTerrainGameTests {
    private VersTerrainGameTests() {
    }

    /** Dans les quatre sens, l'arrivée est devant l'entrée, hors du carré, tournée vers lui ; une place bouchée en laisse une autre. */
    @GameTest(template = "vide", batch = "terrains", timeoutTicks = 400)
    public static void devantLEntree(GameTestHelper h) {
        Essai e = new Essai(h, 0, Direction.SOUTH, Direction.WEST, Direction.NORTH, Direction.EAST);
        for (Terrain t : List.of(e.t(0), e.t(1), e.t(2), e.t(3))) {   // tout ce que l'arrivée veut voir chargé
            BlockPos d = t.monde(Terrain.rayon(), 0, Terrain.cote() + 2);
            for (int x = (d.getX() >> 4) - 2; x <= (d.getX() >> 4) + 2; x++) {
                for (int z = (d.getZ() >> 4) - 2; z <= (d.getZ() >> 4) + 2; z++) {
                    e.level.setChunkForced(x, z, true);
                    e.level.getChunk(x, z);
                }
            }
        }
        h.startSequence().thenIdle(20).thenExecute(() -> {
            for (int i = 0; i < 4; i++) {
                arriver(e, e.t(i));
            }
        }).thenSucceed();
    }

    /** Pareil devant des terrains de 41 blocs de côté ({@code TaillesGameTests}). */
    @GameTest(template = "vide", batch = "terrains_grands", timeoutTicks = 400)
    public static void devantLEntreeEnGrand(GameTestHelper h) {
        egalCote();
        devantLEntree(h);
    }

    private static void egalCote() {
        vrai(Terrain.cote() == 41, "côté : " + Terrain.cote());
    }

    private static void arriver(Essai e, Terrain t) {
        for (int x = Terrain.rayon() - 10; x <= Terrain.rayon() + 10; x++) {
            for (int z = Terrain.cote() - 1; z <= Terrain.cote() + 7; z++) {
                BlockPos sol = t.monde(x, 0, z);
                e.level.setBlock(sol, Blocks.STONE.defaultBlockState(), 2);
                for (int y; (y = e.level.getHeight(Heightmap.Types.MOTION_BLOCKING_NO_LEAVES, sol.getX(), sol.getZ()) - 1) > sol.getY(); ) {
                    e.level.setBlock(sol.atY(y), Blocks.AIR.defaultBlockState(), 2);   // restes d'un autre essai, plus haut
                }
            }
        }
        BlockPos premiere = null;
        for (int essai = 0; essai < 2; essai++) {
            VersTerrain.Arrivee a = VersTerrain.arrivee(e.level, e.chef, List.of(t));
            vrai(a != null, t.sens() + " : aucune place");
            BlockPos p = BlockPos.containing(a.pos()), l = t.local(p);
            vrai(l.getZ() > Terrain.cote() && l.getZ() <= Terrain.cote() + 8 && Math.abs(l.getX() - Terrain.rayon()) <= 5 && l.getY() == 1,
                t.sens() + " : arrivée en " + l.toShortString());
            Vec3 regard = Vec3.directionFromRotation(0, a.lacet());
            vrai(regard.dot(Vec3.atLowerCornerOf(t.sens().getOpposite().getNormal())) > 0.99, t.sens() + " : dos au terrain");
            if (premiere != null) {
                vrai(!p.equals(premiere), t.sens() + " : arrivée dans l'eau");
                e.level.setBlock(premiere.below(), Blocks.STONE.defaultBlockState(), 2);
            } else {
                premiere = p;
                e.level.setBlock(p.below(), Blocks.WATER.defaultBlockState(), 2);
            }
        }
    }

    private static void vrai(boolean b, String sinon) {
        if (!b) {
            throw new GameTestAssertException(sinon);
        }
    }
}
