package fr.heraliz.crac.terrains;

import java.util.Locale;
import net.minecraft.core.BlockPos;
import net.minecraft.util.StringRepresentable;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.projectile.Projectile;
import net.minecraft.world.entity.projectile.ThrownEnderpearl;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.EnumProperty;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.EntityCollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Fenêtre d'un bâtiment de terrain, à store et à battant. Personne ne passe au travers, sauf si le boîtier du bâtiment est
 * forcé ; les balles ne passent que battant ouvert. Manœuvrée de l'intérieur par le clan ({@code UtiliserServeur}).
 */
public class FenetreBlock extends GrandBloc {
    /** L'ordre est celui de la sauvegarde : ajouter à la fin. */
    public enum Etat implements StringRepresentable {
        /** Store baissé : rien ne se voit, rien ne passe. */
        FERMEE,
        /** Store levé, battant fermé : on voit dehors, les balles ne passent pas. */
        STORE_LEVE,
        /** Store levé, battant ouvert : on tire dehors, et on peut être touché. */
        OUVERTE,
        /** Boîtier forcé : tout le monde passe. */
        FORCEE;

        @Override
        public String getSerializedName() {
            return this.name().toLowerCase(Locale.ROOT);
        }
    }

    public static final EnumProperty<Etat> ETAT = EnumProperty.create("etat", Etat.class);

    /** Fenêtre d'un bâtiment en modèle 3D, à la taille que dit sa fiche : contre le mur, et sa lumière passe toujours, adoucie (la manœuvrer ne recalcule rien). */
    private final boolean modele;

    public FenetreBlock(Properties p, int largeur, int hauteur, boolean modele) {
        super(p.dynamicShape().isViewBlocking((s, l, pos) -> false).isSuffocating((s, l, pos) -> false), largeur, hauteur, modele ? 0 : 5, modele ? 2 : 11, 16);
        this.modele = modele;
        this.registerDefaultState(this.defaultBlockState().setValue(ETAT, Etat.FERMEE));
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        super.createBlockStateDefinition(b);
        b.add(ETAT);
    }

    /** Chaque case dessine son morceau. */
    @Override
    public net.minecraft.world.level.block.RenderShape getRenderShape(BlockState s) {
        return net.minecraft.world.level.block.RenderShape.MODEL;
    }

    @Override
    public VoxelShape getCollisionShape(BlockState s, BlockGetter l, BlockPos pos, CollisionContext c) {
        Etat e = s.getValue(ETAT);
        return e == Etat.FORCEE || e == Etat.OUVERTE && balle(c) ? Shapes.empty() : this.getShape(s, l, pos, c);
    }

    /** Une balle, une flèche ou un rayon sans personne derrière ; une perle emmènerait son lanceur dedans. */
    private static boolean balle(CollisionContext c) {
        Entity e = c instanceof EntityCollisionContext ec ? ec.getEntity() : null;
        return e == null || e instanceof Projectile && !(e instanceof ThrownEnderpearl);
    }

    /** Changée chez le joueur : ce qu'on voit par là a peut-être à être dessiné (Forge). */
    @Override
    public void onBlockStateChange(net.minecraft.world.level.LevelReader l, BlockPos pos, BlockState avant, BlockState apres) {
        if (this.modele && l.isClientSide()) {
            OuvrantChange.ICI.accept(pos);
        }
    }

    @Override
    public boolean propagatesSkylightDown(BlockState s, BlockGetter l, BlockPos pos) {
        return this.modele || s.getValue(ETAT) != Etat.FERMEE;
    }

    @Override
    public int getLightBlock(BlockState s, BlockGetter l, BlockPos pos) {
        return this.modele ? 5 : s.getValue(ETAT) == Etat.FERMEE ? 15 : 0;
    }
}
