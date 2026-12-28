package fr.heralisz.utils.zombies;

import com.google.gson.JsonArray;
import com.google.gson.JsonElement;
import com.google.gson.JsonObject;
import com.google.gson.JsonParser;
import fr.heralisz.utils.HeraliszUtils;
import fr.heralisz.utils.zombies.ZombiesSurvie.Tenue;
import net.minecraft.core.BlockPos;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.entity.EntityType;
import net.minecraft.world.entity.Mob;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.ServerLevelAccessor;
import net.minecraft.world.level.storage.LevelResource;
import net.minecraftforge.event.TickEvent;
import net.minecraftforge.event.entity.living.MobSpawnEvent;
import net.minecraftforge.event.server.ServerStartedEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import net.minecraftforge.fml.loading.FMLPaths;
import net.minecraftforge.registries.ForgeRegistries;

import java.io.Reader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Apparition des zombies de la survie sur la carte (overworld) : un zombie de Minecraft qui apparait (naturellement ou a
 * la creation du terrain) est remplace par un {@link ZombieSurvie} dont la tenue depend de l'endroit (28/12 : tenues de la famille
 * du 28/12, listes de {@code config/heraliz_zombies/tenues.json}, {@link TenuesZombies}) :
 * <ul>
 * <li>arctique (ville « arctique » de zones.json, zones « froid » de Decors) : lieu « arctique » ;</li>
 * <li>prison : lieu « prison » ; aerodrome et base militaire : lieu « militaire » ; dans ces trois-la, les
 * zombies de Mutants & Zombies sont remplaces aussi ;</li>
 * <li>zones contaminees (villes gaz et radio, zones « gaz » / « radiation » de Decors) : surtout le lieu « radioactif » ;</li>
 * <li>dans une autre ville : des citoyens ; ailleurs : bord de l'eau, sable, forêt, sinon citoyens.</li>
 * </ul>
 * Les zombies poses par une commande, un oeuf ou l'assaut des drapeaux ne changent pas. Villes et zones relues quand
 * leur fichier change (toutes les 10 s au plus) ; l'evenement peut venir des fils de creation du terrain : seules des
 * listes figees sont lues.
 */
@Mod.EventBusSubscriber(modid = HeraliszUtils.MODID)
public final class SpawnZombiesServeur {
    private SpawnZombiesServeur() {
    }

    private enum Genre { ARCTIQUE, PRISON, MILITAIRE, CONTAMINE }

    /** Ville : son genre (zone fermée, contaminée) ou null, et son lieu de tenues.json (« villes ») ou null. */
    private record Cercle(double x, double z, double r, Genre g, String lieu) {
        boolean dedans(double px, double pz) {
            double dx = px - x, dz = pz - z;
            return dx * dx + dz * dz <= r * r;
        }
    }

    private record Poly(double[] xs, double[] zs, Genre g) {
        boolean dedans(double px, double pz) {
            boolean in = false;
            for (int i = 0, j = xs.length - 1; i < xs.length; j = i++) {
                if ((zs[i] > pz) != (zs[j] > pz) && px < (xs[j] - xs[i]) * (pz - zs[i]) / (zs[j] - zs[i]) + xs[i]) in = !in;
            }
            return in;
        }
    }

    /** Toutes les villes de zones.json avec leur valeur (niveau de loot), pour le peuplement ({@link Peuplement}). */
    private record Ville(double x, double z, double r, int valeur) {
    }

    private static volatile List<Cercle> villes = List.of();
    private static volatile List<Ville> toutesVilles = List.of();
    private static volatile List<Poly> zones = List.of();
    private static long dateVilles = -1, dateZones = -1;

    @SubscribeEvent
    public static void demarrage(ServerStartedEvent e) {
        dateVilles = dateZones = -1;
        relire(e.getServer());
    }

    @SubscribeEvent
    public static void tick(TickEvent.ServerTickEvent e) {
        if (e.phase == TickEvent.Phase.END && e.getServer().getTickCount() % 200 == 0) relire(e.getServer());
    }

    @SubscribeEvent
    public static void apparition(MobSpawnEvent.FinalizeSpawn e) {
        Mob m = e.getEntity();
        if (e.isSpawnCancelled() || m instanceof ZombieSurvie || !ZombiesConfig.ACTIF.get()) return;   // refusé avant (PlafondZombies)
        switch (e.getSpawnType()) {
            case NATURAL, CHUNK_GENERATION, REINFORCEMENT, PATROL -> {
            }
            default -> {
                return;
            }
        }
        ServerLevelAccessor acc = e.getLevel();
        ServerLevel sl = acc.getLevel();
        if (sl.dimension() != Level.OVERWORLD) return;
        ResourceLocation id = ForgeRegistries.ENTITY_TYPES.getKey(m.getType());
        if (id == null) return;
        Genre g = genre(e.getX(), e.getZ());
        boolean ferme = g == Genre.ARCTIQUE || g == Genre.PRISON || g == Genre.MILITAIRE;
        if (!dans(ZombiesConfig.REMPLACES.get(), id) && !(ferme && dans(ZombiesConfig.MUTANTS.get(), id))) return;
        ZombieSurvie z = ZombiesSurvie.ZOMBIE.get().create(sl);
        if (z == null) return;
        e.setSpawnCancelled(true);
        var rnd = sl.getRandom();
        // à la création du terrain, les blocs autour ne se lisent pas : tenue de ville hors des zones
        z.tenue(tenue(acc instanceof ServerLevel ? sl : null, e.getX(), e.getY(), e.getZ(), rnd));
        // 26/10 : seule une vraie apparition naturelle donne du butin (HeraliZ Loot, ButinZombies) ; jamais les renforts
        // qu'un zombie appelle quand on le frappe (ferme), ni les patrouilles
        if (e.getSpawnType() == net.minecraft.world.entity.MobSpawnType.NATURAL
                || e.getSpawnType() == net.minecraft.world.entity.MobSpawnType.CHUNK_GENERATION) z.addTag("heraliz_naturel");
        z.moveTo(e.getX(), e.getY(), e.getZ(), m.getYRot(), 0f);
        z.finalizeSpawn(acc, acc.getCurrentDifficultyAt(BlockPos.containing(e.getX(), e.getY(), e.getZ())), e.getSpawnType(), null, null);
        acc.addFreshEntityWithPassengers(z);
    }

    /** Tenue d'un zombie qui apparait ici (peuplement). */
    static Tenue tenueIci(ServerLevel sl, double x, double y, double z, net.minecraft.util.RandomSource rnd) {
        return tenue(sl, x, y, z, rnd);
    }

    /** Valeur (niveau de loot, 1 a 7 ; 1 si absente) de la ville la plus haute qui contient ce point, 0 hors des villes. */
    static int valeurVille(double x, double z) {
        int v = 0;
        for (Ville c : toutesVilles) {
            double dx = x - c.x, dz = z - c.z;
            if (dx * dx + dz * dz <= c.r * c.r) v = Math.max(v, c.valeur);
        }
        return v;
    }

    /**
     * Tenue de l'endroit (28/12, lieux de {@link TenuesZombies}) : la ville citée dans tenues.json d'abord, puis le genre de la ville ou
     * de la zone de Decors (arctique, prison, militaire, contaminé), puis une ville ordinaire, enfin ce que le terrain laisse deviner
     * (bord de l'eau, sable, forêt). sl null : terrain en cours de création, on ne lit aucun bloc.
     */
    private static Tenue tenue(@javax.annotation.Nullable ServerLevel sl, double x, double y, double z, net.minecraft.util.RandomSource rnd) {
        boolean ville = false;
        String lieu = null;
        Genre g = null;
        for (Cercle c : villes) {
            if (!c.dedans(x, z)) continue;
            ville = true;
            if (lieu == null) lieu = c.lieu;
            if (g == null) g = c.g;
        }
        if (lieu != null) {
            Tenue t = TenuesZombies.tirer(lieu, rnd);
            if (t != null) return t;
        }
        if (g == null) for (Poly p : zones) {
            if (p.dedans(x, z)) {
                g = p.g;
                break;
            }
        }
        if (g != null) {
            switch (g) {
                case ARCTIQUE:
                    return TenuesZombies.tirerOuVille("arctique", rnd);
                case PRISON:
                    return TenuesZombies.tirerOuVille("prison", rnd);
                case MILITAIRE:
                    return TenuesZombies.tirerOuVille("militaire", rnd);
                default:
                    if (rnd.nextDouble() < ZombiesConfig.PART_HAZMAT.get()) return TenuesZombies.tirerOuVille("radioactif", rnd);
            }
        }
        if (ville || sl == null) return TenuesZombies.tirerOuVille("ville", rnd);
        return TenuesZombies.tirerOuVille(TenuesZombies.lieuDuTerrain(sl, x, y, z), rnd);
    }

    /** Zombie HeraliZ pose sans tenue (vagues des drapeaux, /summon) : tenue de l'endroit ou il arrive. */
    @SubscribeEvent
    public static void arrivee(net.minecraftforge.event.entity.EntityJoinLevelEvent e) {
        if (e.getLevel().isClientSide()) return;
        // sur la carte : jamais de zombie de Minecraft (zombie, desert, villageois, noye), d'ou qu'il vienne
        if (ZombiesConfig.ACTIF.get() && e.getLevel().dimension() == Level.OVERWORLD && !(e.getEntity() instanceof ZombieSurvie)
                && interdit(e.getEntity().getType())) {
            e.setCanceled(true);
            return;
        }
        if (!(e.getEntity() instanceof ZombieSurvie z) || z.tenueChoisie) return;
        z.tenue(e.getLevel().dimension() == Level.OVERWORLD && e.getLevel() instanceof ServerLevel sl
                ? tenue(sl, z.getX(), z.getY(), z.getZ(), z.getRandom()) : TenuesZombies.tirerOuVille("ville", z.getRandom()));
    }

    /** Types interdits sur la carte deja jugés (chaque entité qui arrive passe ici : balles, objets au sol, créatures) ;
     *  vidé quand la liste du réglage change. */
    private static final Map<EntityType<?>, Boolean> INTERDIT = new ConcurrentHashMap<>();
    private static volatile List<? extends String> interditsLus;

    private static boolean interdit(EntityType<?> type) {
        List<? extends String> l = ZombiesConfig.INTERDITS.get();
        if (l != interditsLus) {
            INTERDIT.clear();
            interditsLus = l;
        }
        Boolean b = INTERDIT.get(type);
        if (b == null) {
            ResourceLocation id = ForgeRegistries.ENTITY_TYPES.getKey(type);
            b = id != null && dans(l, id);
            INTERDIT.put(type, b);
        }
        return b;
    }

    private static boolean dans(List<? extends String> liste, ResourceLocation id) {
        String s = id.toString();
        for (String l : liste) {
            if (l.equals(s) || (l.endsWith(":*") && l.substring(0, l.length() - 2).equals(id.getNamespace()))) return true;
        }
        return false;
    }

    /** Genre de l'endroit : ville d'abord (prison, militaire...), puis zones de Decors. null : ville ordinaire. */
    private static Genre genre(double x, double z) {
        for (Cercle c : villes) if (c.g != null && c.dedans(x, z)) return c.g;
        for (Poly p : zones) if (p.dedans(x, z)) return p.g;
        return null;
    }

    private static void relire(MinecraftServer srv) {
        if (TenuesZombies.relire()) dateVilles = -1;                 // « villes » de tenues.json a pu changer : cercles à refaire
        Path fv = FMLPaths.CONFIGDIR.get().resolve("heralisz_clans").resolve("zones.json");
        Path fz = srv.getWorldPath(LevelResource.ROOT).resolve("data").resolve("heraliz_zones.json");
        try {
            long d = fr.heralisz.utils.serveur.DatesFichiers.date(fv);   // relevée à part (01/11)
            if (d != dateVilles) {
                dateVilles = d;
                List<Cercle> l = new ArrayList<>();
                List<Ville> tv = new ArrayList<>();
                if (d != 0) {
                    Set<String> ar = Set.copyOf(ZombiesConfig.ARCTIQUE.get()), pr = Set.copyOf(ZombiesConfig.PRISON.get()),
                            mi = Set.copyOf(ZombiesConfig.MILITAIRE.get()), co = Set.copyOf(ZombiesConfig.CONTAMINEES.get());
                    try (Reader in = Files.newBufferedReader(fv, StandardCharsets.UTF_8)) {
                        for (JsonElement el : JsonParser.parseReader(in).getAsJsonArray()) {
                            JsonObject v = el.getAsJsonObject();
                            String id = v.has("id") ? v.get("id").getAsString() : "";
                            double r = v.has("rayon") ? v.get("rayon").getAsDouble() : 0;
                            if (r > 0) tv.add(new Ville(v.get("x").getAsDouble(), v.get("z").getAsDouble(), r,
                                    v.has("valeur") && !v.get("valeur").isJsonNull() ? Math.max(1, v.get("valeur").getAsInt()) : 1));
                            Genre g = ar.contains(id) ? Genre.ARCTIQUE : pr.contains(id) ? Genre.PRISON : mi.contains(id) ? Genre.MILITAIRE
                                    : co.contains(id) ? Genre.CONTAMINE : null;
                            // toute ville à cercle compte : dans une ville ordinaire, des citoyens, jamais les tenues du terrain
                            String lieu = TenuesZombies.lieuDeVille(id);
                            if (g != null || lieu != null || r > 0) l.add(new Cercle(v.get("x").getAsDouble(), v.get("z").getAsDouble(), r, g, lieu));
                        }
                    }
                }
                villes = List.copyOf(l);
                toutesVilles = List.copyOf(tv);
                HeraliszUtils.LOG.info("Zombies de la survie : {} villes a tenue", l.size());
            }
        } catch (Exception ex) {
            HeraliszUtils.LOG.warn("Zombies de la survie : villes illisibles ({})", fv, ex);
        }
        try {
            long d = fr.heralisz.utils.serveur.DatesFichiers.date(fz);
            if (d != dateZones) {
                dateZones = d;
                List<Poly> l = new ArrayList<>();
                if (d != 0) {
                    try (Reader in = Files.newBufferedReader(fz, StandardCharsets.UTF_8)) {
                        for (JsonElement el : JsonParser.parseReader(in).getAsJsonObject().getAsJsonArray("zones")) {
                            JsonObject o = el.getAsJsonObject();
                            String genre = o.has("genre") ? o.get("genre").getAsString() : "";
                            Genre g = switch (genre) {
                                case "froid" -> Genre.ARCTIQUE;
                                case "gaz", "radiation" -> Genre.CONTAMINE;
                                default -> null;
                            };
                            JsonArray pts = o.getAsJsonArray("points");
                            if (g == null || pts == null || pts.size() < 3) continue;
                            double[] xs = new double[pts.size()], zs = new double[pts.size()];
                            for (int i = 0; i < pts.size(); i++) {
                                JsonArray p = pts.get(i).getAsJsonArray();
                                xs[i] = p.get(0).getAsDouble();
                                zs[i] = p.get(1).getAsDouble();
                            }
                            l.add(new Poly(xs, zs, g));
                        }
                    }
                }
                zones = List.copyOf(l);
                HeraliszUtils.LOG.info("Zombies de la survie : {} zones de Decors", l.size());
            }
        } catch (Exception ex) {
            HeraliszUtils.LOG.warn("Zombies de la survie : zones illisibles ({})", fz, ex);
        }
    }
}
