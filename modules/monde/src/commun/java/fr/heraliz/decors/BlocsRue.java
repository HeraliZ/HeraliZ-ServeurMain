package fr.heraliz.decors;

import fr.heraliz.decors.bloc.Arbre;
import fr.heraliz.decors.bloc.FormesArbres;
import fr.heraliz.decors.bloc.Palmier;
import fr.heraliz.decors.bloc.Souche;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;

import static fr.heraliz.decors.bloc.Deco.boite;
import static fr.heraliz.decors.bloc.Deco.tourner;

/**
 * Props d'extérieur de la nouvelle carte (24/12) : palmiers, désert, rue et campagne. Aucune entité de bloc, rien d'animé, pas de butin, aucun effet au
 * clic droit. Modèles, images, textes et formes : modules/monde/outils/rue (python fabriquer.py), jamais à la main.
 */
final class BlocsRue {
    private BlocsRue() {}

    private static BlockBehaviour.Properties prop(SoundType son, MapColor c) {
        return BlockBehaviour.Properties.of().mapColor(c).strength(2.0f, 6.0f).sound(son).noOcclusion().noLootTable().pushReaction(PushReaction.BLOCK)
                .isViewBlocking((s, l, p) -> false).isSuffocating((s, l, p) -> false);
    }

    /** Palmes : on passe au travers. */
    private static BlockBehaviour.Properties palmes() {
        return prop(SoundType.GRASS, MapColor.PLANT).strength(0.4f).noCollission();
    }

    static void enregistrer() {
        // ---- palmiers
        Blocs.bloc("palmier_stipe", () -> new Palmier.Stipe(prop(SoundType.WOOD, MapColor.WOOD)));
        Blocs.bloc("palmier_stipe_penche", () -> new Palmier.Penche(prop(SoundType.WOOD, MapColor.WOOD)));
        Blocs.bloc("palmier_coeur", () -> new Palmier.Couronne(palmes()));
        Blocs.bloc("palme", () -> new Palmier.Palme(palmes(), s -> tourner(boite(3, 2, 0, 13, 13, 16), s.getValue(Palmier.Palme.FACING))));
        Blocs.bloc("palme_diagonale", () -> new Palmier.Palme(palmes(), s -> boite(2, 2, 2, 14, 13, 14)));
        Blocs.bloc("palme_retombante", () -> new Palmier.Palme(palmes(), s -> tourner(boite(3, 0, 4, 13, 14, 16), s.getValue(Palmier.Palme.FACING))));
        Blocs.bloc("palme_seche", () -> new Palmier.PalmeSeche(palmes()));
        Blocs.bloc("palmier_jeune", () -> new fr.heraliz.decors.bloc.Deco(palmes(), s -> boite(2, 0, 2, 14, 13, 14), true, fr.heraliz.decors.bloc.Effet.AUCUN));
        // ---- arbres de l'île : un bloc par forme (tronc plein, feuillage traversé)
        // (incassable à la main : HeraliZ Récolte l'abat à la hache, laisse sa souche et le fait repousser)
        for (Arbre.Forme f : FormesArbres.TOUTES) {
            boolean pierre = f.espece().startsWith("rocher");               // même système : des cases, des versions de loin ; jamais coupé (Taille.BUISSON)
            Blocs.bloc("arbre_" + f.nom(), () -> Arbre.creer(prop(pierre ? SoundType.STONE : SoundType.WOOD, pierre ? MapColor.STONE : MapColor.PLANT).strength(-1.0f, 6.0f), f));
            if (!f.souche().isEmpty()) Blocs.BLOCS.register(f.souche(), () -> new Souche(prop(SoundType.WOOD, MapColor.WOOD).strength(-1.0f, 6.0f).replaceable(), f));
        }
    }
}
