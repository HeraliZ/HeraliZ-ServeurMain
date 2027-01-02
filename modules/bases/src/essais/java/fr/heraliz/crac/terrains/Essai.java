package fr.heraliz.crac.terrains;

import fr.heraliz.crac.group.Group;
import fr.heraliz.crac.group.GroupData;
import fr.heraliz.crac.heraliz.ClanAccess;
import java.util.ArrayList;
import java.util.EnumSet;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.gametest.framework.GameTestAssertException;
import net.minecraft.gametest.framework.GameTestHelper;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.item.Item;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.level.GameType;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import org.jetbrains.annotations.Nullable;

/** Un clan d'essai avec son chef, sa banque et un terrain à lui, loin des autres. */
public final class Essai {
    /** Banques et droits des clans d'essai. */
    static final class Clans implements PontClans {
        final Map<UUID, UUID> clans = new HashMap<>();
        final Map<UUID, Set<ClanAccess.Action>> droits = new HashMap<>();
        final Map<UUID, Long> banque = new HashMap<>();
        final Map<UUID, UUID> groupes = new HashMap<>();
        final Map<UUID, List<String>> journaux = new HashMap<>();

        @Override
        public UUID clanDe(UUID joueur) {
            return this.clans.get(joueur);
        }

        @Override
        public boolean peut(UUID joueur, ClanAccess.Action droit) {
            return this.droits.getOrDefault(joueur, Set.of()).contains(droit);
        }

        @Override
        public String nom(UUID clan) {
            return "Essai";
        }

        @Override
        public long solde(UUID clan) {
            return this.banque.getOrDefault(clan, 0L);
        }

        @Override
        public boolean debiter(UUID clan, long montant, String motif, @Nullable UUID auteur) {
            if (this.solde(clan) < montant) {
                return false;
            }
            this.banque.merge(clan, -montant, Long::sum);
            return true;
        }

        @Override
        public void crediter(UUID clan, long montant, String motif, @Nullable UUID auteur) {
            this.banque.merge(clan, montant, Long::sum);
        }

        @Override
        public UUID groupe(MinecraftServer server, UUID joueur) {
            return this.groupes.get(this.clans.get(joueur));
        }

        @Override
        public void journal(UUID clan, String cle, String... args) {
            this.journaux.computeIfAbsent(clan, c -> new ArrayList<>()).add(cle);
        }

        @Override
        public java.util.Collection<UUID> membres(UUID clan) {
            return this.clans.entrySet().stream().filter(e -> e.getValue().equals(clan)).map(Map.Entry::getKey).toList();
        }

        @Nullable
        @Override
        public UUID chef(UUID clan) {
            return this.membres(clan).stream().filter(j -> this.peut(j, ClanAccess.Action.MANAGE)).findFirst().orElse(null);
        }
    }

    static final Clans CLANS = new Clans();
    private static int place, joueurs;

    final GameTestHelper h;
    public final ServerLevel level;
    final MinecraftServer server;
    public final ServerPlayer chef;
    final UUID clan = UUID.randomUUID();
    final List<Terrain> terrains = new ArrayList<>();

    public Essai(GameTestHelper h, long banque, Direction... sens) {
        this.h = h;
        this.level = h.getLevel();
        this.server = this.level.getServer();
        Systeme.fixer(Systeme.TERRAINS);
        PontClans.fixer(CLANS);
        for (Direction d : sens) {
            this.terrains.add(this.terrain(d));
        }
        this.chef = this.joueur(this.clan, ClanAccess.Action.values());
        CLANS.banque.put(this.clan, banque);
        Group g = GroupData.get(this.server).create("essai", "E" + Integer.toHexString(this.clan.hashCode()), 0x55AAFF, this.chef.getUUID());
        CLANS.groupes.put(this.clan, g.id());
    }

    private Terrain terrain(Direction sens) {
        int n = place++;
        BlockPos c = new BlockPos(4000 + n * 64, this.level.getMinBuildHeight() + 3, 4000);
        for (int x = (c.getX() - 32) >> 4; x <= (c.getX() + 32) >> 4; x++) {
            for (int z = (c.getZ() - 32) >> 4; z <= (c.getZ() + 32) >> 4; z++) {
                this.level.setChunkForced(x, z, true);
                this.level.getChunk(x, z);
            }
        }
        Terrain t = new Terrain("essai_" + n, c, sens);
        TerrainsDonnees d = TerrainsDonnees.get(this.server);
        UUID avant = d.clan(t.id());   // monde gardé d'un lancement précédent
        if (avant != null) {
            d.donner(avant, null);
        }
        for (BlockPos p : BlockPos.betweenClosed(c.offset(-20, -2, -20), c.offset(20, Composition.HAUT, 20))) {
            if (!this.level.getBlockState(p).isAir()) {   // et ses blocs
                this.level.setBlock(p, net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(), 2 | 16);
            }
        }
        for (BlockPos p : BlockPos.betweenClosed(c.offset(-32, -2, -32), c.offset(32, 130, 32))) {
            if (!this.level.getFluidState(p).isEmpty()) {   // monde d'essai naturel : un lac de lave voisin coulait dans le terrain
                this.level.setBlock(p, net.minecraft.world.level.block.Blocks.AIR.defaultBlockState(), 2 | 16);
            }
        }
        d.essais.put(t.id(), t);
        TerrainsVie.composer(this.server);
        ClaimsTerrains.retirer(this.level, t);
        return t;
    }

    ServerPlayer joueur(@Nullable UUID clan, ClanAccess.Action... droits) {
        // comme GameTestHelper.makeMockServerPlayerInLevel, avec un vrai canal (Forge en veut un)
        ServerPlayer p = new ServerPlayer(this.server, this.level, new com.mojang.authlib.GameProfile(UUID.randomUUID(), "essai" + joueurs++));
        net.minecraft.network.Connection c = new net.minecraft.network.Connection(net.minecraft.network.protocol.PacketFlow.SERVERBOUND);
        new io.netty.channel.embedded.EmbeddedChannel(c);
        this.server.getPlayerList().placeNewPlayer(c, p);
        p.setGameMode(GameType.SURVIVAL);
        p.getInventory().clearContent();
        if (clan != null) {
            CLANS.clans.put(p.getUUID(), clan);
            CLANS.droits.put(p.getUUID(), droits.length == 0 ? Set.of() : EnumSet.copyOf(List.of(droits)));
        }
        return p;
    }

    public Terrain t(int i) {
        return this.terrains.get(i);
    }

    BaseClan base() {
        return BaseClan.get(this.server, this.clan);
    }

    long solde() {
        return CLANS.solde(this.clan);
    }

    void ok(Reponse r) {
        vrai(r.ok(), "refusé : " + r.texte().getString());
    }

    void non(Reponse r) {
        vrai(!r.ok(), "accepté alors que c'est interdit : " + r.texte().getString());
    }

    /** Le clan a son premier terrain, et la maison 1. */
    void installe() {
        this.ok(TerrainsService.prendre(this.chef, this.t(0).id()));
    }

    /** Achète (un meuble à sa place, le reste au côté {@code ou}). */
    void achete(Article a, String ou) {
        this.ok(a.genre == Article.Genre.MEUBLE ? TerrainsService.meubler(this.chef, a, ou) : TerrainsService.acheter(this.chef, a, ou));
    }

    BlockState bloc(Terrain t, int x, int y, int z) {
        return this.level.getBlockState(t.monde(x, y, z));
    }

    void bloc(Terrain t, BlockPos local, Block voulu) {
        BlockState s = this.level.getBlockState(t.monde(local));
        vrai(s.is(voulu), "en " + local.toShortString() + " du terrain " + t.id() + " : " + s + " au lieu de " + voulu);
    }

    /** Chaque case du terrain est celle que demande la sauvegarde. */
    void commeLaSauvegarde(Terrain t) {
        vrai(!Travaux.enCours(t.id()), "travaux pas finis");
        Composition c = Composition.faire(this.level, t);
        vrai(c != null, "pas de dessin");
        for (int y = 0; y <= Composition.HAUT; y++) {
            for (int x = 0; x < Terrain.cote(); x++) {
                for (int z = 0; z < Terrain.cote(); z++) {
                    BlockState la = this.bloc(t, x, y, z), v = c.voulu(x, y, z, la);
                    vrai(la.getBlock() == v.getBlock() || la.isAir() && v.isAir(), x + " " + y + " " + z + " : " + la + " au lieu de " + v);
                }
            }
        }
    }

    /** Combien de ces objets en tout : joueur, meubles posés, réserve, sol. */
    int partout(Item o) {
        int n = 0;
        for (int i = 0; i < this.chef.getInventory().getContainerSize(); i++) {
            n += compte(this.chef.getInventory().getItem(i), o);
        }
        n += compte(this.chef.containerMenu.getCarried(), o);
        List<Meuble> l = new ArrayList<>(this.base().meubles.values());
        l.addAll(this.base().reserve);
        for (Meuble m : l) {
            for (ItemStack s : m.cases) {
                n += compte(s, o);
            }
        }
        for (Terrain t : this.terrains) {
            n += this.level.getEntitiesOfClass(net.minecraft.world.entity.item.ItemEntity.class, new net.minecraft.world.phys.AABB(t.centre()).inflate(30),
                e -> e.getItem().is(o)).stream().mapToInt(e -> e.getItem().getCount()).sum();
        }
        return n;
    }

    private static int compte(ItemStack s, Item o) {
        return s.is(o) ? s.getCount() : 0;
    }

    static void vrai(boolean b, String sinon) {
        if (!b) {
            throw new GameTestAssertException(sinon);
        }
    }

    static void egal(Object la, Object voulu, String quoi) {
        vrai(java.util.Objects.equals(la, voulu), quoi + " : " + la + " au lieu de " + voulu);
    }
}
