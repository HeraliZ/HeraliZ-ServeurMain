package com.Spartan.Client;

import com.Spartan.Networks.BuildPacket;
import com.Spartan.Networks.ClientReportPacket;
import com.Spartan.Networks.LaunchTokenPacket;
import com.Spartan.Networks.ModMessages;
import com.Spartan.Networks.ModsPacket;
import com.Spartan.Networks.ResourcePackPacket;
import com.Spartan.Networks.TestPacket;
import com.Spartan.Spartan;
import com.Spartan.Utils.ComponentInfo;
import com.Spartan.Utils.ModUtils;
import com.Spartan.Utils.ResourcePackUtil;
import com.Spartan.integrity.Fingerprint;
import com.Spartan.integrity.ModsHasher;
import java.lang.management.ManagementFactory;
import java.nio.file.Path;
import java.nio.file.Paths;
import net.minecraft.client.Minecraft;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLPaths;

/**
 * Partie client : envoie au serveur les informations de connexion, puis
 * surveille l'intégrité du jeu.
 *
 * Changement par rapport à la 1.0.0 : le scan des threads tournait 20 fois par
 * seconde et fermait le jeu en silence, sans que les admins le sachent.
 * Maintenant il tourne toutes les 5 s et SIGNALE au serveur, qui décide et
 * alerte le staff (avec preuve).
 */
@Mod.EventBusSubscriber(modid = Spartan.MOD_ID, value = Dist.CLIENT)
public class ClientEvents {
    private static final int SCAN_INTERVAL_TICKS = 100; // 5 s

    private static boolean wasConnected = false;
    private static boolean launchSent = false;
    /** Identifiant de la carte mère envoyé pour cette connexion (lu sur un fil à part, voir ComponentInfo). */
    private static boolean uuidEnvoye = false;
    private static boolean threadsReported = false;
    /** Packs de ressources actifs envoyés au serveur (19/11 : renvoyés quand ils changent en cours de partie). */
    private static java.util.List<String> packsEnvoyes = java.util.List.of();
    private static int ticks = 0;

    @SubscribeEvent
    public static void onClientTick(TickEvent.ClientTickEvent event) {
        if (event.phase != TickEvent.Phase.END) {
            return;
        }
        // Empreinte du dossier mods calculée en arrière-plan dès l'écran titre.
        ModsHasher.startIfNeeded(FMLPaths.MODSDIR.get());
        ComponentInfo.demarrer(); // de même pour l'identifiant de la carte mère

        Minecraft minecraft = Minecraft.getInstance();
        if (minecraft.level == null || minecraft.player == null) {
            if (wasConnected) {
                com.Spartan.scan.collect.Veille.arreter();
            }
            wasConnected = false;
            return;
        }

        boolean nouvelleConnexion = !wasConnected;
        if (!wasConnected) {
            wasConnected = true;
            launchSent = false;
            uuidEnvoye = false;
            threadsReported = false;
            ticks = 0;
            ModMessages.sendToServer(new BuildPacket(Fingerprint.buildId()));
            packsEnvoyes = ResourcePackUtil.getActiveResourcePacks();
            ModMessages.sendToServer(new ResourcePackPacket(packsEnvoyes));
            ModMessages.sendToServer(new ModsPacket(ModUtils.getActiveMods()));
            envoyerUuid();
            ModMessages.sendToServer(new TestPacket(ComponentInfo.getHWID()));
            reportJavaAgents();
            // 08/11 : veille légère (fil à part, toutes les 3 s) ; un changement suspect = contrôle complet immédiat
            com.Spartan.scan.collect.Veille.demarrer(quoi -> Minecraft.getInstance().execute(() -> {
                if (Minecraft.getInstance().getConnection() != null) {
                    ModMessages.sendToServer(new ClientReportPacket("veille", quoi));
                }
            }));
            // Accord pour les captures d'écran, donné (ou non) dans le launcher.
            ModMessages.sendToServer(new ClientReportPacket("capture", CaptureEcran.autorisee() ? "oui" : "non"));
            String shader = ShaderProbe.activeShaderpack();
            if (shader != null) {
                ModMessages.sendToServer(new ClientReportPacket("shader", shader));
            }
            String jvm = JvmProbe.missingHardening();
            if (jvm != null) {
                ModMessages.sendToServer(new ClientReportPacket("jvm", jvm));
            }
        }

        envoyerUuid(); // pas encore lu à la connexion (Windows lent) : envoyé dès qu'il est prêt

        // Jeton du launcher + empreinte réelle des mods, dès que l'empreinte est prête.
        if (!launchSent) {
            String modsHash = ModsHasher.getIfReady();
            if (modsHash != null) {
                launchSent = true;
                ModMessages.sendToServer(new LaunchTokenPacket(launchToken(), modsHash, Gardien.CLE));
            }
        }

        // Rapports du Gardien du launcher (programmes de triche, jars changés pendant la partie).
        Gardien.tick(nouvelleConnexion);

        if (++ticks % SCAN_INTERVAL_TICKS == 0) {
            scanThreads();
            // 19/11 : packs de ressources changés en cours de partie (un pack activé après la connexion) : liste renvoyée,
            // le serveur la juge comme celle de la connexion
            java.util.List<String> packs = ResourcePackUtil.getActiveResourcePacks();
            if (!packs.equals(packsEnvoyes)) {
                packsEnvoyes = packs;
                ModMessages.sendToServer(new ResourcePackPacket(packs));
            }
        }
    }

    /** Identifiant de la carte mère : envoyé une fois par connexion, dès qu'il est lu. */
    private static void envoyerUuid() {
        if (uuidEnvoye) {
            return;
        }
        String uuid = ComponentInfo.uuidSiPret();
        if (uuid != null) {
            uuidEnvoye = true;
            ModMessages.sendToServer(new TestPacket(uuid));
        }
    }

    /**
     * Jeton passé par le launcher HeraliZ, par la variable d'environnement SPARTAN_LAUNCH_TOKEN seulement (02/11 :
     * l'ancienne option Java -Dspartan.launchToken, visible de tous les programmes et que le launcher retire, n'est plus lue).
     */
    private static String launchToken() {
        String t = System.getenv("SPARTAN_LAUNCH_TOKEN");
        return t == null ? "" : t.trim();
    }

    /** Signale les agents Java chargés au lancement (nom de fichier uniquement). */
    private static void reportJavaAgents() {
        for (String arg : ManagementFactory.getRuntimeMXBean().getInputArguments()) {
            if (!arg.startsWith("-javaagent:")) {
                continue;
            }
            String spec = arg.substring("-javaagent:".length());
            int eq = spec.indexOf('=');
            String jar = eq >= 0 ? spec.substring(0, eq) : spec;
            String name;
            try {
                Path file = Paths.get(jar).getFileName();
                name = file != null ? file.toString() : jar;
            } catch (Exception e) {
                name = jar;
            }
            ModMessages.sendToServer(new ClientReportPacket("agent", name));
        }
    }

    /** Compte les threads sans nom (énumération légère, sans capture des piles). */
    private static void scanThreads() {
        if (threadsReported) {
            return;
        }
        ThreadGroup root = Thread.currentThread().getThreadGroup();
        while (root.getParent() != null) {
            root = root.getParent();
        }
        Thread[] threads = new Thread[root.activeCount() * 2 + 16];
        int n = root.enumerate(threads, true);
        int anonymous = 0;
        for (int i = 0; i < n; i++) {
            String name = threads[i].getName();
            if (name == null || name.isBlank()) {
                anonymous++;
            }
        }
        if (anonymous > 0) {
            threadsReported = true;
            ModMessages.sendToServer(new ClientReportPacket("thread", anonymous + " thread(s)"));
        }
    }
}
