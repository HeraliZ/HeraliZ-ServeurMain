package fr.heraliz.crac.terrains;

import fr.heraliz.crac.data.SafeSavedData;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.nbt.StringTag;
import net.minecraft.nbt.Tag;
import net.minecraft.server.MinecraftServer;
import org.jetbrains.annotations.NotNull;
import org.jetbrains.annotations.Nullable;

/** Quel clan tient quel terrain, et les terrains créés par le staff : {@code data/crac_terrains.dat} du monde principal. */
public final class TerrainsDonnees extends SafeSavedData {
    public static final String ID = "crac_terrains";

    private final Map<String, UUID> prises = new HashMap<>();
    private final Map<UUID, String> parClan = new HashMap<>();
    /** Terrains du staff ({@code /terrain creer}). */
    final Map<String, Terrain> essais = new LinkedHashMap<>();
    /** Terrains que le mod a déjà bâtis : revus à leur premier chargement après chaque démarrage ({@link Travaux}). */
    final Set<String> batis = new HashSet<>();
    /** Clans dont un bâtiment est attaqué ou forcé, et l'heure du dernier arrêt propre ({@link RaidsTerrain}). */
    final Set<UUID> raids = new HashSet<>();
    long arretLe;

    public static TerrainsDonnees get(MinecraftServer server) {
        return server.overworld().getDataStorage().computeIfAbsent(TerrainsDonnees::load,
            () -> SafeSavedData.fresh(server.overworld(), ID, new TerrainsDonnees()), ID);
    }

    void ecrireMaintenant(MinecraftServer server) {
        this.setDirty();
        this.sauverMaintenant(SafeSavedData.dataFile(server.overworld(), ID).toFile());
    }

    @Nullable
    public UUID clan(String terrain) {
        return this.prises.get(terrain);
    }

    @Nullable
    public String terrain(@Nullable UUID clan) {
        return clan == null ? null : this.parClan.get(clan);
    }

    public Map<String, UUID> prises() {
        return Map.copyOf(this.prises);
    }

    /** Le clan passe sur ce terrain (et quitte celui d'avant) ; {@code terrain} null : plus aucun. */
    void donner(UUID clan, @Nullable String terrain) {
        String avant = this.parClan.remove(clan);
        if (avant != null) {
            this.prises.remove(avant);
        }
        if (terrain != null) {
            this.prises.put(terrain, clan);
            this.parClan.put(clan, terrain);
        }
        this.setDirty();
    }

    static CompoundTag ecrire(Terrain t) {
        CompoundTag c = new CompoundTag();
        c.putString("Id", t.id());
        c.putLong("Centre", t.centre().asLong());
        c.putString("Sens", t.sens().getName());
        return c;
    }

    public static TerrainsDonnees load(CompoundTag tag) {
        TerrainsDonnees d = new TerrainsDonnees();
        ListTag l = tag.getList("Prises", Tag.TAG_COMPOUND);
        for (int i = 0; i < l.size(); i++) {
            CompoundTag t = l.getCompound(i);
            if (t.hasUUID("Clan") && !t.getString("Terrain").isEmpty()) {
                d.donner(t.getUUID("Clan"), t.getString("Terrain"));
            }
        }
        ListTag e = tag.getList("Essais", Tag.TAG_COMPOUND);
        for (int i = 0; i < e.size(); i++) {
            CompoundTag t = e.getCompound(i);
            Direction sens = Direction.byName(t.getString("Sens"));
            if (ListeTerrains.idValide(t.getString("Id"))) {
                d.essais.put(t.getString("Id"), new Terrain(t.getString("Id"), BlockPos.of(t.getLong("Centre")), sens == null ? Direction.SOUTH : sens));
            }
        }
        ListTag b = tag.getList("Batis", Tag.TAG_STRING);
        for (int i = 0; i < b.size(); i++) {
            d.batis.add(b.getString(i));
        }
        ListTag r = tag.getList("Raids", Tag.TAG_STRING);
        for (int i = 0; i < r.size(); i++) {
            try {
                d.raids.add(UUID.fromString(r.getString(i)));
            } catch (IllegalArgumentException ex) {
                fr.heraliz.crac.Crac.LOGGER.warn("[CRac terrains] raid illisible, ignoré : {}", r.getString(i));
            }
        }
        d.arretLe = tag.getLong("ArretLe");
        d.setDirty(false);
        return d;
    }

    @NotNull
    @Override
    public CompoundTag save(@NotNull CompoundTag tag) {
        ListTag l = new ListTag();
        this.prises.forEach((terrain, clan) -> {
            CompoundTag t = new CompoundTag();
            t.putString("Terrain", terrain);
            t.putUUID("Clan", clan);
            l.add(t);
        });
        tag.put("Prises", l);
        ListTag e = new ListTag();
        this.essais.values().forEach(t -> e.add(ecrire(t)));
        tag.put("Essais", e);
        ListTag b = new ListTag();
        this.batis.forEach(t -> b.add(StringTag.valueOf(t)));
        tag.put("Batis", b);
        ListTag r = new ListTag();
        this.raids.forEach(c -> r.add(StringTag.valueOf(c.toString())));
        tag.put("Raids", r);
        tag.putLong("ArretLe", this.arretLe);
        return tag;
    }
}
