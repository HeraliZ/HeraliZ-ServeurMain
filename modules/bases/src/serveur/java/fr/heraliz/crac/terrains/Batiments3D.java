package fr.heraliz.crac.terrains;

import fr.heraliz.crac.network.NetworkHandler;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraftforge.event.entity.player.PlayerEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod.EventBusSubscriber;
import net.minecraftforge.network.PacketDistributor;

/**
 * Dit aux joueurs quels bâtiments en modèle 3D dessiner ({@link S2CBatiments}) : tous en arrivant (quelques kilo-octets), puis
 * un terrain à la fois, et seulement si ses bâtiments ont changé. Ni tick, ni envoi quand on ouvre une porte ou une fenêtre
 * (leur bloc le dit).
 */
@EventBusSubscriber(modid = "crac")
public final class Batiments3D {
    /** Terrain -> ses bâtiments ; rien pour un terrain qui n'en a aucun en modèle 3D. */
    private static final Map<String, S2CBatiments.Lot> LOTS = new HashMap<>();

    private Batiments3D() {
    }

    /** Serveur démarré, ou dessins relus : tout est recalculé, et redit aux joueurs présents. */
    static void demarrer(MinecraftServer server) {
        LOTS.clear();
        for (String id : TerrainsDonnees.get(server).prises().keySet()) {
            Terrain t = ListeTerrains.get().terrain(id);
            List<S2CBatiments.Pose> l = t == null ? List.of() : poses(server, t);
            if (!l.isEmpty()) {
                LOTS.put(id, new S2CBatiments.Lot(t.centre(), l));
            }
        }
        if (!server.getPlayerList().getPlayers().isEmpty()) {
            NetworkHandler.CHANNEL.send(PacketDistributor.ALL.noArg(), tout());
        }
    }

    static void oublier() {
        LOTS.clear();
    }

    private static S2CBatiments tout() {
        return new S2CBatiments(true, List.copyOf(LOTS.values()));
    }

    private static List<S2CBatiments.Pose> poses(MinecraftServer server, Terrain t) {
        PlanTerrain plan = PlanTerrain.get(server, TerrainsDonnees.get(server).clan(t.id()));
        List<S2CBatiments.Pose> l = new ArrayList<>();
        if (plan != null) {
            for (PlanTerrain.Pose p : plan.poses) {
                l.add(new S2CBatiments.Pose(p.nom(), t.monde(p.origine()), p.tour().getRotated(t.rotation()).ordinal()));
            }
        }
        return l;
    }

    /** Ce terrain vient de changer (bâtiment, clan) : dit à tous, si cela change un dessin. */
    static void change(MinecraftServer server, Terrain t) {
        List<S2CBatiments.Pose> l = poses(server, t);
        S2CBatiments.Lot avant = LOTS.get(t.id()), apres = new S2CBatiments.Lot(t.centre(), l);
        if (avant == null ? l.isEmpty() : avant.equals(apres)) {
            return;
        }
        if (l.isEmpty()) {
            LOTS.remove(t.id());
        } else {
            LOTS.put(t.id(), apres);
        }
        NetworkHandler.CHANNEL.send(PacketDistributor.ALL.noArg(), new S2CBatiments(false, List.of(apres)));
    }

    @SubscribeEvent
    public static void connexion(PlayerEvent.PlayerLoggedInEvent e) {
        if (!LOTS.isEmpty() && e.getEntity() instanceof ServerPlayer p) {
            NetworkHandler.CHANNEL.send(PacketDistributor.PLAYER.with(() -> p), tout());
        }
    }
}
