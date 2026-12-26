package fr.heraliz.crac.build.world;

import fr.heraliz.crac.build.logic.PlacementEnv;
import fr.heraliz.crac.placable.PlacableSet;
import fr.heraliz.noyau.api.Sols;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.block.BushBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.AABB;

import javax.annotation.Nullable;

/** {@link PlacementEnv} backed by a real level (server or client). */
public record LevelEnv(Level level, @Nullable LivingEntity placeur) implements PlacementEnv {
    /** Ce qu'un joueur monte au plus quand il pose une fondation sous ses pieds (blocs) : une dalle au bord d'une pente. */
    private static final double MONTEE = 1.6;

    public LevelEnv(Level level) {
        this(level, null);
    }

    @Override
    public boolean isFree(BlockPos pos) {
        // above the build limit the level answers "void air", where no block can be written
        if (this.level.isOutsideBuildHeight(pos) || !this.level.getWorldBorder().isWithinBounds(pos)) {
            return false;
        }
        BlockState s = this.level.getBlockState(pos);
        if (s.getBlock() instanceof StructureBlock) {
            return false;
        }
        // HeraliZ : fleurs, pousses, champignons et herbes hautes ne gênent pas une pièce : elle les remplace. 24/12 (nouvelle
        // île) : une couche de sol (1/8 à 7/8 de bloc, collines et chemins en pente) aussi ; le bloc plein qui est dessous porte
        // la fondation, et la couche revient quand la pièce s'en va (StructureBlockEntity#sol) ; le feuillage d'un arbre modelé
        // (sans corps) ne gêne pas non plus, seul son tronc est un obstacle
        return Sols.libre(s) || s.getBlock() instanceof BushBlock || Sols.couche(s);
    }

    @Override
    public boolean isStructure(BlockPos pos) {
        return this.level.getBlockState(pos).getBlock() instanceof StructureBlock;
    }

    @Override
    public boolean holdsOldData(BlockPos pos) {
        return this.level.getBlockEntity(pos) instanceof StructureBlockEntity be && be.hasLegacyData();
    }

    /**
     * Sturdy terrain. Deployables never count, so a foundation cannot be set on a crate, a workbench or a chest that
     * is then picked up: placables (and the Claim Block) and any block with a block entity.
     */
    @Override
    public boolean isGround(BlockPos pos) {
        BlockState s = this.level.getBlockState(pos);
        if (s.getBlock() instanceof StructureBlock || s.isAir() || s.canBeReplaced() || s.hasBlockEntity()
            || PlacableSet.canPlace(this.level, s.getBlock()) || s.is(Sols.ARBRES)) {   // un gros tronc remplit sa case : jamais du terrain
            return false;
        }
        return s.isFaceSturdy(this.level, pos, Direction.UP);
    }

    @Override
    public boolean isTerrain(BlockPos pos) {
        BlockState s = this.level.getBlockState(pos);
        if (s.getBlock() instanceof StructureBlock || s.isAir() || s.canBeReplaced() || s.hasBlockEntity()
            || PlacableSet.canPlace(this.level, s.getBlock()) || s.is(Sols.ARBRES)) {
            return false;
        }
        return s.isCollisionShapeFullBlock(this.level, pos);
    }

    @Override
    public boolean isDiggable(BlockPos pos) {
        if (this.level.isOutsideBuildHeight(pos) || !this.level.getWorldBorder().isWithinBounds(pos)) {
            return false;
        }
        BlockState s = this.level.getBlockState(pos);
        return Sols.naturel(s) && s.isCollisionShapeFullBlock(this.level, pos) && !PlacableSet.canPlace(this.level, s.getBlock());
    }

    @Override
    public boolean isTree(BlockPos pos) {
        BlockState s = this.level.getBlockState(pos);
        return s.is(Sols.ARBRES) && !Sols.libre(s) && !Sols.decor(s);
    }

    @Override
    public boolean isRock(BlockPos pos) {
        return Sols.decor(this.level.getBlockState(pos));
    }

    @Override
    public boolean isAdossable(BlockPos pos) {
        return this.level.getBlockState(pos).getBlock() instanceof fr.heraliz.crac.block.Adosse.Adossable;
    }

    @Override
    public boolean entityIn(AABB box) {
        return !this.level.getEntitiesOfClass(LivingEntity.class, box, e -> e.isAlive() && !e.isSpectator()).isEmpty();
    }

    @Override
    public boolean placeurSeul(AABB box) {
        return this.placeur != null && this.placeur.getBoundingBox().intersects(box)
            && this.level.getEntitiesOfClass(LivingEntity.class, box, e -> e != this.placeur && e.isAlive() && !e.isSpectator()).isEmpty();
    }

    /** Rien au-dessus de lui sur tout le trajet : ni plafond, ni mur, ni quelqu'un d'autre. */
    @Override
    public boolean monte(AABB box, double plancher) {
        if (!this.placeurSeul(box) || this.placeur.isPassenger() || this.placeur.isSleeping()) {
            return false;
        }
        double dy = plancher - this.placeur.getY();
        AABB trajet = this.placeur.getBoundingBox().deflate(1.0E-3).expandTowards(0.0, Math.max(0.0, dy), 0.0);
        return dy > 0.0 && dy <= MONTEE && this.level.noCollision(this.placeur, trajet)
            && this.level.getEntitiesOfClass(LivingEntity.class, trajet, e -> e != this.placeur && e.isAlive() && !e.isSpectator()).isEmpty();
    }
}
