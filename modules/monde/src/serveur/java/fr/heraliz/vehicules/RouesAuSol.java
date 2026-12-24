package fr.heraliz.vehicules;

import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jetbrains.annotations.Nullable;
import org.joml.Vector3f;
import org.ywzj.vehicle.entity.vehicle.AbstractVehicle;
import org.ywzj.vehicle.entity.vehicle.WheeledVehicle;
import org.ywzj.vehicle.vehicle.PhysicsEngine;
import org.ywzj.vehicle.vehicle.structure.VehicleCubeOBB;

import java.util.ArrayList;
import java.util.List;

/**
 * Les roues portent le véhicule (24/12, nouvelle île).
 * <p>Le moteur de Limitless Vehicle ne connaît que deux sols : le bloc entier et la dalle. Les routes et les collines de l'île
 * sont en couches de 1/8 de bloc ({@code heraliz_decors:couche_*}) : chaque couche comptait pour un bloc plein, et sur toute
 * pente la voiture roulait 0,4 à 0,6 bloc au-dessus de la route (jusqu'à 2,8), en montant ou en tombant d'un bloc d'un coup
 * (mesuré sur un vrai serveur, pentes de 5 à 20 %).
 * <p>Ici, à chaque tick d'un véhicule à roues qui roule, chaque roue lit la vraie hauteur du sol sous elle (couche, dalle,
 * escalier, neige : la forme de collision du bloc) en trois points, ce qui arrondit les paliers ; le véhicule se pose sur ses
 * roues et prend la pente de la route, en longueur et en travers. La bascule du moteur ({@code rotAndFallByGravity}) ne joue
 * alors pas ; elle reprend la main dès que les roues ne portent plus : essieu au-dessus du vide, chute, véhicule couché ou
 * retourné, eau, explosion.
 * <p>Obstacles ({@link #murs}) : une marche d'un bloc au plus se monte, comme avant (trottoir, bordure) ; plus haut, ou une
 * clôture, une glissière, un muret mince de plus d'un demi-bloc, c'est un mur : le véhicule s'arrête au lieu de sauter
 * par-dessus.
 * <p>À l'arrêt et sans conducteur, le véhicule dort ({@link #dort}) : ni ses 350 lectures de blocs par tick (contacts et eau) ni
 * son paquet aux joueurs qui le voient ; le sol est relu une fois par seconde, et il se réveille dès qu'on le pousse.
 * <p>En roulant, seuls les points de contact utiles sont regardés (flancs, avant et arrière au-dessus de 1,7 bloc) : le dessous est
 * l'affaire des roues.
 * <p>Branchements : {@code VehiculeStableMixin}, {@code VehiculeConduiteMixin}, {@code VehiculeContactsMixin}. Réglage
 * {@code roues_au_sol} ({@link VehiculesConfig#ROUES_AU_SOL}) : à false, le moteur d'origine.
 */
public final class RouesAuSol {
    /** Marche montée par une roue (blocs), comme la montée du moteur. */
    private static final double MONTEE = 1.0;
    /** Creux où une roue descend encore toucher le sol (blocs) ; plus bas, elle est au-dessus du vide. */
    private static final double CREUX = 1.25;
    /** Obstacle mince (clôture, glissière, poteau) : au-delà de cette hauteur (blocs), une roue ne passe plus dessus. */
    private static final double MINCE = 0.55;
    /** Espace gardé entre le véhicule et un mur (blocs). */
    private static final double MARGE = 0.06;
    /** Pas de côté d'un véhicule qui touche un obstacle du coin (blocs par tick). */
    private static final double GLISSE = 0.2;
    /** Inclinaison au-delà de laquelle le véhicule n'est plus sur ses roues (degrés). */
    private static final float COUCHE = 42.0F;
    /** Pente la plus raide qu'un véhicule monte (degrés, 28° : un bloc pour deux) : au-delà, c'est un mur. */
    private static final float PENTE_MAX = 28.0F;
    /** Part du chemin vers la hauteur et la pente du sol faite à chaque tick, et rotation la plus vive (degrés par tick). */
    private static final double SUIVI = 0.5;
    private static final float ROTATION = 7.0F;
    /** Vitesse vers le haut (blocs par tick) au-delà de laquelle le véhicule a été projeté : au moteur de jouer. */
    private static final float PROJETE = 0.08F;
    /** Un véhicule qui dort relit le sol sous lui tous les ... ticks. */
    private static final int VEILLE = 20;

    private RouesAuSol() {
    }

    /** Moteur physique d'un véhicule, avec ce qu'on en retient (VehiculeStableMixin). */
    public interface Moteur {
        Etat heralizVehicules$roues();
    }

    /** Boîte d'un véhicule, avec ses points de contact (VehiculeContactsMixin) : lesquels regarder ce tick. */
    public interface Boite {
        int TOUS = 0, PORTE = 1, AUCUN = 2;

        void heralizVehicules$contacts(int lesquels);
    }

    /** Ce qu'on retient d'un véhicule d'un tick à l'autre. */
    public static final class Etat {
        /** Porté par ses roues au dernier tick. */
        public boolean porte;
        /** Ce tick, le véhicule dort : le moteur ne calcule rien. */
        public boolean dort;
        /** Au dernier calcul, il n'y avait plus rien à bouger : ni hauteur, ni pente. Un véhicule tout juste posé finit de descendre avant de dormir. */
        private boolean calme;
        private double x, y, z, chute;
        private float lacet;
        private int repos;
        private final double[] h = new double[4], choc = new double[2];
        /** Colonnes déjà regardées devant le véhicule ce tick, et leur mur (null : rien). */
        private final long[] colonnes = new long[24];
        private final AABB[] murs = new AABB[24];
        private int vues;
    }

    /** Place des roues (blocs, depuis le milieu du véhicule) : demi-voie, essieu avant, essieu arrière, demi-longueur lue sous chaque roue. */
    private record Roues(double cote, double avant, double arriere, double pneu) {
    }

    private static final Roues BUGGY = new Roues(0.86, 1.89, -1.85, 0.45);
    private static final Roues MOTO = new Roues(0.0, 0.86, -0.73, 0.35);
    /** Un essieu à l'avant, deux à l'arrière (1,94 et 3,19) : lus au milieu, sur toute leur longueur. */
    private static final Roues CAMION = new Roues(1.02, 2.50, -2.57, 0.63);
    private static final Roues FOURGON = new Roues(0.94, 1.44, -1.56, 0.45);

    private static Roues roues(AbstractVehicle v) {
        return switch (v.getVehicleId().getPath()) {
            case "atv_mrzr4" -> BUGGY;
            case "motorcycle" -> MOTO;
            case "dump_truck" -> CAMION;
            case "hiace" -> FOURGON;
            default -> {
                VehicleCubeOBB c = v.getMainCubeOBB();
                yield new Roues(c.getWidth() * 0.44, c.getDepth() * 0.3, c.getDepth() * -0.3, 0.45);
            }
        };
    }

    private static boolean actif() {
        try {
            return VehiculesConfig.ROUES_AU_SOL.get();
        } catch (IllegalStateException pasEncoreCharge) {
            return VehiculesConfig.ROUES_AU_SOL.getDefault();
        }
    }

    /**
     * Au début du tick du véhicule : dort-il ? Posé sur ses roues, sans conducteur, immobile, volant droit, et le sol sous lui relu
     * depuis moins d'une seconde.
     */
    public static boolean dort(WheeledVehicle v) {
        Etat e = ((Moteur) v.physicsEngine).heralizVehicules$roues();
        Vec3 d = v.getDeltaMovement();
        e.dort = e.porte && e.calme && v.getDriver() == null && d.x == 0.0 && d.y == 0.0 && d.z == 0.0 && v.getTurnAngle() == 0.0F
                && v.getX() == e.x && v.getY() == e.y && v.getZ() == e.z && v.getYRot() == e.lacet
                && (v.tickCount + v.getId()) % VEILLE != 0 && actif();
        if (v.getMainCubeOBB() instanceof Boite b) b.heralizVehicules$contacts(e.dort ? Boite.AUCUN : e.porte && actif() ? Boite.PORTE : Boite.TOUS);
        return e.dort;
    }

    /**
     * Pose le véhicule sur ses roues. Vrai : c'est fait (hauteur, inclinaison, vitesse verticale), le moteur ne calcule ni chute ni
     * bascule ce tick. Faux : ses roues ne le portent pas, le moteur fait son travail. {@code contacts} : ceux du moteur ce tick ; sans
     * aucun, il n'a pas appliqué le frottement des roues, fait ici.
     */
    public static boolean porter(PhysicsEngine moteur, Etat e, List<VehicleCubeOBB.CubePoint> contacts) {
        AbstractVehicle v = moteur.vehicle;
        if (e.dort) return true;
        if (!(v instanceof WheeledVehicle) || !actif() || v.getMainCubeOBB() == null || noye(v)
                || moteur.velocity.y > PROJETE || Math.abs(v.getXRot()) > COUCHE || Math.abs(v.getZRot()) > COUCHE) {
            return laisser(e);
        }
        double x = v.getX(), y = v.getY(), z = v.getZ();
        float lacet = v.getYRot();
        if (e.porte && e.calme && v.getDriver() != null && x == e.x && y == e.y && z == e.z && lacet == e.lacet && ++e.repos < VEILLE) {
            if (contacts.isEmpty()) frotter(moteur);
            return pose(moteur, v);
        }
        e.repos = 0;
        Roues r = roues(v);
        float tangage = v.getXRot(), roulis = v.getZRot();
        double sinT = Mth.sin(tangage * Mth.DEG_TO_RAD), cosT = Mth.cos(tangage * Mth.DEG_TO_RAD), sinR = Mth.sin(roulis * Mth.DEG_TO_RAD);
        double dx = -Mth.sin(lacet * Mth.DEG_TO_RAD), dz = Mth.cos(lacet * Mth.DEG_TO_RAD);   // devant ; la gauche : (dz, -dx)
        // chemin fait ce tick dans la pente où se trouve déjà le véhicule : dans une pente régulière, aucun retard sur la route
        double chemin = e.porte ? (x - e.x) * dx + (z - e.z) * dz : 0.0;
        double prevu = y - (Math.abs(chemin) < 2.0 ? chemin * sinT / Math.max(0.5, cosT) : 0.0);
        Level l = v.level();
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        double[] h = e.h;   // avant gauche, avant droite, arrière gauche, arrière droite
        for (int i = 0; i < 4; i++) {
            if (r.cote == 0.0 && (i & 1) == 1) {
                h[i] = h[i - 1];   // deux roues : une seule par essieu
                continue;
            }
            double lz = i < 2 ? r.avant : r.arriere, lx = (i & 1) == 0 ? r.cote : -r.cote;
            double ref = prevu - lz * sinT + lx * sinR, somme = 0.0;
            int lus = 0;
            for (int k = -1; k <= 1; k++) {
                double a = lz * cosT + k * r.pneu;
                double s = sol(l, m, x + dx * a + dz * lx, z + dz * a - dx * lx, ref - k * r.pneu * sinT);
                if (s == s) {
                    somme += s;
                    lus++;
                }
            }
            h[i] = lus == 0 ? Double.NaN : somme / lus;
        }
        double avant = essieu(h[0], h[1]), arriere = essieu(h[2], h[3]);
        if (avant != avant || arriere != arriere) return laisser(e);   // un essieu au-dessus du vide : au moteur de le faire basculer
        double ecart = r.avant - r.arriere, sol = arriere + (avant - arriere) * (-r.arriere / ecart);
        if (sol < prevu - MONTEE) return laisser(e);   // en l'air : chute du moteur
        float pente = (float) (Mth.atan2(arriere - avant, ecart) * Mth.RAD_TO_DEG);
        if (Math.abs(pente) > PENTE_MAX && (pente < 0) == (chemin > 0) && Math.abs(chemin) > 1.0E-3 && e.porte) {
            // trop raide pour monter : arrêté au pied, comme contre un mur
            v.setPos(e.x, e.y, e.z);
            moteur.velocity.set(0.0F, 0.0F, 0.0F);
            return pose(moteur, v);
        }
        float devers = r.cote == 0.0 ? 0.0F
                : (float) (Mth.atan2(essieu(h[0], h[2]) - essieu(h[1], h[3]), 2.0 * r.cote) * Mth.RAD_TO_DEG);
        double reste = (sol - prevu) * SUIVI;
        if (reste < -0.01) {
            e.chute = Math.min(0.6, e.chute + 0.06);   // descend au plus vite comme on tombe
            reste = Math.max(reste, -e.chute);
        } else {
            e.chute = 0.0;
            reste = Math.min(reste, 0.4);
        }
        double haut = prevu + reste;
        if (Math.abs(sol - haut) < 2.0E-3) haut = sol;
        if (Math.abs(haut - y) > 1.0E-4) v.setPos(x, haut, z);
        float t = vers(tangage, Mth.clamp(pente, -PENTE_MAX, PENTE_MAX)), q = vers(roulis, Mth.clamp(devers, -PENTE_MAX, PENTE_MAX));
        if (t != tangage) v.setXRot(t);
        if (q != roulis) v.setZRot(q);
        e.calme = Math.abs(haut - y) <= 1.0E-4 && t == tangage && q == roulis;
        e.porte = true;
        e.x = x;
        e.y = v.getY();
        e.z = z;
        e.lacet = lacet;
        if (contacts.isEmpty()) frotter(moteur);
        return pose(moteur, v);
    }

    /** Frottement des roues, comme {@code decelerationByFriction} du moteur quand le véhicule touche le sol. */
    private static void frotter(PhysicsEngine moteur) {
        Vector3f d = moteur.velocity;
        float vite = (float) Math.sqrt(d.x * d.x + d.z * d.z);
        if (vite <= 0.0F) return;
        float k = Math.max(0.0F, vite - moteur.physicsInfo.friction / Math.max(moteur.physicsInfo.mass, 0.001F)) / vite;
        d.x *= k;
        d.z *= k;
    }

    /** De l'eau à plus d'un bloc au-dessus des roues : le véhicule flotte ou coule, au moteur de jouer. Un gué se passe sur ses roues. */
    private static boolean noye(AbstractVehicle v) {
        return v.isInWater() && !v.level().getFluidState(BlockPos.containing(v.getX(), v.getY() + 1.0, v.getZ())).isEmpty();
    }

    private static boolean pose(PhysicsEngine moteur, AbstractVehicle v) {
        moteur.velocity.y = 0.0F;
        moteur.rotV = 0.0F;
        v.setOnGround(true);
        return true;
    }

    private static boolean laisser(Etat e) {
        e.porte = false;
        e.calme = false;
        e.chute = 0.0;
        return false;
    }

    private static float vers(float de, float a) {
        float d = a - de;
        if (Math.abs(d) < 0.05F) return de;
        return de + Mth.clamp((float) (d * SUIVI), -ROTATION, ROTATION);
    }

    /** Hauteur d'un essieu : la moyenne de ses deux roues, ou celle des deux qui touche le sol. */
    private static double essieu(double a, double b) {
        return a != a ? b : b != b ? a : (a + b) * 0.5;
    }

    /** Un sol : cette forme couvre toute sa case (bloc, couche, dalle, escalier, tapis), pas un objet mince posé dedans. */
    private static boolean plancher(VoxelShape f) {
        return f.max(Direction.Axis.X) - f.min(Direction.Axis.X) > 0.85 && f.max(Direction.Axis.Z) - f.min(Direction.Axis.Z) > 0.85;
    }

    /**
     * Dessus du sol dans la colonne (x, z) autour de la hauteur {@code ref} de la roue : du plus haut qu'elle puisse monter au plus
     * bas qu'elle puisse descendre. {@code ref} devant un mur (c'est {@link #murs} qui arrête), NaN au-dessus du vide.
     */
    private static double sol(Level l, BlockPos.MutableBlockPos m, double x, double z, double ref) {
        int bx = Mth.floor(x), bz = Mth.floor(z);
        double fx = x - bx, fz = z - bz, max = ref + MONTEE + 0.05;
        for (int y = Mth.floor(max), bas = Mth.floor(ref - CREUX); y >= bas; y--) {
            BlockState s = l.getBlockState(m.set(bx, y, bz));
            if (s.isAir()) continue;
            VoxelShape f = s.getCollisionShape(l, m);
            if (f.isEmpty()) continue;
            double t = f.max(Direction.Axis.Y, fz, fx);
            if (t == Double.NEGATIVE_INFINITY) continue;
            t += y;
            if (t > ref + MINCE && !plancher(f)) continue;   // poteau, clôture, glissière : la roue ne grimpe pas dessus
            return t > max ? ref : t < ref - CREUX ? Double.NaN : t;
        }
        return Double.NaN;
    }

    /**
     * Points de contact passés au calcul des chocs du moteur, pour un véhicule porté par ses roues : ni le sol, ni l'air qui reste
     * au-dessus d'une couche ou d'une dalle dans sa case (le moteur la compte pleine). Le moteur ne regarde les obstacles qu'à partir
     * de 1,7 bloc au-dessus des roues, et avec un tick de retard : à 58 km/h, il traversait un mur d'un bloc d'épaisseur. Le chemin
     * de ce tick est donc mesuré d'abord ({@link #libre}) : le véhicule s'arrête au ras de l'obstacle.
     */
    public static List<VehicleCubeOBB.CubePoint> murs(PhysicsEngine moteur, Etat e, List<VehicleCubeOBB.CubePoint> points) {
        AbstractVehicle v = moteur.vehicle;
        VehicleCubeOBB cube = v.getMainCubeOBB();
        if (e.dort) return List.of();
        if (cube == null) return points;
        double dx = -Mth.sin(v.getYRot() * Mth.DEG_TO_RAD), dz = Mth.cos(v.getYRot() * Mth.DEG_TO_RAD);
        double va = moteur.velocity.x * dx + moteur.velocity.z * dz;
        if (Math.abs(va) > 1.0E-3 && libre(v, cube, e, va, dx, dz)) {
            double peut = e.choc[0] - va, cote = e.choc[1];
            moteur.velocity.add((float) (peut * dx + cote * dz), 0.0F, (float) (peut * dz - cote * dx));
        }
        if (points.isEmpty()) return points;
        double bas = -cube.getHeight() / 2.0 + cube.spaceY;
        List<VehicleCubeOBB.CubePoint> gardes = null;
        int cotes = 0;   // un bit par côté déjà repoussé ce tick
        for (int i = 0, n = points.size(); i < n; i++) {
            VehicleCubeOBB.CubePoint p = points.get(i);
            VehicleCubeOBB.CubeFace face = p.cubeFace();
            if (face == VehicleCubeOBB.CubeFace.BOTTOM) continue;
            if (face == VehicleCubeOBB.CubeFace.TOP || p.obbLocalPos().y >= bas) {
                if (sousLui(v.level(), p)) continue;
                if (gardes == null) gardes = new ArrayList<>();
                gardes.add(p);
                continue;
            }
            // flancs : un mur bas repousse doucement, comme le moteur pour un mur haut
            boolean gauche = face == VehicleCubeOBB.CubeFace.LEFT;
            if (!gauche && face != VehicleCubeOBB.CubeFace.RIGHT) continue;
            int bit = gauche ? 1 : 2;
            if ((cotes & bit) != 0 || !barre(v, cube, p)) continue;
            cotes |= bit;
            double d = moteur.velocity.x * dz - moteur.velocity.z * dx;   // vers la gauche
            double voulu = gauche ? (d > 0 ? 0.0 : Math.min(d, -moteur.bounce)) : (d < 0 ? 0.0 : Math.max(d, moteur.bounce));
            moteur.velocity.add((float) ((voulu - d) * dz), 0.0F, (float) ((d - voulu) * dx));
        }
        return gardes == null ? List.of() : gardes;
    }

    /**
     * Le véhicule touche-t-il un mur ce tick en avançant de {@code va} (négatif : en marche arrière) ? Cinq lignes sur sa largeur, dans
     * les cases traversées seulement (dix à quinze à pleine vitesse). Vrai : {@code choc} = chemin permis, et pas de côté (blocs, vers la
     * gauche). Un seul coin touché (poteau, sac de sable au bord) : le véhicule ralentit et glisse à côté au lieu de s'arrêter net.
     */
    private static boolean libre(AbstractVehicle v, VehicleCubeOBB c, Etat e, double va, double dx, double dz) {
        double sens = Math.signum(va), bout = va > 0 ? c.z + c.depth : c.z, tout = Math.abs(va);
        double roue = v.getY() - bout * Mth.sin(v.getXRot() * Mth.DEG_TO_RAD);   // hauteur des roues au bout du véhicule
        double haut = Math.min(c.height, 2.0), milieu = tout, droite = tout, gauche = tout;
        bout *= Mth.cos(v.getXRot() * Mth.DEG_TO_RAD);
        Level l = v.level();
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        double[] choc = e.choc;
        e.vues = 0;
        for (int i = 0; i < 5; i++) {
            double cote = c.x + c.width * (0.03 + 0.235 * i), reste = tout;
            double ax = v.getX() + dx * bout + dz * cote, az = v.getZ() + dz * bout - dx * cote, rx = dx * sens, rz = dz * sens;
            int px = Integer.MIN_VALUE, pz = 0;
            for (double t = 0.0; ; t += 0.4) {
                double u = Math.min(t, reste + MARGE);
                int bx = Mth.floor(ax + rx * u), bz = Mth.floor(az + rz * u);
                if (bx != px || bz != pz) {
                    px = bx;
                    pz = bz;
                    AABB o = colonne(e, l, m, bx, bz, roue, haut);
                    if (o != null) {
                        double d = entree(o, ax, az, rx, rz);
                        if (d < reste + MARGE) reste = Math.max(0.0, d - MARGE);
                    }
                }
                if (u < t) break;
            }
            if (i == 0) droite = reste;
            else if (i == 4) gauche = reste;
            else milieu = Math.min(milieu, reste);
        }
        if (milieu >= tout && droite >= tout && gauche >= tout) return false;
        boolean coin = milieu >= tout && (droite >= tout || gauche >= tout);
        choc[0] = sens * (coin ? Math.max(Math.min(droite, gauche), tout * 0.6) : Math.min(milieu, Math.min(droite, gauche)));
        choc[1] = !coin ? 0.0 : gauche < tout ? -GLISSE : GLISSE;
        return true;
    }

    /** {@link #obstacle}, une seule fois par colonne et par tick : les cinq lignes passent souvent dans les mêmes cases. */
    @Nullable
    private static AABB colonne(Etat e, Level l, BlockPos.MutableBlockPos m, int bx, int bz, double roue, double haut) {
        long cle = (long) bx << 32 ^ bz & 0xffffffffL;
        for (int i = 0; i < e.vues; i++) if (e.colonnes[i] == cle) return e.murs[i];
        AABB o = obstacle(l, m, bx, bz, roue, haut);
        if (e.vues < e.murs.length) {
            e.colonnes[e.vues] = cle;
            e.murs[e.vues++] = o;
        }
        return o;
    }

    /** Distance jusqu'à cette boîte, vue de dessus, depuis (x, z) dans la direction (rx, rz) ; infinie si la ligne la manque ou en sort. */
    private static double entree(AABB o, double x, double z, double rx, double rz) {
        double t0 = -1.0E9, t1 = 1.0E9;
        if (Math.abs(rx) < 1.0E-6) {
            if (x < o.minX || x > o.maxX) return Double.POSITIVE_INFINITY;
        } else {
            double a = (o.minX - x) / rx, b = (o.maxX - x) / rx;
            t0 = Math.max(t0, Math.min(a, b));
            t1 = Math.min(t1, Math.max(a, b));
        }
        if (Math.abs(rz) < 1.0E-6) {
            if (z < o.minZ || z > o.maxZ) return Double.POSITIVE_INFINITY;
        } else {
            double a = (o.minZ - z) / rz, b = (o.maxZ - z) / rz;
            t0 = Math.max(t0, Math.min(a, b));
            t1 = Math.min(t1, Math.max(a, b));
        }
        return t0 > t1 || t0 < -MARGE * 2 ? Double.POSITIVE_INFINITY : t0;
    }

    /** Le mur de cette colonne pour une roue à la hauteur {@code roue} et un véhicule haut de {@code haut}, ou null : rien, ou une marche qui se monte. */
    @Nullable
    private static AABB obstacle(Level l, BlockPos.MutableBlockPos m, int bx, int bz, double roue, double haut) {
        for (int y = Mth.floor(roue + MINCE), fin = Mth.floor(roue + haut); y <= fin; y++) {
            BlockState s = l.getBlockState(m.set(bx, y, bz));
            if (s.isAir()) continue;
            VoxelShape f = s.getCollisionShape(l, m);
            if (!f.isEmpty() && y + f.min(Direction.Axis.Y) < roue + haut && mur(s, f, y + f.max(Direction.Axis.Y) - roue)) return f.bounds().move(bx, y, bz);
        }
        return null;
    }

    /** Un bloc dont le dessus est à {@code haut} blocs au-dessus des roues est-il un mur ? Un sol jusqu'à une marche d'un bloc se monte ; un objet, non. */
    private static boolean mur(BlockState s, VoxelShape f, double haut) {
        return haut > MONTEE + 0.15 || haut > MINCE && (!plancher(f) || s.getBlock().builtInRegistryHolder().key().location().getNamespace().equals("heraliz_loot"));
    }

    /** Vrai : le bloc touché sur un flanc, en bas du véhicule, est un mur ({@link #mur}). */
    private static boolean barre(AbstractVehicle v, VehicleCubeOBB cube, VehicleCubeOBB.CubePoint p) {
        VehicleCubeOBB.CubePointContext c = p.cubePointContext;
        if (c == null || c.blockPos() == null || c.blockState() == null) return false;
        BlockPos pos = BlockPos.containing(c.blockPos());
        VoxelShape f = c.blockState().getCollisionShape(v.level(), pos);
        if (f.isEmpty()) return false;
        double roue = p.cachedWorldPos().y - (p.obbLocalPos().y + cube.obb().extents().y);   // hauteur des roues à cet endroit
        if (!mur(c.blockState(), f, pos.getY() + f.max(Direction.Axis.Y) - roue)) return false;
        double fx = p.cachedWorldPos().x - pos.getX(), fz = p.cachedWorldPos().z - pos.getZ();   // là où il est dans sa case, pas toute la case
        return fx > f.min(Direction.Axis.X) - MARGE && fx < f.max(Direction.Axis.X) + MARGE
                && fz > f.min(Direction.Axis.Z) - MARGE && fz < f.max(Direction.Axis.Z) + MARGE;
    }

    /** Vrai : le bloc touché est un sol plus bas que ce point (couche, dalle, chemin, tapis), pas un mur. */
    private static boolean sousLui(Level l, VehicleCubeOBB.CubePoint p) {
        VehicleCubeOBB.CubePointContext c = p.cubePointContext;
        if (c == null || c.blockPos() == null || c.blockState() == null) return false;
        Vec3 coin = c.blockPos();
        VoxelShape f = c.blockState().getCollisionShape(l, BlockPos.containing(coin.x, coin.y, coin.z));
        if (f.isEmpty()) return true;
        double haut = f.max(Direction.Axis.Y);
        return haut < 1.0 && p.cachedWorldPos().y > coin.y + haut;
    }
}
