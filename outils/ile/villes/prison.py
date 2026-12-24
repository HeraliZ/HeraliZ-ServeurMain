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
R2 = [(1567, -988), (1581, -985), (1602, -980), (1628, -973), (1652, -963), (1673, -950), (1689, -935), (1694, -922), (1688, -914), (1677, -911)]
R3 = [(1509, -981), (1492, -993), (1479, -1016), (1474, -1045), (1468, -1075), (1458, -1098), (1451, -1113)]
C1 = [(1570, -1026), (1570, -1038), (1574, -1052), (1583, -1066), (1589, -1078), (1590, -1088)]
C2 = [(1573, -1050), (1563, -1057), (1554, -1063), (1545, -1066)]
C3 = [(1588, -1084), (1574, -1091), (1555, -1093), (1534, -1092), (1518, -1095), (1512, -1106), (1512, -1118), (1518, -1126), (1532, -1126), (1547, -1128), (1549, -1138), (1547, -1149)]
C4 = [(1547, -1149), (1531, -1150), (1514, -1151)]
C5 = [(1547, -1149), (1553, -1149), (1560, -1149)]
C6 = [(1583, -1066), (1596, -1071), (1603, -1084), (1612, -1096), (1630, -1097), (1645, -1096), (1654, -1103), (1657, -1118), (1656, -1134), (1655, -1147)]
C7 = [(1570, -1032), (1561, -1033), (1553, -1035), (1545, -1036)]
R4 = [(1699, -1140), (1708, -1118), (1712, -1085), (1709, -1045), (1702, -1005), (1695, -972), (1689, -935)]
VOIES = [{"classe": "rue", "points": R1}, {"classe": "chemin", "points": R2}, {"classe": "sentier", "points": R3}, {"classe": "sentier", "points": R4}, {"classe": "ruelle", "points": C1}, {"classe": "ruelle", "points": C2}, {"classe": "ruelle", "points": C6}, {"classe": "ruelle", "points": C7}] + \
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

# photos du vrai jeu : nom, x, œil (+ au-dessus du sol, ou y exact), z, lacet, tangage
VUES = [["porte", 1553, "+2", -984, 214, -4], ["avant_cour", 1573, "+1.8", -1032, 190, -4], ["pied_de_l_aile", 1514, "+1.8", -1094, 265, -4], ["chemin_de_ronde", 1640, 84.6, -1017, 110, 8],
        ["cour_helicoptere", 1636, 78.6, -1056, 205, 0], ["rotonde", 1577.5, 82.6, -1111.5, 270, 8], ["aile_a", 1569.5, 82.6, -1111.5, 90, 8], ["cellule_du_tunnel", 1531.3, 78.6, -1116.4, 152, 30],
        ["aile_b_effondree", 1587.5, 86.6, -1159.5, 210, 8], ["refectoire", 1607.5, 83.6, -1121.5, 330, 14], ["archives", 1524.4, 78.6, -1057, 30, 14], ["reserve_des_scelles", 1524, 83.6, -1063, 20, 10],
        ["chapelle", 1560.5, 78.6, -1160, 180, -2], ["quai", 1681, 66.6, -885, 0, 6]]


def amenager(T, poses):
    from arctique import Sol, _ligne
    import _arbres3d as A3
    q = {}
    exec((ILE / "routes" / "matieres_routes.py").read_text(), q)
    s = Sol(T)
    refus = []
    occ = T["occupe"]
    # rien ne pousse tout seul dans l'enceinte
    r = occ[N + 2048 + 12:S + 2048 - 11, O + 2048 + 12:E + 2048 - 11]
    r[(r == 0) | (r == 8)] = 3

    def objet(x, z, nom, face="s", route=False, dy=0):
        """Pose un objet ; route : permis sur la chaussée (1), et contre un bâtiment (2) ; dy : hauteur au-dessus du sol."""
        X, Z = x + 2048, z + 2048
        if nom.startswith("u:"):                                         # grands modèles d'un seul bloc
            if s.libre(x, z) or route:
                bloc(x, s.haut(x, z), z, "%s[facing=%s]" % (nom, dict(n="north", s="south", e="east", o="west")[face])); s.pris.add((x, z))
            return True
        w = occ[Z - 6:Z + 7, X - 6:X + 7]
        g = w.copy()
        if route:
            w[(w == 1) | (w == 2) | ((w == 9) & (route == 2))] = 0
        ok = s.objet(x, z, nom, face, dy)
        if not ok:                                                       # sol inégal d'un bloc : on aplanit sous l'objet
            k = 4 if "vehicules" in nom else 1
            f = np.s_[Z - k:Z + k + 1, X - k:X + k + 1]
            hh = T["h"][f]
            if hh.max() - hh.min() <= 1 and np.isin(occ[f], (0, 3, 8)).all():
                T["n"][f] = np.where(hh < hh.max(), 0, T["n"][f]) * 0
                hh[...] = np.median(hh)
                ok = s.objet(x, z, nom, face, dy)
        w[...] = g
        if not ok:
            refus.append((nom, x, z))
        return ok

    def bloc(x, y, z, e):
        s.pts.append((x, y, z, B.ID(e)))

    def dalle(cases, mat):
        """Change la matière du sol (parking, planche de potager)."""
        for x, z in cases:
            if occ[z + 2048, x + 2048] in (0, 3, 8):
                T["mat"][z + 2048, x + 2048] = q[mat]; T["n"][z + 2048, x + 2048] = 0

    def lampadaire(x, z, f, h=4, allume=False):
        if not all(s.libre(x + a, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1)):
            return
        y = s.haut(x, z)
        bloc(x, y, z, "u:lampadaire_pied")
        for k in range(1, h):
            bloc(x, y + k, z, "u:lampadaire_mat")
        bloc(x, y + h, z, "u:lampadaire_tete%s[facing=%s]" % ("_allumee" if allume else "", f)); s.pris.add((x, z))

    def arbre(x, z, espece, forme, quarts):
        if espece not in A3.FICHES or occ[z + 2048, x + 2048] not in (0, 3, 8):
            return
        y = s.haut(x, z)
        for a, b, c, e in A3.blocs(espece, forme % len(A3.FICHES[espece]), quarts):
            bloc(x + a, y + b, z + c, e)
        s.pris |= {(x + a, z + b) for a in (-1, 0, 1) for b in (-1, 0, 1)}
    # ------------------------------------------------------------------ dehors : barrage de police devant la porte, parking des visiteurs
    for x, z, n, f, rt in ((1560, -994, "vehicules_voiture_de_police", "e", 1), (1578, -995, "vehicules_voiture_de_police", "s", 1), (1568, -991, "t3_herse_cloutee", "s", 1), (1566, -991, "d:barricade", "s", 1),
                           (1567, -1003, "t3_caisse_police", "s", 1), (1573, -1000, "t3_loot_police_3", "e", 1), (1572, -990, "d:barricade", "s", 1), (1573, -990, "d:barricade", "s", 1), (1583, -994, "sacs_sable", "s", 1),
                           (1584, -994, "sacs_sable", "s", 1), (1585, -994, "sacs_sable", "s", 1), (1584, -997, "t4_caisse_radio", "s", 1), (1555, -997, "t3_malle_balisage", "s", 1)):
        objet(x, z, n, f, rt)
    s.grand(1546, -997, "autocar_accidente", "east") if hasattr(s, "grand") else None                      # le car de transfert, en travers du bas-côté
    P = {(x, z) for x in range(1512, 1541) for z in range(-1003, -991) if ((x - 1526) / 14.5) ** 4 + ((z + 997) / 6.0) ** 4 < 1} | {(x, z) for x in range(1521, 1531) for z in range(-993, -985)}
    dalle(P, "ASPHALTE_USE")
    for x in range(1514, 1540, 4):
        for z in range(-1002, -997):
            if (x, z) in P and s.libre(x, z):
                bloc(x, s.haut(x, z) - 1, z, "d:marquage_blanc")
    objet(1520, -998, "vehicules_voiture_civile_5_bleue", "s"); objet(1532, -999, "vehicules_voiture_civile_1_verte", "n"); objet(1524, -995, "t1_valise_ouverte", "s")
    # ------------------------------------------------------------------ parking du personnel, derrière la porte à l'ouest
    P = {(x, z) for x in range(1511, 1549) for z in range(-1044, -1029) if ((x - 1529.5) / 19.0) ** 4 + ((z + 1036.5) / 7.6) ** 4 < 1}
    dalle(P, "ASPHALTE_USE")
    for x in range(1515, 1546, 5):
        for z in range(-1043, -1037):
            if (x, z) in P and s.libre(x, z):
                bloc(x, s.haut(x, z) - 1, z, "d:marquage_blanc")
    objet(1522, -1040, "vehicules_bus_bleu", "s"); objet(1532, -1040, "vehicules_voiture_de_police", "n"); objet(1527, -1040, "vehicules_voiture_civile_1_rouge", "s"); objet(1527, -1032, "t3_jerricans_essence", "s")
    # ------------------------------------------------------------------ avant-cour : barricade des mutins en travers de l'allée, un passage à droite ; le fourgon qu'ils ont renversé contre
    for x, z, n, f in ((1562, -1041, "casier_militaire_tombe", "s"), (1564, -1040, "table_renversee", "s"), (1566, -1040, "d:barricade", "s"), (1567, -1040, "d:barricade", "s"), (1568, -1041, "matelas_brule", "s"),
                       (1569, -1040, "t1_fut_brule", "s"), (1570, -1041, "table_renversee", "s"), (1572, -1041, "bureau_renverse", "s"), (1566, -1044, "t3_loot_prison_1", "e"), (1578, -1040, "t3_boucliers", "s"),
                       (1580, -1039, "t3_loot_police_1", "s"), (1577, -1036, "t3_sac_tactique", "s"), (1559, -1046, "vehicules_camionnette_verte", "e"), (1563, -1049, "t3_caisse_douane", "s"), (1555, -1050, "t3_loot_prison_4", "s")):
        objet(x, z, n, f, True)
    for x, z, n, f in ((1553, -1070, "d:banc_parc", "e"), (1553, -1058, "d:banc_parc_casse", "e"), (1579, -1082, "d:banc_parc", "s"), (1604, -1062, "d:banc_parc", "o"), (1562, -1088, "d:banc_parc_casse", "s"),
                       (1546, -1072, "t1_poubelle_metal", "s"), (1607, -1073, "t1_bac_roulant", "s"), (1608, -1077, "chaise_bois_renversee", "s"), (1577, -1072, "cartons_eventres", "s"), (1569, -1066, "papiers_au_sol", "s"),
                       (1594, -1054, "t1_fut_brule", "s"), (1597, -1056, "table_renversee", "s"), (1592, -1057, "d:barricade", "e"), (1582, -1058, "papiers_au_sol", "s"), (1605, -1046, "t2_sac_sport", "s"),
                       (1550, -1074, "t3_sac_police", "s"), (1566, -1078, "papiers_au_sol", "s"), (1590, -1064, "d:pneu", "s"), (1591, -1064, "d:pneu", "s")):
        objet(x, z, n, f)
    # au pied de l'aile A : matelas jetés des fenêtres, literie brûlée, pierres tombées de la corniche ; des draps noués pendent d'une fenêtre à l'autre
    for x, z, n, f in ((1526, -1099, "matelas_brule", "s"), (1533, -1098, "d:chariot_linge", "s"), (1541, -1099, "matelas_brule", "e"), (1552, -1098, "chaise_bois_renversee", "s"), (1560, -1099, "matelas_brule", "s"), (1566, -1098, "t1_tas_vetements", "s"),
                       (1530, -1098, "t1_matelas", "s"), (1547, -1098, "t1_sacs_poubelle", "s"), (1571, -1097, "t3_loot_prison_2", "e")):
        objet(x, z, n, f, 2)
    for x, z, t in ((1528, -1100, "grand"), (1537, -1099, "moyen"), (1544, -1100, "grand"), (1545, -1099, "petit"), (1555, -1100, "moyen"), (1563, -1100, "grand"), (1569, -1099, "petit"), (1574, -1090, "moyen"), (1584, -1086, "petit")):
        if (x, z) not in s.pris:
            bloc(x, s.haut(x, z), z, "d:gravats[taille=%s]" % t); s.pris.add((x, z))
    for x in (1530, 1546, 1562):
        objet(x, -1102, "d:corde_linge", "s", 2, 5)
    # massifs : buissons taillés en rond devant l'administration et de part et d'autre de l'allée, haies basses crevées par endroits
    for cx, cz, r in ((1551, -1053, 2), (1577, -1045, 2), (1599, -1070, 3), (1556, -1072, 2), (1586, -1036, 2), (1560, -1080, 2)):
        for x in range(cx - r, cx + r + 1):
            for z in range(cz - r, cz + r + 1):
                d = math.hypot(x - cx, z - cz)
                if d <= r + 0.3 and s.libre(x, z):
                    y = s.haut(x, z)
                    if d > r - 0.7:
                        bloc(x, y, z, "stone_brick_slab[type=bottom]"); s.pris.add((x, z))
                    else:
                        bloc(x, y - 1, z, "podzol")
                        if d > 0.5:
                            bloc(x, y, z, ("fern", "grass", "fern")[(x + z) % 3])
        arbre(cx, cz, "buisson", cx % 5, cz % 4)
    # ------------------------------------------------------------------ cour de service : camionnette de livraison, château d'eau, palettes, charbon de la chaufferie
    objet(1653, -1109, "vehicules_camionnette_jaune", "s", True); objet(1649, -1121, "t1_palette_cartons", "s"); objet(1650, -1124, "t2_caisses_pommes", "s"); objet(1613, -1168, "u:chateau_eau", "s")
    for x, z, n in ((1647, -1140, "d:tas_charbon[taille=grand]"), (1648, -1139, "d:tas_charbon[taille=moyen]"), (1647, -1138, "d:tas_charbon[taille=grand]"), (1648, -1141, "d:tas_charbon[taille=petit]")):
        if s.libre(x, z):
            bloc(x, s.haut(x, z), z, n)
    for x, z, n, f in ((1624, -1160, "touret_cable", "s"), (1622, -1156, "t2_tonneau", "s"), (1621, -1172, "t4_futs", "s"), (1670, -1146, "t3_caisse_pieges", "o"), (1660, -1150, "t1_pneus", "s"), (1606, -1174, "t1_benne", "e")):
        objet(x, z, n, f)
    # ------------------------------------------------------------------ potager entre l'infirmerie et l'aile A : planches de terre bordées, allées de gravier, cabane à outils
    J = [(x, z) for x in range(1512, 1545) for z in range(-1147, -1130)]
    if all(occ[z + 2048, x + 2048] in (0, 3, 8) for x, z in J[::7]):
        for bx in range(1514, 1540, 5):
            for bz in (-1145, -1137):
                l = [(x, z) for x in range(bx, bx + 3) for z in range(bz, bz + 6)]
                for x, z in l:
                    if s.libre(x, z):
                        y = s.haut(x, z)
                        bord = x in (bx, bx + 2) or z in (bz, bz + 5)
                        bloc(x, y - 1, z, "podzol" if not bord else "coarse_dirt")
                        k = (x * 7 + z * 3 + bx) % 5
                        if not bord or k == 0:
                            bloc(x, y, z, ("fern", "grass", "large_fern[half=lower]", "sweet_berry_bush[age=1]", "fern")[(bx // 5 + bz) % 5] if (bx // 5 + bz) % 5 != 2 else "fern")
                        s.pris.add((x, z))
        for x, z, n, f in ((1543, -1144, "t2_outils_jardin", "o"), (1543, -1141, "t2_brouette", "o"), (1543, -1135, "t2_caisses_pommes", "o"), (1512, -1139, "t2_seau", "e"), (1543, -1132, "t2_tonneau", "o")):
            objet(x, z, n, f)
    # ------------------------------------------------------------------ éclairage et arbres
    for pts, d in ((C1, 3.8), (C6, 3.8), (R1, 6.2)):
        for k, (x, z, dx, dz) in enumerate(_ligne(pts, 15)):
            c = 1 if k % 2 else -1
            f = ("west", "east")[dz * c > 0] if abs(dz) > abs(dx) else ("north", "south")[dx * c < 0]
            lampadaire(int(round(x - dz * c * d)), int(round(z + dx * c * d)), f, allume=k % 4 == 1)
    for x, z, e, f, t in ((1550, -1034, "hetre", 2, 0), (1594, -1044, "chene", 5, 1), (1603, -1055, "arbre_mort", 6, 2), (1553, -1082, "hetre", 0, 3), (1571, -1081, "chene", 2, 1), (1548, -1174, "pin", 0, 0), (1548, -1163, "pin", 3, 1),
                          (1573, -1167, "pin", 2, 2), (1510, -1090, "pin", 4, 2), (1509, -1070, "pin", 1, 0), (1509, -1058, "pin", 3, 1), (1604, -1036, "chene", 1, 2), (1618, -1033, "bouleau", 2, 3), (1579, -1145, "arbre_mort", 2, 0)):
        arbre(x, z, e, f, t)
    # ------------------------------------------------------------------ sentier de la falaise : un banc, une corde d'évadé, une surprise
    for x, z, n, f, rt in ((1454, -1107, "d:banc_parc", "o", 2), (1457, -1119, "t2_sac_randonnee", "s", 2), (1479, -1022, "t1_corbeille_rue", "s", 0), (1700, -1128, "t4_sac_a_dos", "s", 0), (1706, -1060, "t3_loot_prison_4", "e", 0)):
        objet(x, z, n, f, rt)
    if refus:
        print("[prison] pas la place : " + ", ".join("%s (%d, %d)" % t for t in refus))
    return np.array(s.pts, np.int64).reshape(-1, 4), [list(q) for q in s.loot]
