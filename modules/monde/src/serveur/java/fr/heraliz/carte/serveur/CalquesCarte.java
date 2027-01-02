package fr.heraliz.carte.serveur;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import com.heraliz.extraction.serveur.ExtractionZones;
import fr.heralisz.utils.BonusLootConfig;
import fr.heraliz.carte.CarteNet;
import fr.heraliz.carte.HeralizCarte;
import net.minecraft.Util;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.level.Level;
import net.minecraftforge.fml.loading.FMLPaths;

import javax.annotation.Nullable;
import javax.imageio.ImageIO;
import java.awt.image.BufferedImage;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.atomic.AtomicBoolean;

/**
 * Ce que la carte du monde montre en plus des lieux (24/12, demande du propriétaire) : où l'on ne construit pas, et toutes les zones d'extraction possibles.
 * <ul>
 *   <li>Construction : l'image de la carte écrite avec le masque du serveur par {@code outils/zones_construction.py} ({@code config/crac/}), donc exactement
 *   ce que {@code ZonesConstruction} refuse, sauf autour des deux bunkers : la carte ne les nomme pas, leur cercle les trahirait. Ces cases ne quittent
 *   jamais le serveur ; {@code montrer_bunkers} de heralisz_utils-server.toml les envoie, avec leur nom.</li>
 *   <li>Demandé par le joueur à l'ouverture de la carte, avec la version qu'il a déjà : rien n'est renvoyé tant que rien n'a changé.</li>
 *   <li>Fichiers lus et compressés sur un fil à part, au démarrage puis au plus toutes les {@value #RELECTURE_MS} ms, quand un joueur ouvre sa carte.</li>
 * </ul>
 */
final class CalquesCarte {
    private static final Path DOSSIER = FMLPaths.CONFIGDIR.get().resolve("crac"), JSON = DOSSIER.resolve("zones_construction.json");
    private static final long RELECTURE_MS = 30_000;
    /** Points de l'image de la carte (outils/zones_construction.py) : LIBRE 0, FIN 85, GRAND 170, SECRET 255. */
    private static final int PAS_NIVEAU = 85;
    private static final byte LIBRE = 0, GRAND = 2, SECRET = 3;

    /** Masque prêt à partir : compressé sans les lieux secrets, et avec. */
    private record Masque(String date, int x0, int z0, int pas, int largeur, int hauteur, byte[] cache, byte[] montre, List<CarteNet.Point> secrets) {
    }

    @Nullable
    private static volatile Masque masque;
    private static volatile long relu;
    private static final AtomicBoolean EN_COURS = new AtomicBoolean();
    /** Dernière demande de chaque joueur (tick du serveur). */
    private static final Map<UUID, Integer> DERNIERE = new HashMap<>();

    private CalquesCarte() {
    }

    /** Au démarrage du serveur, puis à une demande si la dernière lecture est vieille. */
    static void relire() {
        if (!EN_COURS.compareAndSet(false, true)) return;
        relu = Util.getMillis();
        CompletableFuture.runAsync(CalquesCarte::lire, Util.ioPool()).whenComplete((r, e) -> EN_COURS.set(false));
    }

    private static void lire() {
        try {
            if (!Files.exists(JSON)) {
                masque = null;
                return;
            }
            JsonObject o;
            try (Reader r = Files.newBufferedReader(JSON, StandardCharsets.UTF_8)) {
                o = JsonParser.parseReader(r).getAsJsonObject();
            }
            if (!o.has("carte")) {
                masque = null;
                HeralizCarte.LOG.warn("[carte] {} sans image de la carte : zones de construction non montrées", JSON);
                return;
            }
            Path image = DOSSIER.resolve(o.get("carte").getAsString());
            String date = Files.getLastModifiedTime(JSON) + " " + Files.getLastModifiedTime(image);
            Masque avant = masque;
            if (avant != null && avant.date().equals(date)) return;
            BufferedImage img = ImageIO.read(image.toFile());
            int l = img.getWidth(), h = img.getHeight();
            byte[] cache = new byte[l * h], montre = new byte[l * h];
            var points = img.getRaster();
            for (int j = 0; j < h; j++) {
                for (int i = 0; i < l; i++) {
                    byte n = (byte) ((points.getSample(i, j, 0) + PAS_NIVEAU / 2) / PAS_NIVEAU);
                    cache[j * l + i] = n == SECRET ? LIBRE : n;
                    montre[j * l + i] = n == SECRET ? GRAND : n;
                }
            }
            List<CarteNet.Point> secrets = new ArrayList<>();
            if (o.has("secrets")) {
                for (JsonElement e : o.getAsJsonArray("secrets")) {
                    JsonObject s = e.getAsJsonObject();
                    secrets.add(new CarteNet.Point(s.get("nom").getAsString(), s.get("x").getAsInt(), s.get("z").getAsInt()));
                }
            }
            masque = new Masque(date, o.get("x0").getAsInt(), o.get("z0").getAsInt(), Math.max(1, o.get("pas").getAsInt()), l, h,
                    CarteNet.CalquesS2C.compresser(cache), CarteNet.CalquesS2C.compresser(montre), List.copyOf(secrets));
        } catch (Exception e) {
            masque = null;
            HeralizCarte.LOG.error("[carte] zones de construction illisibles pour la carte ({}) : non montrées", JSON, e);
        }
    }

    /** Le joueur ouvre sa carte ; {@code version} : ce qu'il a déjà (0 : rien). Au plus une réponse par seconde et par joueur. */
    static void demande(ServerPlayer p, long version) {
        int t = p.server.getTickCount();
        Integer d = DERNIERE.get(p.getUUID());
        if (d != null && t >= d && t - d < 20) return;
        DERNIERE.put(p.getUUID(), t);
        if (Util.getMillis() - relu > RELECTURE_MS) relire();
        ExtractionZones zones = ExtractionZones.get(p.server);
        List<CarteNet.Point> extractions = new ArrayList<>();
        for (ExtractionZones.Zone z : zones.all()) {
            if (!z.dimension().equals(Level.OVERWORLD.location())) continue;
            extractions.add(new CarteNet.Point(String.valueOf(zones.numero(z)), (int) Math.floor(z.pos().x), (int) Math.floor(z.pos().z)));
        }
        if (fr.heraliz.noyau.api.SystemeBases.terrains()) {
            // 02/01 : terrains de clan : plus de zone de construction, les terrains à la place (libre, au clan du joueur, pris)
            CarteNet.CalquesS2C c = CarteNet.CalquesS2C.de(0, 0, 1, 0, 0, new byte[0], List.of(), extractions, fr.heralisz.utils.inspecter.BaseCrac.terrains(p.server, p.getUUID()));
            if (c.version() != version) CarteNet.versJoueur(p, c);
            return;
        }
        Masque k = masque;
        boolean bunkers = BonusLootConfig.montrerBunkers();
        CarteNet.CalquesS2C m = k == null ? CarteNet.CalquesS2C.de(0, 0, 1, 0, 0, new byte[0], List.of(), extractions, new int[0])
                : CarteNet.CalquesS2C.de(k.x0(), k.z0(), k.pas(), k.largeur(), k.hauteur(), bunkers ? k.montre() : k.cache(), bunkers ? k.secrets() : List.of(), extractions, new int[0]);
        if (m.version() != version) CarteNet.versJoueur(p, m);
    }

    static void oublier(UUID u) {
        DERNIERE.remove(u);
    }

    static void arret() {
        DERNIERE.clear();
    }
}
