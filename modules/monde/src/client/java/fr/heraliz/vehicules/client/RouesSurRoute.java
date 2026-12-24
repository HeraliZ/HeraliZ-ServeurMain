package fr.heraliz.vehicules.client;

import fr.heraliz.vehicules.HeralizVehicules;
import fr.heralisz.utils.routes.RoutesRendu;
import net.minecraft.client.Minecraft;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import org.ywzj.vehicle.entity.ContainerCraft;
import org.ywzj.vehicle.entity.vehicle.WheeledVehicle;

import java.lang.invoke.MethodHandles;
import java.lang.invoke.VarHandle;
import java.util.ArrayList;
import java.util.List;

/**
 * Les roues sur la route que l'on voit (24/12, nouvelle île).
 * <p>Le serveur pose les véhicules sur les blocs ({@code RouesAuSol}). La chaussée lisse dessinée par-dessus ({@link RoutesRendu})
 * passe 7 cm plus haut, jusqu'à 18 cm dans une pente et un peu plus au milieu, bombé : les pneus s'y enfonçaient d'autant. Ici, la
 * hauteur reçue du serveur est relevée sur cette chaussée, avant que Limitless Vehicle ne lisse le mouvement : véhicule, passagers et
 * caméra montent ensemble. Rien ne change ailleurs que sur une chaussée dessinée, ni pour le serveur.
 * <p>Coût : quelques mètres de tracé regardés par véhicule qui bouge et par tick, une fois par seconde s'il est garé ; rien à l'image.
 */
final class RouesSurRoute {
    /** Au-delà (blocs), ce n'est plus l'épaisseur de la chaussée : on ne touche à rien. */
    private static final double MAX = 0.36;

    private static final class Suivi {
        final WheeledVehicle v;
        final int[] trace = {-1, 0};
        /** Dernière hauteur de la chaussée au-dessus des blocs, et part appliquée (0 à 1) : on monte sur la route et on en descend en douceur. */
        double hausse, part, posee = Double.NaN;

        Suivi(WheeledVehicle v) {
            this.v = v;
        }
    }

    private static final List<Suivi> SUIVIS = new ArrayList<>();
    /** Position reçue vers laquelle ywzj avance encore (champs protégés de {@code ContainerCraft}). */
    private static VarHandle lerpX, lerpY, lerpZ, lerpPas;

    private RouesSurRoute() {
    }

    static void init() {
        try {
            MethodHandles.Lookup l = MethodHandles.privateLookupIn(ContainerCraft.class, MethodHandles.lookup());
            lerpX = l.findVarHandle(ContainerCraft.class, "lerpX", double.class);
            lerpY = l.findVarHandle(ContainerCraft.class, "lerpY", double.class);
            lerpZ = l.findVarHandle(ContainerCraft.class, "lerpZ", double.class);
            lerpPas = l.findVarHandle(ContainerCraft.class, "lerpSteps", int.class);
        } catch (ReflectiveOperationException | LinkageError ex) {
            HeralizVehicules.LOG.warn("[vehicules] hauteur des roues sur la chaussee dessinee : non reglee ({})", ex.toString());
            return;
        }
        MinecraftForge.EVENT_BUS.addListener(RouesSurRoute::arrive);
        MinecraftForge.EVENT_BUS.addListener(EventPriority.HIGH, RouesSurRoute::tick);
    }

    private static void arrive(EntityJoinLevelEvent e) {
        if (e.getLevel().isClientSide() && e.getEntity() instanceof WheeledVehicle v) SUIVIS.add(new Suivi(v));
    }

    /** Avant le tick des entités : la position arrivée du serveur n'a pas encore servi. */
    private static void tick(TickEvent.ClientTickEvent e) {
        if (e.phase != TickEvent.Phase.START || SUIVIS.isEmpty()) return;
        Minecraft mc = Minecraft.getInstance();
        for (int i = SUIVIS.size() - 1; i >= 0; i--) {
            Suivi s = SUIVIS.get(i);
            if (s.v.isRemoved() || s.v.level() != mc.level) {
                SUIVIS.remove(i);
                continue;
            }
            if ((int) lerpPas.get((ContainerCraft) s.v) > 0) {
                double y = (double) lerpY.get((ContainerCraft) s.v);
                if (y == s.posee) continue;   // déjà relevée
                double veut = hausse(s, (double) lerpX.get((ContainerCraft) s.v), y, (double) lerpZ.get((ContainerCraft) s.v));
                if (veut > 0.0) {
                    s.hausse = veut;   // sur la chaussée, sa hauteur exacte : elle n'a pas les paliers des blocs
                    s.part = Math.min(1.0, s.part + 0.25);
                } else {
                    s.part = Math.max(0.0, s.part - 0.25);
                }
                s.posee = y + s.hausse * s.part;
                lerpY.set((ContainerCraft) s.v, s.posee);
            } else if ((s.v.tickCount + s.v.getId()) % 20 == 0) {
                // garé, ou arrivé avant que la route ne soit dessinée : par rapport à la dernière position du serveur
                Vec3 p = s.v.getPositionCodec().decode(0L, 0L, 0L);
                double veut = hausse(s, p.x, p.y, p.z);
                if (Math.abs(p.y + veut - s.v.getY()) < 0.005 || Math.abs(p.y - s.v.getY()) > MAX) continue;
                s.hausse = veut;
                s.part = veut > 0.0 ? 1.0 : 0.0;
                s.v.setPos(s.v.getX(), p.y + veut, s.v.getZ());
            }
        }
    }

    private static double hausse(Suivi s, double x, double y, double z) {
        double h = RoutesRendu.surface(x, y, z, s.trace) - y;
        return h > 0.0 && h < MAX ? h : 0.0;   // NaN (pas de chaussée dessinée) : 0
    }
}
