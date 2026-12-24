package fr.heraliz.noyau.client.leger;

import fr.heraliz.noyau.HeralizNoyau;
import java.util.List;
import java.util.Map;
import net.minecraft.client.renderer.RenderType;
import net.minecraft.client.renderer.block.BlockModelShaper;
import net.minecraft.client.renderer.block.model.BakedQuad;
import net.minecraft.client.resources.model.BakedModel;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.core.registries.BuiltInRegistries;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.util.RandomSource;
import net.minecraft.world.level.BlockAndTintGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.block.state.properties.Property;
import net.minecraftforge.client.ChunkRenderTypeSet;
import net.minecraftforge.client.model.BakedModelWrapper;
import net.minecraftforge.client.model.data.ModelData;
import net.minecraftforge.client.model.data.ModelProperty;

/**
 * Herbes, fougères, fleurs et plantes d'eau (24/12) : des images presque vides, chères à dessiner pour ce qu'on en voit. Toutes de près, une sur deux
 * un peu plus loin, plus aucune au-delà ({@link Famille#PLANTES}). La couche de sol qui porte une touffe reste toujours. Choix fait par morceau de
 * carte ({@link Morceaux}), jamais à chaque image.
 */
final class Plantes {
    private Plantes() {}

    private static final List<Block> SEULES = List.of(Blocks.GRASS, Blocks.FERN, Blocks.TALL_GRASS, Blocks.LARGE_FERN, Blocks.DEAD_BUSH, Blocks.DANDELION, Blocks.POPPY,
            Blocks.BLUE_ORCHID, Blocks.ALLIUM, Blocks.AZURE_BLUET, Blocks.RED_TULIP, Blocks.ORANGE_TULIP, Blocks.WHITE_TULIP, Blocks.PINK_TULIP, Blocks.OXEYE_DAISY,
            Blocks.CORNFLOWER, Blocks.LILY_OF_THE_VALLEY, Blocks.SUNFLOWER, Blocks.LILAC, Blocks.ROSE_BUSH, Blocks.PEONY, Blocks.SWEET_BERRY_BUSH, Blocks.BROWN_MUSHROOM,
            Blocks.RED_MUSHROOM, Blocks.SEAGRASS, Blocks.TALL_SEAGRASS, Blocks.KELP, Blocks.KELP_PLANT);
    /** Touffe dans la même case qu'une couche de sol : de loin, la couche seule, « couche_&lt;sol&gt; » de même niveau. */
    private static final ResourceLocation TOUFFE = new ResourceLocation("heraliz_decors", "couche_touffe");

    static void remplacer(Map<ResourceLocation, BakedModel> m) {
        for (Block b : SEULES) {
            for (BlockState s : b.getStateDefinition().getPossibleStates()) {
                m.computeIfPresent(BlockModelShaper.stateToModelLocation(s), (k, entier) -> new Modele(entier, null, s));
            }
        }
        Block touffe = BuiltInRegistries.BLOCK.getOptional(TOUFFE).orElse(null);
        if (touffe == null) return;
        for (BlockState s : touffe.getStateDefinition().getPossibleStates()) {
            BlockState sol = sol(s);
            BakedModel couche = sol == null ? null : m.get(BlockModelShaper.stateToModelLocation(sol));
            if (couche != null) m.computeIfPresent(BlockModelShaper.stateToModelLocation(s), (k, entier) -> new Modele(entier, couche, sol));
        }
    }

    /** La couche de sol seule, ou null si ses propriétés ont changé de nom : la touffe se voit alors à toute distance. */
    private static BlockState sol(BlockState s) {
        try {
            Property<?> sorte = s.getBlock().getStateDefinition().getProperty("sol"), niveau = s.getBlock().getStateDefinition().getProperty("niveau");
            Block b = BuiltInRegistries.BLOCK.getOptional(new ResourceLocation(TOUFFE.getNamespace(), "couche_" + nom(s, sorte))).orElseThrow();
            return poser(b.defaultBlockState(), b.getStateDefinition().getProperty("niveau"), nom(s, niveau));
        } catch (RuntimeException ex) {
            HeralizNoyau.LOG.warn("Couche seule introuvable pour {}", s, ex);
            return null;
        }
    }

    private static <T extends Comparable<T>> String nom(BlockState s, Property<T> p) {
        return p.getName(s.getValue(p));
    }

    private static <T extends Comparable<T>> BlockState poser(BlockState s, Property<T> p, String valeur) {
        return s.setValue(p, p.getValue(valeur).orElseThrow());
    }

    private static final class Modele extends BakedModelWrapper<BakedModel> {
        private static final ModelProperty<Boolean> CACHEE = new ModelProperty<>();
        private static final ModelData SANS = ModelData.builder().with(CACHEE, true).build();
        /** Ce qui reste sans la plante : la couche de sol, ou null (rien). */
        private final BakedModel sol;
        private final BlockState etat;

        private Modele(BakedModel entier, BakedModel sol, BlockState etat) {
            super(entier);
            this.sol = sol;
            this.etat = etat;
        }

        /** Une plante sur deux, toujours les mêmes ; les deux moitiés d'une herbe haute ensemble. */
        private static boolean gardee(BlockPos p) {
            int h = p.getX() * 374761393 + p.getZ() * 668265263;
            return ((h ^ h >>> 13) * 1274126177 >>> 16 & 1) == 0;
        }

        @Override
        public ModelData getModelData(BlockAndTintGetter monde, BlockPos pos, BlockState s, ModelData d) {
            int n = Morceaux.niveau(pos, pos, Famille.PLANTES, false);
            return n == Morceaux.ENTIER || n == Morceaux.LOIN && gardee(pos) ? originalModel.getModelData(monde, pos, s, d) : SANS;
        }

        @Override
        public List<BakedQuad> getQuads(BlockState s, Direction cote, RandomSource r, ModelData d, RenderType passe) {
            if (!d.has(CACHEE)) return originalModel.getQuads(s, cote, r, d, passe);
            return sol == null ? List.of() : sol.getQuads(etat, cote, r, ModelData.EMPTY, passe);
        }

        @Override
        public ChunkRenderTypeSet getRenderTypes(BlockState s, RandomSource r, ModelData d) {
            if (!d.has(CACHEE)) return originalModel.getRenderTypes(s, r, d);
            return sol == null ? ChunkRenderTypeSet.none() : sol.getRenderTypes(etat, r, ModelData.EMPTY);
        }
    }
}
