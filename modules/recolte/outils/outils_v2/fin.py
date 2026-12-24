#!/usr/bin/env python3
"""Modèles détaillés des outils (milliers de facettes, en millimètres), tirés des mêmes formes que ceux du jeu : sans Blender ici,
seulement des points, des faces, des coordonnées de matière (mm) et des masques par point."""
import math

import numpy as np

import formes as F

MM = 1000.0


class Maille:
    """Points (mm), faces, uv de matière (mm), masques {nom: valeurs par point}, matière."""

    def __init__(self, v, f, uv, matiere, **masques):
        self.v, self.f, self.uv, self.matiere, self.masques = np.asarray(v, float), np.asarray(f, int), np.asarray(uv, float), matiere, masques


def grille(P, uv, matiere, ferme=True, **masques):
    """Grille de points P[i][j] (j fait le tour ; ferme : le dernier rejoint le premier, déjà doublé dans P)."""
    n, m = P.shape[:2]
    i, j = np.meshgrid(np.arange(n - 1), np.arange(m - 1), indexing="ij")
    a = i * m + j
    f = np.stack([a, a + m, a + m + 1, a + 1], -1).reshape(-1, 4)
    return Maille(P.reshape(-1, 3) * MM, f, uv.reshape(-1, 2) * MM, matiere, **{k: np.broadcast_to(v, (n, m)).reshape(-1) for k, v in masques.items()})


def bruit1(x, graine):
    """Bruit doux à une dimension (somme de sinus décalés)."""
    r = np.random.default_rng(graine)
    s = 0.0
    for k in range(5):
        s = s + np.sin(np.asarray(x) * (0.7 + 1.1 * k) + r.uniform(0, 6.28)) / (1 + k)
    return s / 1.8


def tube(m, y0, y1, matiere, dr=None, pas=0.0012, n=96, masques=None, bouts=(0.0, 0.0), dephase=0.0):
    """Peau d'un manche de y0 à y1, grossie de dr(y, a, tour) ; bouts : rayon des chanfreins (m) en bas et en haut, fermés."""
    ys = np.linspace(y0, y1, max(8, int((y1 - y0) / pas)))
    anneaux, ra = [], []
    b0, b1 = bouts
    if b0:
        # du bord du bouchon vers la peau
        anneaux = sorted(y0 + b0 * (1 - math.sin(q)) for q in np.linspace(0, math.pi / 2, 7)[:-1])
        ra = [-b0 * (1 - math.sin(math.acos(max(0.0, min(1.0, 1 - (y - y0) / b0))))) for y in anneaux]
        ys = ys[ys > y0 + b0]
    if b1:
        ys = ys[ys < y1 - b1]
    Y = list(anneaux) + list(ys)
    R = list(ra) + [0.0] * len(ys)
    if b1:
        for y in np.linspace(y1 - b1, y1, 7):
            Y.append(y)
            R.append(-b1 * (1 - math.sin(math.acos(max(0.0, min(1.0, 1 - (y1 - y) / b1))))))
    Y, R = np.array(Y), np.array(R)
    a = 2 * math.pi * np.arange(n + 1) / n + dephase
    A, YY = np.meshgrid(a, Y)
    d = R[:, None] + (np.zeros_like(YY) if dr is None else dr(YY, A))
    P = np.stack([m.point(YY[:, j], A[:, j], d[:, j]) for j in range(n + 1)], 1)
    tour = float(np.mean([m.tour(y) for y in Y]))
    uv = np.stack([YY, (A - dephase) / (2 * math.pi) * tour], -1)
    mq = {k: f(YY, A) for k, f in (masques or {}).items()}
    out = [grille(P, uv, matiere, **mq)]
    for (b, i, s) in ((b0, 0, -1), (b1, len(Y) - 1, 1)):
        if b:
            out.append(couvercle(P[i, :-1], s, "bout:" + matiere))
    return out


def couvercle(anneau, sens, matiere, gonfle=0.0):
    """Bouchon rond : anneaux de plus en plus petits vers le centre."""
    c = anneau.mean(0)
    n = len(anneau)
    r = np.linspace(1, 0.02, 14)
    P = c + (anneau[None] - c) * r[:, None, None]
    P[..., 1] += sens * gonfle * (1 - r[:, None] ** 2)
    P = np.concatenate([P, P[:, :1]], 1)
    uv = np.stack([P[..., 0], P[..., 2]], -1)
    return grille(P, uv, matiere)


def ruban(m, y0, y1, epaisseur, pas, matiere, force=0.0011, graine=1, irregulier=0.0, sens=1.0, arrondi=False, retour=0.35):
    """Bande enroulée en spirale : chaque tour recouvre le bord du précédent. force : hauteur du ressaut (m). arrondi : corde ronde."""
    rng = np.random.default_rng(graine)
    dec = rng.uniform(-1, 1, 64) * irregulier

    def phase(y, a):
        tours = (y - y0) / pas + sens * a / (2 * math.pi)
        if irregulier:
            k = np.floor(tours).astype(int) % 63
            f = tours - np.floor(tours)
            tours = tours + (dec[k] * (1 - f) + dec[k + 1] * f) + 0.12 * irregulier * np.sin(3 * a + 1.7 * tours)
        return tours - np.floor(tours), np.floor(tours)

    def bords(y):
        return np.minimum(1.0, np.maximum(0.0, np.minimum(y - y0, y1 - y)) / 0.0016) ** 0.5

    def dr(y, a):
        s, _ = phase(y, a)
        if arrondi:
            h = np.sqrt(np.maximum(0.0, 1 - (2 * s - 1) ** 2)) * force
        else:
            h = force * (0.25 + 0.75 * s) * np.clip((1 - s) / 0.05, 0, 1) + 0.35 * force * np.exp(-((s - 0.5) / 0.3) ** 2)
        return (epaisseur - force * 0.75 + h) * bords(y) - 0.0006 * (1 - bords(y))

    def bord(y, a):
        s, _ = phase(y, a)
        return np.exp(-(1 - s) / 0.055)

    def dessous(y, a):
        s, _ = phase(y, a)
        return np.exp(-s / 0.07)

    def numero(y, a):
        return phase(y, a)[1]

    def travers(y, a):
        return phase(y, a)[0]
    return tube(m, y0, y1, matiere, dr, pas=0.0007, n=128, masques={"bord": bord, "dessous": dessous, "tour": numero, "travers": travers})


# ------------------------------------------------------------------------------------------------------------ tête de hache

def lame(L, matiere, sb, pas=0.0011):
    """Peau de la tête de hache. sb : station où commence l'affûtage. Masques : affute (0 forge, 1 meulé), fil (près du tranchant)."""
    smax = L.s[-1]
    s = np.concatenate([np.linspace(0, 0.35, 10)[:-1], np.linspace(0.35, sb, 90)[:-1], sb + np.array([-0.012, -0.006, 0.0, 0.006, 0.012]), np.linspace(sb, smax, 46)[2:]])
    s = np.unique(np.clip(s, 0, smax))
    nc, nj, nd = 7, 90, 14
    P, uv, aff, fil, chant, art = [], [], [], [], [], []
    epb = float(L.ep(sb))
    for q in s:
        H = L.longueur(q)
        e = float(L.ep(q)) if q <= sb else epb * (1 - ((q - sb) / (smax - sb))) ** 0.92
        r = min(float(L.ar(q)), 0.92 * e) if q < smax else 0.0
        r = max(r, 0.0)
        ar = r / max(H, 1e-6)
        th = np.linspace(0, math.pi / 2, nc)
        # du milieu du dessus vers +z, joue, dessous, puis -z
        t = np.concatenate([np.zeros(nd), ar * (1 - np.cos(th)), np.linspace(ar, 1 - ar, nj)[1:-1], 1 - ar * (1 - np.cos(th[::-1])), np.ones(nd)])
        z = np.concatenate([np.linspace(0, e - r, nd), e - r + r * np.sin(th), np.full(nj - 2, e), e - r + r * np.sin(th[::-1]), np.linspace(e - r, 0, nd)])
        # joues un peu bombées
        z = z * (1 + 0.05 * np.sin(np.pi * np.clip(t, 0, 1)) ** 2 * (q < sb))
        t = np.concatenate([t, t[::-1][1:]])
        z = np.concatenate([z, -z[::-1][1:]])
        p = L.plan(q, t)
        P.append(np.concatenate([p, z[:, None]], 1))
        uv.append(np.stack([p[:, 0], p[:, 1] + z * 1.0], 1))
        aff.append(np.full(len(t), 0.0 if q < sb else 1.0) * ((t > 1e-6) & (t < 1 - 1e-6) | (q > sb + 0.3)))
        fil.append(np.full(len(t), max(0.0, (q - sb) / (smax - sb))))
        chant.append(np.minimum(t, 1 - t) * H * MM)
        # distance à l'arête cassée la plus proche (mm), sur la joue comme sur le dessus
        arc_ = r * math.pi / 4
        tt = np.minimum(t, 1 - t) * H
        ang = np.arccos(np.clip(1 - tt / max(r, 1e-9), -1, 1))
        da = np.where(tt < 1e-9, (e - r) - np.abs(z) + arc_, np.where(tt < r, np.abs(ang - math.pi / 4) * r, tt - r + arc_))
        art.append(np.exp(-(np.maximum(da, 0) * MM / 1.15) ** 2))
    P = np.array(P)
    g = grille(P, np.array(uv), matiere, affute=np.array(aff), fil=np.array(fil), chant=np.array(chant), arete=np.array(art))
    # nuque : anneaux vers le centre
    r = np.linspace(1, 0.03, 16)
    c = P[0, :-1].mean(0)
    N = c + (P[0][None] - c) * r[:, None, None]
    N[..., 0] -= 0.0009 * (1 - r[:, None] ** 2)
    bn = 0.8 * np.exp(-((1 - r[:, None]) * 14.0 / 1.0) ** 2) * np.ones(N.shape[:2])
    return [g, grille(N, np.stack([N[..., 2], N[..., 1]], -1), matiere, affute=np.zeros(N.shape[:2]), fil=np.zeros(N.shape[:2]), chant=np.full(N.shape[:2], 9.0), arete=bn)]


# ------------------------------------------------------------------------------------------------------------ bras de pioche

def bras(B, k0, matiere, poli=(0.72, 0.86), pas=0.0011, lg=0.29, plat=False):
    """Peau d'un bras de pioche. poli : entre ces deux places (k), l'acier forgé devient acier poli par l'usage."""
    ks = np.concatenate([np.linspace(k0, 0.97, int(lg / pas)), np.linspace(0.97, 1.0, 12)[1:]])
    nc, nl = 7, 22
    P, uv, aff, fil, chant, art = [], [], [], [], [], []
    s = 0.0
    prec = None
    for k in ks:
        t, n = B.repere(k)
        c = np.asarray(B.c(k))
        h, d = float(B.h(k)), float(B.d(k))
        r = max(min(float(B.a(k)) * 1.05, 0.9 * h, 0.9 * d), 1e-5)
        th = np.linspace(0, math.pi / 2, nc)
        u = np.concatenate([np.full(nl, h), h - r + r * np.cos(th), np.linspace(h - r, -(h - r), nl)[1:-1], -(h - r) - r * np.sin(th), np.full(nl, -h)])
        z = np.concatenate([np.linspace(0, d - r, nl), d - r + r * np.sin(th), np.full(nl - 2, d), d - r + r * np.cos(th), np.linspace(d - r, 0, nl)])
        u, z = np.concatenate([u, u[::-1][1:]]), np.concatenate([z, -z[::-1][1:]])
        P.append(np.stack([c[0] + n[0] * u, c[1] + n[1] * u, z], 1))
        s += 0 if prec is None else float(np.linalg.norm(c - prec))
        prec = c
        uv.append(np.stack([np.full(len(u), s), u + z], 1))
        a = np.clip((k - poli[0]) / (poli[1] - poli[0]), 0, 1)
        aff.append(np.full(len(u), a))
        fil.append(np.full(len(u), np.clip((k - 0.9) / 0.1, 0, 1)))
        chant.append(np.full(len(u), 9.0))
        arc_ = r * math.pi / 4
        ang = np.arcsin(np.clip((np.abs(z) - (d - r)) / r, 0, 1))
        da = np.where(np.abs(u) > h - 1e-7, (d - r) - np.abs(z) + arc_, np.where(np.abs(z) > d - 1e-7, (h - r) - np.abs(u) + arc_, np.abs(ang - math.pi / 4) * r))
        art.append(np.exp(-(np.maximum(da, 0) * MM / 1.15) ** 2) * (1 - 0.6 * a))
    return [grille(np.array(P), np.array(uv), matiere, affute=np.array(aff), fil=np.array(fil), chant=np.array(chant), arete=np.array(art))]


def douille(D, y0, y1, matiere, trou=None):
    """Peau de la douille ; couronnes du haut et du bas pleines (le manche passe au travers)."""
    ys = np.linspace(y0, y1, 90)
    n = 128
    a = 2 * math.pi * np.arange(n + 1) / n
    P = np.stack([D.point(np.full(n + 1, y), a) for y in ys])
    A, YY = np.meshgrid(a, ys)
    R = float(max(D.rx(y0), D.rz(y0)))
    uv = np.stack([YY, A * R], -1)
    z = np.zeros(P.shape[:2])
    coin = np.abs(((A / (math.pi / 2)) % 1.0) - 0.5) * (math.pi / 2) * R * MM
    bord = np.minimum(YY - y0, y1 - YY) * MM
    art = np.maximum(0.70 * np.exp(-(coin / 1.5) ** 2), np.exp(-((bord - 1.2) / 1.1) ** 2))
    out = [grille(P, uv, matiere, affute=z, fil=z, chant=z + 9, arete=art)]
    for i in (0, -1):
        c = P[i, :-1].mean(0)
        r = np.linspace(1, 0.05, 14)
        Q = c + (P[i][None] - c) * r[:, None, None]
        z2 = np.zeros(Q.shape[:2])
        out.append(grille(Q, np.stack([Q[..., 0], Q[..., 2]], -1), matiere, affute=z2, fil=z2, chant=z2 + 9, arete=0.8 * np.exp(-((1 - r[:, None]) * 24.0 / 1.1) ** 2) * np.ones(Q.shape[:2])))
    return out


def boite(a, b, matiere, r=0.0004, tourne=None, centre=None):
    """Petit pavé aux arêtes cassées (coin, tête de clou plate...)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    c, t = (a + b) / 2, (b - a) / 2
    v, f, uv = [], [], []
    for ax in range(3):
        for s in (-1, 1):
            u, w = [i for i in range(3) if i != ax]
            base = len(v)
            for (pu, pw) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                p = np.zeros(3)
                p[ax] = s * t[ax]
                p[u], p[w] = pu * (t[u] - r), pw * (t[w] - r)
                v.append(c + p)
                uv.append((p[u], p[w]))
            f.append([base, base + 1, base + 2, base + 3])
    v = np.array(v)
    # arêtes et coins cassés : enveloppe simple
    from itertools import product
    idx = {}
    k = 0
    for ax in range(3):
        for s in (-1, 1):
            u, w = [i for i in range(3) if i != ax]
            for (pu, pw) in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                sg = [0, 0, 0]
                sg[ax], sg[u], sg[w] = s, pu, pw
                idx[(tuple(sg), ax)] = k
                k += 1
    for (i, j) in ((0, 1), (0, 2), (1, 2)):
        o = 3 - i - j
        for si, sj in product((-1, 1), repeat=2):
            q = []
            for ax, so in ((i, -1), (i, 1), (j, 1), (j, -1)):
                sg = [0, 0, 0]
                sg[i], sg[j], sg[o] = si, sj, so
                q.append(idx[(tuple(sg), ax)])
            f.append(q)
    for sg in product((-1, 1), repeat=3):
        q = [idx[(sg, ax)] for ax in range(3)]
        f.append([q[0], q[1], q[2], q[2]])
    return Maille(v * MM, f, np.array(uv) * MM, matiere)


def dome(centre, normale, r, h, matiere, n=28):
    """Tête de rivet bombée."""
    normale = F.norme(normale)
    u = F.norme(np.cross(normale, (0.3, 1, 0.2)))
    w = np.cross(normale, u)
    t = np.linspace(0, 1, 12)
    a = 2 * math.pi * np.arange(n + 1) / n
    P = np.zeros((len(t), n + 1, 3))
    for i, q in enumerate(t):
        ang = q * math.pi / 2
        P[i] = np.asarray(centre) + normale * h * math.sin(ang) + (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w) * r * max(math.cos(ang), 1e-3)
    return grille(P, np.stack([P[..., 0], P[..., 1]], -1), matiere, affute=np.zeros(P.shape[:2]), fil=np.zeros(P.shape[:2]), chant=np.full(P.shape[:2], 9.0), arete=np.zeros(P.shape[:2]))
