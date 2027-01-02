package fr.heraliz.crac.terrains;

import fr.heraliz.crac.registry.ModBlocks;
import fr.heraliz.crac.registry.ModItems;
import fr.heraliz.crac.registry.ModSounds;
import java.util.Collections;
import java.util.EnumMap;
import java.util.Map;
import net.minecraft.resources.ResourceLocation;
import net.minecraft.sounds.SoundEvent;
import net.minecraft.world.item.Item;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour.Properties;
import net.minecraft.world.level.material.MapColor;
import net.minecraftforge.registries.RegistryObject;
import org.jetbrains.annotations.Nullable;

/**
 * Blocs et objets des terrains de clan. Identifiants figés ({@code crac:…}). Les blocs n'ont pas d'objet : ils s'achètent
 * et se posent par les écrans du terrain. Modèles : {@code modules/bases/outils/terrains/modeles_en_jeu.py}.
 */
public final class ContenuTerrains {
    /** Meubles à placer (l'établi est la table d'armurier de TaCZ, posée telle quelle). */
    public static final Map<Article, RegistryObject<GrandBloc>> MEUBLES;
    public static final Map<Article, RegistryObject<Item>> FUSIBLES;
    /** Objets du raid : décodeurs de 1, 3 et 5 points, et passe-partout (serrure d'un meuble à clé). */
    public static final RegistryObject<DecodeurItem> DECODEUR_PETIT = decodeur("petit", 1), DECODEUR_MOYEN = decodeur("moyen", 3), DECODEUR_GROS = decodeur("gros", 5);
    public static final RegistryObject<Item> PASSE_PARTOUT = ModItems.ITEMS.register("passe_partout", () -> new AideItem(16, "crac.terrain.passe_partout.aide"));
    public static final Map<Fonte, RegistryObject<Item>> LINGOTS;
    /** Sirène d'une alarme : entendue à 48 blocs. */
    public static final RegistryObject<SoundEvent> SIRENE = ModSounds.SOUND_EVENTS.register("sirene",
        () -> SoundEvent.createFixedRangeEvent(new ResourceLocation("crac", "sirene"), 48));

    public static final RegistryObject<PortailBlock> PORTAIL_GRILLAGE = portail("portail_grillage", 3, 3);
    public static final RegistryObject<PortailBlock> PORTAIL_TOLE = portail("portail_tole", 5, 4);
    public static final RegistryObject<PortailBlock> PORTAIL_BLINDE = portail("portail_blinde", 5, 4);
    public static final RegistryObject<PortailBlock> PORTE_GARAGE = portail("porte_garage", 5, 3);

    public static final RegistryObject<BoitierBlock> BOITIER = ModBlocks.BLOCKS.register("boitier", () -> new BoitierBlock(metal()));
    public static final RegistryObject<AlarmeBlock> ALARME = ModBlocks.BLOCKS.register("alarme", () -> new AlarmeBlock(metal()));
    /** Four de la fonderie (modèle {@code models/block/four.json}, qui dépasse d'une case vers le mur). */
    public static final RegistryObject<GrandBloc> FOUR = ModBlocks.BLOCKS.register("four", () -> new GrandBloc(metal().lightLevel(s -> 7), 2, 2, 0, 16, 16));
    /** Table du plan, dehors, et plan accroché au mur, dedans : ils ouvrent l'écran du terrain. */
    public static final RegistryObject<GrandBloc> TABLE_PLAN = ModBlocks.BLOCKS.register("table_plan", () -> new GrandBloc(bois(), 1, 1, 1.5, 14.5, 15));
    public static final RegistryObject<GrandBloc> PLAN_MURAL = ModBlocks.BLOCKS.register("plan_mural", () -> new GrandBloc(bois().noCollission(), 1, 1, 0, 1, 16));
    /** Pancarte d'un terrain libre : on y prend le terrain. */
    public static final RegistryObject<GrandBloc> PANNEAU = ModBlocks.BLOCKS.register("panneau_terrain", () -> new GrandBloc(bois(), 3, 2, 6, 10, 16));
    public static final RegistryObject<LimiteBlock> LIMITE = ModBlocks.BLOCKS.register("limite_terrain", LimiteBlock::new);

    /** Fenêtres, une par taille : {@code fenetre_<l>x<h>}, et {@code fenetre_modele_<l>x<h>} pour un bâtiment en modèle 3D. */
    public static final Map<String, RegistryObject<FenetreBlock>> FENETRES;
    /** Bâtiments en modèle 3D : murs et décor, puis ce qui s'ouvre ; les fenêtres sont {@code crac:fenetre_modele_<l>x<h>}. */
    public static final RegistryObject<CaseBlock> CASE = ModBlocks.BLOCKS.register("case_batiment", CaseBlock::new);
    public static final RegistryObject<PortailBlock> PORTAIL_MODELE = ModBlocks.BLOCKS.register("portail_modele", () -> new PorteModele(metal(), PorteModele.Genre.PORTAIL, 5, 3));
    public static final RegistryObject<PortailBlock> PORTAIL_MODELE_HAUT = ModBlocks.BLOCKS.register("portail_modele_5x4", () -> new PorteModele(metal(), PorteModele.Genre.PORTAIL, 5, 4));
    /** Ces deux-là sans « noOcclusion » : elles arrêtent la lumière ({@link PorteModele}). */
    public static final RegistryObject<PortailBlock> PORTE_MODELE = ModBlocks.BLOCKS.register("porte_modele",
        () -> new PorteModele(Properties.of().mapColor(MapColor.METAL).sound(SoundType.METAL), PorteModele.Genre.PORTE, 1, 2));
    public static final RegistryObject<PortailBlock> PORTE_GARAGE_MODELE = ModBlocks.BLOCKS.register("porte_garage_modele",
        () -> new PorteModele(Properties.of().mapColor(MapColor.METAL).sound(SoundType.METAL), PorteModele.Genre.GARAGE, 5, 3));

    static {
        Map<String, RegistryObject<FenetreBlock>> fe = new java.util.LinkedHashMap<>();
        for (int l = 1; l <= 3; l++) {
            for (int h = 1; h <= 2; h++) {
                int lg = l, ht = h;
                for (boolean modele : new boolean[] {false, true}) {
                    String nom = "fenetre_" + (modele ? "modele_" : "") + l + "x" + h;
                    fe.put(nom, ModBlocks.BLOCKS.register(nom, () -> new FenetreBlock(metal(), lg, ht, modele)));
                }
            }
        }
        FENETRES = Collections.unmodifiableMap(fe);
        Map<Article, RegistryObject<GrandBloc>> m = new EnumMap<>(Article.class);
        meuble(m, Article.RANGEMENT_PETIT, bois(), 1, 1, 14, 8);
        meuble(m, Article.RANGEMENT_MOYEN, metal(), 1, 1, 14, 16);
        meuble(m, Article.RANGEMENT_GRAND, metal(), 1, 2, 14, 16);
        meuble(m, Article.COFFRE_FORT_PETIT, metal(), 1, 1, 14, 11);
        meuble(m, Article.COFFRE_FORT_MOYEN, metal(), 1, 1, 15, 16);
        meuble(m, Article.COFFRE_FORT_GRAND, metal(), 1, 2, 15, 16);
        meuble(m, Article.ETAGERE_PETITE, metal(), 2, 1, 14, 11);
        meuble(m, Article.ETAGERE_MOYENNE, metal(), 2, 1, 14, 16);
        meuble(m, Article.ETAGERE_GRANDE, metal(), 2, 2, 14, 16);
        meuble(m, Article.ARMOIRE_SECURISEE_PETITE, metal(), 2, 1, 13, 11);
        meuble(m, Article.ARMOIRE_SECURISEE_MOYENNE, metal(), 2, 1, 13, 16);
        meuble(m, Article.ARMOIRE_SECURISEE_GRANDE, metal(), 2, 2, 13, 16);
        meuble(m, Article.TROUSSE, bois(), 1, 1, 12, 14);
        MEUBLES = Collections.unmodifiableMap(m);
        Map<Article, RegistryObject<Item>> f = new EnumMap<>(Article.class);
        for (Article a : Article.tous()) {
            if (a.genre == Article.Genre.FUSIBLE) {
                f.put(a, ModItems.ITEMS.register(a.id, () -> new FusibleItem(a)));
            }
        }
        FUSIBLES = Collections.unmodifiableMap(f);
        Map<Fonte, RegistryObject<Item>> li = new EnumMap<>(Fonte.class);
        for (Fonte x : Fonte.toutes()) {
            li.put(x, ModItems.ITEMS.register(x.lingot, () -> new AideItem(64, "crac.terrain.lingot.aide")));
        }
        LINGOTS = Collections.unmodifiableMap(li);
    }

    private ContenuTerrains() {
    }

    /** Charge cette classe avant l'enregistrement. */
    public static void charger() {
        java.util.Objects.requireNonNull(MeubleMenu.TYPE);   // le type de menu s'inscrit en même temps
    }

    private static Properties metal() {
        return Properties.of().mapColor(MapColor.METAL).sound(SoundType.METAL).noOcclusion();
    }

    private static Properties bois() {
        return Properties.of().mapColor(MapColor.WOOD).sound(SoundType.WOOD).noOcclusion();
    }

    private static RegistryObject<DecodeurItem> decodeur(String taille, int points) {
        return ModItems.ITEMS.register("decodeur_" + taille, () -> new DecodeurItem(points));
    }

    private static RegistryObject<PortailBlock> portail(String nom, int l, int h) {
        return ModBlocks.BLOCKS.register(nom, () -> new PortailBlock(metal(), l, h));
    }

    private static void meuble(Map<Article, RegistryObject<GrandBloc>> m, Article a, Properties p, int l, int h, double avant, double haut) {
        m.put(a, ModBlocks.BLOCKS.register(a.id, () -> new GrandBloc(p, l, h, 0.5, avant, haut)));
    }

    public static boolean meuble(Block b) {
        return b instanceof GrandBloc && MEUBLES.values().stream().anyMatch(r -> r.get() == b);
    }

    @Nullable
    public static Block bloc(Article a) {
        RegistryObject<GrandBloc> r = MEUBLES.get(a);
        return r == null ? null : r.get();
    }
}
