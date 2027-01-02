package fr.heraliz.crac.terrains;

import com.google.gson.Gson;
import com.google.gson.GsonBuilder;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import fr.heraliz.crac.Crac;
import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.Collection;
import java.util.Collections;
import java.util.LinkedHashMap;
import java.util.Map;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.ChunkPos;
import org.jetbrains.annotations.Nullable;

/**
 * Les terrains de la carte ({@code config/crac/terrains.json}, écrit par la fabrication de l'île), plus ceux créés par le
 * staff pour essayer ({@code /terrain creer}, gardés avec le monde), rangés par tronçon : retrouver le terrain d'un bloc ne
 * parcourt jamais la liste.
 */
public final class ListeTerrains {
    private static final Gson GSON = new GsonBuilder().setPrettyPrinting().disableHtmlEscaping().create();
    private static final Terrain[] AUCUN = new Terrain[0];
    private static final ListeTerrains VIDE = new ListeTerrains(Map.of());
    private static volatile ListeTerrains actuelle = VIDE;
    /** « cote » du dernier {@code terrains.json} lu. */
    static int coteLue = Terrain.COTE_DEFAUT;

    private final Map<String, Terrain> parId;
    private final Terrain[] enLigne;
    private final Long2ObjectOpenHashMap<Terrain[]> parTroncon = new Long2ObjectOpenHashMap<>();

    private ListeTerrains(Map<String, Terrain> terrains) {
        Map<String, Terrain> gardes = new LinkedHashMap<>();
        for (Terrain t : terrains.values()) {
            Terrain gene = null;
            for (Terrain autre : gardes.values()) {
                if (Math.abs(autre.centre().getX() - t.centre().getX()) < Terrain.cote() && Math.abs(autre.centre().getZ() - t.centre().getZ()) < Terrain.cote()) {
                    gene = autre;
                    break;
                }
            }
            if (gene != null) {
                Crac.LOGGER.error("[CRac terrains] terrain « {} » refusé : il touche « {} »", t.id(), gene.id());
                continue;
            }
            gardes.put(t.id(), t);
            int r = Terrain.rayon();
            for (int cx = (t.centre().getX() - r) >> 4; cx <= (t.centre().getX() + r) >> 4; cx++) {
                for (int cz = (t.centre().getZ() - r) >> 4; cz <= (t.centre().getZ() + r) >> 4; cz++) {
                    long k = ChunkPos.asLong(cx, cz);
                    Terrain[] avant = this.parTroncon.get(k);
                    Terrain[] apres = avant == null ? new Terrain[1] : java.util.Arrays.copyOf(avant, avant.length + 1);
                    apres[apres.length - 1] = t;
                    this.parTroncon.put(k, apres);
                }
            }
        }
        this.parId = Collections.unmodifiableMap(gardes);
        this.enLigne = gardes.values().toArray(AUCUN);
    }

    public static ListeTerrains get() {
        return actuelle;
    }

    public static void vider() {
        actuelle = VIDE;
    }

    public Collection<Terrain> tous() {
        return this.parId.values();
    }

    @Nullable
    public Terrain terrain(@Nullable String id) {
        return id == null ? null : this.parId.get(id);
    }

    /** Le terrain (pris ou libre) qui contient ce bloc de la carte, ou null. Sans allocation. */
    @Nullable
    public Terrain a(int x, int y, int z) {
        Terrain[] l = this.parTroncon.get(ChunkPos.asLong(x >> 4, z >> 4));
        if (l != null) {
            for (Terrain t : l) {
                if (t.contient(x, y, z)) {
                    return t;
                }
            }
        }
        return null;
    }

    /** Un terrain (pris ou libre) à {@code marge} blocs au plus de (x, z), à toute hauteur. Sans allocation. */
    public boolean pres(int x, int z, int marge) {
        int d = Terrain.rayon() + marge;
        for (Terrain t : this.enLigne) {
            if (Math.abs(x - t.centre().getX()) <= d && Math.abs(z - t.centre().getZ()) <= d) {
                return true;
            }
        }
        return false;
    }

    /** Les terrains qui touchent ce tronçon (presque toujours aucun). */
    Terrain[] duTroncon(int cx, int cz) {
        Terrain[] l = this.parTroncon.get(ChunkPos.asLong(cx, cz));
        return l == null ? AUCUN : l;
    }

    /** Terrains du fichier, puis {@code essais} (ceux du staff) ; un identifiant du fichier l'emporte. */
    public static void composer(Map<String, Terrain> fichier, Collection<Terrain> essais) {
        Map<String, Terrain> tous = new LinkedHashMap<>(fichier);
        for (Terrain t : essais) {
            tous.putIfAbsent(t.id(), t);
        }
        actuelle = new ListeTerrains(tous);
    }

    /** Lit {@code terrains.json} (écrit vide s'il manque) ; null s'il est illisible. */
    @Nullable
    public static Map<String, Terrain> lire(Path fichier) {
        try {
            if (!Files.exists(fichier)) {
                JsonObject o = new JsonObject();
                o.addProperty("_aide", "Terrains de clan de la carte, écrits par la fabrication de l'île. id : nom unique (figé) ; x, y, z : bloc de sol "
                    + "du milieu du terrain ; cote : côté de tous les terrains, en blocs (impair ; lu au démarrage du serveur seulement ; les dessins des bâtiments et les terrains aplanis de l'île doivent être à cette taille) ; sens : côté de l'entrée (north, south, east, west). Relu par /recharger terrains.");
                o.addProperty("cote", Terrain.COTE_DEFAUT);
                o.add("terrains", new JsonArray());
                Files.createDirectories(fichier.getParent());
                Files.writeString(fichier, GSON.toJson(o), StandardCharsets.UTF_8);
                return Map.of();
            }
            Map<String, Terrain> l = new LinkedHashMap<>();
            JsonObject tout = JsonParser.parseString(Files.readString(fichier, StandardCharsets.UTF_8)).getAsJsonObject();
            coteLue = tout.has("cote") ? tout.get("cote").getAsInt() : Terrain.COTE_DEFAUT;
            for (JsonElement e : tout.getAsJsonArray("terrains")) {
                JsonObject t = e.getAsJsonObject();
                String id = t.get("id").getAsString();
                Direction sens = t.has("sens") ? Direction.byName(t.get("sens").getAsString()) : Direction.SOUTH;
                if (!idValide(id) || sens == null || l.containsKey(id)) {
                    Crac.LOGGER.error("[CRac terrains] terrains.json : ligne refusée (identifiant ou sens) : {}", t);
                    continue;
                }
                l.put(id, new Terrain(id, new BlockPos(t.get("x").getAsInt(), t.get("y").getAsInt(), t.get("z").getAsInt()), sens));
            }
            return l;
        } catch (IOException | RuntimeException e) {
            Crac.LOGGER.error("[CRac terrains] {} illisible, liste d'avant gardée", fichier, e);
            return null;
        }
    }

    public static boolean idValide(String id) {
        return id.matches("[a-z0-9_]{1,32}");
    }
}
