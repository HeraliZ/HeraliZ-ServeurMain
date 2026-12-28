package fr.heralisz.utils.zombies;

import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import fr.heralisz.utils.HeraliszUtils;
import fr.heralisz.utils.zombies.ZombiesSurvie.Tenue;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.tags.BiomeTags;
import net.minecraft.tags.BlockTags;
import net.minecraft.tags.FluidTags;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.biome.Biomes;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.fml.loading.FMLPaths;

import javax.annotation.Nullable;
import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/**
 * Quelle tenue pour un zombie qui apparaît ici (28/12) : {@code config/heraliz_zombies/tenues.json}, relu quand il change. Un « lieu »
 * est une liste de tenues tirées au hasard ; il porte le nom d'un type de zone du staff ({@link ZonesZombies.Type}), d'une ville, ou
 * de ce que le terrain laisse deviner ({@link #lieuDuTerrain} : bord de l'eau, sable, forêt, sinon ville). Sans fichier : les lieux
 * des maquettes ({@link Corps#lieu}). Les listes sont figées : lues aussi par les fils de création du terrain.
 */
public final class TenuesZombies {
    private TenuesZombies() {
    }

    private record Reglages(Map<String, Tenue[]> lieux, Map<String, String> villes, double partZone, int eau) {
    }

    private static volatile Reglages reglages = defaut();
    private static long date = -1;

    private static Path fichier() {
        return FMLPaths.CONFIGDIR.get().resolve("heraliz_zombies").resolve("tenues.json");
    }

    /** Les lieux des maquettes, et les anciens types de zone rattachés au plus proche. */
    private static Reglages defaut() {
        Map<String, List<Tenue>> l = new HashMap<>();
        for (Tenue t : Tenue.values()) if (t.nouvelle()) l.computeIfAbsent(Corps.de(t).lieu, k -> new ArrayList<>()).add(t);
        Map<String, Tenue[]> m = new HashMap<>();
        l.forEach((k, v) -> m.put(k, v.toArray(new Tenue[0])));
        m.put("arctique", new Tenue[]{Tenue.CHASSEUR, Tenue.RANDONNEUR, Tenue.CAMPEUR});
        m.put("danger", new Tenue[]{Tenue.CASQUE, Tenue.ANTIEMEUTE, Tenue.LIQUIDATEUR, Tenue.ENCHAINE});
        m.put("village", new Tenue[]{Tenue.CIVIL, Tenue.CUISINIER, Tenue.MECANO, Tenue.BUCHERON});
        return new Reglages(Map.copyOf(m), Map.of(), 0.85, 8);
    }

    /** Relit le fichier s'il a changé (appelé toutes les 10 s par {@link SpawnZombiesServeur}). Vrai si les réglages ont changé. */
    static boolean relire() {
        Path f = fichier();
        long d = fr.heralisz.utils.serveur.DatesFichiers.date(f);
        if (d == date) return false;
        date = d;
        if (d == 0) {
            reglages = defaut();
            return true;
        }
        try (Reader in = Files.newBufferedReader(f, StandardCharsets.UTF_8)) {
            JsonObject o = JsonParser.parseReader(in).getAsJsonObject();
            Reglages base = defaut();
            Map<String, Tenue[]> lieux = new HashMap<>(base.lieux);
            if (o.has("lieux")) {
                for (var e : o.getAsJsonObject("lieux").entrySet()) {
                    List<Tenue> l = new ArrayList<>();
                    for (JsonElement el : e.getValue().getAsJsonArray()) {
                        try {
                            l.add(Tenue.valueOf(el.getAsString().toUpperCase(Locale.ROOT)));
                        } catch (IllegalArgumentException ex) {
                            HeraliszUtils.LOG.warn("[zombies] tenues.json : tenue inconnue « {} » (lieu {})", el.getAsString(), e.getKey());
                        }
                    }
                    if (!l.isEmpty()) lieux.put(e.getKey().toLowerCase(Locale.ROOT), l.toArray(new Tenue[0]));
                }
            }
            Map<String, String> villes = new HashMap<>();
            if (o.has("villes")) for (var e : o.getAsJsonObject("villes").entrySet()) villes.put(e.getKey(), e.getValue().getAsString().toLowerCase(Locale.ROOT));
            reglages = new Reglages(Map.copyOf(lieux), Map.copyOf(villes),
                    o.has("part_zone") ? Math.max(0, Math.min(1, o.get("part_zone").getAsDouble())) : base.partZone,
                    o.has("eau_rayon") ? Math.max(0, Math.min(16, o.get("eau_rayon").getAsInt())) : base.eau);
            HeraliszUtils.LOG.info("[zombies] tenues.json : {} lieux, {} villes", lieux.size(), villes.size());
        } catch (Exception ex) {
            HeraliszUtils.LOG.error("[zombies] {} illisible : tenues d'avant gardees", f, ex);
        }
        return true;
    }

    /** Lieu d'une ville (identifiant de zones.json des clans) d'après « villes », ou null. */
    @Nullable
    static String lieuDeVille(String id) {
        return reglages.villes.get(id);
    }

    static double partZone() {
        return reglages.partZone;
    }

    /** Une tenue du lieu, au hasard ; null si le lieu n'existe pas. */
    @Nullable
    static Tenue tirer(@Nullable String lieu, RandomSource rnd) {
        if (lieu == null) return null;
        Tenue[] l = reglages.lieux.get(lieu);
        return l == null || l.length == 0 ? null : l[rnd.nextInt(l.length)];
    }

    /** Une tenue du lieu, ou de la ville ordinaire s'il manque. Jamais null. */
    static Tenue tirerOuVille(@Nullable String lieu, RandomSource rnd) {
        Tenue t = tirer(lieu, rnd);
        if (t == null) t = tirer("ville", rnd);
        return t != null ? t : Tenue.CIVIL;
    }

    private static boolean sable(BlockState s) {
        return s.is(BlockTags.SAND) || s.is(Blocks.SANDSTONE) || s.is(Blocks.RED_SANDSTONE) || s.is(Blocks.SMOOTH_SANDSTONE);
    }

    private static final int[][] HUIT = {{1, 0}, {-1, 0}, {0, 1}, {0, -1}, {1, 1}, {1, -1}, {-1, 1}, {-1, -1}};

    /**
     * Lieu deviné sur le terrain, hors de toute zone et de toute ville : « cote » (eau tout près, plage, rivière, marais), « desert »
     * (sable loin de l'eau, désert), « foret » (biomes de forêt), sinon « ville ». Les biomes sont ceux écrits par l'île
     * (outils/ile/terrain/matieres.py). Une soixantaine de blocs lus au plus, jamais dans un tronçon qui n'est pas chargé (rien n'est
     * créé ni lu du disque) ; fil du serveur seulement.
     */
    static String lieuDuTerrain(ServerLevel sl, double x, double y, double z) {
        Reglages r = reglages;
        int bx = (int) Math.floor(x), by = (int) Math.floor(y), bz = (int) Math.floor(z);
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos(bx, by - 1, bz);
        if (!sl.isLoaded(p)) return "ville";
        BlockState sol = sl.getBlockState(p);
        if (sol.isAir()) sol = sl.getBlockState(p.move(0, -1, 0));
        if (r.eau > 0) {
            for (int tour = 1; tour <= 2; tour++) {
                int d = Math.max(1, r.eau * tour / 2);
                for (int[] h : HUIT) {
                    p.set(bx + h[0] * d, by, bz + h[1] * d);
                    if (!sl.isLoaded(p)) continue;
                    for (int k = 0; k < 4; k++) {
                        if (sl.getFluidState(p).is(FluidTags.WATER)) return "cote";
                        p.move(0, -1, 0);
                    }
                }
            }
        }
        var biome = sl.getBiome(p.set(bx, by, bz));
        if (biome.is(BiomeTags.IS_BEACH) || biome.is(BiomeTags.IS_RIVER) || biome.is(BiomeTags.IS_OCEAN) || biome.is(Biomes.SWAMP) || biome.is(Biomes.MANGROVE_SWAMP)) return "cote";
        if (sable(sol) || biome.is(Biomes.DESERT) || biome.is(BiomeTags.IS_BADLANDS)) return "desert";
        return biome.is(BiomeTags.IS_FOREST) || biome.is(BiomeTags.IS_TAIGA) || biome.is(BiomeTags.IS_JUNGLE) ? "foret" : "ville";
    }
}
