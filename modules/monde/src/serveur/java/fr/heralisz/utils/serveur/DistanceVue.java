package fr.heralisz.utils.serveur;

import fr.heralisz.utils.HeraliszUtils;
import net.minecraft.network.protocol.game.ClientboundSetChunkCacheRadiusPacket;
import net.minecraft.resources.ResourceKey;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.server.players.PlayerList;
import net.minecraft.world.level.Level;
import net.minecraftforge.common.ForgeConfigSpec;
import net.minecraftforge.common.MinecraftForge;
import net.minecraftforge.event.entity.EntityTravelToDimensionEvent;
import net.minecraftforge.event.level.LevelEvent;
import net.minecraftforge.event.server.ServerStartedEvent;
import net.minecraftforge.eventbus.api.EventPriority;
import net.minecraftforge.fml.ModLoadingContext;
import net.minecraftforge.fml.config.ModConfig;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Distance de vue du serveur imposée par HeraliZ (heraliz_distances-server.toml, 24/10, pour 50 joueurs) : le
 * server.properties du Ptero n'est jamais mis à jour par la mise en ligne, ce réglage l'est (defaultconfigs). Moins de
 * tronçons gardés et envoyés par joueur (15 : 961 tronçons, 12 : 625) : moins de mémoire, de réseau et de travail pour
 * le serveur, et plus d'images par seconde chez les joueurs (leur jeu ne dessine pas plus loin que le serveur). 0 = celle
 * du server.properties, comme avant. Appliquée au démarrage du serveur.
 * <p>01/11 (choix du propriétaire) : une vue plus courte pour certains mondes seulement ({@code vues_par_monde}, par défaut
 * le tutoriel des bases, {@code crac:tuto=4}) : chaque joueur y est seul sur sa parcelle, mais Minecraft chargeait autour
 * de lui autant de terrain qu'ailleurs (banc du 01/11 : 4 ms par tick et ~11 700 tronçons pour 15 joueurs). Posée après la
 * vue générale, et à l'arrivée d'un monde chargé plus tard. La carte, le spawn et les bases gardent la vue générale.
 * <p>24/12 : {@code vue_joueurs}, la vue ANNONCÉE au jeu de chaque joueur. Mohist envoie les tronçons selon la vue ci-dessus (8), mais annonce au
 * joueur le {@code view-distance} du server.properties (6) à la connexion et à la réapparition (PlayerList, {@code spigotConfig.viewDistance}) : son jeu
 * ferme la brume à 96 blocs et jette les tronçons plus lointains, envoyés pour rien. Et il n'annonce rien quand un mod téléporte vers un autre monde
 * ({@link #voyage}) : le jeu garderait la vue du monde quitté.
 */
final class DistanceVue {
    private DistanceVue() {
    }

    static final ForgeConfigSpec SPEC;
    static final ForgeConfigSpec.IntValue VUE, SIMULATION, VUE_JOUEURS;
    static final ForgeConfigSpec.ConfigValue<List<? extends String>> VUES_PAR_MONDE;

    static {
        ForgeConfigSpec.Builder b = new ForgeConfigSpec.Builder();
        b.push("distances");
        VUE = b.comment("Distance de vue du serveur, en tronçons (16 blocs). 0 : celle du server.properties.")
                .defineInRange("vue", 8, 0, 32);
        SIMULATION = b.comment("Distance de simulation (créatures, blocs qui vivent), en tronçons. 0 : celle du server.properties.")
                .defineInRange("simulation", 0, 0, 32);
        VUE_JOUEURS = b.comment("Vue annoncée au jeu de chaque joueur (connexion, changement de monde, réapparition), en tronçons, jamais plus que",
                        "celle du monde. 0 : celle du server.properties, comme l'annonce Mohist.")
                .defineInRange("vue_joueurs", 0, 0, 32);
        VUES_PAR_MONDE = b.comment("Vue plus courte pour certains mondes seulement, « monde=tronçons » (2 à 32). Liste vide : la vue",
                        "générale partout.")
                .defineListAllowEmpty(List.of("vues_par_monde"), () -> List.of("crac:tuto=4"), o -> o instanceof String t && t.contains("="));
        b.pop();
        SPEC = b.build();
    }

    static void init() {
        ModLoadingContext.get().registerConfig(ModConfig.Type.SERVER, SPEC, "heraliz_distances-server.toml");
        MinecraftForge.EVENT_BUS.addListener(DistanceVue::demarre);
        MinecraftForge.EVENT_BUS.addListener(DistanceVue::mondeCharge);
        MinecraftForge.EVENT_BUS.addListener(EventPriority.LOWEST, DistanceVue::voyage);
    }

    private static boolean pret;
    /** Vue annoncée aux joueurs de chaque monde (vide : celle de Mohist). */
    private static final Map<ResourceKey<Level>, Integer> ANNONCEES = new HashMap<>();

    private static void demarre(ServerStartedEvent e) {
        MinecraftServer s = e.getServer();
        PlayerList l = s.getPlayerList();
        ANNONCEES.clear();
        try {
            int vue = VUE.get(), sim = SIMULATION.get();
            if (vue > 0 && vue != l.getViewDistance()) {
                HeraliszUtils.LOG.info("[utils] distance de vue du serveur : {} -> {} tronçons", l.getViewDistance(), vue);
                l.setViewDistance(vue);
            }
            if (sim > 0 && sim != l.getSimulationDistance()) {
                HeraliszUtils.LOG.info("[utils] distance de simulation du serveur : {} -> {} tronçons", l.getSimulationDistance(), sim);
                l.setSimulationDistance(sim);
            }
            for (ServerLevel lv : s.getAllLevels()) {
                annoncer(lv, parMonde(lv));
            }
            pret = true;
        } catch (RuntimeException ex) {
            HeraliszUtils.LOG.warn("[utils] distances du serveur non appliquées : {}", ex.toString());
        }
    }

    /** Monde chargé après le démarrage : sa vue propre, s'il en a une (avant, la fin du démarrage s'en charge). */
    private static void mondeCharge(LevelEvent.Load e) {
        if (pret && e.getLevel() instanceof ServerLevel lv) {
            try {
                annoncer(lv, parMonde(lv));
            } catch (RuntimeException ex) {
                HeraliszUtils.LOG.warn("[utils] distance de vue de {} non appliquée : {}", lv.dimension().location(), ex.toString());
            }
        }
    }

    /**
     * Changement de monde par téléportation (spawn, carte, arènes) : la vue du monde d'arrivée part juste avant lui, donc avant ses tronçons. Dernier
     * écouteur : personne ne peut plus refuser le voyage.
     */
    private static void voyage(EntityTravelToDimensionEvent e) {
        Integer vue = ANNONCEES.get(e.getDimension());
        if (vue != null && e.getEntity() instanceof ServerPlayer p && p.connection != null) {
            p.connection.send(new ClientboundSetChunkCacheRadiusPacket(vue));
        }
    }

    /**
     * Vue annoncée aux joueurs de ce monde ({@code vue_joueurs}), {@code vue} tronçons au plus : écrite là où Mohist la lit pour ses paquets de connexion et de
     * réapparition. Le jeu la reçoit donc avant ses tronçons : aucun n'est jeté.
     */
    private static void annoncer(ServerLevel lv, int vue) {
        int voulue = VUE_JOUEURS.get();
        if (voulue <= 0) return;
        voulue = Math.max(2, Math.min(voulue, vue));
        ResourceLocation id = lv.dimension().location();
        try {
            // champ ajouté à Level par CraftBukkit, inconnu à la compilation ; sans lui (jeu solo), Minecraft annonce déjà la vraie vue
            Object spigot = Level.class.getField("spigotConfig").get(lv);
            spigot.getClass().getField("viewDistance").setInt(spigot, voulue);
            ANNONCEES.put(lv.dimension(), voulue);
            HeraliszUtils.LOG.info("[utils] vue annoncée aux joueurs de {} : {} tronçons", id, voulue);
        } catch (NoSuchFieldException ex) {
            HeraliszUtils.LOG.debug("[utils] pas de réglage Spigot : vue_joueurs sans effet");
        } catch (IllegalAccessException ex) {
            HeraliszUtils.LOG.warn("[utils] vue annoncée aux joueurs de {} non changée : {}", id, ex.toString());
        }
    }

    /** Vue de ce monde : la sienne ({@code vues_par_monde}), posée ici, sinon celle du serveur. */
    private static int parMonde(ServerLevel lv) {
        int generale = lv.getServer().getPlayerList().getViewDistance();
        ResourceLocation id = lv.dimension().location();
        for (String ligne : VUES_PAR_MONDE.get()) {
            int i = ligne.lastIndexOf('=');
            if (i <= 0 || !id.toString().equals(ligne.substring(0, i).trim())) continue;
            int vue;
            try {
                vue = Math.max(2, Math.min(32, Integer.parseInt(ligne.substring(i + 1).trim())));
            } catch (NumberFormatException ex) {
                HeraliszUtils.LOG.warn("[utils] vues_par_monde : « {} » illisible", ligne);
                return generale;
            }
            lv.getChunkSource().setViewDistance(vue);
            HeraliszUtils.LOG.info("[utils] distance de vue de {} : {} tronçons", id, vue);
            return vue;
        }
        return generale;
    }
}
