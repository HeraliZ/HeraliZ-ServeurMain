package fr.heraliz.crac.terrains;

import fr.heraliz.crac.heraliz.ClanAccess;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.Level;
import org.jetbrains.annotations.Nullable;

/** Qui peut faire quoi sur un terrain : les membres du clan selon leurs droits, le staff en créatif, personne d'autre. */
public final class TerrainsAcces {
    /** Plan, marteau, armoire : rien de tout cela ne sert plus. */
    public static final net.minecraft.network.chat.MutableComponent PLUS_DE_RUST = net.minecraft.network.chat.Component.translatableWithFallback(
        "crac.terrain.plus_de_rust", "Ici, la base d'un clan est un terrain : va en prendre un à sa pancarte.");

    private TerrainsAcces() {
    }

    /** Une trousse est posée dans la base de ce terrain : on y réapparaît. */
    public static boolean trousse(net.minecraft.server.MinecraftServer server, fr.heraliz.crac.claim.Claim c) {
        UUID clan = TerrainsDonnees.get(server).clan(c.terrain());
        return clan != null && BaseClan.get(server, clan).meubles.values().stream().anyMatch(m -> m.article == Article.TROUSSE);
    }

    /** Le terrain (pris ou libre) où se trouve ce bloc ; null ailleurs, dans un autre monde, ou sous le système Rust. */
    @Nullable
    public static Terrain terrain(@Nullable Level l, BlockPos pos) {
        return !Systeme.terrains() || l == null || l.dimension() != Level.OVERWORLD ? null
            : ListeTerrains.get().a(pos.getX(), pos.getY(), pos.getZ());
    }

    @Nullable
    public static UUID clan(ServerLevel l, Terrain t) {
        return TerrainsDonnees.get(l.getServer()).clan(t.id());
    }

    /** Staff en créatif : il répare et construit partout. */
    public static boolean staff(@Nullable Player p) {
        return p != null && p.isCreative() && p.hasPermissions(2);
    }

    static boolean peut(ServerPlayer p, @Nullable UUID clan, ClanAccess.Action droit) {
        return staff(p) || clan != null && clan.equals(PontClans.get().clanDe(p.getUUID())) && PontClans.get().peut(p.getUUID(), droit);
    }

    static boolean coffres(ServerPlayer p, UUID clan) {
        return !p.isSpectator() && peut(p, clan, ClanAccess.Action.CHESTS);
    }

    static boolean membre(ServerPlayer p, @Nullable UUID clan) {
        return clan != null && clan.equals(PontClans.get().clanDe(p.getUUID()));
    }
}
