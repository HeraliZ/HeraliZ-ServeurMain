"""Ruines du château (-1130, 1230) : le château face à l'arrivée du chemin C12 (ouest), le passage secret qui ressort au pied de l'à-pic (est)."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "batiments"))
ID = "chateau"
NOM = "Ruines du château"
VOIES = [{"classe": "chemin", "points": [[-1141.3, 1200.1], [-1141.0, 1206.0], [-1137.5, 1212.0], [-1132.0, 1215.2], [-1127.5, 1216.0]]}]
# façade locale au sud -> tournée à l'ouest (1 quart) : x du monde = -1054 - z local, z du monde = 1184 + x local ; lacet du monde = lacet local + 90
POSES = [
    ["chateau_ruines", 0, -1124, 1184, 1, {"y": 130}],
    ["chateau_passage", 0, -1053, 1210, 3, {"y": 90}],
    ["chateau_esplanade", 0, -1142, 1198, 1, {"y": 130}],
]


def _l(x, z):
    """Coordonnées du monde d'un point du plan du château."""
    return round(-1053.0 - z, 1), round(1184.0 + x, 1)


def _v(nom, x, y, z, lacet, tangage):
    a, c = _l(x, z)
    return [nom, a, y, c, (lacet + 90) % 360, tangage]


VUES = [
    _v("chateau_arrivee", 31.5, "+1.7", 87.5, 180, -7),                   # le front d'entrée, depuis l'esplanade
    _v("chateau_cour", 32.5, 132.7, 52.0, 184, -9),                       # la cour, le chêne et le donjon
    _v("chateau_donjon", 43.5, 132.7, 31.5, 156, -24),                    # l'angle éventré
    _v("chateau_chartrier", 37.4, 144.7, 7.6, 50, 8),                     # archives au deuxième étage du donjon
    _v("chateau_logis", 53.5, 132.7, 44.6, 172, -4),                      # le camp de survivants sous la charpente
    _v("chateau_chapelle", 12.5, 132.7, 41.4, 180, -6),
    _v("chateau_rempart", 17.5, 139.7, 57.6, 205, 6),                     # depuis le chemin de ronde sud
    _v("chateau_guet", 10.0, 144.7, 53.4, 40, 2),
    _v("chateau_cachots", 41.2, 121.7, 11.6, 225, 2),
    ["chateau_passage", -1011.0, "+1.7", 1218.0, 92, 4],                  # la bouche du passage secret, au pied de la falaise
]


def amenager(T, poses):
    """Esplanade mise à plat à y 131 (dessus du sol), raccordée en pente douce : voitures, tables et panneau posent vraiment par terre. Le chemin descend avec elle."""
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
    s = s + (131.0 - s) * w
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
    sols = T["h"][1184 + xc + D, -1054 - zc + D].astype(int) - 130
    U = np.array([[coulee(x, z) for x in range(40, 90)] for z in range(-14, 40)])
    bord = nd.distance_transform_edt(U - sols < 5.5)
    for x in range(40, 86):
        for z in range(-7, 30):
            if 0 <= x < 66 and 0 <= z < 71:
                continue
            X, Z = -1054 - z, 1184 + x
            sol, d = int(T["h"][Z + D, X + D]) - 130, math.hypot(x - 55, z - 10)
            u = sol + max(0, coulee(x, z) - sol) * max(0.0, min(1.0, (19 - d) / 6, bord[z + 14, x - 40] / 3.0))      # de plus en plus mince vers le bas et vers le vide
            v = int(math.floor(u * 2))
            if v // 2 + .5 * (v % 2) <= sol + .4 or T["eau"][Z + D, X + D] >= 0:
                continue
            m = math.sin(x * .45) + math.cos(z * .5 + x * .2) > .5
            pts += [[X, 130 + y, Z, CM if m else CB] for y in range(sol + 1, v // 2 + 1)]
            if v % 2:
                pts.append([X, 130 + v // 2 + 1, Z, DM if m else DB])
            T["occupe"][Z + D, X + D] = 7
    return np.array(pts, np.int64).reshape(-1, 4), []
