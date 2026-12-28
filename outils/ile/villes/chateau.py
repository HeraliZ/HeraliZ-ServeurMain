"""Ruines du château (-1130, 1230) : le château face à l'arrivée du chemin C12 (ouest), sur une colline douce (descendu de 28 blocs le 28/12, terrain/buttes.py).
Le passage secret (batiments/chateau_ruines.py, chateau_passage) n'est plus posé : il descendait 40 blocs dans un à-pic qui n'existe plus."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "batiments"))
ID = "chateau"
Y = 102                                                                   # sol de la cour (130 avant le 28/12)
NOM = "Ruines du château"
VOIES = [{"classe": "chemin", "points": [[-1141.3, 1200.1], [-1141.0, 1206.0], [-1137.5, 1212.0], [-1132.0, 1215.2], [-1127.5, 1216.0]]}]
# façade locale au sud -> tournée à l'ouest (1 quart) : x du monde = -1054 - z local, z du monde = 1184 + x local ; lacet du monde = lacet local + 90
POSES = [
    ["chateau_ruines", 0, -1124, 1184, 1, {"y": Y}],
    ["chateau_esplanade", 0, -1142, 1198, 1, {"y": Y}],
]


def _l(x, z):
    """Coordonnées du monde d'un point du plan du château."""
    return round(-1053.0 - z, 1), round(1184.0 + x, 1)


VUES = [
    ["chateau_arrivee", -1140.5, "+1.7", 1215.5, 270, -7],                   # le front d'entrée, depuis l'esplanade
    ["chateau_cour", -1105.0, 104.7, 1216.5, 274, -9],                       # la cour, le chêne et le donjon
    ["chateau_donjon", -1084.5, 104.7, 1227.5, 246, -24],                    # l'angle éventré
    ["chateau_chartrier", -1060.6, 116.7, 1221.4, 140, 8],                     # archives au deuxième étage du donjon
    ["chateau_logis", -1097.6, 104.7, 1237.5, 262, -4],                      # le camp de survivants sous la charpente
    ["chateau_chapelle", -1094.4, 104.7, 1196.5, 270, -6],
    ["chateau_rempart", -1110.6, 111.7, 1201.5, 295, 6],                     # depuis le chemin de ronde sud
    ["chateau_guet", -1106.4, 116.7, 1194.0, 130, 2],
    ["chateau_cachots", -1064.6, 93.7, 1225.2, 315, 2],
]


def amenager(T, poses):
    """Esplanade mise à plat à y 103 (dessus du sol), raccordée en pente douce : voitures, tables et panneau posent vraiment par terre. Le chemin descend avec elle."""
    import numpy as np
    D = 2048
    x0, x1, z0, z1, r = -1143, -1124, 1197, 1231, 9
    a, b, c, e = z0 - r + D, z1 + r + 1 + D, x0 - r + D, x1 + 1 + D
    zz, xx = np.mgrid[a:b, c:e]
    d = np.hypot(np.maximum(0, x0 + D - xx), np.maximum(0, np.maximum(z0 + D - zz, zz - z1 - D)))
    w = np.clip(1 - d / r, 0, 1)
    w = w * w * (3 - 2 * w)
    h, n = T["h"][a:b, c:e].astype(float), T["n"][a:b, c:e].astype(float)
    s = h + 1 + n / 8
    s = s + (Y + 1.0 - s) * w
    q = np.round((s - 1) * 8).astype(int)
    libre = (T["eau"][a:b, c:e] < 0) & (w > 0)
    T["h"][a:b, c:e] = np.where(libre, q // 8, T["h"][a:b, c:e])
    T["n"][a:b, c:e] = np.where(libre, q % 8, T["n"][a:b, c:e])
    # la tour effondrée a coulé hors des murs, dans la pente du sud-est : suite de l'éboulis du bâtiment, posée sur le vrai terrain
    import blocs as B
    from _chateau import coulee
    CB, CM, DB, DM = (B.ID(k) for k in ("cobblestone", "mossy_cobblestone", "cobblestone_slab[type=bottom]", "mossy_cobblestone_slab[type=bottom]"))
    pts = []
    from scipy import ndimage as nd
    zc, xc = np.mgrid[-14:40, 40:90]                                      # l'éboulis s'arrête au bord de l'à-pic : il ne l'habille pas
    sols = T["h"][1184 + xc + D, -1054 - zc + D].astype(int) - Y
    U = np.array([[coulee(x, z) for x in range(40, 90)] for z in range(-14, 40)])
    bord = nd.distance_transform_edt(U - sols < 5.5)
    for x in range(40, 86):
        for z in range(-7, 30):
            if 0 <= x < 66 and 0 <= z < 71:
                continue
            X, Z = -1054 - z, 1184 + x
            sol, d = int(T["h"][Z + D, X + D]) - Y, math.hypot(x - 55, z - 10)
            u = sol + max(0, coulee(x, z) - sol) * max(0.0, min(1.0, (19 - d) / 6, bord[z + 14, x - 40] / 3.0))      # de plus en plus mince vers le bas et vers le vide
            v = int(math.floor(u * 2))
            if v // 2 + .5 * (v % 2) <= sol + .4 or T["eau"][Z + D, X + D] >= 0:
                continue
            m = math.sin(x * .45) + math.cos(z * .5 + x * .2) > .5
            pts += [[X, Y + y, Z, CM if m else CB] for y in range(sol + 1, v // 2 + 1)]
            if v % 2:
                pts.append([X, Y + v // 2 + 1, Z, DM if m else DB])
            T["occupe"][Z + D, X + D] = 7
    return np.array(pts, np.int64).reshape(-1, 4), []
