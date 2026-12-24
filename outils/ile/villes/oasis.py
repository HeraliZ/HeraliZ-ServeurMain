"""Petite oasis : le coude de l'oued élargi en mare, palmeraie, bergerie en terre crue, puits à balancier, camp de nomades abandonné, camion ensablé,
cimetière de véhicules, tombe de pierres. Calme en apparence : du T1 et du T2 partout, un T3 dans la fosse à grain, un T4 derrière le camion."""
import math
import sys
from pathlib import Path

import numpy as np

ILE = Path(__file__).resolve().parent.parent
for _p in (str(ILE / "batiments"), str(ILE / "villes"), str(ILE)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

VOIES = [
    {"classe": "departementale", "points": [[1063, 611.5], [1060.4, 620], [1058.4, 630], [1057.4, 640], [1057.4, 650], [1058.6, 660], [1060.7, 670.1]]},     # la D1 traverse l'oasis sur un pont bas
    {"classe": "piste", "points": [[1020.8, 652], [1031, 654], [1041, 658], [1050, 661.5], [1058.6, 662.5]]},
    {"classe": "sentier", "mat": "sable", "points": [[1034, 655], [1037.5, 647], [1038, 638], [1036, 629], [1032, 621.5]]},                                     # la bergerie
    {"classe": "sentier", "mat": "sable", "points": [[1063, 610.5], [1070, 611], [1078, 611.3], [1085, 612.4], [1091, 615.5]]},                                                   # le camp
    {"classe": "sentier", "mat": "sable", "points": [[1060, 666.5], [1067, 667], [1074, 670], [1081, 670], [1088, 666]]},                                       # le cimetière de véhicules
]
POSES = [
    ["oasis_bergerie", 1, 1004, 606, 3],
    ["oasis_puits", 1, 1034, 668, 0],
    ["oasis_tente", 1, 1084, 599, 0, {"genre": "noire"}],
    ["oasis_tente", 2, 1104, 609, 1, {"genre": "bache"}],
    ["oasis_tente_abattue", 1, 1069, 613, 0],
    ["oasis_camion", 1, 1006, 661, 0],
    ["oasis_tombe", 1, 991, 659, 0],
]
VUES = [
    ["mare", 1070.5, "+2.4", 650.5, 214, 4],
    ["camp", 1088.5, 69.4, 630.5, 194, 9],
    ["bergerie", 1038.5, "+5", 611.5, 66, 14],
    ["camion", 1029.5, "+2.6", 661.5, 52, 8],
]
EAU = 63                                                               # l'oued : dernier bloc d'eau
SENS = ("north", "east", "south", "west")


def _creuser(T, rg):
    """La mare : l'oued s'élargit au creux de son coude, berge en plage, herbe jaune au bord. Rend la distance à l'eau dans la fenêtre."""
    from scipy import ndimage as nd
    x0, z0, x1, z1 = F
    f = np.s_[z0 + 2048:z1 + 2048, x0 + 2048:x1 + 2048]
    h, n, eau, mat, occ, bio = (T[k][f] for k in ("h", "n", "eau", "mat", "occupe", "bio"))
    zz, xx = np.mgrid[z0:z1, x0:x1]
    b = nd.gaussian_filter(rg.standard_normal(h.shape), 3.2); b /= b.std()
    d = np.minimum(np.hypot((xx - 1083) / 15.0, (zz - 638) / 7.7), np.hypot((xx - 1093) / 8.0, (zz - 652) / 5.5) + .1) + .17 * b
    libre = np.isin(occ, (0, 3, 8))                                      # 3 : talus au pied des tentes et du pont ; 8 : le long d'un mur
    loin = nd.distance_transform_edt(libre) > 3.2
    mare = (d < 1) & loin & libre
    neuf = mare & (eau < 0)
    fond = np.round(62.4 - 2.4 * np.clip(1 - d, 0, 1) ** .7).astype(int)
    h[neuf] = np.minimum(fond, 62)[neuf]; n[neuf] = 0; eau[neuf] = EAU; mat[neuf] = np.where(b > .3, 3, 5)[neuf]
    mouille = eau > h
    dist = nd.distance_transform_edt(~mouille)
    dn = nd.distance_transform_edt(~neuf)
    S = h + 1 + n / 8.0
    cible = 64 + np.clip(dist - 1.6, 0, None) * .20
    berge = ~mouille & libre & (dn < 16) & (dist < 14)
    docc = nd.distance_transform_edt(libre | mouille)               # la plage se raccorde sans marche aux abords des tentes, du pont et du terrain d'origine
    w = np.clip((14 - dist) / 7, 0, 1) * np.clip((docc - 1) / 4, 0, 1)
    t = np.where(berge, S - w * np.clip(S - cible, 0, None), S)
    l = nd.gaussian_filter(np.where(mouille, 64, t), 1.4)
    t = np.where(berge, S + w * (np.clip(l, 64, S) - S), S)
    e = np.round(t * 8).astype(int)
    h[berge], n[berge] = (e // 8 - 1)[berge], (e % 8)[berge]
    vert = ~mouille & libre & (dist < 4.6 + 1.7 * b) & np.isin(mat, (3, 5, 10, 12)) & ((dn < 24) | (b > .4))
    plage = vert & (dist < 1.6) & (b < .1)
    mat[vert & ~plage] = 1; bio[vert] = 9
    return dist, b


F = (1000, 592, 1118, 692)                                            # fenêtre du site


def amenager(T, poses):
    from arctique import Sol
    from _arbres3d import FICHES, blocs as modele
    from _palmiers import blocs as palmier, palmier_au_hasard
    import blocs as B
    rg = np.random.default_rng(640)
    x0, z0, x1, z1 = F
    occ, eau, h, n, mat = (T[k] for k in ("occupe", "eau", "h", "n", "mat"))
    dist, bruit = _creuser(T, rg)
    S = Sol(T)
    I = B.ID
    cote = {"n": "north", "e": "east", "s": "south", "w": "west"}

    def objet(x, z, nom, face="s", grand=False):
        if grand:
            return S.grand(x, z, nom, cote.get(face, face))
        if nom.startswith("u:"):
            return S.objet(x, z, nom, face, poseur=lambda v: v.pose(6, 1, 6, nom + "[facing=%s]" % cote[face]))
        if nom.startswith(("l:", "t1_vehicule")):
            return S.objet(x, z, nom, face, poseur=lambda v: v.conteneur(6, 1, 6, nom.split(":")[-1], cote[face]))
        if nom == "charrette_foin":
            return S.objet(x, z, nom, face, poseur=lambda v: v.meuble(6, 1, 6, nom, cote[face]))
        return S.objet(x, z, "=" + nom if "[" in nom and nom[0] != "=" else nom, cote.get(face, face))

    def eau_a(x, z):
        return dist[z - z0, x - x0] if x0 <= x < x1 and z0 <= z < z1 else 99

    def planter(x, z, l, r=1):
        """Un modèle [(dx, dy, dz, état)] planté au sol ; le pied et son tour sont réservés."""
        if not all(S.libre(x + a, z + b) for a in range(-r, r + 1) for b in range(-r, r + 1)):
            return False
        y = S.haut(x, z)
        n[z + 2048, x + 2048] = 0
        for a, b, c, e in l:
            S.pts.append((x + a, y + b, z + c, I(e)))
        for a in range(-r, r + 1):
            for b in range(-r, r + 1):
                S.pris.add((x + a, z + b))
                if abs(a) + abs(b) < 2:
                    occ[z + b + 2048, x + a + 2048] = 7
        return True

    # ---------------------------------------------------------------- cimetière de véhicules, au sud-est
    def caser(x, z, nom, face, grand=False, r=3):
        for q in range(r + 1):
            for a, b in sorted({(a, b) for a in range(-q, q + 1) for b in range(-q, q + 1) if max(abs(a), abs(b)) == q}):
                if objet(x + a, z + b, nom, face, grand):
                    return True
        print("[oasis] pas de place pour", nom, x, z)
        return False
    caser(1083, 681, "autocar_accidente", "west", True)
    for x, z, nom, f in ((1074, 661, "u:epave_brulee", "e"), (1082, 660, "t1_vehicule_civil_3", "s"), (1094, 664, "u:epave_retournee", "s"), (1092, 673, "t1_vehicule_civil_6", "w"),
                         (1077, 677, "l:vehicules_voiture_civile_5_jaune", "e"), (1072, 684, "u:epave_rouge", "n"), (1098, 681, "u:voiture_couchee", "e"), (1086, 671, "u:epave_bleue", "n"),
                         (1069, 676, "l:vehicules_pick_up", "s")):
        caser(x, z, nom, f)
    for x, z, nom, f in ((1080, 666, "d:pneu", "s"), (1081, 666, "t1_pneus", "s"), (1079, 674, "t2_caisse_outils", "w"), (1090, 668, "t1_jerricans", "s"), (1076, 665, "t1_fut_brule", "s"),
                         (1088, 677, "d:pneu", "s"), (1093, 678, "t2_valise", "n"), (1096, 669, "d:pneu", "s"), (1084, 675, "t2_sac_sport", "w"), (1099, 672, "t1_loot_civil_12", "s")):
        caser(x, z, nom, f, r=2)

    # ---------------------------------------------------------------- vie du camp, bord de l'eau, abords du puits
    for x, z, nom, f in ((1093, 616, "campfire[lit=false]", "s"), (1092, 615, "d:rocher[taille=petit]", "s"), (1094, 615, "d:rocher[taille=petit]", "s"), (1092, 617, "d:rocher[taille=petit]", "s"),
                         (1094, 617, "d:rocher[taille=petit]", "s"), (1093, 619, "d:coussin_rouge", "s"), (1090, 616, "d:coussin", "s"), (1096, 615, "d:coussin_bleu", "s"), (1096, 618, "t1_loot_civil_19", "n"),
                         (1089, 611, "d:jarre[taille=grand]", "s"), (1090, 611, "d:jarre[taille=moyen]", "s"), (1100, 611, "t2_glaciere", "s"), (1077, 601, "charrette_foin", "s"), (1101, 621, "=c:rechaud", "s"), (1099, 619, "d:jarre[taille=moyen]", "s"),
                         (1088, 626, "t2_panier", "s"), (1089, 626, "d:petite_jarre", "s"), (1090, 627, "d:jarre[taille=petit]", "s"), (1092, 623, "corde_linge", "s"),
                         (1056, 668, "t1_caisses_biere", "w"), (1047, 667, "d:rouleaux_tapis", "s")):
        if S.libre(x, z) and eau_a(x, z) > 1.2:
            if nom.startswith(("campfire", "hay")):
                n[z + 2048, x + 2048] = 0
                S.pts.append((x, S.haut(x, z), z, I(nom))); S.pris.add((x, z))
            else:
                objet(x, z, nom, f)

    # ---------------------------------------------------------------- palmeraie : d'abord les palmiers choisis, puis un semis serré près de l'eau
    pieds = []
    for x, z, ht, c, s in ((1089, 625, 9, None, "east"), (1094, 624, 14, "leger", "west"), (1097, 628, 13, "fort", "south"), (1099, 630, 10, "leger", "east"),
                           (1070, 653, 13, "leger", "north"), (1074, 656, 9, None, "north"), (1081, 653, 11, "fort", "north"), (1041, 640, 12, "fort", "east"), (1036, 643, 9, None, "east"),
                           (1033, 628, 10, "leger", "east"), (1033, 614, 13, None, "north"), (1052, 669, 10, "leger", "west"), (1105, 603, 11, "leger", "west"), (1003, 657, 8, "leger", "north")):
        for a, b in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1), (2, 0), (0, 2), (-2, 0), (0, -2)):
            if planter(x + a, z + b, palmier(hauteur=ht, courbe=c, sens=s, couronne=(x + z) % 3, tour=x % 4)):
                pieds.append((x + a, z + b)); break
        else:
            print("[oasis] palmier sans place", x, z)
    def devant(x, z):
        """Juste devant un des points de vue : pas de tronc collé à l'objectif."""
        for _, cx, _, cz, la, _ in VUES:
            a, b = x + .5 - cx, z + .5 - cz
            d = math.hypot(a, b)
            if d < 4.5 or d < 13 and abs((math.degrees(math.atan2(-a, b)) - la + 180) % 360 - 180) < 16:
                return True
        return False
    dbat = _loin(occ, (9, 8, 1, 2, 4, 5))
    place = [(x, z) for x in range(x0, x1) for z in range(z0, z1) if 1.4 < eau_a(x, z) < 8.5 and dbat[z - z0, x - x0] > 2.6 and S.libre(x, z) and not devant(x, z)]
    rg.shuffle(place)
    k = 0
    for x, z in place:
        x, z = int(x), int(z)
        ecart = 3.4 + .55 * eau_a(x, z) + 1.5 * max(0, bruit[z - z0, x - x0])
        if k < 30 and all((x - a) ** 2 + (z - b) ** 2 > ecart ** 2 for a, b in pieds) and planter(x, z, palmier(**palmier_au_hasard(rg, 7, 14))):
            pieds.append((x, z)); k += 1
    # au pied des grands : jeunes palmiers, buissons, palmes tombées ; roseaux par bouquets au ras de l'eau ; nénuphars dans la mare
    for x, z in pieds:
        for q in range(int(rg.integers(1, 4))):
            a, b = x + int(rg.integers(-4, 5)), z + int(rg.integers(-4, 5))
            if not S.libre(a, b) or occ[b + 2048, a + 2048] or eau_a(a, b) < 1.2 or devant(a, b):
                continue
            u = rg.random()
            if u < .34:
                planter(a, b, [(0, 0, 0, "d:palmier_jeune")], 0)
            elif u < .78:
                planter(a, b, modele("buisson", int(rg.integers(len(FICHES["buisson"]))), int(rg.integers(4))))
            else:
                objet(a, b, "d:palme_seche[facing=%s,au_sol=true]" % SENS[int(rg.integers(4))], "s")
    for z in range(z0 + 1, z1 - 1):
        for x in range(x0 + 1, x1 - 1):
            b, i, j = bruit[z - z0, x - x0], z + 2048, x + 2048
            if S.libre(x, z) and occ[i, j] == 0 and h[i, j] == EAU and n[i, j] == 0 and b > .55 and any(eau[i + p, j + q] == EAU and h[i + p, j + q] < EAU for p, q in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                for y in range(1 + int(rg.random() < .75) + int(rg.random() < .35)):
                    S.pts.append((x, EAU + 1 + y, z, I("sugar_cane")))
                S.pris.add((x, z)); occ[i, j] = 7
            elif eau[i, j] == EAU and h[i, j] < EAU and 1070 < x < 1100 and b > .9 and rg.random() < .22 and occ[i, j] == 0:
                S.pts.append((x, EAU + 1, z, I("lily_pad")))
    # ---------------------------------------------------------------- le sable monte contre les épaves et les pierres
    pied = {(x, z) for x, y, z, e in S.pts}
    for x, z in list(pied):
        if z < 656 or x < 1062:
            continue
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            p = (x + a, z + b)
            if p not in pied and S.libre(*p) and mat[p[1] + 2048, p[0] + 2048] in (5, 10) and n[p[1] + 2048, p[0] + 2048] < 3 and rg.random() < .55:
                n[p[1] + 2048, p[0] + 2048] = int(rg.integers(2, 6)); pied.add(p)
    for x, z in S.pris:
        if occ[z + 2048, x + 2048] in (0, 3):
            occ[z + 2048, x + 2048] = 7
    return S.pts, S.loot


def _loin(occ, codes):
    from scipy import ndimage as nd
    x0, z0, x1, z1 = F
    return nd.distance_transform_edt(~np.isin(occ[z0 + 2048:z1 + 2048, x0 + 2048:x1 + 2048], codes))
