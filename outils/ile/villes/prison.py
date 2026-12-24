"""Prison de l'île rocheuse : double enceinte à chemin de ronde, quatre miradors, rotonde et ses deux ailes, réfectoire, administration, infirmerie, chapelle, ateliers, blanchisserie, cour ;
la route arrive du pont par le sud-ouest, une piste descend au quai du sud-est, un tunnel d'évasion sort dans la falaise de l'ouest."""
import math
import sys
from pathlib import Path

ILE = Path(__file__).resolve().parent.parent
for _p in (str(ILE), str(ILE / "batiments"), str(ILE / "villes")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import numpy as np  # noqa: E402

import blocs as B  # noqa: E402

Y = 76
O, E, N, S = 1494, 1688, -1195, -1015                                    # parapets de l'enceinte
RX, RZ = 1576, -1126                                                     # coin de la rotonde
PORTE_D7 = (1487.3, -964.2)
R1 = [PORTE_D7, (1495, -973), (1509, -981), (1527, -984), (1545, -986), (1559, -991), (1568, -999), (1570, -1008)]
R2 = [(1545, -986), (1572, -983), (1600, -980), (1628, -974), (1652, -964), (1673, -950), (1689, -935), (1694, -922), (1688, -914), (1677, -911)]
R3 = [(1509, -981), (1492, -993), (1479, -1016), (1474, -1045), (1468, -1075), (1458, -1098), (1451, -1113)]
C1 = [(1570, -1026), (1570, -1038), (1574, -1052), (1583, -1066), (1589, -1078), (1590, -1088)]
C2 = [(1573, -1050), (1563, -1057), (1554, -1063), (1545, -1066)]
C3 = [(1588, -1084), (1574, -1091), (1555, -1093), (1534, -1092), (1518, -1095), (1512, -1106), (1512, -1118), (1518, -1126), (1532, -1126), (1547, -1128), (1549, -1138), (1547, -1149)]
C4 = [(1547, -1149), (1531, -1150), (1514, -1151)]
C5 = [(1547, -1149), (1553, -1149), (1560, -1149)]
C6 = [(1583, -1066), (1596, -1071), (1603, -1084), (1612, -1096), (1630, -1097), (1645, -1096), (1654, -1103), (1657, -1118), (1656, -1134), (1655, -1147)]
VOIES = [{"classe": "rue", "points": R1}, {"classe": "chemin", "points": R2}, {"classe": "sentier", "points": R3}, {"classe": "ruelle", "points": C1}, {"classe": "ruelle", "points": C2}, {"classe": "ruelle", "points": C6}] + \
        [{"classe": "sentier", "points": p} for p in (C3, C4, C5)]
_M = {"y": Y, "chevauche": 1, "route": 1}
_I = {"y": Y}


def _murs():
    """Les quatre côtés de l'enceinte, modules bout à bout, d'ouest en est ou du nord au sud."""
    larg = {"droit": 28, "court": 14, "escalier": 14, "breche": 28}
    out, g = [], 0
    for q, ligne, depart in ((0, ["escalier", "droit", "PORTE", "droit", "court", "droit", "escalier"], O + 14), (2, ["droit", "court", "droit", "escalier", "droit", "droit", "droit"], O + 13),
                             (1, ["droit", "droit", "escalier", "droit", "droit", "droit"], N + 14), (3, ["droit", "breche", "droit", "escalier", "droit", "droit"], N + 13)):
        p = depart
        for m in ligne:
            if m == "PORTE":
                out.append(["prison_porte", 0, p, S - 12, 0, dict(_M)]); p += 42
                continue
            pf = 22 if m == "breche" else 14
            x, z = {0: (p, S - 12), 2: (p, N + 12 - (pf - 1)), 1: (O + 12 - (pf - 1), p), 3: (E - 12, p)}[q]
            out.append(["prison_mur_" + m, g, x, z, q, dict(_M)]); p += larg[m]; g += 1
    for q, x, z in ((0, O - 5, S - 12), (1, O - 6, N - 5), (2, E - 13, N - 6), (3, E - 12, S - 13)):
        out.append(["prison_mirador", q, x, z, q, dict(_M)])
    return out


POSES = _murs() + [
    ["prison_rotonde", 0, RX, RZ, 0, dict(_M)],
    ["prison_aile_a", 0, RX - 56, RZ + 3, 0, dict(_M)],
    ["prison_aile_b", 0, RX + 1, RZ - 52, 1, dict(_M)],
    ["prison_refectoire", 0, RX + 27, RZ, 0, dict(_M)],
    ["prison_tunnel", 0, RX - 144, RZ - 2, 0, dict(_M)],
    ["prison_administration", 0, 1514, -1088, 3, dict(_I)],
    ["prison_infirmerie", 0, 1508, -1181, 0, dict(_I)],
    ["prison_chapelle", 0, 1552, -1182, 0, dict(_I)],
    ["prison_cimetiere", 0, 1553, -1145, 2, dict(_I)],
    ["prison_blanchisserie", 0, 1605, -1151, 0, dict(_I)],
    ["prison_ateliers", 0, 1628, -1181, 0, dict(_I)],
    ["prison_cour", 0, 1612, -1092, 0, dict(_I)],
    ["prison_quai", 0, 1664, -909, 0, {"y": 64, "route": 1}]]


def amenager(T, poses):
    from arctique import Sol
    s = Sol(T)
    # rien ne pousse tout seul dans l'enceinte
    r = T["occupe"][N + 2048 + 12:S + 2048 - 11, O + 2048 + 12:E + 2048 - 11]
    r[(r == 0) | (r == 8)] = 3
    return np.array(s.pts, np.int64).reshape(-1, 4), [list(q) for q in s.loot]
