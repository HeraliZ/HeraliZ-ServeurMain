package fr.heraliz.decors;

import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.CarpetBlock;
import net.minecraft.world.level.block.RotatedPillarBlock;
import net.minecraft.world.level.block.SlabBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.StairBlock;
import net.minecraft.world.level.block.WallBlock;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;
import net.minecraftforge.registries.RegistryObject;

/**
 * Blocs maison des villes du désert (médina de Mirage) et de la base militaire arctique (1.5.0) : enduits, briques de terre
 * crue, pierre de taille, zelliges, moucharabiehs, toiles du souk, tapis ; panneaux polaires, tôles, hublots,
 * béton et neige tassée. Blocs simples (aucun calcul) ; escaliers, dalles et murets pour certains. Les textures sont
 * générées par outils/blocs_maison.py (même liste, même ordre) ; aucun objet lâché quand on les casse (blocs de la map).
 */
final class BlocsMaison {
    private BlocsMaison() {}

    /** Famille de matière : son et dureté. */
    private enum M { ENDUIT, TERRE, PIERRE, CARREAU, SABLE, BOIS, PALME, TOILE, METAL, BETON, NEIGE, LAINE }

    private static BlockBehaviour.Properties prop(M m, MapColor c) {
        BlockBehaviour.Properties p = BlockBehaviour.Properties.of().mapColor(c);
        return switch (m) {
            case ENDUIT -> p.strength(1.2f, 6.0f).sound(SoundType.STONE);
            case TERRE -> p.strength(1.2f, 4.0f).sound(SoundType.MUD_BRICKS);
            case PIERRE -> p.strength(1.5f, 6.0f).sound(SoundType.STONE);
            case CARREAU -> p.strength(1.4f, 4.2f).sound(SoundType.DEEPSLATE_TILES);
            case SABLE -> p.strength(0.8f, 1.0f).sound(SoundType.SAND);
            case BOIS -> p.strength(2.0f, 3.0f).sound(SoundType.WOOD);
            case PALME -> p.strength(0.5f).sound(SoundType.GRASS);
            case TOILE -> p.strength(0.8f).sound(SoundType.WOOL);
            case METAL -> p.strength(3.0f, 6.0f).sound(SoundType.METAL);
            case BETON -> p.strength(1.8f, 6.0f).sound(SoundType.STONE);
            case NEIGE -> p.strength(0.6f).sound(SoundType.SNOW);
            case LAINE -> p.strength(0.5f).sound(SoundType.WOOL);
        };
    }

    static void enregistrer() {
        // désert : médina de Mirage
        cube("enduit_sable", M.ENDUIT, MapColor.SAND, "dalle", "mur");
        cube("enduit_sable_use", M.ENDUIT, MapColor.SAND);
        cube("enduit_blanc", M.ENDUIT, MapColor.QUARTZ);
        cube("enduit_blanc_use", M.ENDUIT, MapColor.QUARTZ);
        cube("enduit_ocre", M.ENDUIT, MapColor.TERRACOTTA_ORANGE);
        cube("enduit_ocre_use", M.ENDUIT, MapColor.TERRACOTTA_ORANGE);
        cube("brique_crue", M.TERRE, MapColor.TERRACOTTA_YELLOW, "escalier");
        cube("brique_crue_usee", M.TERRE, MapColor.TERRACOTTA_YELLOW);
        cube("pierre_sable", M.PIERRE, MapColor.SAND, "escalier", "dalle", "mur");
        cube("dallage_sable", M.PIERRE, MapColor.SAND);
        cube("carreaux_terre_cuite", M.CARREAU, MapColor.TERRACOTTA_RED);
        cube("paves_medina", M.PIERRE, MapColor.TERRACOTTA_WHITE, "dalle");
        cube("sable_tasse", M.SABLE, MapColor.SAND);
        cube("zellige_bleu", M.CARREAU, MapColor.COLOR_BLUE);
        cube("zellige_vert", M.CARREAU, MapColor.COLOR_GREEN);
        decoupe("moucharabieh", M.BOIS, MapColor.COLOR_BROWN);
        cube("bois_palmier", M.BOIS, MapColor.WOOD, "escalier", "dalle");
        pilier("rondin_palmier", M.BOIS, MapColor.WOOD);
        cube("palmes_sechees", M.PALME, MapColor.COLOR_YELLOW);
        cube("toile_rayee_rouge", M.TOILE, MapColor.COLOR_RED);
        cube("toile_rayee_bleue", M.TOILE, MapColor.COLOR_BLUE);
        cube("toile_safran", M.TOILE, MapColor.COLOR_ORANGE);
        tapis("tapis_berbere", M.TOILE, MapColor.COLOR_RED);
        // arctique : base militaire
        cube("tole_blanche", M.METAL, MapColor.SNOW);
        cube("tole_blanche_givree", M.METAL, MapColor.SNOW);
        cube("panneau_polaire_blanc", M.METAL, MapColor.SNOW);
        cube("panneau_polaire_orange", M.METAL, MapColor.COLOR_ORANGE);
        cube("panneau_polaire_rouge", M.METAL, MapColor.COLOR_RED);
        cube("panneau_polaire_gris", M.METAL, MapColor.COLOR_GRAY, "escalier", "dalle", "mur");
        cube("panneau_givre", M.METAL, MapColor.SNOW);
        cube("tole_larmee", M.METAL, MapColor.METAL, "escalier", "dalle", "mur");
        cube("beton_polaire", M.BETON, MapColor.STONE, "escalier", "dalle", "mur");
        cube("neige_tassee", M.NEIGE, MapColor.SNOW);
        cube("glace_sale", M.NEIGE, MapColor.ICE);
        translucide("hublot", M.METAL, MapColor.SNOW);
        // toits de tôle (à la place du cuivre)
        cube("tole_toit_verte", M.METAL, MapColor.COLOR_GREEN, "escalier", "dalle");
        cube("tole_toit_bleue", M.METAL, MapColor.COLOR_BLUE, "escalier", "dalle");
        cube("tole_toit_rouille", M.METAL, MapColor.TERRACOTTA_BROWN, "escalier", "dalle");
        // nouvelle carte (1.30.3, repris du jar de la carte) : médina, prison, piste d'aérodrome, carlingues, bâches
        cube("enduit_bleu", M.ENDUIT, MapColor.COLOR_LIGHT_BLUE);
        cube("enduit_bleu_use", M.ENDUIT, MapColor.COLOR_LIGHT_BLUE);
        cube("tuile_verte", M.CARREAU, MapColor.COLOR_GREEN, "escalier", "dalle");
        cube("zellige_ocre", M.CARREAU, MapColor.COLOR_ORANGE);
        cube("pierre_sable_frise", M.PIERRE, MapColor.SAND);
        pilier("pilier_sable", M.PIERRE, MapColor.SAND);
        cube("pise", M.TERRE, MapColor.TERRACOTTA_ORANGE, "escalier", "dalle");
        decoupe("claustra", M.ENDUIT, MapColor.SAND);
        cube("sable_dune", M.SABLE, MapColor.SAND);
        cube("stuc_sculpte", M.ENDUIT, MapColor.QUARTZ);
        cube("bois_cedre", M.BOIS, MapColor.COLOR_BROWN, "escalier", "dalle");
        decoupe("feuilles_palmier", M.PALME, MapColor.PLANT);
        tapis("tapis_kilim", M.TOILE, MapColor.COLOR_BLUE);
        cube("mur_prison", M.BETON, MapColor.TERRACOTTA_WHITE);
        cube("mur_prison_bas", M.BETON, MapColor.COLOR_GREEN);
        cube("sol_prison", M.BETON, MapColor.COLOR_GRAY, "dalle");
        cube("beton_banche", M.BETON, MapColor.STONE, "escalier", "dalle", "mur");
        decoupe("barreaux", M.METAL, MapColor.METAL);
        cube("beton_piste", M.BETON, MapColor.STONE, "dalle");
        cube("marquage_blanc", M.BETON, MapColor.SNOW);
        cube("marquage_jaune", M.BETON, MapColor.COLOR_YELLOW);
        cube("carlingue_kaki", M.METAL, MapColor.COLOR_GREEN, "escalier", "dalle");
        cube("carlingue_grise", M.METAL, MapColor.COLOR_GRAY, "escalier", "dalle");
        translucide("verriere", M.METAL, MapColor.COLOR_CYAN);
        Blocs.bloc("pneu", () -> new Pneu(prop(M.LAINE, MapColor.COLOR_BLACK).noOcclusion().isViewBlocking((s, l, p) -> false).isSuffocating((s, l, p) -> false)));
        cube("bache_kaki", M.TOILE, MapColor.COLOR_GREEN, "escalier", "dalle");
    }

    /** Bloc plein et ses variantes (escalier, dalle, muret). */
    private static void cube(String nom, M m, MapColor c, String... variantes) {
        RegistryObject<Block> b = Blocs.bloc(nom, () -> new Block(prop(m, c)));
        variantes(nom, b, m, c, false, variantes);
    }

    /** Bloc ajouré (moucharabieh) : on voit au travers, les faces voisines restent dessinées. */
    private static void decoupe(String nom, M m, MapColor c, String... variantes) {
        RegistryObject<Block> b = Blocs.bloc(nom, () -> new Clair(prop(m, c).noOcclusion()
                .isViewBlocking((s, l, p) -> false).isSuffocating((s, l, p) -> false)));
        variantes(nom, b, m, c, true, variantes);
    }

    /** Vitre teintée (hublot). */
    private static void translucide(String nom, M m, MapColor c, String... variantes) {
        decoupe(nom, m, c, variantes);
    }

    /** Le jour descend au travers sans rien perdre (24/12) : sans ça, sous une verrière à 12 blocs de haut, il faisait nuit. */
    private static final class Clair extends Block {
        Clair(BlockBehaviour.Properties p) {
            super(p);
        }

        @Override
        public boolean propagatesSkylightDown(BlockState s, BlockGetter l, BlockPos p) {
            return true;
        }
    }

    /** Pile de trois pneus (24/12, à la place d'un cube noir) ; couchée : défense de quai, roue. Modèles et images : modules/monde/outils/pneu.py. */
    private static final class Pneu extends RotatedPillarBlock {
        private static final VoxelShape DEBOUT = Block.box(.5, 0, .5, 15.5, 16, 15.5), LONG_X = Block.box(0, .5, .5, 16, 15.5, 15.5), LONG_Z = Block.box(.5, .5, 0, 15.5, 15.5, 16);

        Pneu(BlockBehaviour.Properties p) {
            super(p);
        }

        @Override
        public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
            return switch (s.getValue(AXIS)) {
                case X -> LONG_X;
                case Z -> LONG_Z;
                default -> DEBOUT;
            };
        }
    }

    /** Pilier ou tronc couché dans les trois axes. */
    private static void pilier(String nom, M m, MapColor c, String... variantes) {
        Blocs.bloc(nom, () -> new RotatedPillarBlock(prop(m, c)));
    }

    /** Tapis posé au sol (1/16 de haut). */
    private static void tapis(String nom, M m, MapColor c, String... variantes) {
        Blocs.bloc(nom, () -> new CarpetBlock(prop(m, c).strength(0.1f)));
    }

    private static void variantes(String nom, RegistryObject<Block> b, M m, MapColor c, boolean ajoure, String... variantes) {
        for (String v : variantes) {
            switch (v) {
                case "escalier" -> Blocs.bloc(nom + "_escalier", () -> new StairBlock(() -> b.get().defaultBlockState(),
                        ajoure ? prop(m, c).noOcclusion() : prop(m, c)));
                case "dalle" -> Blocs.bloc(nom + "_dalle", () -> new SlabBlock(ajoure ? prop(m, c).noOcclusion() : prop(m, c)));
                case "mur" -> Blocs.bloc(nom + "_mur", () -> new WallBlock(prop(m, c).forceSolidOn()));
                default -> throw new IllegalArgumentException(v);
            }
        }
    }
}
