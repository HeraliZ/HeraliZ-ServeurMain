package fr.heraliz.noyau.client.leger;

import java.util.Arrays;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.Consumer;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.world.level.levelgen.Heightmap;
import net.minecraft.world.phys.Vec3;

/**
 * De près, de loin, à l'horizon ? Les objets et les arbres sont cuits dans le terrain : leur version est choisie quand leur morceau de carte
 * (16 blocs) se construit. Ici on retient ce choix par morceau et par {@link Famille}, et on fait reconstruire ceux dont le joueur s'est
 * approché ou éloigné : les plus proches d'abord, quelques-uns à la fois, par les fils d'arrière-plan (l'image ne s'arrête jamais).
 * <p>
 * {@link #MARGE} blocs d'écart entre l'aller et le retour : marcher sur la limite ne fait rien clignoter. Rien n'est calculé à chaque image.
 * <p>
 * Un arbre déborde sur les morceaux voisins, mais change en entier : il suit le morceau de son pied. Les morceaux ne se refaisant pas à la même
 * image, le changement se fait en deux temps, jamais un trou : en s'approchant, d'abord les branches des voisins, puis le morceau du pied quitte sa
 * version de loin ; en s'éloignant, l'inverse. Entre les deux, un bout de feuillage est dessiné deux fois au même endroit.
 */
public final class Morceaux {
    private Morceaux() {}

    static final int ENTIER = 0, LOIN = 1, HORIZON = 2, CACHE = 3;
    private static final int MARGE = 8;
    /** Reconstructions au plus à chaque passage (tous les 2 ticks) : vers plus de détail, vers moins. */
    private static final int VERS_PRES = 8, VERS_LOIN = 3;
    /** Attente entre les deux temps d'un arbre (ticks), en s'approchant et en s'éloignant (là, plusieurs changements se font d'un coup). */
    private static final int SUITE_PRES = 12, SUITE_LOIN = 40;
    /** Sans vrai déplacement depuis ce temps (ticks), le joueur est arrêté : ce qu'il voit ne change plus. */
    private static final int IMMOBILE = 60;
    /** Au-delà, un morceau dont la carte n'est plus chargée est oublié. */
    private static final double OUBLI = 128 * 128;
    private static final long[] AUCUN = {};

    /** Un morceau de carte qui a au moins un objet à plusieurs versions, ou un bout d'arbre dont le pied est à côté. */
    private static final class Morceau {
        final ClientLevel monde;
        final int x, y, z;
        /** Par famille : niveau des objets dont le pied est ici, dessinés ici, et de leurs bouts chez les voisins ; -1 : aucun vu. */
        final byte[] niveaux = new byte[Famille.MAX], bouts = new byte[Famille.MAX];
        /** Morceaux où débordent des arbres dont le pied est ici. */
        volatile long[] voisins = AUCUN;
        /** Un objet attendait encore sa version légère (elle se calcule juste après le lancement) : dessiné en entier. */
        volatile boolean attend;
        /** À refaire à partir de ce tick (0 : non), pour gagner du détail ? */
        int refaire;
        boolean plus;
        /** Tick du deuxième temps d'un changement (0 : aucun en cours), et son sens : on s'approche, ou on s'éloigne. */
        int suite;
        boolean approche;
        /** Meubles de ce morceau que le joueur peut voir (null : aucun meuble vu en construisant). */
        volatile Regard regard;

        Morceau(ClientLevel monde, long cle) {
            this.monde = monde;
            x = SectionPos.x(cle);
            y = SectionPos.y(cle);
            z = SectionPos.z(cle);
            Arrays.fill(niveaux, (byte) -1);
            Arrays.fill(bouts, (byte) -1);
        }

        /** Carré de la distance entre l'œil et le bord le plus proche. */
        double carre(Vec3 o) {
            double a = ecart(o.x, x << 4), b = ecart(o.y, y << 4), c = ecart(o.z, z << 4);
            return a * a + b * b + c * c;
        }

        private static double ecart(double v, int min) {
            return v < min ? min - v : v > min + 16 ? v - min - 16 : 0;
        }

        void voisin(long cle) {
            for (long v : voisins) if (v == cle) return;
            synchronized (this) {
                long[] v = voisins;
                for (long x : v) if (x == cle) return;
                v = Arrays.copyOf(v, v.length + 1);
                v[v.length - 1] = cle;
                voisins = v;
            }
        }

        void demander(int tick, boolean pourPlus) {
            refaire = refaire == 0 ? tick : Math.min(refaire, tick);
            plus |= pourPlus;
        }
    }

    /** Rempli par les fils qui construisent le terrain. */
    private static final Map<Long, Morceau> MORCEAUX = new ConcurrentHashMap<>();
    private static final Morceau[] CHOISIS = new Morceau[VERS_PRES + VERS_LOIN];
    private static final double[] CARRES = new double[VERS_PRES + VERS_LOIN];
    private static final double[][] SEUILS = new double[Famille.MAX][2];
    private static int ticks;
    /** Où était l'œil à son dernier vrai déplacement (deux blocs), et quand. */
    private static Vec3 repere = Vec3.ZERO;
    private static int deplace;
    /** Tout en entier à toute distance ({@code /legers non}). */
    static volatile boolean entiers;
    /** Familles pas dessinées du tout (mesures automatiques seulement). */
    static final boolean[] CACHEES = new boolean[Famille.MAX];
    /** Terrain en vraies marches à toute distance (mesures automatiques seulement). */
    private static volatile boolean marches;

    /** Compteur de ticks du joueur (fils de construction : à un tick près). */
    static int tickActuel() {
        return ticks;
    }

    private static Morceau morceau(long cle, ClientLevel l) {
        Morceau m = MORCEAUX.get(cle);
        return m != null && m.monde == l ? m : MORCEAUX.compute(cle, (c, a) -> a != null && a.monde == l ? a : new Morceau(l, c));
    }

    /**
     * Niveau de l'objet en pos, dont le pied est en {@code pied} (fils de construction du terrain). {@code attend} : sa version légère n'est pas encore
     * prête. De près, un meuble que le joueur ne peut pas voir reste à LOIN ({@link Regard}).
     */
    static int niveau(BlockPos pos, BlockPos pied, Famille f, boolean attend) {
        int i = impose(f);
        if (i >= 0) return i;
        Minecraft mc = Minecraft.getInstance();
        long ici = SectionPos.asLong(pos), la = pied == pos ? ici : SectionPos.asLong(pied);
        Morceau m = morceau(la, mc.level);
        int r = f.rang, n = m.niveaux[r];
        if (n < 0) {
            n = choisir(-1, m.carre(mc.gameRenderer.getMainCamera().getPosition()), f.seuil(1), f.seuil(2));
            m.bouts[r] = (byte) n;
            m.niveaux[r] = (byte) n;
        }
        if (la != ici) {
            m.voisin(ici);
            n = m.bouts[r];
        }
        if (f == Famille.DECOR) {
            Regard g = m.regard;
            if (g == null) {
                synchronized (m) {
                    if ((g = m.regard) == null) m.regard = g = new Regard(ticks);
                }
            }
            Vec3 o = mc.gameRenderer.getMainCamera().getPosition();
            double x = pos.getX() + 0.5 - o.x, y = pos.getY() + 0.5 - o.y, z = pos.getZ() + 0.5 - o.z;
            boolean entier = g.entier(pos, x * x + y * y + z * z < Regard.PROCHE * Regard.PROCHE);
            if (n == ENTIER && !entier) n = LOIN;
        }
        if (attend && n > 0) m.attend = true;
        return n;
    }

    /** Le morceau de pos est-il assez proche pour que cette famille y soit en entier ? */
    static boolean pres(BlockPos pos, Famille f) {
        Morceau m = MORCEAUX.get(SectionPos.asLong(pos));
        return m != null && impose(f) < 0 && m.niveaux[f.rang] == ENTIER;
    }

    /** Niveau imposé, ou -1 : selon la distance. */
    private static int impose(Famille f) {
        return CACHEES[f.rang] ? CACHE : entiers || marches && f == Famille.SOL ? ENTIER : -1;
    }

    /** Quelque chose au-dessus de pos (toit, étage, tunnel) : objet d'intérieur, caché par ses murs vu de loin. */
    static boolean sousUnToit(BlockPos pos) {
        ClientLevel l = Minecraft.getInstance().level;
        return l != null && l.getHeight(Heightmap.Types.MOTION_BLOCKING, pos.getX(), pos.getZ()) > pos.getY() + 2;
    }

    /**
     * Tout en entier, ou selon la distance ; familles cachées ; terrain sans pentes ({@link SolLointain}). La carte autour du joueur est refaite si
     * quelque chose change.
     */
    static void imposer(boolean tousEntiers, boolean enMarches, List<Famille> cachees) {
        boolean change = entiers != tousEntiers || marches != enMarches;
        entiers = tousEntiers;
        marches = enMarches;
        for (Famille f : Famille.TOUTES) {
            if (f == null) continue;
            boolean c = cachees.contains(f);
            change |= CACHEES[f.rang] != c;
            CACHEES[f.rang] = c;
        }
        if (change) refaireTout();
    }

    /** Toute la carte autour du joueur se redessine. */
    static void refaireTout() {
        Minecraft mc = Minecraft.getInstance();
        mc.execute(() -> {
            MORCEAUX.clear();
            if (mc.level != null) mc.levelRenderer.allChanged();
        });
    }

    /** Niveau dessiné en ce moment en pos ({@code /legers}). */
    static int dessine(BlockPos pos, BlockPos pied, Famille f) {
        long ici = SectionPos.asLong(pos), la = SectionPos.asLong(pied);
        Morceau m = MORCEAUX.get(la);
        int n = m == null ? -1 : (la == ici ? m.niveaux : m.bouts)[f.rang];
        int i = impose(f);
        if (i >= 0) return i;
        if (n == ENTIER && f == Famille.DECOR && m.regard != null && !m.regard.dessineEntier(pos)) return LOIN;
        return Math.max(ENTIER, n);
    }

    /** Niveau voulu, d'après celui d'avant (-1 : premier choix) et la distance. */
    private static int choisir(int avant, double carre, double loin, double horizon) {
        int n = 0;
        for (int k = 1; k <= 2; k++) {
            double s = k == 1 ? loin : horizon;
            if (s == Double.MAX_VALUE) continue;
            // monter d'un niveau demande MARGE blocs de plus que d'en redescendre
            s += avant < 0 ? MARGE / 2.0 : avant < k ? MARGE : 0;
            if (carre > s * s) n = k;
        }
        return n;
    }

    /** À chaque tick du joueur. */
    static void tick() {
        Minecraft mc = Minecraft.getInstance();
        ClientLevel l = mc.level;
        if (l == null) {
            if (!MORCEAUX.isEmpty()) MORCEAUX.clear();
            return;
        }
        if (++ticks % 2 != 0 || MORCEAUX.isEmpty() || entiers) return;
        for (Famille f : Famille.TOUTES) {
            if (f == null) continue;
            SEUILS[f.rang][0] = f.seuil(1);
            SEUILS[f.rang][1] = f.seuil(2);
        }
        boolean arrivees = Legers.toutArrive();
        Vec3 o = mc.gameRenderer.getMainCamera().getPosition(), bientot = bientot(mc, l, o);
        if (o.distanceToSqr(repere) > 4) {
            repere = o;
            deplace = ticks;
        }
        int pres = 0, loin = 0;
        for (Iterator<Morceau> it = MORCEAUX.values().iterator(); it.hasNext(); ) {
            Morceau m = it.next();
            double carre = m.carre(o);
            if (m.monde != l || carre > OUBLI && !l.getChunkSource().hasChunk(m.x, m.z)) {
                it.remove();
                continue;
            }
            decider(m, carre, l);
            regarder(m, carre, l, o, bientot);
            if (m.attend && arrivees) m.demander(ticks, false);
            if (m.refaire == 0 || m.refaire > ticks) continue;
            // les plus proches d'abord ; rangés à part : ceux qui gagnent du détail, ceux qui en perdent
            if (m.plus) pres = placer(m, carre, 0, pres, VERS_PRES);
            else loin = placer(m, carre, VERS_PRES, loin, VERS_LOIN);
        }
        refaire(mc, 0, pres);
        refaire(mc, VERS_PRES, loin);
    }

    /** Ce morceau change-t-il de version ? Meubles et plantes tiennent dans leur morceau : d'un coup ; arbres qui débordent : en deux temps. */
    private static void decider(Morceau m, double carre, ClientLevel l) {
        int a = Famille.ARBRES.rang;
        boolean deborde = m.voisins.length > 0;
        for (int r = 0; r < Famille.MAX; r++) {
            int avant = m.niveaux[r];
            if (avant < 0 || r == a && deborde) continue;
            int n = choisir(avant, carre, SEUILS[r][0], SEUILS[r][1]);
            if (n == avant) continue;
            m.niveaux[r] = m.bouts[r] = (byte) n;
            Regard g = r == Famille.DECOR.rang ? m.regard : null;
            if (g != null && (n == ENTIER || avant == ENTIER)) {
                // meubles : rien à refaire si aucun n'est (ou n'était) dessiné en entier
                if (n == ENTIER) g.arriver();
                if (!g.utile()) continue;
            }
            m.demander(ticks, n < avant);
        }
        if (deborde && m.niveaux[a] >= 0) arbres(m, a, carre, l);
    }

    /** Meubles d'un morceau proche, ou qui va l'être : lesquels le joueur peut-il voir ? Plus de rayons tout près. */
    private static void regarder(Morceau m, double carre, ClientLevel l, Vec3 o, Vec3 bientot) {
        Regard g = m.regard;
        double d = SEUILS[Famille.DECOR.rang][0] + 2 * MARGE;
        if (g == null || carre > d * d || m.niveaux[Famille.DECOR.rang] < 0) return;
        int r = g.examiner(l, m.x << 4, m.y << 4, m.z << 4, o, bientot, carre < 144 ? 16 : g.aRegarder() ? 8 : 3, ticks, ticks - deplace < IMMOBILE);
        if (r != 0 && m.niveaux[Famille.DECOR.rang] == ENTIER) m.demander(ticks, r > 0);
    }

    /** Où sera l'œil dans une demi-seconde, à sa vitesse ; l'œil lui-même s'il est arrêté ou si un mur l'en empêche. */
    private static Vec3 bientot(Minecraft mc, ClientLevel l, Vec3 o) {
        if (mc.player == null) return o;
        double x = (mc.player.getX() - mc.player.xo) * 10, z = (mc.player.getZ() - mc.player.zo) * 10;
        return x * x + z * z > 1 && x * x + z * z < 400 && Regard.libre(l, o, o.x + x, o.y, o.z + z) ? new Vec3(o.x + x, o.y, o.z + z) : o;
    }

    private static void arbres(Morceau m, int a, double carre, ClientLevel l) {
        if (m.suite == 0) {
            int avant = m.niveaux[a], n = choisir(avant, carre, SEUILS[a][0], SEUILS[a][1]);
            if (n == avant) return;
            m.approche = n < avant;
            if (m.approche) {
                m.bouts[a] = (byte) n;
                for (long v : m.voisins) morceau(v, l).demander(ticks, true);
            } else {
                m.niveaux[a] = (byte) n;
                m.demander(ticks, false);
            }
            m.suite = ticks + (m.approche ? SUITE_PRES : SUITE_LOIN);
        } else if (ticks >= m.suite) {
            if (m.approche) {
                // les branches des voisins sont là : le pied peut quitter sa version de loin
                for (long v : m.voisins) {
                    Morceau w = MORCEAUX.get(v);
                    if (w != null && w.refaire != 0) {
                        m.suite = ticks + 4;
                        return;
                    }
                }
                m.niveaux[a] = m.bouts[a];
                m.demander(ticks, true);
            } else {
                m.bouts[a] = m.niveaux[a];
                for (long v : m.voisins) morceau(v, l).demander(ticks, false);
            }
            m.suite = 0;
        }
    }

    private static int placer(Morceau m, double carre, int debut, int nombre, int max) {
        int i = nombre < max ? nombre : max - 1;
        if (nombre == max && carre >= CARRES[debut + i]) return nombre;
        while (i > 0 && CARRES[debut + i - 1] > carre) {
            CHOISIS[debut + i] = CHOISIS[debut + i - 1];
            CARRES[debut + i] = CARRES[debut + i - 1];
            i--;
        }
        CHOISIS[debut + i] = m;
        CARRES[debut + i] = carre;
        return Math.min(max, nombre + 1);
    }

    private static void refaire(Minecraft mc, int debut, int nombre) {
        for (int i = debut; i < debut + nombre; i++) {
            Morceau m = CHOISIS[i];
            CHOISIS[i] = null;
            m.refaire = 0;
            m.plus = false;
            m.attend = false;
            refaits++;
            mc.levelRenderer.setSectionDirty(m.x, m.y, m.z);
        }
    }

    /** Morceaux refaits depuis le début de la partie (mesures en mouvement). */
    static int refaits;

    /** Morceaux suivis, par niveau (le plus détaillé de leurs familles), pour {@code /legers}. */
    static int[] compte() {
        int[] n = new int[3];
        for (Morceau m : MORCEAUX.values()) {
            int d = 9;
            for (byte b : m.niveaux) if (b >= 0) d = Math.min(d, b);
            if (d < 3) n[d]++;
        }
        return n;
    }

    /** Coin de chaque morceau suivi, en blocs ({@code /legers}, compte des faces). */
    static void parcourir(Consumer<BlockPos> c) {
        for (Morceau m : MORCEAUX.values()) c.accept(new BlockPos(m.x << 4, m.y << 4, m.z << 4));
    }
}
