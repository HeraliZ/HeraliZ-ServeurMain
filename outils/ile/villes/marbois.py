"""Marbois : village de bûcherons dans une clairière de la grande forêt. Grand-rue en S entre deux portes de la forêt, place au grand chêne avec l'église de bois et l'auberge,
scierie et parc à grumes à l'ouest, halte du chemin de fer à l'est, tour de guet sur sa butte, chalets espacés sous les sapins."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _urbain as U  # noqa: E402

ID = "marbois"
VOIES, POSES = U.lire(ID)
VUES = [["place_du_chene", -1352, "+1.7", -146, 215, 0], ["grand_rue_sud", -1399, "+1.7", -40, 180, 2], ["grand_rue_nord", -1374, "+1.7", -326, 0, 2], ["scierie", -1436, "+1.7", -112, 20, 2],
        ["parc_a_grumes", -1412, "+1.7", -34, 60, 3], ["halte", -1240, "+1.7", -214, 330, 0], ["tour_de_guet", -1424, "+1.7", -222, 60, -8], ["rue_des_sapins", -1290, "+1.7", -253, 90, 2],
        ["chemin_de_la_cote", -1440, "+1.7", -311, 100, 2], ["entre_les_chalets", -1330, "+1.7", -222, 120, 2], ["survol", -1380, "+70", -40, 180, 32]]


def amenager(T, poses):
    return U.amenager(ID, T, poses)


CHALETS = ["chalet_rondins", "chalet_pointu", "maison_bucheron", "maison_bois_galerie", "petit_cabane_chevron", "ferme_maison_seule", "petit_refuge", "chalet_montagne"]
ECART = ["chalet_rondins", "chalet_pointu", "petit_cabane_chevron", "petit_cabane_rondins", "maison_bucheron", "petit_refuge"]


def rues(v):
    n4, d3, d9, c6 = (v.porte(q)[0] for q in ("N4", "D3", "D9", "C6"))
    v.rue("grand_rue", "rue", [n4, (-1392, -26), (-1402, -54), (-1395, -84), (-1375, -110), (-1361, -140), (-1367, -172), (-1385, -200), (-1397, -230), (-1391, -262), (-1371, -292), (-1367, -318), (-1380, -343), d9], R=26, onde=(1.8, 62))
    v.rue("rue_de_la_halte", "rue", [d3, (-1252, -90), (-1282, -100), (-1310, -119), (-1338, -130), ("grand_rue", -1361, -140)], R=26, onde=(1.4, 56))
    v.rue("rue_des_sapins", "rue", [("rue_de_la_halte", -1262, -94), (-1256, -122), (-1246, -148), (-1240, -174), (-1240, -196), (-1246, -220), (-1262, -242), (-1290, -254), (-1322, -252), (-1354, -244), ("grand_rue", -1392, -250)], R=22)
    v.rue("rue_de_la_scierie", "rue", [("grand_rue", -1378, -106), (-1402, -112), (-1428, -108), (-1452, -96), (-1472, -76), c6], R=22)
    v.rue("chemin_de_la_cote", "chemin", [("grand_rue", -1370, -312), (-1398, -318), (-1428, -310), (-1458, -314), (-1480, -330)], R=18)
    v.rue("chemin_du_guet", "chemin", [("grand_rue", -1396, -226), (-1420, -222), (-1444, -212), (-1470, -208), (-1492, -186), (-1496, -158), (-1482, -130), (-1462, -112), ("rue_de_la_scierie", -1446, -100)], R=18)


PLACE = [(-1364, -146), (-1338, -130), (-1312, -119), (-1300, -128), (-1302, -154), (-1312, -174), (-1340, -182), (-1370, -180)]
SCIERIE = [(-1466, -88), (-1440, -100), (-1412, -106), (-1406, -92), (-1408, -40), (-1398, -18), (-1452, -14), (-1478, -30), (-1482, -58)]


def adoucir(v, codes=("terre",), portee=5, graine=3):
    """Bords irréguliers aux cours de terre (jamais un rectangle net) : l'herbe y rentre par langues."""
    import numpy as np
    from scipy import ndimage as nd
    b = nd.gaussian_filter(np.random.default_rng(graine).normal(size=(v.H, v.W)), 1.6)
    b /= b.std()
    s = v.des.sol
    m = np.isin(s, [U.SOL[k] for k in codes])
    d = nd.distance_transform_edt(m | (v.zv > 0) | (v.pris > 0))
    s[m & (d + b * portee * .45 < portee * .62)] = U.SOL["pelouse"]


def bosquets(v, J, pas=9, seuil=0.1, famille=(("sapin", 7), ("pin", 2), ("bouleau", 1)), graine=5, marge=6):
    """Petits bois de sapins entre les maisons : là où il n'y a ni parcelle, ni rue, ni place, par taches (jamais plus d'un arbre tous les `pas` blocs)."""
    import random
    import numpy as np
    from scipy import ndimage as nd
    rg = np.random.default_rng(graine)
    b = nd.gaussian_filter(rg.normal(size=(v.H, v.W)), 13)
    b /= b.std()
    zz, xx = np.mgrid[0:v.H, 0:v.W]
    z = v.zone
    dedans = np.hypot(xx + v.x0 - z["x"], zz + v.z0 - z["z"]) < z["r"] + 22
    libre = (v.lot == 0) & (v.zv == 0) & (v.D > 4) & (v.noneau > 6) & (v.reserve == 0) & v.des.libre & dedans & (b > seuil)
    dl = nd.distance_transform_edt(v.pris == 0)
    a = random.Random(graine)
    fam = [f for f, n in famille for _ in range(n)]
    pts = [(int(j), int(i)) for j, i in np.argwhere(libre & (dl > marge))]
    a.shuffle(pts)
    pris, g = {}, pas
    n = 0
    for j, i in pts:
        c = (j // g, i // g)
        if any((j - p) ** 2 + (i - q) ** 2 < pas * pas for dj in (-1, 0, 1) for di in (-1, 0, 1) for p, q in pris.get((c[0] + dj, c[1] + di), ())):
            continue
        f = a.choice(fam)
        k = min(9, max(1, int(a.gauss(4.2 + 1.6 * min(2, b[j, i]), 1.6))))
        if J.arbre(v, i + v.x0, j + v.z0, f, k, 5):
            pris.setdefault(c, []).append((j, i))
            n += 1
    return n


def dessiner():
    import _jardins as J
    v = U.Ville(ID, marge=60, graine=7)
    rues(v)
    v.place("place_du_chene", PLACE, "gravier")
    v.tracer()
    for p in (SCIERIE, [(-1346, -218), (-1316, -218), (-1316, -183), (-1346, -183)], [(-1300, -164), (-1274, -164), (-1274, -132), (-1300, -132)], [(-1446, -256), (-1416, -256), (-1416, -228), (-1446, -228)]):
        J.reserver(v, J.cases(v, p))
    # lieux de travail et de passage
    v.poser("petit_tour_guet", -1466, -258, 0, style="rien")
    v.poser("hangar_charpente", -1454, -84, 0, style="rien")
    v.poser("petit_camp_bucherons", -1462, -46, 0, style="rien")
    v.sur("petit_station_service", "grand_rue", (-1398, -34), "d", retrait=1, style="commerce")
    v.sur("ferme_longere", "rue_des_sapins", (-1300, -254), "d", retrait=3, style="ferme")
    v.sur("petit_belvedere", "chemin_de_la_cote", (-1476, -328), "g", retrait=2, style="rien")
    # maisons
    kw = dict(style="chalet", etendue=(9, 9, 6), dmax=5)
    v.remplir("grand_rue", "g", 14, -10, CHALETS, ecart=(9, 15), **kw)
    v.remplir("grand_rue", "d", 14, -10, CHALETS, ecart=(9, 15), **kw)
    for r in ("rue_de_la_halte", "rue_des_sapins", "rue_de_la_scierie"):
        for c in ("g", "d"):
            v.remplir(r, c, 9, -8, CHALETS, ecart=(12, 20), **kw)
    for r in ("chemin_de_la_cote", "chemin_du_guet"):
        for c in ("g", "d"):
            v.remplir(r, c, 16, -6, ECART, ecart=(16, 28), **kw)
    J.annexes(v, part_garage=.25, part_abri=.5, part_serre=.06, part_bucher=.4)
    v.parcelles()
    J.arbre(v, -1334, -152, "chene", 10, 9)
    J.place_vivante(v, "place_du_chene", arbres=3, fam="bouleau", ks=(4, 5, 6), bancs=5, etals=4, jardinieres=0, lampes=4, voitures=1, marge=6)
    J.etaler(v, J.cases(v, SCIERIE), "terre")
    J.tout_amenager(v)
    adoucir(v)
    n = bosquets(v, J)
    v.cloturer(lambda b: dict(b["clot"], rue=b["clot"]["rue"] and {"haie": "cloture_bois", "haie_claire": "cloture_bois", "mur_grille": "muret_mousse", "muret_beton": "muret_mousse", "palissade": "cloture_bois"}.get(b["clot"]["rue"], b["clot"]["rue"]),
                              cote=None if b["n"] % 3 else "haie_sombre", fond=None) if b.get("clot") and b["style"] == "chalet" else b.get("clot"))
    J.poteaux(v)
    J.breches(v)
    J.lampadaires(v, pas=34)
    J.trottoirs(v)
    J.garees(v, part=.2)
    v.sauver()
    print(n, "arbres ajoutés")
    return v


if __name__ == "__main__":
    import time
    t = time.time()
    v = dessiner()
    print("%.1f s" % (time.time() - t), sum(b.get("parent") is None for b in v.b), "bâtiments", len(v.b), "avec annexes", [(r.nom, round(r.L), "droit", r.droit()) for r in v.rues.values()])
    print("\n".join(v.avis))
    print(v.image(str(U.ILE / "planches/villes/marbois_plan.jpg"), 3, noms="noms" in sys.argv))
