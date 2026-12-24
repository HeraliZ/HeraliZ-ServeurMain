"""Gaz, la raffinerie : la route nationale passe au nord et franchit la rivière ; dans l'enceinte, l'unité de distillation et ses ponts de tuyaux, l'appontement sur la baie, les cuves au sud.
  python planches/industrie/_outils/carte2.py sortie.png 540 1310 200 3 gaz      plan d'ensemble"""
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
    ["gaz_rack_descente", 0, 399, 1272, 2, {"y": 68, "chevauche": 1}],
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
VUES = []
