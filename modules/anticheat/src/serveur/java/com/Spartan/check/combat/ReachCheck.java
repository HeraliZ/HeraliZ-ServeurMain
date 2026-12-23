package com.Spartan.check.combat;

import com.Spartan.check.CombatCheck;
import com.Spartan.config.SpartanConfig;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.ConcurrentHashMap;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;

/**
 * Détection de portée d'attaque anormale (reach), côté serveur.
 *
 * On mesure la distance entre l'œil de l'attaquant et le point le plus proche
 * de la hitbox de la cible, au moment où le serveur reçoit le coup. En survie
 * vanilla, cette distance ne dépasse pas ~3 blocs.
 *
 * Une marge est ajoutée selon le ping, l'interpolation du client et la vitesse
 * réelle de la cible : avec de la latence, la cible a pu bouger entre ce que le
 * joueur voyait et l'arrivée du coup sur le serveur.
 * La portée de base est celle du joueur (attribut Forge entity_reach), donc les
 * armes longues des mods sont prises en compte.
 *
 * Cible joueur (23/12) : sa vitesse lue au moment du coup vaut 0 une fois sur trois (son paquet de déplacement du tick
 * n'est pas encore arrivé), et la marge disparaissait : coups honnêtes au poing ou à l'outil sur un joueur qui court
 * refusés, puis mêlée bloquée 3 s. La marge suit maintenant le chemin qu'il a vraiment fait pendant ce délai ; une cible
 * immobile n'en donne aucune.
 */
public class ReachCheck extends CombatCheck {
    private static final double CLIENT_INTERPOLATION_S = 0.15;
    private static final double MAX_LAG_BONUS = 3.0; // plafond de la marge
    private static final double VANILLA_REACH = 3.0;
    /** Positions gardées par joueur (une par tick) : 1 s, plus que le délai d'un joueur à 600 ms de ping. */
    private static final int CHEMIN_TICKS = 20;
    /** Ticks ajoutés au délai : envoi des positions un tick sur deux et gigue du réseau. */
    private static final int GIGUE_TICKS = 2;
    /** Au-delà (blocs en un tick), c'est une téléportation : le chemin repart de zéro. */
    private static final double TELEPORTATION = 8.0;

    /** Dernières positions d'un joueur, en rond. */
    private static final class Chemin {
        final double[] x = new double[CHEMIN_TICKS];
        final double[] z = new double[CHEMIN_TICKS];
        int suivant;
        int taille;
    }

    private final Map<UUID, Chemin> chemins = new ConcurrentHashMap<>();

    public ReachCheck() {
        super("Reach");
    }

    @Override
    public void tick(ServerPlayer p) {
        Chemin c = chemins.computeIfAbsent(p.getUUID(), k -> new Chemin());
        double x = p.getX();
        double z = p.getZ();
        if (c.taille > 0) {
            int dernier = Math.floorMod(c.suivant - 1, CHEMIN_TICKS);
            if (Math.abs(x - c.x[dernier]) > TELEPORTATION || Math.abs(z - c.z[dernier]) > TELEPORTATION) {
                c.taille = 0;
            }
        }
        c.x[c.suivant] = x;
        c.z[c.suivant] = z;
        c.suivant = (c.suivant + 1) % CHEMIN_TICKS;
        if (c.taille < CHEMIN_TICKS) {
            c.taille++;
        }
    }

    /** Plus grand écart (blocs) entre la place actuelle de ce joueur et celles qu'il a eues pendant ce délai (secondes). */
    private double parcouru(Entity joueur, double delai) {
        Chemin c = chemins.get(joueur.getUUID());
        if (c == null) {
            return 0;
        }
        int n = Math.min(c.taille, (int) Math.ceil(delai * 20.0) + GIGUE_TICKS);
        double max = 0;
        for (int i = 1; i <= n; i++) {
            int k = Math.floorMod(c.suivant - i, CHEMIN_TICKS);
            max = Math.max(max, Math.hypot(joueur.getX() - c.x[k], joueur.getZ() - c.z[k]));
        }
        return max;
    }

    @Override
    public void clear(UUID uuid) {
        chemins.remove(uuid);
    }

    @Override
    public boolean runsOnSecondaryTargets() {
        return true; // la portée a un sens pour chaque cible
    }

    @Override
    public void onAttack(ServerPlayer p, Entity target) {
        if (!SpartanConfig.CHECK_REACH.get() || p.isCreative() || p.isSpectator()) {
            return;
        }
        Vec3 eye = p.getEyePosition();
        AABB box = target.getBoundingBox();
        Vec3 closest = new Vec3(
                Mth.clamp(eye.x, box.minX, box.maxX),
                Mth.clamp(eye.y, box.minY, box.maxY),
                Mth.clamp(eye.z, box.minZ, box.maxZ));
        double dist = eye.distanceTo(closest);

        // Portée réelle du joueur (attribut Forge) : les armes longues de mods
        // (lances, hallebardes…) l'augmentent légitimement. La config donne la
        // portée de référence vanilla + marge ; on garde la même marge au-dessus
        // de la portée réelle.
        double margin = SpartanConfig.REACH_DISTANCE.get() - VANILLA_REACH;
        // Le client voit la cible avec du retard : ping + interpolation (~0,15 s).
        // Pendant ce temps la cible a pu bouger à SA vitesse réelle (monture comprise).
        Entity root = target.getRootVehicle();
        double targetSpeed = Math.hypot(root.getX() - root.xo, root.getZ() - root.zo) * 20.0; // blocs/s
        double delay = p.latency / 1000.0 + CLIENT_INTERPOLATION_S;
        double moved = delay * targetSpeed;
        if (root instanceof ServerPlayer) {
            moved = Math.max(moved, parcouru(root, delay));
        }
        double lagBonus = Math.min(MAX_LAG_BONUS, 0.3 + moved);
        double limit = Math.max(p.getEntityReach(), VANILLA_REACH) + margin + lagBonus;

        if (dist > limit) {
            flag(p, String.format("frappe à %.2f blocs (limite %.2f, ping %d ms, cible %s)",
                    dist, limit, p.latency, target.getType().getDescriptionId()));
        }
    }
}
