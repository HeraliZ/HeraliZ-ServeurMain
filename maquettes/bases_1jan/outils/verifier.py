"""Vérifie les maquettes des bases : bon nombre de places, toutes atteintes à pied depuis la porte, meubles adossés, enveloppe fermée, pas de passage d'un seul bloc
hors des portes, tout tient dans les 31 x 31, contours fermés et hauts d'au moins trois blocs, toits plats sans une marche, décor et alarmes accessibles ou visibles,
une voiture de 4,8 x 2,7 entre dans le garage par le portail sans rien toucher, fichiers du jeu relus et identiques au dessin.

    python maquettes/bases_1jan/outils/verifier.py        0 problème exigé"""
import heapq
import math
import sys
from collections import Counter, deque

import numpy as np

from bases import *  # noqa: F401,F403
from bases import B, COTE, DEPENDANCES, DIM, MAISONS, MARGE, MOD, RACINE, VEC, VOULU, batir, emplacement, terrain



def fermes(a):
    """Cases qui arrêtent un joueur sans discussion : blocs entiers, vitres, barreaux, grillages, portes. Dalles, marches et meubles ne comptent pas."""
    f = np.zeros(len(B.NOMS), bool)
    for i in np.unique(a):
        if i > 1:
            n = B.base(int(i))
            f[i] = B.DEFS[n]["plein"] or "hinge" in B.DEFS[n]["p"] or any(k in n for k in ("glass_pane", "iron_bars", "grillage", "porte_garage"))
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
    v = batir(nom)
    d += v.avis
    v.controler(False)
    vu, c, vide = v.vu, v.cave, batir(nom, meubles=False, montre=False)
    plein = lambda x, y, z: B.DEFS[B.base(v.lire(x, y, z))]["plein"] if v.lire(x, y, z) > 1 else False  # noqa: E731
    for q in v.places:                                                 # aucun décor fixe sur une place : on la relit sans ses meubles
        for x, z in q["cases"]:
            if vide.lire(x, q["y"], z) > 1:
                d.append("%s en %s : place déjà occupée" % (q["type"], q["min"]))
    for x, y, z, f in v.alarmes + [v.boitier_en] + ([v.plan_interieur] if v.plan_interieur else []):
        if vide.lire(x, y, z) > 1:
            d.append("objet mural en %s : case prise par un décor" % ((x, y, z),))
        if not plein(x - VEC[f][0], y, z - VEC[f][1]):
            d.append("objet mural en %s : pas de mur derrière" % ((x, y, z),))
    for q in v.portes:                                                 # rien devant une porte, des deux côtés
        dx, dz = VEC[q["face"]]
        for k in range(q["taille"][0]):
            x, y, z = q["pos"]
            x, z = (x + k, z) if dz else (x, z + k)
            for s in (1, -1):
                e = v.lire(x + dx * s, y, z + dz * s)
                if e > 1 and B.DEFS[B.base(e)]["dur"] and "stairs" not in B.NOMS[e] and nom != "garage":
                    d.append("porte en %s : %s devant" % (q["pos"], B.base(e)))
    if v.reapparition and not vu[v.reapparition[1] + c, v.reapparition[2], v.reapparition[0]]:
        d.append("point de réapparition hors d'atteinte")
    # toits plats : aucun escalier ni dalle visible du dehors, hormis l'auvent droit au-dessus de la porte
    for y in range(3, v.h):
        for z in range(v.p):
            for x in range(v.l):
                n = B.NOMS[v.lire(x, y, z)] if v.lire(x, y, z) > 1 else ""
                dedans_ = 1 < x < v.larg and 1 < z < v.prof and any(v.lire(x, k, z) > 1 and B.DEFS[B.base(v.lire(x, k, z))]["plein"] for k in range(y + 1, v.h))
                if ("_stairs" in n or "_slab" in n) and not dedans_ and not (z > v.prof and y == 4):
                    d.append("marche de toit en %s" % ((x, y, z),))
    prises = Counter((x, z, q["y"] + k) for q in v.places for x, z in q["cases"] for k in range(q["h"]))
    if max(prises.values()) > 1:
        d.append("deux places se chevauchent")
    for q in v.places:
        dx, dz = VEC[q["face"]]
        devant = [(x + dx, z + dz) for x, z in q["cases"] if (x + dx, z + dz) not in q["cases"]]
        if not any(vu[q["y"] + c, z, x] for x, z in devant):
            d.append("%s en %s : hors d'atteinte" % (q["type"], q["min"]))
        dos = [(x - dx, z - dz) for x, z in q["cases"] if (x - dx, z - dz) not in q["cases"]]
        if q["type"] not in ("vehicule", "trousse") and not all(plein(x, q["y"], z) for x, z in dos):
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
    for q in v.portes:                                                 # grand vantail fermé
        if q["bloc"].startswith("crac:"):
            x, y, z = q["pos"]
            F[c + y:c + y + q["taille"][1], z, x:x + q["taille"][0]] = True
    bord = [(yy, zz, xx) for yy in range(c, F.shape[0]) for zz in range(F.shape[1]) for xx in range(F.shape[2]) if zz in (0, F.shape[1] - 1) or xx in (0, F.shape[2] - 1) or yy == F.shape[0] - 1]
    dehors = inonder(F, bord)
    dedans = vu.copy()
    dedans[:, 0] = dedans[:, v.prof + 1:] = dedans[:, :, [0, -1]] = False
    if nom == "maison_3":
        dedans[:, 12:] = False                                         # l'entrée en retrait est dehors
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
    for x, z in [(x, z) for x in range(a, b + 1) for z in (a, b - 1)] + [(x, z) for z in range(a, b) for x in (a, b)]:
        if z == b - 1 and abs(x - a - COTE // 2) <= (1 if etat == 1 else 2):
            continue                                                   # le portail
        for y in (1, 2, 3):
            if not F[y + t.cave, z, x]:
                d.append("trou dans le contour en %s" % ((x, y, z),))
    hors = np.ones(F.shape[1:], bool)
    hors[a:b + 1, a:b + 1] = False
    g = t.a[t.cave + 1:].copy()
    g[:, ~hors] = 0
    noms = {B.base(int(i)) for i in np.unique(g) if i > 1} 
    if noms:
        d.append("dépasse du terrain : %s" % noms)
    print("état %d : contour fermé sur %d blocs de tour, %s" % (etat, 4 * COTE - 6, "aucun défaut" if not d else d[:4]))
    return d


# ------------------------------------------------------------------------------------------ la voiture
LONG, LARGE, EMPATTEMENT, BRAQUAGE = 4.8, 2.7, 2.9, math.radians(38)


def voiture(cote, etat=2):
    """Chemin d'une voiture de la route au garage : rectangle 4,8 x 2,7, marche avant et arrière, braquage de 38 degrés. Obstacles : toute case occupée de y 1 à 2 (boîtiers compris), et les deux vantaux ouverts."""
    import bases as M
    garde = dict(M.ETATS)
    c = {2: "contour_tole", 3: "contour_beton"}[etat]
    M.ETATS[9] = ("maison_%d" % etat, c, {cote: "garage"})
    t = terrain(9, arbres=False)
    M.ETATS.clear()
    M.ETATS.update(garde)
    (ox, _, oz), _ = emplacement("garage")[cote]
    g = t.a[t.cave + 1:t.cave + 3] > 1
    for k in np.unique(t.a):
        if k > 1 and (B.NOMS[k].startswith(MOD + "port") or "vehicules_" in B.NOMS[k]):
            g &= t.a[t.cave + 1:t.cave + 3] != k
    g = g.any(0)
    # la voiture garée occupe sa place dans le dessin : on la retire
    x0, x1, z0, z1 = ox + 2, ox + 9, oz + 3, oz + 8
    g[MARGE + z0:MARGE + z1, MARGE + x0:MARGE + x1] = False
    M_ = MARGE
    but = (M_ + ox + (6.5 if cote == "gauche" else 4.5), M_ + oz + 5.5)
    vx = [(M_ + 13, M_ + 13.25), (M_ + 17.75, M_ + 18)]                # vantaux ouverts vers la cour
    # carte fine (dix points par bloc), grossie de la forme de la voiture pour chacun des 72 angles : un contrôle = une lecture
    from scipy.signal import fftconvolve
    R = 10
    f = np.repeat(np.repeat(g, R, 0), R, 1)
    for p, q in vx:
        f[int((M_ + 26.9) * R):int((M_ + 29.6) * R), int(p * R):int(math.ceil(q * R))] = True
    f[(M_ + 39) * R:] = f[:(M_ + 14) * R] = True
    w = np.arange(-30, 31) / R
    X, Z = np.meshgrid(w, w)
    carte = []
    for k in range(72):
        ca, sa = math.cos(math.radians(5 * k)), math.sin(math.radians(5 * k))
        forme = (np.abs(X * ca + Z * sa) <= LONG / 2 - .02) & (np.abs(-X * sa + Z * ca) <= LARGE / 2 - .02)
        carte.append(fftconvolve(f.astype(np.float32), forme[::-1, ::-1].astype(np.float32), "same") > .5)

    def libre(x, z, a):
        u, w = int(round(x * R - .5)), int(round(z * R - .5))
        return 0 <= u < f.shape[1] and 0 <= w < f.shape[0] and not carte[round(math.degrees(a) / 5) % 72][w, u]
    dep = (M_ + 15.5, M_ + 35.5, -math.pi / 2)
    assert libre(*dep), "départ bloqué"
    cle = lambda e: (round(e[0] * 2.5), round(e[1] * 2.5), round(e[2] / math.radians(7.5)) % 48)  # noqa: E731
    tas, vus, pere = [(0, 0, 0, dep, 0)], {}, {}
    n = 0
    while tas:
        _, _, co, e, sens = heapq.heappop(tas)
        k = cle(e)
        if k in vus:
            continue
        vus[k] = co
        x, z, a = e
        if math.hypot(x - but[0], z - but[1]) < .45 and abs(math.sin(a)) < .09:
            l, m = [e], 0
            while k in pere:
                e, k2, s2 = pere[k]
                l.append(e)
                k = k2
            return l[::-1], co
        for s in (1, -1):
            for b in (-1, -.5, 0, .5, 1):
                xx, zz, aa, ok = x, z, a, True
                for _ in range(3):
                    # l'essieu arrière est à 1,45 derrière le centre
                    rx, rz = xx - EMPATTEMENT / 2 * math.cos(aa), zz - EMPATTEMENT / 2 * math.sin(aa)
                    rx, rz, aa = rx + s * .2 * math.cos(aa), rz + s * .2 * math.sin(aa), aa + s * .2 / EMPATTEMENT * math.tan(b * BRAQUAGE)
                    xx, zz = rx + EMPATTEMENT / 2 * math.cos(aa), rz + EMPATTEMENT / 2 * math.sin(aa)
                    if not libre(xx, zz, aa):
                        ok = False
                        break
                if not ok or cle((xx, zz, aa)) in vus:
                    continue
                q = co + .6 + (.3 if s < 0 else 0) + (2 if sens and s != sens else 0)
                kk = cle((xx, zz, aa))
                if kk not in pere or q < pere[kk][2]:
                    pere[kk] = (e, k, q)
                    n += 1
                    heapq.heappush(tas, (q + math.hypot(xx - but[0], zz - but[1]), n, q, (xx, zz, aa), s))
    return None, 0


def voitures():
    d = []
    for etat in (2, 3):
        for cote in ("gauche", "droite"):
            l, co = voiture(cote, etat)
            print("voiture, maison %d, garage à %s : %s" % (etat, cote, "passe, %.0f m de trajet" % (len(l) * .6) if l else "NE PASSE PAS"))
            d += [] if l else [cote]
    return d


if __name__ == "__main__":
    n = sum(len(batiment(k)) for k in VOULU) + sum(len(lieu(k)) for k in (1, 2, 3)) + len(voitures())
    sys.path.insert(0, str(RACINE / "modules/bases/outils/terrains"))
    import exporter
    n += exporter.verifier()
    print("%d problème(s)" % n)
    sys.exit(n > 0)
