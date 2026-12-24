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
    enum M {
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
        m("cuisine_meuble_bas", 1, 1, 1, BOIS, 0, false, "0 0 0 16 14.5 14.8");
        m("cuisine_evier", 1, 1, 1, BOIS, 0, false, "0 0 0 16 14.5 14.8");
        m("cuisine_plaques", 1, 1, 1, METAL, 0, false, "0.3 0 0.4 15.7 15.4 14.6");
        m("cuisine_meuble_haut", 1, 1, 1, BOIS, 0, true, "0 3.4 0 16 16 7.2");
        m("cuisine_hotte", 1, 1, 1, METAL, 0, true, "0 4.6 0 16 7.5 9.4,4 7.5 0 12 16 6");
        m("cuisine_meuble_casse", 1, 1, 1, BOIS, 0, false, "0 0 0 16 14.5 14.8");
        m("refrigerateur", 1, 2, 1, METAL, 0, false, "1 0 0.3 15 16 14.4;1 0 0.3 15 13.4 14.4");
        m("refrigerateur_ouvert", 1, 2, 1, METAL, 0, false, "1 0 0.3 15 16 11.4,1 1 11.4 4.6 16 16;1 0 0.3 15 13.4 11.4,1 0 11.4 4.6 3.6 16");
        m("table_cuisine", 2, 1, 1, BOIS, 0, false, "0.4 11.2 0.6 16 12.5 15.4,1.2 0 1.4 3.2 11.2 14.6;0 11.2 0.6 15.6 12.5 15.4,12.8 0 1.4 14.8 11.2 14.6");
        m("chaise_bois", 1, 1, 1, BOIS, 0, false, "3.7 0 3.4 12.3 8.3 12.2,3.8 8.3 2.4 12.2 16 5");
        m("chaise_bois_renversee", 1, 1, 1, BOIS, 0, false, "1.6 0 2.4 14.6 8.6 13.8");
        m("baignoire", 2, 1, 1, FAIENCE, 0, false, "0.3 0 0.3 16 10.2 15.4;0 0 0.3 15.7 10.2 15.4");
        m("douche", 1, 2, 1, FAIENCE, 0, false, "0.2 0 0.2 15.8 1.7 15.8,0.2 1.7 0.2 0.8 16 15.8;0.2 0 0.2 0.8 14.8 15.8");
        m("lavabo_colonne", 1, 1, 1, FAIENCE, 0, false, "1.6 9.4 0.2 14.4 14.6 11.6,5.8 0 1.4 10.2 9.4 6.6");
        m("miroir_mural", 1, 1, 1, FAIENCE, 0, true, "2 1.6 0 14 15.4 1");
        m("toilettes", 1, 1, 1, FAIENCE, 0, false, "3.8 0 4.2 12.2 8 14.8,3 5.4 0.2 13 15.4 4.4");
        m("machine_a_laver", 1, 1, 1, METAL, 0, false, "0.7 0 0.5 15.3 15 14.4");
        m("porte_serviettes", 1, 1, 1, TISSU, 0, true, "1.2 3 0 14.8 14.2 2.4");
        m("canape_use", 2, 1, 1, TISSU, 0, false, "0.3 0 0.8 16 8 14.4,0.3 8 0.8 3.4 9.6 14.4,3.4 8 0.5 16 14.8 5.4;0 0 0.8 15.7 8 14.4,12.6 8 0.8 15.7 9.6 14.4,0 8 0.5 12.6 14.8 5.4");
        m("fauteuil_use", 1, 1, 1, TISSU, 0, false, "0.3 0 0.8 15.7 8 14.4,0.3 8 0.8 3.4 9.6 14.4,12.6 8 0.8 15.7 9.6 14.4,3.4 8 0.5 12.6 14.8 5.4");
        m("table_basse", 2, 1, 1, BOIS, 0, false, "1.6 0 2 16 7 14;0 0 2 14.4 7 14");
        m("meuble_tele", 2, 1, 1, BOIS, 0, false, "0.5 0 1.4 16 7.7 13.6,6.4 7.7 5.4 16 16 7.4;0 0 1.4 15.5 7.7 13.6,0 7.7 5.4 9.6 16 7.4");
        m("bibliotheque", 1, 2, 1, BOIS, 0, false, "0.2 0 1 15.8 16 10;0.2 0 1 15.8 15 10");
        m("bibliotheque_renversee", 1, 1, 2, BOIS, 0, false, "0.8 0 0 14.6 9.2 11.8;0.8 0 1 14.6 9.2 16");
        m("lit_simple", 1, 1, 2, TISSU, 0, false, "0.3 0 0 15.7 8.2 15.6;0.3 0 0.2 15.7 8.2 16,0.3 8.2 0.2 15.7 14.6 1.6");
        m("lit_double", 2, 1, 2, TISSU, 0, false, "0.3 0 0 16 8.2 15.6;0 0 0 15.7 8.2 15.6;0.3 0 0.2 16 8.2 16,0.3 8.2 0.2 16 15.4 1.6;0 0 0.2 15.7 8.2 16,0 8.2 0.2 15.7 15.4 1.6");
        m("lit_defait", 2, 1, 2, TISSU, 0, false, "0.3 0 0 16 8.2 15.6;0 0 0 15.7 8.2 15.6;0.3 0 0.2 16 8.2 16,0.3 8.2 0.2 16 15.4 1.6;0 0 0.2 15.7 8.2 16,0 8.2 0.2 15.7 15.4 1.6");
        m("table_chevet", 1, 1, 1, BOIS, 0, false, "2.6 0 2 13.4 9.8 12.4,3.6 9.8 4 8.4 16 8.8");
        m("armoire_chambre", 2, 2, 1, BOIS, 0, false, "0.7 0 1 16 16 12.4;0 0 1 15.3 16 12.4;0.7 0 1 16 14.6 12.4;0 0 1 15.3 14.6 12.4");
        m("armoire_renversee", 2, 1, 2, BOIS, 0, false, "0.8 0 0 16 12 15;0 0 0 15.2 12 15;0.8 0 0.6 16 12 16;0 0 0.6 15.2 12 16");
        m("etagere_militaire", 2, 2, 1, METAL, 0, false, "0.4 0 1.4 16 16 14.4;0 0 1.4 15.6 16 14.4;0.4 0 1.4 16 15.6 14.4;0 0 1.4 15.6 15.6 14.4");
        m("etagere_militaire_penchee", 2, 2, 1, METAL, 0, false, "1 0 6 9 6 15.6,4 5 1.6 16 16 13.6,12 0 1.6 16 5 13.6;0 5 1.6 11 16 13.6,0 0 1.6 10.5 5 13.6;8 0 1.6 16 15.5 13.6;0 0 1.6 15.6 15.5 13.6");
        m("etagere_militaire_tombee", 2, 1, 2, METAL, 0, false, "3 0 0 16 11 10.4,4.6 0 7 12 5 14.4;0 0 0 12.4 14.5 10.4,6.8 0 5 13.8 5.4 14.4;3 0 4 16 11 16;0 0 4 12.4 14.5 16");
        m("etagere_medicale", 2, 2, 1, METAL, 0, false, "0.4 0 1.4 16 16 14.4;0 0 1.4 15.6 16 14.4;0.4 0 1.4 16 15.6 14.4;0 0 1.4 15.6 15.6 14.4");
        m("etagere_medicale_penchee", 2, 2, 1, METAL, 0, false, "1 0 6 9 6 15.6,4 5 1.6 16 16 13.6,12 0 1.6 16 5 13.6;0 5 1.6 11 16 13.6,0 0 1.6 10.5 5 13.6;8 0 1.6 16 15.5 13.6;0 0 1.6 15.6 15.5 13.6");
        m("etagere_medicale_tombee", 2, 1, 2, METAL, 0, false, "3 0 0 16 11 10.4,4.6 0 7 12 5 14.4;0 0 0 12.4 14.5 10.4,6.8 0 5 13.8 5.4 14.4;3 0 4 16 11 16;0 0 4 12.4 14.5 16");
        m("etagere_garage", 2, 2, 1, METAL, 0, false, "0.4 0 1.4 16 16 14.4;0 0 1.4 15.6 16 14.4;0.4 0 1.4 16 15.6 14.4;0 0 1.4 15.6 15.6 14.4");
        m("etagere_garage_penchee", 2, 2, 1, METAL, 0, false, "1 0 6 9 6 15.6,4 5 1.6 16 16 13.6,12 0 1.6 16 5 13.6;0 5 1.6 11 16 13.6,0 0 1.6 10.5 5 13.6;8 0 1.6 16 15.5 13.6;0 0 1.6 15.6 15.5 13.6");
        m("etagere_garage_tombee", 2, 1, 2, METAL, 0, false, "3 0 0 16 11 10.4,4.6 0 7 12 5 14.4;0 0 0 12.4 14.5 10.4,6.8 0 5 13.8 5.4 14.4;3 0 4 16 11 16;0 0 4 12.4 14.5 16");
        m("etagere_conserves", 2, 2, 1, METAL, 0, false, "0.4 0 1.4 16 16 14.4;0 0 1.4 15.6 16 14.4;0.4 0 1.4 16 15.6 14.4;0 0 1.4 15.6 15.6 14.4");
        m("etagere_conserves_penchee", 2, 2, 1, METAL, 0, false, "1 0 6 9 6 15.6,4 5 1.6 16 16 13.6,12 0 1.6 16 5 13.6;0 5 1.6 11 16 13.6,0 0 1.6 10.5 5 13.6;8 0 1.6 16 15.5 13.6;0 0 1.6 15.6 15.5 13.6");
        m("etagere_conserves_tombee", 2, 1, 2, METAL, 0, false, "3 0 0 16 11 10.4,4.6 0 7 12 5 14.4;0 0 0 12.4 14.5 10.4,6.8 0 5 13.8 5.4 14.4;3 0 4 16 11 16;0 0 4 12.4 14.5 16");
        m("etagere_labo", 2, 2, 1, METAL, 0, false, "0.4 0 1.4 16 16 14.4;0 0 1.4 15.6 16 14.4;0.4 0 1.4 16 15.6 14.4;0 0 1.4 15.6 15.6 14.4");
        m("etagere_labo_penchee", 2, 2, 1, METAL, 0, false, "1 0 6 9 6 15.6,4 5 1.6 16 16 13.6,12 0 1.6 16 5 13.6;0 5 1.6 11 16 13.6,0 0 1.6 10.5 5 13.6;8 0 1.6 16 15.5 13.6;0 0 1.6 15.6 15.5 13.6");
        m("etagere_labo_tombee", 2, 1, 2, METAL, 0, false, "3 0 0 16 11 10.4,4.6 0 7 12 5 14.4;0 0 0 12.4 14.5 10.4,6.8 0 5 13.8 5.4 14.4;3 0 4 16 11 16;0 0 4 12.4 14.5 16");
        m("etagere_scelles", 2, 2, 1, METAL, 0, false, "0.4 0 1.4 16 16 14.4;0 0 1.4 15.6 16 14.4;0.4 0 1.4 16 15.6 14.4;0 0 1.4 15.6 15.6 14.4");
        m("etagere_scelles_penchee", 2, 2, 1, METAL, 0, false, "1 0 6 9 6 15.6,4 5 1.6 16 16 13.6,12 0 1.6 16 5 13.6;0 5 1.6 11 16 13.6,0 0 1.6 10.5 5 13.6;8 0 1.6 16 15.5 13.6;0 0 1.6 15.6 15.5 13.6");
        m("etagere_scelles_tombee", 2, 1, 2, METAL, 0, false, "3 0 0 16 11 10.4,4.6 0 7 12 5 14.4;0 0 0 12.4 14.5 10.4,6.8 0 5 13.8 5.4 14.4;3 0 4 16 11 16;0 0 4 12.4 14.5 16");
        m("etagere_atelier", 2, 2, 1, METAL, 0, false, "0.4 0 1.4 16 16 14.4;0 0 1.4 15.6 16 14.4;0.4 0 1.4 16 15.6 14.4;0 0 1.4 15.6 15.6 14.4");
        m("etagere_atelier_penchee", 2, 2, 1, METAL, 0, false, "1 0 6 9 6 15.6,4 5 1.6 16 16 13.6,12 0 1.6 16 5 13.6;0 5 1.6 11 16 13.6,0 0 1.6 10.5 5 13.6;8 0 1.6 16 15.5 13.6;0 0 1.6 15.6 15.5 13.6");
        m("etagere_atelier_tombee", 2, 1, 2, METAL, 0, false, "3 0 0 16 11 10.4,4.6 0 7 12 5 14.4;0 0 0 12.4 14.5 10.4,6.8 0 5 13.8 5.4 14.4;3 0 4 16 11 16;0 0 4 12.4 14.5 16");
        m("etagere_polaire", 2, 2, 1, METAL, 0, false, "0.4 0 1.4 16 16 14.4;0 0 1.4 15.6 16 14.4;0.4 0 1.4 16 15.6 14.4;0 0 1.4 15.6 15.6 14.4");
        m("etagere_polaire_penchee", 2, 2, 1, METAL, 0, false, "1 0 6 9 6 15.6,4 5 1.6 16 16 13.6,12 0 1.6 16 5 13.6;0 5 1.6 11 16 13.6,0 0 1.6 10.5 5 13.6;8 0 1.6 16 15.5 13.6;0 0 1.6 15.6 15.5 13.6");
        m("etagere_polaire_tombee", 2, 1, 2, METAL, 0, false, "3 0 0 16 11 10.4,4.6 0 7 12 5 14.4;0 0 0 12.4 14.5 10.4,6.8 0 5 13.8 5.4 14.4;3 0 4 16 11 16;0 0 4 12.4 14.5 16");
        m("etagere_vetements", 2, 2, 1, METAL, 0, false, "0.4 0 1.4 16 16 14.4;0 0 1.4 15.6 16 14.4;0.4 0 1.4 16 15.6 14.4;0 0 1.4 15.6 15.6 14.4");
        m("etagere_vetements_penchee", 2, 2, 1, METAL, 0, false, "1 0 6 9 6 15.6,4 5 1.6 16 16 13.6,12 0 1.6 16 5 13.6;0 5 1.6 11 16 13.6,0 0 1.6 10.5 5 13.6;8 0 1.6 16 15.5 13.6;0 0 1.6 15.6 15.5 13.6");
        m("etagere_vetements_tombee", 2, 1, 2, METAL, 0, false, "3 0 0 16 11 10.4,4.6 0 7 12 5 14.4;0 0 0 12.4 14.5 10.4,6.8 0 5 13.8 5.4 14.4;3 0 4 16 11 16;0 0 4 12.4 14.5 16");
        // </meubles>
    }

    /** Un meuble ; sert aussi aux autres listes (BlocsMeubles3). */
    static void m(String nom, int l, int h, int p, M m, int lumiere, boolean traversable, String boites) {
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
