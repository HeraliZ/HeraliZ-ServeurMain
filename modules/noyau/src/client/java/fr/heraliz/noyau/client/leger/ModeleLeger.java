package fr.heraliz.noyau.client.leger;

import fr.heraliz.noyau.AffichageConfig;
import java.util.ArrayList;
import java.util.List;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.client.ChunkRenderTypeSet;
import net.minecraftforge.client.model.BakedModelWrapper;
import net.minecraftforge.client.model.data.ModelData;
import net.minecraftforge.client.model.data.ModelProperty;

/**
 * Un modèle et ses versions de loin. Laquelle ? Demandé une fois par bloc quand un morceau de carte se construit ({@link Morceaux}), jamais à
 * chaque image. Objet en main, dans l'inventaire, éclats d'un bloc cassé : toujours le modèle entier.
 */
public final class ModeleLeger extends BakedModelWrapper<BakedModel> {
    private static final ModelProperty<Integer> NIVEAU = new ModelProperty<>();
    /** Niveau d'une case d'arbre qui en dessine deux à la fois ({@link Morceaux#versions}) : cette valeur, plus un bit par version. */
    private static final int PLUSIEURS = 8;
    private static final ModelData[] DONNEES = new ModelData[2 * PLUSIEURS];

    static {
        for (int n = 0; n < DONNEES.length; n++) DONNEES[n] = ModelData.builder().with(NIVEAU, n).build();
    }

    final Famille famille;
    /** Morceau d'arbre : il suit le pied de son arbre. */
    private final boolean arbre;
    /** Version de loin et version d'horizon (null : comme la précédente). */
    private volatile BakedModel loin, horizon;
    private volatile Cartes.Gabarit gabarit = Cartes.Gabarit.GRAND;
    /** Sa version légère est encore en calcul. */
    private volatile boolean attend;
    /** Objet long (barque, comptoir) : son bloc peut être caché et le reste se voir ; de près, toujours en entier. */
    private volatile boolean allonge;
    /** Très grand objet (avion, remorque, but de football) : à la distance des meubles, l'échange se verrait ; en entier jusqu'à celle des petits objets retirés. */
    private volatile boolean immense;
    /** Modèle OBJ (meuble, conteneur, véhicule) : le serveur peut les redemander tous en entier à toute distance ({@link AffichageConfig#meublesLegers}). */
    private volatile boolean obj;
    private final ModeleFige rien;
    /** Case d'arbre : versions où elle a des faces, un bit chacune (-1 : pas encore regardé). */
    private volatile int contenu = -1;
    /** Nombre de faces de chaque version (0 : pas encore compté), pour {@code /legers}. */
    private final int[] faces = new int[4];

    ModeleLeger(BakedModel entier, Famille famille, boolean arbre, BakedModel loin, BakedModel horizon, boolean attend) {
        super(entier);
        this.famille = famille;
        this.arbre = arbre;
        this.loin = loin;
        this.horizon = horizon;
        this.attend = attend;
        this.rien = ModeleFige.vide(entier);
    }

    /**
     * Sa version légère est prête (null : il n'en aura pas). Petit objet : plus rien à l'horizon s'il est sous un toit ; à plat par terre : plus rien
     * même dehors.
     */
    void prete(BakedModel version, Cartes.Gabarit gabarit, float taille, boolean obj) {
        this.obj = obj;
        loin = version;
        this.gabarit = gabarit;
        allonge = taille > 2.4f;
        immense = taille > 3;
        attend = false;
        faces[Morceaux.LOIN] = faces[Morceaux.HORIZON] = 0;
    }

    BlockPos pied(BlockState s, BlockPos pos) {
        return arbre ? Legers.pied(s, pos) : pos;
    }

    private boolean entierPartout() {
        return obj && !AffichageConfig.meublesLegers;
    }

    /** Trop grand pour sa version légère, à cet endroit ? */
    private boolean tropGrand(BlockPos pos) {
        return immense || allonge && Morceaux.pres(pos, famille);
    }

    /** Version dessinée en ce moment en pos ({@code /legers}). */
    int dessinee(BlockState s, BlockPos pos) {
        if (entierPartout()) return Morceaux.ENTIER;
        int n = Morceaux.dessine(pos, pied(s, pos), famille);
        return n == Morceaux.LOIN && tropGrand(pos) ? Morceaux.ENTIER : n;
    }

    int compte(int n) {
        BakedModel m = version(n);
        if (m == rien) return 0;
        if (faces[n] == 0) faces[n] = Legers.toutes(m).size();
        return faces[n];
    }

    BakedModel version(int n) {
        BakedModel m = n == Morceaux.CACHE ? rien : n == Morceaux.HORIZON ? horizon : null;
        if (m == null && n >= Morceaux.LOIN) m = loin;
        return m == null ? originalModel : m;
    }

    static int niveau(ModelData d) {
        if (d == ModelData.EMPTY) return 0;
        for (int n = 1; n < 4; n++) if (d == DONNEES[n]) return n;
        Integer v = d.get(NIVEAU);
        return v == null ? 0 : v;
    }

    private int contenu(BlockState s) {
        int c = contenu;
        if (c < 0) {
            c = 0;
            RandomSource r = RandomSource.create(42);
            for (int n = 0; n < 3; n++) if (!version(n).getRenderTypes(s, r, ModelData.EMPTY).isEmpty()) c |= 1 << n;
            contenu = c;
        }
        return c;
    }

    @Override
    public ModelData getModelData(BlockAndTintGetter monde, BlockPos pos, BlockState s, ModelData d) {
        if (entierPartout()) return originalModel.getModelData(monde, pos, s, d);
        int n;
        if (arbre) {
            int c = contenu(s), v = c == 0 ? 0 : Morceaux.versions(pos, pied(s, pos), c) & c;
            n = v == 0 ? Morceaux.CACHE : (v & v - 1) == 0 ? Integer.numberOfTrailingZeros(v) : PLUSIEURS | v;
        } else {
            n = Morceaux.niveau(pos, famille, attend);
        }
        if (n == Morceaux.LOIN && tropGrand(pos)) n = Morceaux.ENTIER;
        if (n == 0) return originalModel.getModelData(monde, pos, s, d);
        if (n == Morceaux.HORIZON && gabarit != Cartes.Gabarit.GRAND) n = gabarit == Cartes.Gabarit.PLAT || Morceaux.sousUnToit(pos) ? Morceaux.CACHE : Morceaux.LOIN;
        return d == ModelData.EMPTY ? DONNEES[n] : d.derive().with(NIVEAU, n).build();
    }

    @Override
    public List<BakedQuad> getQuads(BlockState s, Direction cote, RandomSource r, ModelData d, RenderType passe) {
        int n = niveau(d);
        if (n < PLUSIEURS) return version(n).getQuads(s, cote, r, d, passe);
        List<BakedQuad> l = new ArrayList<>();
        for (int v = 0; v < 3; v++) if ((n >> v & 1) != 0) l.addAll(version(v).getQuads(s, cote, r, d, passe));
        return l;
    }

    @Override
    public ChunkRenderTypeSet getRenderTypes(BlockState s, RandomSource r, ModelData d) {
        int n = niveau(d);
        if (n < PLUSIEURS) return version(n).getRenderTypes(s, r, d);
        ChunkRenderTypeSet t = ChunkRenderTypeSet.none();
        for (int v = 0; v < 3; v++) if ((n >> v & 1) != 0) t = ChunkRenderTypeSet.union(t, version(v).getRenderTypes(s, r, d));
        return t;
    }
}
