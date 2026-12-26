package fr.heraliz.noyau.client.leger;

import java.util.Arrays;
import java.util.Iterator;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;
import java.util.function.BiConsumer;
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
 * Un arbre déborde sur les morceaux voisins, mais change en entier : il suit le morceau de son pied. Ses versions de loin et d'horizon ne sont pas coupées
 * aux mêmes cases que celle de près (une seule face pour tout un tronc) : les mélanger fait un trou. Les morceaux ne se refaisant pas à la même image, tous
 * dessinent d'abord les DEUX versions ; quand la nouvelle est partout à l'écran ({@link Moteur}), et pas avant, ils quittent l'ancienne. Aucun arbre
 * coupé, quels que soient la vitesse du joueur, ses demi-tours et l'ordre des morceaux. Hors de l'écran, le changement est demandé d'avance : le moteur
 * ne construit qu'au moment où l'on regarde, et rien ne coûte entre-temps.
 */
public final class Morceaux {
    private Morceaux() {}

    static final int ENTIER = 0, LOIN = 1, HORIZON = 2, CACHE = 3;
    private static final int MARGE = 8;
    /**
     * Reconstructions à l'écran, au plus, à chaque passage (tous les 2 ticks) : vers plus de détail ; vers moins ; vers moins quand il y en a beaucoup en
     * attente (le joueur vient de se retourner : tout ce qu'il a laissé derrière lui est encore dessiné comme de près).
     */
    private static final int VERS_PRES = 8, VERS_LOIN = 4, RETOURNE = 16;
    /** Arbres : attente avant de retirer l'ancienne version (ticks), pour refaire d'un coup un morceau que plusieurs arbres traversent ; rien de près. */
    private static final int RETRAIT = 6;
    private static final double TOUT_PRES = 24 * 24;
    /** Sans Embeddium : temps (ticks) après lequel un morceau redemandé est tenu pour affiché. */
    private static final int DELAI = 20;
    /** Sans vrai déplacement depuis ce temps (ticks), le joueur est arrêté : ce qu'il voit ne change plus. */
    private static final int IMMOBILE = 60;
    /** Au-delà, un morceau est oublié quand sa carte n'est plus chargée, ni celle d'aucune branche des arbres dont le pied est ici. */
    private static final double OUBLI = 128 * 128;
    private static final long PERSONNE = Long.MIN_VALUE;

    /** Morceaux où les arbres d'un pied ont des faces, et dans quelles versions (un bit chacune). Jamais modifié. */
    private record Lieux(long[] cles, byte[] contenus) {
        static final Lieux AUCUN = new Lieux(new long[0], new byte[0]);

        /** Les mêmes, plus ces versions à cet endroit. */
        Lieux avec(long cle, int contenu) {
            int n = cles.length;
            for (int i = 0; i < n; i++) {
                if (cles[i] != cle) continue;
                if ((contenus[i] & contenu) == contenu) return this;
                byte[] c = contenus.clone();
                c[i] |= (byte) contenu;
                return new Lieux(cles, c);
            }
            long[] k = Arrays.copyOf(cles, n + 1);
            byte[] c = Arrays.copyOf(contenus, n + 1);
            k[n] = cle;
            c[n] = (byte) contenu;
            return new Lieux(k, c);
        }

        /** Le seul morceau qui a des faces dans une de ces versions, s'il n'y en a qu'un ; -1 sinon ({@code i} de {@link #cles}). */
        int seul(int versions) {
            int r = -1;
            for (int i = 0; i < cles.length; i++) {
                if ((contenus[i] & versions) == 0) continue;
                if (r >= 0) return -1;
                r = i;
            }
            return r;
        }
    }

    /** Un morceau de carte qui a au moins un objet à plusieurs versions, ou un bout d'arbre dont le pied est à côté. */
    private static final class Morceau {
        final ClientLevel monde;
        final int x, y, z;
        /** Par famille : niveau des objets dont le pied est ici ; -1 : aucun vu. */
        final byte[] niveaux = new byte[Famille.MAX];
        /** Arbres dont le pied est ici : versions que tous leurs morceaux dessinent (un bit chacune ; deux pendant un changement) ; 0 : aucun vu. */
        volatile int versions;
        /** Où ils ont des faces, ici compris. */
        volatile Lieux lieux = Lieux.AUCUN;
        /** Pendant un changement, le seul morceau où ils ont des faces, qui passe d'un coup à la nouvelle version ({@link #PERSONNE} : ils en ont plusieurs). */
        volatile long seul = PERSONNE;
        /** Versions visées puis abandonnées pendant ce changement : peut-être dessinées quelque part, à retirer à la fin. */
        int abandonnees;
        /** Dernière demande faite à n'importe quel morceau quand leur changement a commencé : ils doivent tous en afficher une plus récente. */
        int depuis;
        /** Demandes de refaire ce morceau, numérotées : la plus ancienne et la dernière qui ne soient pas encore à l'écran, et la dernière qui l'est. */
        int ancienne, derniere, affichee;
        /** Image du moteur au moment de ces deux demandes, tick de la dernière. */
        int imageAncienne, imageDerniere, tickDerniere;
        /** Un objet attendait encore sa version légère (elle se calcule juste après le lancement) : dessiné en entier. */
        volatile boolean attend;
        /** À refaire à partir de ce tick (0 : non), pour gagner du détail ? */
        int refaire;
        boolean plus;
        /** Meubles de ce morceau que le joueur peut voir (null : aucun meuble vu en construisant). */
        volatile Regard regard;

        Morceau(ClientLevel monde, long cle) {
            this.monde = monde;
            x = SectionPos.x(cle);
            y = SectionPos.y(cle);
            z = SectionPos.z(cle);
            Arrays.fill(niveaux, (byte) -1);
        }

        /** Carré de la distance entre l'œil et le bord le plus proche. */
        double carre(Vec3 o) {
            double a = ecart(o.x, x << 4), b = ecart(o.y, y << 4), c = ecart(o.z, z << 4);
            return a * a + b * b + c * c;
        }

        private static double ecart(double v, int min) {
            return v < min ? min - v : v > min + 16 ? v - min - 16 : 0;
        }

        /** Fils de construction : des arbres d'ici ont des faces de ces versions dans ce morceau. */
        void lieu(long cle, int contenu) {
            if (lieux.avec(cle, contenu) == lieux) return;
            synchronized (this) {
                lieux = lieux.avec(cle, contenu);
            }
        }

        /** Premier objet de cette famille vu ici : son niveau, d'après la distance. */
        synchronized int commencer(Famille f, Vec3 oeil) {
            int n = niveaux[f.rang];
            if (n >= 0) return n;
            n = choisir(-1, carre(oeil), f.seuil(1), f.seuil(2));
            if (f == Famille.ARBRES) versions = 1 << n;
            niveaux[f.rang] = (byte) n;
            return n;
        }

        void demander(int tick, boolean pourPlus) {
            refaire = refaire == 0 ? tick : Math.min(refaire, tick);
            plus |= pourPlus;
        }
    }

    /** Rempli par les fils qui construisent le terrain. */
    private static final Map<Long, Morceau> MORCEAUX = new ConcurrentHashMap<>();
    private static final Morceau[] CHOISIS = new Morceau[VERS_PRES + RETOURNE];
    private static final double[] CARRES = new double[VERS_PRES + RETOURNE];
    private static final double[][] SEUILS = new double[Famille.MAX][2];
    private static int ticks;
    /** Demandes faites au moteur depuis le début, tous morceaux confondus. */
    private static int numero;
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
     * Versions que doit dessiner cette case d'arbre, dont le pied est en {@code pied} (fils de construction du terrain) : un bit par niveau, deux pendant un
     * changement. {@code contenu} : les versions où elle a des faces.
     */
    static int versions(BlockPos pos, BlockPos pied, int contenu) {
        int i = impose(Famille.ARBRES);
        if (i >= 0) return i == CACHE ? 0 : 1 << i;
        Minecraft mc = Minecraft.getInstance();
        Morceau m = morceau(SectionPos.asLong(pied), mc.level);
        // d'abord dire où l'on dessine, ensuite lire quoi : un changement décidé entre les deux connaît alors ce morceau
        long ici = SectionPos.asLong(pos);
        m.lieu(ici, contenu);
        if (m.versions == 0) m.commencer(Famille.ARBRES, mc.gameRenderer.getMainCamera().getPosition());
        int v = m.versions;
        if (ici == m.seul) v = 1 << m.niveaux[Famille.ARBRES.rang];
        if (Temoin.ACTIF) Temoin.lire(pos, ici, SectionPos.asLong(pied), contenu, v);
        return v;
    }

    /**
     * Niveau de l'objet en pos (fils de construction du terrain). {@code attend} : sa version légère n'est pas encore prête. De près, un meuble que le
     * joueur ne peut pas voir reste à LOIN ({@link Regard}).
     */
    static int niveau(BlockPos pos, Famille f, boolean attend) {
        int i = impose(f);
        if (i >= 0) return i;
        Minecraft mc = Minecraft.getInstance();
        long ici = SectionPos.asLong(pos);
        Morceau m = morceau(ici, mc.level);
        int n = m.niveaux[f.rang];
        if (n < 0) n = m.commencer(f, mc.gameRenderer.getMainCamera().getPosition());
        if (f == Famille.ARBRES) m.lieu(ici, 7);               // véhicule, moulin : dans son seul bloc, change avec les arbres d'ici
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
            if (Temoin.ACTIF) Temoin.oublier();
            if (mc.level != null) mc.levelRenderer.allChanged();
        });
    }

    /** Niveau dessiné en ce moment en pos ({@code /legers}). */
    static int dessine(BlockPos pos, BlockPos pied, Famille f) {
        Morceau m = MORCEAUX.get(SectionPos.asLong(pied));
        int n = m == null ? -1 : m.niveaux[f.rang];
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
        Object g = Moteur.gestion();
        int pres = 0, loin = 0, attendent = 0;
        for (Iterator<Morceau> it = MORCEAUX.values().iterator(); it.hasNext(); ) {
            Morceau m = it.next();
            double carre = m.carre(o);
            if (m.monde != l || carre > OUBLI && !charge(m, l)) {
                it.remove();
                continue;
            }
            constater(m, g);
            decider(m, carre, l, g);
            regarder(m, carre, l, o, bientot);
            if (m.attend && arrivees) m.demander(ticks, false);
            if (m.refaire == 0 || m.refaire > ticks) continue;
            if (g != null) {
                Object s = Moteur.morceau(g, m.x, m.y, m.z);
                if (s == null || !Moteur.visite(g, s)) {
                    // hors de l'écran : seulement noté par le moteur, il ne le construira que si l'on regarde (ou si {@link #partout} l'exige)
                    refaire(mc, g, m);
                    continue;
                }
            }
            // les plus proches d'abord ; rangés à part : ceux qui gagnent du détail, ceux qui en perdent
            if (m.plus) pres = placer(m, carre, 0, pres, VERS_PRES);
            else {
                loin = placer(m, carre, VERS_PRES, loin, RETOURNE);
                attendent++;
            }
        }
        if (attendent <= RETOURNE) loin = Math.min(loin, VERS_LOIN);
        for (int i = 0; i < CHOISIS.length; i++) {
            Morceau m = CHOISIS[i];
            CHOISIS[i] = null;
            if (m == null || i >= pres && i < VERS_PRES || i >= VERS_PRES + loin) continue;
            refaits++;
            refaire(mc, g, m);
        }
    }

    /** Ce morceau change-t-il de version ? Meubles et plantes tiennent dans leur morceau : d'un coup ; arbres : voir {@link #arbres}. */
    private static void decider(Morceau m, double carre, ClientLevel l, Object g) {
        int a = Famille.ARBRES.rang;
        for (int r = 0; r < Famille.MAX; r++) {
            int avant = m.niveaux[r];
            if (avant < 0 || r == a) continue;
            int n = choisir(avant, carre, SEUILS[r][0], SEUILS[r][1]);
            if (n == avant) continue;
            m.niveaux[r] = (byte) n;
            Regard vus = r == Famille.DECOR.rang ? m.regard : null;
            if (vus != null && (n == ENTIER || avant == ENTIER)) {
                // meubles : rien à refaire si aucun n'est (ou n'était) dessiné en entier
                if (n == ENTIER) vus.arriver();
                if (!vus.utile()) continue;
            }
            m.demander(ticks, n < avant);
        }
        if (m.niveaux[a] >= 0) arbres(m, a, carre, l, g);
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

    /**
     * Arbres dont le pied est dans m. Un changement : tous leurs morceaux dessinent l'ancienne version et la nouvelle ; quand la nouvelle est partout à l'écran,
     * ils quittent l'ancienne. À chaque instant, une des deux est donc entière. Demi-tour avant la fin : l'ancienne n'est encore partie de nulle part.
     */
    private static void arbres(Morceau m, int a, double carre, ClientLevel l, Object g) {
        if (m.versions == 0) return;                               // un fil le commence à l'instant
        int avant = m.niveaux[a], n = choisir(avant, carre, SEUILS[a][0], SEUILS[a][1]);
        Lieux o = m.lieux;
        if (m.versions == 1 << avant) {
            if (n == avant) return;
            int deux = 1 << avant | 1 << n, i = o.seul(deux);
            // tout tient dans un morceau, donc d'un coup ; mais pas pendant qu'un fil le construit, qui lirait la moitié de chaque version
            Object s = i < 0 || g == null ? null : element(o.cles[i], g);
            if (s != null && Moteur.enCours(s)) return;
            m.niveaux[a] = (byte) n;
            m.seul = i < 0 ? PERSONNE : o.cles[i];             // un autre qui se chargerait pendant ce temps dessine les deux
            m.versions = deux;
            m.depuis = numero;
            demander(o, i < 0 ? 1 << n : deux, l, ticks, n < avant);
            return;
        }
        int ancienne = Integer.numberOfTrailingZeros(m.versions & ~(1 << avant));
        boolean fini = partout(m, o, 1 << avant, l, g);
        if (!fini) {
            // seul, il a peut-être déjà tout changé : finir, puis repartir ; sinon l'ancienne est encore partout, et l'on peut changer d'avis
            if (n == avant || m.seul != PERSONNE) return;
            m.niveaux[a] = (byte) n;
            m.abandonnees |= 1 << avant;
            if (n != ancienne) {
                m.versions = 1 << ancienne | 1 << n;
                m.depuis = numero;
                demander(o, 1 << n, l, ticks, n < ancienne);
                return;
            }
        }
        int garde = 1 << m.niveaux[a], quitte = (m.abandonnees | 1 << ancienne) & ~garde;
        long seul = m.seul;
        m.versions = garde;
        m.seul = PERSONNE;
        m.abandonnees = 0;
        for (int i = 0; i < o.cles.length; i++) {
            // le morceau passé d'un coup n'a plus rien à quitter
            if ((o.contenus[i] & quitte) == 0 || o.cles[i] == seul) continue;
            morceau(o.cles[i], l).demander(carre < TOUT_PRES ? ticks : ticks + RETRAIT, false);
        }
    }

    /** Refaire les morceaux où ces versions ont des faces. */
    private static void demander(Lieux o, int versions, ClientLevel l, int tick, boolean pourPlus) {
        for (int i = 0; i < o.cles.length; i++) if ((o.contenus[i] & versions) != 0) morceau(o.cles[i], l).demander(tick, pourPlus);
    }

    /** Cette version des arbres de m est-elle à l'écran dans tous les morceaux où elle a des faces ? */
    private static boolean partout(Morceau m, Lieux o, int version, ClientLevel l, Object g) {
        boolean tous = true;
        for (int i = 0; i < o.cles.length; i++) {
            if ((o.contenus[i] & version) == 0) continue;
            Morceau w = morceau(o.cles[i], l);
            if (w.affichee - m.depuis > 0) continue;
            tous = false;
            // construit pour la première fois pendant le changement : pas encore demandé
            if (w.derniere - m.depuis <= 0 && w.refaire == 0) w.demander(ticks, true);
        }
        if (tous || g == null || !regarde(o, g)) return tous;
        // l'arbre se voit, mais pas tous ses morceaux : le moteur laisserait les autres pour plus tard, et l'arbre resterait double
        for (int i = 0; i < o.cles.length; i++) {
            if ((o.contenus[i] & version) == 0) continue;
            Morceau w = morceau(o.cles[i], l);
            if (w.affichee - m.depuis > 0 || w.derniere - m.depuis <= 0) continue;
            Object s = element(o.cles[i], g);
            if (s != null && !Moteur.visite(g, s)) Moteur.forcer(g, s);
        }
        return false;
    }

    /** Le moteur passe-t-il par un de ces morceaux (à l'écran, ou juste à côté) ? */
    private static boolean regarde(Lieux o, Object g) {
        for (long c : o.cles) {
            Object s = element(c, g);
            if (s != null && Moteur.visite(g, s)) return true;
        }
        return false;
    }

    private static Object element(long cle, Object g) {
        return Moteur.morceau(g, SectionPos.x(cle), SectionPos.y(cle), SectionPos.z(cle));
    }

    /** Encore chargé, lui ou un de ceux où débordent ses arbres ? Oublié trop tôt, il ne saurait plus, à son retour, où sont leurs branches. */
    private static boolean charge(Morceau m, ClientLevel l) {
        if (l.getChunkSource().hasChunk(m.x, m.z)) return true;
        for (long c : m.lieux.cles) if (l.getChunkSource().hasChunk(SectionPos.x(c), SectionPos.z(c))) return true;
        return false;
    }

    /** Laquelle des demandes faites pour ce morceau est à l'écran ? */
    private static void constater(Morceau m, Object g) {
        if (m.affichee == m.derniere) return;
        if (g == null) {
            if (ticks - m.tickDerniere >= DELAI) m.affichee = m.derniere;
            return;
        }
        Object s = Moteur.morceau(g, m.x, m.y, m.z);
        if (s == null || Moteur.aJour(s) || Moteur.faite(s) > m.imageDerniere) {
            m.affichee = m.derniere;
        } else if (Moteur.faite(s) > m.imageAncienne) {
            // redemandé depuis, mais ce qui est à l'écran a été construit après la plus ancienne des deux demandes
            m.affichee = m.ancienne;
            m.ancienne = m.derniere;
            m.imageAncienne = m.imageDerniere;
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

    private static void refaire(Minecraft mc, Object g, Morceau m) {
        constater(m, g);
        boolean rien = m.affichee == m.derniere;
        m.derniere = ++numero;
        m.imageDerniere = g == null ? 0 : Moteur.image(g);
        m.tickDerniere = ticks;
        if (rien) {
            m.ancienne = m.derniere;
            m.imageAncienne = m.imageDerniere;
        }
        m.refaire = 0;
        m.plus = false;
        m.attend = false;
        mc.levelRenderer.setSectionDirty(m.x, m.y, m.z);
    }

    /** Morceaux refaits à l'écran depuis le début de la partie (mesures en mouvement). */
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

    /** Arbres à cheval sur plusieurs morceaux ({@link Temoin}) : morceau de leur pied, et tous ceux où ils ont des faces. */
    static void arbres(BiConsumer<Long, long[]> c) {
        MORCEAUX.forEach((pied, m) -> {
            if (m.versions != 0 && m.lieux.cles.length > 1) c.accept(pied, m.lieux.cles);
        });
    }

    /** Coin de chaque morceau suivi, en blocs ({@code /legers}, compte des faces). */
    static void parcourir(Consumer<BlockPos> c) {
        for (Morceau m : MORCEAUX.values()) c.accept(new BlockPos(m.x << 4, m.y << 4, m.z << 4));
    }
}
