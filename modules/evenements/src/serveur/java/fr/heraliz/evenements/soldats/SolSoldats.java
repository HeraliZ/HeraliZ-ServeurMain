package fr.heraliz.evenements.soldats;

import fr.heraliz.noyau.api.Troncons;
import net.minecraft.core.BlockPos;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.server.level.ServerLevel;
import net.minecraft.util.Mth;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.DoublePlantBlock;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;

import java.util.IdentityHashMap;
import java.util.Map;

/** Ce que les soldats savent du terrain : où l'on tient debout, et ce qui coupe le regard. Ne charge jamais rien. */
public final class SolSoldats {
    private SolSoldats() {
    }

    /**
     * Hauteur où un homme tient debout en (x, z), cherchée de {@code ecart} blocs au-dessus à {@code ecart} au-dessous de y ;
     * NaN : rien (vide, eau, mur, plafond trop bas, tronçon pas chargé).
     */
    public static double sol(ServerLevel l, double x, double y, double z, int ecart) {
        int bx = Mth.floor(x), bz = Mth.floor(z);
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos(bx, Mth.floor(y), bz);
        if (!Troncons.charge(l, p)) return Double.NaN;
        double fx = x - bx, fz = z - bz, mieux = Double.NaN;
        for (int by = Mth.floor(y) + ecart; by >= Mth.floor(y) - ecart - 1; by--) {
            p.setY(by);
            BlockState s = l.getBlockState(p);
            if (!s.getFluidState().isEmpty()) return mieux;
            VoxelShape f = s.getCollisionShape(l, p);
            if (f.isEmpty()) continue;
            double h = by + Math.max(0, f.max(net.minecraft.core.Direction.Axis.Y, fx, fz));
            if (h <= by) continue;
            if (libre(l, p, bx, bz, h)) {
                if (Double.isNaN(mieux) || Math.abs(h - y) < Math.abs(mieux - y)) mieux = h;
                if (h <= y + 0.1) return mieux;
            }
        }
        return mieux;
    }

    /** Deux blocs de haut sans rien au-dessus de cette hauteur. */
    private static boolean libre(ServerLevel l, BlockPos.MutableBlockPos p, int bx, int bz, double h) {
        int garde = p.getY();
        boolean ok = true;
        for (int by = Mth.floor(h + 0.01); by <= Mth.floor(h + 1.75) && ok; by++) {
            if (by == garde) continue;
            p.setY(by);
            VoxelShape f = l.getBlockState(p).getCollisionShape(l, p);
            ok = f.isEmpty() || by + f.min(net.minecraft.core.Direction.Axis.Y) >= h + 1.8 || by + f.max(net.minecraft.core.Direction.Axis.Y) <= h + 0.05;
        }
        p.setY(garde);
        return ok;
    }

    /** Blocs traversables qui cachent un homme : fourrés et feuillages du décor, hautes herbes. */
    private static final Map<Block, Boolean> CACHE = new IdentityHashMap<>();

    private static boolean feuillage(BlockState s) {
        Boolean b = CACHE.get(s.getBlock());
        if (b == null) {
            ResourceLocation id = BuiltInRegistries.BLOCK.getKey(s.getBlock());
            b = s.getBlock() instanceof LeavesBlock || s.getBlock() instanceof DoublePlantBlock || id.getNamespace().equals("heraliz_decors") && id.getPath().startsWith("arbre_");
            CACHE.put(s.getBlock(), b);
        }
        return b;
    }

    /**
     * Rien n'arrête le regard entre ces deux points : ni bloc plein (même forme que pour les balles), ni deux blocs de
     * feuillage (un joueur caché dans un fourré n'est pas vu, comme par un autre joueur), ni tronçon absent.
     */
    public static boolean degage(ServerLevel l, Vec3 a, Vec3 b) {
        int[] feuilles = {0};
        Boolean coupe = BlockGetter.traverseBlocks(a, b, l, (n, p) -> {
            if (!Troncons.charge(n, p)) return Boolean.TRUE;
            BlockState s = n.getBlockState(p);
            if (s.isAir()) return null;
            if (feuillage(s)) return ++feuilles[0] >= 2 ? Boolean.TRUE : null;
            VoxelShape f = s.getCollisionShape(n, p);
            if (f.isEmpty()) return null;
            return f.clip(a, b, p) != null ? Boolean.TRUE : null;
        }, n -> Boolean.FALSE);
        return !coupe;
    }
}
