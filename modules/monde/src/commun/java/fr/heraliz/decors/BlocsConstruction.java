package fr.heraliz.decors;

import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.minecraftforge.registries.RegistryObject;

/**
 * Blocs de construction de la nouvelle île (24/12) : couvertures de toit (avec escalier et dalle), façades et sols envahis.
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
        cube("litiere", MapColor.PODZOL, SoundType.ROOTED_DIRT, 0.6f);
        cube("mousse_sol", MapColor.COLOR_GREEN, SoundType.MOSS, 0.5f);
        cube("bitume_fissure", MapColor.COLOR_BLACK, SoundType.STONE, 1.8f);
        cube("trottoir_envahi", MapColor.STONE, SoundType.STONE, 1.8f);
    }

    private static BlockBehaviour.Properties prop(MapColor c, SoundType son, float durete) {
        return BlockBehaviour.Properties.of().mapColor(c).strength(durete, 6.0f).sound(son).noLootTable();
    }

    private static RegistryObject<Block> cube(String nom, MapColor c, SoundType son, float durete) {
        return Blocs.bloc(nom, () -> new Block(prop(c, son, durete)));
    }

    /** Couverture de toit : bloc plein, escalier et dalle, dans la même matière. */
    private static void toit(String nom, MapColor c, SoundType son, float durete) {
        RegistryObject<Block> b = cube(nom, c, son, durete);
        Blocs.bloc(nom + "_escalier", () -> new StairBlock(() -> b.get().defaultBlockState(), prop(c, son, durete)));
        Blocs.bloc(nom + "_dalle", () -> new SlabBlock(prop(c, son, durete)));
    }
}
