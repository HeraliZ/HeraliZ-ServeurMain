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
    v.rue("cour_de_la_scierie", "chemin", [("grand_rue", -1402, -52), (-1424, -46), (-1450, -47), (-1467, -58), ("rue_de_la_scierie", -1474, -74)], R=14)
    v.rue("chemin_de_la_cote", "chemin", [("grand_rue", -1370, -312), (-1398, -318), (-1428, -310), (-1458, -314), (-1480, -330)], R=18)
    v.rue("chemin_du_guet", "chemin", [("grand_rue", -1396, -226), (-1420, -222), (-1444, -212), (-1470, -208), (-1492, -186), (-1496, -158), (-1482, -130), (-1462, -112), ("rue_de_la_scierie", -1446, -100)], R=18)


PLACE = [(-1364, -146), (-1338, -130), (-1312, -119), (-1300, -128), (-1302, -154), (-1312, -174), (-1340, -182), (-1370, -180)]
SCIERIE = [(-1470, -92), (-1454, -92), (-1404, -92), (-1404, -58), (-1408, -40), (-1398, -18), (-1452, -14), (-1480, -30), (-1484, -58)]
CIMETIERE = (-1316, -212, -1302, -188)                                   # à l'est de l'église


def dessiner():
    import _jardins as J
    import _ouest as W
    v = U.Ville(ID, marge=60, graine=7)
    rues(v)
    v.place("place_du_chene", PLACE, "gravier")
    v.tracer()
    # lieux qui font le village
    v.poser("scierie", -1451, -88, 0, style="rien")
    v.poser("hangar_charpente", -1446, -41, 0, style="rien")
    v.poser("petit_camp_bucherons", -1477, -46, 0, style="rien")
    v.poser("eglise_bois", -1342, -216, 0, style="rien")
    v.poser("auberge_bois", -1296, -162, 1, style="rien")
    v.sur("poste_forestier", "chemin_du_guet", (-1436, -216), "d", retrait=2, style="rien")
    v.poser("petit_tour_guet", -1466, -258, 0, style="rien")
    v.sur("petit_station_service", "grand_rue", (-1398, -34), "d", retrait=1, style="commerce")
    v.sur("ferme_longere", "rue_des_sapins", (-1300, -254), "d", retrait=3, style="ferme")
    v.sur("petit_belvedere", "chemin_de_la_cote", (-1476, -328), "g", retrait=2, style="rien")
    for p in (SCIERIE, [(-1350, -220), (-1298, -220), (-1298, -180), (-1350, -180)], [(-1300, -168), (-1270, -168), (-1270, -132), (-1300, -132)]):
        J.reserver(v, J.cases(v, p))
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
    W.hauteurs(v)
    v.parcelles()
    J.arbre(v, -1334, -152, "chene", 10, 9)
    J.place_vivante(v, "place_du_chene", arbres=3, fam="bouleau", ks=(4, 5, 6), bancs=5, etals=4, jardinieres=0, lampes=4, voitures=1, marge=6)
    J.etaler(v, J.cases(v, SCIERIE), "terre")
    # église : allée, cimetière à l'est
    import random
    al = random.Random(3)
    J.etaler(v, J.cases(v, x0=-1333, z0=-184, x1=-1329, z1=-176), "gravier", True)
    x0, z0, x1, z1 = CIMETIERE
    J.ligne_cloture(v, [(x0, z0), (x1, z0), (x1, z1), (x0, z1), (x0, z0)], "muret_mousse", trous=[(x0 + 6, z1, 2)])
    J.etaler(v, J.cases(v, x0=x0 + 6, z0=z0 + 1, x1=x0 + 7, z1=z1 + 6), "gravier", True)
    for z in range(z0 + 3, z1 - 1, 4):
        for x in (x0 + 2, x0 + 4, x0 + 10, x0 + 12):
            if al.random() < .86:
                J.objet(v, "b", x, z, al.choice(("mossy_cobblestone_wall", "stone_brick_wall", "stone_brick_wall", "mossy_stone_brick_wall", "cobblestone_stairs[facing=south]")))
                J.etaler(v, J.cases(v, x0=x, z0=z + 1, x1=x, z1=z + 2), "terre", True)
    J.arbre(v, x1 - 2, z0 + 2, "sapin", 7, 5)
    # parc à grumes : piles de troncs calées, billots, engins
    for x, z, n, s in ((-1426, -28, 9, "x"), (-1470, -72, 6, "z"), (-1412, -70, 7, "z"), (-1460, -20, 8, "x")):
        for a in range(n):
            for b, h in ((0, 1), (1, 2), (2, 2), (3, 1)):
                u, w = (x + a, z + b) if s == "x" else (x + b, z + a)
                J.objet(v, "b", u, w, "|".join(["spruce_log[axis=%s]" % s] * h))
    for x, z, n in ((-1430, -44, "t2_outils_jardin"), (-1458, -54, "t2_materiel_camping"), (-1406, -64, "t1_palette_cartons"), (-1448, -18, "t2_caisse_outils")):
        J.objet(v, "c", x, z, n, "south")
    J.tout_amenager(v)
    W.adoucir(v)
    n = W.bosquets(v, J, [("sapin", 7), ("pin", 2), ("bouleau", 1)])
    v.cloturer(lambda b: dict(b["clot"], rue=b["clot"]["rue"] and {"haie": "cloture_bois", "haie_claire": "cloture_bois", "mur_grille": "muret_mousse", "muret_beton": "muret_mousse", "palissade": "cloture_bois"}.get(b["clot"]["rue"], b["clot"]["rue"]),
                              cote=None if b["n"] % 3 else "haie_sombre", fond=None) if b.get("clot") and b["style"] == "chalet" else b.get("clot"))
    J.poteaux(v)
    J.breches(v)
    J.signalisation(v, feux=False, bus=1)
    J.pignons(v)
    J.lampadaires(v, pas=34)
    J.trottoirs(v)
    J.garees(v, part=.2)
    J.scenes_de_rue(v, 2)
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
