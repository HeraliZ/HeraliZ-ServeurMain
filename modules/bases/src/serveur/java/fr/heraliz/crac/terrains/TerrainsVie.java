package fr.heraliz.crac.terrains;

import fr.heraliz.crac.Crac;
import fr.heraliz.crac.heraliz.RechargementsNoyau;
import java.nio.file.Path;
import java.util.Map;
import net.minecraft.server.MinecraftServer;
import net.minecraftforge.event.server.ServerAboutToStartEvent;
import net.minecraftforge.event.server.ServerStartedEvent;
import net.minecraftforge.event.server.ServerStoppedEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod.EventBusSubscriber;
import net.minecraftforge.fml.loading.FMLPaths;

/** Démarrage, arrêt et rechargement des terrains de clan. Le système « RUST » en place : seuls les fichiers sont lus. */
@EventBusSubscriber(modid = "crac")
public final class TerrainsVie {
    private static Map<String, Terrain> fichier = Map.of();

    private TerrainsVie() {
    }

    static Path dossier() {
        return FMLPaths.CONFIGDIR.get().resolve("crac");
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void demarrage(ServerAboutToStartEvent e) {
        Systeme.lire();
        lireFichiers();
        if (!Terrain.cote(ListeTerrains.coteLue)) {
            Crac.LOGGER.error("[CRac terrains] terrains.json : côté de {} blocs refusé, {} gardé", ListeTerrains.coteLue, Terrain.cote());
        }
        Crac.LOGGER.info("[CRac] système de bases : {}", Systeme.terrains() ? "TERRAINS" : "RUST");
    }

    /** Relit les deux fichiers ; faux si l'un est illisible (ses valeurs d'avant restent). */
    private static boolean lireFichiers() {
        boolean ok = PrixTerrains.charger(dossier().resolve("terrains_prix.json"));
        Map<String, Terrain> lus = ListeTerrains.lire(dossier().resolve("terrains.json"));
        if (lus != null) {
            fichier = lus;
        }
        return ok && lus != null;
    }

    @SubscribeEvent(priority = EventPriority.HIGHEST)
    public static void demarre(ServerStartedEvent e) {
        composer(e.getServer());
        if (Systeme.terrains()) {
            TerrainsService.verifierZones(e.getServer());
            RaidsTerrain.reprendre(e.getServer());
            Travaux.demarrer(TerrainsService.monde(e.getServer()));
            Batiments3D.demarrer(e.getServer());
        }
        RechargementsNoyau.inscrire("terrains", s -> {
            boolean ok = lireFichiers();
            if (ListeTerrains.coteLue != Terrain.cote()) {
                Crac.LOGGER.warn("[CRac terrains] terrains.json : le nouveau côté ({} blocs au lieu de {}) ne sera pris qu'au prochain démarrage", ListeTerrains.coteLue, Terrain.cote());
            }
            composer(s.getServer());
            PlanTerrain.oublier();
            if (Systeme.terrains()) {
                Travaux.demarrer(TerrainsService.monde(s.getServer()));
                Batiments3D.demarrer(s.getServer());
            }
            s.sendSuccess(() -> net.minecraft.network.chat.Component.translatableWithFallback(ok ? "crac.terrain.recharge" : "crac.terrain.recharge_rate",
                ok ? "Terrains de clan relus : %s terrain(s) sur la carte." : "Un fichier des terrains est illisible (voir la console) : ses valeurs d'avant sont gardées (%s terrain(s)).",
                ListeTerrains.get().tous().size()), true);
            return ok ? 1 : 0;
        });
    }

    /** La liste des terrains : ceux du fichier, puis ceux du staff. */
    static void composer(MinecraftServer server) {
        ListeTerrains.composer(fichier, TerrainsDonnees.get(server).essais.values());
    }

    /** Toutes les 5 secondes, avec l'entretien des bases de clans : les loyers, s'il y en a. */
    public static void entretien(MinecraftServer server) {
        if (Systeme.terrains()) {
            TerrainsService.loyers(server, System.currentTimeMillis());
        }
    }

    @SubscribeEvent(priority = EventPriority.LOWEST)
    public static void arret(ServerStoppedEvent e) {
        ListeTerrains.vider();
        Stockages.oublier();
        fichier = Map.of();
        ListeTerrains.coteLue = Terrain.COTE_DEFAUT;
        Terrain.cote(Terrain.COTE_DEFAUT);
        Systeme.fixer(Systeme.RUST);
    }
}
