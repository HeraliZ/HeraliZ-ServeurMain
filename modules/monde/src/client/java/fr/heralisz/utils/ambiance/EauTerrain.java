package fr.heralisz.utils.ambiance;

import java.util.Arrays;
import me.jellysquid.mods.sodium.client.render.chunk.terrain.DefaultTerrainRenderPasses;
import me.jellysquid.mods.sodium.client.render.chunk.terrain.material.DefaultMaterials;
import me.jellysquid.mods.sodium.client.render.chunk.terrain.material.Material;
import me.jellysquid.mods.sodium.client.render.chunk.vertex.format.ChunkVertexEncoder;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.tags.FluidTags;

/**
 * Dessus de l'eau, marqué une fois quand Embeddium construit un morceau de carte, pour l'eau vivante du programme du terrain ({@code shaders/terrain}) : un bit
 * libre de la « matière » dit « c'est le dessus de l'eau », et chaque coin porte sa profondeur dans les trois derniers bits de sa hauteur (moins de 4 mm : rien ne
 * bouge à l'oeil, et deux carrés voisins écrivent la même chose au même coin). Rien ne grossit en mémoire ; le programme d'origine d'Embeddium n'en voit rien.
 */
public final class EauTerrain {
    private EauTerrain() {}

    /** Profondeur la plus grande cherchée, en blocs. */
    private static final int FOND = 14;
    /** Colonnes d'un morceau de carte et de son tour. */
    private static final int COTE = 18;
    /** Une mesure ne sert pas plus longtemps que cela (ms) : le temps de construire un morceau de carte. */
    private static final long DUREE = 200;

    private static final class DessusEau extends Material {
        DessusEau(Material m) {
            super(m.pass, m.alphaCutoff, m.mipped);
        }

        @Override
        public int bits() {
            return super.bits() & 7 | 128;
        }
    }

    private static final Material DESSUS = new DessusEau(DefaultMaterials.TRANSLUCENT);

    /** Profondeurs déjà mesurées autour d'un morceau de carte, pour une hauteur d'eau. Un par fil de construction. */
    public static final class Profondeurs {
        private final byte[] fonds = new byte[COTE * COTE];
        private final BlockPos.MutableBlockPos ici = new BlockPos.MutableBlockPos();
        private int cx, cz, y;
        private long depuis;

        private void preparer(BlockPos p) {
            int x = p.getX() >> 4, z = p.getZ() >> 4;
            long t = System.currentTimeMillis();
            if (x == cx && z == cz && y == p.getY() && t - depuis < DUREE) return;
            cx = x;
            cz = z;
            y = p.getY();
            depuis = t;
            Arrays.fill(fonds, (byte) -1);
        }

        /** Blocs d'eau sous la surface dans cette colonne (coordonnées dans le morceau, -1 à 16) ; 0 : pas d'eau. */
        private int fond(ClientLevel l, int x, int z) {
            int o = (z + 1) * COTE + x + 1, f = fonds[o];
            if (f >= 0) return f;
            f = 0;
            while (f < FOND && l.getFluidState(ici.set((cx << 4) + x, y - f, (cz << 4) + z)).is(FluidTags.WATER)) f++;
            fonds[o] = (byte) f;
            return f;
        }
    }

    /** Marque le dessus d'un bloc d'eau. sommets : ses quatre coins, dans le repère du morceau de carte ; place : le bloc. */
    public static Material marquer(Material m, ChunkVertexEncoder.Vertex[] sommets, BlockPos place, Profondeurs p) {
        ClientLevel l = Minecraft.getInstance().level;
        if (l == null || m.pass != DefaultTerrainRenderPasses.TRANSLUCENT) return m;
        p.preparer(place);
        for (ChunkVertexEncoder.Vertex v : sommets) {
            int x = Math.round(v.x), z = Math.round(v.z), total = 0;
            boolean bord = false;
            for (int k = 0; k < 4; k++) {
                int f = p.fond(l, x - (k & 1), z - (k >> 1));
                bord |= f == 0;
                total += f;
            }
            v.y = (float) (Math.floor((v.y + 8.0) * 256.0) / 256.0 - 8.0 + (cran(bord ? 0 : total) + 0.5) / 2048.0);
        }
        return DESSUS;
    }

    /** Cran de profondeur, 0 (bord) à 7 : PROFONDEUR de terrain.vsh. total : somme de quatre colonnes. */
    private static int cran(int total) {
        return total == 0 ? 0 : total < 6 ? 1 : total < 10 ? 2 : total < 16 ? 3 : total < 26 ? 4 : total < 42 ? 5 : total < 54 ? 6 : 7;
    }
}
