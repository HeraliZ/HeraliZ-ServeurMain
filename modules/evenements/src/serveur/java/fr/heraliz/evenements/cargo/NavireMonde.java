package fr.heraliz.evenements.cargo;

import fr.heraliz.evenements.HeralizEvenements;
import fr.heraliz.noyau.api.Troncons;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.server.level.TicketType;
import net.minecraft.world.level.ChunkPos;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.chunk.LevelChunk;
import net.minecraft.world.level.material.Fluids;

import javax.annotation.Nullable;
import java.util.Arrays;
import java.util.Comparator;

/**
 * Le corps du cargo dans le monde, le temps de l'escale. Posé dans la mémoire du serveur seulement, un tronçon par tick ; retiré de même (ou d'un coup à l'arrêt du serveur).
 * <ul>
 * <li><b>Jamais sur le disque</b> : ses tronçons sont réservés avant la première case ({@link TronconsReserves}) et tenus chargés ; ils ne sont libérés qu'une fois la mer remise et
 * recontrôlée. Un plantage, une coupure ou un arrêt brutal pendant l'escale : les fichiers n'ont jamais vu le navire.</li>
 * <li><b>Rien d'autre que la mer</b> : posé seulement si TOUTE la boîte du navire (112 × 34 × 20 cases) est de l'eau sous le niveau de la mer et de l'air au-dessus ; au retrait, chaque case
 * de cette boîte redevient exactement cela (coffres du butin compris).</li>
 * </ul>
 */
final class NavireMonde {
    private static final TicketType<ChunkPos> TICKET = TicketType.create("heraliz_cargo", Comparator.comparingLong(ChunkPos::toLong));
    /** Rayon des tickets : 2, les tronçons du navire font vivre leurs entités (gardes, objets) même sans joueur tout près. */
    private static final int RAYON = 2;

    final ServerLevel niveau;
    final CargoAncre ancre;
    private final Coque coque;
    /** Tronçons du navire, et la boîte du monde (bornes comprises). */
    final long[] troncons;
    private final int x0, z0, x1, z1, y0, y1;
    private boolean tickets, reserve;
    private int avance;
    private boolean pose;

    NavireMonde(ServerLevel niveau, CargoAncre ancre, Coque coque) {
        this.niveau = niveau;
        this.ancre = ancre;
        this.coque = coque;
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        Coque.versMonde(ancre, coque.ox, coque.oy, coque.oz, m);
        int ax = m.getX(), az = m.getZ();
        Coque.versMonde(ancre, coque.ox + coque.nx - 1, coque.oy, coque.oz + coque.nz - 1, m);
        x0 = Math.min(ax, m.getX());
        x1 = Math.max(ax, m.getX());
        z0 = Math.min(az, m.getZ());
        z1 = Math.max(az, m.getZ());
        y0 = Coque.NIVEAU + coque.oy;
        y1 = y0 + coque.ny - 1;
        int cx0 = x0 >> 4, cx1 = x1 >> 4, cz0 = z0 >> 4, cz1 = z1 >> 4;
        troncons = new long[(cx1 - cx0 + 1) * (cz1 - cz0 + 1)];
        int n = 0;
        for (int cx = cx0; cx <= cx1; cx++) for (int cz = cz0; cz <= cz1; cz++) troncons[n++] = ChunkPos.asLong(cx, cz);
    }

    boolean contient(int x, int z) {
        return x >= x0 && x <= x1 && z >= z0 && z <= z1;
    }

    // ------------------------------------------------------------------ tronçons
    void demander() {
        if (tickets) return;
        tickets = true;
        for (long t : troncons) {
            ChunkPos p = new ChunkPos(t);
            niveau.getChunkSource().addRegionTicket(TICKET, p, RAYON, p);
        }
    }

    private void lacher() {
        if (!tickets) return;
        tickets = false;
        for (long t : troncons) {
            ChunkPos p = new ChunkPos(t);
            niveau.getChunkSource().removeRegionTicket(TICKET, p, RAYON, p);
        }
    }

    /** Tous ses tronçons (et leurs voisins : la lumière en a besoin) sont complets ; ne charge rien, n'attend rien. */
    boolean prets() {
        return Troncons.zone(niveau, x0 - 16, z0 - 16, x1 + 16, z1 + 16);
    }

    private static BlockState mer(int y) {
        return y < Coque.NIVEAU ? Blocks.WATER.defaultBlockState() : Blocks.AIR.defaultBlockState();
    }

    private static boolean libre(BlockState s, int y) {
        return y < Coque.NIVEAU ? s.is(Blocks.WATER) && s.getFluidState().isSourceOfType(Fluids.WATER) : s.isAir();
    }

    /** Ce qui empêche de poser le navire ici (une case qui n'est ni la mer ni l'air), ou null. */
    @Nullable
    String obstacle() {
        if (!TronconsReserves.enPlace(niveau)) return "garde des enregistrements absente";
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        for (long t : troncons) {
            LevelChunk c = Troncons.pret(niveau, ChunkPos.getX(t), ChunkPos.getZ(t));
            if (c == null) return "troncon pas pret";
            int bx = Math.max(x0, c.getPos().getMinBlockX()), ex = Math.min(x1, c.getPos().getMaxBlockX()), bz = Math.max(z0, c.getPos().getMinBlockZ()), ez = Math.min(z1, c.getPos().getMaxBlockZ());
            for (int y = y0; y <= y1; y++) {
                for (int z = bz; z <= ez; z++) {
                    for (int x = bx; x <= ex; x++) {
                        if (!libre(c.getBlockState(m.set(x, y, z)), y)) return c.getBlockState(m) + " en " + m.toShortString();
                    }
                }
            }
        }
        return null;
    }

    // ------------------------------------------------------------------ pose
    /** Réserve les tronçons, puis pose le navire dans un tronçon ; vrai quand tout est posé. */
    boolean poser() {
        if (!reserve) {
            TronconsReserves.reserver(niveau, troncons);
            reserve = true;
            CargoAncre.actif = ancre;
            avance = 0;
        }
        if (avance < troncons.length) {
            LevelChunk c = Troncons.pret(niveau, ChunkPos.getX(troncons[avance]), ChunkPos.getZ(troncons[avance]));
            if (c == null) return false;                              // tenu par un ticket : revient au tick suivant
            poser(c);
            avance++;
        }
        pose = avance >= troncons.length;
        return pose;
    }

    boolean pose() {
        return pose;
    }

    private void poser(LevelChunk c) {
        CargoBlock bloc = CargoMod.COQUE.get();
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        int bx = Math.max(x0, c.getPos().getMinBlockX()), ex = Math.min(x1, c.getPos().getMaxBlockX()), bz = Math.max(z0, c.getPos().getMinBlockZ()), ez = Math.min(z1, c.getPos().getMaxBlockZ());
        for (int y = y0; y <= y1; y++) {
            int ly = y - Coque.NIVEAU;
            for (int z = bz; z <= ez; z++) {
                for (int x = bx; x <= ex; x++) {
                    int lx = Coque.localX(ancre, x, z), lz = Coque.localZ(ancre, x, z), quoi = coque.contenu(lx, ly, lz);
                    if (quoi == Coque.RIEN) continue;
                    m.set(x, y, z);
                    if (quoi == Coque.SEC) {
                        if (ly < 0) changer(c, m, Blocks.AIR.defaultBlockState());
                    } else {
                        changer(c, m, bloc.etat(coque.etat(lx, ly, lz)));
                    }
                }
            }
        }
    }

    /** Change la case en mémoire, sans prévenir les voisins (aucune eau ne se met à couler), et l'envoie aux joueurs proches. */
    private void changer(LevelChunk c, BlockPos.MutableBlockPos m, BlockState s) {
        if (c.setBlockState(m, s, false) != null) niveau.getChunkSource().blockChanged(m);
    }

    // ------------------------------------------------------------------ retrait
    /** Remet la mer dans un tronçon ; vrai quand tout est remis. */
    boolean retirer() {
        pose = false;
        if (avance > 0) {
            avance--;
            LevelChunk c = Troncons.pret(niveau, ChunkPos.getX(troncons[avance]), ChunkPos.getZ(troncons[avance]));
            if (c != null) remettre(c);
        }
        return avance == 0;
    }

    /** Remet la mer partout, tout de suite (arrêt du serveur, annulation). */
    void retirerTout() {
        while (!retirer()) {
            // tronçon suivant
        }
    }

    private int remettre(LevelChunk c) {
        BlockPos.MutableBlockPos m = new BlockPos.MutableBlockPos();
        int n = 0;
        int bx = Math.max(x0, c.getPos().getMinBlockX()), ex = Math.min(x1, c.getPos().getMaxBlockX()), bz = Math.max(z0, c.getPos().getMinBlockZ()), ez = Math.min(z1, c.getPos().getMaxBlockZ());
        for (int y = y1; y >= y0; y--) {                              // de haut en bas : les coffres avant le pont qui les porte
            for (int z = bz; z <= ez; z++) {
                for (int x = bx; x <= ex; x++) {
                    BlockState s = c.getBlockState(m.set(x, y, z));
                    if (libre(s, y)) continue;
                    if (s.hasBlockEntity()) c.removeBlockEntity(m);
                    changer(c, m, mer(y));
                    n++;
                }
            }
        }
        return n;
    }

    /**
     * Dernière étape, après que la lumière s'est refaite : contrôle case par case que la mer est revenue, puis libère les tronçons (enregistrés de nouveau comme avant : la mer d'origine).
     * -> cases différentes de la mer (0 attendu ; sinon remises et recontrôlées, les tronçons restent réservés).
     */
    int liberer() {
        int faux = 0;
        for (long t : troncons) {
            LevelChunk c = Troncons.pret(niveau, ChunkPos.getX(t), ChunkPos.getZ(t));
            if (c != null) faux += remettre(c);
        }
        if (faux > 0) {
            HeralizEvenements.LOG.warn("[cargo] {} case(s) du mouillage n'etaient pas de la mer : remises, nouveau controle", faux);
            return faux;
        }
        if (CargoAncre.actif == ancre) CargoAncre.actif = null;
        if (reserve) HeralizEvenements.LOG.info("[cargo] mouillage rendu : 0 case differente de la mer, {} enregistrement(s) de troncon refuse(s) pendant l'escale", TronconsReserves.refus);
        TronconsReserves.liberer();
        reserve = false;
        lacher();
        return 0;
    }

    /**
     * Arrêt du serveur pendant l'escale : la mer est remise en mémoire, et les tronçons restent réservés jusqu'au bout (rien n'est enregistré : les fichiers sont ceux d'avant l'escale).
     */
    void arret() {
        retirerTout();
        if (CargoAncre.actif == ancre) CargoAncre.actif = null;
    }

    @Override
    public String toString() {
        return "navire " + ancre + ", " + troncons.length + " troncons, " + Arrays.stream(troncons).limit(1).mapToObj(t -> new ChunkPos(t).toString()).findFirst().orElse("");
    }
}
