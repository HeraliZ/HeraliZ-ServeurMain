#!/usr/bin/env python3
"""Pièces de lame communes : bandes de pavés qui suivent une courbe (dos, tranchant), prismes de manche, anneaux, disques."""
import math

import numpy as np
from PIL import Image, ImageDraw

import forme


def signe_tourne(u0, u1):
    return u0[0] * u1[1] - u0[1] * u1[0]


def fonction(v):
    return v if callable(v) else (lambda t, _v=v: _v)


def bande(F, os_, ref, bornes, dedans, d0, d1, e0, e1, zone, dens=1.0, ep=0.02, faces=None, cotes=(1, -1), joint=0.002,
          debut=0.0, fin=0.0):
    """Bande de plaques le long de la courbe « ref » (bord visible), des deux côtés de la lame.
    dedans : +1 si l'intérieur de la lame est à gauche de la courbe, -1 à droite. d0, d1 : distances à la courbe (d0 < d1) ;
    e0, e1 : demi-épaisseurs à ces distances (fonctions de l'abscisse) : la plaque penche entre les deux.
    faces : faces en plus de la face du dehors, {2: zone} (vers d1), {-2: zone} (vers d0), {1: ...}, {-1: ...}."""
    d0, d1, e0, e1 = map(fonction, (d0, d1, e0, e1))
    b = np.asarray(bornes, float)
    P = ref.en(b)
    U = np.diff(P, axis=0)
    L = np.linalg.norm(U, axis=1)
    U = U / L[:, None]
    n = len(U)
    tourne = np.zeros(n + 1)
    for j in range(1, n):
        tourne[j] = signe_tourne(U[j - 1], U[j]) * dedans
    out = []
    mil_ = (b[:-1] + b[1:]) / 2
    vus = [i for i in range(n) if d1(mil_[i]) - d0(mil_[i]) >= 0.02]
    for i in vus:
        m = mil_[i]
        D0, D1, E0, E1 = d0(m), d1(m), e0(m), e1(m)
        N = np.array([-U[i][1], U[i][0]]) * dedans
        # là où la courbe tourne, deux pavés voisins s'écartent d'un côté : on les allonge de la moitié du jour
        jour = lambda a: 0.5 * max(max(0.0, D1) * max(0.0, -a), max(0.0, -D0) * max(0.0, a))
        x0 = -(jour(tourne[i]) + joint) - (debut if i == vus[0] else 0)
        x1 = L[i] + jour(tourne[i + 1]) + joint + (fin if i == vus[-1] else 0)
        W, dE = D1 - D0, E1 - E0
        ls = math.hypot(W, dE)
        mil = P[i] + U[i] * (x0 + x1) / 2 + N * (D0 + D1) / 2
        for c in cotes:
            v = np.array([N[0] * W, N[1] * W, c * dE]) / ls            # de d0 vers d1
            u = np.array([U[i][0], U[i][1], 0.0])
            w = np.cross(u, v)
            w = w if w[2] * c > 0 else -w                              # vers le dehors
            ctr = np.array([mil[0], mil[1], c * (E0 + E1) / 2]) - w * ep / 2
            f = {3: (zone, dens)}
            for k, z in (faces or {}).items():
                f[k] = z if isinstance(z, tuple) else (z, dens)
            out.append(F.boite(os_, ctr, (u, v, w), (x1 - x0, ls, ep), f))
    return out


def chant(F, os_, ref, bornes, dehors, demi, zone, dens=1.0, ep=0.02, joint=0.002, recul=0.0, faces=None):
    """Tranche (dos de la lame, dessous du talon) : une plaque par tronçon, à cheval sur les deux côtés.
    dehors : +1 si le dehors est à gauche de la courbe ; demi : demi-largeur ; recul : vers l'intérieur."""
    demi = fonction(demi)
    b = np.asarray(bornes, float)
    P = ref.en(b)
    out = []
    for i in range(len(b) - 1):
        u = P[i + 1] - P[i]
        l = np.linalg.norm(u)
        u = u / l
        n = np.array([-u[1], u[0]]) * dehors
        m = (b[i] + b[i + 1]) / 2
        c = (P[i] + P[i + 1]) / 2 - n * (ep / 2 + recul)
        U3, N3, E3 = np.array([u[0], u[1], 0]), np.array([n[0], n[1], 0]), np.array([0, 0, 1.0])
        out.append(F.boite(os_, (c[0], c[1], 0.0), (U3, N3, E3), (l + 2 * joint, ep, 2 * demi(m)), {2: (zone, dens), **{k: (z, dens) for k, z in (faces or {}).items()}}))
    return out


def anneau(F, os_, centre, rint, rext, demi, n, zones, dens=1.0, phase=0.0, trous=(), chanfrein=0.0):
    """Anneau dans le plan de la lame : n côtés. zones : (flancs, dehors, dedans). trous : numéros de côtés absents."""
    zf, zd, zi = zones
    pas = 2 * math.pi / n
    for i in range(n):
        if i in trous:
            continue
        a = phase + (i + 0.5) * pas
        rad = np.array([math.cos(a), math.sin(a), 0.0])
        tan = np.array([-math.sin(a), math.cos(a), 0.0])
        e = np.array([0, 0, 1.0])
        lext, lint = 2 * rext * math.tan(pas / 2), 2 * rint * math.tan(pas / 2)
        r0, r1 = rint, rext
        dm = demi - (0.008 if i % 2 else 0.0)
        ch = chanfrein
        c = np.array([centre[0], centre[1], 0.0])
        # flancs : une plaque par côté (deux faces), la largeur au dehors de l'anneau
        for s in (1, -1):
            F.boite(os_, c + rad * (r0 + r1 - ch) / 2 + e * s * (dm - 0.01), (tan, rad, e * s), (2 * (r1 - ch) * math.tan(pas / 2) + 0.004, r1 - r0 - ch, 0.02),
                    {3: (zf, dens)})
            if ch:
                w = (rad + e * s) / math.sqrt(2)
                v = (rad - e * s) / math.sqrt(2)
                lch = 2 * r1 * math.tan(pas / 2)
                F.boite(os_, c + rad * (r1 - ch / 2) + e * s * (dm - ch / 2) - w * 0.01, (tan, v, w), (lch, ch * math.sqrt(2), 0.02), {3: (zd, dens)})
        F.boite(os_, c + rad * (r1 - 0.01), (tan, e, rad), (lext + 0.004, 2 * (dm - ch), 0.02), {3: (zd, dens)})
        F.boite(os_, c + rad * (r0 + 0.01), (tan, e, -rad), (lint + 0.004, 2 * dm, 0.02), {3: (zi, dens)})


def disque(F, os_, centre, axe, haut, rayon, epais, zone_face, zone_bord, n=12, dens=2.0, bombe=0.0):
    """Tête de rivet : une face ronde (découpée par la transparence de la texture) et son bord en n pans."""
    axe = np.asarray(axe, float)
    haut = np.asarray(haut, float)
    droite = np.cross(haut, axe)
    c = np.asarray(centre, float)
    rond = lambda q, c=c, r=rayon: np.hypot(q[..., 0] - c[0], q[..., 1] - c[1]) <= r
    F.boite(os_, c + axe * (epais - 0.01), (droite, haut, axe), (2 * rayon, 2 * rayon, 0.02), {3: (zone_face, dens)}, masque=rond)
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        rad = math.cos(a) * droite + math.sin(a) * haut
        tan = -math.sin(a) * droite + math.cos(a) * haut
        r = rayon * math.cos(math.pi / n)
        F.boite(os_, c + rad * (r - 0.01) + axe * epais / 2, (tan, axe, rad), (2 * rayon * math.sin(math.pi / n) + 0.004, epais, 0.02), {3: (zone_bord, 1.0)})


class Pochoir:
    """Test « dans le polygone » rapide (image à « ech » points par unité, polygone rentré ou élargi de « marge »)."""

    def __init__(self, poly, marge=0.0, ech=96, trous=()):
        poly = np.asarray(poly, float)
        self.ech = ech
        self.o = poly.min(0) - 0.5
        t = poly.max(0) + 0.5 - self.o
        im = Image.new("L", (int(t[0] * ech) + 2, int(t[1] * ech) + 2), 0)
        d = ImageDraw.Draw(im)
        d.polygon([tuple((q - self.o) * ech) for q in poly], fill=255)
        for tr in trous:
            d.polygon([tuple((np.asarray(q) - self.o) * ech) for q in tr], fill=0)
        a = np.asarray(im) > 0
        self.brut = a
        self._d = None
        if marge:
            from scipy.ndimage import distance_transform_edt
            a = distance_transform_edt(~a) <= marge * ech if marge > 0 else distance_transform_edt(a) > -marge * ech
        self.a = a

    def distance(self, q):
        """Distance au bord du polygone, comptée vers l'intérieur (0 dehors)."""
        if self._d is None:
            from scipy.ndimage import distance_transform_edt
            self._d = distance_transform_edt(self.brut) / self.ech
        x = np.clip(((q[..., 0] - self.o[0]) * self.ech).astype(int), 0, self.a.shape[1] - 1)
        y = np.clip(((q[..., 1] - self.o[1]) * self.ech).astype(int), 0, self.a.shape[0] - 1)
        return self._d[y, x]

    def __call__(self, q):
        x = np.clip(((q[..., 0] - self.o[0]) * self.ech).astype(int), 0, self.a.shape[1] - 1)
        y = np.clip(((q[..., 1] - self.o[1]) * self.ech).astype(int), 0, self.a.shape[0] - 1)
        return self.a[y, x]


def extrusion(F, os_, morceaux, demi, ch, zones, dens_face=3.0, dens=1.0, tol=0.010, lmax=0.7, trous=(), creux=None):
    """Pièce découpée dans une plaque : contour fermé fait de morceaux de courbe lisses (dans le sens inverse des aiguilles
    d'une montre, coins entre deux morceaux), épaisseur 2 x demi, arêtes abattues de ch. zones : (face, chanfrein, tranche).
    Les deux faces sont découpées par la transparence (pochoir), leur bord caché sous le chanfrein."""
    zf, zc, zt = zones
    courbes = [m if isinstance(m, forme.Courbe) else forme.Courbe(m, brut=len(m) == 2) for m in morceaux]
    poly = np.concatenate([c.p[:: max(1, len(c.p) // 200)] for c in courbes])
    for c in courbes:
        b = c.decoupe(0, 0.0, c.L, tol=tol, lmin=0.08, lmax=lmax)
        chant(F, os_, c, b, -1, demi - ch, zt, dens=dens)
        if ch:
            bande(F, os_, c, b, 1, 0.0, ch, demi - ch, demi, zc, dens=dens, cotes=(1, -1))
    lo, hi = poly.min(0), poly.max(0)
    m = (lo + hi) / 2
    po = Pochoir(poly, marge=-(ch - 0.02) if ch else 0.0, trous=trous)
    for c in (1, -1):
        F.boite(os_, (m[0], m[1], c * (demi - 0.005)), ((1, 0, 0), (0, 1, 0), (0, 0, c)), (hi[0] - lo[0], hi[1] - lo[1], 0.01),
                {3: (zf, dens_face)}, masque=po)
    return po


class Repere:
    """Fabrique vue d'un autre repère : axes (colonnes de R) et origine o donnés dans le repère de la lame."""

    def __init__(self, F, R, o=(0, 0, 0)):
        self.F, self.R, self.o = F, np.asarray(R, float), np.asarray(o, float)

    def boite(self, os_, c, axes, dims, faces, dens=1.0, masque=None):
        m = None
        if masque is not None:
            m = lambda q, f=masque: f((q - self.o) @ self.R)
        return self.F.boite(os_, self.o + self.R @ np.asarray(c, float), [self.R @ np.asarray(a, float) for a in axes], dims, faces, dens, m)


def section(F, os_, s0, s1, haut, bas, e0, zone, retrait=0.0, bouts=(None, None), dessus=0.36, dens=1.0, rallonge=0.0, pas=0.36,
            etages=((0.17, 0.125), (0.42, 0.0)), plat=True, rebord=None):
    """Tronçon de manche à pans entre deux abscisses, entre les courbes haut(s) et bas(s) (rentrées de « retrait ») ; e0 :
    demi-largeur (nombre ou fonction de s). dessus : la tranche du haut s'arrête à e0 - dessus ; etages : (distance au bord,
    retrait en largeur) de chaque pan, le dernier au plat. rebord : épaisseur des pans, dont les deux bouts se voient (bagues)."""
    S = np.linspace(s0, s1, 40)
    h = forme.Courbe([(s, haut(s) - retrait) for s in S], brut=True)
    b = forme.Courbe([(s, bas(s) + retrait) for s in S], brut=True)
    m = forme.Courbe([(s, (haut(s) + bas(s)) / 2) for s in S], brut=True)
    n = max(1, int(round(abs(s1 - s0) / pas)))
    bornes = [np.linspace(0, c.L, n + 1) for c in (h, b, m)]
    dd = 1 if s1 < s0 else -1      # s décroît vers le pommeau : l'intérieur est à gauche de la courbe du haut
    e = lambda s: (e0(s) if callable(e0) else e0) - retrait
    eh, eb, em = (lambda v: e(h.en(v)[0])), (lambda v: e(b.en(v)[0])), (lambda v: e(m.en(v)[0]))
    noms = ["_arete", "_flanc", "_flanc2"]
    fond = etages[-1][0]
    bord = {"ep": rebord, "faces": {1: zone + "_bout", -1: zone + "_bout"}} if rebord else {}
    for c, bo, ee, sg in ((h, bornes[0], eh, dd), (b, bornes[1], eb, -dd)):
        d0, r0 = 0.0, dessus
        for k, (d1, r1) in enumerate(etages):
            bande(F, os_, c, bo, sg, d0, d1, lambda v, ee=ee, r=r0: ee(v) - r, lambda v, ee=ee, r=r1: ee(v) - r, zone + noms[k], dens=dens,
                  debut=rallonge, fin=rallonge, **bord)
            d0, r0 = d1, r1
    chant(F, os_, h, bornes[0], -dd, lambda v: eh(v) - dessus, zone + "_dessus", dens=dens, **bord)
    chant(F, os_, b, bornes[1], dd, lambda v: eb(v) - dessus, zone + "_dessous", dens=dens, **bord)
    demi = lambda v: (haut(m.en(v)[0]) - bas(m.en(v)[0])) / 2 - retrait - fond + 0.03
    if plat:
        bande(F, os_, m, bornes[2], dd, lambda v: -demi(v), demi, lambda v: em(v) - 0.006, lambda v: em(v) - 0.006, zone, dens=dens,
              debut=rallonge, fin=rallonge, **(bord or {"ep": 0.12}))
    for k, s in enumerate((s0, s1)):
        z = bouts[k]
        if z is None:
            continue
        hh, bb, ee = haut(s) - retrait, bas(s) + retrait, e(s)
        sens = 1.0 if s == max(s0, s1) else -1.0
        droite = [(hh, ee - dessus)] + [(hh - d, ee - r) for d, r in etages]
        gauche = [(bb + d, ee - r) for d, r in reversed(etages)] + [(bb, ee - dessus)]
        demi_poly = droite + gauche
        # la découpe reste en retrait des pans : ses marches ne dépassent jamais
        po = Pochoir(demi_poly + [(a_, -b_) for a_, b_ in demi_poly[::-1]], marge=-0.025)
        F.boite(os_, (s - sens * (0.022 if rebord else 0.01), (hh + bb) / 2, 0), ((sens, 0, 0), (0, 1, 0), (0, 0, 1)), (0.02, hh - bb, 2 * ee), {1: z if isinstance(z, tuple) else (z, 1.6)},
                masque=lambda q, po=po: po(q[..., 1:3]))


# squelette commun aux armes de LR : mains, bras, vue, prises (mêmes places que le Bourreau)
def squelette(uv_main, idle_view=(-0.5, 64.25, -2.75)):
    f = {k: {"uv": [uv_main[0], uv_main[1]], "uv_size": [uv_main[2], uv_main[3]]} for k in ("north", "east", "south", "west", "up", "down")}
    tete = [
        {"name": "root", "pivot": [0, 9.6875, 4.3375]},
        {"name": "bone5", "parent": "root", "pivot": [0, 9.6875, 4.3375]},
        {"name": "fn_lefthand", "parent": "bone5", "pivot": [-6, 19, 0]},
        {"name": "lefthand", "parent": "fn_lefthand", "pivot": [-6, 19, 0]},
        {"name": "lefthand_1", "parent": "lefthand", "pivot": [-6, 19, 0]},
        {"name": "lefthand_pos", "parent": "lefthand_1", "pivot": [0, 8, 0], "cubes": [{"origin": [-7, 8, -2], "size": [3, 12, 4], "uv": f}]},
        {"name": "knife_and_right", "parent": "bone5", "pivot": [6, 19, 0]},
        {"name": "righthand", "parent": "knife_and_right", "pivot": [6, 19, 0]},
        {"name": "righthand_1", "parent": "righthand", "pivot": [6, 19, 0]},
        {"name": "righthand_pos", "parent": "righthand_1", "pivot": [0, 8, 0], "cubes": [{"origin": [4, 8, -2], "size": [3, 12, 4], "uv": f}]},
    ]
    queue = [
        {"name": "constraint", "pivot": [-0.01558, 8.125, 1.9375]},
        {"name": "camera", "pivot": list(idle_view)},
        {"name": "view", "pivot": [0, 0, 0]},
        {"name": "idle_view", "parent": "view", "pivot": list(idle_view)},
        {"name": "positioning", "pivot": [-0.01558, 4.125, 4.9375]},
        {"name": "ground", "parent": "positioning", "pivot": [0, 0, 0]},
        {"name": "thirdperson_hand", "parent": "positioning", "pivot": [-0.01558, 6.125, -2.0625]},
        {"name": "fixed", "parent": "positioning", "pivot": [0.79692, 5.125, -1.0625], "rotation": [0, 90, 0]},
    ]
    return tete, queue
