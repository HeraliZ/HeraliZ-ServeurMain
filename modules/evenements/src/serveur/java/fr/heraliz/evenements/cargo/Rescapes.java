package fr.heraliz.evenements.cargo;

import fr.heraliz.corps.entite.CorpsEntity;
import fr.heraliz.evenements.HeralizEvenements;
import fr.heraliz.evenements.serveur.Outils;
import fr.heraliz.noyau.api.ATerre;
import fr.heraliz.noyau.api.Notifs;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.vehicle.Boat;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.Vec3;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.EntityJoinLevelEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;

import javax.annotation.Nullable;
import java.util.ArrayList;
import java.util.List;

/**
 * Personne ne disparaît avec le cargo. À son départ : les joueurs encore à bord sont débarqués à l'eau, du côté de la côte, vivants ; un joueur à terre, les corps des morts et les objets
 * tombés sur le pont sont déposés sur la plage la plus proche (le propriétaire du corps est prévenu). Un joueur déconnecté à bord et revenu après son départ réapparaît sur cette plage, et un
 * corps relu du disque là où le navire n'est plus y est déposé (arrêt brutal du serveur pendant l'escale).
 */
public final class Rescapes {
    private final EtapesCargo etapes;

    public Rescapes(EtapesCargo etapes) {
        this.etapes = etapes;
    }

    private static Vec3 plage(ReglagesCargo.Mouillage m, int n) {
        Vec3 p = m.plage().get(Math.floorMod(n, m.plage().size()));
        return p.add((n / m.plage().size() % 3 - 1) * .8, 0, (n / m.plage().size() / 3 % 3 - 1) * .8);
    }

    /** Débarque tout le monde. -> joueurs débarqués. */
    static int debarquer(ServerLevel l, CargoAncre a, @Nullable ReglagesCargo.Mouillage m) {
        if (m == null) return 0;
        // bord de la côte : celui dont la plage est la plus proche
        Vec3 p0 = m.plage().get(0);
        double cote = a.versNavire(p0.x, p0.y, p0.z).z >= 0 ? 1 : -1;
        int n = 0, plage = 0;
        for (ServerPlayer p : new ArrayList<>(l.players())) {
            if (p.isSpectator() || !a.aBord(p.getX(), p.getY(), p.getZ())) continue;
            p.stopRiding();
            p.closeContainer();
            p.resetFallDistance();
            if (ATerre.aTerre(p)) {
                Vec3 q = plage(m, plage++);
                p.connection.teleport(q.x, q.y, q.z, p.getYRot(), p.getXRot());
                Notifs.envoyer(p, Outils.t("heraliz_evenements.cargo.plage", "Le cargo est parti"), Outils.t("heraliz_evenements.cargo.plage.texte", "On t'a déposé sur la plage"), Notifs.INFO);
            } else {
                Vec3 ici = a.versNavire(p.getX(), p.getY(), p.getZ());
                Vec3 q = a.versMonde(Math.max(-46, Math.min(44, ici.x + (n % 3 - 1) * 1.2)), -.9, cote * (12.5 + n % 4 * 1.3));
                p.connection.teleport(q.x, q.y, q.z, p.getYRot(), p.getXRot());
                Notifs.envoyer(p, Outils.t("heraliz_evenements.cargo.eau", "Débarqué à l'eau"), Outils.t("heraliz_evenements.cargo.eau.texte", "Le cargo est parti sans toi : la côte est juste là"),
                        Notifs.INFO);
            }
            p.setDeltaMovement(Vec3.ZERO);
            p.resetFallDistance();
            n++;
        }
        for (Entity e : l.getEntities((Entity) null, a.boite(1), e -> e instanceof CorpsEntity || e instanceof ItemEntity || e instanceof Boat)) {
            if (!a.aBord(e.getX(), e.getY() + .2, e.getZ())) continue;
            if (e instanceof CorpsEntity c) deposer(l, c, m, plage++);
            else if (e instanceof ItemEntity) {
                Vec3 q = plage(m, plage++ / 6);
                e.setDeltaMovement(Vec3.ZERO);
                e.teleportTo(q.x, q.y + .2, q.z);
            } else e.discard();                                       // barque hissée à bord
        }
        return n;
    }

    /** Dépose un corps sur la plage et prévient son propriétaire. */
    private static void deposer(ServerLevel l, CorpsEntity c, ReglagesCargo.Mouillage m, int n) {
        Vec3 q = plage(m, n);
        c.teleportTo(q.x, q.y, q.z);
        String s = Outils.secteur(l, q.x, q.z);
        ServerPlayer p = c.proprietaire() == null ? null : l.getServer().getPlayerList().getPlayer(c.proprietaire());
        if (p != null) {
            Notifs.envoyer(p, Outils.t("heraliz_evenements.cargo.corps", "Ton corps est sur la plage"), Outils.t("heraliz_evenements.cargo.corps.texte",
                    "Le cargo est parti : il a été déposé sur la côte, secteur %s (X %s, Z %s)", s, String.valueOf(Math.round(q.x)), String.valueOf(Math.round(q.z))), Notifs.INFO, 12);
        }
        Outils.journal("cargo : corps de " + c.nom() + " depose sur la plage en " + Math.round(q.x) + " " + Math.round(q.y) + " " + Math.round(q.z));
    }

    @SubscribeEvent
    public void tick(TickEvent.ServerTickEvent e) {
        if (e.phase == TickEvent.Phase.END) etapes.tick();
    }

    // ------------------------------------------------------------------ retours
    @SubscribeEvent(priority = EventPriority.LOW)
    public void connexion(PlayerEvent.PlayerLoggedInEvent e) {
        if (!(e.getEntity() instanceof ServerPlayer p)) return;
        etapes.envoyer(p);
        if (p.level().dimension() != Level.OVERWORLD || p.isSpectator()) return;
        ReglagesCargo.Mouillage m = etapes.a(p.getX(), p.getY(), p.getZ());
        if (m == null || etapes.solide(p.getBlockX(), p.getBlockZ())) return;
        Vec3 q = plage(m, p.getId());
        p.stopRiding();
        p.resetFallDistance();
        p.connection.teleport(q.x, q.y, q.z, p.getYRot(), 0);
        Notifs.envoyer(p, Outils.t("heraliz_evenements.cargo.plage", "Le cargo est parti"), Outils.t("heraliz_evenements.cargo.plage.texte", "On t'a déposé sur la plage"), Notifs.INFO, 8);
        Outils.journal("cargo : " + p.getGameProfile().getName() + " revient apres le depart, pose sur la plage de " + m.nom());
    }

    /** Corps relus du disque au milieu d'un mouillage vide : déplacés au tick suivant (jamais pendant la lecture du tronçon). */
    private final List<CorpsEntity> perdus = new ArrayList<>();

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public void arrivee(EntityJoinLevelEvent e) {
        if (e.getLevel().isClientSide() || !e.loadedFromDisk() || !(e.getEntity() instanceof CorpsEntity c) || !(e.getLevel() instanceof ServerLevel l) || l.dimension() != Level.OVERWORLD) return;
        if (etapes.a(c.getX(), c.getY() + .2, c.getZ()) == null || etapes.solide(c.getBlockX(), c.getBlockZ())) return;
        if (perdus.isEmpty()) l.getServer().tell(new net.minecraft.server.TickTask(l.getServer().getTickCount() + 1, () -> ramener(l)));
        perdus.add(c);
    }

    private void ramener(ServerLevel l) {
        List<CorpsEntity> liste = new ArrayList<>(perdus);
        perdus.clear();
        int n = 0;
        for (CorpsEntity c : liste) {
            ReglagesCargo.Mouillage m = c.isRemoved() ? null : etapes.a(c.getX(), c.getY() + .2, c.getZ());
            if (m == null) continue;
            deposer(l, c, m, n++);
        }
        if (n > 0) HeralizEvenements.LOG.info("[cargo] {} corps d'une escale interrompue deposes sur la plage", n);
    }
}
