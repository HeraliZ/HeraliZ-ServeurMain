"""Radio, la zone irradiée : centrale nucléaire au nord-est, ville-dortoir au sud-ouest autour de l'avenue, parc d'attractions entre les deux.
  python planches/industrie/_outils/carte2.py sortie.png 1235 1320 310 2 radio      plan d'ensemble"""
import sys
from pathlib import Path

ILE = Path(__file__).resolve().parent.parent
for _p in (str(ILE), str(ILE / "batiments"), str(ILE / "routes")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

AVENUE = [[975.5, 1415], [1000, 1403], [1030, 1396], [1064, 1394], [1100, 1399], [1136, 1404], [1172, 1402], [1204, 1391], [1229, 1370], [1246, 1342], [1258, 1311], [1272, 1283], [1289, 1262], [1312, 1249]]
NORD_OUEST = [[1003.5, 1187.7], [1022, 1205], [1036, 1232], [1043, 1264], [1049, 1296], [1060, 1328], [1076, 1358], [1090, 1382], [1100, 1399]]
EST = [[1491.9, 1276], [1476, 1291], [1467, 1313], [1451, 1331], [1420, 1339], [1388, 1336], [1360, 1324], [1338, 1311], [1312, 1303], [1286, 1299], [1264, 1297]]
BOUCLE_SUD = [[1064, 1394], [1067, 1420], [1067, 1446], [1074, 1470], [1094, 1488], [1126, 1496], [1164, 1496], [1196, 1486], [1214, 1464], [1220, 1436], [1217, 1411], [1204, 1391]]
BOUCLE_NORD = [[1136, 1404], [1140, 1378], [1150, 1352], [1168, 1332], [1194, 1322], [1222, 1322], [1246, 1342]]
PLACE_CENTRALE = [[1286, 1234], [1300, 1231], [1330, 1231], [1362, 1231], [1376, 1235], [1381, 1246], [1373, 1256], [1346, 1259], [1318, 1260], [1296, 1260], [1284, 1252]]
VOIES = [
    {"classe": "avenue", "points": AVENUE},
    {"classe": "place", "mat": "use", "points": PLACE_CENTRALE},
    {"classe": "place", "mat": "pave", "points": [[1108, 1411], [1136, 1413], [1163, 1412], [1165, 1420], [1164, 1428], [1136, 1428], [1107, 1428], [1106, 1420]]},
    {"classe": "rue", "points": NORD_OUEST},
    {"classe": "rue", "points": EST},
    {"classe": "rue", "points": BOUCLE_SUD},
    {"classe": "rue", "points": BOUCLE_NORD},
    # parc d'attractions : parvis, allée centrale vers la grande roue, allées des manèges
    {"classe": "place", "mat": "pave", "points": [[1250, 1346], [1261, 1344], [1262, 1357], [1262, 1371], [1251, 1366], [1247, 1356]]},
    {"classe": "chemin", "points": [[1262, 1357], [1276, 1358], [1291, 1356], [1306, 1357], [1323, 1356]]},
    {"classe": "chemin", "points": [[1298, 1356], [1300, 1350], [1298, 1345]]},
    {"classe": "chemin", "points": [[1291, 1356], [1294, 1364], [1293, 1371]]},
    {"classe": "chemin", "points": [[1306, 1357], [1307, 1370], [1312, 1381], [1322, 1388]]},
]
POSES = [
    # la centrale
    ["radio_centrale", 0, 1290, 1133, 0, {}],
    ["radio_tour", 0, 1394, 1136, 0, {}],
    ["radio_tour_effondree", 0, 1388, 1200, 0, {}],
    ["radio_bassin", 0, 1396, 1272, 0, {}],
    ["poste_electrique", 0, 1240, 1190, 3, {}],
    ["radio_administration", 0, 1294, 1266, 2, {"route": 1}],
    ["radio_labo", 0, 1346, 1265, 2, {}],
    # la ville-dortoir
    ["radio_barre", 0, 1003, 1359, 0, {"degats": 1}],
    ["radio_barre", 1, 998, 1415, 2, {"degats": 2}],
    ["radio_barre", 2, 1104, 1326, 3, {"degats": 0}],
    ["radio_tour_logements", 0, 1182, 1343, 0, {"degats": 2}],
    ["radio_foyer", 0, 1166, 1266, 0, {"degats": 1}],
    ["radio_fetes", 0, 1111, 1432, 2, {"degats": 2}],
    ["radio_hotel", 0, 1077, 1409, 3, {"degats": 1}],
    ["radio_supermarche", 0, 1168, 1410, 1, {"degats": 2, "route": 1}],
    ["radio_maternelle", 0, 1096, 1506, 2, {"degats": 2}],
    ["radio_piscine", 0, 1152, 1506, 2, {"degats": 2}],
    # le parc d'attractions, jamais rouvert
    ["radio_parc_entree", 0, 1263, 1342, 1, {"route": 1}],
    ["radio_grande_roue", 0, 1326, 1337, 1, {"route": 1}],
    ["radio_autos_tamponneuses", 0, 1281, 1318, 0, {"route": 1}],
    ["radio_carrousel", 0, 1282, 1372, 2, {"route": 1}],
    ["radio_montagnes_russes", 0, 1314, 1381, 2, {"route": 1}],
    ["radio_stand", 1, 1280, 1345, 0, {"genre": "confiserie", "route": 1}],
    ["radio_stand", 2, 1306, 1345, 0, {"genre": "tir", "route": 1}],
    ["radio_stand", 3, 1309, 1360, 2, {"genre": "loterie", "route": 1}],
]
# nom, x, hauteur de l'œil, z, lacet, tangage
VUES = [["centrale_place", 1330, "+1.7", 1256, 172, -14], ["centrale_gravats", 1326, "+12", 1082, 350, 6], ["centrale_haut", 1398, "+62", 1112, 48, 27], ["reacteur_hall", 1345.5, 93.6, 1171.5, 96, 4],
        ["couloir_dore", 1310, 88.6, 1185.5, 270, 3], ["salle_commande", 1325.5, 88.6, 1197.5, 264, 12], ["turbines", 1362, 84, 1221, 120, 10], ["tour_pied", 1421, "+1.7", 1196, 180, -28],
        ["tour_effondree", 1452, "+14", 1268, 120, 6], ["avenue_entree", 1012, "+1.7", 1401, 262, -4], ["ville_place", 1136, "+1.7", 1409, 130, -8], ["immeubles_haut", 1230, "+45", 1410, 110, 22],
        ["parc_entree", 1246, "+1.7", 1360, 262, -6], ["grande_roue", 1304, "+1.7", 1359, 272, -20], ["parc_haut", 1262, "+34", 1330, 300, 20], ["montagnes_russes", 1334, "+1.7", 1377, 320, -10], ["autos", 1284.5, 77.7, 1336.5, 235, 6],
        ["piscine_dedans", 1186.5, 80.6, 1515.5, 55, 6], ["fetes_salle", 1135.5, 83.6, 1451.5, 0, 0], ["fetes_foyer", 1153.5, 87.6, 1439.5, 36, 12], ["hotel_hall", 1091.5, 82.6, 1441.5, 198, 12], ["supermarche_dedans", 1182.5, 81.6, 1427.5, 18, 12], ["maternelle_cour", 1119, "+1.7", 1503, 0, 2], ["ville_place_est", 1144, "+1.7", 1427, 100, -6],
        ["labo", 1360, "+1.7", 1259, 330, -5], ["cimetiere_vehicules", 1238, "+6", 1262, 250, 14]]


def amenager(T, poses):
    from _industrie import Dehors
    d = Dehors(T, 41)
    # sols : la terre nue ne reste que par nappes, le gravier n'a plus de terre dessous, une dalle au pied des bâtiments
    fen = (930, 1050, 1530, 1560)
    mat, nap = d.fenetre(*fen), d.nappes(*fen, 11.0)
    mat[(mat == 2) & (nap < .55)] = 11
    mat[mat == 3] = 12
    d.socles(poses, sauf=("radio_centrale", "radio_tour_effondree"))
    d.eboulement(1332, 1138, .12, -1, 46, 66, 4.0, loot=("t6_boite_noire", "t5_caisse_nrbc", "t5_coffre_vehicule"))
    d.eboulement(1418, 1229, .57, .82, 45, 62, 3.0, tas=14, pans=2, debout=0, blocs=12, poutres=0, clair="d:beton_banche")      # morceaux de la tour effondrée, au-delà de son terrain
    av, no, es = d.courbe(AVENUE), d.courbe(NORD_OUEST), d.courbe(EST)
    # enceinte de la centrale : grillage haut, brèches, portails aux deux voies
    enc = [(1268, 1276), (1240, 1262), (1230, 1236), (1229, 1186), (1246, 1150), (1272, 1124), (1300, 1113)], [(1352, 1112), (1396, 1124), (1452, 1128), (1462, 1160), (1463, 1210), (1468, 1262), (1474, 1278)], \
        [(1460, 1300), (1440, 1322), (1400, 1324), (1366, 1312), (1338, 1299), (1306, 1291), (1284, 1286)]
    for l in enc:
        d.cloture(l, trous=[(1229, 1210, 3), (1462, 1180, 3), (1420, 1323, 4), (1272, 1284, 9), (1370, 1313, 2)])
    for x, z, f in ((1262, 1290, "s"), (1284, 1292, "s"), (1229, 1205, "o"), (1300, 1290, "s"), (1400, 1326, "s"), (1465, 1240, "e"), (986, 1424, "o"), (988, 1404, "o"), (1009, 1184, "n"), (994, 1194, "n"), (1484, 1290, "e"), (1330, 1108, "n"),
                    (1252, 1330, "o"), (1210, 1312, "s")):
        d.pres(x, z, "=u:panneau_radiation", f)
    # barrage des secours à l'entrée de la centrale
    for x, z, t, f in ((1262, 1279, "sacs_sable", "s"), (1261, 1279, "sacs_sable", "s"), (1260, 1280, "l:t4_sacs_sable", "s"), (1284, 1290, "=d:barrage_routier", "s"), (1258, 1283, "=u:herisson", "s"), (1282, 1294, "=u:herisson", "s"),
                       (1256, 1287, "l:t5_caisse_munitions_lourdes", "s"), (1254, 1276, "l:t5_kit_decontamination", "e"), (1252, 1280, "l:t4_caisse_radio", "e"), (1286, 1282, "l:t5_mitrailleuse_trepied", "s"), (1250, 1284, "tente_igloo", "e"),
                       (1249, 1289, "l:t4_lit_picot", "e"), (1255, 1292, "l:t5_projecteur_campagne", "s")):
        d.pres(x, z, t, f)
    # cimetière des engins qui ont servi au nettoyage : rangées serrées, dans l'enceinte
    eng = ("vehicules_camion_citerne_vert", "vehicules_camionnette_verte", "vehicules_bus_vert", "vehicules_pick_up", "vehicules_camion_citerne_orange", "vehicules_tracteur_3_vert", "vehicules_camionnette_verte", "vehicules_bus_jaune",
           "vehicules_ambulance", "vehicules_camion_citerne_vert")
    k = 0
    for z in (1238, 1250):
        for x in range(1238, 1272, 6):
            d.pres(x, z, "l:" + eng[k % len(eng)], "s" if k % 3 else "n", 1)
            k += 1
    for x, z, t in ((1237, 1244, "=u:epave_brulee"), (1268, 1257, "=u:epave_retournee"), (1246, 1258, "=d:fut_radioactif"), (1247, 1258, "=d:fut_radioactif"), (1248, 1259, "=d:fut_renverse"), (1262, 1258, "l:t5_caisse_nrbc"),
                    (1240, 1257, "l:t4_futs"), (1256, 1244, "l:t5_caisse_pieces_blinde")):
        d.pres(x, z, t, "s", 2)
    # voitures laissées pendant l'évacuation, le long des voies
    vo = ("vehicules_voiture_civile_1_verte", "vehicules_voiture_civile_1_jaune", "vehicules_voiture_civile_5_bleue", "vehicules_voiture_civile_1_rouge", "vehicules_camionnette_verte", "vehicules_voiture_civile_5_jaune")
    for i, l in enumerate((av[4:], no[6:], d.courbe(BOUCLE_SUD), d.courbe(BOUCLE_NORD))):
        for k, (x, z, dx, dz) in enumerate(d.ligne(l, 47, 20)):
            c = 1 if (k + i) % 2 else -1
            f = ("e" if dx > 0 else "o") if abs(dx) > abs(dz) else ("s" if dz > 0 else "n")
            for e in (9.5, 11, 12.5, 14):
                if d.objet(int(round(x - dz * c * e)), int(round(z + dx * c * e)), ("l:" + vo[(k + 2 * i) % 6]) if (k + i) % 4 else "=u:epave_brulee", f):
                    break
    # cars de l'évacuation alignés sur la place
    for x, c in ((1113, "bleu"), (1121, "jaune"), (1129, "bleu"), (1150, "vert")):
        d.pres(x, 1420, "l:vehicules_bus_" + c, "s", 2, sur=(0, 1, 2, 3, 7, 8))
    # bagages et papiers abandonnés autour des cars
    for x, z, t in ((1117, 1417, "l:t2_valises_anciennes"), (1125, 1423, "l:t1_valise_ouverte"), (1134, 1419, "=d:jonchee[taille=grand]"), (1138, 1424, "l:t2_sac_sport"), (1146, 1417, "l:t5_cantine_onu"), (1155, 1423, "l:t5_aide_humanitaire"),
                    (1142, 1421, "=d:masque_gaz_au_sol"), (1110, 1425, "l:t5_bidons_eau_onu"), (1160, 1417, "=d:jonchee[taille=moyen]")):
        d.pres(x, z, t, "s", 2, sur=(0, 1, 2, 3, 7, 8))
    d.lampadaires(av[2:], 27, 9.2, 6, .4)
    d.lampadaires(no[2:], 34, 7.0, 5, .4), d.lampadaires(d.courbe(BOUCLE_SUD), 32, 7.0, 5, .45), d.lampadaires(d.courbe(BOUCLE_NORD), 32, 7.0, 5, .45), d.lampadaires(es[4:], 42, 7.0, 5, .5)
    # parc : clôture basse percée, lampadaires, bancs, jouets et poussettes laissés sur place
    d.cloture([(1262, 1340), (1268, 1318), (1286, 1313), (1318, 1316), (1348, 1328), (1368, 1346), (1374, 1380), (1368, 1420), (1322, 1424), (1292, 1404), (1274, 1392), (1263, 1375)], bas="spruce_fence", haut=None, trous=[(1318, 1316, 3), (1374, 1380, 4), (1292, 1404, 3)], casse=.06)
    d.lampadaires([(1262, 1357), (1276, 1358), (1291, 1356), (1306, 1357), (1323, 1356)], 16, 4.6, 5, .3, deux=True), d.lampadaires([(1307, 1364), (1312, 1381), (1322, 1388)], 15, 4.6, 5, .5)
    for x, z, t, f in ((1277, 1354, "=d:banc_parc", "s"), (1296, 1362, "=d:banc_parc", "n"), (1318, 1352, "=d:banc_parc_casse", "s"), (1301, 1365, "=d:banc_parc", "o"), (1321, 1361, "l:t1_poussette", "s"), (1288, 1362, "l:t1_poubelle_parc", "n"), (1300, 1348, "=d:jonchee[taille=grand]", "s"),
                       (1310, 1376, "l:t4_sac_a_dos", "s"), (1322, 1347, "l:t5_kit_decontamination", "s"), (1276, 1366, "l:t1_poussette", "e"), (1306, 1396, "=u:panneau_radiation", "s"), (1319, 1330, "l:t5_aide_humanitaire", "s"), (1278, 1400, "tourniquet", "s"),
                       (1274, 1384, "balancoire", "e"), (1290, 1398, "toboggan", "n"), (1254, 1349, "=u:panneau_radiation", "o"), (1256, 1366, "=d:barrage_routier", "o"), (1254, 1362, "=u:epave_brulee", "s")):
        try:
            d.pres(x, z, t, f, 4, sur=(0, 1, 2, 3, 7, 8), pente=1)
        except Exception:                                             # nom absent du catalogue : on s'en passe
            pass
    # places : lampadaires, bancs, fûts, caisses de la centrale
    for x, z, t, f in ((1296, 1229, "=d:banc_parc", "s"), (1318, 1229, "=d:banc_parc_casse", "s"), (1364, 1229, "=d:banc_parc", "s"), (1372, 1258, "l:t4_caisse_genie", "n"), (1378, 1250, "l:t5_groupe_electrogene", "o"),
                       (1384, 1242, "=d:fut_radioactif", "s"), (1385, 1242, "=d:fut_radioactif", "s"), (1384, 1243, "=d:fut_renverse", "e"), (1288, 1229, "l:t5_palette_largage", "s")):
        d.pres(x, z, t, f, 3, sur=(0, 1, 2, 3, 7, 8))
    # conduites de refroidissement : du bassin à la centrale, et entre les tours
    from _industrie import GROS_GRIS
    d.conduite([(1440, 1270), (1440, 1264), (1452, 1264), (1452, 1196), (1384, 1196), (1384, 1190), (1374, 1190)], GROS_GRIS)
    d.conduite([(1386, 1230), (1380, 1230), (1380, 1212), (1374, 1212)], GROS_GRIS)
    return d.rendre()
