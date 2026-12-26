package fr.heraliz.crac.build.world;

import fr.heraliz.crac.pont.Serveur;
import java.util.ArrayList;
import java.util.List;
import fr.heraliz.crac.build.geom.ShapeRaster;
import fr.heraliz.crac.registry.ModBlockEntities;
import net.minecraft.core.BlockPos;
import net.minecraft.nbt.CompoundTag;
import net.minecraft.nbt.Tag;
import net.minecraft.network.Connection;
import net.minecraft.network.protocol.game.ClientboundBlockEntityDataPacket;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.entity.BlockEntity;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.phys.shapes.BooleanOp;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.minecraftforge.client.model.data.ModelData;
import net.minecraftforge.client.model.data.ModelProperty;
import org.jetbrains.annotations.NotNull;
import org.jetbrains.annotations.Nullable;

/** Holds the pieces passing through one structure block. Collision and rendering are derived from it. */
public class StructureBlockEntity extends BlockEntity {
    public static final ModelProperty<List<Occupant>> OCCUPANTS = new ModelProperty<>();
    /** The block position, so the model can resolve each occupant's quads for this block (render threads). */
    public static final ModelProperty<BlockPos> POS = new ModelProperty<>();
    /** La couche de sol gardée dans la case ({@link #solVisible}), dessinée avec les pièces. */
    public static final ModelProperty<BlockState> SOL = new ModelProperty<>();
    /** NBT format of the occupant list. */
    public static final int FORMAT = 3;

    private List<Occupant> occupants = List.of();
    /**
     * HeraliZ (24/12, nouvelle île : collines en couches de 1/8 de bloc) : la couche de sol dont la première pièce a pris la
     * place ({@link fr.heraliz.noyau.api.Sols#couche}), null sinon. Elle revient quand la dernière pièce s'en va
     * ({@link #reste}) ; tant que la case n'est pas remplie (bord d'un triangle ou d'un carré tourné, pied d'un mur), elle reste
     * dessinée et on marche dessus : sans elle, un fossé d'un bloc courait le long de la base.
     */
    @Nullable
    private BlockState sol;
    /**
     * HeraliZ (24/12) : la couche de sol, ou la plante, qui était posée sur le terrain entaillé par une fondation ({@code PlacementRules.entaille}), dans la case
     * au-dessus : elle serait restée sur le plancher. Elle revient avec {@link #sol}. Null sinon.
     */
    @Nullable
    private BlockState solDessus;
    /** v2 occupant data ({@code Occ}) kept untouched while the store is a stand-in for old building data (§7.6). */
    @Nullable
    private long[] legacy;
    @Nullable
    private VoxelShape shape;
    @Nullable
    private VoxelShape occlusion;
    /**
     * Forme de la case avec les morceaux des objets adossés voisins ({@link fr.heraliz.crac.block.Adosse#morceaux}), pour
     * une forme de pièce donnée (collision, visée). Avant, chaque demande de collision ou de visée sur la case
     * (déplacement de chaque entité proche, recherche de chemin des créatures, balles, à chaque tick) relisait ses 26 cases
     * voisines et refaisait l'union des formes. Gardée tant que la version des objets adossés
     * ({@link fr.heraliz.crac.block.Adosse#version()}) ne bouge pas (un objet posé, retiré ou chargé la fait monter) si
     * elle a été lue dans le monde de la case ({@code monde}) ; lue ailleurs (région de la recherche de chemin, qui ne voit
     * pas les tronçons hors de ses bornes), le temps d'un tick seulement, comme avant.
     */
    private record AvecObjets(long version, long tick, boolean monde, VoxelShape piece, VoxelShape forme) {
    }

    @Nullable
    private volatile AvecObjets collisionObjets, viseeObjets;

    /**
     * Forme de visée gardée avec la liste d'occupants dont elle vient (une nouvelle liste à chaque changement) : avec une
     * porte de sas bloquée, elle était refaite à chaque appel, et la forme neuve empêchait aussi de garder
     * {@link #avecObjets} (comparée par objet).
     */
    private record Visee(List<Occupant> occupants, VoxelShape forme) {
    }

    @Nullable
    private volatile Visee visee;

    public StructureBlockEntity(BlockPos pos, BlockState state) {
        super(ModBlockEntities.STRUCTURE.get(), pos, state);
    }

    public List<Occupant> occupants() {
        return this.occupants;
    }

    public boolean isEmpty() {
        return this.occupants.isEmpty();
    }

    /** Whether the block still holds v2 occupant data (old world started with this version): integrity skips it. */
    public boolean hasLegacyData() {
        return this.legacy != null;
    }

    /** La couche de sol gardée dans cette case, ou null ({@link #sol}). */
    @Nullable
    public BlockState sol() {
        return this.sol;
    }

    /** Serveur, à l'écriture de la première pièce : la couche dont elle prend la place, envoyée avec les occupants. */
    public void garderSol(@Nullable BlockState couche) {
        this.sol = couche;
        this.oublierFormes();
        this.setChanged();
    }

    /** Ce qui était posé sur le terrain entaillé ({@link #solDessus}), ou null. */
    @Nullable
    public BlockState solDessus() {
        return this.solDessus;
    }

    public void garderDessus(@Nullable BlockState dessus) {
        this.solDessus = dessus;
        this.setChanged();
    }

    /** Ce que la case redevient sans ses pièces : sa couche de sol, sinon de l'air. */
    public BlockState reste() {
        return this.sol != null ? this.sol : net.minecraft.world.level.block.Blocks.AIR.defaultBlockState();
    }

    /**
     * La couche de sol qu'on voit et sur laquelle on marche : aucune quand les pièces remplissent la case (dalle, jupe) ; au bord d'une fondation tournée, elle
     * ne dépasse jamais son plancher.
     */
    @Nullable
    public BlockState solVisible() {
        if (this.sol == null) {
            return null;
        }
        int faces = this.facesPleines();
        if (faces == 63) {
            return null;
        }
        BlockState s = fr.heraliz.noyau.api.Sols.nue(this.sol);   // sans son herbe
        double max = Double.MAX_VALUE;
        for (Occupant o : this.occupants) {
            if (o.kind().isFoundation()) {
                double plancher = o.key().origin().getY() + o.key().baseY() / 16.0 - this.worldPosition.getY();
                max = plancher > 0.0 && plancher <= 1.0 ? Math.min(max, plancher - 0.125) : max;
            }
        }
        if (max < 1.0 && (faces & 1 << net.minecraft.core.Direction.DOWN.get3DDataValue()) != 0) {
            return null;   // la dalle couvre toute la case, même si elle n'en remplit que le bas
        }
        return max >= fr.heraliz.noyau.api.Sols.hauteur(s) ? s : fr.heraliz.noyau.api.Sols.abaisse(s, max);
    }

    /** Forme de {@link #solVisible}, vide sans couche. */
    public VoxelShape formeSol() {
        BlockState s = this.solVisible();
        return s == null ? Shapes.empty() : s.getCollisionShape(net.minecraft.world.level.EmptyBlockGetter.INSTANCE, BlockPos.ZERO);
    }

    private void oublierFormes() {
        this.collisionObjets = null;
        this.viseeObjets = null;
        this.sansBarreaux = null;
    }

    /** Server: replace the occupant list and push it to clients. */
    public void setOccupants(List<Occupant> list) {
        this.occupants = List.copyOf(list);
        this.legacy = null;
        this.shape = null;
        this.occlusion = null;
        this.setChanged();
        if (this.level != null && !this.level.isClientSide()) {
            this.level.sendBlockUpdated(this.worldPosition, this.getBlockState(), this.getBlockState(), Block.UPDATE_CLIENTS);
        }
    }

    public VoxelShape shape() {
        VoxelShape s = this.shape;
        if (s == null) {
            s = Shapes.empty();
            for (Occupant o : this.occupants) {
                s = Shapes.joinUnoptimized(s, o.shape(this.worldPosition), BooleanOp.OR);
            }
            s = s.optimize();
            this.shape = s;
        }
        return s;
    }

    /**
     * La forme de la pièce ({@link #shape()}, ou {@link #shapeVisee()} si {@code visee}) avec ce que les objets adossés
     * voisins ont dans cette case et la couche de sol restée ({@link #formeSol}), comme
     * {@code piece ∪ formeSol() ∪ Adosse.morceaux(level, pos)}, gardée (voir {@link AvecObjets}).
     */
    public VoxelShape avecObjets(net.minecraft.world.level.BlockGetter level, boolean visee) {
        VoxelShape piece = visee ? this.shapeVisee() : this.shape();
        net.minecraft.world.level.Level l = this.level;
        if (l == null) {
            return joindre(joindre(piece, this.formeSol()), fr.heraliz.crac.block.Adosse.morceaux(level, this.worldPosition));
        }
        long t = l.getGameTime();
        // lue avant les voisines : un objet changé pendant le calcul fait refaire la forme au prochain appel
        long v = fr.heraliz.crac.block.Adosse.version();
        AvecObjets c = visee ? this.viseeObjets : this.collisionObjets;
        if (c != null && c.version() == v && (c.monde() || c.tick() == t) && c.piece() == piece) {
            return c.forme();
        }
        VoxelShape forme = joindre(joindre(piece, this.formeSol()), fr.heraliz.crac.block.Adosse.morceaux(level, this.worldPosition));
        c = new AvecObjets(v, t, level == l, piece, forme);
        if (visee) {
            this.viseeObjets = c;
        } else {
            this.collisionObjets = c;
        }
        return forme;
    }

    /** Collision des pièces et des objets adossés sans la couche de sol restée ({@link #formeSol}) : visée du plan de construction. */
    public VoxelShape sansSol(net.minecraft.world.level.BlockGetter level) {
        return joindre(this.shape(), fr.heraliz.crac.block.Adosse.morceaux(level, this.worldPosition));
    }

    private static VoxelShape joindre(VoxelShape piece, VoxelShape objets) {
        return objets.isEmpty() ? piece : Shapes.or(piece, objets);
    }

    /** Forme de la case sans les barreaux de ses fenêtres (null : pas de barreaux), gardée avec la liste d'occupants dont elle vient. */
    private record SansBarreaux(List<Occupant> occupants, @Nullable VoxelShape forme) {
    }

    @Nullable
    private volatile SansBarreaux sansBarreaux;

    /**
     * HeraliZ (23/12, comme dans Rust) : ce qui arrête une balle dans cette case : la collision, sauf les barreaux d'une
     * fenêtre, entre lesquels on tire. La vitre, elle, arrête les balles ; joueurs, C4 et grenades ne passent ni l'un ni l'autre.
     */
    public VoxelShape contreUneBalle(net.minecraft.world.level.BlockGetter level) {
        List<Occupant> occ = this.occupants;
        SansBarreaux c = this.sansBarreaux;
        if (c == null || c.occupants() != occ) {
            VoxelShape s = null;
            if (occ.stream().anyMatch(StructureBlockEntity::aBarreaux)) {
                s = Shapes.empty();
                for (Occupant o : occ) {
                    s = Shapes.joinUnoptimized(s, aBarreaux(o)
                        ? fr.heraliz.crac.build.geom.PieceShapes.shape(o.key(), o.state() & ~fr.heraliz.crac.build.model.Piece.INSERT_MASK, o.variant(), this.worldPosition)
                        : o.shape(this.worldPosition), BooleanOp.OR);
                }
                s = s.optimize();
            }
            c = new SansBarreaux(occ, s);
            this.sansBarreaux = c;
        }
        return c.forme() == null ? this.avecObjets(level, false)
            : joindre(joindre(c.forme(), this.formeSol()), fr.heraliz.crac.block.Adosse.morceaux(level, this.worldPosition));
    }

    private static boolean aBarreaux(Occupant o) {
        return o.key().kind() == fr.heraliz.crac.build.model.PieceKind.WINDOW
            && (o.state() & fr.heraliz.crac.build.model.Piece.INSERT_MASK) >> fr.heraliz.crac.build.model.Piece.INSERT_SHIFT == fr.heraliz.crac.build.model.Piece.INSERT_BARS;
    }

    /** Forme de visée : {@link #shape()}, sauf les portes de sas bloquées, visées ouvertes (Piece.STATE_SAS). */
    public VoxelShape shapeVisee() {
        List<Occupant> occ = this.occupants;
        boolean sas = false;
        for (Occupant o : occ) {
            sas |= o.key().kind().hasDoor() && (o.state() & fr.heraliz.crac.build.model.Piece.STATE_SAS) != 0;
        }
        if (!sas) {
            return this.shape();
        }
        Visee c = this.visee;
        if (c != null && c.occupants() == occ) {
            return c.forme();
        }
        VoxelShape s = Shapes.empty();
        for (Occupant o : occ) {
            s = Shapes.joinUnoptimized(s, o.visee(this.worldPosition), BooleanOp.OR);
        }
        s = s.optimize();
        this.visee = new Visee(occ, s);
        return s;
    }

    /** Union of the occupants that close faces ({@link Occupant#occludes}): drives the block state's face flags. */
    public VoxelShape occlusionShape() {
        VoxelShape s = this.occlusion;
        if (s == null) {
            s = Shapes.empty();
            for (Occupant o : this.occupants) {
                if (o.occludes()) {
                    s = Shapes.joinUnoptimized(s, o.occlusion(this.worldPosition), BooleanOp.OR);
                }
            }
            s = s.optimize();
            this.occlusion = s;
        }
        return s;
    }

    /**
     * Faces de la case fermées par ses pièces : {@link ShapeRaster#fullFaces} de {@link #occlusionShape()}, sans construire
     * cette forme quand elle n'est pas déjà là (HeraliZ, 23/12) : demandées pour chaque bloc d'une base à chaque chargement
     * de son tronçon ({@code StructureIntegrity}).
     */
    public int facesPleines() {
        if (this.occlusion != null) {
            return ShapeRaster.fullFaces(this.occlusion);
        }
        long[] voxels = new long[64];
        for (Occupant o : this.occupants) {
            if (o.occludes()) {
                o.ajouterOcclusion(this.worldPosition, voxels);
            }
        }
        return ShapeRaster.facesPleines(voxels);
    }

    @Override
    public @NotNull ModelData getModelData() {
        ModelData.Builder b = ModelData.builder().with(OCCUPANTS, this.occupants).with(POS, this.worldPosition);
        BlockState couche = this.solVisible();
        return (couche == null ? b : b.with(SOL, couche)).build();
    }

    @Override
    protected void saveAdditional(@NotNull CompoundTag tag) {
        super.saveAdditional(tag);
        tag.putInt("V", FORMAT);
        long[] data = new long[this.occupants.size() * Occupant.STRIDE];
        for (int i = 0; i < this.occupants.size(); i++) {
            this.occupants.get(i).pack(data, i * Occupant.STRIDE);
        }
        tag.putLongArray("Occ3", data);
        if (this.sol != null) {
            tag.put("Sol", net.minecraft.nbt.NbtUtils.writeBlockState(this.sol));
        }
        if (this.solDessus != null) {
            tag.put("SolDessus", net.minecraft.nbt.NbtUtils.writeBlockState(this.solDessus));
        }
        if (this.legacy != null) {
            tag.putLongArray("Occ", this.legacy);
        }
    }

    @Override
    public void load(@NotNull CompoundTag tag) {
        super.load(tag);
        List<Occupant> list = new ArrayList<>();
        if (tag.getInt("V") == FORMAT) {
            long[] data = tag.getLongArray("Occ3");
            for (int i = 0; i + Occupant.STRIDE <= data.length; i += Occupant.STRIDE) {
                Occupant o = Occupant.unpack(data, i);
                if (o != null) {
                    list.add(o);
                }
            }
        }
        // v2 data is never interpreted (fresh worlds only): it is kept as is so a mistaken start loses nothing
        this.legacy = tag.contains("Occ", Tag.TAG_LONG_ARRAY) ? tag.getLongArray("Occ") : null;
        this.occupants = List.copyOf(list);
        this.sol = lireSol(tag, "Sol");
        this.solDessus = lireSol(tag, "SolDessus");
        this.shape = null;
        this.occlusion = null;
        this.oublierFormes();
        if (this.level != null && this.level.isClientSide()) {
            this.clientChanged();
        }
    }

    @Nullable
    private static BlockState lireSol(CompoundTag tag, String cle) {
        BlockState s = tag.contains(cle, Tag.TAG_COMPOUND)
            ? net.minecraft.nbt.NbtUtils.readBlockState(net.minecraft.core.registries.BuiltInRegistries.BLOCK.asLookup(), tag.getCompound(cle)) : null;
        return s == null || s.isAir() ? null : s;   // air : bloc retiré du jeu depuis
    }

    @Override
    public @NotNull CompoundTag getUpdateTag() {
        CompoundTag tag = new CompoundTag();
        this.saveAdditional(tag);
        return tag;
    }

    @Override
    public @Nullable ClientboundBlockEntityDataPacket getUpdatePacket() {
        return ClientboundBlockEntityDataPacket.create(this);
    }

    @Override
    public void onDataPacket(Connection net, ClientboundBlockEntityDataPacket pkt) {
        CompoundTag tag = pkt.getTag();
        if (tag != null) {
            this.load(tag);
        }
    }

    @Override
    public void onLoad() {
        super.onLoad();
        if (this.level != null) {
            if (this.level.isClientSide()) {
                this.clientChanged();
            } else {
                Serveur.Moteur m = Serveur.MOTEUR;
                if (m != null) m.structureVerifier(this.level, this.worldPosition);
            }
        }
    }

    @Override
    public void setRemoved() {
        super.setRemoved();
        if (this.level != null && this.level.isClientSide()) {
            ClientMirror.remove(this.worldPosition);
        }
    }

    private void clientChanged() {
        ClientMirror.update(this.worldPosition, this.occupants);
        this.requestModelDataUpdate();
        if (this.level != null) {
            this.level.sendBlockUpdated(this.worldPosition, this.getBlockState(), this.getBlockState(), Block.UPDATE_IMMEDIATE);
        }
    }
}
