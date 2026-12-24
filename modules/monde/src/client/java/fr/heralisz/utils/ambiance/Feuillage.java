package fr.heralisz.utils.ambiance;

import fr.heralisz.utils.HeraliszUtils;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.BlockModelShaper;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.renderer.texture.MissingTextureAtlasSprite;
import net.minecraft.client.renderer.texture.TextureAtlasSprite;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.LeavesBlock;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraftforge.api.distmarker.Dist;
import net.minecraftforge.client.ChunkRenderTypeSet;
import net.minecraftforge.client.event.ModelEvent;
import net.minecraftforge.client.model.BakedModelWrapper;
import net.minecraftforge.client.model.data.ModelData;
import net.minecraftforge.client.model.data.ModelProperty;
import net.minecraftforge.eventbus.api.SubscribeEvent;
import net.minecraftforge.fml.common.Mod;
import org.jetbrains.annotations.NotNull;
import org.jetbrains.annotations.Nullable;

/**
 * Vraies feuilles (24/12, demande du propriétaire : « les feuilles, on voit vraiment à travers ») : plus de cubes, mais des rameaux
 * ajourés, plus larges que le bloc et penchés, choisis d'après les blocs voisins ({@link Touffes}). Deux rameaux pour une pointe, un seul
 * dès que deux voisins couvrent la vue, trois plus petits pour un buisson, rien pour une feuille cachée : moins de faces que les cubes.
 * La neige posée sur un arbre devient un paquet irrégulier sur le rameau.
 * <p>
 * Le choix se fait quand un morceau de carte se construit, jamais à chaque image, et sans rien créer : toutes les poses sont prêtes au
 * chargement. Même dessin en Performance et en Qualité (type « cutout_mipped » imposé) : aucun réglage ne donne d'avantage. Seulement
 * sur la carte de loot : spawn, casino, arènes et tutoriel gardent leurs feuilles, comme la feuille tenue en main et les éclats d'un
 * bloc cassé. Le bloc, sa collision et le serveur ne changent pas. Images : heraliz_terrain, textures/block/leaves/touffe_* ; s'il en
 * manque une, tout reste comme avant.
 */
@Mod.EventBusSubscriber(modid = HeraliszUtils.MODID, bus = Mod.EventBusSubscriber.Bus.MOD, value = Dist.CLIENT)
public final class Feuillage {
    /** Tout couper d'un coup (cubes de feuilles et plaques de neige d'avant) : false. Largeur et nombre des rameaux : {@link Touffes}. */
    private static final boolean ACTIF = true;
    /** Arbres : bloc, genre ({@link Touffes#EPICEA}, {@link Touffes#FEUILLU}), image, teinté par le jeu ou non (couleur dans l'image). */
    private static final Arbre[] ARBRES = {new Arbre(Blocks.SPRUCE_LEAVES, Touffes.EPICEA, 0, true), new Arbre(Blocks.BIRCH_LEAVES, Touffes.FEUILLU, 2, true),
            new Arbre(Blocks.OAK_LEAVES, Touffes.FEUILLU, 3, true), new Arbre(Blocks.DARK_OAK_LEAVES, Touffes.FEUILLU, 3, true),
            new Arbre(Blocks.JUNGLE_LEAVES, Touffes.FEUILLU, 3, true), new Arbre(Blocks.ACACIA_LEAVES, Touffes.FEUILLU, 3, true),
            new Arbre(Blocks.MANGROVE_LEAVES, Touffes.FEUILLU, 3, true), new Arbre(Blocks.AZALEA_LEAVES, Touffes.FEUILLU, 4, false),
            new Arbre(Blocks.FLOWERING_AZALEA_LEAVES, Touffes.FEUILLU, 5, false)};
    private static final int POSES = Touffes.DIRECTIONS * Touffes.TIRAGES;
    private static final Direction[] COTES = {Direction.UP, Direction.NORTH, Direction.SOUTH, Direction.WEST, Direction.EAST, Direction.DOWN};
    /** Le dessin choisi pour un bloc : ses faces, et le côté sous lequel elles sont rendues (null : toujours dessinées). */
    private static final ModelProperty<Dessin> DESSIN = new ModelProperty<>();
    private static final ModelData RIEN = donnee(List.of(), null);

    private record Arbre(Block bloc, int genre, int image, boolean teinte) {}

    private record Dessin(List<BakedQuad> faces, @Nullable Direction cote) {}

    private Feuillage() {}

    private static ModelData donnee(List<BakedQuad> faces, @Nullable Direction cote) {
        return ModelData.builder().with(DESSIN, new Dessin(faces, cote)).build();
    }

    private static ResourceLocation image(String nom) {
        return new ResourceLocation(HeraliszUtils.MODID, "block/leaves/touffe_" + nom);
    }

    @SubscribeEvent
    public static void modeles(ModelEvent.RegisterAdditional e) {
        if (!ACTIF) return;
        for (String n : Touffes.IMAGES) {
            e.register(image(n));                                        // modèle vide : il ne sert qu'à trouver l'image
        }
    }

    @SubscribeEvent
    public static void remplacer(ModelEvent.ModifyBakingResult e) {
        if (!ACTIF) return;
        try {
            Map<ResourceLocation, BakedModel> m = e.getModels();
            TextureAtlasSprite[] images = new TextureAtlasSprite[Touffes.IMAGES.length];
            for (int i = 0; i < images.length; i++) {
                BakedModel b = m.get(image(Touffes.IMAGES[i]));
                images[i] = b == null ? null : b.getParticleIcon(ModelData.EMPTY);
                if (images[i] == null || MissingTextureAtlasSprite.getLocation().equals(images[i].contents().name())) {
                    HeraliszUtils.LOG.warn("Vraies feuilles : image {} absente, les arbres gardent leurs cubes", Touffes.IMAGES[i]);
                    return;
                }
            }
            for (Arbre a : ARBRES) {
                ModelData[] poses = poses(a, images);
                for (BlockState s : a.bloc.getStateDefinition().getPossibleStates()) {
                    m.computeIfPresent(BlockModelShaper.stateToModelLocation(s), (k, avant) -> new Feuilles(avant, poses));
                }
            }
            for (BlockState s : Blocks.SNOW.getStateDefinition().getPossibleStates()) {
                m.computeIfPresent(BlockModelShaper.stateToModelLocation(s), (k, avant) -> new CoucheNeige(avant));
            }
            ModelData[] paquets = paquets(images);
            for (BlockState s : Blocks.SNOW_BLOCK.getStateDefinition().getPossibleStates()) {
                m.computeIfPresent(BlockModelShaper.stateToModelLocation(s), (k, avant) -> new BlocNeige(avant, paquets));
            }
        } catch (RuntimeException ex) {
            HeraliszUtils.LOG.error("Vraies feuilles indisponibles, les arbres gardent leurs cubes", ex);
        }
    }

    // ------------------------------------------------------------------------------------------------ poses
    /** Toutes les poses d'un arbre : [(cas x 2 + neige) x 128 + pose]. */
    private static ModelData[] poses(Arbre a, TextureAtlasSprite[] images) {
        ModelData[] o = new ModelData[3 * 2 * POSES];
        for (int cas = 0; cas < 3; cas++) {
            double[][] plans = Touffes.plans(cas, a.genre);
            for (int p = 0; p < POSES; p++) {
                List<BakedQuad> l = new ArrayList<>();
                faces(l, Touffes.pose(plans, a.image, p), images, a.teinte);
                o[cas * 2 * POSES + p] = donnee(List.copyOf(l), null);
                faces(l, Touffes.pose(Touffes.NEIGE, Touffes.IMAGE_NEIGE, p), images, false);
                o[(cas * 2 + 1) * POSES + p] = donnee(List.copyOf(l), null);
            }
        }
        return o;
    }

    /** Paquets de neige : [côté x 128 + pose] ; un bloc plein est noir en lui-même, la lumière vient donc du côté libre. */
    private static ModelData[] paquets(TextureAtlasSprite[] images) {
        ModelData[] o = new ModelData[COTES.length * POSES];
        for (int p = 0; p < POSES; p++) {
            List<BakedQuad> l = new ArrayList<>();
            faces(l, Touffes.pose(Touffes.PAQUET, Touffes.IMAGE_NEIGE, p), images, false);
            for (int c = 0; c < COTES.length; c++) {
                o[c * POSES + p] = donnee(List.copyOf(l), COTES[c]);
            }
        }
        return o;
    }

    /** Deux faces par rameau (une par côté) : le jeu ne dessine que celle qu'on regarde. */
    private static void faces(List<BakedQuad> sortie, float[][] rameaux, TextureAtlasSprite[] images, boolean teinte) {
        for (float[] r : rameaux) {
            TextureAtlasSprite s = images[(int) r[0]];
            float bord = s.uvShrinkRatio();                              // comme les modèles du jeu : jamais un point de l'image voisine
            for (int cote = 0; cote < 2; cote++) {
                int[] v = new int[32];                                   // position (3), couleur, u, v, lumière, normale
                for (int i = 0; i < 4; i++) {
                    int k = 1 + 7 * (cote == 0 ? i : 3 - i), j = i * 8, c = Math.round(255 * Math.min(1f, r[k + 5 + cote]));
                    v[j] = Float.floatToRawIntBits(r[k]);
                    v[j + 1] = Float.floatToRawIntBits(r[k + 1]);
                    v[j + 2] = Float.floatToRawIntBits(r[k + 2]);
                    v[j + 3] = 0xFF000000 | c << 16 | c << 8 | c;
                    v[j + 4] = Float.floatToRawIntBits(s.getU(16 * dansImage(r[k + 3], bord)));
                    v[j + 5] = Float.floatToRawIntBits(s.getV(16 * dansImage(r[k + 4], bord)));
                }
                sortie.add(new BakedQuad(v, teinte ? 0 : -1, cote == 0 ? Direction.UP : Direction.DOWN, s, false, false));
            }
        }
    }

    private static float dansImage(float u, float bord) {
        float v = Math.max(0f, Math.min(1f, u));
        return v + (0.5f - v) * bord;
    }

    // ------------------------------------------------------------------------------------------------ choix d'après les voisins
    private static boolean feuille(BlockState s) {
        return s.getBlock() instanceof LeavesBlock;
    }

    private static ModelData choisir(BlockAndTintGetter l, BlockPos ici, ModelData[] poses) {
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        int libres = 0, est = 0, sud = 0;
        boolean solDessous = false, feuilleDessous = false, neige = false, dessusLibre = false;
        for (Direction d : COTES) {
            BlockState s = l.getBlockState(p.setWithOffset(ici, d));
            boolean f = feuille(s), plein = !f && s.isSolidRender(l, p);
            if (d == Direction.DOWN) {
                solDessous = plein;
                feuilleDessous = f;
            } else if (d == Direction.UP) {
                neige = s.is(Blocks.SNOW);
            }
            if (!f && !plein) {
                dessusLibre |= d == Direction.UP;
                libres++;
                est += d.getStepX();
                sud += d.getStepZ();
            }
        }
        if (libres == 0) return RIEN;
        boolean buisson = solDessous || feuilleDessous && l.getBlockState(p.setWithOffset(ici, 0, -2, 0)).isSolidRender(l, p);
        if (libres <= Touffes.SEUIL_RIEN && !dessusLibre && !buisson) return RIEN;
        int cas = buisson ? Touffes.BUISSON : libres >= Touffes.SEUIL_POINTE ? Touffes.POINTE : Touffes.BORD;
        return poses[(cas * 2 + (neige ? 1 : 0)) * POSES + Touffes.pose(Touffes.choix(ici.getX(), ici.getY(), ici.getZ()), est, sud)];
    }

    /** Neige accrochée dans un arbre : rien de plein dessous, une feuille à côté. */
    private static boolean dansUnArbre(BlockAndTintGetter l, BlockPos ici) {
        BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
        if (l.getBlockState(p.setWithOffset(ici, Direction.DOWN)).isSolidRender(l, p)) return false;
        for (Direction d : COTES) {
            if (feuille(l.getBlockState(p.setWithOffset(ici, d)))) return true;
        }
        return false;
    }

    // ------------------------------------------------------------------------------------------------ modèles
    private abstract static class Remplace extends BakedModelWrapper<BakedModel> {
        private static final ChunkRenderTypeSet RAMEAUX = ChunkRenderTypeSet.of(RenderType.cutoutMipped());

        Remplace(BakedModel avant) {
            super(avant);
        }

        /** Le dessin de cet endroit, ou null : comme avant. */
        abstract @Nullable ModelData choix(BlockAndTintGetter l, BlockPos p);

        @Override
        public @NotNull ModelData getModelData(@NotNull BlockAndTintGetter l, @NotNull BlockPos p, @NotNull BlockState s, @NotNull ModelData d) {
            ModelData c = Branches.surLaCarte() ? choix(l, p) : null;
            return c != null ? c : super.getModelData(l, p, s, d);
        }

        @Override
        public @NotNull List<BakedQuad> getQuads(@Nullable BlockState s, @Nullable Direction cote, @NotNull RandomSource r, @NotNull ModelData d, @Nullable RenderType t) {
            Dessin q = d.get(DESSIN);
            return q == null ? super.getQuads(s, cote, r, d, t) : cote == q.cote ? q.faces : List.of();
        }

        @Override
        public @NotNull ChunkRenderTypeSet getRenderTypes(@NotNull BlockState s, @NotNull RandomSource r, @NotNull ModelData d) {
            return d.has(DESSIN) ? RAMEAUX : super.getRenderTypes(s, r, d);
        }

        /** Rameaux : lumière du bloc, sans ombrage des coins (il est dans la couleur des sommets). */
        @Override
        public boolean useAmbientOcclusion(@NotNull BlockState s, @NotNull RenderType t) {
            return t != RenderType.cutoutMipped() && super.useAmbientOcclusion(s, t);
        }
    }

    private static final class Feuilles extends Remplace {
        private final ModelData[] poses;

        Feuilles(BakedModel avant, ModelData[] poses) {
            super(avant);
            this.poses = poses;
        }

        @Override
        ModelData choix(BlockAndTintGetter l, BlockPos p) {
            return choisir(l, p, poses);
        }
    }

    /** Couche de neige : rien au-dessus d'une feuille (le rameau porte sa neige) ni d'une neige accrochée dans un arbre. */
    private static final class CoucheNeige extends Remplace {
        CoucheNeige(BakedModel avant) {
            super(avant);
        }

        @Override
        @Nullable ModelData choix(BlockAndTintGetter l, BlockPos p) {
            BlockPos bas = p.below();
            BlockState s = l.getBlockState(bas);
            return feuille(s) || s.is(Blocks.SNOW_BLOCK) && dansUnArbre(l, bas) ? RIEN : null;
        }
    }

    /**
     * Bloc de neige : des paquets s'il est accroché dans un arbre. Un voisin plein cache la face qu'il lui tourne : il reste donc un cube
     * s'il touche autre chose qu'une neige pareille.
     */
    private static final class BlocNeige extends Remplace {
        private final ModelData[] paquets;

        BlocNeige(BakedModel avant, ModelData[] paquets) {
            super(avant);
            this.paquets = paquets;
        }

        @Override
        @Nullable ModelData choix(BlockAndTintGetter l, BlockPos ici) {
            if (!dansUnArbre(l, ici)) return null;
            BlockPos.MutableBlockPos p = new BlockPos.MutableBlockPos();
            int cote = -1;
            for (int i = 0; i < COTES.length; i++) {
                BlockState s = l.getBlockState(p.setWithOffset(ici, COTES[i]));
                if (!s.isSolidRender(l, p)) {
                    if (cote < 0) cote = i;
                } else if (!s.is(Blocks.SNOW_BLOCK) || !dansUnArbre(l, p.immutable())) {
                    return null;
                }
            }
            return cote < 0 ? null : paquets[cote * POSES + Touffes.pose(Touffes.choix(ici.getX(), ici.getY(), ici.getZ()), 0, 0)];
        }
    }
}
