package fr.heraliz.crac.terrains;

import fr.heraliz.crac.network.NetworkHandler;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.TickTask;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.event.entity.EntityEvent;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod.EventBusSubscriber;
import net.minecraftforge.network.PacketDistributor;

/**
 * Les places vides montrées (contour et « + ») à qui est dans la base de son clan. Calculées seulement quand un joueur change de
 * tronçon, et quand la base change : aucun tick, aucun parcours des joueurs du serveur.
 */
@EventBusSubscriber(modid = "crac")
public final class PlacesLibres {
    /** Joueur -> terrain dont il a reçu les places. */
    private static final Map<UUID, String> MONTREES = new HashMap<>();

    private PlacesLibres() {
    }

    @SubscribeEvent
    public static void bouge(EntityEvent.EnteringSection e) {
        if (e.didChunkChange() && e.getEntity() instanceof ServerPlayer p && Systeme.terrains()) {
            maj(p, false);
        }
    }

    @SubscribeEvent
    public static void connexion(PlayerEvent.PlayerLoggedInEvent e) {
        plusTard(e.getEntity());
    }

    @SubscribeEvent
    public static void monde(PlayerEvent.PlayerChangedDimensionEvent e) {
        plusTard(e.getEntity());
    }

    @SubscribeEvent
    public static void deconnexion(PlayerEvent.PlayerLoggedOutEvent e) {
        MONTREES.remove(e.getEntity().getUUID());
    }

    /** Le joueur a changé de monde de jeu : il a tout oublié. */
    private static void plusTard(net.minecraft.world.entity.player.Player joueur) {
        if (Systeme.terrains() && joueur instanceof ServerPlayer p) {
            p.server.tell(new TickTask(p.server.getTickCount() + 1, () -> {
                if (!p.hasDisconnected()) {
                    maj(p, true);
                }
            }));
        }
    }

    private static void maj(ServerPlayer p, boolean force) {
        Terrain t = TerrainsAcces.terrain(p.level(), p.blockPosition());
        if (t != null && !TerrainsAcces.membre(p, TerrainsAcces.clan(p.serverLevel(), t))) {
            t = null;
        }
        String la = MONTREES.get(p.getUUID()), id = t == null ? null : t.id();
        if (force || !java.util.Objects.equals(la, id)) {
            envoyer(p, t);
        }
    }

    /** La base de ce terrain a changé (meuble, bâtiment, terrain pris ou rendu) : ceux qui y sont la revoient. */
    static void change(MinecraftServer server, Terrain t) {
        for (UUID j : List.copyOf(MONTREES.keySet())) {
            ServerPlayer p = t.id().equals(MONTREES.get(j)) ? server.getPlayerList().getPlayer(j) : null;
            if (p != null) {
                maj(p, true);
            }
        }
        UUID clan = TerrainsDonnees.get(server).clan(t.id());
        if (clan != null) {   // qui vient de prendre le terrain est déjà dessus
            for (ServerPlayer p : TerrainsService.monde(server).getPlayers(x -> t.contient(x.blockPosition()))) {
                maj(p, false);
            }
        }
    }

    private static void envoyer(ServerPlayer p, @org.jetbrains.annotations.Nullable Terrain t) {
        List<S2CPlaces.Libre> l = t == null ? List.of() : libres(p.server, t);
        if (t == null) {
            MONTREES.remove(p.getUUID());
        } else {
            MONTREES.put(p.getUUID(), t.id());
        }
        NetworkHandler.CHANNEL.send(PacketDistributor.PLAYER.with(() -> p), new S2CPlaces(t == null ? "" : t.id(), l));
    }

    /** Les places vides où un meuble en vente peut aller. */
    static List<S2CPlaces.Libre> libres(MinecraftServer server, Terrain t) {
        UUID clan = TerrainsDonnees.get(server).clan(t.id());
        BaseClan b = clan == null ? null : BaseClan.get(server, clan);
        PlanTerrain plan = b == null ? null : PlanTerrain.get(server, b);
        List<S2CPlaces.Libre> l = new ArrayList<>();
        if (plan != null) {
            for (PlanTerrain.Place x : plan.places.values()) {
                if (x.type().meublable() && !b.meubles.containsKey(x.cle())) {
                    l.add(new S2CPlaces.Libre(x.cle(), x.type(), t.monde(x.pos()), t.monde(x.face()), x.largeur(), x.profondeur()));
                }
            }
        }
        return l;
    }
}
