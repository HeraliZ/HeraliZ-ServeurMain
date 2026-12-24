"""Arbres de l'île (24/12) : tronc rond qui s'affine, vraies branches, feuillage en masses pleines ; trois niveaux de détail (de près, de loin, à l'horizon).

La propreté vient de trois choix : aucune carte de feuilles n'a sa propre ombre (la lumière est calculée à chaque sommet d'après le ciel qu'on voit de là, à travers le
feuillage), aucune ne dépasse de la masse à laquelle elle appartient, et les conifères sont faits d'étages de branches jointives, pas de cartes qui flottent.
Unités : pixels de modèle (16 = 1 bloc) ; le pied est en (8, 0, 8)."""
import math

import numpy as np
from numba import njit

from arbres_textures import CREUX
from geo import Face, repartir

AXE = np.array([8.0, 0.0, 8.0])
PPB = 48                                                              # points d'image par bloc pour le feuillage


# ------------------------------------------------------------------------------------------------ lumière
@njit(cache=True)
def _ciel(P, T, op, D, W, out):
    """Lumière du ciel (0..1) reçue en chaque point, sans tenir compte de l'orientation : chaque triangle traversé en retient une part."""
    for i in range(P.shape[0]):
        s = 0.0
        for d in range(D.shape[0]):
            dx, dy, dz = D[d]
            tr = 1.0
            for j in range(T.shape[0]):
                ax, ay, az = T[j, 0]
                e1x, e1y, e1z = T[j, 1, 0] - ax, T[j, 1, 1] - ay, T[j, 1, 2] - az
                e2x, e2y, e2z = T[j, 2, 0] - ax, T[j, 2, 1] - ay, T[j, 2, 2] - az
                hx, hy, hz = dy * e2z - dz * e2y, dz * e2x - dx * e2z, dx * e2y - dy * e2x
                a = e1x * hx + e1y * hy + e1z * hz
                if -1e-7 < a < 1e-7:
                    continue
                f = 1.0 / a
                sx, sy, sz = P[i, 0] - ax, P[i, 1] - ay, P[i, 2] - az
                u = f * (sx * hx + sy * hy + sz * hz)
                if u < 0 or u > 1:
                    continue
                qx, qy, qz = sy * e1z - sz * e1y, sz * e1x - sx * e1z, sx * e1y - sy * e1x
                v = f * (dx * qx + dy * qy + dz * qz)
                if v < 0 or u + v > 1:
                    continue
                if f * (e2x * qx + e2y * qy + e2z * qz) > 2.0:
                    tr *= 1 - op[j]
                    if tr < 0.02:
                        break
            s += W[d] * tr
        out[i] = s


def _directions(n=72, sol=0.34):
    i = np.arange(n) + 0.5
    y = 1 - 2 * i / n
    a = math.pi * (1 + 5 ** 0.5) * i
    r = np.sqrt(1 - y * y)
    D = np.stack([r * np.cos(a), y, r * np.sin(a)], 1)
    W = np.where(y > 0, 0.45 + 0.75 * y, sol * (1 + 0.4 * y))
    return D, W / W.sum()


class Morceau:
    """Faces d'un arbre avec leur nature : « feuille » (lumière du volume, sans orientation) ou « bois » (rond, lissé)."""

    def __init__(self):
        self.f, self.genre, self.nat, self.op = [], [], [], []

    def feuille(self, p, uv, teinte=(1, 1, 1), envers=0.80, opaque=0.5, uv_envers=None, deux=True):
        f = Face(p, uv, np.ones((len(p), 3)) * teinte)
        self.f.append(f)
        self.genre.append(1.0)
        self.op.append(opaque)
        if deux:
            g = f.verso(uv_envers)
            self.f.append(g)
            self.genre.append(envers)
            self.op.append(0.0)

    def bois(self, p, uv, vc):
        self.f.append(Face(p, uv, vc))
        self.f[-1].mat = "bois"
        self.genre.append(0.0)
        self.op.append(0.85)


def eclairer(m, bas=0.50, haut=1.0, contraste=1.0, sol=0.34):
    """Couleur des sommets : le ciel qu'on voit de là. Une seule valeur par point, la même pour toutes les cartes qui s'y touchent : pas de carte plus sombre que sa voisine."""
    T, op = [], []
    for f, o in zip(m.f, m.op):
        if o <= 0:
            continue
        T.append(f.p[[0, 1, 2]])
        op.append(o)
        if len(f.p) == 4:
            T.append(f.p[[0, 2, 3]])
            op.append(o)
    T, op = np.ascontiguousarray(np.array(T, float)), np.array(op, float)
    cle, pts = {}, []
    for f in m.f:
        for p in f.p:
            k = tuple(np.round(p, 0))
            if k not in cle:
                cle[k] = len(pts)
                pts.append(p)
    P = np.ascontiguousarray(np.array(pts, float))
    D, W = _directions(sol=sol)
    E = np.empty(len(P))
    _ciel(P, T, op, np.ascontiguousarray(D), W, E)
    F = np.array([E[cle[tuple(np.round(p, 0))]] for f, g in zip(m.f, m.genre) if 0 < g <= 1 for p in f.p])
    a, b = np.quantile(F, 0.03), np.quantile(F, 0.97)
    for f, g in zip(m.f, m.genre):
        if g > 1:                                                       # image de l'arbre entier : l'ombre y est déjà
            continue
        e = np.array([E[cle[tuple(np.round(p, 0))]] for p in f.p])
        t = np.clip((e - a) / max(b - a, 1e-6), 0, 1) ** contraste
        if g > 0:
            c = (bas + (haut - bas) * t) * (g + (1 - g) * 0.35 * t)
            # feuilles à l'ombre : un peu plus froides ; au soleil : un peu plus jaunes
            f.vc = np.clip(f.vc * c[:, None] * (1 + np.stack([0.05 * (t - 0.5), 0 * t, -0.10 * (t - 0.5)], 1)), 0, 1)
        else:
            f.vc = np.clip(f.vc * (0.50 + 0.50 * np.clip((e - a * 0.8) / max(b - a * 0.8, 1e-6), 0, 1))[:, None], 0, 1)
    return m


def rond(az):
    """Clarté d'une paroi verticale d'azimut az (0 = devant, +z), en continu : le tronc paraît rond quel que soit le sens de pose."""
    return 0.74 + 0.10 * math.cos(az - 0.5)


# ------------------------------------------------------------------------------------------------ bois
def tube(m, P, cle, pts, rayons, n, tour=1.0, v0=0.0, ech=2.0, clair=1.0, phase=0.0, bout=False):
    """Tronc ou branche : section à n côtés le long de pts ; l'écorce se répète (tour : nombre d'images sur le tour, ech : points d'image par pixel en hauteur)."""
    x, y, L, H = P.lieux[cle]                                         # image utile L x H, doublée à droite et en bas de quoi ne jamais déborder
    Lu, Hu = P.motif[cle]
    p = np.array(pts, float)
    r = np.array(rayons, float)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    ref = np.array([0, 0, 1.0]) if abs(t[0][1]) > 0.7 else np.array([0, 1.0, 0])
    a = np.cross(ref, t[0])
    a /= np.linalg.norm(a)
    anneaux = []
    for i in range(len(p)):
        a = a - t[i] * (a @ t[i])
        a /= np.linalg.norm(a)
        b = np.cross(a, t[i])
        anneaux.append((a.copy(), b))
    v = v0
    pan = Lu * tour / n
    for i in range(len(p) - 1):
        h = np.linalg.norm(p[i + 1] - p[i]) * ech
        vs = v % Hu
        h = min(h, H - vs)
        for j in range(n):
            w0, w1 = 2 * math.pi * j / n + phase, 2 * math.pi * (j + 1) / n + phase

            def pt(k, w):
                q, s = anneaux[k]
                d = q * math.sin(w) + s * math.cos(w)
                return p[k] + d * r[k], d
            (A, da), (B, db), (C, dc), (D, dd) = pt(i + 1, w0), pt(i, w0), pt(i, w1), pt(i + 1, w1)
            u = (j * pan) % Lu
            u1 = min(u + pan, L)
            uv = [(x + u, y + vs), (x + u, y + vs + h), (x + u1, y + vs + h), (x + u1, y + vs)]
            f = Face([A, B, C, D], uv)
            c = (A + B + C + D) / 4 - (p[i] + p[i + 1]) / 2
            q = [A, B, C, D]
            dirs = [da, db, dc, dd]
            if f.normale() @ c < 0:
                q, uv, dirs = q[::-1], uv[::-1], dirs[::-1]
            vc = [[clair * (rond(math.atan2(e[0], e[2])) * (1 - abs(e[1])) + abs(e[1]) * (0.95 if e[1] > 0 else 0.62))] * 3 for e in dirs]
            if r[i + 1] < 0.05:                                        # bout en pointe : triangle
                k = [0, 1, 2] if f.normale() @ c >= 0 else [1, 2, 3]
                m.bois([q[z] for z in k], [uv[z] for z in k], [vc[z] for z in k])
            else:
                m.bois(q, uv, vc)
        v += h
    return m


def _colonne(axe, ys, rs, n):
    """Cases du tronc, une par hauteur ; quand il penche, la case qui contient son axe."""
    return [(int(math.floor(axe(16 * j + 8)[0] / 16)), j, int(math.floor(axe(16 * j + 8)[2] / 16))) for j in range(n)]


def _collisions(cases, axe, ys, rs):
    """{case: boîte de collision en pixels dans la case} ; rien en haut, là où le tronc est mince."""
    o = {}
    for c in cases:
        a, r = axe(16 * c[1] + 8), float(np.interp(16 * c[1] + 8, ys, rs)) * 0.92
        if r < 2.0:
            continue
        x, z = a[0] - 16 * c[0], a[2] - 16 * c[2]
        o[c] = [round(max(0, x - r), 1), 0, round(max(0, z - r), 1), round(min(16, x + r), 1), 16, round(min(16, z + r), 1)]
    return o


# ------------------------------------------------------------------------------------------------ conifères
def _branche(m, P, cle, o, az, R, haut, bas, creux, teinte, dedans, opaque=0.62, coude=None, deux=True):
    """Une branche en toit : un quadrilatère plié sur son arête (du tronc à la pointe) ; ses deux côtés descendent vers les creux partagés avec les voisines.
    L'image est un cerf-volant de mêmes coins : la découpe des rameaux tombe juste, quelle que soit la branche.
    coude : (fraction de la longueur, hauteur) : la branche file presque droit puis retombe ; deux quadrilatères, et rien sur le dessus près du tronc (l'étage d'au-dessus le cache)."""
    x, y, L, H = P.lieux[cle]
    d = np.array([math.sin(az), 0, math.cos(az)])

    def pose(q, k, recto=True):
        """q : arête du côté du tronc, creux droit, arête du côté de la pointe, creux gauche ; k : leur place le long de l'image."""
        uv = [(x + L * a, y + H / 2 + c * (H / 2 - 0.3)) for a, c in zip(k, (0, -1, 0, 1))]
        if np.cross(q[1] - q[0], q[2] - q[0])[1] < 0:                     # vue de dessus, en gardant l'arête en diagonale
            q, uv = [q[0], q[3], q[2], q[1]], [uv[0], uv[3], uv[2], uv[1]]
        n = len(m.f)
        m.feuille(q, uv, teinte, envers=0.74, opaque=opaque, deux=deux)
        if not recto:
            del m.f[n], m.genre[n], m.op[n]
            m.op[n] = opaque
    A, B = o + d * dedans + np.array([0, haut, 0]), o + d * R + np.array([0, bas, 0])
    if coude is None:
        pose([A, creux[0], B, creux[1]], (dedans / R, CREUX, 1.0, CREUX))
    else:
        M = o + d * R * coude[0] + np.array([0, coude[1], 0])
        pose([A, creux[0], M, creux[1]], (dedans / R, CREUX, coude[0], CREUX), recto=False)
        pose([M, creux[0], B, creux[1]], (coude[0], CREUX, 1.0, CREUX))


def epicea(P, forme, g, niveau=0, images=("epicea0", "epicea1", "epicea2"), pointe="fleche_epicea"):
    """niveau : 0 de près, 1 de loin. forme : dict(h, r, nu : hauteurs et rayon en blocs, serre : écart des étages, alea : irrégularité)."""
    H, R0, nu, alea = forme["h"] * 16.0, forme["r"] * 16.0, forme["nu"] * 16.0, forme.get("alea", 0.12)
    r = np.random.default_rng(g)
    m = Morceau()
    rt = 2.5 + 0.021 * H                                                # tronc : empattement, puis s'affine jusqu'à la pointe, cachée par les branches
    pen = r.uniform(-1, 1, 2) * 0.012 * H

    def axe(y):
        k = max(y, 0) / H
        return AXE + np.array([pen[0] * k * k, y, pen[1] * k * k])
    haut_t = 16.0 * round(H * 0.86 / 16)
    ys = [-4, 4, 16] + [y for y in range(64, int(H), 48) if y < haut_t - 8] + [haut_t]
    rs = [rt * 1.75 if y < 0 else rt * 1.2 if y == 4 else max(0.6, rt * (1 - (y / H) ** 1.15)) for y in ys]
    if niveau == 0:                                                     # de loin, le tronc est dans l'image de l'arbre entier
        tube(m, P, "ecorce_epicea", [axe(y) for y in ys], rs, 7, tour=1.0)
    # étages, du bas vers le haut
    y, k, fl, dep = nu, 0, 17.0, r.uniform(0, 6)
    while y < H - fl * 0.72:
        t = (y - nu) / (H - nu)
        R = max(5.5, R0 * (1 - t) ** 0.86 * (0.94 + 0.06 * math.sin(k * 2.4 + g)) * r.uniform(1 - alea, 1 + alea) * (0.90 if k == 0 else 1))
        R = min(R, 54.0)
        plie = niveau == 0 and R > 31
        nb = int(np.clip(round(4.2 + R / (9.0 if plie else 11.0)), 5, 10)) if niveau == 0 else 4
        dep += math.pi / nb + r.uniform(-0.18, 0.18)
        pente = 0.16 + 0.10 * (1 - t)                                    # les branches du bas tombent plus
        o, monte = axe(y), 0.22 * R + 2.0
        az = [dep + 2 * math.pi * (j + r.uniform(-0.11, 0.11)) / nb for j in range(nb)]
        lon = [min(54.0, R * r.uniform(1 - 1.1 * alea, 1 + 0.7 * alea)) for _ in range(nb)]
        cr = []
        for j in range(nb):                                            # creux entre la branche j et la suivante
            w = (az[j] + (az[j + 1] if j + 1 < nb else az[0] + 2 * math.pi)) / 2
            q = R * r.uniform(0.58, 0.70)
            cr.append(o + np.array([math.sin(w) * q, monte - R * (0.40 + pente) - 1.0, math.cos(w) * q]))
        tei = np.ones(3) * r.uniform(0.94, 1.04)
        for j in range(nb):
            Rj, bout = lon[j], monte - lon[j] * (0.36 + pente) + r.uniform(-0.6, 0.6)
            _branche(m, P, images[(j + k) % 2 if Rj > 27 else 2], o, az[j], Rj, monte, bout - (0.07 * Rj if plie else 0), (cr[j - 1], cr[j]), tei, 8.0 if Rj > 39 and not plie else 0.5,
                     coude=(0.52, monte - 0.05 * Rj + r.uniform(-1, 1)) if plie else None, deux=niveau == 0)
        y += forme.get("serre", 1.0) * (5.6 + 0.165 * R) if niveau == 0 else 14.0 + 0.32 * R
        k += 1
    x, yy, L, h = P.lieux[pointe]                                        # flèche : deux plans croisés
    o, l = axe(H - fl), fl * L / h / 2
    for a in (0.4, 0.4 + math.pi / 2) if niveau == 0 else ():
        d, up = np.array([math.cos(a), 0, math.sin(a)]) * l, np.array([0, fl + 1.5, 0])
        m.feuille([o - d + up, o - d, o + d, o + d + up], [(x, yy), (x, yy + h), (x + L, yy + h), (x + L, yy)], envers=1.0, opaque=0.4)
    m.tronc, m.dur, m.rayon = _colonne(axe, [y for y in ys], rs, int(haut_t // 16)), None, rt
    m.dur = _collisions(m.tronc, axe, ys, rs)
    return m


# ------------------------------------------------------------------------------------------------ feuillus
def _plans(m, P, cles, c, R, r, n, teinte, aplati=0.88, opaque=0.42, decale=0.22, pente=None):
    """Une masse de feuilles : n cartes qui passent près du centre, tournées également dans toutes les directions ; aucune ne sort de la boule (ni de la portée de sa case)."""
    dep = r.uniform(0, 6)
    e = np.array([1, aplati, 1])
    for i in range(n):
        ny = (i + 0.5) / n * 0.96 if pente is None else r.uniform(*pente)   # normales bien réparties sur une demi-sphère
        a, q = dep + i * 2.399963, math.sqrt(1 - ny * ny)
        N = np.array([q * math.cos(a), ny, q * math.sin(a)])
        ref = np.array([0, 1.0, 0]) if abs(N[1]) < 0.8 else np.array([math.cos(dep), 0, math.sin(dep)])
        U = np.cross(ref, N)
        U /= np.linalg.norm(U)
        V = np.cross(N, U)
        w = r.uniform(-0.30, 0.30)
        U, V = U * math.cos(w) + V * math.sin(w), -U * math.sin(w) + V * math.cos(w)
        k = decale * R * (1 if i % 2 else -1) * r.uniform(0.6, 1.1)
        s = R * math.sqrt(1 - (k / R) ** 2)
        s = min(s, (23.4 - np.abs(N * k * e).max()) / max((np.abs(U * e) + np.abs(V * e)).max(), 1.0))   # reste à portée de la case
        o = c + N * k * e
        x, y, L, H = P.lieux[cles[int(r.integers(len(cles)))]]
        p = [o + (-U + V) * s * e, o + (-U - V) * s * e, o + (U - V) * s * e, o + (U + V) * s * e]
        uv = [(x, y), (x, y + H), (x + L, y + H), (x + L, y)] if r.random() < 0.5 else [(x + L, y), (x + L, y + H), (x, y + H), (x, y)]
        m.feuille(p, uv, teinte, envers=0.96, opaque=opaque)


def masses_auto(centre, axes, nombre, r, creux=0.0, bosse=0.16, ecart=1.9, interdit=()):
    """Cases où placer les masses de feuilles : bien réparties dans un ellipsoïde bosselé (centre et demi-axes en blocs, depuis le pied), surtout près de sa surface."""
    ph = r.uniform(0, 6, 4)
    cand = []
    c, a = np.array(centre, float), np.array(axes, float)
    for i in range(-7, 8):
        for j in range(1, 24):
            for k in range(-7, 8):
                q = np.array([i, j + 0.5, k], float) - c
                az = math.atan2(q[0], q[2])
                b = 1 + bosse * math.sin(3 * az + ph[0]) * math.cos(2 * q[1] / a[1] + ph[1]) + bosse * 0.6 * math.sin(5 * az + ph[2])
                d = math.sqrt(((q / (a * b)) ** 2).sum())
                if creux < d <= 1.0 and (i, j, k) not in interdit:
                    cand.append(((i, j, k), d))
    pris = []
    if not cand:
        return pris
    cand.sort(key=lambda t: -t[1] + r.uniform(0, 0.25))
    while len(pris) < nombre and cand:                                  # le plus loin des déjà pris, en préférant la surface
        def note(t):
            m = min((math.dist(np.array(t[0]) * (1, 1.12, 1), np.array(p) * (1, 1.12, 1)) for p in pris), default=3.0)
            return min(m, 2.6) + 0.7 * t[1]
        b = max(cand, key=note)
        if pris and min(math.dist(b[0], p) for p in pris) < ecart * 0.70:
            break
        pris.append(b[0])
        cand.remove(b)
    return pris


def courbe(a, b, tire, n):
    """Branche courbe de a à b : part dans la direction « tire »."""
    a, b, c = np.array(a, float), np.array(b, float), np.array(a, float) + np.array(tire, float)
    return [a * (1 - t) ** 2 + 2 * c * t * (1 - t) + b * t * t for t in np.linspace(0, 1, n + 1)]


def feuillu(P, forme, g, niveau=0):
    """forme : dict(h, fourche : blocs ; rt : rayon du tronc en pixels ; centre, axes : couronne en blocs ; masses, cartes, R : feuillage ; branches ; penche ; images ; ecorce)."""
    r = np.random.default_rng(g)
    m = Morceau()
    F, rt, eco = forme["fourche"] * 16.0, forme["rt"], forme["ecorce"]
    pen = np.array(forme.get("penche", (0, 0)), float) * 16.0

    def axe(y):
        k = max(0, y) / F
        return AXE + np.array([pen[0] * k ** 1.5, y, pen[1] * k ** 1.5])
    monte = [y for y in range(48, int(F) - 8, 32)] + [F]
    ys = ([-4, 4, 16] + monte) if niveau == 0 else [-4] + [y for y in range(32, int(F) - 8, 48)] + [F]
    rs = [rt * (1.7 if y < 0 else 1.2 if y == 4 else 1.0 - 0.26 * (y / F)) for y in ys]
    if niveau:
        rs[0] = rt * 1.2
    if niveau == 0:
        tube(m, P, eco, [axe(y) for y in ys], rs, 8, tour=2.0 if rt > 6 else 1.0)
    tr = _colonne(axe, ys, rs, int(math.ceil(F / 16)))
    c = (forme["centre"][0] + pen[0] / 16, forme["centre"][1], forme["centre"][2] + pen[1] / 16)
    ms = masses_auto(c, forme["axes"], forme["masses"], np.random.default_rng(g + 1), forme.get("creux", 0.35), forme.get("bosse", 0.16), forme.get("ecart", 1.9), tr)
    m.masses = ms
    R = forme.get("R", 1.32) * 16
    cen = [np.array([16 * i + 8, 16 * j + 8, 16 * k + 8], float) + r.uniform(-0.4, 0.4, 3) for i, j, k in ms]
    fo = axe(F)
    if niveau == 0:                                                     # charpentières : vers des masses bien réparties autour du tronc
        lot, angles = [], []
        for q in sorted(range(len(cen)), key=lambda i: -np.linalg.norm((cen[i] - fo) * (1, 0.5, 1))):
            d = cen[q] - fo
            w = math.atan2(d[0], d[2])
            if all(abs((w - o + math.pi) % (2 * math.pi) - math.pi) > 2 * math.pi / (forme["branches"] * 1.7) for o in angles):
                lot.append(q)
                angles.append(w)
            if len(lot) >= forme["branches"]:
                break
        haute = max(range(len(cen)), key=lambda i: cen[i][1])
        for z, q in enumerate([haute] + [i for i in lot if i != haute]):
            fin = cen[q] - np.array([0, R * 0.15, 0])
            dep = fo if z == 0 else axe(F * r.uniform(0.74, 0.98))
            L = np.linalg.norm(fin - dep)
            n = max(2, int(math.ceil(L / 34.0)))
            tire = (fin - dep) * np.array([0.22, 0.60, 0.22]) + np.array([0, 4, 0]) if z else (fin - dep) * 0.5
            r0 = rt * (0.72 if z == 0 else 0.48)
            tube(m, P, eco, courbe(dep, fin, tire, n), np.linspace(r0, max(0.7, r0 * 0.28), n + 1), 5 if z == 0 else 4, tour=1.0, v0=r.uniform(0, 60), clair=0.96)
    if niveau:                                                          # une masse sur deux, une carte penchée chacune ; l'image de l'arbre entier fait le reste
        for i, q in enumerate(cen):
            if i % 5 < 3:
                _plans(m, P, forme["images"], q, R * 1.06, r, 1, np.ones(3), pente=(0.45, 0.80))
    else:
        for q in cen:
            _plans(m, P, forme["images"], q, R, r, forme.get("cartes", 5), np.ones(3) * r.uniform(0.94, 1.05))
    m.tronc, m.rayon, m.dur = tr, rt, _collisions(tr, axe, ys, rs)
    return m


# ------------------------------------------------------------------------------------------------ image de l'arbre entier (versions de loin)
@njit(cache=True)
def _trace(V, U, C, img, x0, y0, e, im, z):
    """Dessine des triangles vus de face (x à droite, y en haut, z vers l'œil) dans im [H, L, 4] ; e : points par pixel de modèle."""
    H, L = z.shape
    for t in range(V.shape[0]):
        a, b, c = V[t, 0], V[t, 1], V[t, 2]
        d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if d <= 1e-9:                                                    # vue de derrière
            continue
        i0 = max(0, int((min(a[0], b[0], c[0]) - x0) * e - 1))
        i1 = min(L, int((max(a[0], b[0], c[0]) - x0) * e + 2))
        j0 = max(0, int((y0 - max(a[1], b[1], c[1])) * e - 1))
        j1 = min(H, int((y0 - min(a[1], b[1], c[1])) * e + 2))
        for j in range(j0, j1):
            y = y0 - (j + 0.5) / e
            for i in range(i0, i1):
                x = x0 + (i + 0.5) / e
                v = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / d
                w = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / d
                u = 1 - v - w
                if u < 0 or v < 0 or w < 0:
                    continue
                q = u * a[2] + v * b[2] + w * c[2]
                if q <= z[j, i]:
                    continue
                tx = int(u * U[t, 0, 0] + v * U[t, 1, 0] + w * U[t, 2, 0])
                ty = int(u * U[t, 0, 1] + v * U[t, 1, 1] + w * U[t, 2, 1])
                tx = min(max(tx, 0), img.shape[1] - 1)
                ty = min(max(ty, 0), img.shape[0] - 1)
                if img[ty, tx, 3] < 0.5:
                    continue
                z[j, i] = q
                for k in range(3):
                    im[j, i, k] = img[ty, tx, k] * (u * C[t, 0, k] + v * C[t, 1, k] + w * C[t, 2, k])
                im[j, i, 3] = 1.0


def portrait(P, m, ppb=10, fin=4):
    """Image de l'arbre entier vu de face, ombre comprise : (image H x L x 4, (x0, x1, y0, y1) en pixels de modèle)."""
    V, U, C = [], [], []
    for f in m.f:
        for t in ((0, 1, 2), (0, 2, 3))[:len(f.p) - 2]:
            V.append(f.p[list(t)])
            U.append(f.uv[list(t)])
            C.append(f.vc[list(t)])
    V, U, C = (np.ascontiguousarray(np.array(q, float)) for q in (V, U, C))
    e = ppb / 16.0
    x0, x1, y0, y1 = V[..., 0].min(), V[..., 0].max(), max(-2.0, V[..., 1].min()), V[..., 1].max()
    d = max(8 - x0, x1 - 8)
    L, H = int(math.ceil(2 * d * e / 2)) * 2, int(math.ceil((y1 - y0) * e))
    x0, x1, y1 = 8 - L / 2 / e, 8 + L / 2 / e, y0 + H / e
    im, z = np.zeros((H * fin, L * fin, 4)), np.full((H * fin, L * fin), -1e9)
    _trace(V, U, C, np.ascontiguousarray(P.a.astype(float)), x0, y1, e * fin, im, z)
    a = im[..., 3].reshape(H, fin, L, fin)
    cov = a.mean((1, 3))
    rgb = (im[..., :3] * im[..., 3:]).reshape(H, fin, L, fin, 3).sum((1, 3)) / np.maximum(a.sum((1, 3)), 1)[..., None]
    plein = cov >= 0.45
    # couleur des trous : celle des feuilles voisines, plus sombre ; opacité faible dans la silhouette
    moy = rgb[plein].mean(0) if plein.any() else np.zeros(3)
    fond = rgb.copy()
    poids = cov.copy()
    for _ in range(4):
        q = np.pad(fond * poids[..., None], ((1, 1), (1, 1), (0, 0)))
        w = np.pad(poids, 1)
        s = sum(q[1 + a:q.shape[0] - 1 + a, 1 + b:q.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1))
        k = sum(w[1 + a:w.shape[0] - 1 + a, 1 + b:w.shape[1] - 1 + b] for a in (-1, 0, 1) for b in (-1, 0, 1))
        fond = np.where(k[..., None] > 0, s / np.maximum(k, 1e-6)[..., None], moy)
        poids = np.minimum(1, k / 9 + 1e-3 * (k > 0))
    rgb = np.where(plein[..., None], rgb, fond * 0.85)
    al = np.where(plein, 1.0, np.where(cov > 0.02, 0.30 + 0.35 * cov, 0.0))
    return np.dstack([np.clip(rgb, 0, 1), np.where(plein, 1.0, np.minimum(al, 0.47))]), (x0, x1, y0, y1)


def croix(m, P, cle, boite, morceaux, angles=(0.0, math.pi / 2), centre=(8.0, 8.0), k=1.0):
    """Plans verticaux croisés qui portent l'image de l'arbre entier, coupés en (colonnes, lignes) ; chaque morceau est réduit à ce qu'il montre vraiment."""
    x, y, L, H = P.lieux[cle]
    x0, x1, y0, y1 = boite
    nc, nl = morceaux
    al = P.a[y:y + H, x:x + L, 3] >= 0.5
    for i in range(nc):
        for j in range(nl):
            c0, c1, l0, l1 = round(i * L / nc), round((i + 1) * L / nc), round(j * H / nl), round((j + 1) * H / nl)
            w = np.argwhere(al[l0:l1, c0:c1])
            if len(w) < 4:
                continue
            (j0, i0), (j1, i1) = w.min(0), w.max(0) + 1
            u0, u1, v0, v1 = (c0 + i0) / L, (c0 + i1) / L, (l0 + j0) / H, (l0 + j1) / H
            v0, v1 = (v0 if j0 > 0 else l0 / H), (v1 if j1 < l1 - l0 else l1 / H)
            for a in angles:
                d = np.array([math.cos(a), 0, math.sin(a)])
                q = [np.array([centre[0], y1 + (y0 - y1) * v, centre[1]]) + d * (x0 + (x1 - x0) * u - 8) * k for u, v in ((u0, v0), (u0, v1), (u1, v1), (u1, v0))]
                uv = [(x + L * u, y + H * v) for u, v in ((u0, v0), (u0, v1), (u1, v1), (u1, v0))]
                f = Face(q, uv)
                m.f += [f, f.verso()]
                m.genre += [2.0, 2.0]                                     # déjà éclairé
                m.op += [0, 0]


# ------------------------------------------------------------------------------------------------ cases
def couper(m, seulement=None, portee=17.6):
    """{case: faces} ; les cases du tronc existent toujours (collision) et portent d'abord ce qui est à leur portée."""
    r = repartir(m.f, portee=portee, coeur=(0, 0, 0), dabord=m.tronc if seulement is None else (), seulement=seulement, essais=24)   # marge du jeu : 1,125 bloc
    for c in m.tronc if seulement is None else ():
        r.setdefault(c, [])
    return r


# ------------------------------------------------------------------------------------------------ images
EPICEA = dict(clair=(0.45, 0.60, 0.34), moyen=(0.26, 0.42, 0.26), sombre=(0.115, 0.225, 0.16))
CHENE = dict(clair=(0.63, 0.73, 0.31), moyen=(0.41, 0.545, 0.21), sombre=(0.195, 0.305, 0.11))


def planche(P=None):
    from geo import Planche
    import arbres_textures as T
    P = P or Planche("arbres", 1024, 512)
    P.motif = {}

    def ec(cle, L, H, *a, **k):
        t = T.ecorce(L, H, *a, **k)
        t = np.concatenate([t, t[:, :L // 2]], 1)
        t = np.concatenate([t, t[:64]], 0)
        P.poser(cle, t)
        P.motif[cle] = (L, H)
    P.poser("epicea0", T.branche(164, 84, 1, **EPICEA))
    P.poser("epicea1", T.branche(164, 84, 2, **EPICEA))
    P.poser("epicea2", T.branche(84, 58, 3, **EPICEA))
    P.poser("fleche_epicea", T.fleche(30, 62, 5, **EPICEA))
    P.poser("chene0", T.bouquet(112, 3, nb=270, feuille=(6.2, 8.2), **CHENE))
    P.poser("chene1", T.bouquet(112, 4, nb=270, feuille=(6.2, 8.2), **CHENE))
    ec("ecorce_epicea", 48, 96, 7, (0.40, 0.335, 0.285), (0.175, 0.14, 0.115), (0.57, 0.50, 0.44), cretes=6, long=16, ecailles=0.55)
    ec("ecorce_chene", 64, 96, 6, (0.43, 0.35, 0.275), (0.155, 0.12, 0.092), (0.61, 0.53, 0.44), cretes=9, long=24, mousse=0.25)
    return P


# ------------------------------------------------------------------------------------------------ espèces et formes
def _chene(**k):
    return dict(dict(cartes=4, branches=5, ecart=1.6, creux=0.30, images=("chene0", "chene1"), ecorce="ecorce_chene"), **k)


ESPECES = {
    "epicea": (epicea, [dict(h=16.0, r=3.2, nu=1.0), dict(h=21.0, r=3.4, nu=1.6, serre=1.12), dict(h=12.0, r=2.6, nu=0.7), dict(h=7.5, r=1.9, nu=0.35, serre=0.95)]),
    "chene": (feuillu, [_chene(h=13.5, fourche=4.7, rt=8.6, centre=(0, 9.3, 0), axes=(4.5, 3.5, 4.5), masses=38, branches=6, R=1.36),
                        _chene(h=12, fourche=4.4, rt=7.0, centre=(0, 8.2, 0), axes=(3.7, 3.2, 3.7), masses=30),
                        _chene(h=7.5, fourche=2.7, rt=3.7, centre=(0, 5.3, 0), axes=(2.1, 2.0, 2.1), masses=11, branches=3, ecart=1.4, creux=0.15, R=1.22),
                        _chene(h=11, fourche=4.1, rt=8.2, centre=(0.4, 7.9, 0.2), axes=(3.9, 2.9, 3.5), masses=27, branches=6, penche=(1.0, 0.35), bosse=0.24)]),
}


# tons du feuillage, un par arbre (couleurs multipliées par le jeu : jamais plus clair que l'image)
TONS = {
    "epicea": [(0.96, 0.98, 0.96), (0.84, 0.90, 0.92), (1.00, 0.97, 0.80)],
    "chene": [(0.96, 0.97, 0.94), (0.85, 0.92, 0.86), (1.00, 0.93, 0.74)],
}
TEXTES = {"epicea": ("Épicéa", "Spruce tree", "Ель"), "chene": ("Chêne", "Oak tree", "Дуб")}


SOUCHES = {"epicea": "arbre_souche_epicea", "chene": "arbre_souche_chene"}


def taille(espece, h):
    return "buisson" if espece == "buisson" else "petit" if h < 8.5 else "moyen" if h < 13 else "grand" if h < 20.5 else "geant"


def fabriquer(P, espece, forme, ppb=10):
    """Les trois versions d'un arbre : {niveau: Morceau éclairé}, plus les cases. L'image de l'arbre entier est rangée dans la planche."""
    fab, formes = ESPECES[espece]
    g = 100 * list(ESPECES).index(espece) + 7 * forme + 3
    m = eclairer(fab(P, formes[forme], g))
    pres = couper(m)
    im, bo = portrait(P, m, ppb)
    cle = "portrait_%s_%d" % (espece, forme)
    P.poser(cle, im)
    pleines = [c for c, l in pres.items() if l]
    q = eclairer(fab(P, formes[forme], g, 1)) if formes[forme].get("loin", True) else Morceau()
    hb, lb = bo[3] - bo[2], bo[1] - bo[0]
    croix(q, P, cle, bo, (2 if lb > 62 else 1, max(1, int(math.ceil(hb / 76)))), k=0.96)
    loin = couper(q, pleines + [c for c in m.tronc if c not in pleines], 48)
    h = Morceau()
    h.tronc = m.tronc
    croix(h, P, cle, bo, (1, max(1, int(math.ceil(hb / 175)))))
    toutes = m.tronc + [c for c in pleines if c not in m.tronc]
    horizon = repartir(h.f, portee=104, dabord=toutes, seulement=toutes, essais=0)   # porté par la case la plus proche du milieu de l'arbre
    return dict(m=m, pres=pres, loin=loin, horizon=horizon, faces=(len(m.f), len(q.f), len(h.f)))
