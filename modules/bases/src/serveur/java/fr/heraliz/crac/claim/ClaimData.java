package fr.heraliz.crac.claim;

import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import java.nio.file.Files;
import java.util.ArrayList;
import java.util.Collection;
import java.util.Collections;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import fr.heraliz.crac.Config;
import fr.heraliz.crac.Crac;
import fr.heraliz.crac.build.world.StructureStore;
import fr.heraliz.crac.data.SafeSavedData;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.ListTag;
import net.minecraft.server.level.ServerLevel;
import org.jetbrains.annotations.NotNull;

public class ClaimData extends SafeSavedData {
    public static final String ID = "crac_claims";
    /**
     * Le claim de chaque groupe ({@link #getByGroup}). HeraliZ (21/11, audit) : un groupe peut tenir plusieurs claims dans un
     * monde, celui du tutoriel des bases (deux membres d'un même clan y bâtissent chacun leur cabane d'essai, sous le groupe
     * du clan) : ici le dernier posé, les autres seulement dans {@link #byAnchor}. Avant, le premier disparaissait de la
     * zone protégée (sa caisse refusée : tutoriel bloqué), de la sauvegarde et de l'effacement de fin du tutoriel.
     */
    private final Map<UUID, Claim> byGroup = new HashMap<>();
    /** Tous les claims, par Claim Block : la liste qui compte ({@link #all}, {@link #getAt}, sauvegarde). */
    private final Map<Long, Claim> byAnchor = new HashMap<>();
    /** Entries that could not be read: written back unchanged instead of being lost at the next save. */
    private final List<CompoundTag> unreadable = new ArrayList<>();
    /**
     * HeraliZ (01/11, perf) : les claims ({@link #byAnchor}) rangés par case de {@value #CELL} blocs de leur Claim Block, pour
     * {@link #getAt} (avant : tous les claims parcourus à chaque appel, pour chaque bloc d'une explosion, chaque apparition
     * de zombie, chaque objet posé...). Refait au premier appel après un changement des claims ({@link #changes}).
     */
    private final Long2ObjectOpenHashMap<List<Claim>> byCell = new Long2ObjectOpenHashMap<>();
    private static final int CELL = 64;
    private int changes;
    private int indexedAt = -1;

    public static ClaimData get(ServerLevel level) {
        return level.getDataStorage().computeIfAbsent(ClaimData::load, () -> create(level), ID);
    }

    /** No usable file: new claim data, or a stand-in for a file that could not be read or was lost. */
    private static ClaimData create(ServerLevel level) {
        ClaimData data = SafeSavedData.fresh(level, ID, new ClaimData());
        if (!data.isStandIn() && StructureStore.hasClaimLinks(level)) {
            // buildings linked to claims: a missing file was lost (a partial restore), this is no new world
            data.setStandIn(true);
            Crac.LOGGER.error("[CRac claims] {} is missing from {} although buildings are linked to claims: put it back with the server"
                + " stopped if you have it.", ID, level.dimension().location());
        }
        return data;
    }

    /**
     * Whether the level's claim data, read without being created, holds a claim, readable or not (assumed when its file
     * exists but cannot be read). For the building store's factory: a store missing while claims exist was lost.
     */
    public static boolean hasClaims(ServerLevel level) {
        ClaimData data = level.getDataStorage().get(ClaimData::load, ID);
        if (data == null) {
            return Files.exists(dataFile(level, ID));
        }
        return !data.byAnchor.isEmpty() || !data.unreadable.isEmpty();
    }

    /** False when some entries were kept unread: a building may be linked to one of those claims. */
    public boolean isComplete() {
        return this.unreadable.isEmpty();
    }

    /**
     * Whether a claim missing from here is really gone: false for a stand-in of a lost file and while entries are kept
     * unread. Buildings are only unlinked, and only decay for lack of a claim, when this holds.
     */
    public boolean isTrusted() {
        return !this.isStandIn() && this.isComplete();
    }

    public Claim getByGroup(UUID groupId) {
        return this.byGroup.get(groupId);
    }

    public Claim getByAnchor(BlockPos anchor) {
        return this.byAnchor.get(anchor.asLong());
    }

    /** Tous les claims du monde (plusieurs d'un même groupe au tutoriel des bases, voir {@link #byGroup}). */
    public Collection<Claim> all() {
        return Collections.unmodifiableCollection(this.byAnchor.values());
    }

    /**
     * The claim whose zone holds the block. Zones only overlap after the radius was raised in the config: the nearest
     * Claim Block then wins (ties by position), never the map's iteration order.
     */
    public Claim getAt(ServerLevel level, BlockPos pos) {
        if (this.byAnchor.isEmpty()) {
            return null;
        }
        if (this.indexedAt != this.changes) {
            this.index();
        }
        // only the cells whose Claim Blocks can reach pos (largest zone of any tier): same claims, same winner as a full scan
        int r = maxRadius();
        int x = pos.getX();
        int z = pos.getZ();
        int cx1 = Math.floorDiv(x + r, CELL);
        int cz0 = Math.floorDiv(z - r, CELL);
        int cz1 = Math.floorDiv(z + r, CELL);
        Claim best = null;
        for (int cx = Math.floorDiv(x - r, CELL); cx <= cx1; cx++) {
            for (int cz = cz0; cz <= cz1; cz++) {
                List<Claim> cell = this.byCell.get(cellKey(cx, cz));
                if (cell == null) {
                    continue;
                }
                for (Claim c : cell) {
                    if (c.contains(pos) && (best == null || Claim.nearer(c.anchor(), best.anchor(), pos))) {
                        best = c;
                    }
                }
            }
        }
        return best;
    }

    /** The largest horizontal zone radius any tier has now ({@link Claim#radius}: tiers 1 to 4). */
    private static int maxRadius() {
        return Math.max(Claim.rayonTerrain(), Math.max(Math.max(Config.claimRadius(1), Config.claimRadius(2)),
            Math.max(Config.claimRadius(3), Config.claimRadius(4))));
    }

    private static long cellKey(int cx, int cz) {
        return (long) cx << 32 | (cz & 0xFFFFFFFFL);
    }

    private void index() {
        this.byCell.clear();
        for (Claim c : this.byAnchor.values()) {
            long k = cellKey(Math.floorDiv(c.anchor().getX(), CELL), Math.floorDiv(c.anchor().getZ(), CELL));
            this.byCell.computeIfAbsent(k, kk -> new ArrayList<>(2)).add(c);
        }
        this.indexedAt = this.changes;
    }

    public void add(Claim c) {
        Claim avant = this.byAnchor.put(c.anchor().asLong(), c);
        if (avant != null && avant != c) {
            this.oublierDuGroupe(avant);   // un autre claim tenait ce Claim Block : son groupe ne le garde pas
        }
        this.byGroup.put(c.groupId(), c);
        this.changes++;
        this.setDirty();
    }

    /**
     * Retire le claim de ce Claim Block, et seulement lui. HeraliZ (21/11, audit) : son groupe garde un autre de ses claims
     * s'il en a un (tutoriel des bases) ; avant, le groupe perdait ici le claim d'une autre cabane d'essai.
     */
    public boolean removeByAnchor(BlockPos anchor) {
        Claim c = this.byAnchor.remove(anchor.asLong());
        if (c == null) {
            return false;
        } else {
            this.oublierDuGroupe(c);
            this.changes++;
            this.setDirty();
            return true;
        }
    }

    public boolean removeByGroup(UUID groupId) {
        Claim c = this.byGroup.get(groupId);
        if (c == null) {
            return false;
        }
        if (this.byAnchor.get(c.anchor().asLong()) == c) {
            return this.removeByAnchor(c.anchor());
        }
        // (ne doit pas arriver) le groupe gardait un claim qui n'est plus à sa place
        this.oublierDuGroupe(c);
        this.changes++;
        this.setDirty();
        return true;
    }

    /** {@code c} n'est plus un claim : son groupe passe à un autre de ses claims s'il en a un (tutoriel), sinon à aucun. */
    private void oublierDuGroupe(Claim c) {
        if (this.byGroup.get(c.groupId()) != c) {
            return;   // le groupe tient un autre de ses claims : rien ne change pour lui
        }
        this.byGroup.remove(c.groupId());
        for (Claim autre : this.byAnchor.values()) {
            if (autre != c && autre.groupId().equals(c.groupId())) {
                this.byGroup.put(c.groupId(), autre);
                return;
            }
        }
    }

    public void markDirty() {
        this.setDirty();
    }

    public static ClaimData load(CompoundTag tag) {
        ClaimData data = new ClaimData();
        ListTag list = tag.getList("Claims", 10);

        for (int i = 0; i < list.size(); i++) {
            CompoundTag t = list.getCompound(i);
            try {
                Claim c = Claim.load(t);
                Claim deja = data.byGroup.get(c.groupId());
                if (deja == null || !deja.estTerrain()) {
                    data.byGroup.put(c.groupId(), c);   // le terrain du clan passe devant une ancienne base façon Rust
                }
                data.byAnchor.put(c.anchor().asLong(), c);
            } catch (RuntimeException e) {
                Crac.LOGGER.error("[CRac] Unreadable claim entry, kept unchanged: {}", t, e);
                data.unreadable.add(t);
            }
        }

        return data;
    }

    @NotNull
    @Override
    public CompoundTag save(@NotNull CompoundTag tag) {
        ListTag list = new ListTag();

        // tous les claims (21/11 : avant, un seul par groupe ; le claim de la première cabane d'essai d'un clan se perdait)
        for (Claim c : this.byAnchor.values()) {
            list.add(c.save());
        }

        list.addAll(this.unreadable);
        tag.put("Claims", list);
        return tag;
    }
}
