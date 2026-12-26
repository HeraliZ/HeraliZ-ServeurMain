package fr.heraliz.evenements.client.cargo;

import fr.heraliz.evenements.HeralizEvenements;
import org.lwjgl.system.MemoryUtil;

import java.io.IOException;
import java.nio.ByteBuffer;

/**
 * Ce qu'on voit de chaque endroit du bord ({@code cargo/vues.bin}, écrit par {@code outils/cargo/vues.py}) : le navire est coupé en cases de deux blocs ; chaque case où l'oeil d'un joueur peut
 * être a sa liste de paquets de faces visibles, portes et baies ouvertes comprises. Rien derrière une cloison. Calculée d'avance : ici, une lecture.
 */
final class VuesCargo {
    private final float x, y, z, taille;
    private final int nx, ny, nz, octets;
    private final byte[] listes;
    private final short[] cases;

    private VuesCargo(ByteBuffer b, int paquets) throws IOException {
        if (b.getInt() != 0x31565A48) throw new IOException("pas une table HZV1");
        x = b.getFloat();
        y = b.getFloat();
        z = b.getFloat();
        taille = b.getFloat();
        nx = b.getInt();
        ny = b.getInt();
        nz = b.getInt();
        if (b.getInt() != paquets) throw new IOException("table d'un autre navire");
        octets = (paquets + 7) / 8;
        listes = new byte[b.getInt() * octets];
        b.get(listes);
        cases = new short[nx * ny * nz];
        for (int i = 0; i < cases.length; i++) cases[i] = b.getShort();
    }

    /** La table, ou null (illisible, ou faite pour un autre dessin) : tout se décide alors d'après les distances. */
    static VuesCargo lire(int paquets) {
        ByteBuffer b = null;
        try {
            b = ModeleCargo.fichier("vues.bin");
            return new VuesCargo(b, paquets);
        } catch (IOException | RuntimeException e) {
            HeralizEvenements.LOG.warn("[cargo] table des vues inutilisable : le navire se dessine en entier", e);
            return null;
        } finally {
            if (b != null) MemoryUtil.memFree(b);
        }
    }

    /** Numéro de la liste de cette place (repère du navire), ou -1. */
    int liste(double px, double py, double pz) {
        int i = (int) Math.floor((px - x) / taille), j = (int) Math.floor((py - y) / taille), k = (int) Math.floor((pz - z) / taille);
        return i < 0 || j < 0 || k < 0 || i >= nx || j >= ny || k >= nz ? -1 : cases[(k * ny + j) * nx + i];
    }

    /** Ce paquet est-il dans cette liste ? */
    boolean vu(int liste, int paquet) {
        return (listes[liste * octets + (paquet >> 3)] >> (paquet & 7) & 1) != 0;
    }
}
