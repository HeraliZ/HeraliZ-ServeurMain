package fr.heraliz.noyau.client.leger;

import java.util.SplittableRandom;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;

/**
 * Ce que le joueur peut voir d'un morceau de carte proche (24/12). Dans une maison, la plupart des meubles à moins de 24 blocs sont derrière un mur ou
 * un plancher : leurs soixante-dix faces étaient dessinées pour rien, leur photo suffit. Le morceau est partagé en 64 petites cases de 4 blocs ; à
 * chaque passage, quelques rayons partent de l'œil vers les cases qui ont un meuble (vitres, portes et grilles laissent passer ; quand le joueur
 * bouge, un rayon sur deux part d'où il sera dans une demi-seconde). Tout près, tout est en entier sans rien demander. Un meuble vu reste en entier
 * plusieurs secondes : tourner autour d'un mur ne fait rien clignoter. Quelques millionièmes de seconde par passage.
 */
final class Regard {
    /**
     * En entier sans rien demander, à cette distance de l'œil (blocs). Douze : en courant dans une maison, un meuble que l'on voit à moins de dix blocs n'est
     * alors jamais montré en photo (2 % du temps avec huit).
     */
    static final int PROCHE = 12;
    /** Une case perd ses faces après ce temps sans être vue (ticks) et autant de rayons arrêtés. */
    private static final int MEMOIRE = 100, ARRETES = 24;
    /** Entre deux retours aux photos d'un même morceau (ticks). */
    private static final int ENTRE_DEUX = 160;
    private static final SplittableRandom HASARD = new SplittableRandom(24);
    private static final BlockPos.MutableBlockPos P = new BlockPos.MutableBlockPos();

    /** Cases qui ont un meuble ; cases vues il y a peu ; cases dessinées en entier (au départ : toutes, le temps de regarder). */
    private volatile long occupees;
    private long vues;
    private volatile long entieres = -1L;
    /** Par case : jusqu'à quatre places de meubles (6 bits chacune) et leur nombre (bits 24 et suivants). */
    private final int[] places = new int[64];
    private final int[] quand = new int[64];
    private final byte[] arretes = new byte[64];
    private int curseur, retour;

    Regard(int tick) {
        retour = tick + MEMOIRE;
    }

    private static int petiteCase(BlockPos p) {
        return (p.getY() & 15) >> 2 << 4 | (p.getZ() & 15) >> 2 << 2 | (p.getX() & 15) >> 2;
    }

    /** Fils de construction : le meuble en p est-il à dessiner en entier ? {@code pres} : l'œil est tout près. */
    boolean entier(BlockPos p, boolean pres) {
        int c = petiteCase(p), ici = (p.getY() & 3) << 4 | (p.getZ() & 3) << 2 | p.getX() & 3;
        long b = 1L << c;
        synchronized (this) {
            int v = places[c], n = v >>> 24;
            boolean connue = false;
            for (int i = 0; i < n; i++) connue |= (v >> 6 * i & 63) == ici;
            if (!connue && n < 4) places[c] = v & 0xFFFFFF | ici << 6 * n | n + 1 << 24;
            occupees |= b;
            // posé à l'instant devant le joueur : jamais d'abord en photo
            if (pres && !connue) entieres |= b;
        }
        return (entieres & b) != 0;
    }

    boolean dessineEntier(BlockPos p) {
        return (entieres >>> petiteCase(p) & 1) != 0;
    }

    /** Des meubles en entier que le joueur n'a pas (ou plus) vus : à regarder vite. */
    boolean aRegarder() {
        return (entieres & occupees & ~vues) != 0;
    }

    /** Quelque chose en entier dans ce morceau ? */
    boolean utile() {
        return (entieres & occupees) != 0;
    }

    /** Le morceau vient d'arriver à portée : seulement ce qui a déjà été vu en s'approchant. */
    void arriver() {
        entieres = vues;
    }

    /**
     * Regarde ce morceau ({@code x, y, z} : son coin, en blocs). Rend 1 s'il faut le refaire avec plus de meubles en entier, -1 avec moins, 0 sinon.
     * {@code bouge} faux : le joueur est arrêté, ce qu'il a vu reste vu (un meuble dont un seul coin dépasse serait sinon oublié et retrouvé sans fin) ;
     * ce qu'il n'a jamais vu perd quand même ses faces, une seule fois, quand tout le morceau a été regardé (connexion, réapparition, téléportation : tout
     * y commence en entier).
     */
    int examiner(ClientLevel l, int x, int y, int z, Vec3 oeil, Vec3 bientot, int rayons, int tick, boolean bouge) {
        long o = occupees;
        for (long r = o; r != 0; r &= r - 1) {
            int c = Long.numberOfTrailingZeros(r), v = places[c];
            double a = x + (c & 3) * 4 + (v & 3) + 0.5 - oeil.x, b = y + (c >> 4) * 4 + (v >> 4 & 3) + 0.5 - oeil.y, d = z + (c >> 2 & 3) * 4 + (v >> 2 & 3) + 0.5 - oeil.z;
            if (a * a + b * b + d * d < PROCHE * PROCHE) voir(c, tick);
        }
        for (int i = Math.min(rayons, 2 * Long.bitCount(o)); i > 0; i--) {
            // case suivante parmi celles qui ont un meuble
            long reste = o >>> curseur;
            curseur = reste == 0 ? Long.numberOfTrailingZeros(o) : curseur + Long.numberOfTrailingZeros(reste);
            int c = curseur, v = places[c], n = v >>> 24;
            curseur = curseur + 1 & 63;
            if (n == 0) continue;
            int p = v >> 6 * HASARD.nextInt(n) & 63;
            // un point au hasard sur le meuble ou juste à côté : un bout qui dépasse d'un mur finit toujours par être trouvé
            double a = x + (c & 3) * 4 + (p & 3) - 0.4 + 1.8 * HASARD.nextDouble(), b = y + (c >> 4) * 4 + (p >> 4 & 3) + 0.1 + 1.5 * HASARD.nextDouble(),
                    d = z + (c >> 2 & 3) * 4 + (p >> 2 & 3) - 0.4 + 1.8 * HASARD.nextDouble();
            if (libre(l, (i & 1) == 0 ? oeil : bientot, a, b, d)) voir(c, tick);
            else if (!bouge && (vues >>> c & 1) != 0) continue;
            else if (arretes[c] < ARRETES) arretes[c]++;
            else if (tick - quand[c] > MEMOIRE) vues &= ~(1L << c);
        }
        long voulues = vues & o;
        if ((voulues & ~entieres) != 0) {
            entieres |= voulues;
            return 1;
        }
        if (tick >= retour) {
            long trop = entieres & o & ~voulues, sures = trop;
            for (long r = trop; r != 0; r &= r - 1) {
                int c = Long.numberOfTrailingZeros(r);
                if (arretes[c] < ARRETES) sures &= ~(1L << c);       // pas encore assez regardée
            }
            if (sures != 0 && (bouge || sures == trop)) {
                entieres &= ~sures;
                retour = tick + ENTRE_DEUX;
                return -1;
            }
        }
        return 0;
    }

    private void voir(int c, int tick) {
        vues |= 1L << c;
        quand[c] = tick;
        arretes[c] = 0;
    }

    /** Aucun bloc plein entre o et ce point (dont le bloc lui-même) ? Parcours des blocs traversés. */
    static boolean libre(ClientLevel l, Vec3 o, double x, double y, double z) {
        double dx = x - o.x, dy = y - o.y, dz = z - o.z;
        int i = Mth.floor(o.x), j = Mth.floor(o.y), k = Mth.floor(o.z), fi = Mth.floor(x), fj = Mth.floor(y), fk = Mth.floor(z);
        int si = dx > 0 ? 1 : -1, sj = dy > 0 ? 1 : -1, sk = dz > 0 ? 1 : -1;
        double pi = dx == 0 ? 1e9 : Math.abs(1 / dx), pj = dy == 0 ? 1e9 : Math.abs(1 / dy), pk = dz == 0 ? 1e9 : Math.abs(1 / dz);
        double ti = dx == 0 ? 1e9 : (dx > 0 ? i + 1 - o.x : o.x - i) * pi, tj = dy == 0 ? 1e9 : (dy > 0 ? j + 1 - o.y : o.y - j) * pj, tk = dz == 0 ? 1e9 : (dz > 0 ? k + 1 - o.z : o.z - k) * pk;
        for (int n = Math.abs(fi - i) + Math.abs(fj - j) + Math.abs(fk - k); ; n--) {
            BlockState s = l.getBlockState(P.set(i, j, k));
            if (s.isSolidRender(l, P)) return false;
            if (n <= 0) return true;
            if (ti < tj && ti < tk) {
                i += si;
                ti += pi;
            } else if (tj < tk) {
                j += sj;
                tj += pj;
            } else {
                k += sk;
                tk += pk;
            }
        }
    }
}
