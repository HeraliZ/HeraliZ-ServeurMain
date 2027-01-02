package fr.heraliz.crac.terrains;

import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.client.multiplayer.ClientLevel;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod.EventBusSubscriber;

/**
 * Le dedans d'un bâtiment en modèle 3D (pièces, décor, meubles posés) n'est dessiné que s'il peut se voir : le joueur est
 * dedans ou à moins de {@value #PRES} blocs, ou une porte ou un store est ouvert. Rien ne se fait à chaque image : ses morceaux
 * de carte sont refaits en arrière-plan quand cela change.
 * <p>
 * Aucun clignotement : en approchant, tout est là bien avant la porte ; quand elle s'ouvre devant un joueur plus loin, elle
 * paraît close {@value #AVANCE} ticks de plus, le temps que le dedans soit à l'écran ; et le dedans ne s'en va que
 * {@value #RETARD} ticks après la dernière fermeture.
 */
@EventBusSubscriber(modid = "crac", value = Dist.CLIENT)
public final class Interieurs {
    private static final int PRES = 8, QUITTE = 12, PAS = 4, AVANCE = 4, RETARD = 60;

    /** État d'un bâtiment ; lu par les fils de construction. */
    static final class Vue {
        /** Le dedans est dessiné ; les portes et stores se montrent comme ils sont (sinon clos). */
        volatile boolean dessine = true, pret = true;
        private int clos, attente;
    }

    /** Coin du bâtiment -> son état. Fil principal. */
    private static final Map<BlockPos, Vue> VUES = new HashMap<>();
    private static List<BatimentsClient.Pose> poses = List.of();
    private static int ticks;

    private Interieurs() {
    }

    static {
        OuvrantChange.ICI = pos -> {
            BatimentsClient.Pose p = poses.isEmpty() || !Minecraft.getInstance().isSameThread() ? null : BatimentsClient.en(pos);
            if (p != null && p.dessin().coin != null && !p.vue().dessine) {
                juger(Minecraft.getInstance(), p);
            }
        };
    }

    static Vue vue(BlockPos origine) {
        return VUES.computeIfAbsent(origine, k -> new Vue());
    }

    /** Les bâtiments qui ont un intérieur, chaque fois que la liste change. */
    static void suivre(List<BatimentsClient.Pose> l) {
        poses = List.copyOf(l);
        VUES.keySet().retainAll(l.stream().map(BatimentsClient.Pose::origine).collect(java.util.stream.Collectors.toSet()));
    }

    static void oublier() {
        poses = List.of();
        VUES.clear();
    }

    /** Cette case est dans un bâtiment dont le dedans n'est pas dessiné (rendus à part : cœur de clan). */
    public static boolean cachee(BlockPos pos) {
        BatimentsClient.Pose p = poses.isEmpty() ? null : BatimentsClient.autour(pos);
        return p != null && !p.vue().dessine;
    }

    @SubscribeEvent
    public static void tick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.END || poses.isEmpty()) {
            return;
        }
        Minecraft mc = Minecraft.getInstance();
        if (mc.level == null) {
            return;
        }
        boolean passage = ++ticks % PAS == 0;
        for (BatimentsClient.Pose p : poses) {
            Vue v = p.vue();
            if (!v.pret && --v.attente <= 0) {
                v.pret = true;
                for (BlockPos c : p.dessin().ouvrants) {
                    BlockPos w = p.monde(c);
                    if (ouvert(mc.level, w)) {
                        refaireOuvrant(w);
                    }
                }
            }
            if (passage) {
                juger(mc, p);
            }
        }
    }

    /** Une porte de garage va de 5 cases en large à 6 vers le fond : tout autour, c'est au plus huit morceaux. */
    private static void refaireOuvrant(BlockPos w) {
        BatimentsClient.refaire(w.offset(-6, -2, -6), w.offset(6, 2, 6));
    }

    private static void juger(Minecraft mc, BatimentsClient.Pose p) {
        Vue v = p.vue();
        Vec3 o = mc.gameRenderer.getMainCamera().getPosition();
        BlockPos a = p.monde(p.dessin().coin), b = p.monde(p.dessin().fond);
        double x = ecart(o.x, a.getX(), b.getX()), y = ecart(o.y, a.getY(), b.getY()), z = ecart(o.z, a.getZ(), b.getZ()), d = x * x + y * y + z * z;
        boolean pres = d < (v.dessine ? QUITTE * QUITTE : PRES * PRES);
        if (pres || unOuvert(mc.level, p)) {
            v.clos = 0;
            if (!v.dessine) {
                v.dessine = true;
                if (!pres) {
                    v.pret = false;
                    v.attente = AVANCE;
                }
                BatimentsClient.refaire(a, b);
            }
        } else if (v.dessine && (v.clos += PAS) >= RETARD) {
            v.dessine = false;
            BatimentsClient.refaire(a, b);
        }
    }

    private static boolean unOuvert(ClientLevel l, BatimentsClient.Pose p) {
        for (BlockPos c : p.dessin().ouvrants) {
            if (ouvert(l, p.monde(c))) {
                return true;
            }
        }
        return false;
    }

    private static boolean ouvert(ClientLevel l, BlockPos w) {
        BlockState s = l.getBlockState(w);
        return s.getBlock() instanceof FenetreBlock ? s.getValue(FenetreBlock.ETAT) != FenetreBlock.Etat.FERMEE
            : s.getBlock() instanceof PortailBlock && s.getValue(PortailBlock.OUVERT);
    }

    private static double ecart(double v, int a, int b) {
        int min = Math.min(a, b), max = Math.max(a, b) + 1;
        return v < min ? min - v : v > max ? v - max : 0;
    }
}
