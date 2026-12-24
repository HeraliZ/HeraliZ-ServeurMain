"""Arctique : base militaire sur la plaine de neige de l'île du nord. Le cœur (modules reliés par les passerelles) est à hauteur imposée ; le port est au sud, la parabole sur la colline,
la vieille station ensevelie à l'écart au nord. Pistes de neige tassée depuis les deux portes, jalonnées de fanions."""
import math
import sys
from pathlib import Path

ILE = Path(__file__).resolve().parent.parent
for _p in (str(ILE), str(ILE / "batiments"), str(ILE / "villes")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import numpy as np  # noqa: E402

import blocs as B  # noqa: E402
from _arctique import COEUR, PASSERELLES  # noqa: E402

OX, OZ = COEUR["origine"]
Y = COEUR["y"]
OUEST, NORD = (-494.9, -1428.0), (-202.5, -1685.5)
P1 = [OUEST, (-488, -1404), (-482, -1378), (-471, -1354), (-448, -1343), (-420, -1344), (-394, -1350), (-372, -1345), (-353, -1333), (-339, -1318), (-327, -1303), (-313, -1292), (-298, -1288)]
P2 = [(-372, -1345), (-346, -1341), (-313, -1338), (-281, -1341), (-250, -1344), (-222, -1343), (-204, -1347), (-186, -1350)]
P3 = [NORD, (-212, -1655), (-222, -1625), (-224, -1590), (-215, -1555), (-207, -1515), (-206, -1475), (-209, -1435), (-211, -1400), (-209, -1370), (-204, -1347)]
P4 = [(-488, -1404), (-479, -1440), (-463, -1480), (-447, -1520), (-425, -1552), (-404, -1569)]
VOIES = [{"classe": "neige", "points": p} for p in (P1, P2, P3, P4)] + [
    {"classe": "sentier", "points": p} for p in ([(-471, -1354), (-475, -1334), (-468, -1316), (-455, -1309)], [(-223, -1618), (-236, -1624), (-246, -1628)], [(-488, -1390), (-494, -1370), (-497, -1346)],
                                                 [(-447, -1520), (-436, -1512), (-430, -1500)])]
_O = {"y": Y, "chevauche": 1, "route": 1}
POSES = [[n, 0, OX + a, OZ + b, 0, dict(_O)] for n, (a, b) in COEUR["modules"].items() if n != "arctique_labo_souterrain"]
POSES += [["arctique_passerelles", 0, OX + PASSERELLES[0], OZ + PASSERELLES[1], 0, dict(_O)],
          ["arctique_labo_souterrain", 0, OX + COEUR["modules"]["arctique_labo_souterrain"][0], OZ + COEUR["modules"]["arctique_labo_souterrain"][1], 0, {"y": Y + 1, "chevauche": 1, "route": 1}],
          ["arctique_hangar", 0, -470, -1425, 0, {"y": 66}],
          ["arctique_garage", 0, -408, -1333, 2, {}],
          ["arctique_carburant", 0, -302, -1329, 0, {}],
          ["arctique_port", 0, -330, -1290, 0, {"y": 64, "route": 1}],
          ["arctique_parabole", 0, -410, -1604, 0, {}],
          ["arctique_station_ensevelie", 0, -290, -1650, 0, {}],
          ["arctique_campement", 0, -452, -1323, 0, {}],
          ["arctique_igloo", 0, -506, -1367, 0, {}],
          ["arctique_garde", 0, -509, -1429, 0, {"route": 1}],
          ["arctique_garde", 1, -224, -1528, 0, {"route": 1}],
          ["arctique_conteneurs", 0, -398, -1394, 0, {}],
          ["arctique_conteneurs", 1, -396, -1290, 2, {}],
          ["arctique_mat", 0, -178, -1480, 0, {}],
          ["arctique_pomme", 0, -334, -1484, 0, {}],
          ["arctique_pomme", 1, -208, -1336, 0, {}],
          ["arctique_pomme", 6, -352, -1284, 0, {}],
          ["arctique_pomme", 11, -436, -1512, 0, {}]]

# photos du vrai jeu : nom, x, œil (+ au-dessus du sol, ou y exact), z, lacet, tangage
VUES = [["coeur", -330, "+9", -1332, 205, 4], ["place", -318, "+2", -1400, 215, -4], ["passerelles", -300, "+2", -1412, 300, -6], ["vue_haute", -250, "+22", -1340, 140, 20],
        ["port_brise_glace", -270, 67, -1271, 70, 2], ["parabole", -416, "+12", -1566, 200, -2],
        ["salle_commune", -293.5, 72.62, -1356, 340, 8], ["serre", -337, 72.6, -1366.5, 90, 4], ["dome_radar", -312, 80.6, -1423.5, 150, -8], ["infirmerie", -271.5, 72.6, -1428.5, 200, 10],
        ["commandement", -330.6, 72.6, -1393.4, 120, 14], ["hangar_avion", -436, 68.6, -1368, 180, -4],
        ["labo_de_glace", -221, 50.6, -1375.5, 235, -8], ["salle_rouge", -172.5, 49.6, -1398, 180, 6]]


def _ligne(pts, pas):
    """Points tous les `pas` blocs le long d'une courbe, avec la direction."""
    out, reste = [], pas
    for (xa, za), (xb, zb) in zip(pts, pts[1:]):
        L = math.hypot(xb - xa, zb - za)
        t = reste
        while t < L:
            out.append((xa + (xb - xa) * t / L, za + (zb - za) * t / L, (xb - xa) / L, (zb - za) / L))
            t += pas
        reste = t - L
    return out


class Sol:
    """Pose des objets au sol, sur le terrain fini ; ne touche ni aux bâtiments ni aux pistes."""
    def __init__(s, T):
        from volume import Volume
        s.T, s.V, s.pts, s.loot, s.pris = T, Volume, [], [], set()

    def libre(s, x, z):
        return s.T["occupe"][z + 2048, x + 2048] in (0, 3, 8) and s.T["eau"][z + 2048, x + 2048] < 0 and (x, z) not in s.pris

    def haut(s, x, z):
        return int(s.T["h"][z + 2048, x + 2048]) + 1

    def objet(s, x, z, nom, face="s", dy=0):
        from _arctique import poser
        v = s.V(13, 8, 13)
        poser(v, 6, 1, 6, nom, face)
        c = [(int(a), int(b), int(d)) for b, d, a in np.argwhere(v.a > 0)]
        if not c or not all(s.libre(x + a - 6, z + d - 6) for a, b, d in c):
            return False
        y = s.haut(x, z)
        if any(abs(s.haut(x + a - 6, z + d - 6) - y) > 0 for a, b, d in c):
            return False
        for a, b, d in c:
            s.pts.append((x + a - 6, y + b - 1 + dy, z + d - 6, int(v.a[b, d, a]))); s.pris.add((x + a - 6, z + d - 6))
        s.loot += [(x + a - 6, y + b - 1 + dy, z + d - 6, n) for a, b, d, n in v.loot]
        return True


def amenager(T, poses):
    s = Sol(T)
    # pistes en neige damée : les traces sont creusées d'une fine couche, jamais de gravier brun à nu
    q = {}
    exec((ILE / "routes" / "matieres_routes.py").read_text(), q)
    f = np.s_[-1740 + 2048:-1230 + 2048, -570 + 2048:-120 + 2048]
    m, n = T["mat"][f], T["n"][f]
    o = m == q["NEIGE_ORNIERE"]
    m[o] = q["NEIGE_R"]
    n[o & (n > 0)] -= 1
    for p in (P1, P2, P3, P4):                                           # fanions le long des pistes, un côté puis l'autre
        for k, (x, z, dx, dz) in enumerate(_ligne(p, 13)):
            c = 1 if k % 2 else -1
            for e in (4.6, 5.6, 6.6):
                if s.objet(int(round(x - dz * c * e)), int(round(z + dx * c * e)), "balise_polaire", "nseo"[k % 4]):
                    break
    # dépôts dehors : fûts gelés en lignes, caisses, traîneaux, engins abandonnés
    for x, z, n, f in ((-392, -1361, "d:fut_gele", "s"), (-391, -1361, "d:fut_gele", "s"), (-390, -1361, "d:fut_gele", "e"), (-390, -1360, "d:fut_gele", "s"), (-398, -1366, "d:caisse_materiel_polaire", "e"),
                       (-396, -1356, "chenillette", "o"), (-262, -1348, "chenillette", "s"), (-352, -1346, "d:motoneige", "e"), (-349, -1347, "d:motoneige", "e"), (-296, -1346, "d:traineau", "s"),
                       (-291, -1347, "d:caisse_materiel_polaire", "s"), (-258, -1350, "d:fut_gele", "s"), (-257, -1350, "d:fut_gele", "s"), (-213, -1360, "d:fut_gele", "s"), (-213, -1361, "d:fut_gele", "s"),
                       (-318, -1306, "t4_futs", "s"), (-345, -1312, "t4_jerricans", "s"), (-232, -1405, "touret_cable", "s"), (-229, -1409, "d:caisse_materiel_polaire", "e"), (-330, -1370, "t4_caisse_bois_longue", "s"),
                       (-222, -1470, "d:motoneige", "s"), (-226, -1466, "t4_sac_marin", "s"), (-233, -1612, "d:traineau", "e"), (-470, -1364, "d:fut_gele", "s"), (-471, -1364, "d:fut_gele", "s"),
                       (-404, -1562, "t4_caisse_genie", "s"), (-398, -1564, "touret_cable", "s"), (-338, -1295, "d:traineau", "e"), (-344, -1291, "d:caisse_materiel_polaire", "e"), (-246, -1334, "t4_caisse_radio", "s"),
                       (-317, -1398, "d:fut_gele", "s"), (-316, -1398, "d:fut_gele", "s"), (-316, -1397, "d:fut_gele", "s"), (-300, -1385, "d:skis_croises", "s"), (-268, -1392, "d:traineau", "s")):
        s.objet(x, z, n, f)
    # sous les modules, à l'abri : quelques réserves
    for x, z, n in ((-300, -1366, "t4_caisses_munitions"), (-286, -1370, "d:caisse_materiel_polaire"), (-262, -1408, "t5_palette_largage"), (-266, -1404, "d:fut_gele"), (-331, -1396, "t4_paquetage"), (-272, -1452, "t5_caisse_nrbc"), (-312, -1430, "t4_rations")):
        X, Z = x + 2048, z + 2048
        o = T["occupe"][Z - 3:Z + 4, X - 3:X + 4].copy()
        T["occupe"][Z - 3:Z + 4, X - 3:X + 4] = 0
        s.objet(x, z, n, "s")
        T["occupe"][Z - 3:Z + 4, X - 3:X + 4] = o
    return np.array(s.pts, np.int64).reshape(-1, 4), [list(q) for q in s.loot]
