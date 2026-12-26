package fr.heralisz.utils.zombies;

import fr.heraliz.noyau.api.Sols;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.PathNavigationRegion;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.pathfinder.BlockPathTypes;
import net.minecraft.world.level.pathfinder.Node;
import net.minecraft.world.level.pathfinder.WalkNodeEvaluator;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.Arrays;

/**
 * Ce que nos zombies voient du terrain quand ils cherchent leur chemin (26/12, essai du comportement sur la nouvelle île : 71 zombies
 * sur 386 n'arrivaient jamais). Deux erreurs de Minecraft sur nos blocs, corrigées pour les seuls zombies HeraliZ :
 * <ul>
 *     <li><b>meubles pris pour du vide</b> : Minecraft laisse passer un chemin dans tout bloc dont la forme ne remplit pas sa case, sauf
 *     si le bloc dit le contraire. La plupart de nos objets (bancs, tables, barricades, conteneurs, épaves) ne le disent pas : le chemin
 *     traversait le banc, et le zombie poussait dessus sans fin. Ici, une forme qui dépasse {@value #BAS} bloc là où passe le corps ferme
 *     la case, quel que soit le mod ;</li>
 *     <li><b>sol en couches</b> : la hauteur d'une case était lue sur le bloc du dessous, sans la couche posée dedans. Une marche de 0,625
 *     à 0,875 bloc (plus haute que le pas de 0,6) passait pour plate : le zombie ne sautait pas et restait contre la pente.</li>
 * </ul>
 * Et un coût : pour chaque case où l'on marche, Minecraft relit ses 26 voisines (feu, cactus, eau au bord), la moitié du temps d'un calcul
 * (profil du 26/12 : 0,44 ms par calcul). Avec {@code chemins_legers}, seule la case elle-même compte : un zombie n'entre toujours ni
 * dans le feu ni dans un cactus, mais il peut passer juste à côté, et longe l'eau sans détour.
 * <p>Une recherche s'arrête à {@code calcul_max_ms} de vrai travail et rend le meilleur bout de chemin trouvé, comme lorsque Minecraft atteint
 * son nombre de cases (26/12 : quelques calculs isolés de 12 à 17 ms en jeu, pour 0,3 à 1 d'habitude).
 * <p>La nature de chaque état de bloc est jugée une fois et gardée (un octet par état) : une lecture de bloc de plus par case regardée.
 * Interrupteur : {@code terrain_precis} (relu au début de chaque recherche ; false : Minecraft tel quel). Fil serveur seulement.
 */
final class EvaluateurZombie extends WalkNodeEvaluator {
    /** Une forme plus basse que ça (débris, tapis, rebord) n'arrête pas un pas. */
    private static final double BAS = 0.3;
    /** Bords de la colonne où passe un corps de 0,6 de large au milieu de sa case. */
    private static final double A = 0.2, B = 0.8;
    private static final byte INCONNU = 0, LIBRE = 1, GENE = 2, PLAT = 3;
    private static byte[] nature = new byte[0];

    private boolean precis, legers, coupe;
    /** Temps permis à cette recherche (ns, 0 : sans borne), son début, l'heure où regarder si elle l'a pris, et cases regardées. */
    private long permis, debut, limite;
    private int vues;
    private final BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();

    @Override
    public void prepare(PathNavigationRegion region, Mob m) {
        super.prepare(region, m);
        precis = ZombiesConfig.TERRAIN_PRECIS.get();
        legers = ZombiesConfig.CHEMINS_LEGERS.get() && !CheminsZombies.cibleDansEau(m);
        permis = (long) (ZombiesConfig.CALCUL_MAX_MS.get() * 1_000_000.0);
        debut = System.nanoTime();
        limite = permis;
        coupe = false;
        vues = 0;
    }

    /** Recherche trop longue : plus aucune case voisine, Minecraft finit sur ce qu'il a déjà. L'heure n'est lue qu'une case sur huit. */
    @Override
    public int getNeighbors(Node[] voisines, Node n) {
        if (coupe) return 0;
        if (permis > 0 && (++vues & 7) == 0) {
            long ecoule = System.nanoTime() - debut;
            if (ecoule > limite) {
                // le serveur a pu être arrêté entre-temps (pause de Java, machine occupée) : seul son vrai travail compte
                long vrai = CheminsZombies.travail();
                if (vrai < 0 || vrai >= permis) {
                    coupe = true;
                    CheminsZombies.coupee();
                    return 0;
                }
                limite = ecoule + permis - vrai;
            }
        }
        return super.getNeighbors(voisines, n);
    }

    /** Vraie hauteur du sol de la case : la couche ou le plateau bas posé dedans, sinon le dessus du bloc du dessous. */
    @Override
    protected double getFloorLevel(BlockPos p) {
        double y = super.getFloorLevel(p);
        return precis ? Math.max(y, sol(level, p)) : y;
    }

    @Override
    public BlockPathTypes getBlockPathType(BlockGetter l, int x, int y, int z) {
        BlockPathTypes t = legers ? sansVoisines(l, x, y, z) : super.getBlockPathType(l, x, y, z);
        if (!precis || t != BlockPathTypes.WALKABLE && t != BlockPathTypes.OPEN) return t;
        return nature(l.getBlockState(new BlockPos(x, y, z))) == GENE ? BlockPathTypes.BLOCKED : t;
    }

    /** Comme {@code WalkNodeEvaluator.getBlockPathTypeStatic}, sans la relecture des 26 cases voisines. */
    private BlockPathTypes sansVoisines(BlockGetter l, int x, int y, int z) {
        BlockPathTypes t = getBlockPathTypeRaw(l, m.set(x, y, z));
        if (t != BlockPathTypes.OPEN || y <= l.getMinBuildHeight()) return t;
        BlockPathTypes sous = getBlockPathTypeRaw(l, m.set(x, y - 1, z));
        return switch (sous) {
            case WALKABLE, OPEN, WATER, LAVA -> BlockPathTypes.OPEN;
            case DAMAGE_FIRE, DAMAGE_OTHER, STICKY_HONEY, DAMAGE_CAUTIOUS -> sous;
            case POWDER_SNOW -> BlockPathTypes.DANGER_POWDER_SNOW;
            default -> BlockPathTypes.WALKABLE;
        };
    }

    /** Hauteur des pieds sur ce qui est posé DANS la case (couche, plateau bas), −∞ s'il n'y a rien où marcher. */
    static double sol(BlockGetter l, BlockPos p) {
        BlockState s = l.getBlockState(p);
        if (s.isAir()) return Double.NEGATIVE_INFINITY;
        if (Sols.couche(s)) return p.getY() + Sols.hauteur(s);
        if (nature(s) != PLAT) return Double.NEGATIVE_INFINITY;
        return p.getY() + s.getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO).max(Direction.Axis.Y, 0.5, 0.5);
    }

    private static byte nature(BlockState s) {
        if (s.isAir()) return LIBRE;
        int id = Block.getId(s);
        if (id >= nature.length) nature = Arrays.copyOf(nature, Math.max(id + 1, Math.max(4096, nature.length * 2)));
        byte n = nature[id];
        if (n == INCONNU) nature[id] = n = juger(s);
        return n;
    }

    private static byte juger(BlockState s) {
        // forme qui dépend du monde (pièces de base) : ces blocs disent déjà eux-mêmes si l'on y passe
        if (s.getBlock().hasDynamicShape() || Sols.couche(s)) return LIBRE;
        VoxelShape f;
        try {
            f = s.getCollisionShape(EmptyBlockGetter.INSTANCE, BlockPos.ZERO);
        } catch (RuntimeException ex) {
            return LIBRE;   // un bloc d'un autre mod qui veut un vrai monde : comme Minecraft
        }
        if (f.isEmpty()) return LIBRE;
        double haut = 0;
        for (AABB b : f.toAabbs()) {
            if (b.maxX > A && b.minX < B && b.maxZ > A && b.minZ < B) haut = Math.max(haut, b.maxY);
        }
        if (haut <= 0) return LIBRE;
        // un plateau bas et plat sous tout le corps : on marche dessus
        boolean plat = haut <= 0.6 && couvre(f, haut);
        return plat ? PLAT : haut > BAS ? GENE : LIBRE;
    }

    /** Le dessus est à cette hauteur sous tout le corps. */
    private static boolean couvre(VoxelShape f, double haut) {
        for (double x = 0.25; x < 0.8; x += 0.25) {
            for (double z = 0.25; z < 0.8; z += 0.25) {
                if (Math.abs(f.max(Direction.Axis.Y, x, z) - haut) > 0.01) return false;
            }
        }
        return true;
    }
}
