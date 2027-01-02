package fr.heraliz.crac.terrains;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;
import net.minecraft.core.BlockPos;
import net.minecraft.network.chat.Component;
import net.minecraft.server.MinecraftServer;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.Container;
import net.minecraft.world.SimpleMenuProvider;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.item.ItemStack;
import net.minecraftforge.network.NetworkHooks;
import org.jetbrains.annotations.NotNull;
import org.jetbrains.annotations.Nullable;

/**
 * Meubles ouverts par les joueurs. Le contenu d'un meuble ouvert est celui de la sauvegarde, sans copie : plusieurs joueurs
 * voient le même. À la fermeture, si quelque chose a bougé, la base puis le joueur sont écrits sur le disque. Un meuble
 * repris, agrandi, vendu ou dont la base change est d'abord fermé chez tout le monde.
 */
final class Stockages {
    private static final Map<Meuble, Ouvert> OUVERTS = new HashMap<>();

    private Stockages() {
    }

    static void ouvrir(ServerPlayer p, UUID clan, BaseClan base, String place, Meuble m, BlockPos ou) {
        boolean sansGros = PrixTerrains.get().grosEnEtagereSeulement;
        Ouvert o = OUVERTS.get(m);
        if (o == null) {
            o = new Ouvert(p.server, clan, base, place, m, ou);
            OUVERTS.put(m, o);
        }
        Ouvert vue = o;
        NetworkHooks.openScreen(p, new SimpleMenuProvider((id, inv, j) -> new MeubleMenu(id, inv, vue, m.article, sansGros), nom(m)), buf -> {
            buf.writeVarInt(m.article.ordinal());
            buf.writeBoolean(sansGros);
        });
    }

    private static Component nom(Meuble m) {
        return TerrainsService.nom(m.article);
    }

    /** Ferme ce meuble chez tous ceux qui le regardent (l'objet tenu au curseur revient dans leur inventaire). */
    static void fermer(Meuble m) {
        Ouvert o = OUVERTS.get(m);
        if (o != null) {
            for (ServerPlayer p : List.copyOf(o.joueurs)) {
                p.closeContainer();
            }
            OUVERTS.remove(m);
        }
    }

    static void fermerTous(BaseClan base) {
        for (Ouvert o : new ArrayList<>(OUVERTS.values())) {
            if (o.base == base) {
                fermer(o.meuble);
            }
        }
    }

    /** Un bâtiment vient de se refermer : ses meubles se ferment tout de suite chez qui n'y a pas droit. */
    static void verifier(BaseClan base) {
        for (Ouvert o : new ArrayList<>(OUVERTS.values())) {
            if (o.base == base) {
                for (ServerPlayer p : List.copyOf(o.joueurs)) {
                    if (!o.stillValid(p)) {
                        p.closeContainer();
                    }
                }
            }
        }
    }

    /** Arrêt du serveur : Minecraft a déjà fermé les écrans et écrit les joueurs. */
    static void oublier() {
        OUVERTS.clear();
    }

    static final class Ouvert implements Container {
        private final MinecraftServer server;
        private final UUID clan;
        private final BaseClan base;
        private final String place;
        private final Meuble meuble;
        private final BlockPos ou;
        private final List<ServerPlayer> joueurs = new ArrayList<>();
        private boolean change;

        Ouvert(MinecraftServer server, UUID clan, BaseClan base, String place, Meuble meuble, BlockPos ou) {
            this.server = server;
            this.clan = clan;
            this.base = base;
            this.place = place;
            this.meuble = meuble;
            this.ou = ou;
        }

        @Override
        public int getContainerSize() {
            return this.meuble.cases.length;
        }

        @Override
        public boolean isEmpty() {
            return this.meuble.vide();
        }

        @NotNull
        @Override
        public ItemStack getItem(int i) {
            return this.meuble.objet(i);
        }

        @NotNull
        @Override
        public ItemStack removeItem(int i, int n) {
            ItemStack s = this.meuble.objet(i);
            if (s.isEmpty() || n <= 0) {
                return ItemStack.EMPTY;
            }
            ItemStack r = s.split(n);
            if (s.isEmpty()) {
                this.meuble.cases[i] = ItemStack.EMPTY;
            }
            this.setChanged();
            return r;
        }

        @NotNull
        @Override
        public ItemStack removeItemNoUpdate(int i) {
            ItemStack s = this.meuble.objet(i);
            if (!s.isEmpty()) {
                this.meuble.cases[i] = ItemStack.EMPTY;
                this.setChanged();
            }
            return s;
        }

        @Override
        public void setItem(int i, @NotNull ItemStack s) {
            if (i < 0 || i >= this.meuble.cases.length) {
                throw new IndexOutOfBoundsException("case " + i);   // jamais un objet perdu en silence
            }
            this.meuble.cases[i] = s;
            this.setChanged();
        }

        @Override
        public void setChanged() {
            this.change = true;
            this.base.setDirty();
        }

        /** Le meuble est toujours là, le joueur aussi, et il a toujours le droit. */
        @Override
        public boolean stillValid(@NotNull Player p) {
            return this.base.meubles.get(this.place) == this.meuble && p.isAlive()
                && p.distanceToSqr(this.ou.getX() + 0.5, this.ou.getY() + 0.5, this.ou.getZ() + 0.5) <= 64
                && p instanceof ServerPlayer sp && (TerrainsAcces.coffres(sp, this.clan) || RaidsTerrain.pille(sp, this.clan, this.base, this.place, this.meuble));
        }

        @Override
        public void startOpen(@NotNull Player p) {
            if (p instanceof ServerPlayer sp && !this.joueurs.contains(sp)) {
                this.joueurs.add(sp);
            }
        }

        @Override
        public void stopOpen(@NotNull Player p) {
            this.joueurs.remove(p);
            if (this.change && p instanceof ServerPlayer sp) {
                this.change = false;
                this.base.ecrireMaintenant(this.server, this.clan);
                // les autres qui regardent encore ont pu échanger eux aussi : tous écrits d'un même coup
                Joueurs.ecrire(sp);
                this.joueurs.forEach(Joueurs::ecrire);
            }
            if (this.joueurs.isEmpty()) {
                OUVERTS.remove(this.meuble, this);
            }
        }

        @Override
        public void clearContent() {
            // jamais vidé d'un coup
        }
    }

    /** Le meuble regardé par ce joueur (essais). */
    @Nullable
    static Meuble regarde(ServerPlayer p) {
        for (Ouvert o : OUVERTS.values()) {
            if (o.joueurs.contains(p)) {
                return o.meuble;
            }
        }
        return null;
    }
}
