package fr.heraliz.decors;

import static fr.heraliz.decors.BlocsMeubles.M.*;
import static fr.heraliz.decors.BlocsMeubles.m;

/**
 * Meubles à fouiller des grands lieux (24/12) : zones militaires, ateliers et hôpitaux, puis un objet « signature » pour la police, les pompiers,
 * la morgue, la pharmacie, la banque, la mine et les navires. Même écriture que {@link BlocsMeubles}. Les lignes entre les deux repères sont écrites par
 * modules/monde/outils/meubles/fabriquer_militaire.py, jamais à la main ; identifiants figés.
 */
final class BlocsMeubles3 {
    private BlocsMeubles3() {}

    static void enregistrer() {
        // <meubles>
        m("caisses_militaires_renversees", 2, 1, 2, BOIS, 0, false, "1.6 0 0 16 9.8 7.2,6.6 0 8 16 3.4 12;0 0 0 4.6 9.8 7.2,0 0 8 3.4 3.4 12;9.6 0 2.4 16 7.6 13.6,1.6 0 11.6 16 9.8 16;0 0 2.4 12.4 7.6 13.6,0 0 11.6 4.6 9.8 16");
        m("cartons_medicaux_eventres", 1, 1, 1, CARTON, 0, false, "1 0 1.6 9.4 6.4 9.4,9 0 5 15.4 5.8 11.6");
        m("casier_militaire_ouvert", 1, 2, 1, METAL, 0, false, "1.5 0 0.5 14.5 16 9.4,0.4 1.4 9.4 2.2 16 15.6;1.5 0 0.5 14.5 13.5 9.4,0.4 0 9.4 2.2 12.8 15.6");
        m("casier_militaire_tombe", 1, 1, 2, METAL, 0, false, "1.2 0 0 14.8 9.4 14.4,0.8 9.4 0 2.4 15.4 13;1.2 0 0.8 14.8 9.4 16,0.8 9.4 1.6 2.4 15.4 16");
        m("bureau_militaire", 2, 1, 1, METAL, 0, false, "0.3 11 0.7 16 12.1 15.3,0.9 0 1.6 9.6 11 14.8,1.8 12.1 2.2 10.4 16 7.6;0 11 0.7 15.7 12.1 15.3,6.4 0 1.6 15.1 11 14.8");
        m("bureau_militaire_renverse", 2, 1, 1, METAL, 0, false, "0.6 0 0.4 16 14.8 12.4;0 0 0.4 15.4 14.8 12.4");
        m("armoire_fusils_ouverte", 1, 2, 1, METAL, 0, false, "1.2 0 0.4 14.8 16 8.9,0.6 1.2 8.9 2 16 15.4;1.2 0 0.4 14.8 14.5 8.9,0.6 0 8.9 2 13.8 15.4");
        m("etabli_outils", 2, 2, 1, BOIS, 0, false, "0.4 12 0.6 16 13.7 14.6,1.2 0 1.2 11.4 12 13.8,11.4 2.6 1.8 16 8 13.4,0.8 14 0 16 16 1.2;0 12 0.6 15.6 13.7 14.6,0 2.6 1.8 15.1 8 13.4,5.2 0 1.4 15.1 2.6 13.9,0 14 0 15.2 16 1.2,8.8 13.7 9 13.2 16 15.4;0.8 0 0 16 15 1.2;0 0 0 15.2 15 1.2,8.8 0 9 13.2 1.6 15.4");
        m("chariot_soins_renverse", 1, 1, 2, METAL, 0, false, "2 0 0 12.4 8.2 4.4,6.4 0 6.8 15.2 3.4 14.6;2 0 3.6 12.4 8.2 16");
        m("caisse_scelles_ouverte", 1, 1, 1, CARTON, 0, false, "1 0 1.4 12 7.2 10.6,12.2 0 1 15.6 9 10.8");
        m("ratelier_pompier", 2, 2, 1, METAL, 0, false, "0.3 0 0.4 16 1.6 9.8,0.3 1.6 0.4 16 8.8 8,0.3 8.8 0.4 16 16 3.6;0 0 0.4 15.7 1.6 9.8,0 1.6 0.4 15.7 8.8 8,0 8.8 0.4 15.7 16 3.6;0.3 0 0.4 16 8.6 3.6,0.3 8.6 0.4 16 15.4 8.8;0 0 0.4 15.7 8.6 3.6,0 8.6 0.4 15.7 15.4 8.8");
        m("table_autopsie", 2, 1, 1, METAL, 0, false, "0.8 7.4 1.4 16 13.2 14.8,2.4 0 2.8 7.8 7.4 13.4,7 3 4.2 16 4.4 12;0 7.4 1.4 15.2 13.2 14.8,6.8 0 2.8 12.2 7.4 13.4,0 3 4.2 7.6 4.4 12");
        m("brancard_renverse", 1, 1, 2, METAL, 0, false, "1.6 0 0 13.6 10.4 10,1 0 10.4 8.6 4 15.2;1.6 0 0.8 13.6 10.4 16");
        m("chariot_linge", 1, 1, 1, TISSU, 0, false, "1.4 0 1.8 14.6 13 14.2");
        m("comptoir_pharmacie_saccage", 2, 1, 1, BOIS, 0, false, "0.2 12.4 0.9 16 13.3 12,0.6 0 1.4 16 12.4 11.4;0 12.4 0.9 15.8 13.3 12,0 0 1.4 0.4 12.4 11.4,0.4 0 1.4 15.4 12.4 11.4");
        m("coffre_fort_ouvert", 2, 2, 1, METAL, 0, false, "0.4 0 0.4 16 16 11.6;0.6 1.4 10.2 15.8 16 13.6;0.4 0 0.4 16 14.2 11.6;0.6 0 10.2 15.8 12.8 13.6");
        m("casier_mineur_suspendu", 1, 2, 1, TISSU, 0, true, "2.4 9 2.6 14.4 16 13.6;2.4 0 2.6 14.4 9 13.6");
        m("wagonnet_renverse", 2, 1, 1, METAL, 0, false, "4.4 0 0.6 16 12.6 6,4.6 0 6 16 8 10.6,4.6 0 10.6 16 2.6 15.6;0 0 0.6 12.6 12.6 6,0 0 6 12 8 10.6,0 0 10.6 10.6 2.6 15.6");
        m("etagere_mine", 2, 2, 1, BOIS, 0, false, "0.6 0 0.5 16 16 11.6;0 0 0.5 4 16 11.6,4 0 0.5 15.4 16 3.2;0.6 0 0.5 16 7 11.6,0.6 7 0.5 16 15.4 3.6;0 0 0.5 4 7 11.6,0 7 0.5 15.4 15.4 3.6,4 0 0.5 15.4 7 3.2");
        m("table_navigation", 2, 1, 1, BOIS, 0, false, "0.3 11.4 0.8 16 12.9 14.8,1 0 1.6 16 11.4 13.4;0 11.4 0.8 15.7 12.9 14.8,0 0 1.6 15 11.4 13.4");
        m("poste_timonerie", 2, 1, 1, METAL, 0, false, "0.6 0 0.6 16 10.8 10.6,0.6 10.8 0.6 16 14.8 6,10 1.6 11 16 15 14;0 0 0.6 15.4 10.8 10.6,0 10.8 0.6 15.4 14.8 6,0 1.6 11 6 15 14,9.4 0 11.6 14 16 15");
        m("couchette_marin", 2, 2, 1, BOIS, 0, false, "0.4 0 0.4 16 8.4 14.4,0.4 8.4 0.4 1.6 16 14.6;0 0 0.4 15.6 8.4 14.4,14.4 8.4 0.4 15.6 16 14.6;0.4 1 0.4 16 4.6 14.4,0.4 0 0.4 1.6 14.6 14.6;0 1 0.4 15.6 4.6 14.4,14.4 0 0.4 15.6 14.6 14.6");
        m("treuil_pont", 2, 1, 1, METAL, 0, false, "0.6 0 2 16 1.8 14.4,4.2 1.8 3.4 16 13 13.2,0.8 5.2 5.6 4.2 10.4 10.8;0 0 2 15.4 1.8 14.4,0 1.8 3.4 5.2 13 13.2,5.2 1.8 5 14.8 12.2 11.4");
        // </meubles>
    }
}
