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
VUES = [["coeur", -311, "+4", -1305, 172, 4], ["place", -300, "+1.7", -1379, 128, -8], ["passerelles", -300, "+2", -1412, 300, -6], ["vue_haute", -250, "+22", -1340, 140, 20],
        ["port_brise_glace", -270, 67, -1271, 70, 2], ["parabole", -416, "+12", -1566, 200, -2],
        ["salle_commune", -293.5, 72.62, -1356, 340, 8], ["serre", -337, 72.6, -1366.5, 90, 4], ["dome_radar", -322.5, 80.6, -1434.5, 300, -4], ["infirmerie", -265.5, 72.6, -1427.5, 120, 6],
        ["commandement", -324.5, 77.6, -1396.5, 135, 6], ["hangar_avion", -436, 68.6, -1368, 180, -4],
        ["labo_de_glace", -218.5, 49.8, -1374.5, 222, -6], ["salle_rouge", -172.5, 49.6, -1398, 180, 6]]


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

    def grand(s, x, z, nom, face):
        """Grande épave en plusieurs morceaux, son coin nord-ouest en (x - 6, z - 6) + 1 ; la neige se couche contre elle."""
        from _grands import poser_grand
        return s.objet(x, z, nom, face, poseur=lambda v: poser_grand(v, 1, 1, 1, nom, face))

    def objet(s, x, z, nom, face="s", dy=0, poseur=None):
        from _arctique import poser
        v = s.V(13, 8, 13)
        poseur(v) if poseur else poser(v, 6, 1, 6, nom, face)
        c = [(int(a), int(b), int(d)) for b, d, a in np.argwhere(v.a > 0)]
        if not c or not all(s.libre(x + a - 6, z + d - 6) for a, b, d in c):
            return False
        y = s.haut(x, z)
        if any(abs(s.haut(x + a - 6, z + d - 6) - y) > (1 if poseur else 0) for a, b, d in c):
            return False
        for a, b, d in c:
            s.pts.append((x + a - 6, y + b - 1 + dy, z + d - 6, int(v.a[b, d, a]))); s.pris.add((x + a - 6, z + d - 6))
        s.loot += [(x + a - 6, y + b - 1 + dy, z + d - 6, n) for a, b, d, n in v.loot]
        return True


def _bruit(rg, forme, sig):
    from scipy import ndimage as nd
    b = nd.gaussian_filter(rg.standard_normal(forme), sig, mode="wrap")
    return b / b.std()


def _volume(p):
    """Volume d'une pose : celui que l'assembleur garde déjà, sinon reconstruit."""
    for m in ("assembler", "__main__"):
        f = getattr(sys.modules.get(m), "volume", None)
        if f:
            return f(p["nom"], p["graine"], p["quarts"], p["opts"])
    import registre as R
    v = R.construire(p["nom"], p["graine"])
    return v.tourne(p["quarts"]) if p["quarts"] else v


def modeler_neige(T, poses, rg):
    """La neige du site, au huitième de bloc : pistes damées qui se fondent dans la neige (bords irréguliers, deux traces peu creusées), ondes de vent, congères couchées derrière chaque pilotis."""
    from scipy import ndimage as nd
    q = {}
    exec((ILE / "routes" / "matieres_routes.py").read_text(), q)
    X0, Z0, X1, Z1 = -570, -1740, -120, -1230
    f = np.s_[Z0 + 2048:Z1 + 2048, X0 + 2048:X1 + 2048]
    m, n, h, eau, occ = T["mat"][f], T["n"][f], T["h"][f], T["eau"][f], T["occupe"][f]
    O = m == q["NEIGE_ORNIERE"]
    R = O | np.isin(m, [q[k] for k in ("NEIGE_R", "ASPHALTE", "ASPHALTE_USE", "GRAVIER_R", "TERRE_R")])            # ni bitume, ni terre à nu sur nos pistes et nos sentiers
    m[R] = q["NEIGE_R"]
    blanc = (R | (m == 6)) & (eau < 0)                                   # 6 : neige du terrain
    S = h + 1 + n / 8.0
    # bande des pistes : profil adouci, puis creux d'une couche et demie aux bords rongés
    P = nd.gaussian_filter(R.astype(float), 1.6)
    pres = nd.gaussian_filter(R.astype(float), 5.0) > 0.02
    W = blanc.astype(float)
    lisse = nd.gaussian_filter(S * W, 2.6) / np.maximum(1e-3, nd.gaussian_filter(W, 2.6))
    part = np.clip(nd.gaussian_filter(R.astype(float), 3.0) * 2.2, 0, 1)
    b1, b2 = _bruit(rg, S.shape, 2.2), _bruit(rg, S.shape, 5.0)
    N = np.where(pres, S * (1 - part) + lisse * part, S)
    N -= 0.19 * np.clip((P + 0.10 * b1 - 0.42) * 5, 0, 1)
    N -= 0.125 * np.clip((nd.gaussian_filter(O.astype(float), 0.8) + 0.10 * b1 - 0.33) * 5, 0, 1) * (b2 > -0.7)
    # ondes de vent : longues, basses, couchées dans le sens du vent (nord-ouest vers sud-est), hors des pistes
    g = rg.standard_normal((S.shape[0] + 200, S.shape[1] + 200))
    o = nd.rotate(nd.gaussian_filter(g, (1.8, 9.0)), -38, reshape=False, order=1)[100:-100, 100:-100]
    o /= o.std()
    N += 0.30 * np.clip(o - 0.9, 0, 1.4) * (1 - np.clip(P * 3, 0, 1)) * (occ != 9)
    # congères : derrière chaque pilotis, une bosse couchée par le vent ; plus hautes au pied des murs
    zz, xx = np.mgrid[-7:8, -7:8]
    vx, vz = 0.79, 0.61
    for p in poses:
        if p["sol"] != "pilotis":
            continue
        v = _volume(p)
        k = v.cave + 1
        nom = {int(i): "panneau_polaire_gris_mur" in B.NOMS[int(i)] for i in np.unique(v.a[k])}
        for z, x in np.argwhere(np.vectorize(nom.get)(v.a[k])):
            X, Z = p["x"] + int(x) - X0, p["z"] + int(z) - Z0
            if not (8 < X < S.shape[1] - 8 and 8 < Z < S.shape[0] - 8):
                continue
            t = (X * 31 + Z * 17) % 7
            H = 0.35 + 0.11 * t
            u, w = xx * vx + zz * vz, -xx * vz + zz * vx
            d = H * np.exp(-((u - 1.3) / np.where(u > 1.3, 3.2, 1.3)) ** 2 - (w / (1.0 + 0.1 * t)) ** 2)
            j = np.s_[Z - 7:Z + 8, X - 7:X + 8]
            N[j] = np.maximum(N[j], S[j] + d)
    M = blanc & (np.abs(N - S) > 0.05)
    H = np.floor(N + 1e-6)
    K = np.round((N - H) * 8)
    H, K = np.where(K >= 8, H + 1, H), np.where(K >= 8, 0, K)
    h[M], n[M] = H[M] - 1, K[M]


def amenager(T, poses):
    s = Sol(T)
    rg = np.random.default_rng(11)
    modeler_neige(T, poses, rg)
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
    # devant le module de vie : engins au chaud, traîneaux chargés, caisses, fûts, un petit avion pris dans la neige, la manche à air
    for x, z, n, f in ((-312, -1331, "d:motoneige", "s"), (-309, -1331, "d:motoneige", "s"), (-306, -1332, "d:motoneige", "o"), (-303, -1334, "d:traineau", "o"), (-299, -1334, "d:caisse_materiel_polaire", "s"),
                       (-298, -1333, "d:caisse_materiel_polaire", "e"), (-297, -1335, "t4_caisse_filet", "s"), (-330, -1329, "d:fut_gele", "s"), (-331, -1329, "d:fut_gele", "e"), (-330, -1328, "d:fut_gele", "o"), (-332, -1327, "t4_jerricans", "s"),
                       (-328, -1311, "d:traineau", "e"), (-324, -1312, "t4_sac_marin", "s"), (-322, -1311, "t5_caisse_optiques", "s"), (-316, -1329, "touret_cable", "s"), (-336, -1337, "d:skis_croises", "s"),
                       (-344, -1391, "d:motoneige", "e"), (-341, -1390, "d:traineau", "e"), (-312, -1405, "d:fut_gele", "s"), (-311, -1405, "d:fut_gele", "e"), (-311, -1404, "d:fut_gele", "s"), (-307, -1410, "d:caisse_materiel_polaire", "s"),
                       (-305, -1411, "d:caisse_materiel_polaire", "e"), (-299, -1417, "d:motoneige", "n"), (-296, -1418, "d:traineau", "n"), (-290, -1424, "t4_paquetage", "s"), (-286, -1398, "d:pneu", "s"), (-256, -1424, "d:fut_gele", "s"),
                       (-255, -1424, "d:fut_gele", "e"), (-248, -1428, "d:caisse_materiel_polaire", "s"), (-241, -1441, "d:motoneige", "s"), (-238, -1444, "t4_sac_a_dos", "s")):
        s.objet(x, z, n, f)
    s.grand(-323, -1321, "avion_leger_epave", "east")
    for x, z, n in ((-313, -1318, "u:manche_a_air[facing=west]"), (-478, -1412, "u:drapeau_quarantaine[facing=east]"), (-215, -1505, "u:drapeau_quarantaine[facing=south]")):
        if s.libre(x, z):
            s.pts.append((x, s.haut(x, z), z, B.ID(n))); s.pris.add((x, z))
    # sous les modules, à l'abri : quelques réserves
    for x, z, n in ((-300, -1366, "t4_caisses_munitions"), (-286, -1370, "d:caisse_materiel_polaire"), (-262, -1408, "t5_palette_largage"), (-266, -1404, "d:fut_gele"), (-331, -1396, "t4_paquetage"), (-272, -1452, "t5_caisse_nrbc"), (-312, -1430, "t4_rations")):
        X, Z = x + 2048, z + 2048
        o = T["occupe"][Z - 3:Z + 4, X - 3:X + 4].copy()
        T["occupe"][Z - 3:Z + 4, X - 3:X + 4] = 0
        s.objet(x, z, n, "s")
        T["occupe"][Z - 3:Z + 4, X - 3:X + 4] = o
    return np.array(s.pts, np.int64).reshape(-1, 4), [list(q) for q in s.loot]
