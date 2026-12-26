package fr.heraliz.vehicules.client;

import fr.heraliz.vehicules.HeralizVehicules;
import fr.heralisz.utils.routes.RoutesRendu;
import net.minecraft.client.Minecraft;
import net.minecraft.util.Mth;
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
 * <p>Le serveur pose les véhicules sur les blocs ({@code RouesAuSol}). Chez le joueur, deux écarts restaient :
 * <ul>
 *   <li>la chaussée lisse dessinée par-dessus les blocs ({@link RoutesRendu}) passe 7 cm plus haut, jusqu'à 18 cm dans une pente et un
 *   peu plus au milieu, bombé : les pneus s'y enfonçaient d'autant ;</li>
 *   <li>Limitless Vehicle lisse la position reçue sur trois ticks et l'avance de la vitesse du véhicule, mais la hauteur n'a pas de
 *   vitesse (les roues la donnent) : elle seule gardait trois ticks de retard. À 50 km/h dans une pente de 9 %, le véhicule
 *   roulait 20 cm au-dessus de la route en descente et 20 cm dedans en montée (mesuré dans le vrai jeu, {@code ci_conduite.json}).</li>
 * </ul>
 * <p>Ici, avant chaque tick du véhicule, sa hauteur est calculée là où ce tick va l'amener : celle de la chaussée dessinée, ou, hors
 * d'une chaussée, celle du serveur prolongée le long de sa pente et lissée comme le reste. Véhicule, passagers et caméra bougent
 * ensemble. Rien ne change pour le serveur, ni pour un véhicule en l'air.
 * <p>Coût : quelques mètres de tracé regardés par véhicule qui bouge et par tick, une fois par seconde s'il est garé ; rien à l'image.
 */
final class RouesSurRoute {
    /** Au-delà (blocs), ce n'est plus l'épaisseur de la chaussée : on ne touche à rien. */
    private static final double MAX = 0.36;
    /** Hauteur du serveur, estimée là où va le véhicule : elle peut dépasser un peu la chaussée. */
    private static final double MIN = -0.12;
    /** En dessous (blocs par tick), ywzj compte la vitesse pour nulle. */
    private static final double NUL = 0.001;

    private static final class Suivi {
        final WheeledVehicle v;
        final int[] trace = {-1, 0};
        /** Dernière position reçue du serveur. */
        double rx, ry, rz;
        /** Hauteur du véhicule sur les blocs, lissée ; NaN : à reprendre d'où il est. */
        double base = Double.NaN;
        /** Dernière hauteur de la chaussée au-dessus des blocs, et part appliquée (0 à 1) : on monte sur la route et on en descend en douceur. */
        double hausse, part;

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
        if (mc.isPaused()) return;
        for (int i = SUIVIS.size() - 1; i >= 0; i--) {
            Suivi s = SUIVIS.get(i);
            if (s.v.isRemoved() || s.v.level() != mc.level) {
                SUIVIS.remove(i);
                continue;
            }
            int pas = (int) lerpPas.get((ContainerCraft) s.v);
            Vec3 d = s.v.getDeltaMovement();
            if (pas > 0 || Math.abs(d.x) >= NUL || Math.abs(d.z) >= NUL) {
                rouler(s, pas, d);
            } else if ((s.v.tickCount + s.v.getId()) % 20 == 0) {
                // garé, ou arrivé avant que la route ne soit dessinée : par rapport à la dernière position du serveur
                Vec3 p = s.v.getPositionCodec().decode(0L, 0L, 0L);
                double h = RoutesRendu.surface(p.x, p.y, p.z, s.trace) - p.y, veut = h > 0.0 && h < MAX ? h : 0.0;   // NaN (pas de chaussée dessinée) : 0
                if (Math.abs(p.y + veut - s.v.getY()) < 0.005 || Math.abs(p.y - s.v.getY()) > MAX) continue;
                s.base = Double.NaN;
                s.hausse = veut;
                s.part = veut > 0.0 ? 1.0 : 0.0;
                s.v.setPos(s.v.getX(), p.y + veut, s.v.getZ());
            }
        }
    }

    /**
     * Ce tick, ywzj fait un pas vers la position reçue ({@code pas} restants), puis avance x et z de la vitesse : la hauteur est donnée pour
     * l'endroit où ça mène.
     */
    private static void rouler(Suivi s, int pas, Vec3 d) {
        ContainerCraft c = s.v;
        if (pas >= 3) {   // position arrivée depuis le dernier tick
            s.rx = (double) lerpX.get(c);
            s.ry = (double) lerpY.get(c);
            s.rz = (double) lerpZ.get(c);
        }
        if (Math.abs(d.y) >= NUL || pas == 0 && s.base != s.base) {   // en l'air : le moteur fait son travail
            if (pas > 0 && pas < 3) lerpY.set(c, s.ry);
            s.base = Double.NaN;
            s.part = 0.0;
            return;
        }
        double x = s.v.getX(), y = s.v.getY(), z = s.v.getZ(), k = pas > 0 ? 1.0 / pas : 0.0;
        double vx = (s.rx - x) * k + (Math.abs(d.x) < NUL ? 0.0 : d.x), vz = (s.rz - z) * k + (Math.abs(d.z) < NUL ? 0.0 : d.z);
        float lacet = s.v.getYRot() * Mth.DEG_TO_RAD;
        double fx = -Mth.sin(lacet), fz = Mth.cos(lacet), pente = -Math.tan(Mth.clamp(s.v.getXRot(), -30.0F, 30.0F) * Mth.DEG_TO_RAD);
        double serveur = s.ry + pente * Mth.clamp((x + vx - s.rx) * fx + (z + vz - s.rz) * fz, -4.0, 4.0);   // sa hauteur là où il va
        if (s.base != s.base) s.base = y - s.hausse * s.part;
        s.base += pente * (vx * fx + vz * fz);
        s.base = Math.abs(serveur - s.base) > 1.0 ? serveur : s.base + (serveur - s.base) * k;
        double route = RoutesRendu.surface(x + vx, serveur, z + vz, s.trace), h = route - serveur;
        if (h > MIN && h < MAX) {
            s.hausse = route - s.base;     // sur la chaussée, sa hauteur exacte : elle n'a pas les paliers des blocs
            s.part = Math.min(1.0, s.part + 0.25);
        } else {
            s.part = Math.max(0.0, s.part - 0.25);
        }
        double haut = s.base + s.hausse * s.part;
        if (pas == 0) {   // le serveur est en retard : ywzj n'avance plus que x et z, un pas de plus pour la hauteur
            lerpX.set(c, x);
            lerpZ.set(c, z);
            lerpPas.set(c, 1);
            lerpY.set(c, haut);
        } else {
            lerpY.set(c, y + pas * (haut - y));
        }
    }
}
