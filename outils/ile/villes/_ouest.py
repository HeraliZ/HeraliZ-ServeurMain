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
