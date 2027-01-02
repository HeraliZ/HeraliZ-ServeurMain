package fr.heraliz.crac.terrains;

import fr.heraliz.crac.Crac;
import fr.heraliz.crac.group.Group;
import fr.heraliz.crac.heraliz.BasesClans;
import fr.heraliz.crac.heraliz.ClanAccess;
import java.util.UUID;
import net.minecraft.server.MinecraftServer;
import org.jetbrains.annotations.Nullable;

/**
 * Ce que les terrains demandent aux clans : le clan d'un joueur, ses droits et la banque. En jeu : HeraliZ Clans
 * ({@link Vrai}) ; les essais automatiques branchent leurs propres clans ({@link #fixer}).
 */
public interface PontClans {
    @Nullable
    UUID clanDe(UUID joueur);

    /** Membre de ce clan avec ce droit (le chef : toujours). */
    boolean peut(UUID joueur, ClanAccess.Action droit);

    String nom(UUID clan);

    long solde(UUID clan);

    /** Faux : rien n'est débité. */
    boolean debiter(UUID clan, long montant, String motif, @Nullable UUID auteur);

    void crediter(UUID clan, long montant, String motif, @Nullable UUID auteur);

    /** Le groupe CRac du clan de ce joueur, créé s'il le faut. */
    @Nullable
    UUID groupe(MinecraftServer server, UUID joueur);

    void journal(UUID clan, String cle, String... args);

    /** Les membres du clan, chef compris. */
    java.util.Collection<UUID> membres(UUID clan);

    @Nullable
    UUID chef(UUID clan);

    static PontClans get() {
        return Actuel.pont;
    }

    static void fixer(@Nullable PontClans p) {
        Actuel.pont = p == null ? new Vrai() : p;
    }

    final class Actuel {
        private static volatile PontClans pont = new Vrai();

        private Actuel() {
        }
    }

    final class Vrai implements PontClans {
        @Nullable
        @Override
        public UUID clanDe(UUID joueur) {
            if (!BasesClans.actif()) {
                return null;
            }
            try {
                return fr.heralisz.clans.api.ClansApi.clanDe(joueur).orElse(null);
            } catch (LinkageError | RuntimeException e) {
                return null;
            }
        }

        @Override
        public boolean peut(UUID joueur, ClanAccess.Action droit) {
            return BasesClans.aLeDroit(joueur, droit);
        }

        @Override
        public String nom(UUID clan) {
            try {
                return fr.heralisz.clans.api.ClansApi.infos(clan).map(fr.heralisz.clans.api.ClanInfo::nom).orElse("?");
            } catch (LinkageError | RuntimeException e) {
                return "?";
            }
        }

        @Override
        public long solde(UUID clan) {
            try {
                return fr.heralisz.clans.api.ClansApi.soldeBanque(clan);
            } catch (LinkageError | RuntimeException e) {
                return 0;
            }
        }

        @Override
        public boolean debiter(UUID clan, long montant, String motif, @Nullable UUID auteur) {
            try {
                return fr.heralisz.clans.api.ClansApi.debiterBanque(clan, montant, motif, auteur);
            } catch (LinkageError | RuntimeException e) {
                Crac.LOGGER.error("[CRac terrains] banque du clan {} : débit de {} impossible", clan, montant, e);
                return false;
            }
        }

        @Override
        public void crediter(UUID clan, long montant, String motif, @Nullable UUID auteur) {
            try {
                long recu = fr.heralisz.clans.api.ClansApi.crediterBanque(clan, montant, motif, auteur);
                if (recu < montant) {
                    Crac.LOGGER.warn("[CRac terrains] banque du clan {} : {} hérals rendus sur {} (plafond)", clan, recu, montant);
                }
            } catch (LinkageError | RuntimeException e) {
                Crac.LOGGER.error("[CRac terrains] banque du clan {} : {} hérals à rendre ({}), impossible", clan, montant, motif, e);
            }
        }

        @Nullable
        @Override
        public UUID groupe(MinecraftServer server, UUID joueur) {
            Group g = BasesClans.groupe(server, joueur);
            return g == null ? null : g.id();
        }

        @Override
        public void journal(UUID clan, String cle, String... args) {
            fr.heraliz.crac.heraliz.JournalClan.clan(clan, cle, args);
        }

        @Override
        public java.util.Collection<UUID> membres(UUID clan) {
            try {
                return fr.heralisz.clans.api.ClansApi.infos(clan).map(i -> i.membres().keySet()).orElse(java.util.Set.of());
            } catch (LinkageError | RuntimeException e) {
                return java.util.Set.of();
            }
        }

        @Nullable
        @Override
        public UUID chef(UUID clan) {
            try {
                return fr.heralisz.clans.api.ClansApi.infos(clan).map(fr.heralisz.clans.api.ClanInfo::chef).orElse(null);
            } catch (LinkageError | RuntimeException e) {
                return null;
            }
        }
    }
}
