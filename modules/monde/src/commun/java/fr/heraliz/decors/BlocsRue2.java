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
 * Objets d'extérieur de la nouvelle île (24/12), deuxième partie : industrie, port, jardins, camps militaires et grand froid. Mêmes blocs que le mobilier
 * d'intérieur (fr.heraliz.decors.bloc.Meuble : facing et case). Un objet par ligne : nom, largeur, hauteur et profondeur en cases, matière, lumière,
 * traversable, boîtes de collision (en points, case par case, « ; » entre deux cases).
 * Les lignes entre les deux repères sont écrites par modules/monde/outils/rue2/fabriquer_rue2.py, jamais à la main ; identifiants figés.
 */
final class BlocsRue2 {
    private BlocsRue2() {}

    /** Matière : son, dureté, couleur sur la carte. */
    private enum M {
        BOIS(SoundType.WOOD, MapColor.WOOD, 2.0f), METAL(SoundType.METAL, MapColor.METAL, 3.0f), TISSU(SoundType.WOOL, MapColor.COLOR_LIGHT_GRAY, 0.8f);

        final SoundType son;
        final MapColor couleur;
        final float durete;

        M(SoundType son, MapColor couleur, float durete) {
            this.son = son;
            this.couleur = couleur;
            this.durete = durete;
        }
    }

    private static final M BOIS = M.BOIS, METAL = M.METAL, TISSU = M.TISSU;

    static void enregistrer() {
        // <objets>
        o("armoire_electrique", 1, 2, 1, METAL, 0, false, "0.6 0 0.4 15.4 16 10.6;0.6 0 0.4 15.4 14.2 10.6");
        o("armoire_electrique_ouverte", 1, 2, 1, METAL, 0, false, "0.6 0 0.4 15.4 16 10;0.6 0 0.4 15.4 14.2 10");
        o("transformateur", 2, 2, 2, METAL, 0, false, "3 0 0 16 2.4 10,1 2.4 0 16 16 9;0 0 0 13 2.4 10,0 2.4 0 15 16 9;3 0 6 16 2.4 16,1 2.4 7.4 16 16 16;0 0 6 13 2.4 16,0 2.4 7.4 15 16 16;1 0 0 16 5.6 9,7 5.6 0 16 13.2 5.6;0 0 0 15 5.6 9,0 5.6 0 8 13.2 5.6;1 0 7.4 16 5.6 16,7 5.6 7.8 16 13.2 16;0 0 7.4 15 5.6 16,0 5.6 7.8 8 13.2 16");
        o("moteur_diesel", 2, 2, 1, METAL, 0, false, "0.6 0 1.6 16 2.6 14.4,1.4 2.6 1.8 6.4 16 14.2,8 2.6 3.6 16 16 13;0 0 1.6 15.4 2.6 14.4,0 2.6 3.6 14 16 13;1.4 0 1.8 6.4 4.6 14.2,8 0 3.6 16 1.6 13,9 1.6 1.9 16 11.6 11.4;0 0 3.6 14 1.6 13,0 1.6 1.9 13 11.6 11.4");
        o("touret_cable", 1, 1, 1, BOIS, 0, false, "1.4 0 2.2 14.6 14.6 13.8");
        o("pupitre_commande", 2, 1, 1, METAL, 5, false, "0.4 0 1.2 16 9 14.8,0.2 9 1.2 16 11.2 8.6,0.2 11.2 1.2 16 16 6.6;0 0 1.2 15.6 9 14.8,0 9 1.2 15.8 11.2 8.6,0 11.2 1.2 15.8 16 6.6");
        o("pupitre_commande_eteint", 2, 1, 1, METAL, 0, false, "0.4 0 1.2 16 9 14.8,0.2 9 1.2 16 11.2 8.6,0.2 11.2 1.2 16 16 6.6;0 0 1.2 15.6 9 14.8,0 9 1.2 15.8 11.2 8.6,0 11.2 1.2 15.8 16 6.6");
        o("ecran_controle", 1, 1, 1, METAL, 0, false, "1.4 0 2.4 14.6 13.4 13.8");
        o("console_radar", 2, 2, 1, METAL, 7, false, "0.6 0 1 16 11.4 15.4,0.6 11.4 1 16 16 10;0 0 1 15.4 11.4 15.4,0 11.4 1 15.4 16 10;0.6 0 1 16 13 10;0 0 1 15.4 13 10");
        o("table_tactique", 2, 1, 1, BOIS, 0, false, "0.6 10.6 1.2 16 12.2 15.2,2.6 0 1.4 4.4 10.6 14.4;0 10.6 1.2 15.4 12.2 15.2,12 0 1.4 13.8 10.6 14.4,6.4 12.2 2.6 14.4 16 8.6");
        o("vanne_volant", 1, 1, 1, METAL, 0, false, "0 2 2 16 14 13.6,1.4 1.4 14.4 14.6 14.6 15.8");
        o("pompe_industrielle", 1, 1, 1, METAL, 0, false, "0.6 0 2.4 15.4 4 13.6,0 2.6 3.2 15.4 13.2 12.8,0.8 13.2 5.2 6.4 16 10.8");
        o("cuve_inox", 2, 2, 2, METAL, 0, false, "3.4 0 0 16 16 12.2;0 0 0 12.6 16 12.2;3.4 0 3 16 16 16;0 0 3 12.6 16 16;3.4 0 0 16 11.4 12.2,7 11.4 0 16 15.4 8.6;0 0 0 12.6 11.4 12.2,0 11.4 0 9 15.4 8.6;3.4 0 3 16 11.4 16,7 11.4 6.6 16 15.4 16;0 0 3 12.6 11.4 16,0 11.4 6.6 9 15.4 16");
        o("convoyeur", 1, 1, 1, METAL, 0, false, "0.6 8.4 0 15.4 11.4 16,0.6 0 6 15.4 8.4 10,0.6 11.4 0 2 12.4 16,14 11.4 0 15.4 12.4 16");
        o("bitte_amarrage", 1, 1, 1, METAL, 0, false, "1.6 0 1.6 14.4 1.4 14.4,3.6 1.4 3.6 12.4 12 12.4");
        o("bouee_cardinale", 1, 2, 1, METAL, 0, false, "0.8 0 0.8 15.2 9.6 15.2,4.6 9.6 4.6 11.4 16 11.4;4.6 0 4.6 11.4 8 11.4");
        o("casier_peche", 1, 1, 1, BOIS, 0, false, "0.6 0 2 15.4 11 14,0.6 11 4.2 15.4 16 11.8");
        o("filet_peche", 2, 1, 1, TISSU, 0, false, "2 0 2 16 2.4 15,6 2.4 4 16 7.6 12.4;0 0 2 14 2.4 15,0 2.4 4 8 7.6 12.4");
        o("balise_polaire", 1, 2, 1, TISSU, 0, false, "7 0 7 9.6 16 9.4;7 0 7 9.6 15.4 9.4");
        o("helice_avion", 3, 3, 1, METAL, 0, false, ";5 4 5.4 11 16 9;;4 5 5.4 16 11 9;3 3 0 13 13 15,0 5 5.4 16 11 9,5 0 5.4 11 16 9;0 5 5.4 12 11 9;;5 0 5.4 11 12 9;");
        o("casier_militaire", 1, 2, 1, METAL, 0, false, "0.8 0 1 15.2 16 14.4;0.8 0 1 15.2 15 14.4");
        o("ratelier_vide", 1, 2, 1, BOIS, 0, false, "0.4 0 1 15.6 3.4 14.2,0.4 3.4 1 15.6 16 6.6;0.4 0 1 15.6 14.6 6.6");
        o("sacs_sable", 1, 1, 1, TISSU, 0, false, "0 0 1.6 16 16 14.4");
        o("sacs_sable_angle", 1, 1, 1, TISSU, 0, false, "1.6 0 1.6 16 16 14.4,1.6 0 14.4 14.4 16 16");
        o("antenne_mobile", 1, 3, 1, METAL, 0, false, "6.6 0 6.6 9.4 16 9.4,1.6 0 1.6 14.4 1 14.4,5.8 11 9.2 10.2 16 11.4;6.6 0 6.6 9.4 16 9.4,5.8 0 9.2 10.2 0.6 11.4;6.6 0 6.6 9.4 15.4 9.4");
        o("parabole_sol", 2, 2, 2, METAL, 0, false, "5.4 0 0 16 2.6 8.6,5 11.6 0 16 16 4,3.4 0 6 12 7.4 12;0 0 0 10.6 2.6 8.6,0 11.6 0 11 16 4;5.4 0 3.4 16 2.6 16,13.6 2.6 9.6 16 16 14.6,5 11.6 6.4 16 16 16;0 0 3.4 10.6 2.6 16,0 2.6 9.6 2.4 16 14.6,0 11.6 6.4 11 16 16;5 0 0 16 12 4;0 0 0 11 12 4;5 0 6.4 16 12 16;0 0 6.4 11 12 16");
        o("corde_linge", 2, 2, 1, TISSU, 0, true, ";;;");
        o("balancoire", 3, 2, 1, METAL, 0, false, "1.2 0 0.4 4.4 16 15.6,10.8 8 7.6 16 8.9 11.6;0 8 7.6 3.2 8.9 11.6;11.6 0 0.4 14.8 16 15.6;2.4 0 3.6 4.6 16 12.4,2 13.4 7 16 15.4 9;0 13.4 7 16 15.4 9;11.4 0 3.6 13.6 16 12.4,0 13.4 7 14 15.4 9");
        o("toboggan", 1, 2, 2, METAL, 0, false, "2.8 9 0 13.2 16 2,2.8 3 2 13.2 11.6 9,2.8 0 9 13.2 4.4 16;2.6 0 0 13.4 16 8,2.8 12 8 13.2 16 13,2.8 9 13 13.2 16 16;2.8 0 0 13.2 1.4 2;2.6 0 0 13.4 8.6 8,2.6 8.6 4.4 4 15.4 8,12 8.6 4.4 13.4 15.4 8,2.8 0 8 13.2 6 13,2.8 0 13 13.2 1.4 16");
        o("tourniquet", 2, 1, 2, METAL, 0, false, "3.2 0 0 16 4.6 12.8,14.4 4.6 0 16 8 1.6;0 0 0 12.8 4.6 12.8,0 4.6 0 1.6 8 1.6;3.2 0 3.2 16 4.6 16,14.4 4.6 14.4 16 8 16;0 0 3.2 12.8 4.6 16,0 4.6 14.4 1.6 8 16");
        o("barbecue", 1, 1, 1, METAL, 0, false, "2 0 2 14 12.8 14");
        o("parasol", 1, 3, 1, TISSU, 0, false, "2.4 0 2.4 13.6 1.6 13.6,7 1.6 7 9.2 16 9.2;7 0 7 9.2 16 9.2;7 0 7 9.2 14.6 9.2");
        o("transat", 1, 1, 2, BOIS, 0, false, "1.6 0 0 14.4 6.2 15.2;1.6 0 5 14.4 6.2 16,1.8 6.2 3 14.2 15.8 12.6");
        o("niche_chien", 1, 1, 1, BOIS, 0, false, "1 0 1.4 15 9 14,4 9 1 12 14 15");
        o("velo_abandonne", 2, 1, 1, METAL, 0, true, "1 0 3 16 1.6 15;0 0 3 14 1.6 15");
        o("tente_igloo", 2, 1, 2, TISSU, 0, false, "4 0 0 12 10 12,6 10 0 16 14.6 10;4 0 0 12 10 12,0 10 0 10 14.6 10;4 0 4 12 10 16,12 0 1.6 16 12 6,6 10 6 16 14.6 16;4 0 4 12 10 16,0 0 1.6 4 12 6,0 10 6 10 14.6 16");
        o("panneau_stop", 1, 2, 1, METAL, 0, false, "7.2 0 5.2 8.8 16 6.8;7.2 0 5.2 8.8 14 6.8,1.2 0.6 6.4 14.8 14.2 7.6");
        o("panneau_virage", 1, 2, 1, METAL, 0, false, "7.2 0 5.2 8.8 16 6.8;7.2 0 5.2 8.8 12 6.8,2 1.8 6.4 14 8 7.6,5.4 8 6.4 10.6 14 7.6");
        o("panneau_limite", 1, 2, 1, METAL, 0, false, "7.2 0 5.2 8.8 16 6.8;7.2 0 5.2 8.8 14 6.8,1.6 1 6.4 14.4 14.2 7.6");
        o("panneau_direction", 2, 3, 1, METAL, 0, false, "6.2 0 5.4 7.8 16 7;7.2 0 5.4 8.8 16 7;6.2 0 5.4 7.8 16 7,2 9.4 6.8 16 16 8;7.2 0 5.4 8.8 16 7,0 9.4 6.8 15 16 8;6.2 0 5.4 7.8 14 7,1.4 5.6 6.8 16 13.2 8,2 0 6.8 16 5 8;7.2 0 5.4 8.8 14 7,0 5.6 6.8 14.4 13.2 8,0 0 6.8 15 5 8");
        o("panneau_ville", 2, 2, 1, METAL, 0, false, "5.2 0 5.2 6.8 16 6.8;9.2 0 5.2 10.8 16 6.8;5.2 0 5.2 6.8 13 6.8,1.4 0.6 5.4 16 13.4 7.6;9.2 0 5.2 10.8 13 6.8,0 0.6 5.4 14.6 13.4 7.6");
        o("panneau_gare", 1, 2, 1, METAL, 0, false, "7.2 0 5.2 8.8 16 6.8;7.2 0 5.2 8.8 14 6.8,1.4 0.8 6.4 14.6 14 7.6");
        o("feu_tricolore", 1, 3, 1, METAL, 0, false, "6.4 0 3.9 9.6 16 7.1;6.4 0 3.9 9.6 16 7.1,3.6 11.6 6.6 12.4 16 10.4,9.2 1.2 3.4 13.4 10 7.2;6.4 0 3.9 9.6 14.6 7.1,3.6 0 6.6 12.4 14 10.4");
        o("glissiere", 1, 1, 1, METAL, 0, false, "0 5.6 6.6 16 12 9.4,6.6 0 4.2 9.4 11 6.6");
        o("glissiere_bout", 1, 1, 1, METAL, 0, false, "0 0 4.2 6 11 9.4,6 0 6.6 11 7 9.6,11 0 6 16 3 10.4");
        o("glissiere_pliee", 1, 1, 1, METAL, 0, false, "0 3.4 1.4 16 11.4 9");
        o("borne_incendie", 1, 1, 1, METAL, 0, false, "3.8 0 3.8 12.2 1.2 12.2,4.2 1.2 4.6 11.8 14.6 12.6");
        o("plaque_egout", 1, 1, 1, METAL, 0, true, "1.6 0 1.6 14.4 0.4 14.4");
        o("grille_egout", 1, 1, 1, METAL, 0, true, "1 0 0.4 15 0.7 10.4");
        o("poubelle_ville", 1, 1, 1, METAL, 0, false, "2.4 0 2.4 13.6 13.4 13.6");
        o("cabine_telephone", 1, 3, 1, METAL, 0, false, "1 0 1 15 1 15,1 1 1 15 16 2.4,1 1 1 2.2 16 15,13.8 1 1 15 16 15;1 0 1 15 16 2.4,1 0 1 2.2 16 15,13.8 0 1 15 16 15,3.4 4.4 2.4 12.6 16 5.4;1 0 1 15 6 2.4,1 0 1 2.2 6 15,13.8 0 1 15 6 15,0.6 5.6 0.6 15.4 10.6 15.4");
        o("abribus", 3, 3, 1, METAL, 0, false, "1 0 1 16 16 2.6,1 0 2.4 2.2 16 14.2;0 0 1 16 16 2.6,3 0 2.6 16 8 9.8;0 0 1 15.2 16 2.6,14 0 13 15.2 16 14.2,0 0 2.6 12.4 8 9.8;1 0 1 16 16 2.6,1 0 2.4 2.2 16 14.2;0 0 1 16 16 2.6;0 0 1 15.2 16 2.6,14 0 13 15.2 16 14.2;1 0 1 16 4 2.6,1 0 2.4 2.2 4 14.2,0 5.4 0 16 9 15.6;0 0 1 16 4 2.6,0 5.4 0 16 9 15.6;0 0 1 15.2 4 2.6,14 0 13 15.2 6 14.2,0 5.4 0 16 9 15.6");
        o("parcmetre", 1, 2, 1, METAL, 0, false, "5.6 0 5.6 10.4 1.2 10.4,6.9 1.2 6.9 9.1 16 9.1;6.9 0 6.9 9.1 1.2 9.1,4.8 1.2 5.8 11.2 13.8 10.2");
        o("boite_lettres_pied", 1, 1, 1, METAL, 0, false, "6.8 0 5.8 9.2 9 8.2,3.6 9 3.2 12.6 16 12.2");
        o("jardiniere", 1, 1, 1, BOIS, 0, false, "0.6 0 0.6 15.4 9 15.4");
        o("poteau_electrique_mat", 1, 1, 1, BOIS, 0, false, "5.7 0 5.7 10.3 16 10.3");
        o("poteau_electrique_pied", 1, 1, 1, BOIS, 0, false, "5.7 0 5.7 10.3 16 10.3");
        o("poteau_electrique_tete", 3, 1, 1, BOIS, 0, false, "2.4 7.4 9.8 16 9.8 12.2;5.7 0 5.7 10.3 14.6 10.3,0 7.4 9.8 16 9.8 12.2;0 7.4 9.8 13.6 9.8 12.2");
        o("transformateur_poteau", 1, 1, 1, METAL, 0, false, "2.6 1.4 3 13.4 13 13.8,5 3 0 11 11 3");
        o("auvent_toile_rouge", 1, 1, 1, TISSU, 0, true, "0 8 0 16 16 15.8");
        o("auvent_toile_bleue", 1, 1, 1, TISSU, 0, true, "0 8 0 16 16 15.8");
        o("auvent_toile_safran", 1, 1, 1, TISSU, 0, true, "0 8 0 16 16 15.8");
        o("toile_tendue", 1, 1, 1, TISSU, 0, true, "0 14 0 16 15.6 16");
        o("banquette_orientale", 1, 1, 1, TISSU, 0, false, "0 0 0 16 5 13.4,1.8 5 0 14.2 13.4 4.4");
        o("banquette_orientale_angle", 1, 1, 1, TISSU, 0, false, "0 0 0 16 5 13.4,0 0 13.4 13.4 5 16,0 5 0 16 13.4 4.4,0 5 4.4 4.4 13.4 16");
        o("table_plateau", 1, 1, 1, METAL, 0, false, "1.6 0 1.6 14.4 7.4 14.4");
        o("sacs_epices", 1, 1, 1, TISSU, 0, false, "0.8 0 1.4 8.4 8.6 9.4,8 0 1 15.4 9.4 8.6,4.6 0 7.8 12.2 7.6 15.4");
        o("etagere_poteries", 1, 2, 1, BOIS, 0, false, "0.4 0 1 15.6 16 13.2;0.4 0 1 15.6 15 13.2");
        o("tour_potier", 1, 1, 1, BOIS, 0, false, "1.2 0 2 14 2.4 14.8,0.2 2.4 0.6 15.8 8.6 3.4,4 2.4 4.8 11.2 10.2 12,5.2 10.2 6 10 15.4 10.8");
        o("metier_a_tisser", 2, 2, 1, BOIS, 0, false, "0.6 0 0.6 3.4 16 12.4,3.2 2 3.2 16 16 8;12.6 0 0.6 15.4 16 12.4,0 2 3.2 12.8 16 8;0.6 0 0.6 3.4 15.4 12.4,3.2 0 3.2 16 14 8;12.6 0 0.6 15.4 15.4 12.4,0 0 3.2 12.8 14 8");
        o("rouleaux_tapis", 1, 1, 1, TISSU, 0, false, "1 0 0.6 15 15 5.4,0.6 0 6.8 15.4 4 15.2");
        o("bout_poutre", 1, 1, 1, BOIS, 0, true, "4.5 8.5 0 11.5 15.5 12");
        o("climatiseur", 1, 1, 1, METAL, 0, false, "1 3.6 0 15.6 14.2 6.8");
        o("etal_bois", 2, 1, 1, BOIS, 0, false, "0.6 9 1.2 16 14 14.8,2 0 2.4 4.8 9 13.8,5.6 0 8.2 12.4 4.2 15;0 9 1.2 15.4 14 14.8,11.2 0 2.4 14 9 13.8");
        // </objets>
    }

    private static void o(String nom, int l, int h, int p, M m, int lumiere, boolean traversable, String boites) {
        VoxelShape[] formes = formes(nom, l * h * p, boites);
        Blocs.bloc(nom, () -> {
            BlockBehaviour.Properties pr = BlockBehaviour.Properties.of().mapColor(m.couleur).strength(m.durete, 6.0f).sound(m.son).noOcclusion()
                    .noLootTable().pushReaction(PushReaction.BLOCK).isViewBlocking((s, g, q) -> false).isSuffocating((s, g, q) -> false);
            if (lumiere > 0) pr.lightLevel(s -> lumiere);
            return Meuble.creer(traversable ? pr.noCollission() : pr, l, h, p, traversable, formes);
        });
    }

    /** « x0 y0 z0 x1 y1 z1,... » par case, « ; » entre deux cases, rien pour une case vide. */
    private static VoxelShape[] formes(String nom, int cases, String texte) {
        String[] t = texte.split(";", -1);
        if (t.length != cases) throw new IllegalArgumentException("boîtes de " + nom + " : " + t.length + " cases au lieu de " + cases);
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
