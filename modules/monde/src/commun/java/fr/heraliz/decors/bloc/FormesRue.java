package fr.heraliz.decors.bloc;

import java.util.Map;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/** Écrit par modules/monde/outils/rue/fabriquer.py : ne pas modifier à la main. Cases des palmiers, collisions des props de la rue et du désert. */
public final class FormesRue {
    private FormesRue() {}

    /** Couronnes de palmier, vues vers le nord : décalage de chaque case depuis le cœur (x, y, z). */
    public static final int[][][] COURONNES = {
            {{0, 0, 0}, {0, -2, -1}, {-2, -1, -1}, {0, -1, 2}, {2, -1, 2}, {-1, 0, -2}, {1, 0, -2}, {-2, 0, 1}, {-1, 1, -1},
            {1, 1, -1}, {-3, 1, 0}, {2, 1, 0}, {1, 1, 2}, {0, 2, 0}},
            {{0, 0, 0}, {-1, -1, -2}, {2, -1, 1}, {1, 0, -2}, {-2, 0, 0}, {1, 0, 1}, {-1, 0, 2}, {1, 0, 3}, {2, 1, -1}, {0, 1, 0}},
            {{0, 0, 0}, {0, -1, -2}, {0, -1, -1}, {1, -1, 0}, {-1, -1, 1}, {-1, 0, -2}, {1, 0, -2}, {-2, 0, -1}, {2, 0, 0},
            {0, 0, 2}, {0, 1, -1}, {0, 1, 1}}
    };

    /** Troncs penchés : cases avancées vers « facing » et hauteur de chaque morceau (courbe légère, courbe forte). */
    public static final int[][][] COURBES = {
            {{0, 0}, {1, 1}, {1, 2}, {1, 3}, {1, 4}},
            {{0, 0}, {1, 1}, {1, 2}, {2, 3}, {2, 4}, {2, 5}, {2, 6}}
    };

    /** Collision de chaque morceau de tronc penché, vers le nord. */
    static final double[][][] TRONC_PENCHE = {
            {{4.5, 0, 2.9, 11.5, 8, 9.9}, {4.5, 8, 0, 11.5, 16, 6.9}},
            {{4.5, 0, 13.2, 11.5, 8, 16}, {4.5, 8, 11, 11.5, 16, 16}},
            {{4.5, 0, 9.1, 11.5, 8, 16}, {4.5, 8, 7.5, 11.5, 16, 14.5}},
            {{4.5, 0, 6.3, 11.5, 8, 13.3}, {4.5, 8, 5.4, 11.5, 16, 12.4}},
            {{4.5, 0, 4.8, 11.5, 8, 11.8}, {4.5, 8, 4.5, 11.5, 16, 11.5}},
            {{4.5, 0, 2, 11.5, 8, 9}, {4.5, 8, 0, 11.5, 16, 4.4}},
            {{4.5, 0, 9.3, 11.5, 8, 16}, {4.5, 8, 5.5, 11.5, 16, 12.5}},
            {{4.5, 0, 2.1, 11.5, 8, 9.1}, {4.5, 8, 0, 11.5, 16, 6.2}},
            {{4.5, 0, 12.6, 11.5, 8, 16}, {4.5, 8, 10.4, 11.5, 16, 16}},
            {{4.5, 0, 8.6, 11.5, 8, 15.6}, {4.5, 8, 7.1, 11.5, 16, 14.1}},
            {{4.5, 0, 6, 11.5, 8, 13}, {4.5, 8, 5.2, 11.5, 16, 12.2}},
            {{4.5, 0, 4.7, 11.5, 8, 11.7}, {4.5, 8, 4.5, 11.5, 16, 11.5}}
    };

    /** Boîtes de collision des objets, vus de face (pixels ; z = 16 devant). */
    public static final Map<String, double[][]> BOITES = Map.ofEntries(
            Map.entry("_", new double[][] {{0, 0, 0, 16, 16, 16}}));

    static VoxelShape forme(double[][] boites) {
        VoxelShape v = Shapes.empty();
        for (double[] b : boites) v = Shapes.or(v, Deco.boite(b[0], b[1], b[2], b[3], b[4], b[5]));
        return v.optimize();
    }
}
