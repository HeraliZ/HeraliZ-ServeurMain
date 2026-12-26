package fr.heralisz.utils.zombies;

import net.minecraft.core.BlockPos;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.entity.ai.attributes.Attributes;
import net.minecraft.world.entity.ai.navigation.GroundPathNavigation;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.pathfinder.BlockPathTypes;
import net.minecraft.world.level.pathfinder.Node;
import net.minecraft.world.level.pathfinder.Path;
import net.minecraft.world.level.pathfinder.PathFinder;
import net.minecraft.world.phys.Vec3;
import org.jetbrains.annotations.Nullable;

import java.util.List;
import java.util.Set;

/**
 * Navigation des zombies HeraliZ (serveur, {@link ZombieSurvieServeur} ; 01/11, « pathfinding des zombies ultra opti »).
 * <p>
 * Le calcul d'un chemin (jusqu'à 560 cases parcourues) est le plus gros coût d'un zombie. L'attaque de Minecraft le refait
 * toutes les 4 à 10 ticks dès que la cible a bougé d'un bloc, même de loin, et même quand elle est hors d'atteinte (sur un
 * toit, derrière un mur ou une clôture : chaque calcul parcourt alors toutes les cases permises pour retomber sur le même
 * chemin incomplet). Ici, vers la MÊME cible, tant que le chemin en cours n'est pas fini :
 * <ul>
 * <li>sous {@code chemin_pres} blocs : comme Minecraft ;</li>
 * <li>de {@code chemin_pres} à {@value #LOIN} blocs : un calcul au plus toutes les {@code attente_moyen} ticks ;</li>
 * <li>au-delà : toutes les {@code attente_loin} ticks ;</li>
 * <li>cible hors d'atteinte (le dernier chemin n'y arrivait pas) restée au même endroit : toutes les {@code attente_bloque}
 * ticks, à toute distance, même quand le zombie est déjà au bout de ce chemin (au pied du mur).</li>
 * </ul>
 * Entre deux calculs, le zombie suit son chemin (vers l'endroit où était sa cible) et l'attaque de Minecraft le croit en
 * route. Nouvelle cible, chemin fini, rompu ou remplacé (promenade, bruit, Zombie Awareness) : calcul tout de suite, comme
 * avant. Réglages : {@code heraliz_zombies-server.toml} ; {@code ia_allegee = false} : comme Minecraft.
 * <p>
 * 26/12 (essai du comportement sur la nouvelle île) : le terrain est lu par {@link EvaluateurZombie} (meubles, couches), le zombie saute
 * les marches de couches trop hautes pour son pas ({@link #getGroundY}), une cible jugée hors d'atteinte a droit de temps en temps à
 * une recherche plus large, partagée par toute la horde ({@link CheminsZombies#large}), et deux zombies coincés de front dans une porte
 * se cèdent le passage ({@link #ceder}).
 */
final class NavigationZombie extends GroundPathNavigation {
    /** Au-delà, la cible est « loin » (blocs). */
    private static final double LOIN = 24.0;
    /** La cible « n'a pas bougé » : à moins de 1,5 bloc de sa place au dernier calcul. */
    private static final double IMMOBILE2 = 1.5 * 1.5;

    /** Identifiant de la créature visée par le dernier calcul (Integer.MIN_VALUE : chemin vers autre chose). */
    private int cible = Integer.MIN_VALUE;
    private int dernierCalcul;
    private double cx, cy, cz;
    /** Taille de recherche voulue par le niveau d'IA ({@link IaZombies}), rétablie après un chemin vers un bruit. */
    private float multiplicateur = 1.0F;

    NavigationZombie(Mob mob, Level level) {
        super(mob, level);
    }

    @Override
    protected PathFinder createPathFinder(int noeuds) {
        nodeEvaluator = new EvaluateurZombie();
        nodeEvaluator.setCanPassDoors(true);
        return new PathFinder(nodeEvaluator, noeuds);
    }

    /** Hauteur visée au prochain point : la couche posée dans la case compte, sinon le zombie ne saute pas une marche de 0,625 à 0,875. */
    @Override
    protected double getGroundY(Vec3 v) {
        double y = super.getGroundY(v);
        return ZombiesConfig.TERRAIN_PRECIS.get() ? Math.max(y, EvaluateurZombie.sol(level, BlockPos.containing(v))) : y;
    }

    /** Chemin vers une créature ; s'il n'y arrive pas, celui d'une recherche plus large ({@link CheminsZombies#large}). */
    @Override
    @Nullable
    public Path createPath(Entity e, int voulue) {
        // À un bloc près (26/12) : joueur debout sur une couche de sol, Minecraft vise la case AU-DESSUS de la sienne, où l'on ne marche pas. En
        // demandant cette case exacte, l'attaque qui commence parcourait toutes les cases permises alors que le zombie était déjà contre lui
        // (essai de la pente : 1,8 ms par calcul, le lieu le plus cher). La poursuite, elle, se contentait déjà d'un bloc.
        int precision = ZombiesConfig.CHEMINS_PRECIS.get() && !CheminsZombies.cibleDansEau(mob) ? Math.max(1, voulue) : voulue;
        Path p = super.createPath(e, precision);
        if (p == null) return null;
        if (CheminsZombies.cibleDansEau(mob)) return CheminsZombies.refuge(p) ? auBord(p) : p;
        if (p.canReach()) return p;
        // arrivé assez près pour frapper (joueur collé à un meuble) : rien à chercher de plus
        if (p.getDistToTarget() > 2.0F && ZombiesConfig.RECHERCHE_LARGE.get() > 0) {
            Path q = CheminsZombies.large(mob, e, () -> chercherLoin(p.getTarget(), precision));
            if (q != null) return q;
        }
        return ZombiesConfig.ATTENDRE.get() && auPlusPres(p) ? surPlace(p) : p;
    }

    /**
     * Cible hors d'atteinte (base fermée, toit) et zombie déjà rendu à peu près là où son chemin s'arrête : il n'a plus rien à gagner à
     * marcher. Avant, il repartait chaque seconde vers le même point, bousculé par les autres : une horde qui piétine en rond devant un
     * mur (essai du 26/12 : 1,2 bloc par seconde devant une base).
     */
    private boolean auPlusPres(Path p) {
        if (!mob.onGround() || p.getNodeCount() > 6 || p.getEndNode() == null) return false;
        double dx = p.getEndNode().x + 0.5 - mob.getX(), dz = p.getEndNode().z + 0.5 - mob.getZ();
        return dx * dx + dz * dz <= 9.0 && Math.abs(p.getEndNode().y - mob.getY()) <= 1.5;
    }

    /**
     * Cible dans l'eau, à {@code eau_refuge} blocs du bord au moins (26/12, réglage éteint : le propriétaire garde l'eau comme avant) : le zombie va jusqu'au
     * dernier bloc sec et l'attend là, tourné vers elle ; déjà dans l'eau, il n'avance plus. Dès qu'elle en sort, il repart.
     */
    private Path auBord(Path p) {
        int sec = 0;
        while (sec < p.getNodeCount() && p.getNode(sec).type != BlockPathTypes.WATER) sec++;
        if (sec == 0) return surPlace(p);
        List<Node> noeuds = new java.util.ArrayList<>(sec);
        for (int i = 0; i < sec; i++) noeuds.add(p.getNode(i));
        Path bord = new Path(noeuds, p.getTarget(), false);
        return auPlusPres(bord) ? surPlace(p) : bord;
    }

    /** Un chemin d'un seul point, sous ses pieds : l'attaque continue (il regarde sa cible et frappe si elle passe à portée), lui reste là. */
    private Path surPlace(Path p) {
        BlockPos ici = mob.blockPosition();
        return new Path(List.of(new Node(ici.getX(), ici.getY(), ici.getZ())), p.getTarget(), false);
    }

    /** La même recherche avec plus de cases et une marche plus longue (Minecraft : jamais plus loin que la portée de suivi, 35 pas). */
    @Nullable
    private Path chercherLoin(BlockPos but, int precision) {
        Path avant = path;
        float taille = multiplicateur, large = ZombiesConfig.RECHERCHE_LARGE.get().floatValue();
        super.setMaxVisitedNodesMultiplier(large);
        path = null;   // sinon Minecraft rend le chemin en cours vers la même case
        try {
            return createPath(Set.of(but), 16, true, precision, (float) mob.getAttributeValue(Attributes.FOLLOW_RANGE) * 1.7F);
        } finally {
            path = avant;
            super.setMaxVisitedNodesMultiplier(taille);
        }
    }

    // ------------------------------------------------------------------ portes
    /** Ticks passés contre un mur sans avancer, et ticks pendant lesquels ce zombie laisse passer l'autre. */
    private int contre, cede;
    private double px, pz;
    /** Où il recule pour laisser la place ; NaN : il attend sans bouger (vide ou mur derrière lui). */
    private double rx = Double.NaN, rz;

    @Override
    public void tick() {
        if (ZombiesConfig.CEDER.get() && ceder()) return;
        super.tick();
    }

    /**
     * Deux zombies de front dans un passage d'un bloc : chacun pousse, aucun ne passe (essai du 26/12 : 19 s devant la même porte). Au
     * bout d'une demi-seconde sans avancer, celui qui est le plus loin du prochain point recule d'un pas et laisse passer l'autre (essai
     * suivant : s'arrêter ne suffisait pas, il gardait la moitié du passage).
     * Vrai : il attend ce tick. La recherche du voisin n'a lieu que pour un zombie arrêté contre un mur.
     */
    private boolean ceder() {
        if (cede > 0) {
            cede--;
            if (!Double.isNaN(rx)) mob.getMoveControl().setWantedPosition(rx, mob.getY(), rz, speedModifier);
            return true;
        }
        double dx = mob.getX() - px, dz = mob.getZ() - pz;
        px = mob.getX();
        pz = mob.getZ();
        if (!mob.horizontalCollision || isDone() || dx * dx + dz * dz > 0.03 * 0.03) {
            contre = Math.max(0, contre - 2);
            return false;
        }
        if (++contre < 10) return false;
        contre = 0;
        Vec3 n = Vec3.atBottomCenterOf(path.getNextNodePos());
        double ici = mob.distanceToSqr(n.x, mob.getY(), n.z);
        for (ZombieSurvie z : level.getEntitiesOfClass(ZombieSurvie.class, mob.getBoundingBox().inflate(0.35, 0.2, 0.35))) {
            if (z == mob || !z.isAlive() || z.getNavigation().isDone()) continue;
            double la = z.distanceToSqr(n.x, z.getY(), n.z);
            if (la < ici || la == ici && z.getId() < mob.getId()) {
                cede = 12 + mob.getRandom().nextInt(10);
                reculer(n);
                return true;
            }
        }
        return false;
    }

    /** Un bloc en arrière du passage {@code n}, s'il y a la place et un sol. */
    private void reculer(Vec3 n) {
        rx = Double.NaN;
        double dx = mob.getX() - n.x, dz = mob.getZ() - n.z, d = Math.sqrt(dx * dx + dz * dz);
        if (d < 0.05) return;
        dx /= d;
        dz /= d;
        if (!level.noCollision(mob, mob.getBoundingBox().move(dx, 0.1, dz)) || level.noCollision(mob, mob.getBoundingBox().move(dx, -0.6, dz))) return;
        rx = mob.getX() + dx;
        rz = mob.getZ() + dz;
    }

    @Override
    public boolean moveTo(Entity e, double vitesse) {
        Path p = getPath();
        if (e.getId() == cible && p != null && garder(e, p, isDone())) {
            setSpeedModifier(vitesse);
            CheminsZombies.garde();
            return true;
        }
        boolean ok = super.moveTo(e, vitesse);   // passe par moveTo(Path, double) : la cible y est oubliée, puis notée ici
        cible = e.getId();
        dernierCalcul = mob.tickCount;
        cx = e.getX();
        cy = e.getY();
        cz = e.getZ();
        return ok;
    }

    /** Tout chemin posé (promenade, bruit, Zombie Awareness, attaque qui démarre) : le prochain vers une cible est calculé. */
    @Override
    public boolean moveTo(@Nullable Path chemin, double vitesse) {
        cible = Integer.MIN_VALUE;
        return super.moveTo(chemin, vitesse);
    }

    /**
     * Garder le chemin en cours plutôt que d'en calculer un nouveau ? {@code fini} : le zombie est déjà au bout de son
     * chemin ; seulement s'il était incomplet (cible hors d'atteinte, restée au même endroit) : le zombie reste au pied du
     * mur comme avec Minecraft, qui refaisait pourtant le même calcul complet toutes les 4 à 10 ticks.
     */
    private boolean garder(Entity e, Path p, boolean fini) {
        if (!ZombiesConfig.IA_ALLEGEE.get()) return false;
        int depuis = mob.tickCount - dernierCalcul;
        // hors d'atteinte et la cible n'a presque pas bougé : un nouveau calcul retomberait sur le même mur
        boolean bloque = !p.canReach() && e.distanceToSqr(cx, cy, cz) < IMMOBILE2;
        if (fini) return bloque && depuis < ZombiesConfig.ATTENTE_BLOQUE.get();
        double d2 = mob.distanceToSqr(e);
        int pres = ZombiesConfig.CHEMIN_PRES.get();
        int attente = d2 > LOIN * LOIN ? ZombiesConfig.ATTENTE_LOIN.get() : d2 > (double) pres * pres ? ZombiesConfig.ATTENTE_MOYEN.get() : 0;
        if (bloque) attente = Math.max(attente, ZombiesConfig.ATTENTE_BLOQUE.get());
        return depuis < attente;
    }

    /**
     * Un chemin ne charge jamais de tronçon (26/12) : Minecraft lit le bloc visé avant de chercher (pour descendre jusqu'au sol), et cette
     * lecture attend le tronçon s'il n'est pas là. Un point (bruit, promenade, son de Zombie Awareness) hors de la carte chargée : pas de chemin.
     */
    @Override
    @Nullable
    public Path createPath(BlockPos p, int precision) {
        return level.getChunkSource().getChunkNow(p.getX() >> 4, p.getZ() >> 4) == null ? null : super.createPath(p, precision);
    }

    @Override
    public void setMaxVisitedNodesMultiplier(float m) {
        multiplicateur = m;
        super.setMaxVisitedNodesMultiplier(m);
    }

    /**
     * Va flâner jusqu'à un point ({@link RodeurZombies}) : recherche entière, vitesse normale ; un point plus loin que sa portée de suivi est
     * approché par un bout de chemin dans sa direction. Puis la taille de recherche de son niveau d'IA est rétablie.
     */
    boolean flaner(double x, double y, double z) {
        double dx = x - mob.getX(), dy = y - mob.getY(), dz = z - mob.getZ();
        double d = Math.sqrt(dx * dx + dy * dy + dz * dz), portee = mob.getAttributeValue(Attributes.FOLLOW_RANGE) - 4.0, f = portee > 4.0 && d > portee ? portee / d : 1.0;
        float avant = multiplicateur;
        super.setMaxVisitedNodesMultiplier(1.0F);
        try {
            return moveTo(mob.getX() + dx * f, mob.getY() + dy * f, mob.getZ() + dz * f, 1.0);
        } finally {
            super.setMaxVisitedNodesMultiplier(avant);
        }
    }

    /**
     * Va voir un point (bruit, {@link StimuliZombies}) avec une recherche de chemin bornée à {@code facteur} fois celle de
     * Minecraft (et jamais plus grande que celle de son niveau d'IA), puis rétablit la taille de son niveau d'IA.
     */
    boolean allerVoir(double x, double y, double z, double vitesse, float facteur) {
        float avant = multiplicateur;
        super.setMaxVisitedNodesMultiplier(Math.min(avant, facteur));
        try {
            return moveTo(x, y, z, vitesse);
        } finally {
            super.setMaxVisitedNodesMultiplier(avant);
        }
    }
}
