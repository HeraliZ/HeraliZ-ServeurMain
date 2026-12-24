"""Site de missiles, sur le plateau au bord de la falaise : un puits ouvert, son bâtiment d'entrée, le hall d'assemblage, le parc à ergols, une enceinte grillagée ; tout le reste est dessous.
Quatre façons d'entrer sous terre : bâtiment d'entrée, escalier du puits, sortie de secours, galerie de vidange qui débouche au pied de la falaise nord, au ras de la mer.
  python villes/silo.py       dessine le plan : planches/militaire/plan_silo.jpg"""
import sys
from pathlib import Path

ILE = Path(__file__).resolve().parent.parent
for _p in (str(ILE), str(ILE / "batiments"), str(ILE / "villes")):
    if _p not in sys.path:
        sys.path.insert(0, _p)
import numpy as np  # noqa: E402

Y = 91                                                               # plancher de surface du puits : la mer (62) arrive alors aux genoux dans la passerelle basse
X0, Z0, X1, Z1 = -1500, -1052, -1290, -760                           # fenêtre des aménagements
ENCEINTE = [(-1396, -800), (-1470, -802), (-1482, -816), (-1484, -930), (-1470, -1010), (-1440, -1030)], [(-1360, -1036), (-1330, -1020), (-1312, -980), (-1310, -830), (-1322, -806), (-1390, -800)]


def _c(*p):
    from _militaire_piste import catmull
    return catmull(p, 6.0)


VOIES = [{"classe": "avenue", "points": _c((-1470.1, -716.8), (-1458, -732), (-1440, -748), (-1420, -761), (-1399, -768), (-1374, -770), (-1346, -768), (-1318, -761), (-1289.1, -745.1))},
         {"classe": "rue", "tr": 0.0, "points": _c((-1399, -768), (-1396, -784), (-1394, -800), (-1395, -818), (-1400, -838), (-1398, -858), (-1393, -878), (-1396, -898), (-1400, -917))},
         {"classe": "rue", "tr": 0.0, "points": _c((-1398, -860), (-1380, -862), (-1356, -859), (-1330, -862), (-1318, -857))},
         {"classe": "rue", "tr": 0.0, "points": _c((-1398, -860), (-1414, -864), (-1436, -865), (-1458, -868))}]
POSES = [["silo_missile", 0, -1448, -1056, 0, {"y": Y}],
         ["silo_hall_assemblage", 0, -1374, -907, 0], ["silo_ergols", 0, -1464, -906, 0], ["sentinelle_baraquement_pavillon", 0, -1463, -857, 2, {"teinte": "gris", "degats": 1}],
         ["sentinelle_generateurs", 1, -1352, -852, 2, {"teinte": "gris"}], ["militaire_poste_garde", 0, -1400, -804, 0, {"route": 1, "teinte": "gris"}],
         ["militaire_tente_tunnel", 1, -1372, -830, 3, {"genre": "pc"}], ["militaire_tente_carree", 0, -1418, -828, 1, {"genre": "lits"}],
         ["sentinelle_mirador_beton", 0, -1334, -818, 2, {"teinte": "gris"}], ["sentinelle_mirador_acier", 1, -1478, -926, 3], ["sentinelle_mirador_acier", 0, -1330, -1000, 1]]
VUES = [["arrivee", -1396, "+1.7", -776, 180, 0], ["site_de_haut", -1428, "+24", -1010, 322, 26], ["puits_bord", -1410, 101.0, -988, 320, 32], ["couvercle", -1424, "+9", -1000, 315, 14],
        ["entree", -1400, "+1.7", -908, 180, 0], ["hall", -1380, "+1.7", -890, 285, 2], ["falaise", -1385, 70.0, -1080, 28, -2], ["passerelle", -1392.5, 73.62, -980.0, 42, -6],
        ["fusee_dessous", -1404.0, 63.62, -963.5, 215, -8], ["salle_de_tir", -1425.4, 73.62, -965.6, 222, 4], ["porte_ogives", -1415.6, 64.62, -968.0, 105, 2],
        ["archives", -1375.0, 73.62, -955.5, 45, 8], ["machines", -1362.4, 64.62, -980.6, 55, 0], ["galerie_vidange", -1397.5, 64.62, -1008.0, 170, 4]]


def amenager(T, poses):
    import _militaire_falaise as FA
    from _militaire_lieu import Lieu
    # la côte : gradins et corniches à la place de la paroi droite du plateau ; une crique reste ouverte devant la galerie de vidange
    FA.gradins(T, (-1530, -1090, -1270, -985), creux=[(-1406, 11, 12)], graine=12)
    roche = FA.surplomb(T, -1419, -1393, -1075, 74, graine=12)
    L = Lieu(T, poses, "silo", (X0, Z0, X1, Z1), 31)
    L.pelouse((-1450, -1058, -1342, -916))                           # la boîte du puits couvre tout le plateau : l'herbe y repousse
    L.sentier([(-1417, -926), (-1424, -938), (-1425, -954), (-1424, -972), (-1427, -990), (-1420, -1006), (-1416, -1022), (-1411, -1038)])
    L.sentier([(-1377, -904), (-1373, -922), (-1366, -938), (-1346, -954), (-1343, -976), (-1350, -996), (-1366, -1012), (-1384, -1020), (-1416, -1024)])
    zz, xx = np.mgrid[Z0:Z1 + 1, X0:X1 + 1]
    for l in ENCEINTE:                                               # clôture : portail au sud, deux trous (ouest, nord-est), ouverte sur la falaise au nord
        L.cloture(l, trous=[(-1484, -885, 4), (-1318, -1000, 5), (-1360, -803, 0)])
    # devant l'entrée : aire de retournement
    aire = (np.hypot((xx + 1400) * 0.9, zz + 911) < 15)
    L.dalle(aire)
    # cour du hall, reliée à la grande porte ouest
    L.dalle((xx >= -1390) & (xx <= -1374) & (zz >= -902) & (zz <= -872))
    for x, z, n, f in ((-1386, -900, "t5_caisse_pieces_blinde", "south"), (-1380, -884, "d:pneu", "south"), (-1410, -906, "t4_camion_militaire_abime", "east"), (-1388, -921, "t4_caisses_militaires_renversees", "south"), (-1416, -880, "t4_futs", "east"),
                       (-1424, -875, "touret_cable", "south"), (-1366, -846, "t4_caisse_filet", "south"), (-1376, -838, "t5_caisse_tentes_onu", "south"), (-1410, -812, "t4_caisse_munitions_bois", "east"), (-1384, -812, "t5_projecteur_campagne", "south"),
                       (-1312, -858, "t1_benne", "west"), (-1440, -1000, "t4_loot_militaire_14", "east"), (-1352, -1024, "t5_sac_parachute", "south"), (-1474, -884, "t4_sac_a_dos", "east")):
        L.pose(x, z, n, f)
    for x, z in ((-1398, -789), (-1391, -787), (-1404, -792), (-1412, -930), (-1388, -930)):
        L.pose(x, z, "u:herisson")
    L.sacs([(-1416, -922), (-1416, -921), (-1415, -920), (-1414, -920), (-1384, -922), (-1384, -921), (-1385, -920), (-1386, -920)], 1)
    L.sacs([(-1430, -962), (-1431, -962), (-1432, -963), (-1432, -964), (-1360, -940), (-1359, -940), (-1358, -941), (-1358, -942), (-1368, -1002), (-1367, -1002), (-1366, -1001)], 1)      # couverts autour du puits, de tous les côtés
    L.cratere(-1442, -940, 4)
    L.cratere(-1352, -960, 3)
    L.cratere(-1378, -1016, 3)
    pts, loot = L.finir()
    return np.concatenate([np.asarray(pts, np.int64).reshape(-1, 4), roche]), loot


def dessiner():
    from PIL import Image, ImageDraw
    import registre as R
    R.charger(sorted((ILE / "batiments").glob("militaire_*.py")))
    z = np.load(ILE / "terrain/terrain.npz")
    xa, za, xb, zb = -1560, -1070, -1250, -700
    c = (slice(za + 2048, zb + 2049), slice(xa + 2048, xb + 2049))
    h, eau = z["h"][c].astype(float), z["eau"][c] >= z["h"][c]
    q = np.clip((h - 90) * 6, -60, 60)
    im = np.stack([150 + q, 166 + q, 116 + q], -1)
    im[eau] = (70, 110, 160)
    f = 4
    im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).resize((h.shape[1] * f, h.shape[0] * f), Image.NEAREST)
    d = ImageDraw.Draw(im)
    P = lambda x, zz: ((x - xa) * f, (zz - za) * f)  # noqa: E731
    for v in VOIES:
        d.line([P(a, b) for a, b in v["points"]], fill=(60, 60, 64), width=(9 if v["classe"] == "avenue" else 7) * f)
    for l in ENCEINTE:
        d.line([P(*k) for k in l], fill=(60, 80, 60), width=f)
    for nom, g, x, zz, qt, *o in POSES:
        l, _, p = R.TOUS[nom]["taille"]
        if qt % 2:
            l, p = p, l
        d.rectangle((*P(x, zz), *P(x + l, zz + p)), outline=(200, 40, 30), width=3)
        d.text((P(x, zz)[0] + 4, P(x, zz)[1] + 4), "%s %d" % (nom.replace("sentinelle_", "").replace("militaire_", ""), qt), fill=(0, 0, 0))
    d.ellipse((*P(-1412, -984), *P(-1388, -960)), outline=(20, 20, 20), width=4)
    s = ILE / "planches/militaire/plan_silo.jpg"
    im.save(s, quality=88)
    print(s, im.size)


if __name__ == "__main__":
    dessiner()
