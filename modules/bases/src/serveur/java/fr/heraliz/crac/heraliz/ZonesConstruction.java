package fr.heraliz.crac.heraliz;

import java.awt.image.BufferedImage;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import fr.heraliz.crac.Crac;
import fr.heraliz.crac.bases.MondeBases;
import net.minecraft.ChatFormatting;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.player.Player;
import net.minecraftforge.fml.loading.FMLPaths;
import org.jetbrains.annotations.Nullable;

/**
 * Zones où l'on ne construit pas sur la carte principale (CRac 1.16.0, carte validée par le propriétaire le 21/10) :
 * près du loot des villes, des villages et des maisons isolées, gaz / radiation / froid, tout le nord enneigé, le long
 * des rails, autour de la plateforme pétrolière. Masque calculé par {@code outils/zones_construction.py} et déposé avec
 * les configs du serveur : {@code config/crac/zones_construction.json} (coin nord-ouest, taille d'une case en blocs) et
 * {@code config/crac/zones_construction_masque.png} (blanc = interdit). Relu tout seul quand le fichier change. Ni
 * l'armoire ni une pièce ne s'y posent, en survie ; le créatif passe. Sans fichier : aucune zone (avertissement). Un
 * changement du fichier est vu en 5 s au plus ({@link DatesFichiers}).
 */
public final class ZonesConstruction {
    private static final Path DOSSIER = FMLPaths.CONFIGDIR.get().resolve("crac");
    private static final Path JSON = DOSSIER.resolve("zones_construction.json");

    private static long lu = Long.MIN_VALUE;
    private static boolean[] masque;
    private static int x0, z0, pas = 4, largeur, hauteur;
    private static boolean averti;

    private ZonesConstruction() {
    }

    /**
     * Le refus de construire en {@code pos}, ou null (permis, autre monde, créatif). Le même partout et sans dire pourquoi (24/12) : il ne doit pas trahir un
     * lieu que la carte ne montre pas (bunkers).
     */
    @Nullable
    public static Component refus(ServerLevel level, BlockPos pos, @Nullable Player joueur) {
        if (joueur != null && joueur.getAbilities().instabuild || !MondeBases.estBases(level) || !interdit(pos.getX(), pos.getZ())) {
            return null;
        }
        return Component.translatableWithFallback("crac.zone.interdite",
            "Terrain protégé : on ne construit pas ici.").withStyle(ChatFormatting.RED);
    }

    /** Case interdite (hors du masque : permis). */
    public static synchronized boolean interdit(int x, int z) {
        charger();
        if (masque == null) {
            return false;
        }
        int i = Math.floorDiv(x - x0, pas), j = Math.floorDiv(z - z0, pas);
        return i >= 0 && j >= 0 && i < largeur && j < hauteur && masque[j * largeur + i];
    }

    /** Une première base : un carré de 13 blocs, trouvé au plus à tant de blocs de l'arrivée. */
    private static final int COTE_BASE = 13, LOIN_BASE = 40;

    /**
     * Place d'arrivée d'un joueur (borne de départ de HeraliZ Utils, lue par réflexion : ne pas renommer ; 24/12) : 0 interdite à la construction,
     * 1 constructible, 2 constructible avec un carré libre de 13 blocs à moins de 40. Masque seul : aucun tronçon lu. Sans masque : 2.
     */
    public static synchronized int placeDArrivee(ServerLevel level, int x, int z) {
        charger();
        if (masque == null || !MondeBases.estBases(level)) {
            return 2;
        }
        int ci = Math.floorDiv(x - x0, pas), cj = Math.floorDiv(z - z0, pas);
        if (!carreLibre(ci, cj, 1)) {
            return 0;
        }
        int cote = (COTE_BASE + pas - 1) / pas, loin = LOIN_BASE / pas;
        for (int r = 0; r <= loin; r++) {                          // du plus près au plus loin : presque toujours trouvé tout de suite
            for (int dj = -r; dj <= r; dj++) {
                int saut = Math.abs(dj) == r ? 1 : 2 * r;
                for (int di = -r; di <= r; di += saut) {
                    if (di * di + dj * dj <= loin * loin && carreLibre(ci + di - cote / 2, cj + dj - cote / 2, cote)) {
                        return 2;
                    }
                }
            }
        }
        return 1;
    }

    /** Aucune case interdite dans ce carré du masque (hors du masque : permis). */
    private static boolean carreLibre(int i0, int j0, int cote) {
        for (int j = Math.max(0, j0); j < Math.min(hauteur, j0 + cote); j++) {
            for (int i = Math.max(0, i0); i < Math.min(largeur, i0 + cote); i++) {
                if (masque[j * largeur + i]) {
                    return false;
                }
            }
        }
        return true;
    }

    /**
     * Morceau du masque autour du bloc (x, z) pour le jeu d'un joueur qui tient le plan (HeraliZ, 27/10) : {@code rayon}
     * cases de chaque côté de la case du centre, elle-même arrondie à un multiple de {@code arrondi} cases (on ne renvoie
     * pas à chaque pas). Fenêtre vide sans masque.
     */
    public static synchronized fr.heraliz.crac.network.S2CZonesInterdites fenetre(int x, int z, int rayon, int arrondi) {
        charger();
        if (masque == null) {
            return fr.heraliz.crac.network.S2CZonesInterdites.vide();
        }
        int ci = Math.floorDiv(Math.floorDiv(x - x0, pas), arrondi) * arrondi + arrondi / 2;
        int cj = Math.floorDiv(Math.floorDiv(z - z0, pas), arrondi) * arrondi + arrondi / 2;
        int cote = 2 * rayon + 1;
        long[] bits = new long[(cote * cote + 63) / 64];
        for (int j = 0; j < cote; j++) {
            int mj = cj - rayon + j;
            if (mj < 0 || mj >= hauteur) continue;
            for (int i = 0; i < cote; i++) {
                int mi = ci - rayon + i;
                if (mi >= 0 && mi < largeur && masque[mj * largeur + mi]) {
                    int n = j * cote + i;
                    bits[n >> 6] |= 1L << (n & 63);
                }
            }
        }
        return new fr.heraliz.crac.network.S2CZonesInterdites(x0 + (ci - rayon) * pas, z0 + (cj - rayon) * pas, pas, cote, cote, bits);
    }

    /** Version du masque (date du fichier lu) : une fenêtre déjà envoyée est renvoyée quand elle change. */
    public static synchronized long version() {
        charger();
        return lu;
    }

    private static void charger() {
        // 01/11 : date relevée sur un fil à part (DatesFichiers) ; avant, deux accès au disque à chaque appel, sur le fil
        // du serveur (chaque case d'une pièce posée, chaque essai de /rtp, deux fois par seconde par joueur plan en main)
        long t = DatesFichiers.date(JSON);
        if (t == lu) {
            return;
        }
        lu = t;
        masque = null;
        if (t < 0) {
            if (!averti) {
                averti = true;
                Crac.LOGGER.warn("[CRac] {} absent : aucune zone interdite à la construction", JSON);
            }
            return;
        }
        try (Reader r = Files.newBufferedReader(JSON, StandardCharsets.UTF_8)) {
            JsonObject o = JsonParser.parseReader(r).getAsJsonObject();
            x0 = o.get("x0").getAsInt();
            z0 = o.get("z0").getAsInt();
            pas = Math.max(1, o.get("pas").getAsInt());
            String nom = o.has("masque") ? o.get("masque").getAsString() : "zones_construction_masque.png";
            BufferedImage img = javax.imageio.ImageIO.read(DOSSIER.resolve(nom).toFile());
            largeur = img.getWidth();
            hauteur = img.getHeight();
            boolean[] m = new boolean[largeur * hauteur];
            int n = 0;
            for (int j = 0; j < hauteur; j++) {
                for (int i = 0; i < largeur; i++) {
                    if ((img.getRGB(i, j) & 0xFF) > 127) {
                        m[j * largeur + i] = true;
                        n++;
                    }
                }
            }
            masque = m;
            Crac.LOGGER.info("[CRac] zones interdites à la construction : {} x {} cases de {} blocs, {} % interdit",
                largeur, hauteur, pas, Math.round(100.0 * n / Math.max(1, m.length)));
        } catch (Exception e) {
            Crac.LOGGER.error("[CRac] zones interdites à la construction illisibles ({}) : aucune zone", JSON, e);
        }
    }
}
