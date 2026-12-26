"""Gaz, la raffinerie : la route nationale passe au nord et franchit la rivière ; dans l'enceinte, l'unité de distillation et ses ponts de tuyaux, l'appontement sur la baie, les cuves au sud.
  python planches/industrie/_outils/carte2.py sortie.png 540 1310 200 3 gaz      plan d'ensemble"""
import sys
from pathlib import Path

ILE = Path(__file__).resolve().parent.parent
for _p in (str(ILE), str(ILE / "batiments"), str(ILE / "routes")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

ROUTE = [[436.3, 1156.3], [452, 1172], [474, 1186], [503, 1194], [535, 1196], [566, 1201], [594, 1214], [614, 1234], [628, 1258], [643, 1283], [664, 1303], [690, 1319], [711, 1339], [723.2, 1363.7]]
IND = {"classe": "rue", "ch": 3.5, "tr": 1.0}
VOIES = [
    {"classe": "avenue", "tr": 1.5, "points": ROUTE},
    dict(IND, points=[[540, 1197], [540, 1214], [539, 1236], [535, 1262], [526, 1288], [512, 1310], [501, 1334], [499, 1360], [507, 1386], [521, 1410]]),
    dict(IND, points=[[526, 1288], [508, 1297], [482, 1301], [452, 1301], [424, 1296], [405, 1288], [391, 1280]]),
    dict(IND, points=[[501, 1334], [530, 1344], [560, 1341], [588, 1324], [608, 1298], [620, 1274], [628, 1258]]),
]
POSES = [
    ["gaz_garde", 0, 533, 1212, 2, {"route": 1}],
    ["gaz_bureaux", 0, 492, 1208, 2, {}],
    ["gaz_vestiaires", 0, 552, 1230, 1, {}],
    ["gaz_controle", 0, 503, 1236, 3, {}],
    ["gaz_atelier", 0, 547, 1284, 1, {}],
    ["gaz_distillation", 0, 430, 1250, 0, {"y": 68}],
    ["gaz_rack_droit", 0, 414, 1274, 0, {"y": 68, "chevauche": 1}],
    ["gaz_rack_descente", 0, 399, 1272, 2, {"y": 68, "chevauche": 1, "route": 1}],
    ["gaz_rack_descente", 1, 486, 1274, 0, {"y": 68, "chevauche": 1}],
    ["gaz_quai", 0, 300, 1263, 3, {"y": 68, "route": 1}],
    ["gaz_pompage", 0, 404, 1304, 2, {}],
    ["gaz_sphere", 0, 440, 1314, 2, {}],
    ["gaz_cuve_moyenne", 0, 520, 1354, 2, {}],
    ["gaz_cuve_moyenne", 1, 552, 1352, 2, {}],
    ["gaz_cuve_eventree", 0, 455, 1352, 3, {}],
    ["gaz_cuve_petite", 0, 586, 1340, 3, {}],
    ["gaz_cuve_petite", 1, 540, 1392, 0, {}],
    ["gaz_torchere", 0, 470, 1410, 3, {}],
    ["poste_electrique", 1, 578, 1240, 1, {}],
]
VUES = [["portail", 540, "+1.7", 1199, 0, -4], ["distillation_sol", 458, "+1.7", 1296, 180, -14], ["distillation_haut", 500, "+34", 1310, 130, 14], ["cuves", 512, "+12", 1338, 40, 10], ["cuve_eventree", 508, "+1.7", 1362, 110, -10],
        ["spheres", 462, "+1.7", 1307, 0, -14], ["appontement", 392, "+1.7", 1286, 84, 0], ["bras_chargement", 330, 72.7, 1276, 100, -4], ["torchere", 500, "+1.7", 1400, 60, -30], ["salle_controle", 534, 75.6, 1262, 100, 8],
        ["atelier", 545, "+1.7", 1303, 270, -6], ["pont_riviere", 640, "+6", 1272, 300, 6], ["vue_mer", 336, "+30", 1330, 220, 14]]


def amenager(T, poses):
    from _industrie import Dehors, GROS_GRIS, GROS_JAUNE
    d = Dehors(T, 7)
    # sols : la terre nue ne reste que par nappes, jamais de terre sous le gravier, une dalle au pied des bâtiments puis l'herbe
    fen = (385, 1185, 660, 1475)
    mat, nap = d.fenetre(*fen), d.nappes(*fen, 9.0)
    mat[(mat == 2) & (nap < .75)] = 0
    mat[mat == 3] = 12
    d.socles(poses, herbe=0, loin=12, sauf=("gaz_quai", "gaz_rack_droit", "gaz_rack_descente", "gaz_rack_angle"))
    # enceinte : du portail aux deux bouts de la côte
    d.cloture([(533, 1207), (486, 1203), (462, 1210), (428, 1218), (412, 1226)], trous=[(446, 1214, 3)])
    d.cloture([(560, 1209), (588, 1222), (606, 1238), (616, 1252)], trous=[])
    d.cloture([(622, 1268), (630, 1290), (626, 1330), (620, 1372), (606, 1410), (570, 1436), (530, 1450), (492, 1452), (462, 1444)], trous=[(620, 1372, 4), (530, 1450, 3)])
    for x, z, f in ((531, 1207, "n"), (562, 1209, "n"), (500, 1202, "n"), (590, 1221, "n"), (628, 1300, "e"), (606, 1412, "e"), (418, 1300, "o"), (506, 1412, "s")):
        d.pres(x, z, "=d:panneau_danger", f)
    # parking des bureaux et de l'équipe
    vo = ("vehicules_voiture_civile_1_verte", "vehicules_voiture_civile_5_bleue", "vehicules_pick_up", "vehicules_voiture_civile_1_jaune", "vehicules_camionnette_jaune", "vehicules_voiture_civile_5_orange")
    park = {(x, z) for x in range(452, 488) for z in range(1212, 1232)}
    d.sol(park, 46)
    for k, x in enumerate(range(456, 486, 6)):
        if k != 2:
            d.pres(x, 1217 if k % 2 else 1218, "l:" + vo[k % 6], "s", 1)
        if k in (1, 3):
            d.pres(x, 1227, "l:" + vo[(k + 2) % 6], "n", 1)
    d.pres(468, 1217, "=u:epave_brulee", "s", 1)
    # conduites au sol : des cuves au pompage, des sphères au pont de tuyaux
    d.conduite([(519, 1351), (516, 1351), (516, 1346), (438, 1346), (438, 1330), (434, 1330)], GROS_GRIS)
    d.conduite([(566, 1350), (566, 1348), (518, 1348)], GROS_JAUNE)
    d.conduite([(461, 1313), (461, 1306)], GROS_JAUNE), d.conduite([(430, 1326), (426, 1326), (426, 1310)], GROS_GRIS)
    d.conduite([(494, 1420), (512, 1420), (512, 1394)], GROS_JAUNE)
    # fûts, tourets, tuyaux de rechange, bennes, bouches d'incendie
    for x, z, t, f in ((448, 1246, "touret_cable", "s"), (450, 1247, "touret_cable", "e"), (424, 1262, "=d:fut_renverse", "s"), (425, 1263, "=d:fut_gele", "s"), (426, 1263, "=d:fut_gele", "s"), (500, 1290, "borne_incendie", "s"),
                       (536, 1300, "borne_incendie", "s"), (548, 1336, "borne_incendie", "n"), (496, 1342, "borne_incendie", "e"), (430, 1304, "borne_incendie", "n"), (582, 1300, "l:t1_benne", "o"), (582, 1306, "l:t1_benne", "o"),
                       (580, 1312, "=d:tas_fer[taille=grand]", "s"), (584, 1290, "l:t2_bac_rangement", "o"), (446, 1306, "l:t3_extincteur_chariot", "n"), (512, 1346, "l:t3_devidoir_lances", "e"), (604, 1372, "l:t4_futs", "s"),
                       (520, 1300, "l:t4_bobine_cable", "s"), (398, 1300, "l:t3_caisse_securite_civile", "s"), (482, 1404, "l:t4_caisse_genie", "s"), (534, 1386, "=u:epave_brulee", "e"), (500, 1396, "l:t3_motopompe", "e"),
                       (590, 1390, "l:t4_sac_a_dos", "s"), (420, 1240, "l:t3_sac_chasse", "s")):
        d.pres(x, z, t, f, 3)
    for x, z in ((612, 1350), (614, 1351), (615, 1349), (548, 1420), (550, 1421), (549, 1423)):
        d.pres(x, z, "=d:fut_radioactif" if False else "=d:fut_gele", "s", 2)
    # tuyaux de rechange empilés près de l'atelier
    for z in range(1262, 1274):
        for a, e in ((0, GROS_GRIS), (2, GROS_JAUNE), (4, GROS_GRIS)):
            if d.libre(584 + a, z):
                d.bloc(584 + a, d.haut(584 + a, z), z, e), d.pris.add((584 + a, z))
    for v in VOIES[1:]:
        d.lampadaires(d.courbe(v["points"]), 34, 5.6, 6, .3)
    d.lampadaires(d.courbe(ROUTE)[8:], 40, 7.4, 6, .3)
    return d.rendre()
