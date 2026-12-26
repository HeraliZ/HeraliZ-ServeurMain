package fr.heraliz.decors;

import fr.heraliz.decors.bloc.Conduit;
import fr.heraliz.decors.bloc.Deco;
import net.minecraft.core.BlockPos;
import net.minecraft.core.Direction;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.Blocks;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.minecraftforge.registries.RegistryObject;

/**
 * Blocs de construction de la nouvelle île (24/12) : couvertures de toit (avec escalier et dalle), façades, sols envahis, intérieurs
 * (sols, murs, plafonds), charpentes ajourées et gros tuyaux.
 * Identifiants figés : ils sont posés partout sur la carte. Images, modèles, états et textes écrits par
 * {@code outils/blocs_construction.py} (même liste, même ordre). Blocs simples, aucun calcul ; rien n'est lâché quand on les casse.
 */
final class BlocsConstruction {
    private BlocsConstruction() {}

    /** Appelé par {@link Blocs}. */
    static void enregistrer() {
        // toits : cube, escalier et dalle
        toit("tuile_brune", MapColor.COLOR_BROWN, SoundType.DEEPSLATE_TILES, 1.6f);
        toit("tuile_grise", MapColor.STONE, SoundType.DEEPSLATE_TILES, 1.6f);
        toit("bardeau", MapColor.TERRACOTTA_LIGHT_GRAY, SoundType.WOOD, 1.6f);
        toit("tole_grise", MapColor.METAL, SoundType.METAL, 2.0f);
        toit("chaume", MapColor.TERRACOTTA_YELLOW, SoundType.GRASS, 0.8f);
        // façades
        cube("enduit_gris", MapColor.TERRACOTTA_WHITE, SoundType.STONE, 1.2f);
        cube("enduit_terre", MapColor.TERRACOTTA_LIGHT_GRAY, SoundType.STONE, 1.2f);
        cube("bardage_blanc", MapColor.QUARTZ, SoundType.WOOD, 1.6f);
        cube("bardage_gris", MapColor.TERRACOTTA_LIGHT_GRAY, SoundType.WOOD, 1.6f);
        cube("bardage_rouge", MapColor.TERRACOTTA_RED, SoundType.WOOD, 1.6f);
        cube("pierre_seche", MapColor.SAND, SoundType.STONE, 1.8f);
        cube("brique_claire", MapColor.TERRACOTTA_WHITE, SoundType.STONE, 1.6f);
        // sols envahis et sols de forêt
        Blocs.bloc("litiere", () -> new Sol(prop(MapColor.PODZOL, SoundType.ROOTED_DIRT, 0.6f)));
        Blocs.bloc("mousse_sol", () -> new Sol(prop(MapColor.COLOR_GREEN, SoundType.MOSS, 0.5f)));
        // toits enneigés (Belcourt, arctique) : escalier et dalle du bloc de neige de Minecraft
        Blocs.bloc("neige_escalier", () -> new StairBlock(Blocks.SNOW_BLOCK::defaultBlockState, prop(MapColor.SNOW, SoundType.SNOW, 0.4f)));
        Blocs.bloc("neige_dalle", () -> new SlabBlock(prop(MapColor.SNOW, SoundType.SNOW, 0.4f)));
        cube("bitume_fissure", MapColor.COLOR_BLACK, SoundType.STONE, 1.8f);
        cube("trottoir_envahi", MapColor.STONE, SoundType.STONE, 1.8f);
        // intérieurs : carrelages, sols souples, moquettes, parquets
        cube("carrelage_blanc", MapColor.QUARTZ, SoundType.DEEPSLATE_TILES, 1.4f);
        cube("carrelage_damier", MapColor.STONE, SoundType.DEEPSLATE_TILES, 1.4f);
        cube("carrelage_vert", MapColor.WARPED_WART_BLOCK, SoundType.DEEPSLATE_TILES, 1.4f);
        cube("linoleum_gris", MapColor.STONE, SoundType.PACKED_MUD, 1.0f);
        cube("linoleum_vert", MapColor.TERRACOTTA_CYAN, SoundType.PACKED_MUD, 1.0f);
        cube("moquette_grise", MapColor.COLOR_GRAY, SoundType.WOOL, 0.8f);
        cube("moquette_rouge", MapColor.COLOR_RED, SoundType.WOOL, 0.8f);
        cube("parquet_clair", MapColor.WOOD, SoundType.WOOD, 1.6f);
        cube("parquet_sombre", MapColor.PODZOL, SoundType.WOOD, 1.6f);
        // murs et plafonds
        cube("papier_peint_fleurs", MapColor.SAND, SoundType.STONE, 1.2f);
        cube("papier_peint_rayures", MapColor.CLAY, SoundType.STONE, 1.2f);
        cube("papier_peint_vert", MapColor.TERRACOTTA_GREEN, SoundType.STONE, 1.2f);
        cube("papier_peint_enfant", MapColor.COLOR_LIGHT_BLUE, SoundType.STONE, 1.2f);
        cube("lambris_blanc", MapColor.QUARTZ, SoundType.WOOD, 1.4f);
        cube("plafond_dalles", MapColor.QUARTZ, SoundType.WOOL, 0.8f);
        cube("beton_peint_vert", MapColor.COLOR_GREEN, SoundType.STONE, 1.8f);
        cube("beton_peint_bleu", MapColor.TERRACOTTA_LIGHT_BLUE, SoundType.STONE, 1.8f);
        cube("mur_serveurs", MapColor.METAL, SoundType.METAL, 2.0f);
        cube("sol_technique", MapColor.METAL, SoundType.METAL, 1.8f);
        // industrie
        cube("panneau_dore", MapColor.GOLD, SoundType.METAL, 1.8f);
        cube("panneau_cadrans", MapColor.METAL, SoundType.METAL, 1.8f);
        cube("panneau_synoptique", MapColor.WARPED_WART_BLOCK, SoundType.METAL, 1.8f);
        treillis("treillis_acier", MapColor.METAL);
        treillis("treillis_rouge", MapColor.COLOR_RED);
        tuyau("gros_tuyau_jaune", MapColor.COLOR_YELLOW);
        tuyau("gros_tuyau_gris", MapColor.METAL);
    }

    private static BlockBehaviour.Properties prop(MapColor c, SoundType son, float durete) {
        return BlockBehaviour.Properties.of().mapColor(c).strength(durete, 6.0f).sound(son).noLootTable();
    }

    private static RegistryObject<Block> cube(String nom, MapColor c, SoundType son, float durete) {
        return Blocs.bloc(nom, () -> new Block(prop(c, son, durete)));
    }

    /** Sol de forêt : pas d'ombre de coin autour de lui, comme les couches de sol ({@link fr.heraliz.decors.bloc.Couche}) : une pente reste d'un seul tenant. */
    private static final class Sol extends Block {
        Sol(BlockBehaviour.Properties p) {
            super(p);
        }

        @Override
        public float getShadeBrightness(BlockState s, BlockGetter l, BlockPos p) {
            return 1.0f;
        }
    }

    /** Couverture de toit : bloc plein, escalier et dalle, dans la même matière. */
    private static void toit(String nom, MapColor c, SoundType son, float durete) {
        RegistryObject<Block> b = cube(nom, c, son, durete);
        Blocs.bloc(nom + "_escalier", () -> new StairBlock(() -> b.get().defaultBlockState(), prop(c, son, durete)));
        Blocs.bloc(nom + "_dalle", () -> new SlabBlock(prop(c, son, durete)));
    }

    /** Bloc qu'on voit au travers : il n'étouffe pas, ne cache pas la vue et ne fait pas d'ombre pleine. */
    private static BlockBehaviour.Properties ajoure(MapColor c, SoundType son, float durete) {
        return prop(c, son, durete).noOcclusion().isViewBlocking((s, l, p) -> false).isSuffocating((s, l, p) -> false);
    }

    private static void treillis(String nom, MapColor c) {
        Blocs.bloc(nom, () -> new Treillis(ajoure(c, SoundType.METAL, 2.5f)));
    }

    /** Charpente ajourée : deux blocs identiques côte à côte ne dessinent pas leur face commune (une poutre reste creuse, et moins de faces). */
    private static final class Treillis extends Block {
        private Treillis(BlockBehaviour.Properties p) {
            super(p);
        }

        @Override
        public boolean skipRendering(BlockState s, BlockState voisin, Direction d) {
            return voisin.is(this) || super.skipRendering(s, voisin, d);
        }

        @Override
        public float getShadeBrightness(BlockState s, BlockGetter l, BlockPos p) {
            return 1.0F;
        }

        @Override
        public boolean propagatesSkylightDown(BlockState s, BlockGetter l, BlockPos p) {
            return true;
        }
    }

    /** Gros tuyau : corps de 12, brides de 14 ; mêmes raccords que « conduit » (entre eux, avec les conduits, contre un mur). */
    private static void tuyau(String nom, MapColor c) {
        Blocs.bloc(nom, () -> new Conduit(ajoure(c, SoundType.METAL, 2.0f).pushReaction(PushReaction.BLOCK), s -> {
            VoxelShape v = Deco.boite(2, 2, 2, 14, 14, 14);
            if (s.getValue(Conduit.NORTH)) v = Shapes.or(v, Deco.boite(2, 2, 0, 14, 14, 2));
            if (s.getValue(Conduit.SOUTH)) v = Shapes.or(v, Deco.boite(2, 2, 14, 14, 14, 16));
            if (s.getValue(Conduit.WEST)) v = Shapes.or(v, Deco.boite(0, 2, 2, 2, 14, 14));
            if (s.getValue(Conduit.EAST)) v = Shapes.or(v, Deco.boite(14, 2, 2, 16, 14, 14));
            if (s.getValue(Conduit.DOWN)) v = Shapes.or(v, Deco.boite(2, 0, 2, 14, 2, 14));
            if (s.getValue(Conduit.UP)) v = Shapes.or(v, Deco.boite(2, 14, 2, 14, 16, 14));
            return v.optimize();
        }));
    }
}
