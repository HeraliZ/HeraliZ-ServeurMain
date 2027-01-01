"""Vérifie les maquettes des bases : bon nombre de places, toutes atteintes à pied depuis la porte, meubles adossés, enveloppe fermée, pas de passage d'un seul bloc
hors des portes, tout tient dans les 31 x 31, contours fermés et hauts d'au moins trois blocs.

    python maquettes/bases_1jan/outils/verifier.py        0 problème exigé"""
import sys
from collections import Counter, deque

import numpy as np

from bases import *  # noqa: F401,F403
from bases import B, CONT, COTE, DEPENDANCES, FACADE, MAISONS, MARGE, MOD, VEC, VOULU, batir, terrain

VOLET = "heraliz_decors:conteneur_paroi_gris"                         # le volet du garage : une porte


def fermes(a):
    """Cases qui arrêtent un joueur sans discussion : blocs entiers, vitres, barreaux, grillages, portes. Dalles, marches et meubles ne comptent pas."""
    f = np.zeros(len(B.NOMS), bool)
    for i in np.unique(a):
        if i > 1:
            n = B.base(int(i))
            f[i] = B.DEFS[n]["plein"] or "hinge" in B.DEFS[n]["p"] or any(k in n for k in ("glass_pane", "iron_bars", "grillage", "universal_machine_part", "_door"))
    return f[a]


def inonder(ferme, depart):
    vu, f = np.zeros(ferme.shape, bool), deque()
    for p in depart:
        if not ferme[p]:
            vu[p] = True
            f.append(p)
    while f:
        p = f.popleft()
        for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)):
            q = tuple(p[k] + d[k] for k in range(3))
            if all(0 <= q[k] < ferme.shape[k] for k in range(3)) and not ferme[q] and not vu[q]:
                vu[q] = True
                f.append(q)
    return vu


def batiment(nom):
    d = []
    n = Counter(q["type"] for q in {**MAISONS, **DEPENDANCES}[nom]().places)
    if dict(n) != VOULU[nom]:
        d.append("places : %s au lieu de %s" % (dict(n), VOULU[nom]))
    dur = B.DEFS[VOLET]["dur"]
    B.DEFS[VOLET]["dur"] = False
    v = batir(nom)
    d += v.avis
    v.controler(False)
    B.DEFS[VOLET]["dur"] = dur
    vu, c = v.vu, v.cave
    prises = Counter((x, z, q["y"] + k) for q in v.places for x, z in q["cases"] for k in range(q["h"]))
    if max(prises.values()) > 1:
        d.append("deux places se chevauchent")
    plein = lambda x, y, z: B.DEFS[B.base(v.lire(x, y, z))]["plein"] if v.lire(x, y, z) > 1 else False
    for q in v.places:
        dx, dz = VEC[q["face"]]
        devant = [(x + dx, z + dz) for x, z in q["cases"] if (x + dx, z + dz) not in q["cases"]]
        if not any(vu[q["y"] + c, z, x] for x, z in devant):
            d.append("%s en %s : hors d'atteinte" % (q["type"], q["min"]))
        dos = [(x - dx, z - dz) for x, z in q["cases"] if (x - dx, z - dz) not in q["cases"]]
        if q["type"] != "vehicule" and not all(plein(x, q["y"], z) for x, z in dos):
            d.append("%s en %s : pas adossé à un mur" % (q["type"], q["min"]))
        if any((x, y, z) in v.fenetres for x, z in dos for y in range(q["y"], q["y"] + q["h"])):
            d.append("%s en %s : devant une fenêtre" % (q["type"], q["min"]))
        # devant une porte ?
        for x, z in q["cases"]:
            for a, b in VEC.values():
                e = v.lire(x + a, q["y"], z + b)
                if e > 1 and "hinge" in B.DEFS[B.base(e)]["p"]:
                    f = B.NOMS[e].split("facing=")[1].split(",")[0]
                    if VEC[f] in ((a, b), (-a, -b)):
                        d.append("%s en %s : devant une porte" % (q["type"], q["min"]))
    x, y, z, f = v.boitier_en
    if not vu[1 + c, z, x]:
        d.append("boîtier hors d'atteinte")
    if not plein(x, y, z - 1):
        d.append("boîtier sans mur derrière lui")
    # enveloppe
    F = fermes(v.a)
    bord = [(yy, zz, xx) for yy in range(c, F.shape[0]) for zz in range(F.shape[1]) for xx in range(F.shape[2]) if zz in (0, F.shape[1] - 1) or xx in (0, F.shape[2] - 1) or yy == F.shape[0] - 1]
    dehors = inonder(F, bord)
    dedans = vu.copy()
    dedans[:, [0, -1], :] = dedans[:, :, [0, -1]] = False
    if (dehors & dedans & ~F).any():
        d.append("enveloppe ouverte : %s" % np.argwhere(dehors & dedans & ~F)[:3].tolist())
    # passages : hors des portes, un joueur a partout deux blocs de large
    etroit = 0
    for yy, zz, xx in np.argwhere(dedans & ~F):
        s = [vu[yy, zz + a:zz + a + 2, xx + b:xx + b + 2] for a in (-1, 0) for b in (-1, 0)]
        if not any(k.all() for k in s) and (v.a[yy, zz, xx] < 2):
            etroit += 1
    t = Counter(q["type"] for q in v.places)
    print("%-9s %2d x %2d murs, %-62s sol atteint : %3d cases, recoins d'un bloc : %d, %s" % (nom, v.larg, v.prof, ", ".join("%d %s" % (k, a) for a, k in t.items()), int((dedans & ~F).sum()), etroit,
                                                                                      "aucun défaut" if not d else "; ".join(map(str, d))))
    return d


def lieu(etat):
    d = []
    t = terrain(etat, arbres=False)
    d += t.avis
    a, b = MARGE, MARGE + COTE - 1
    F = fermes(t.a)
    for x, z in [(x, z) for x in range(a, b + 1) for z in (a, b)] + [(x, z) for z in range(a, b + 1) for x in (a, b)]:
        for y in (1, 2, 3):
            if not F[y + t.cave, z, x]:
                d.append("trou dans le contour en %s" % ((x, y, z),))
    hors = np.ones(F.shape[1:], bool)
    hors[a:b + 1, a:b + 1] = False
    g = t.a[t.cave + 1:].copy()
    g[:, ~hors] = 0
    noms = {B.base(int(i)) for i in np.unique(g) if i > 1} - {MOD + "boitier_plein"}
    if noms:
        d.append("dépasse du terrain : %s" % noms)
    print("état %d : contour fermé sur %d blocs de tour, %s" % (etat, 4 * COTE - 4, "aucun défaut" if not d else d[:4]))
    return d


if __name__ == "__main__":
    n = sum(len(batiment(k)) for k in VOULU) + sum(len(lieu(k)) for k in (1, 2, 3))
    print("%d problème(s)" % n)
    sys.exit(n > 0)
