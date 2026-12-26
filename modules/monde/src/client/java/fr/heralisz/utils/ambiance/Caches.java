package fr.heralisz.utils.ambiance;

import com.mojang.blaze3d.systems.RenderSystem;
import fr.heralisz.utils.HeraliszUtils;
import java.util.Arrays;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.TreeMap;
import java.util.concurrent.ConcurrentHashMap;
import me.jellysquid.mods.sodium.client.model.quad.BakedQuadView;
import net.minecraft.client.Camera;
import net.minecraft.client.Minecraft;
import net.minecraft.client.player.LocalPlayer;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.client.resources.model.SimpleBakedModel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.EmptyBlockGetter;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.RenderLevelStageEvent;
import net.minecraftforge.client.event.TextureStitchEvent;
import net.minecraftforge.client.model.data.ModelData;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import org.joml.Matrix4f;

/**
 * Morceaux de carte entièrement cachés derrière des murs pleins (26/12, images par seconde) : en ville, ils portent les trois quarts de ce qui part à la carte graphique
 * et n'apparaissent sur aucun point de l'image. Un fil d'arrière-plan calcule lesquels, pour la case d'un bloc où se tient l'œil ({@link Murs}) ; le fil de rendu ne fait
 * que lire un bit par morceau quand Embeddium refait sa liste.
 * <p>
 * Un mur qui disparaît laisserait voir à travers : en cas de doute, tout est dessiné, comme avant.
 * <ul>
 * <li>Seuls comptent les cubes pleins, opaques, au modèle simple, tels qu'ils ont été DESSINÉS (relevés à la construction du morceau, pas dans le monde). Vitres, portes,
 * escaliers, dalles, barrières, neige et herbe en couches, meubles : jamais.</li>
 * <li>Un seul cube plein de moins quelque part (bloc cassé, base détruite, morceau rechargé) : tout redevient visible à l'image même où le trou apparaît.</li>
 * <li>Rien n'est caché à moins de {@link Murs#PRES} blocs, ni hors de la vue à la première personne du joueur, ni en spectateur, à bord, en visée grossie ou au-delà de
 * {@link #VITESSE} blocs par seconde.</li>
 * <li>La position de l'œil est celle de l'image (balancement de la marche et caméra penchée compris), pas celle du joueur.</li>
 * </ul>
 * Joueurs, zombies, objets et blocs animés ne passent pas par ici : ils sont dessinés comme avant. Interrupteurs : {@code morceaux_caches} de
 * heraliz_affichage-server.toml, {@code /lumiere caches}.
 */
@Mod.EventBusSubscriber(modid = HeraliszUtils.MODID, value = Dist.CLIENT)
public final class Caches {
    // ------------------------------------------------------------------------------------------------------- RÉGLAGES
    /** Au-delà (blocs par seconde), plus de calcul et rien de caché : chute, véhicule, téléportation. */
    private static final double VITESSE = 9;
    /** Champ de vision plus étroit que 40 degrés (jumelles, lunette) : tout est dessiné. */
    private static final float GROSSI = 2.75f;
    /** Résultats gardés (une case d'un bloc chacun, environ 700 octets). */
    private static final int GARDES = 128;
    /** De nouveaux murs sont arrivés : un résultat plus vieux que cela est refait (nanosecondes). */
    private static final long REFAIRE = 1_000_000_000L;
    // ----------------------------------------------------------------------------------------------------------------

    /** Demandé par {@link Rendu} ; prend effet à l'image suivante. */
    static volatile boolean actif;

    private static final int MILIEU = Murs.LARGE / 2, FOND = -4;

    /** Cubes pleins de chaque morceau dessiné ; écrit par le fil de rendu seul, lu aussi par le calcul. */
    private static final Map<Long, long[]> MASQUES = new ConcurrentHashMap<>();
    /** Change quand un cube plein disparaît : tous les résultats d'avant sont faux. */
    private static volatile int pertes;
    /** Change quand un cube plein arrive : les résultats restent justes, mais cachent moins qu'ils ne pourraient. */
    private static volatile int gains;

    /** Ce qui est caché vu d'une case d'un bloc. */
    private static final class Vue {
        int x, y, z, bx, bz, pertes, gains, combien;
        long quand;
        final long[] bits = new long[(Murs.LARGE * Murs.LARGE * Murs.HAUT + 63) >> 6];
    }

    private static final Map<Long, Vue> VUES = new LinkedHashMap<>(64, 0.75f, true) {
        @Override
        protected boolean removeEldestEntry(Map.Entry<Long, Vue> e) {
            return size() > GARDES;
        }
    };

    // -------------------------------------------------------------------------- fil de rendu seulement
    /** Résultat appliqué à l'image en cours ; null : tout est dessiné. */
    private static Vue vue;
    /** L'œil de cette image, par rapport à la caméra du jeu ; faux : inconnu, tout est dessiné. */
    private static boolean oeilConnu;
    private static double decX, decY, decZ;
    private static double avantX, avantY, avantZ, vx, vy, vz;
    private static long avantQuand;
    /** Cases demandées au calcul, la plus pressée d'abord. */
    private static final int[] demande = new int[12];

    // ------------------------------------------------------------------------------- partagé, sous VERROU
    private static final Object VERROU = new Object();
    private static final int[] voulu = new int[12];
    private static int voulues;
    private static volatile boolean fini;
    private static Thread fil;

    private Caches() {}

    // ---------------------------------------------------------------------------------------- cubes pleins, tels que dessinés

    private static final ThreadLocal<long[]> CHANTIER = ThreadLocal.withInitial(() -> new long[64]);
    private static final Map<BakedModel, Boolean> CUBES = new ConcurrentHashMap<>();

    /** Un morceau de carte commence à se construire sur ce fil. */
    public static void commencer() {
        Arrays.fill(CHANTIER.get(), 0L);
    }

    /** Ce bloc vient d'être dessiné avec ce modèle : cube plein, opaque et sans rien de particulier ? */
    public static void bloc(BlockState etat, BakedModel modele, BlockPos p) {
        if (modele == null || etat.hasBlockEntity() || !etat.isSolidRender(EmptyBlockGetter.INSTANCE, BlockPos.ZERO)) return;
        Boolean plein = CUBES.get(modele);
        if (plein == null) {
            String refus = refus(etat, modele);
            if (CUBES.putIfAbsent(modele, plein = refus == null) == null) JUGES.merge(refus == null ? "gardés" : refus, 1, Integer::sum);
        }
        if (plein) Murs.ecrire(CHANTIER.get(), p.getX() & 15, p.getY() & 15, p.getZ() & 15);
    }

    /** Modèles de cubes pleins vus depuis le début, par verdict : dit une fois au journal, et dans {@link #etat}. */
    private static final Map<String, Integer> JUGES = new ConcurrentHashMap<>();

    static String juges() {
        return JUGES.isEmpty() ? "aucun modèle vu" : new TreeMap<>(JUGES).toString();
    }

    /** Pourquoi ce modèle ne cachera jamais rien ; null : c'est un vrai cube plein. */
    private static String refus(BlockState etat, BakedModel modele) {
        // enveloppé (terrain vu de loin, écorce, connexions…) : il peut se dessiner autrement que ce qu'il montre ici
        if (modele.getClass() != SimpleBakedModel.class) return "enveloppés dans " + modele.getClass().getSimpleName();
        if (modele.getRenderTypes(etat, RandomSource.create(42L), ModelData.EMPTY).contains(RenderType.translucent())) return "transparents";
        return cube(etat, modele) ? null : "faces incomplètes ou trouées";
    }

    /** Le morceau est construit : ses cubes pleins, null s'il n'en a aucun. */
    public static long[] finir() {
        for (long l : CHANTIER.get()) if (l != 0) return CHANTIER.get().clone();
        return null;
    }

    /** Une face entière et sans aucun trou de chacun des six côtés. */
    private static boolean cube(BlockState etat, BakedModel modele) {
        RandomSource hasard = RandomSource.create(42L);
        for (Direction d : Direction.values()) {
            boolean couvre = false;
            for (BakedQuad q : modele.getQuads(etat, d, hasard, ModelData.EMPTY, null)) couvre |= entiere(q, d) && FacesPleines.sansTrou((BakedQuadView) (Object) q);
            if (!couvre) return false;
        }
        return true;
    }

    private static boolean entiere(BakedQuad q, Direction d) {
        int[] v = q.getVertices();
        int pas = v.length / 4, a = d.getAxis().ordinal(), coins = 0;
        float bord = d.getAxisDirection() == Direction.AxisDirection.POSITIVE ? 1f : 0f;
        for (int i = 0; i < 4; i++) {
            float[] c = {Float.intBitsToFloat(v[i * pas]), Float.intBitsToFloat(v[i * pas + 1]), Float.intBitsToFloat(v[i * pas + 2])};
            float b = c[(a + 1) % 3], e = c[(a + 2) % 3];
            if (Math.abs(c[a] - bord) > 1e-3f || Math.min(Math.abs(b), Math.abs(b - 1)) > 1e-3f || Math.min(Math.abs(e), Math.abs(e - 1)) > 1e-3f) return false;
            coins |= 1 << (b > 0.5f ? 1 : 0) + (e > 0.5f ? 2 : 0);
        }
        return coins == 15;
    }

    @Mod.EventBusSubscriber(modid = HeraliszUtils.MODID, value = Dist.CLIENT, bus = Mod.EventBusSubscriber.Bus.MOD)
    public static final class Images {
        /** Textures et modèles relus : tout ce qui a été jugé est à refaire. */
        @SubscribeEvent
        public static void textures(TextureStitchEvent.Post e) {
            CUBES.clear();
            JUGES.clear();
        }
    }

    // ------------------------------------------------------------------------------------------------- terrain qui change

    private static long cle(int x, int y, int z) {
        return BlockPos.asLong(x, y, z);
    }

    /** Le dessin de ce morceau change à cette image (fil de rendu). m : ses cubes pleins ; null : aucun, ou morceau retiré. */
    public static void morceau(int x, int y, int z, long[] m) {
        long k = cle(x, y, z);
        long[] avant = m == null ? MASQUES.remove(k) : MASQUES.put(k, m);
        boolean perd = false, gagne = avant == null && m != null;
        if (avant != null) {
            for (int i = 0; i < 64; i++) {
                long n = m == null ? 0L : m[i];
                perd |= (avant[i] & ~n) != 0;
                gagne |= (n & ~avant[i]) != 0;
            }
        }
        if (perd && utile(x, z)) {
            pertes++;                                                    // le trou se voit dès cette image : plus rien n'est caché
            vue = null;
        } else if (perd) {
            purger = true;
        }
        if (gagne) gains++;
        changements++;
    }

    /** Morceaux de carte redessinés ou retirés depuis le début : lu par nos mesures, qui ne comparent que deux images d'une même carte. */
    private static int changements;

    public static int changements() {
        return changements;
    }

    /** Un morceau lointain a perdu des cubes : les cases d'où il comptait, à plus de 16 blocs de l'œil, sont oubliées. */
    private static boolean purger;

    /** Assez près pour avoir servi au calcul d'une case voisine de l'œil ? Les morceaux que le jeu décharge derrière le joueur sont au-delà. */
    private static boolean utile(int x, int z) {
        int ex = (int) Math.floor(avantX) >> 4, ez = (int) Math.floor(avantZ) >> 4;
        return Math.max(Math.abs(x - ex), Math.abs(z - ez)) <= MILIEU + 1;
    }

    /** Autre monde, ou carte refaite de zéro (fil de rendu). */
    public static void vider() {
        MASQUES.clear();
        pertes++;
        vue = null;
        synchronized (VERROU) {
            VUES.clear();
            voulues = 0;
        }
    }

    // ------------------------------------------------------------------------------------------------------- à chaque image

    /** Où est vraiment l'œil de cette image : le point que la projection et la vue envoient au centre (Minecraft range le balancement de la marche dans la projection). */
    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void oeil(RenderLevelStageEvent e) {
        if (e.getStage() != RenderLevelStageEvent.Stage.AFTER_SKY) return;
        oeilConnu = false;
        if (!actif) return;
        Matrix4f m = MATRICE.set(RenderSystem.getProjectionMatrix())     /* celles qu'Embeddium donne au terrain */;
        if (Math.abs(m.m11()) > GROSSI) return;
        m.mul(e.getPoseStack().last().pose());
        double a = m.m00(), b = m.m10(), c = m.m20(), d = m.m30(), f = m.m01(), g = m.m11(), h = m.m21(), i = m.m31(), j = m.m03(), k = m.m13(), l = m.m23(), n = m.m33();
        double det = a * (g * l - h * k) - b * (f * l - h * j) + c * (f * k - g * j);
        if (!(Math.abs(det) > 1e-9)) return;
        decX = -(d * (g * l - h * k) - b * (i * l - h * n) + c * (i * k - g * n)) / det;
        decY = -(a * (i * l - h * n) - d * (f * l - h * j) + c * (f * n - i * j)) / det;
        decZ = -(a * (g * n - i * k) - b * (f * n - i * j) + d * (f * k - g * j)) / det;
        oeilConnu = Math.abs(decX) < 1.5 && Math.abs(decY) < 1.5 && Math.abs(decZ) < 1.5;
    }

    private static final Matrix4f MATRICE = new Matrix4f();

    /** Avant le tri des morceaux de cette image (fil de rendu). Vrai : ce qui est caché a changé, la liste d'Embeddium est à refaire. */
    public static boolean image(Camera camera, boolean spectateur) {
        Vue v = choisir(camera, spectateur);
        oeilConnu = false;                                               // vaut pour une image
        if (v == vue) return false;
        vue = v;
        return true;
    }

    private static Vue choisir(Camera camera, boolean spectateur) {
        Minecraft mc = Minecraft.getInstance();
        LocalPlayer j = mc.player;
        Vec3 c = camera.getPosition();
        double x = c.x + decX, y = c.y + decY, z = c.z + decZ;
        long t = System.nanoTime();
        double dt = (t - avantQuand) * 1e-9;
        if (dt > 0) {
            double part = Math.min(1, dt * 12);                          // vitesse lissée sur un douzième de seconde
            vx += ((c.x - avantX) / dt - vx) * part;
            vy += ((c.y - avantY) / dt - vy) * part;
            vz += ((c.z - avantZ) / dt - vz) * part;
        }
        avantX = c.x;
        avantY = c.y;
        avantZ = c.z;
        avantQuand = t;
        if (purger) {
            purger = false;
            synchronized (VERROU) {
                VUES.values().removeIf(v -> Math.abs(v.x - c.x) > 15 || Math.abs(v.z - c.z) > 15);
            }
        }
        if (!actif || !oeilConnu || j == null || spectateur || j.isSpectator() || j.isPassenger() || j.isScoping() || camera.isDetached() || camera.getEntity() != j) return null;
        if (vx * vx + vy * vy + vz * vz > VITESSE * VITESSE || c.distanceToSqr(j.getEyePosition(mc.getFrameTime())) > 1) return null;
        if (!libre(x, y, z)) return null;
        demander(x, y, z);
        Vue v = vue;
        int nouvelle = pertes;
        if (v != null && v.pertes == nouvelle && dedans(v, x, y, z) && !fini) return v;
        fini = false;
        Vue w;
        synchronized (VERROU) {
            w = VUES.get(cle(bas(x), bas(y), bas(z)));
        }
        if (w != null && w.pertes == nouvelle && dedans(w, x, y, z)) return w;
        return v != null && v.pertes == nouvelle && dedans(v, x, y, z) ? v : null;
    }

    private static int bas(double v) {
        return (int) Math.floor(v);
    }

    private static boolean dedans(Vue v, double x, double y, double z) {
        double e = Murs.MARGE - 0.01;
        return Math.abs(x - v.x - 0.5) <= e && Math.abs(y - v.y - 0.5) <= e && Math.abs(z - v.z - 0.5) <= e;
    }

    /** L'œil n'est collé à aucun cube plein (voir {@link Murs#RECUL}). */
    private static boolean libre(double x, double y, double z) {
        int x0 = bas(x - Murs.RECUL), x1 = bas(x + Murs.RECUL), y0 = bas(y - Murs.RECUL), y1 = bas(y + Murs.RECUL), z0 = bas(z - Murs.RECUL), z1 = bas(z + Murs.RECUL);
        for (int a = x0; a <= x1; a++) {
            for (int b = y0; b <= y1; b++) {
                for (int c = z0; c <= z1; c++) {
                    long[] m = MASQUES.get(cle(a >> 4, b >> 4, c >> 4));
                    if (m != null && Murs.lire(m, a & 15, b & 15, c & 15)) return false;
                }
            }
        }
        return true;
    }

    /** La case de l'œil, puis celles où il sera dans une demi-seconde au plus. Immobile : elle seule. Rien n'est écrit si rien n'a changé. */
    private static void demander(double x, double y, double z) {
        int n = ajouter(0, x, y, z);
        if (vx * vx + vy * vy + vz * vz > 0.25) for (int k = 1; k <= 6 && n < 4; k++) n = ajouter(n, x + vx * k * 0.08, y + vy * k * 0.08, z + vz * k * 0.08);
        synchronized (VERROU) {
            if (n == voulues && Arrays.equals(demande, 0, n * 3, voulu, 0, n * 3) && prochaine() < 0) return;
            voulues = n;
            System.arraycopy(demande, 0, voulu, 0, n * 3);
            if (fil == null) {
                fil = new Thread(Caches::travailler, "HeraliZ morceaux cachés");
                fil.setDaemon(true);
                fil.setPriority(Thread.MIN_PRIORITY);
                fil.start();
            }
            VERROU.notifyAll();
        }
    }

    private static int ajouter(int n, double x, double y, double z) {
        int a = bas(x), b = bas(y), c = bas(z);
        for (int i = 0; i < n; i++) if (demande[i * 3] == a && demande[i * 3 + 1] == b && demande[i * 3 + 2] == c) return n;
        demande[n * 3] = a;
        demande[n * 3 + 1] = b;
        demande[n * 3 + 2] = c;
        return n + 1;
    }

    /** Sous VERROU : la première case demandée dont le résultat manque, est faux, ou ignore des murs arrivés depuis une seconde ; -1 : rien à faire. */
    private static int prochaine() {
        long t = System.nanoTime();
        for (int i = 0; i < voulues; i++) {
            Vue v = VUES.get(cle(voulu[i * 3], voulu[i * 3 + 1], voulu[i * 3 + 2]));
            if (v == null || v.pertes != pertes || v.gains != gains && t - v.quand > REFAIRE) return i;
        }
        return -1;
    }

    // ------------------------------------------------------------------------------------------------- morceaux de la liste

    /** Ce morceau, dans le champ, est-il caché à cette image ? (fil de rendu, une fois par morceau quand la liste est refaite) */
    public static boolean cache(int x, int y, int z) {
        Vue v = vue;
        if (v == null) return false;
        int mx = x - v.bx, my = y - FOND, mz = z - v.bz;
        if (mx < 0 || my < 0 || mz < 0 || mx >= Murs.LARGE || my >= Murs.HAUT || mz >= Murs.LARGE) return false;
        int i = Murs.place(mx, my, mz);
        if ((v.bits[i >> 6] >>> i & 1) == 0) return false;
        ecartes++;
        return true;
    }

    /** Morceaux du champ laissés de côté dans la liste en cours : lu par nos mesures seulement. */
    private static int ecartes;

    public static void nouvelleListe() {
        ecartes = 0;
    }

    public static int ecartes() {
        return ecartes;
    }

    /** Pour les mesures : morceaux cachés de l'image en cours, cases gardées. */
    public static String etat() {
        Vue v = vue;
        int gardees;
        synchronized (VERROU) {
            gardees = VUES.size();
        }
        int cubes = 0;
        for (long[] m : MASQUES.values()) for (long l : m) cubes += Long.bitCount(l);
        return (v == null ? "rien de caché" : ecartes + " morceaux du champ laissés de côté, " + v.combien + " cachés autour") + ", " + gardees + " cases gardées, " + MASQUES.size() + " morceaux avec " + cubes
                + " cubes pleins, dernier calcul " + dernier / 1000 + " us, " + calculs + " calculs, modèles " + juges();
    }

    private static volatile long dernier;
    private static volatile int calculs;

    // ----------------------------------------------------------------------------------------------------- fil du calcul

    private static void travailler() {
        long[][] zone = new long[Murs.LARGE * Murs.LARGE * Murs.HAUT][];
        Murs murs = new Murs(zone);
        while (true) {
            Vue v = new Vue();
            try {
                synchronized (VERROU) {
                    int i;
                    while ((i = prochaine()) < 0) VERROU.wait();
                    v.x = voulu[i * 3];
                    v.y = voulu[i * 3 + 1];
                    v.z = voulu[i * 3 + 2];
                }
                calculer(v, murs, zone);
            } catch (InterruptedException ex) {
                return;
            } catch (RuntimeException ex) {                              // jamais vu ; sans résultat, tout reste dessiné
                HeraliszUtils.LOG.error("Morceaux cachés : calcul arrêté, tout est dessiné", ex);
                return;
            }
            synchronized (VERROU) {
                VUES.put(cle(v.x, v.y, v.z), v);
            }
            fini = true;
        }
    }

    private static void calculer(Vue v, Murs murs, long[][] zone) {
        long t = System.nanoTime();
        v.pertes = pertes;                                               // lu AVANT les cubes : une perte pendant le calcul rend le résultat faux d'office
        v.gains = gains;
        v.quand = t;
        v.bx = (v.x >> 4) - MILIEU;
        v.bz = (v.z >> 4) - MILIEU;
        Arrays.fill(zone, null);
        for (Map.Entry<Long, long[]> e : MASQUES.entrySet()) {
            long k = e.getKey();
            int mx = BlockPos.getX(k) - v.bx, my = BlockPos.getY(k) - FOND, mz = BlockPos.getZ(k) - v.bz;
            if (mx >= 0 && my >= 0 && mz >= 0 && mx < Murs.LARGE && my < Murs.HAUT && mz < Murs.LARGE) zone[Murs.place(mx, my, mz)] = e.getValue();
        }
        if (murs.calculer(v.x + 0.5 - v.bx * 16, v.y + 0.5 - FOND * 16, v.z + 0.5 - v.bz * 16)) {
            for (int my = 0; my < Murs.HAUT; my++) {
                for (int mz = 0; mz < Murs.LARGE; mz++) {
                    murs.souffler();
                    for (int mx = 0; mx < Murs.LARGE; mx++) {
                        if (!murs.morceauCache(mx, my, mz)) continue;
                        int i = Murs.place(mx, my, mz);
                        v.bits[i >> 6] |= 1L << i;
                        v.combien++;
                    }
                }
            }
        }
        dernier = System.nanoTime() - t;
        calculs++;
    }
}
