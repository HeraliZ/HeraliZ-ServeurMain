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
 * Mobilier de la nouvelle île, deuxième série (24/12) : compléments de la maison, bureaux et école, hôpital et laboratoire, magasin et église.
 * Même écriture que {@link BlocsMeubles} : nom, largeur, hauteur et profondeur en cases, matière, lumière, traversable, boîtes de collision (en
 * points, case par case, « ; » entre deux cases). Les lignes entre les deux repères sont écrites par modules/monde/outils/meubles2/fabriquer.py,
 * jamais à la main ; identifiants figés.
 */
final class BlocsMeubles2 {
    private BlocsMeubles2() {}

    /** Matière : son, dureté, couleur sur la carte. */
    private enum M {
        BOIS(SoundType.WOOD, MapColor.WOOD, 2.0f), METAL(SoundType.METAL, MapColor.METAL, 3.0f), LAINE(SoundType.WOOL, MapColor.COLOR_RED, 0.6f),
        TERRE(SoundType.DECORATED_POT, MapColor.TERRACOTTA_ORANGE, 0.6f), PLASTIQUE(SoundType.STONE, MapColor.QUARTZ, 1.5f);

        final SoundType son;
        final MapColor couleur;
        final float durete;

        M(SoundType son, MapColor couleur, float durete) {
            this.son = son;
            this.couleur = couleur;
            this.durete = durete;
        }
    }

    private static final M BOIS = M.BOIS, METAL = M.METAL, LAINE = M.LAINE, TERRE = M.TERRE, PLASTIQUE = M.PLASTIQUE;

    static void enregistrer() {
        // <meubles>
        m("refrigerateur_tombe", 1, 1, 2, METAL, 0, false, "1 0 0 15 11 15;1 0 1 15 11 16");
        m("table_renversee", 2, 1, 1, BOIS, 0, false, "1.5 0 2 16 15 5,1.5 0 5 16 13 15;0 0 2 14.5 15 5,0 0 5 14.5 13 15");
        m("tabouret_bar", 1, 1, 1, METAL, 0, false, "3.5 0 3.5 12.5 14 12.5");
        m("lit_enfant", 1, 1, 2, BOIS, 0, false, "0.8 0 0 15.2 8 15.5;0.8 0 0.5 15.2 8 16,0.8 8 0.5 15.2 13 2");
        m("lit_superpose_bois", 1, 2, 2, BOIS, 0, false, "0.6 0 0 15.4 8 15.5,0.6 8 13.7 2.4 16 15.5,13.6 8 13.7 15.4 16 15.5;0.6 0 0.5 15.4 8 16,0.6 8 0.5 2.4 16 2.3,13.6 8 0.5 15.4 16 2.3;0.6 2 0 15.4 8.5 15.5,0.6 0 13.7 2.4 2 15.5,13.6 0 13.7 15.4 2 15.5;0.6 2 0.5 15.4 8.5 16,0.6 0 0.5 2.4 2 2.3,13.6 0 0.5 15.4 2 2.3");
        m("bureau_chambre", 2, 1, 1, BOIS, 0, false, "1 0 2 16 11 15;0 0 2 15 11 15");
        m("lampadaire_salon", 1, 2, 1, METAL, 13, false, "4.5 0 4.5 11.5 16 11.5;4.5 0 4.5 11.5 13 11.5");
        m("cadre_mural", 1, 1, 1, BOIS, 0, true, "2 4 0 14 14 1.2");
        m("horloge_murale", 1, 1, 1, METAL, 0, true, "3 4 0 13 14 1.6");
        m("rideau_gauche", 1, 2, 1, LAINE, 0, true, "0 0 0.6 9 16 4;0 0 0.6 9 15 4");
        m("rideau_droit", 1, 2, 1, LAINE, 0, true, "7 0 0.6 16 16 4;7 0 0.6 16 15 4");
        m("store_venitien", 1, 1, 1, METAL, 0, true, "0 0 0.4 16 16 2.8");
        m("tapis_salon", 2, 1, 3, LAINE, 0, true, "0.8 0 0 16 0.7 15;0 0 0 15.2 0.7 15;0.8 0 0 16 0.7 16;0 0 0 15.2 0.7 16;0.8 0 1 16 0.7 16;0 0 1 15.2 0.7 16");
        m("plante_pot", 1, 1, 1, TERRE, 0, false, "4 0 4 12 6.2 12,3 6.2 3 13 15 13");
        m("plante_morte", 1, 1, 1, TERRE, 0, false, "4 0 4 12 6.2 12,4 6.2 4 12 12 12");
        m("plante_renversee", 1, 1, 1, TERRE, 0, false, "1 0 3 15 5 13");
        m("tableau_blanc", 2, 1, 1, METAL, 0, true, "1.5 1.5 0 16 15.5 1.2;0 1.5 0 14.5 15.5 1.2");
        m("tableau_liege", 1, 1, 1, BOIS, 0, true, "1.2 2.5 0 14.8 14.5 1");
        m("ecran_mural", 2, 1, 1, METAL, 0, true, "1.5 0.5 0 16 16 1.8;0 0.5 0 14.5 16 1.8");
        m("ecran_mural_casse", 2, 1, 1, METAL, 0, true, "1.5 0.2 0 16 16 2.4;0 0.2 0 14.5 16 2.4");
        m("photocopieur", 1, 1, 1, PLASTIQUE, 0, false, "0.8 0 1.4 15.2 13 14.6,1 13 1.6 11.5 15.4 13");
        m("fontaine_eau", 1, 2, 1, PLASTIQUE, 0, false, "3.8 0 3.2 12.2 16 12.4;3.8 0 3.2 12.2 2 12.4,4 2 4 12 13 12");
        m("poubelle_bureau", 1, 1, 1, METAL, 0, false, "4 0 4 12 9 12");
        m("comptoir_accueil", 1, 1, 1, BOIS, 0, false, "0 0 9.5 16 15.6 16,0 9.8 1 16 11.2 9.5");
        m("gaine_tombee", 1, 1, 2, METAL, 0, false, "1.5 0 0 14.5 9 14;1.5 0 2 14.5 9 16");
        m("pupitre_ecole", 1, 1, 1, BOIS, 0, false, "0.6 9 2.4 15.4 12.2 13.6,0.8 0 3.4 2 9 12.6,14 0 3.4 15.2 9 12.6");
        m("chaise_ecole", 1, 1, 1, BOIS, 0, false, "4 0 4 12 7.6 12.4,4 7.6 3.4 12 15 5");
        m("casiers_ecole", 1, 2, 1, METAL, 0, false, "0 0 0.6 16 16 8.9;0 0 0.6 16 14.6 8.9");
        m("casiers_ecole_ouverts", 1, 2, 1, METAL, 0, false, "0 0 0.6 16 16 8.4,14.6 1.6 8.4 16 16 15.8;0 0 0.6 16 14.6 8.4,14.6 0 8.4 16 14.4 15.8");
        m("lit_hopital", 1, 1, 2, METAL, 0, false, "1.2 0 0 14.8 9.4 14.8;1.2 0 1.2 14.8 9.4 16,1.4 9.4 1.2 14.6 13.6 8");
        m("lit_hopital_renverse", 1, 1, 2, METAL, 0, false, "1 0 0 15 14.4 14.8;1 0 1.2 15 14.4 16");
        m("pied_perfusion", 1, 2, 1, METAL, 0, false, "4 0 4 12 2.5 12,7 2.5 7 9 16 9;7 0 7 9 15 9");
        m("paravent_hopital", 2, 2, 1, METAL, 0, false, "1 0 5 16 16 11;0 0 5 15 16 11;1 0 5 16 13 11;0 0 5 15 13 11");
        m("moniteur_medical", 1, 2, 1, METAL, 0, false, "3 0 3 13 3 13,3.4 11 4 12.6 15 12;3 2 5 13 12 10");
        m("lampe_operation", 1, 1, 1, METAL, 0, true, "2 7 2 14 16 14");
        m("paillasse_labo", 2, 1, 1, PLASTIQUE, 0, false, "0 0 1.4 16 12 14.6;0 0 1.4 16 12 14.6");
        m("paillasse_labo_cassee", 2, 1, 1, PLASTIQUE, 0, false, "0 0 1.4 16 12 14.6;0 0 1.4 16 12 14.6");
        m("armoire_pharmacie", 1, 2, 1, METAL, 0, false, "0.8 0 1 15.2 16 11.6;0.8 0 1 15.2 13.6 11.6");
        m("fauteuil_roulant", 1, 1, 1, METAL, 0, false, "2 0 1.4 14 8.2 14,3.4 8.2 2.4 12.6 14.6 4.4");
        m("fauteuil_roulant_renverse", 1, 1, 1, METAL, 0, false, "0.6 0 1.5 15.6 11 15");
        m("rayon_magasin", 1, 2, 1, METAL, 0, false, "0 0 0.6 16 16 13.8;0 0 0.6 16 14 13.8");
        m("rayon_magasin_vide", 1, 2, 1, METAL, 0, false, "0 0 0.6 16 16 13.8;0 0 0.6 16 14 13.8");
        m("rayon_magasin_tombe", 1, 1, 2, METAL, 0, false, "0 0 0 16 11.5 4,0 0 4 16 2.5 13;0 0 1 16 11.5 16");
        m("caisse_supermarche", 2, 1, 1, METAL, 0, false, "0 0 2.4 16 12 14;0 0 2.4 16 12 14,6 12 3 13 16 8");
        m("vitrine_refrigeree", 2, 2, 1, METAL, 0, false, "0.2 0 1 16 16 13;0 0 1 15.8 16 13;0.2 0 1 16 15 13;0 0 1 15.8 15 13");
        m("chariot_courses", 1, 1, 1, METAL, 0, false, "2 0 1.5 14 14 15");
        m("portant_vetements", 2, 2, 1, METAL, 0, false, "1 0 3 16 2 13,2 8 4.5 16 16 11.5;0 0 3 15 2 13,0 8 4.5 14 16 11.5;2 0 4.5 16 12 11.5;0 0 4.5 14 12 11.5");
        m("mannequin", 1, 2, 1, PLASTIQUE, 0, false, "3.5 0 4 12.5 16 12;3.5 0 4 12.5 14.6 12");
        m("banc_eglise", 2, 1, 1, BOIS, 0, false, "0 0 2.6 16 7.6 13,0 7.6 1.6 16 15 4.4;0 0 2.6 16 7.6 13,0 7.6 1.6 16 15 4.4");
        m("bougeoir", 1, 2, 1, METAL, 0, false, "4.5 0 4.5 11.5 16 11.5;4.5 0 4.5 11.5 8 11.5,2 4 6 14 13 10");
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
