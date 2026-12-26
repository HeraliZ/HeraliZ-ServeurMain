package fr.heraliz.recolte.client.arbres;

import fr.heraliz.decors.bloc.Arbre;
import fr.heraliz.recolte.arbres.Troncs;
import net.minecraft.client.Minecraft;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;

import javax.annotation.Nullable;

/**
 * Le bois que l'on voit, là où le tronc n'arrête pas le viseur du jeu (24/12) : un jeune bouleau penché sort de son premier bloc, le seul
 * qui soit solide, et le viser à hauteur d'yeux frappait dans le vide. La hache porte sur le bois dessiné : les faces des modèles, sans le
 * feuillage. Un modèle déborde de sa case : le bois visé est souvent dessiné par une case voisine, dans un bloc vide. Cherché seulement au
 * moment d'un coup de hache (ou clic maintenu), quand le viseur n'est pas déjà sur un bloc de tronc.
 */
public final class BoisVu {
    /** Hauteur au-dessus du pied (blocs) où l'on frappe encore le tronc ; plus haut, ce sont des branches. */
    private static final double HAUT = 3.0;
    /** De combien un modèle d'arbre dépasse au plus de sa case (blocs). */
    private static final double DEBORD = 1.1;
    /** Entiers par sommet dans un modèle cuit de Minecraft. */
    private static final int PAS = 8;
    private static final RandomSource ALEA = RandomSource.create();

    private BoisVu() {
    }

    /** Le bloc de tronc de l'arbre dont ce regard touche le bois à moins de {@code loin} blocs, s'il est lui-même à portée ; null sinon. */
    @Nullable
    public static BlockPos tronc(BlockGetter l, Vec3 oeil, Vec3 regard, double loin) {
        BlockPos trouve = null;
        double pres = loin;
        AABB b = new AABB(oeil, oeil.add(regard.scale(loin))).inflate(DEBORD);
        for (BlockPos p : BlockPos.betweenClosed(Mth.floor(b.minX), Mth.floor(b.minY), Mth.floor(b.minZ), Mth.floor(b.maxX), Mth.floor(b.maxY), Mth.floor(b.maxZ))) {
            BlockState s = l.getBlockState(p);
            if (!(s.getBlock() instanceof Arbre a) || !Troncs.abattable(a)) {
                continue;
            }
            double t = touche(s, oeil.subtract(p.getX(), p.getY(), p.getZ()), regard, pres);
            if (t < 0.0) {
                continue;
            }
            BlockPos pied = Arbre.pied(s, p);
            BlockPos q = oeil.y + regard.y * t - pied.getY() > HAUT ? null : plusProche(l, a, s.getValue(Arbre.FACING), pied, oeil);
            if (q != null) {
                pres = t;   // le premier bois sur le regard, si deux arbres se touchent
                trouve = q;
            }
        }
        return trouve;
    }

    /** Le bloc de tronc solide le plus près de l'œil, à portée d'un coup (le serveur la vérifie sur ce bloc). */
    @Nullable
    private static BlockPos plusProche(BlockGetter l, Arbre a, Direction sens, BlockPos pied, Vec3 oeil) {
        BlockPos trouve = null;
        double pres = Troncs.PORTEE * Troncs.PORTEE;
        for (int k = 0; k < a.forme().troncs(); k++) {
            BlockPos q = a.place(pied, sens, k);
            BlockState s = l.getBlockState(q);
            VoxelShape v = s == a.etat(sens, k) ? s.getCollisionShape(l, q) : null;
            if (v == null || v.isEmpty()) {
                continue;
            }
            AABB b = v.bounds().move(q);
            double x = ecart(oeil.x, b.minX, b.maxX), y = ecart(oeil.y, b.minY, b.maxY), z = ecart(oeil.z, b.minZ, b.maxZ), d = x * x + y * y + z * z;
            if (d <= pres) {
                pres = d;
                trouve = q;
            }
        }
        return trouve;
    }

    private static double ecart(double v, double bas, double haut) {
        return Math.max(0.0, Math.max(bas - v, v - haut));
    }

    /** Distance où ce regard (depuis {@code o}, dans le repère du bloc) touche le bois de ce morceau d'arbre, {@code loin} au plus ; négatif : jamais. */
    private static double touche(BlockState s, Vec3 o, Vec3 d, double loin) {
        double pres = -1.0;
        ALEA.setSeed(42L);
        for (BakedQuad q : Minecraft.getInstance().getBlockRenderer().getBlockModel(s).getQuads(s, null, ALEA)) {
            int[] v = q.getVertices();
            if (q.isTinted() || v.length < 4 * PAS) {
                continue;
            }
            for (int k = 1; k <= 2; k++) {
                double t = triangle(v, 0, k, k + 1, o, d);
                if (t >= 0.0 && t <= (pres < 0.0 ? loin : pres)) {
                    pres = t;
                }
            }
        }
        return pres;
    }

    /** Distance où une droite rencontre un triangle, d'un côté ou de l'autre (Möller et Trumbore) ; négatif : jamais. */
    private static double triangle(int[] v, int a, int b, int c, Vec3 o, Vec3 d) {
        double ax = lire(v, a, 0), ay = lire(v, a, 1), az = lire(v, a, 2);
        double ux = lire(v, b, 0) - ax, uy = lire(v, b, 1) - ay, uz = lire(v, b, 2) - az;
        double wx = lire(v, c, 0) - ax, wy = lire(v, c, 1) - ay, wz = lire(v, c, 2) - az;
        double px = d.y * wz - d.z * wy, py = d.z * wx - d.x * wz, pz = d.x * wy - d.y * wx;
        double det = ux * px + uy * py + uz * pz;
        if (Math.abs(det) < 1.0E-9) {
            return -1.0;
        }
        double tx = o.x - ax, ty = o.y - ay, tz = o.z - az;
        double i = (tx * px + ty * py + tz * pz) / det;
        if (i < 0.0 || i > 1.0) {
            return -1.0;
        }
        double qx = ty * uz - tz * uy, qy = tz * ux - tx * uz, qz = tx * uy - ty * ux;
        double j = (d.x * qx + d.y * qy + d.z * qz) / det;
        return j < 0.0 || i + j > 1.0 ? -1.0 : (wx * qx + wy * qy + wz * qz) / det;
    }

    private static double lire(int[] v, int sommet, int axe) {
        return Float.intBitsToFloat(v[sommet * PAS + axe]);
    }
}
