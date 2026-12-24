package fr.heraliz.decors;

import fr.heraliz.decors.bloc.Deco;
import fr.heraliz.decors.bloc.Meuble;
import net.minecraft.world.level.block.SoundType;
import net.minecraft.world.level.block.state.BlockBehaviour;
import net.minecraft.world.level.material.MapColor;
import net.minecraft.world.level.material.PushReaction;
import net.minecraft.world.phys.shapes.Shapes;
import net.minecraft.world.phys.shapes.VoxelShape;

/**
 * Mobilier et objets d'intérieur de la nouvelle île (24/12) : bureaux, archives, serveurs, cuisines, chambres... Un meuble par ligne : nom, largeur,
 * hauteur et profondeur en cases, matière, lumière, traversable, boîtes de collision (en points, case par case, « ; » entre deux cases).
 * Les lignes entre les deux repères sont écrites par modules/monde/outils/meubles/fabriquer_meubles.py, jamais à la main ; identifiants figés.
 */
final class BlocsMeubles {
    private BlocsMeubles() {}

    /** Matière : son, dureté, couleur sur la carte. */
    private enum M {
        BOIS(SoundType.WOOD, MapColor.WOOD, 2.0f), METAL(SoundType.METAL, MapColor.METAL, 3.0f), CARTON(SoundType.WOOL, MapColor.COLOR_BROWN, 0.6f),
        TISSU(SoundType.WOOL, MapColor.COLOR_GRAY, 0.8f), FAIENCE(SoundType.STONE, MapColor.QUARTZ, 1.5f), PLATRE(SoundType.CALCITE, MapColor.SNOW, 0.8f);

        final SoundType son;
        final MapColor couleur;
        final float durete;

        M(SoundType son, MapColor couleur, float durete) {
            this.son = son;
            this.couleur = couleur;
            this.durete = durete;
        }
    }

    private static final M BOIS = M.BOIS, METAL = M.METAL, CARTON = M.CARTON, TISSU = M.TISSU, FAIENCE = M.FAIENCE, PLATRE = M.PLATRE;

    static void enregistrer() {
        // <meubles>
        m("bureau_travail", 2, 1, 1, BOIS, 0, false, "0.5 11 1 16 12 15.5,1.2 0 2 7.6 11 14.4,6 12 4 16 16 7;0 11 1 15.5 12 15.5,5.5 0 2 14.5 11 14.5,0 12 4 3 16 7");
        m("bureau_metal", 2, 1, 1, METAL, 0, false, "0.2 11 0.8 16 12 15.4,0.8 0 1.6 9.6 11 14.8;0 11 0.8 15.8 12 15.4,6.4 0 1.6 15.2 11 14.8");
        m("bureau_renverse", 2, 1, 1, BOIS, 0, false, "0.8 0 0.4 16 14.6 12.6;0 0 0.4 15.2 14.6 12.6");
        m("chaise_bureau", 1, 1, 1, TISSU, 0, false, "3.4 0 4 12.6 8.2 13,3.8 8.2 2.4 12.2 16 5.2");
        m("chaise_bureau_renversee", 1, 1, 1, TISSU, 0, false, "1.5 0 2 14.5 9.5 14");
        m("classeur_metal", 1, 2, 1, METAL, 0, false, "1.5 0 0.6 14.5 16 14.8;1.5 0 0.6 14.5 11 14.8");
        m("classeur_ouvert", 1, 2, 1, METAL, 0, false, "1.5 0 0.3 14.5 16 11.5,2 7 11.5 14 13.3 15.7,2 13.6 11.5 14 16 16;1.5 0 0.3 14.5 11 11.5,2 0 11.5 14 3.8 16");
        m("classeur_tombe", 1, 1, 2, METAL, 0, false, "1.2 0 0 14.8 11.6 13.5,2 11.6 0 14 16 10;1.2 0 2 14.8 11.6 16,2 11.6 15 14 16 16");
        m("etagere_archives", 2, 2, 1, METAL, 0, false, "0.4 0 1.4 16 16 14.4;0 0 1.4 15.6 16 14.4;0.4 0 1.4 16 15.6 14.4;0 0 1.4 15.6 15.6 14.4");
        m("etagere_archives_vide", 2, 2, 1, METAL, 0, false, "0.4 0 1.4 16 16 14.4;0 0 1.4 15.6 16 14.4;0.4 0 1.4 16 15.6 14.4;0 0 1.4 15.6 15.6 14.4");
        m("etagere_archives_penchee", 2, 2, 1, METAL, 0, false, "1 0 6 9 6.4 16,4 5 1.6 16 16 13.6,12 0 1.6 16 5 13.6;0 5 1.6 11 16 13.6,0 0 1.6 10.5 5 13.6;8 0 1.6 16 15.5 13.6;0 0 1.6 15.6 15.5 13.6");
        m("etagere_archives_tombee", 2, 1, 2, METAL, 0, false, "3 0 0 16 11 10.4,5 0 7 12 5 14.4;0 0 0 12.4 14.5 10.4,7.4 0 5 13.6 5.6 14.4;3 0 4 16 11 16;0 0 4 12.4 14.5 16");
        m("cartons_archives", 1, 1, 1, CARTON, 0, false, "1 0 3 15.2 5.8 13.4,4 5.8 3 11.4 11.8 12.6");
        m("cartons_eventres", 1, 1, 1, CARTON, 0, false, "1 0 2 9.6 6.2 11,9.6 0 3 15.4 6.4 11.4");
        m("papiers_au_sol", 1, 1, 1, CARTON, 0, true, "1 0 1 15 1 15");
        m("baie_serveurs", 1, 2, 1, METAL, 0, false, "1 0 1 15 16 14.4;1 0 1 15 15 14.4");
        m("baie_serveurs_eteinte", 1, 2, 1, METAL, 0, false, "1 0 0.6 15 16 14.2;1 0 0.6 15 15 14.2");
        m("baie_serveurs_ouverte", 1, 2, 1, METAL, 0, false, "1 0 0.2 15 16 10.8,0.4 0 10.8 1.6 16 16,14.4 0 10.8 16 16 16;1 0 0.2 15 15 10.8,0.4 0 10.8 1.6 15 16,14.4 0 10.8 16 15 16");
        m("baie_serveurs_tombee", 1, 1, 2, METAL, 0, false, "1 0 0 15.2 11.8 15,2 11.8 0 14 14.6 6;1 0 0.6 15.2 11.8 16,2 11.8 11 14 14.6 16");
        m("cables_au_sol", 1, 1, 1, CARTON, 0, true, "1 0 1 15 1 15");
        m("chemin_cables", 1, 1, 1, METAL, 0, true, "0 10.5 4 16 13 12");
        m("faux_plafond", 1, 1, 1, PLATRE, 0, true, "0 15 0 16 16 16");
        m("faux_plafond_casse", 1, 1, 1, PLATRE, 0, true, "0 14.9 0 16 16 16");
        m("dalle_plafond_tombee", 1, 1, 1, PLATRE, 0, true, "1 0 1 15 2 15");
        m("neon_plafonnier", 1, 1, 1, METAL, 13, true, "0.5 13 5.7 15.5 16 10.3");
        m("neon_plafonnier_eteint", 1, 1, 1, METAL, 0, true, "0.5 13 5.7 15.5 16 10.3");
        m("neon_decroche", 1, 1, 1, METAL, 0, true, "0.5 6 5 15.5 16 10.5");
        // </meubles>
    }

    private static void m(String nom, int l, int h, int p, M m, int lumiere, boolean traversable, String boites) {
        VoxelShape[] formes = formes(l * h * p, boites);
        Blocs.bloc(nom, () -> {
            BlockBehaviour.Properties pr = BlockBehaviour.Properties.of().mapColor(m.couleur).strength(m.durete, 6.0f).sound(m.son).noOcclusion()
                    .noLootTable().pushReaction(PushReaction.BLOCK).isViewBlocking((s, g, q) -> false).isSuffocating((s, g, q) -> false);
            if (lumiere > 0) pr.lightLevel(s -> lumiere);
            return Meuble.creer(traversable ? pr.noCollission() : pr, l, h, p, traversable, formes);
        });
    }

    /** « x0 y0 z0 x1 y1 z1,... » par case, « ; » entre deux cases, rien pour une case vide. */
    private static VoxelShape[] formes(int cases, String texte) {
        String[] t = texte.split(";", -1);
        if (t.length != cases) throw new IllegalArgumentException("boîtes de meuble : " + t.length + " cases au lieu de " + cases);
        VoxelShape[] out = new VoxelShape[cases];
        for (int i = 0; i < cases; i++) {
            VoxelShape v = Shapes.empty();
            if (!t[i].isEmpty()) {
                for (String b : t[i].split(",")) {
                    String[] n = b.split(" ");
                    v = Shapes.or(v, Deco.boite(Double.parseDouble(n[0]), Double.parseDouble(n[1]), Double.parseDouble(n[2]), Double.parseDouble(n[3]),
                            Double.parseDouble(n[4]), Double.parseDouble(n[5])));
                }
            }
            out[i] = v.optimize();
        }
        return out;
    }
}
