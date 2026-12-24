"""Aides communes de Marbois et de Belcourt : hauteur des planchers face à la rue, bords de cour irréguliers, bosquets."""
import random

import numpy as np
from scipy import ndimage as nd

import _urbain as U


def hauteurs(v, pente=.38, bas=.45, haut=.9):
    """Donne à chaque maison un plancher accordé à SA rue : au ras du trottoir quand elle le touche, puis au plus `pente` bloc de montée ou de descente par bloc de recul.
    Les annexes suivent le terrain, sans s'écarter de plus de 2 blocs du plancher de leur maison. Une hauteur déjà imposée est gardée."""
    voie = np.isin(v.zv, (1, 2, 3))
    d, (jj, ii) = nd.distance_transform_edt(~voie, return_indices=True)
    for b in v.b:
        if b["opts"].get("y") is not None:
            continue
        f = U.fiche(b["nom"], b["graine"], b["q"], {k: o for k, o in b["opts"].items() if k not in ("chevauche", "route", "y")})
        if f.sol:
            continue
        i, j = b["x"] - v.x0, b["z"] - v.z0
        sol = v.sol[max(0, j):j + b["p"], max(0, i):i + b["l"]]
        m = float(np.median(sol))
        if b.get("parent") is not None:
            p = v.b[b["parent"]]
            y = min(max(m, p["_marche"] - 2.0), p["_marche"] + 2.0)
        else:
            e = [q for q in f.entrees if q[3]] or f.entrees or [(b["l"] // 2, b["p"] // 2, "south", True)]
            l = []
            for x, z, face, _ in e:
                a, c = min(v.H - 1, max(0, j + int(z))), min(v.W - 1, max(0, i + int(x)))
                k = float(d[a, c])
                if k < 40:
                    l.append((k, float(v.top[jj[a, c], ii[a, c]])))
            if not l:
                y = m
            else:
                k, r = min(l)
                k = max(0.0, k - 1)
                y = min(max(m, r - bas - pente * k), r + haut + pente * k) if k > 1.5 else r
        b["_marche"] = float(np.floor(y + .3))
        b["opts"]["y"] = int(np.floor(y + .3)) - 1


def adoucir(v, codes=("terre",), portee=5, graine=3):
    """Bords irréguliers aux cours de terre (jamais un rectangle net) : l'herbe y rentre par langues."""
    b = nd.gaussian_filter(np.random.default_rng(graine).normal(size=(v.H, v.W)), 1.6)
    b /= b.std()
    s = v.des.sol
    m = np.isin(s, [U.SOL[k] for k in codes])
    d = nd.distance_transform_edt(m | (v.zv > 0) | (v.pris > 0))
    s[m & (d + b * portee * .45 < portee * .62)] = U.SOL["pelouse"]


def bosquets(v, J, famille, pas=9, seuil=.1, graine=5, marge=6, taille=(4.2, 1.6), mer=6, zmin=-9999):
    """Petits bois entre les maisons : là où il n'y a ni parcelle, ni rue, ni place, par taches (jamais plus d'un arbre tous les `pas` blocs). famille : [(nom, part)]."""
    b = nd.gaussian_filter(np.random.default_rng(graine).normal(size=(v.H, v.W)), 13)
    b /= b.std()
    zz, xx = np.mgrid[0:v.H, 0:v.W]
    dedans = (np.hypot(xx + v.x0 - v.zone["x"], zz + v.z0 - v.zone["z"]) < v.zone["r"] + 24) & (zz + v.z0 > zmin)
    libre = (v.lot == 0) & (v.zv == 0) & (v.D > 4) & (v.noneau > mer) & (v.reserve == 0) & v.des.libre & dedans & (b > seuil) & (nd.distance_transform_edt(v.pris == 0) > marge)
    a = random.Random(graine)
    fam = [f for f, n in famille for _ in range(n)]
    l = [(int(j), int(i)) for j, i in np.argwhere(libre)]
    a.shuffle(l)
    pris, n = {}, 0
    F = U.formes()
    for j, i in l:
        c = (j // pas, i // pas)
        if any((j - p) ** 2 + (i - q) ** 2 < pas * pas for dj in (-1, 0, 1) for di in (-1, 0, 1) for p, q in pris.get((c[0] + dj, c[1] + di), ())):
            continue
        f = a.choice(fam)
        k = min(len(F[f]) - 2, max(1, int(a.gauss(taille[0] + taille[1] * min(2, b[j, i]), 1.6))))
        if J.arbre(v, i + v.x0, j + v.z0, f, k, 5):
            pris.setdefault(c, []).append((j, i))
            n += 1
    return n


# ------------------------------------------------------------------------------------------------ une allée jusqu'à chaque porte
SOLS_ALLEE = ("gravier", "dalles", "paves", "beton", "asphalte", "planches", "pave_rond", "pierre", "dalle_sable")


def allees(v, mats=("gravier", "dalles", "gravier"), styles=None, portee=70, graine=4):
    """Trace un chemin de deux cases de large entre chaque porte principale et la rue la plus proche, là où il n'y en a pas encore ; il contourne maisons, arbres et meubles, et ouvre les clôtures."""
    import heapq
    al, n = random.Random(graine), 0
    dur = np.isin(v.des.sol, [U.SOL[k] for k in SOLS_ALLEE])
    voie = np.isin(v.zv, (1, 2, 3, 7))
    engin = np.zeros((v.H, v.W), bool)                                   # voitures : on les contourne ; le reste (fleurs, arbre, banc) s'enlève
    for e in v.des.obj:
        if e[0] in ("voiture", "passerelle"):
            a, c = int(e[2]) - v.z0, int(e[1]) - v.x0
            engin[max(0, a - 3):a + 4, max(0, c - 3):c + 4] = True
    oter = set()
    for b in v.b:
        if b.get("parent") is not None or (styles and b["style"] not in styles):
            continue
        f = U.fiche(b["nom"], b["graine"], b["q"], {k: o for k, o in b["opts"].items() if k not in ("chevauche", "route", "y")})
        mat = al.choice(mats)
        for ex, ez, face, pr in f.entrees:
            if not pr:
                continue
            dx, dz = {"south": (0, 1), "north": (0, -1), "west": (-1, 0), "east": (1, 0)}[face]
            x, z = b["x"] - v.x0 + int(ex), b["z"] - v.z0 + int(ez)
            k = 0
            while 0 <= x < v.W and 0 <= z < v.H and v.pris[z, x] == b["n"] + 1 and k < 12:
                x, z, k = x + dx, z + dz, k + 1
            if not (2 <= x < v.W - 2 and 2 <= z < v.H - 2) or voie[z, x]:
                continue
            vu, tas, but, d0 = {(z, x): None}, [(0.0, z, x, dz, dx)], None, {(z, x): 0.0}
            while tas:
                c, j, i, pj, pi = heapq.heappop(tas)
                if voie[j, i]:
                    but = (j, i)
                    break
                if c > d0.get((j, i), 1e9) or c > portee * 2:
                    continue
                for a, e in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    p, q = j + a, i + e
                    if not (1 <= p < v.H - 1 and 1 <= q < v.W - 1) or (v.pris[p, q] and not voie[p, q]) or v.eau[p, q] or v.zv[p, q] == 5:
                        continue
                    if engin[p, q] and not dur[p, q] and not voie[p, q]:
                        continue
                    w = c + (0.35 if dur[p, q] else 1.0) + (3.0 if not v.des.libre[p, q] and not dur[p, q] and not voie[p, q] else 0.0) + (0.0 if (a, e) == (pj, pi) else 1.6) + (0.8 if v.des.cloture[p, q] else 0) + 1.2 * max(0.0, abs(float(v.sol[p, q] - v.sol[j, i])) - .3)
                    if w < d0.get((p, q), 1e9):
                        d0[p, q] = w
                        vu[p, q] = (j, i)
                        heapq.heappush(tas, (w, p, q, a, e))
            if but is None:
                continue
            c, l = but, []
            while c is not None:
                l.append(c)
                c = vu[c]
            if sum(not dur[j, i] and not voie[j, i] for j, i in l) < 2:
                continue
            for k, (j, i) in enumerate(l):
                s, t = l[min(k + 1, len(l) - 1)], l[max(k - 1, 0)]
                lat = (0, 1) if abs(s[0] - t[0]) >= abs(s[1] - t[1]) else (1, 0)
                for p, q in ((j, i), (j + lat[0], i + lat[1])):
                    if voie[p, q] or v.pris[p, q] or v.eau[p, q] or (engin[p, q] and not dur[p, q]):
                        continue
                    if not v.des.libre[p, q] and not dur[p, q]:
                        oter.add((q + v.x0, p + v.z0))
                    if not dur[p, q]:
                        v.des.sol[p, q] = U.SOL[mat]
                    v.des.cloture[p, q] = 0
                    v.des.libre[p, q] = False
            n += 1
    v.des.obj = [e for e in v.des.obj if (int(e[1]), int(e[2])) not in oter or e[0] == "sol"]
    return n
