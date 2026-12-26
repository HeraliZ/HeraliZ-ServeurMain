"""Scènes de bord de route, écrites par planches/scenes/placer_scenes.py : 92 poses de 27 modèles, là où l'on roulait longtemps sans rien trouver (24/12)."""
VOIES = []
POSES = [
    ["bord_cantonnier", 101, -703, -181, 1],  # 1, C2, forêt
    ["bord_motoneiges", 102, 32, -1811, 2, {"climat": "neige"}],  # 2, G1, neige
    ["bord_electriciens", 103, -1072, -378, 0],  # 3, D4, forêt
    ["bord_ambulance", 104, 853, 306, 3, {"climat": "desert"}],  # 4, N5, désert
    ["bord_bivouac", 105, -903, 1044, 3],  # 5, D6, campagne
    ["bord_abreuvoir", 106, -1186, 203, 3],  # 6, N4, forêt
    ["bord_radar", 107, 1296, -660, 1, {"climat": "desert"}],  # 7, D7, désert
    ["bord_roulotte", 108, 176, 939, 2],  # 8, D8, campagne
    ["bord_arret_de_car", 109, -670, -87, 2],  # 9, C2, forêt
    ["bord_abri_neige", 110, -644, -1494, 2, {"climat": "neige"}],  # 10, G2, neige
    ["bord_abri_neige", 111, 760, -1640, 2, {"climat": "neige"}],  # 11, G1, neige
    ["bord_tente_desert", 112, 793, 128, 1, {"climat": "desert"}],  # 12, N5, désert
    ["bord_etal", 113, -1069, 839, 1],  # 13, D6, forêt
    ["bord_charrette", 114, -1149, 396, 1],  # 14, N4, forêt
    ["bord_poste", 115, 1078, -58, 0, {"climat": "desert"}],  # 15, P1, désert
    ["bord_barricade", 116, 588, -770, 0],  # 16, N5, forêt
    ["bord_pique_nique", 117, -1004, -383, 1],  # 17, D4, forêt
    ["bord_bucherons", 118, -758, -26, 1],  # 18, D4, forêt
    ["bord_belvedere", 119, -342, -887, 3],  # 19, N11, bord de mer
    ["bord_convoi_neige", 120, 81, -1881, 0, {"climat": "neige"}],  # 20, G1, neige
    ["bord_demenagement", 121, -138, 763, 3],  # 21, N1, forêt
    ["bord_etal", 122, 1274, -860, 3],  # 22, D7, bord de mer
    ["bord_fourriere", 123, 539, -625, 3],  # 23, C3, campagne
    ["bord_decontamination", 124, 1107, 761, 1],  # 24, D1, zone morte
    ["bord_car_scolaire", 125, -321, 1050, 3],  # 25, N1, forêt
    ["bord_panne_desert", 126, 883, 456, 3, {"climat": "desert"}],  # 26, N7, désert
    ["bord_barricade", 127, 849, 211, 1, {"climat": "desert"}],  # 27, N5, désert
    ["bord_semi_remorque", 128, -917, 941, 0],  # 28, D6, campagne
    ["bord_radar", 129, -38, 1106, 2],  # 29, D8, campagne
    ["bord_poste", 130, -534, -222, 3],  # 30, C2, campagne
    ["bord_sortie_de_route", 131, -1252, 110, 0],  # 31, N4, forêt
    ["bord_ambulance", 132, -1103, -315, 1],  # 32, D4, forêt
    ["bord_belvedere", 133, -870, 41, 1],  # 33, D3, campagne
    ["bord_motoneiges", 134, -759, -1542, 1, {"climat": "neige"}],  # 34, G2, neige
    ["bord_convoi_neige", 135, 664, -1746, 0, {"climat": "neige"}],  # 35, G1, neige
    ["bord_bucherons", 136, -1580, -622, 3],  # 36, D9, forêt
    ["bord_bivouac", 137, 816, -741, 1],  # 37, N10, forêt
    ["bord_semi_remorque", 138, 732, 5, 1, {"climat": "desert"}],  # 38, N5, désert
    ["bord_roulotte", 139, -1128, -135, 1],  # 39, D3, forêt
    ["bord_sortie_de_route", 140, 90, 207, 2],  # 40, D3, campagne
    ["bord_abreuvoir", 141, -297, -435, 3],  # 41, C2, montagne
    ["bord_arret_de_car", 142, -1326, 119, 3],  # 42, N4, forêt
    ["bord_fourriere", 143, -1008, -23, 3],  # 43, D3, forêt
    ["bord_pique_nique", 144, -1009, 1157, 0],  # 44, C12, campagne
    ["bord_panne_desert", 145, 993, -92, 2, {"climat": "desert"}],  # 45, P1, désert
    ["bord_motoneiges", 146, 854, -1578, 1, {"climat": "neige"}],  # 46, G1, neige
    ["bord_electriciens", 147, 179, 198, 2],  # 47, D3, campagne
    ["bord_cantonnier", 148, -903, 1410, 1],  # 48, D6, forêt
    ["bord_barricade", 149, -741, 84, 0],  # 49, D3, campagne
    ["bord_charrette", 150, -426, 404, 2],  # 50, D3, campagne
    ["bord_tente_desert", 151, 1307, -792, 1, {"climat": "desert"}],  # 51, D7, désert
    ["bord_car_scolaire", 152, -568, -904, 1],  # 52, N11, forêt
    ["bord_abreuvoir", 153, 46, 1031, 0],  # 53, D8, campagne
    ["bord_bucherons", 154, -1161, 834, 0],  # 54, D6, forêt
    ["bord_fourriere", 155, 683, 494, 2, {"climat": "desert"}],  # 55, N7, désert
    ["bord_ambulance", 156, -314, 818, 0],  # 56, N1, campagne
    ["bord_radar", 157, -1087, -329, 2],  # 57, D4, forêt
    ["bord_pique_nique", 158, 339, 11, 1],  # 58, D10, campagne
    ["bord_radar", 159, 682, -24, 3, {"climat": "desert"}],  # 59, N5, désert
    ["bord_arret_de_car", 160, 479, -177, 3],  # 60, D10, forêt
    ["bord_convoi_neige", 161, -909, -1367, 2, {"climat": "neige"}],  # 61, G2, neige
    ["bord_tente_desert", 162, 1091, 530, 3, {"climat": "desert"}],  # 62, D1, désert
    ["bord_poste", 163, 926, 1152, 3],  # 63, D1, zone morte
    ["bord_abri_neige", 164, 201, -1841, 1, {"climat": "neige"}],  # 64, G1, neige
    ["bord_barricade", 165, 754, 909, 3],  # 65, D11, zone morte
    ["bord_demenagement", 166, 808, -847, 1],  # 66, C7, campagne
    ["bord_decontamination", 167, 770, 1397, 2],  # 67, N8, zone morte
    ["bord_ambulance", 168, 727, -246, 1, {"climat": "desert"}],  # 68, N5, désert
    ["bord_etal", 169, -455, -248, 2],  # 69, C2, campagne
    ["bord_bucherons", 170, -229, 335, 0],  # 70, D3, forêt
    ["bord_sortie_de_route", 171, 1021, 848, 3],  # 71, D1, zone morte
    ["bord_bivouac", 172, -796, -137, 3],  # 72, D4, forêt
    ["bord_pecheur", 173, -1168, 269, 3],  # 73, N4, bord de mer
    ["bord_pique_nique", 174, -396, -845, 2],  # 74, N11, bord de mer
    ["bord_fourriere", 175, 931, -274, 3, {"climat": "desert"}],  # 75, P1, désert
    ["bord_cantonnier", 177, 135, 949, 3],  # 77, D8, forêt
    ["bord_charrette", 178, -1143, -435, 3],  # 78, D4, forêt
    ["bord_belvedere", 179, -315, -353, 3],  # 79, C2, montagne
    ["bord_electriciens", 182, -1014, 774, 0],  # 82, N3, forêt
    ["bord_demenagement", 183, -1499, -511, 2],  # 83, D9, forêt
    ["bord_roulotte", 184, -980, 1549, 2],  # 84, D5, forêt
    ["bord_arret_de_car", 185, -1021, 912, 2],  # 85, D6, forêt
    ["bord_roulotte", 186, 562, -216, 2],  # 86, D10, campagne
    ["bord_semi_remorque", 191, -381, 456, 0],  # 91, D13, campagne
    ["bord_car_scolaire", 195, -856, 1203, 1],  # 95, D6, campagne
    ["bord_demenagement", 197, -595, -166, 3],  # 97, C2, forêt
    ["bord_bucherons", 199, 484, -816, 0],  # 99, N5, forêt
    ["bord_etal", 201, -1014, -494, 2],  # 101, D4, campagne
    ["bord_belvedere", 205, -876, 1110, 1],  # 105, D6, campagne
    ["bord_abreuvoir", 206, -1403, -519, 2],  # 106, D9, forêt
    ["bord_sortie_de_route", 207, -393, -273, 3],  # 107, C2, montagne
    ["bord_belvedere", 210, 1243, -960, 0],  # 110, D7, bord de mer
]
