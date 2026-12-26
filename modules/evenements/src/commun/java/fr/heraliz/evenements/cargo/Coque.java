package fr.heraliz.evenements.cargo;

import fr.heraliz.evenements.HeralizEvenements;
import net.minecraft.core.BlockPos;
import net.minecraft.world.phys.shapes.BooleanOp;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.io.DataInputStream;
import java.io.IOException;
import java.io.InputStream;
import java.util.zip.GZIPInputStream;

/**
 * Le corps du cargo : pour chaque case du navire, sa forme solide exacte (au seizième de bloc), écrite par le même programme que son dessin
 * ({@code outils/cargo/grille.py} : {@code heraliz_evenements/cargo/coque.bin}). Les blocs du navire ({@link CargoBlock}) n'ont que quelques états : leur forme vient d'ici, d'après leur
 * place. Lu une fois, au premier cargo.
 * <p>Repère du navire, en cases entières : x vers l'avant, y vers le haut (0 = la case juste au-dessus de la mer), z vers tribord.
 */
public final class Coque {
    /** Hauteur du monde de la case y = 0 du navire (niveau de la mer). */
    public static final int NIVEAU = 63;
    /** Contenu d'une case : rien (la mer ou l'air reste), air au sec (dans la coque), sinon 2 + numéro de forme. */
    public static final int RIEN = 0, SEC = 1;
    /** Drapeaux d'une case ; bits 4 et 5 : lumière d'une lampe du bord (0 à 3). */
    public static final int EAU = 1, ECHELLE = 2, OPAQUE = 4;

    public final int nx, ny, nz, ox, oy, oz;
    private final short[] cases;
    private final byte[] etats;
    /** Par forme, ses boîtes en seizièmes de bloc : x0, y0, z0, x1, y1, z1… (repère du navire). */
    private final byte[][] boites;
    private final VoxelShape[][] formes = new VoxelShape[4][];

    private static Coque unique;
    private static boolean cherche;

    /** La coque, ou null si son fichier est illisible (l'événement refuse alors de partir). */
    public static synchronized Coque get() {
        if (!cherche) {
            cherche = true;
            try (InputStream in = Coque.class.getResourceAsStream("/heraliz_evenements/cargo/coque.bin")) {
                if (in == null) throw new IOException("coque.bin absent du jar");
                unique = new Coque(new DataInputStream(new GZIPInputStream(in, 1 << 16)));
            } catch (IOException | RuntimeException e) {
                HeralizEvenements.LOG.error("[cargo] coque illisible : pas de cargo", e);
            }
        }
        return unique;
    }

    private Coque(DataInputStream d) throws IOException {
        if (d.readInt() != 0x485A4331) throw new IOException("pas un fichier HZC1");
        nx = d.readShort();
        ny = d.readShort();
        nz = d.readShort();
        ox = d.readShort();
        oy = d.readShort();
        oz = d.readShort();
        boites = new byte[d.readInt()][];
        for (int i = 0; i < boites.length; i++) {
            boites[i] = new byte[d.readUnsignedByte() * 6];
            d.readFully(boites[i]);
        }
        cases = new short[nx * ny * nz];
        for (int i = 0; i < cases.length; i++) cases[i] = d.readShort();
        etats = new byte[cases.length];
        d.readFully(etats);
    }

    /** Rang de la case, ou -1 hors du navire. */
    private int rang(int x, int y, int z) {
        int i = x - ox, j = y - oy, k = z - oz;
        return i < 0 || j < 0 || k < 0 || i >= nx || j >= ny || k >= nz ? -1 : (j * nz + k) * nx + i;
    }

    public int contenu(int x, int y, int z) {
        int r = rang(x, y, z);
        return r < 0 ? RIEN : cases[r];
    }

    public int etat(int x, int y, int z) {
        int r = rang(x, y, z);
        return r < 0 ? 0 : etats[r];
    }

    /** Boîtes solides de la case, en seizièmes de bloc ; null : rien de solide. */
    byte[] boites(int x, int y, int z) {
        int c = contenu(x, y, z);
        return c < 2 ? null : boites[c - 2];
    }

    /** Forme de la case pour un navire au cap donné (quarts de tour). */
    VoxelShape forme(int x, int y, int z, int quart) {
        int c = contenu(x, y, z);
        if (c < 2) return Shapes.empty();
        VoxelShape[] f = formes[quart];
        if (f == null) formes[quart] = f = new VoxelShape[boites.length];
        VoxelShape s = f[c - 2];
        if (s == null) f[c - 2] = s = batir(boites[c - 2], quart);
        return s;
    }

    private static VoxelShape batir(byte[] b, int quart) {
        VoxelShape s = Shapes.empty();
        for (int i = 0; i < b.length; i += 6) {
            double x0 = b[i] / 16.0, y0 = b[i + 1] / 16.0, z0 = b[i + 2] / 16.0, x1 = b[i + 3] / 16.0, y1 = b[i + 4] / 16.0, z1 = b[i + 5] / 16.0;
            VoxelShape p = switch (quart) {
                case 1 -> Shapes.box(1 - z1, y0, x0, 1 - z0, y1, x1);
                case 2 -> Shapes.box(1 - x1, y0, 1 - z1, 1 - x0, y1, 1 - z0);
                case 3 -> Shapes.box(z0, y0, 1 - x1, z1, y1, 1 - x0);
                default -> Shapes.box(x0, y0, z0, x1, y1, z1);
            };
            s = Shapes.joinUnoptimized(s, p, BooleanOp.OR);
        }
        return s.optimize();
    }

    // ------------------------------------------------------------------ cases du navire et cases du monde (navire à l'ancre a)
    public static BlockPos.MutableBlockPos versMonde(CargoAncre a, int x, int y, int z, BlockPos.MutableBlockPos m) {
        return switch (a.quart()) {
            case 1 -> m.set(a.x() - z - 1, NIVEAU + y, a.z() + x);
            case 2 -> m.set(a.x() - x - 1, NIVEAU + y, a.z() - z - 1);
            case 3 -> m.set(a.x() + z, NIVEAU + y, a.z() - x - 1);
            default -> m.set(a.x() + x, NIVEAU + y, a.z() + z);
        };
    }

    public static int localX(CargoAncre a, int wx, int wz) {
        return switch (a.quart()) {
            case 1 -> wz - a.z();
            case 2 -> a.x() - wx - 1;
            case 3 -> a.z() - wz - 1;
            default -> wx - a.x();
        };
    }

    public static int localZ(CargoAncre a, int wx, int wz) {
        return switch (a.quart()) {
            case 1 -> a.x() - wx - 1;
            case 2 -> a.z() - wz - 1;
            case 3 -> wx - a.x();
            default -> wz - a.z();
        };
    }
}
