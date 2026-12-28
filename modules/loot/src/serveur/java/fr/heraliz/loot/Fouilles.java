package fr.heraliz.loot;

import fr.heraliz.noyau.api.Troncons;
import it.unimi.dsi.fastutil.longs.LongIterator;
import it.unimi.dsi.fastutil.longs.LongOpenHashSet;
import net.minecraft.core.BlockPos;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.world.level.block.state.BlockState;

/**
 * Conteneurs fouillés qui restent ouverts (28/12, demande du propriétaire) : ouvert à la première fouille, plein ou vide, refermé quand la rotation le
 * remplit de nouveau. Seulement ceux qui ont une version ouverte ({@link ConteneurBlock#ouvrable}). Rien n'est gardé dans un fichier : l'état est dans le
 * bloc, et un conteneur plein jamais fouillé doit être fermé. Un tronçon non chargé n'est jamais chargé pour ça : la fermeture attend qu'il le soit.
 */
final class Fouilles {
    /** Envoyé aux joueurs, sans prévenir les blocs voisins (rien ne tient à ce bloc). */
    private static final int DRAPEAUX = 2 | 16;
    private final LongOpenHashSet aFermer = new LongOpenHashSet();

    /** Le conteneur en k est plein et jamais fouillé. */
    void rempli(long k, String nom) {
        ConteneurBlock cb = ConteneurBlock.parNom(nom);
        if (cb != null && cb.ouvrable()) aFermer.add(k);
    }

    /** Un joueur vient de le fouiller. */
    void fouille(ServerLevel l, BlockPos pos, BlockState st) {
        if (!(st.getBlock() instanceof ConteneurBlock cb) || !cb.ouvrable()) return;
        aFermer.remove(pos.asLong());
        if (!st.getValue(ConteneurBlock.FOUILLE)) l.setBlock(pos, st.setValue(ConteneurBlock.FOUILLE, true), DRAPEAUX);
    }

    /** Une fois par seconde : referme ceux dont le tronçon est chargé ; sort tout de suite s'il n'y a rien. */
    void tick(ServerLevel l) {
        if (aFermer.isEmpty()) return;
        LongIterator it = aFermer.iterator();
        while (it.hasNext()) {
            BlockPos pos = BlockPos.of(it.nextLong());
            BlockState st = Troncons.etat(l, pos);
            if (st == null) continue;
            it.remove();
            if (st.getBlock() instanceof ConteneurBlock && st.getValue(ConteneurBlock.FOUILLE)) l.setBlock(pos, st.setValue(ConteneurBlock.FOUILLE, false), DRAPEAUX);
        }
    }
}
