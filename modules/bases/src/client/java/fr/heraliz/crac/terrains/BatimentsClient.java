package fr.heraliz.crac.terrains;

import it.unimi.dsi.fastutil.longs.Long2ObjectOpenHashMap;
import java.util.ArrayList;
import java.util.Arrays;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import net.minecraft.client.Minecraft;
import net.minecraft.core.BlockPos;
import net.minecraft.core.SectionPos;
import net.minecraft.world.level.ChunkPos;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.event.ClientPlayerNetworkEvent;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod.EventBusSubscriber;
import org.jetbrains.annotations.Nullable;

/**
 * Où sont les bâtiments en modèle 3D ({@link S2CBatiments}). Les fils qui construisent la carte lisent une copie figée, rangée
 * par tronçon ; elle est remplacée d'un coup quand un terrain change, et seuls les morceaux de carte de ce terrain sont refaits.
 */
@EventBusSubscriber(modid = "crac", value = Dist.CLIENT)
public final class BatimentsClient {
    record Pose(ModelesBases.Dessin dessin, BlockPos origine, int quarts, Interieurs.Vue vue) {
        BlockPos monde(BlockPos local) {
            return this.origine.offset(ModelesBases.tourner(local, this.quarts));
        }

        BlockPos local(BlockPos monde) {
            return ModelesBases.tourner(monde.subtract(this.origine), 4 - this.quarts);
        }
    }

    /** Terrain (son milieu) -> ses bâtiments, tels que reçus. Fil principal. */
    private static final Map<BlockPos, List<S2CBatiments.Pose>> TERRAINS = new HashMap<>();
    private static volatile Long2ObjectOpenHashMap<Pose[]> parTroncon = new Long2ObjectOpenHashMap<>();

    private BatimentsClient() {
    }

    /** Le bâtiment dont cette case est à l'intérieur (un meuble, le cœur), ou null. Lisible de tous les fils. */
    @Nullable
    static Pose autour(BlockPos pos) {
        Pose[] l = parTroncon.get(ChunkPos.asLong(pos.getX() >> 4, pos.getZ() >> 4));
        if (l != null) {
            for (Pose p : l) {
                if (p.dessin.dedans(p.local(pos))) {
                    return p;
                }
            }
        }
        return null;
    }

    /** Le bâtiment qui a cette case, ou null. Lisible de tous les fils. */
    @Nullable
    static Pose en(BlockPos pos) {
        Pose[] l = parTroncon.get(ChunkPos.asLong(pos.getX() >> 4, pos.getZ() >> 4));
        if (l != null) {
            for (Pose p : l) {
                BlockPos a = p.local(pos), min = p.dessin.min, max = p.dessin.max;
                if (a.getX() >= min.getX() && a.getY() >= min.getY() && a.getZ() >= min.getZ() && a.getX() <= max.getX() && a.getY() <= max.getY() && a.getZ() <= max.getZ()
                    && p.dessin.contient(a)) {
                    return p;
                }
            }
        }
        return null;
    }

    public static void recevoir(S2CBatiments m) {
        List<S2CBatiments.Pose> touches = new ArrayList<>();
        Map<BlockPos, List<S2CBatiments.Pose>> recus = new HashMap<>();
        m.terrains().forEach(l -> recus.put(l.centre(), l.poses()));
        if (m.tout()) {
            TERRAINS.forEach((c, l) -> recus.putIfAbsent(c, List.of()));
        }
        recus.forEach((c, apres) -> {
            List<S2CBatiments.Pose> avant = apres.isEmpty() ? TERRAINS.remove(c) : TERRAINS.put(c, apres);
            if (!apres.equals(avant)) {
                touches.addAll(apres);
                touches.addAll(avant == null ? List.of() : avant);
            }
        });
        if (!touches.isEmpty()) {
            relire();
            refaire(touches);
        }
    }

    /** La copie figée, refaite de ce qui a été reçu. */
    static void relire() {
        Long2ObjectOpenHashMap<Pose[]> m = new Long2ObjectOpenHashMap<>();
        List<Pose> dedans = new ArrayList<>();
        for (List<S2CBatiments.Pose> l : TERRAINS.values()) {
            for (S2CBatiments.Pose x : l) {
                Pose p = pose(x);
                if (p == null) {
                    continue;
                }
                if (p.dessin.coin != null) {
                    dedans.add(p);
                }
                BlockPos a = p.monde(p.dessin.min), b = p.monde(p.dessin.max);
                for (int cx = Math.min(a.getX(), b.getX()) >> 4; cx <= Math.max(a.getX(), b.getX()) >> 4; cx++) {
                    for (int cz = Math.min(a.getZ(), b.getZ()) >> 4; cz <= Math.max(a.getZ(), b.getZ()) >> 4; cz++) {
                        m.merge(ChunkPos.asLong(cx, cz), new Pose[] {p}, (u, v) -> {
                            Pose[] w = Arrays.copyOf(u, u.length + 1);
                            w[u.length] = v[0];
                            return w;
                        });
                    }
                }
            }
        }
        parTroncon = m;
        Interieurs.suivre(dedans);
    }

    @Nullable
    private static Pose pose(S2CBatiments.Pose p) {
        ModelesBases.Dessin d = ModelesBases.dessin(p.nom());
        return d == null ? null : new Pose(d, p.origine(), p.quarts(), Interieurs.vue(p.origine()));
    }

    /** Les morceaux de carte de ces bâtiments se redessinent, rien d'autre. */
    private static void refaire(List<S2CBatiments.Pose> l) {
        for (S2CBatiments.Pose x : l) {
            Pose p = pose(x);
            if (p != null) {
                refaire(p.monde(p.dessin.min), p.monde(p.dessin.max));
            }
        }
    }

    /** Les morceaux de carte entre ces deux coins (le premier en bas) se redessinent. */
    static void refaire(BlockPos a, BlockPos b) {
        Minecraft mc = Minecraft.getInstance();
        if (mc.level != null) {
            SectionPos.betweenClosedStream(Math.min(a.getX(), b.getX()) >> 4, a.getY() >> 4, Math.min(a.getZ(), b.getZ()) >> 4,
                Math.max(a.getX(), b.getX()) >> 4, b.getY() >> 4, Math.max(a.getZ(), b.getZ()) >> 4)
                .filter(s -> mc.level.getChunkSource().hasChunk(s.x(), s.z())).forEach(s -> mc.levelRenderer.setSectionDirty(s.x(), s.y(), s.z()));
        }
    }

    @SubscribeEvent
    public static void partir(ClientPlayerNetworkEvent.LoggingOut e) {
        TERRAINS.clear();
        parTroncon = new Long2ObjectOpenHashMap<>();
        Interieurs.oublier();
    }
}
