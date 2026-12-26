package fr.heraliz.crac.build.world;

import fr.heraliz.crac.build.geom.GlisseBiais;
import fr.heraliz.crac.build.geom.PieceSolids;
import fr.heraliz.crac.build.model.PieceKey;
import fr.heraliz.crac.build.model.PieceKind;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.player.Player;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Level;
import net.minecraft.world.phys.AABB;
import net.minecraft.world.phys.Vec3;
import net.minecraft.world.phys.shapes.VoxelShape;
import org.jetbrains.annotations.Nullable;

/**
 * HeraliZ (24/12) : {@link GlisseBiais} dans le monde, pour un pas d'un joueur. Lit les cases de construction que le pas peut
 * toucher (une douzaine de blocs, jamais un tronçon à charger) ; sans pièce en biais à côté, rien d'autre n'est fait.
 */
public final class GlisseMonde implements GlisseBiais.Pieces, GlisseBiais.Pousseur {
    private final Player joueur;
    private final Level level;
    private final Vec3 voulu;
    private final BlockPos.MutableBlockPos pos = new BlockPos.MutableBlockPos();
    private int cx = Integer.MIN_VALUE, cz;
    @Nullable
    private BlockGetter troncon;
    @Nullable
    private List<VoxelShape> entites;

    private GlisseMonde(Player joueur, Vec3 voulu) {
        this.joueur = joueur;
        this.level = joueur.level();
        this.voulu = voulu;
    }

    /** Le pas {@code voulu} d'un joueur, corrigé après le résultat de Minecraft ; null : ce résultat est le bon. */
    @Nullable
    public static GlisseBiais.Glisse corriger(Player p, Vec3 voulu, Vec3 obtenu) {
        if (voulu.x * voulu.x + voulu.z * voulu.z < 1e-10) {
            return null;
        }
        GlisseMonde m = new GlisseMonde(p, voulu);
        boolean auSol = p.onGround() || voulu.y != obtenu.y && voulu.y < 0;
        return GlisseBiais.corriger(m, m, p.getBoundingBox(), voulu, obtenu, auSol ? p.getStepHeight() : 0);
    }

    /** Le pas d'un joueur accroupi au bord d'un sol en biais ({@link GlisseBiais#retenir}) ; null : celui de Minecraft est le bon. */
    @Nullable
    public static Vec3 retenir(Player p, Vec3 voulu, Vec3 obtenu) {
        return GlisseBiais.retenir(new GlisseMonde(p, voulu), b -> !p.level().noCollision(p, b), p.getBoundingBox(), voulu, obtenu, p.maxUpStep());
    }

    /**
     * Le pas voulu par un joueur sur l'échelle d'une trappe, sans glisser de côté ({@link PieceSolids#tenirEchelle}) ; sinon le
     * même. Jeu du joueur seulement.
     */
    public static Vec3 tenir(Player p, Vec3 voulu) {
        if (p.onGround() || p.xxa == 0 && p.zza == 0) {
            return voulu;
        }
        BlockPos pieds = p.blockPosition();
        if (!(p.level().getBlockState(pieds).getBlock() instanceof StructureBlock)
            || !(p.level().getBlockEntity(pieds) instanceof StructureBlockEntity be)) {
            return voulu;
        }
        List<Occupant> l = be.occupants();
        for (int i = 0; i < l.size(); i++) {
            PieceKey k = l.get(i).key();
            if (k.kind() == PieceKind.HATCH && PieceSolids.dansEchelle(k, p.getX(), p.getY(), p.getZ())) {
                float a = p.getYRot() * Mth.DEG_TO_RAD, s = Mth.sin(a), c = Mth.cos(a);   // comme Entity.getInputVector
                double[] d = PieceSolids.tenirEchelle(k, p.getX(), p.getZ(), voulu.x, voulu.z, p.xxa * c - p.zza * s, p.zza * c + p.xxa * s);
                return d == null ? voulu : new Vec3(d[0], voulu.y, d[1]);
            }
        }
        return voulu;
    }

    @Nullable
    @Override
    public List<Occupant> dans(int x, int y, int z) {
        if (this.cx != x >> 4 || this.cz != z >> 4) {
            this.cx = x >> 4;
            this.cz = z >> 4;
            this.troncon = this.level.getChunkForCollisions(this.cx, this.cz);
        }
        if (this.troncon == null || !(this.troncon.getBlockState(this.pos.set(x, y, z)).getBlock() instanceof StructureBlock)) {
            return null;
        }
        return this.troncon.getBlockEntity(this.pos) instanceof StructureBlockEntity be ? be.occupants() : null;
    }

    @Override
    public Vec3 pousser(Vec3 d, AABB boite) {
        if (this.entites == null) {
            this.entites = this.level.getEntityCollisions(this.joueur, this.joueur.getBoundingBox().expandTowards(this.voulu));
        }
        return Entity.collideBoundingBox(this.joueur, d, boite, this.level, this.entites);
    }
}
