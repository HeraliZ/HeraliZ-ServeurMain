package fr.heraliz.decors.bloc;

import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.Mth;
import net.minecraft.world.entity.Entity;
import net.minecraft.world.entity.LivingEntity;
import net.minecraft.world.item.ItemStack;
import net.minecraft.world.item.context.BlockPlaceContext;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.Explosion;
import net.minecraft.world.level.Level;
import net.minecraft.world.level.LevelAccessor;
import net.minecraft.world.level.LevelReader;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LiquidBlockContainer;
import net.minecraft.world.level.block.RenderShape;
import net.minecraft.world.level.block.Rotation;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.StateDefinition;
import net.minecraft.world.level.block.state.properties.DirectionProperty;
import net.minecraft.world.level.block.state.properties.IntegerProperty;
import net.minecraft.world.level.material.Fluid;
import net.minecraft.world.level.material.FluidState;
import net.minecraft.world.level.material.Fluids;
import net.minecraft.world.level.pathfinder.PathComputationType;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Arbre modelé de la nouvelle île (24/12) : UN bloc par forme (« arbre_epicea_1 »…), dessiné d'un tenant puis coupé en cases. « case » 0 est le pied, les
 * suivantes le tronc (elles arrêtent joueurs, zombies et balles), les dernières la couronne (ni collision, ni visée). « facing » : les quatre façons de le
 * tourner. Aucune entité, rien d'animé. À la main, il se pose et part en entier.
 * <p>
 * On ne le casse pas à la main : HeraliZ Récolte l'abat à la hache, laisse sa souche ({@link Souche}) et le fait repousser.
 * <p>
 * Pour s'en servir du code (coupe, repousse, versions de loin), sans jamais parcourir le monde : {@link #pied} (le pied depuis n'importe quelle case),
 * {@link #forme()} (hauteur, taille, espèce, souche), {@link #estTronc}, {@link #cases}, {@link #poser}, {@link #retirer}.
 * Modèles (de près, _loin, _horizon) et données : modules/monde/outils/rue (arbres.py, {@link FormesArbres}).
 */
public class Arbre extends Block implements LiquidBlockContainer {
    /** Taille d'un arbre : petit (moins de 8 blocs), moyen (moins de 13), grand (moins de 20), géant. BUISSON : tout ce qui ne se coupe pas (buisson, rocher, tronc couché, roseaux). */
    public enum Taille { BUISSON, PETIT, MOYEN, GRAND, GEANT }

    /**
     * Fiche d'une forme. nom : « epicea_1 » (bloc heraliz_decors:arbre_epicea_1) ; espece : « epicea » ; hauteur : en blocs ; troncs : nombre de cases du
     * tronc (cases 0 à troncs - 1) ; souche : bloc à laisser après la coupe (« arbre_souche_epicea_1 », une par forme : {@link Souche}), vide si aucune ;
     * cases : lignes lues par {@link Arbre#creer} ; tons : couleurs du feuillage, une par arbre.
     */
    public record Forme(String nom, String espece, Taille taille, int hauteur, int troncs, String souche, String cases, int[] tons) {}

    public static final DirectionProperty FACING = MultiBloc.FACING;
    /** Toutes les formes enregistrées, dans l'ordre. */
    private static final List<Arbre> TOUS = new ArrayList<>();
    /**
     * Au-delà de tant de cases, leur numéro s'écrit en deux propriétés, « dizaine » et « case » (0 à 9) : WorldEdit garde sur le serveur une entrée par état ET par
     * valeur de chaque propriété. En une seule, les 435 cases de la couronne du figuier géant occupaient à elles seules près de 90 Mo.
     */
    public static final int COUPURE = 50;
    /** Propriétés « case » (et « dizaine ») du bloc en cours de création : le constructeur de Block les demande avant que nos champs existent. */
    private static final ThreadLocal<IntegerProperty[]> EN_COURS = new ThreadLocal<>();

    /** Ce que HeraliZ Récolte (partie serveur) veut savoir d'un arbre changé par autre chose qu'elle : branché au chargement, sinon rien. */
    public interface Suivi {
        /** Un vrai bloc (pièce de base, coffre…) vient de prendre la case « place » du feuillage : elle seule est partie, l'arbre reste. */
        void casePrise(Level l, BlockPos pied, BlockState etat, BlockPos place);

        /**
         * L'arbre entier, ou sa souche, vient de disparaître. « neuf » : ce qui a pris la place de la case touchée. De l'air : retiré à la main (staff), il ne
         * repousse pas ; un vrai bloc (caisse tombée pile sur le tronc) : il repousse quand la place est libre.
         */
        void retire(Level l, BlockPos pied, BlockState etat, BlockState neuf);
    }

    @javax.annotation.Nullable
    private static volatile Suivi suivi;

    public static void suivre(Suivi s) {
        suivi = s;
    }

    /** Prévient {@link Suivi} : arbre ou souche disparu. */
    static void disparu(Level l, BlockPos pied, BlockState etat, BlockState neuf) {
        Suivi q = suivi;
        if (q != null) q.retire(l, pied, etat, neuf);
    }

    private final Forme forme;
    private final IntegerProperty caseN;
    /** Dizaine du numéro de case ; null pour une forme d'au plus {@link #COUPURE} cases, dont « case » est le numéro entier. */
    @javax.annotation.Nullable
    private final IntegerProperty dizaine;
    /** [case] : place depuis le pied, arbre tourné vers le nord. */
    private final int[][] places;
    /** [case][sens] : collision du tronc, null pour le feuillage. */
    private final VoxelShape[][] troncs;
    private final boolean[] vides;
    /** [case] : le pied d'un roseau dans l'eau, qui reste un bloc d'eau. */
    private final boolean[] eaux;

    private Arbre(Properties p, Forme f, IntegerProperty[] c, int[][] places, VoxelShape[][] troncs, boolean[] vides, boolean[] eaux) {
        super(p);
        this.forme = f;
        this.caseN = c[0];
        this.dizaine = c.length > 1 ? c[1] : null;
        this.places = places;
        this.troncs = troncs;
        this.vides = vides;
        this.eaux = eaux;
        registerDefaultState(avecCase(stateDefinition.any().setValue(FACING, Direction.NORTH), 0));
    }

    /**
     * cases de la forme : « x,y,z » par case, séparées par « ; », suivi de « ,x0,z0,x1,z1 » pour une collision (pixels), de sa hauteur si elle ne monte pas
     * jusqu'en haut de la case (dessus d'un rocher, tronc couché), de « ~ » si elle reste pleine d'eau et de « ! » si elle n'a aucun modèle.
     */
    public static Arbre creer(Properties p, Forme f) {
        String[] l = f.cases().split(";");
        int[][] places = new int[l.length][];
        VoxelShape[][] troncs = new VoxelShape[l.length][];
        boolean[] vides = new boolean[l.length], eaux = new boolean[l.length];
        for (int c = 0; c < l.length; c++) {
            vides[c] = l[c].endsWith("!");
            eaux[c] = l[c].indexOf('~') > 0;
            String[] v = l[c].replace("!", "").replace("~", "").split(",");
            places[c] = new int[] {Integer.parseInt(v[0]), Integer.parseInt(v[1]), Integer.parseInt(v[2])};
            if (v.length > 3) {
                VoxelShape t = Deco.boite(Double.parseDouble(v[3]), 0, Double.parseDouble(v[4]), Double.parseDouble(v[5]), v.length > 7 ? Double.parseDouble(v[7]) : 16,
                        Double.parseDouble(v[6]));
                troncs[c] = new VoxelShape[4];
                for (Direction d : Direction.Plane.HORIZONTAL) troncs[c][d.get2DDataValue()] = Deco.tourner(t, d);
            }
        }
        IntegerProperty[] c = l.length > COUPURE ? new IntegerProperty[] {IntegerProperty.create("case", 0, 9), IntegerProperty.create("dizaine", 0, (l.length - 1) / 10)}
                : new IntegerProperty[] {IntegerProperty.create("case", 0, Math.max(1, l.length - 1))};
        EN_COURS.set(c);
        try {
            Arbre a = new Arbre(p, f, c, places, troncs, vides, eaux);
            TOUS.add(a);
            return a;
        } finally {
            EN_COURS.remove();
        }
    }

    @Override
    protected void createBlockStateDefinition(StateDefinition.Builder<Block, BlockState> b) {
        b.add(FACING);
        b.add(EN_COURS.get());
    }

    // ------------------------------------------------------------------ ce que les autres systèmes lisent
    /** Toutes les formes d'arbres du jeu. */
    public static List<Arbre> tous() {
        return Collections.unmodifiableList(TOUS);
    }

    public Forme forme() {
        return forme;
    }

    /** Numéro de la case de cet état (0 : le pied) ; une grande forme a quelques états de trop, après la dernière case : {@link #nombre()} ou plus. */
    public int numero(BlockState s) {
        return dizaine == null ? s.getValue(caseN) : s.getValue(dizaine) * 10 + s.getValue(caseN);
    }

    /** Le même état, pour la case k. */
    private BlockState avecCase(BlockState s, int k) {
        return dizaine == null ? s.setValue(caseN, k) : s.setValue(dizaine, k / 10).setValue(caseN, k % 10);
    }

    /** Vrai pour une case du tronc (celle que l'on frappe), faux pour le feuillage. */
    public static boolean estTronc(BlockState s) {
        return s.getBlock() instanceof Arbre a && a.numero(s) < a.forme.troncs();
    }

    /** Pied de l'arbre auquel appartient cette case (la position elle-même si ce n'est pas un arbre) ; ne lit pas le monde. */
    public static BlockPos pied(BlockState s, BlockPos p) {
        return s.getBlock() instanceof Arbre a && a.numero(s) < a.places.length ? a.decaler(p, s.getValue(FACING), a.numero(s), -1) : p;
    }

    /** État de la case k de cet arbre, tourné vers f. */
    public BlockState etat(Direction f, int k) {
        return avecCase(defaultBlockState().setValue(FACING, f), k);
    }

    /** La souche que laisse cet arbre (même tronc, coupé à un demi-bloc), null s'il n'en laisse pas. */
    @javax.annotation.Nullable
    public Souche souche() {
        return Souche.de(this);
    }

    /** Nombre de cases ; la case k d'un arbre dont le pied est en « pied » est en {@link #place}. */
    public int nombre() {
        return places.length;
    }

    public BlockPos place(BlockPos pied, Direction f, int k) {
        return decaler(pied, f, k, 1);
    }

    /** Places de toutes les cases d'un arbre, le tronc d'abord, de bas en haut. */
    public List<BlockPos> cases(BlockPos pied, Direction f) {
        List<BlockPos> l = new ArrayList<>(places.length);
        for (int k = 0; k < places.length; k++) l.add(decaler(pied, f, k, 1));
        return l;
    }

    /** Le tronc a-t-il la place (cases remplaçables) ? Le feuillage, lui, se pose où il peut. */
    public boolean tient(LevelReader l, BlockPos pied, Direction f) {
        for (int k = 0; k < forme.troncs(); k++) {
            if (!l.getBlockState(decaler(pied, f, k, 1)).canBeReplaced()) return false;
        }
        return true;
    }

    /** Pose l'arbre entier (sans rien écraser d'autre que de l'air, de l'herbe…) ; faux, et rien n'est posé, si le tronc n'a pas la place. */
    public boolean poser(LevelAccessor l, BlockPos pied, Direction f, int drapeaux) {
        if (!tient(l, pied, f)) return false;
        for (int k = 0; k < places.length; k++) {
            BlockPos o = decaler(pied, f, k, 1);
            if (l.getBlockState(o).canBeReplaced()) l.setBlock(o, etat(f, k), drapeaux);
        }
        return true;
    }

    /** Retire l'arbre entier dont le pied est en « pied » (ses propres cases seulement, sans rien lâcher). */
    public void retirer(LevelAccessor l, BlockPos pied, Direction f, int drapeaux) {
        for (int k = places.length - 1; k >= 0; k--) {
            BlockPos o = decaler(pied, f, k, 1);
            if (l.getBlockState(o) == etat(f, k)) l.setBlock(o, eaux[k] ? Blocks.WATER.defaultBlockState() : Blocks.AIR.defaultBlockState(), drapeaux);
        }
    }

    /** Ton du feuillage (couleur multipliée) : un par arbre, tiré de la place du pied. */
    public static int ton(BlockState s, BlockPos p) {
        if (!(s.getBlock() instanceof Arbre a)) return -1;
        BlockPos b = pied(s, p);
        return a.forme.tons()[(int) Math.floorMod(Mth.getSeed(b.getX(), 0, b.getZ()), (long) a.forme.tons().length)];
    }

    // ------------------------------------------------------------------ interne
    /** Place de la case k depuis le pied (sens 1), ou du pied depuis la case k (sens -1). */
    private BlockPos decaler(BlockPos p, Direction f, int k, int sens) {
        int[] d = places[k];
        int x = sens * d[0], y = sens * d[1], z = sens * d[2];
        return switch (f) {
            case EAST -> p.offset(-z, y, x);
            case SOUTH -> p.offset(-x, y, -z);
            case WEST -> p.offset(z, y, -x);
            default -> p.offset(x, y, z);
        };
    }

    private VoxelShape tronc(BlockState s) {
        int k = numero(s);
        return k >= places.length || troncs[k] == null ? Shapes.empty() : troncs[k][s.getValue(FACING).get2DDataValue()];
    }

    // ------------------------------------------------------------------ pose et retrait à la main
    @Override
    public BlockState getStateForPlacement(BlockPlaceContext c) {
        Direction f = c.getHorizontalDirection().getOpposite();
        if (eaux[0] && !c.getLevel().getFluidState(c.getClickedPos()).isSourceOfType(Fluids.WATER)) return null;
        return tient(c.getLevel(), c.getClickedPos(), f) ? etat(f, 0) : null;
    }

    @Override
    public void setPlacedBy(Level l, BlockPos p, BlockState s, LivingEntity e, ItemStack st) {
        if (l.isClientSide || numero(s) != 0) return;
        for (int k = 1; k < places.length; k++) {
            BlockPos o = decaler(p, s.getValue(FACING), k, 1);
            if (l.getBlockState(o).canBeReplaced()) l.setBlock(o, avecCase(s, k), 3);
        }
    }

    /**
     * « deplace » (drapeau 64 de setBlock) : l'arbre est retiré ou remplacé d'un seul coup par HeraliZ Récolte, chaque case s'en va seule. Une case du feuillage
     * dont un vrai bloc prend la place (pièce de base, coffre) part seule aussi. Tout le reste (créatif, commande) emporte l'arbre entier.
     */
    @Override
    public void onRemove(BlockState s, Level l, BlockPos p, BlockState neuf, boolean deplace) {
        super.onRemove(s, l, p, neuf, deplace);
        if (l.isClientSide || deplace || neuf.is(this)) return;
        BlockPos pied = pied(s, p);
        if (!neuf.isAir() && !estTronc(s)) {
            Suivi q = suivi;
            if (q != null) q.casePrise(l, pied, s, p);
            return;
        }
        retirer(l, pied, s.getValue(FACING), 35 | 64);
        disparu(l, pied, s, neuf);
    }

    /** Un objet posé (coffre, caisse) peut prendre la place du feuillage, jamais celle du tronc ; l'eau n'emporte rien. */
    @Override
    public boolean canBeReplaced(BlockState s, BlockPlaceContext c) {
        return !estTronc(s);
    }

    @Override
    public boolean canBeReplaced(BlockState s, Fluid f) {
        return false;
    }

    /** L'eau qui coule contourne les arbres, les buissons et les roseaux : sans cela, elle prendrait la place du feuillage que l'on traverse. */
    @Override
    public boolean canPlaceLiquid(BlockGetter l, BlockPos p, BlockState s, Fluid f) {
        return false;
    }

    @Override
    public boolean placeLiquid(LevelAccessor l, BlockPos p, BlockState s, FluidState f) {
        return false;
    }

    @Override
    public FluidState getFluidState(BlockState s) {
        int k = numero(s);
        return k < eaux.length && eaux[k] ? Fluids.WATER.getSource(false) : super.getFluidState(s);
    }

    /** Une explosion ne mange pas la forêt, et le feuillage ne l'arrête pas. */
    @Override
    public void onBlockExploded(BlockState s, Level l, BlockPos p, Explosion e) {}

    @Override
    public float getExplosionResistance(BlockState s, BlockGetter l, BlockPos p, Explosion e) {
        return estTronc(s) ? super.getExplosionResistance(s, l, p, e) : 0.0f;
    }

    @Override
    public BlockState rotate(BlockState s, Rotation r) {
        return s.setValue(FACING, r.rotate(s.getValue(FACING)));
    }

    // ------------------------------------------------------------------ formes, lumière, sons
    @Override
    public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
        return tronc(s);
    }

    @Override
    public VoxelShape getCollisionShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
        return tronc(s);
    }

    @Override
    public VoxelShape getVisualShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
        return Shapes.empty();
    }

    @Override
    public RenderShape getRenderShape(BlockState s) {
        return numero(s) >= places.length || vides[numero(s)] ? RenderShape.INVISIBLE : RenderShape.MODEL;
    }

    @Override
    public boolean propagatesSkylightDown(BlockState s, BlockGetter l, BlockPos p) {
        return true;
    }

    @Override
    public float getShadeBrightness(BlockState s, BlockGetter l, BlockPos p) {
        return 1.0f;
    }

    /** Les zombies contournent le tronc et traversent le feuillage. */
    @Override
    public boolean isPathfindable(BlockState s, BlockGetter l, BlockPos p, PathComputationType t) {
        return tronc(s).isEmpty();
    }

    @Override
    public SoundType getSoundType(BlockState s, LevelReader l, BlockPos p, Entity e) {
        return tronc(s).isEmpty() ? SoundType.GRASS : soundType;
    }
}
