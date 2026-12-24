package fr.heraliz.decors;

import fr.heraliz.decors.bloc.Couche;
import fr.heraliz.decors.bloc.CoucheTouffe;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.minecraftforge.registries.RegistryObject;

/**
 * Couches de sol de la nouvelle carte ({@link Couche}, {@code niveau} 1 à 8) : routes, trottoirs et terrain en pente douce.
 * Identifiants figés : ils sont posés partout sur la carte. Modèles, états et textes écrits par {@code outils/couches.py}
 * (même liste) ; les textures sont celles des blocs pleins, aucune image en plus. Rien n'est lâché quand on les casse.
 */
public final class BlocsCouches {
    public static final RegistryObject<Block> ASPHALTE = couche("couche_asphalte", MapColor.COLOR_BLACK, SoundType.STONE, 1.8f);
    public static final RegistryObject<Block> ASPHALTE_USE = couche("couche_asphalte_use", MapColor.COLOR_GRAY, SoundType.STONE, 1.8f);
    public static final RegistryObject<Block> TROTTOIR = couche("couche_trottoir", MapColor.STONE, SoundType.STONE, 1.8f);
    public static final RegistryObject<Block> BORDURE = couche("couche_bordure", MapColor.COLOR_LIGHT_GRAY, SoundType.STONE, 1.8f);
    public static final RegistryObject<Block> GRAVIER = couche("couche_gravier", MapColor.STONE, SoundType.GRAVEL, 0.6f);
    public static final RegistryObject<Block> TERRE = couche("couche_terre", MapColor.DIRT, SoundType.GRAVEL, 0.5f);
    public static final RegistryObject<Block> PAVE = couche("couche_pave", MapColor.STONE, SoundType.STONE, 1.8f);
    /** Rues et cours de Mirage (24/12) : mêmes images que les blocs pleins paves_medina et dallage_sable. */
    public static final RegistryObject<Block> PAVES_MEDINA = couche("couche_paves_medina", MapColor.TERRACOTTA_WHITE, SoundType.STONE, 1.8f);
    public static final RegistryObject<Block> DALLAGE_SABLE = couche("couche_dallage_sable", MapColor.SAND, SoundType.STONE, 1.8f);
    public static final RegistryObject<Block> BETON = couche("couche_beton", MapColor.STONE, SoundType.STONE, 1.8f);
    public static final RegistryObject<Block> HERBE = couche("couche_herbe", MapColor.GRASS, SoundType.GRASS, 0.6f);
    public static final RegistryObject<Block> SABLE = couche("couche_sable", MapColor.SAND, SoundType.SAND, 0.5f);
    public static final RegistryObject<Block> SABLE_TASSE = couche("couche_sable_tasse", MapColor.SAND, SoundType.SAND, 0.8f);
    public static final RegistryObject<Block> ROCHE = couche("couche_roche", MapColor.STONE, SoundType.STONE, 1.5f);
    public static final RegistryObject<Block> LITIERE = couche("couche_litiere", MapColor.PODZOL, SoundType.ROOTED_DIRT, 0.4f);
    public static final RegistryObject<Block> MOUSSE = couche("couche_mousse", MapColor.COLOR_GREEN, SoundType.MOSS, 0.4f);
    /** Neige de l'île (24/12), à la place des couches de neige de Minecraft : elles ont le côté sombre et fondent près d'une lampe. */
    public static final RegistryObject<Block> NEIGE = couche("couche_neige", MapColor.SNOW, SoundType.SNOW, 0.2f);

    /** Couche d'herbe ou de feuilles mortes avec une plante dessus, dans la même case. */
    public static final RegistryObject<Block> TOUFFE = Blocs.bloc("couche_touffe", () -> new CoucheTouffe(BlockBehaviour.Properties.of()
            .mapColor(MapColor.GRASS).strength(0.5f, 6.0f).sound(SoundType.GRASS).noLootTable().forceSolidOn()));

    private BlocsCouches() {}

    /** Appelé par {@link Blocs} pour que la classe soit chargée avant l'enregistrement. */
    static void enregistrer() {}

    private static RegistryObject<Block> couche(String nom, MapColor c, SoundType son, float durete) {
        return Blocs.bloc(nom, () -> new Couche(BlockBehaviour.Properties.of().mapColor(c).strength(durete, 6.0f).sound(son).noLootTable()
                .forceSolidOn()));
    }
}
