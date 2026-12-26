"""Carrière : fosse à trois gradins creusée dans le plateau (banc de calcaire blanc), piste qui descend en tournant, concasseur sur le bord, bureaux près de la route, poudrière à l'écart."""
import math
import sys
from pathlib import Path

ILE = Path(__file__).resolve().parent.parent
for _p in (str(ILE), str(ILE / "batiments"), str(ILE / "routes"), str(ILE / "terrain")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

CX, CZ, A, B_ = 624.0, 531.0, 53.0, 37.0                               # fosse : centre et demi-axes
HAUT, GRADINS = 80, ((1.0, 75), (.80, 70), (.58, 65))                  # rayon relatif où commence chaque niveau
RAMPE = [(668, 572, 80), (677, 560, 80), (676, 546, 79)]              # du bord jusqu'à la fosse ; la suite tourne contre le front
for _k in range(0, 13):
    _a = math.radians(28 - 17.5 * _k)
    _r = .90 - .024 * _k
    RAMPE.append((CX + A * _r * math.cos(_a), CZ + B_ * _r * math.sin(_a), 79 - (_k + 1) * 14 / 13.0))
VOIES = [{"classe": "piste", "mat": "gravier", "points": [[629.9, 614.4], [631, 604], [634, 594], [643, 584], [656, 577], [668, 572]]}, {"classe": "piste", "points": [[687.5, 581.7], [680, 576], [668, 572]]},
         {"classe": "chemin", "points": [[634, 594], [620, 588], [604, 582], [588, 577], [574, 572]]}]
POSES = [["carriere_concasseur", 0, 640, 586, 0, {"route": 1}], ["carriere_bureau", 0, 598, 590, 3, {"route": 1}], ["carriere_poudriere", 0, 556, 562, 1, {"route": 1}]]
VUES = [["bord", 676, "+1.7", 566, 130, 12], ["fond", 607, "+1.7", 541, 290, -8], ["fronts", 640, "+1.7", 545, 150, -6], ["vue_haute", 690, "+30", 590, 125, 26], ["concasseur", 632, "+1.7", 604, 290, -10], ["criblage_cabine", 668.5, 95.6, 601.5, 336, 4], ["bureaux", 626, "+1.7", 606, 100, -2],
        ["carotheque", 610, 82.6, 598.5, 110, 6]]


def profil(X, Z):
    """Rayon relatif de la fosse en un point : ovale irrégulier, avec un éperon laissé au nord-ouest."""
    x, z = (X - CX) / A, (Z - CZ) / B_
    a = math.atan2(z, x)
    n = .055 * math.sin(3 * a + .6) + .04 * math.sin(5 * a + 2.1) + .03 * math.sin(9 * a) + .018 * math.sin(X * .31 + Z * .17)
    return math.hypot(x, z) + n


def amenager(T, poses):
    import numpy as np
    from _industrie import Dehors
    import matieres as M
    d = Dehors(T, 19)
    O = 2048
    ramp = d.ligne([(x, z) for x, z, _ in RAMPE], 1.0)
    cum, h, L = [0.0], [], 0.0
    for (xa, za, ya), (xb, zb, yb) in zip(RAMPE, RAMPE[1:]):
        L += math.hypot(xb - xa, zb - za)
        cum.append(L)
    hauteurs = [float(np.interp(i, cum, [y for _, _, y in RAMPE])) for i in range(len(ramp))]
    P = np.array([(x, z) for x, z, _, _ in ramp])
    creuse = {}
    for Z in range(int(CZ - B_ - 6), int(CZ + B_ + 8)):
        for X in range(int(CX - A - 7), int(CX + A + 9)):
            j, i = Z + O, X + O
            if T["occupe"][j, i] in (1, 2):
                continue
            r = profil(X, Z)
            t = None
            for lim, y in GRADINS:
                if r < lim:
                    t = float(y)
            if t is not None and t == 65:                             # fond : très légèrement bosselé, une flaque au plus bas
                t += .35 * math.sin(X * .23 + 1) * math.cos(Z * .19)
            q = np.hypot(P[:, 0] - X, P[:, 1] - Z)
            k = int(q.argmin())
            if q[k] <= 3.6:
                t = min(hauteurs[k], T["h"][j, i] + 1)
            elif q[k] <= 4.7 and t is not None and t < hauteurs[k] - .5 or q[k] <= 4.7 and t is None and hauteurs[k] < 79:
                t = t if t is not None and t < hauteurs[k] else t                                  # bord de la piste : rien
            if t is None:
                continue
            e = int(round(t * 8))
            if e // 8 >= T["h"][j, i] + 1 and q[k] > 3.6:
                continue
            T["h"][j, i], T["n"][j, i], T["eau"][j, i] = e // 8, e % 8, -99
            T["mat"][j, i] = 48 if q[k] <= 3.6 else M.GALETS
            T["occupe"][j, i] = 7
            creuse[X, Z] = e // 8
    # fronts de taille : couches de roche visibles, banc blanc exploité
    H = d.fenetre(560, 485, 690, 580, "h")
    couche = {80: "stone", 79: "stone", 78: "stone", 77: "andesite", 76: "andesite", 75: "stone", 74: "stone", 73: "calcite", 72: "calcite", 71: "calcite", 70: "stone", 69: "andesite", 68: "andesite", 67: "stone", 66: "stone", 65: "stone", 64: "stone"}
    for Z in range(486, 580):
        for X in range(561, 690):
            y = int(H[Z - 485, X - 560])
            bas = min(int(H[Z - 485 + b, X - 560 + a]) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            if y - bas >= 2 and bas < 79:
                for q in range(bas + 1, y + 1):
                    if q <= 78 or y < 79:
                        v = q + (1 if math.sin(X * .05 + Z * .04) > .3 else 0)
                        d.bloc(X, q, Z, couche.get(v, "stone"))
    # autour du concasseur : gravier et terre tassée par nappes, dalle au pied des bureaux
    fen = (630, 578, 700, 626)
    mat, occ, nap = d.fenetre(*fen), d.fenetre(*fen, "occupe"), d.nappes(*fen, 5.0)
    zz, xx = np.mgrid[fen[1]:fen[3] + 1, fen[0]:fen[2] + 1]
    pr = ((xx - 664) / 34.0) ** 4 + ((zz - 602) / 22.0) ** 4 + .16 * nap < 1
    mat[pr & (mat < 40) & np.isin(occ, (0, 3, 8, 9))] = M.GALETS
    d.socles([p for p in poses if p["nom"] == "carriere_bureau"], herbe=0, nus=())
    # garde-fou au bord, éboulis au pied des fronts, blocs, engins
    r = d.r
    for _ in range(46):
        a = r.random() * 6.283
        k = float(r.choice((.99, .79, .57))) - .03
        x, z = int(CX + A * k * math.cos(a)), int(CZ + B_ * k * math.sin(a))
        if (x, z) in creuse and d.libre(x, z):
            d.tas(x, z, 1.2 + 1.6 * r.random(), 1.0 + r.random(), ("stone", "calcite", "andesite")[int(r.integers(3))])
    for x, z, t, f in ((612, 534, "l:vehicules_tracteur_2_jaune", "s"), (636, 526, "l:vehicules_tracteur_3_orange", "o"), (620, 545, "l:vehicules_camion_citerne_orange", "e"), (606, 524, "l:t4_caisse_explosifs", "s"), (648, 536, "l:t2_caisse_outils", "s"), (598, 538, "wagonnet_renverse", "s"),
                       (628, 516, "l:t5_caisse_pieces_blinde", "s"), (640, 548, "touret_cable", "s"), (600, 528, "l:t4_sac_a_dos", "e"), (632, 598, "=d:barrage_routier", "s"), (624, 606, "=u:panneau_radiation" if False else "=d:panneau_danger", "s"), (690, 592, "=d:tas_fer[taille=grand]", "s"),
                       (634, 580, "l:t1_poubelle_metal", "s"), (620, 612, "l:vehicules_pick_up", "s"), (662, 520, "l:t3_sac_carabine", "o"), (580, 566, "l:t4_bobine_cable", "s")):
        d.pres(x, z, t, f, 5, pente=1)
    d.cloture([(566, 552), (562, 530), (570, 506), (590, 492), (618, 487), (650, 489), (674, 500), (686, 520), (687, 545)], trous=[(562, 530, 4), (650, 489, 3)], haut=None, casse=.18)
    d.lampadaires([(631, 612), (634, 594), (656, 577)], 20, 6, 5, .4)
    return d.rendre()
