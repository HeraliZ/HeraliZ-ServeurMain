package fr.heraliz.crac.terrains;

import net.minecraft.core.BlockPos;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.item.ItemEntity;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.entity.projectile.ThrownEnderpearl;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Mirror;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.EntityCollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Limite invisible au-dessus d'un contour qui n'est pas forcé : elle arrête ce qui vient du dehors (joueurs, véhicules,
 * créatures, perles), jamais ce qui sort, ni les balles, ni la vue, ni la lumière. Le côté du dehors est écrit dans l'état.
 */
public class LimiteBlock extends Block {
    public enum Dehors implements StringRepresentable {
        NORD(0, -1), EST(1, 0), SUD(0, 1), OUEST(-1, 0), NORD_EST(1, -1), SUD_EST(1, 1), SUD_OUEST(-1, 1), NORD_OUEST(-1, -1), HAUT(0, 0);

        final int x, z;

        Dehors(int x, int z) {
            this.x = x;
            this.z = z;
        }

        @Override
        public String getSerializedName() {
            return this.name().toLowerCase(java.util.Locale.ROOT);
        }

        public static Dehors de(int x, int z) {
            for (Dehors d : values()) {
                if (d.x == x && d.z == z) {
                    return d;
                }
            }
            return HAUT;
        }
    }

    public static final EnumProperty<Dehors> DEHORS = EnumProperty.create("dehors", Dehors.class);

    public LimiteBlock() {
        super(Properties.of().strength(-1.0F, 3600000.0F).noLootTable().noOcclusion().noCollission().dynamicShape()
            .pushReaction(PushReaction.BLOCK).isViewBlocking((s, l, p) -> false).isSuffocating((s, l, p) -> false).isValidSpawn((s, l, p, t) -> false));
        this.registerDefaultState(this.stateDefinition.any().setValue(DEHORS, Dehors.HAUT));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(DEHORS);
    }

    @Override
    public VoxelShape getCollisionShape(BlockState s, BlockGetter l, BlockPos pos, CollisionContext c) {
        Entity e = c instanceof EntityCollisionContext ec ? ec.getEntity() : null;
        return e != null && arrete(e, s.getValue(DEHORS), pos) ? Shapes.block() : Shapes.empty();
    }

    private static boolean arrete(Entity e, Dehors d, BlockPos pos) {
        if (e instanceof ItemEntity || e instanceof Projectile && !(e instanceof ThrownEnderpearl) || e.isSpectator()) {
            return false;
        }
        if (d == Dehors.HAUT) {
            return e.getY() > pos.getY() + 0.5;
        }
        return d.x != 0 && (e.getX() - pos.getX() - 0.5) * d.x > 0 || d.z != 0 && (e.getZ() - pos.getZ() - 0.5) * d.z > 0;
    }

    @Override
    public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos pos, CollisionContext c) {
        return Shapes.empty();
    }

    @Override
    public RenderShape getRenderShape(BlockState s) {
        return RenderShape.INVISIBLE;
    }

    @Override
    public boolean propagatesSkylightDown(BlockState s, BlockGetter l, BlockPos pos) {
        return true;
    }

    @Override
    public float getShadeBrightness(BlockState s, BlockGetter l, BlockPos pos) {
        return 1.0F;
    }

    @Override
    public boolean isPathfindable(BlockState s, BlockGetter l, BlockPos pos, PathComputationType t) {
        return true;
    }

    @Override
    public BlockState rotate(BlockState s, Rotation r) {
        Dehors d = s.getValue(DEHORS);
        for (int i = 0; i < r.ordinal(); i++) {   // NONE, 90, 180, 270 dans le sens des aiguilles
            d = Dehors.de(-d.z, d.x);
        }
        return s.setValue(DEHORS, d);
    }

    @Override
    public BlockState mirror(BlockState s, Mirror m) {
        return s;   // jamais retourné
    }
}
