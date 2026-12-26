"""Marbois : village de bûcherons dans une clairière de la grande forêt. Grand-rue en S entre deux portes de la forêt, place au grand chêne avec l'église de bois et l'auberge,
scierie et parc à grumes à l'ouest, halte du chemin de fer à l'est, tour de guet sur sa butte, chalets espacés sous les sapins."""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _urbain as U  # noqa: E402

ID = "marbois"
VOIES, POSES = U.lire(ID)
VUES = [["place_du_chene", -1358, "+1.7", -147, 262, 0], ["eglise", -1331, "+1.7", -160, 180, -8], ["auberge", -1318, "+1.7", -158, 275, -2], ["grand_rue_sud", -1399, "+1.7", -40, 180, 2], ["grand_rue_nord", -1370, "+1.7", -326, 0, 2],
        ["scierie", -1428, "+1.7", -45, 175, -4], ["scierie_dedans", -1437, "+1.7", -65, 250, 0], ["parc_a_grumes", -1404, "+1.7", -50, 88, 3], ["poste_forestier", -1425, "+1.7", -219, 150, -6], ["halte", -1242, "+1.7", -214, 330, 0],
        ["tour_de_guet", -1424, "+1.7", -222, 60, -8], ["rue_des_sapins", -1312, "+1.7", -251, 92, 2], ["chemin_de_la_cote", -1440, "+1.7", -311, 100, 2], ["verger", -1340, "+1.7", -62, 300, 0], ["cimetiere", -1309, "+1.7", -180, 175, 2], ["survol", -1372, "+34", -112, 165, 28]]


def amenager(T, poses):
    """Le dessin de la ville, puis la cour de la scierie : boue des ornières, sciure et litière, herbe qui reprend sur les bords."""
    from PIL import Image, ImageDraw
    from scipy import ndimage as nd
    pts, loot = U.amenager(ID, T, poses)
    import _ouest as W
    pts, _ = W.marches(T, pts)
    x0, z0, L, H = -1490, -110, 100, 110
    im = Image.new("L", (L, H))
    d = ImageDraw.Draw(im)
    d.polygon([(x - x0, z - z0) for x, z in SCIERIE], fill=1)
    m = np.asarray(im).astype(bool)
    im2 = Image.new("L", (L, H))
    d = ImageDraw.Draw(im2)
    for l in ([(-1402, -47), (-1424, -41), (-1450, -42), (-1470, -56)], [(-1426, -44), (-1428, -54), (-1424, -60)], [(-1404, -22), (-1420, -14), (-1446, -16)]):
        for e in (-1.6, 1.6):
            d.line([(x - x0 + e * .4, z - z0 + e) for x, z in l], fill=1, width=2)
    c = (slice(z0 + 2048, z0 + 2048 + H), slice(x0 + 2048, x0 + 2048 + L))
    mat, n = T["mat"][c], T["n"][c]
    b = nd.gaussian_filter(np.random.default_rng(8).normal(size=(H, L)), 2.2)
    b /= b.std()
    t = m & (mat == 2)
    mat[t & (b > .95)] = 0                                               # herbe
    mat[t & (b < -1.0)] = 8                                              # écorces et litière
    o = t & (np.asarray(im2) > 0) & (b < .9)
    mat[o] = 9                                                           # ornières de boue
    return pts, loot


CHALETS = ["chalet_rondins", "chalet_pointu", "maison_bucheron", "maison_bois_galerie", "petit_cabane_chevron", "ferme_maison_seule", "petit_refuge", "chalet_montagne"]
ECART = ["chalet_rondins", "chalet_pointu", "petit_cabane_chevron", "petit_cabane_rondins", "maison_bucheron", "petit_refuge"]


def rues(v):
    n4, d3, d9, c6 = (v.porte(q)[0] for q in ("N4", "D3", "D9", "C6"))
    v.rue("grand_rue", "rue", [n4, (-1392, -26), (-1402, -54), (-1395, -84), (-1375, -110), (-1361, -140), (-1367, -172), (-1385, -200), (-1397, -230), (-1391, -262), (-1371, -292), (-1367, -318), (-1380, -343), d9], R=26, onde=(1.8, 62))
    v.rue("rue_de_la_halte", "rue", [d3, (-1252, -90), (-1282, -100), (-1310, -119), (-1338, -130), ("grand_rue", -1361, -140)], R=26, onde=(1.4, 56))
    v.rue("rue_des_sapins", "rue", [("rue_de_la_halte", -1262, -94), (-1256, -122), (-1246, -148), (-1240, -174), (-1240, -196), (-1246, -220), (-1262, -242), (-1290, -254), (-1322, -252), (-1354, -244), ("grand_rue", -1392, -250)], R=22)
    v.rue("rue_de_la_scierie", "rue", [("grand_rue", -1378, -106), (-1402, -112), (-1428, -108), (-1452, -96), (-1472, -76), c6], R=22)
    v.rue("cour_de_la_scierie", "chemin", [("grand_rue", -1402, -52), (-1424, -44), (-1450, -45), (-1468, -57), ("rue_de_la_scierie", -1474, -74)], R=14)
    v.rue("chemin_de_la_cote", "chemin", [("grand_rue", -1370, -312), (-1398, -318), (-1428, -310), (-1458, -314), (-1480, -330)], R=18)
    v.rue("chemin_du_guet", "chemin", [("grand_rue", -1396, -226), (-1420, -222), (-1444, -212), (-1470, -208), (-1492, -186), (-1496, -158), (-1482, -130), (-1462, -112), ("rue_de_la_scierie", -1446, -100)], R=18)


PLACE = [(-1364, -146), (-1338, -130), (-1312, -119), (-1300, -128), (-1302, -154), (-1312, -174), (-1340, -182), (-1370, -180)]
SCIERIE = [(-1470, -92), (-1454, -92), (-1404, -92), (-1404, -58), (-1408, -40), (-1398, -18), (-1452, -14), (-1480, -30), (-1484, -58)]
CIMETIERE = (-1316, -212, -1302, -188)                                   # à l'est de l'église
VERGER = (-1338, -57, -1308, -33)                                        # entre la station-service et la rue de la Halte


def dessiner():
    import _jardins as J
    import _ouest as W
    v = U.Ville(ID, marge=60, graine=7)
    rues(v)
    v.place("place_du_chene", PLACE, "paves")
    v.tracer()
    # lieux qui font le village
    v.poser("scierie", -1453, -87, 0, style="rien")
    v.poser("hangar_charpente", -1446, -41, 0, style="rien")
    v.poser("petit_camp_bucherons", -1478, -44, 0, style="rien")
    v.poser("eglise_bois", -1342, -216, 0, style="rien")
    v.poser("auberge_bois", -1296, -162, 1, style="rien")
    v.sur("poste_forestier", "chemin_du_guet", (-1436, -216), "d", retrait=2, style="rien")
    v.poser("petit_tour_guet", -1466, -258, 0, style="rien")
    v.poser("fontaine_village", -1322, -147, 0, style="rien", verifier=False, route=1)
    v.sur("petit_station_service", "grand_rue", (-1398, -34), "d", retrait=1, style="commerce")
    v.sur("ferme_longere", "rue_des_sapins", (-1300, -254), "d", retrait=3, style="ferme")
    v.sur("petit_belvedere", "chemin_de_la_cote", (-1476, -328), "g", retrait=2, style="rien")
    # grand sapin mort tombé en travers de la rue des Sapins
    v.poser("sapin_tombe", -1341, -270, 1, style="rien", verifier=False, y=int(float(v.top[-251 - v.z0, -1335 - v.x0]) + .5) - 1, chevauche=1, route=1)
    for p in (SCIERIE, [(-1350, -220), (-1298, -220), (-1298, -180), (-1350, -180)], [(-1300, -168), (-1270, -168), (-1270, -132), (-1300, -132)],
              [(VERGER[0] - 2, VERGER[1] - 2), (VERGER[2] + 2, VERGER[1] - 2), (VERGER[2] + 2, VERGER[3] + 2), (VERGER[0] - 2, VERGER[3] + 2)]):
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
    print(W.sans_rouge(v), "maisons rouges changées")
    W.hauteurs(v)
    J.annexes_au_sec(v)
    W.garages_accessibles(v, J)
    v.parcelles()
    # place : grand chêne dans son rond d'herbe bordé d'un muret, fontaine, étals, bancs ; l'herbe reprend entre les pavés
    cx, cz = -1341, -156
    zz, xx = np.mgrid[0:v.H, 0:v.W]
    r = np.hypot(xx + v.x0 - cx, zz + v.z0 - cz)
    pl = next(p["m"] for p in v.places)
    v.des.sol[pl & (r < 7.4)] = U.SOL["pelouse"]
    v.des.cloture[pl & (r >= 6.6) & (r < 7.5) & (abs(xx + v.x0 - cx) > 1) & (abs(zz + v.z0 - cz) > 1)] = U.CLO["muret_mousse"]
    v.des.libre[pl & (r < 7.6)] = False
    from scipy import ndimage as nd
    b = nd.gaussian_filter(np.random.default_rng(12).normal(size=pl.shape), 1.5)
    b /= b.std()
    bord = nd.distance_transform_edt(pl)
    v.des.sol[pl & (r > 8) & (b > 1.55 + .05 * np.minimum(bord, 14))] = U.SOL["pelouse"]
    v.des.objet("arbre", cx, cz, "chene", 10, 9)
    for x, z, f in ((cx - 9, cz, "west"), (cx + 9, cz, "east"), (cx, cz + 9, "south"), (cx, cz - 9, "north")):
        J.objet(v, "m", x, z, "banc_parc", f)
    J.place_vivante(v, "place_du_chene", arbres=4, fam="tilleul", ks=(0, 1, 2), bancs=5, etals=6, jardinieres=3, lampes=5, voitures=1, marge=5)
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
    for x, z, k in ((x0 + 1, z0 + 1, 1), (x0 + 1, z1 - 1, 0), (x1 - 1, z1 - 1, 2), (x1 - 1, z0 + 1, 1)):
        J.arbre(v, x, z, "cypres", k, 2)
    J.arbre(v, -1299, -171, "marronnier", 0, 5)                          # de part et d'autre de l'auberge
    J.arbre(v, -1299, -130, "marronnier", 1, 4)
    # verger à l'abandon : pommiers en rangs, quelques manques, clôture couchée par endroits, cagettes et échelle laissées là
    x0, z0, x1, z1 = VERGER
    J.ligne_cloture(v, [(x0, z0), (x1, z0), (x1, z1), (x0, z1), (x0, z0)], "cloture_bois", trous=[(x0 + 15, z0, 2), (x1, z0 + 17, 2), (x0 + 6, z1, 1)])
    for a in range(5):
        for b in range(4):
            if al.random() < .85:
                J.arbre(v, x0 + 3 + a * 6 + al.choice((0, 0, 1)), z0 + 3 + b * 6, "pommier", al.randrange(3), 3)
    for x, z, t, n, f in ((x0 + 9, z0 + 6, "c", "t2_caisses_pommes", "south"), (x0 + 18, z0 + 11, "c", "t2_panier", "west"), (x0 + 22, z0 + 18, "c", "t2_caisses_pommes", "east"), (x0 + 12, z0 + 17, "c", "t2_brouette", "south"),
                          (x0 + 14, z0 + 5, "c", "t2_ruche", "south"), (x0 + 16, z0 + 5, "c", "t2_ruche", "south")):
        J.objet(v, t, x, z, n, f)
    J.etaler(v, J.cases(v, x0=x0 + 1, z0=z0 + 1, x1=x1 - 1, z1=z1 - 1), "herbe_haute", True)
    # parc à grumes : piles de troncs calées, billots, engins
    for x, z, n, s in ((-1424, -53, 10, "x"), (-1470, -74, 7, "z"), (-1466, -21, 9, "x"), (-1442, -52, 8, "x"), (-1480, -66, 6, "z"), (-1405, -36, 7, "z")):
        for a in range(n):
            for b, h in ((0, 1), (1, 2), (2, 2), (3, 1)):
                u, w = (x + a, z + b) if s == "x" else (x + b, z + a)
                J.objet(v, "b", u, w, "|".join(["spruce_log[axis=%s]" % s] * h))
    for x, z, h in ((-1410, -52, 3), (-1410, -49, 2), (-1456, -52, 3), (-1484, -46, 2)):          # piles de planches
        for a in range(4):
            for q in range(2):
                J.objet(v, "b", x + a, z + q, "|".join(["spruce_slab[type=bottom]"] * (h - (a == 3))))
    for x, z in ((-1434, -48), (-1462, -48), (-1418, -46), (-1448, -53), (-1472, -52)):             # billots et souches
        J.objet(v, "b", x, z, "spruce_log[axis=y]")
    J.objet(v, "voiture", -1433, -12, "vehicules_camionnette_verte", "east"); J.objet(v, "voiture", -1400, -57, "vehicules_tracteur_3_rouge", "west")
    for x, z, n in ((-1430, -44, "t2_outils_jardin"), (-1458, -54, "t2_materiel_camping"), (-1406, -64, "t1_palette_cartons"), (-1448, -18, "t2_caisse_outils")):
        J.objet(v, "c", x, z, n, "south")
    J.tout_amenager(v)
    print(W.cours_en_pente(v), "cases de cour rendues à la pente")
    W.adoucir(v)
    print(len(W.details(v, J, 0)), "maisons avec leur détail à elles ;", W.allees(v), "allées ajoutées")
    n = W.bosquets(v, J, [("sapin", 9), ("chene", 1)])
    v.cloturer(lambda b: dict(b["clot"], rue=b["clot"]["rue"] and {"haie": "cloture_bois", "haie_claire": "cloture_bois", "mur_grille": "muret_mousse", "muret_beton": "muret_mousse", "palissade": "cloture_bois"}.get(b["clot"]["rue"], b["clot"]["rue"]),
                              cote=None if b["n"] % 3 else "cloture_bois", fond=None) if b.get("clot") and b["style"] == "chalet" else b.get("clot"))
    J.poteaux(v)
    J.breches(v)
    J.signalisation(v, feux=False, bus=1)
    J.pignons(v)
    J.lampadaires(v, pas=34)
    J.trottoirs(v)
    J.garees(v, part=.2)
    J.scenes_de_rue(v, 2)
    J.vie_de_rue(v)
    J.arbres_modeles(v)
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
