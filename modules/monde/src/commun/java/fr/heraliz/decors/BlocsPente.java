package fr.heraliz.decors;

import fr.heraliz.decors.bloc.Diagonale;
import fr.heraliz.decors.bloc.Passerelle;
import net.minecraft.core.BlockPos;
import net.minecraft.world.level.BlockGetter;
import net.minecraft.world.level.block.Block;
import net.minecraft.world.level.block.GlassBlock;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.block.state.BlockState;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.shapes.CollisionContext;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Pièces en pente de la nouvelle île (24/12) : poutres, treillis, câble et croix de contreventement, à la place des diagonales en cubes
 * ({@link Diagonale}) ; glaçons et glace claire, faits par le même outil. Identifiants figés : ils sont posés sur la carte. Images, modèles, états et textes écrits par {@code outils/pieces_pente.py}.
 */
final class BlocsPente {
    private BlocsPente() {}

    /** Appelé par {@link Blocs}. */
    static void enregistrer() {
        matiere("acier", MapColor.METAL);
        matiere("rouille", MapColor.TERRACOTTA_BROWN);
        matiere("jaune", MapColor.TERRACOTTA_YELLOW);
        Blocs.bloc("poutre_pente_beton", () -> new Diagonale.Poutre(prop(MapColor.STONE, SoundType.STONE), 5));
        Blocs.bloc("poutre_pente_rouge", () -> new Diagonale.Poutre(prop(MapColor.TERRACOTTA_RED, SoundType.METAL), 4));
        Blocs.bloc("treillis_pente_rouge", () -> new Diagonale.Treillis(prop(MapColor.TERRACOTTA_RED, SoundType.METAL)));
        Blocs.bloc("poutre_pente_blanc", () -> new Diagonale.Poutre(prop(MapColor.QUARTZ, SoundType.METAL), 4));
        Blocs.bloc("poutre_pente_bois", () -> new Diagonale.Poutre(prop(MapColor.WOOD, SoundType.WOOD), 4));
        Blocs.bloc("poutre_croix_bois_3", () -> new Diagonale.Croix(prop(MapColor.WOOD, SoundType.WOOD), 3));
        Blocs.bloc("poutre_croix_bois_4", () -> new Diagonale.Croix(prop(MapColor.WOOD, SoundType.WOOD), 4));
        Blocs.bloc("cable_pente", () -> new Diagonale.Cable(prop(MapColor.METAL, SoundType.CHAIN)));
        // passerelles de corde et de planches : outils/passerelles.py
        Blocs.bloc("passerelle_tablier", () -> new Passerelle.Tablier(prop(MapColor.WOOD, SoundType.WOOD)));
        Blocs.bloc("passerelle_corde", () -> new Passerelle.Corde(prop(MapColor.WOOD, SoundType.WOOL).noCollission()));
        Blocs.bloc("passerelle_poteau", () -> new Passerelle.Poteau(prop(MapColor.WOOD, SoundType.WOOD)));
        Blocs.bloc("glacons", () -> new Glacons(BlockBehaviour.Properties.of().mapColor(MapColor.ICE).strength(0.2f).sound(SoundType.GLASS).noLootTable().noOcclusion()
                .noCollission().pushReaction(PushReaction.DESTROY)));
        // glace claire : comme le verre de Minecraft, pas de faces entre deux blocs de glace, et le jour passe au travers sans rien perdre
        Blocs.bloc("glace_claire", () -> new GlassBlock(BlockBehaviour.Properties.of().mapColor(MapColor.ICE).strength(0.6f).sound(SoundType.GLASS).noLootTable().noOcclusion()
                .isValidSpawn((s, l, p, t) -> false).isRedstoneConductor((s, l, p) -> false).isSuffocating((s, l, p) -> false).isViewBlocking((s, l, p) -> false)));
    }

    private static void matiere(String nom, MapColor c) {
        Blocs.bloc("poutre_pente_" + nom, () -> new Diagonale.Poutre(prop(c, SoundType.METAL), 4));
        Blocs.bloc("treillis_pente_" + nom, () -> new Diagonale.Treillis(prop(c, SoundType.METAL)));
        Blocs.bloc("poutre_croix_" + nom + "_3", () -> new Diagonale.Croix(prop(c, SoundType.METAL), 3));
        Blocs.bloc("poutre_croix_" + nom + "_4", () -> new Diagonale.Croix(prop(c, SoundType.METAL), 4));
    }

    /** Glaçons pendus au plafond : on passe au travers, ils n'assombrissent rien. */
    private static final class Glacons extends Block {
        private static final VoxelShape FORME = Block.box(2, 3, 2, 14, 16, 14);

        Glacons(BlockBehaviour.Properties p) {
            super(p);
        }

        @Override
        public VoxelShape getShape(BlockState s, BlockGetter l, BlockPos p, CollisionContext c) {
            return FORME;
        }

        @Override
        public float getShadeBrightness(BlockState s, BlockGetter l, BlockPos p) {
            return 1.0f;
        }

        @Override
        public boolean propagatesSkylightDown(BlockState s, BlockGetter l, BlockPos p) {
            return true;
        }
    }

    private static BlockBehaviour.Properties prop(MapColor c, SoundType son) {
        return BlockBehaviour.Properties.of().mapColor(c).strength(2.5f, 6.0f).sound(son).noLootTable().noOcclusion().pushReaction(PushReaction.BLOCK)
                .isSuffocating((s, l, p) -> false).isViewBlocking((s, l, p) -> false);
    }
}
