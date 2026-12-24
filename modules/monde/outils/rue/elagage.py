"""Élagage du feuillage de près : retire les faces que d'autres cachent presque toujours (vues de 48 côtés, d'un joueur au sol ou en hauteur). Méthode mise au point par l'équipe
des versions de loin ; ici, elle paie le feuillage ajouté sous les couronnes."""
import math

import numpy as np
from numba import njit

TAILLE = 288
VUES = np.array([(math.radians(y + 7.5 * k), math.radians(p)) for k, p in enumerate((-38, -14, 6, 32)) for y in range(0, 360, 30)])      # d'en dessous, de face, d'un toit


@njit(cache=True)
def _premieres(P, U, plein, taille, vue, c, r):
    """Image (taille x taille) du numéro de la première face devant l'œil, -1 pour le ciel. vue : (tour, hauteur du regard) en radians."""
    n, (h, l), k = len(P), plein.shape, taille / (2 * r)
    a, b = vue[0], vue[1]
    sa, ca, sb, cb = math.sin(a), math.cos(a), math.sin(b), math.cos(b)
    d = (sa * cb, sb, ca * cb)
    x = (ca, 0.0, -sa)
    y = (d[1] * x[2] - d[2] * x[1], d[2] * x[0] - d[0] * x[2], d[0] * x[1] - d[1] * x[0])
    Z, N = np.full((taille, taille), -1e9), np.full((taille, taille), -1, np.int64)
    for i in range(n):
        q = np.zeros((4, 3))
        for j in range(4):
            e0, e1, e2 = P[i, j, 0] - c[0], P[i, j, 1] - c[1], P[i, j, 2] - c[2]
            q[j, 0] = (e0 * x[0] + e1 * x[1] + e2 * x[2] + r) * k
            q[j, 1] = (e0 * y[0] + e1 * y[1] + e2 * y[2] + r) * k
            q[j, 2] = e0 * d[0] + e1 * d[1] + e2 * d[2]
        for t in range(1, 3):
            p0, p1, p2 = q[0], q[t], q[t + 1]
            det = (p1[0] - p0[0]) * (p2[1] - p0[1]) - (p2[0] - p0[0]) * (p1[1] - p0[1])
            if det <= 1e-9:                                          # vue de derrière
                continue
            x0, x1 = max(0, int(math.floor(min(p0[0], p1[0], p2[0]) - .5))), min(taille - 1, int(math.ceil(max(p0[0], p1[0], p2[0]) - .5)))
            y0, y1 = max(0, int(math.floor(min(p0[1], p1[1], p2[1]) - .5))), min(taille - 1, int(math.ceil(max(p0[1], p1[1], p2[1]) - .5)))
            for yy in range(y0, y1 + 1):
                for xx in range(x0, x1 + 1):
                    gx, gy = xx + .5 - p0[0], yy + .5 - p0[1]
                    s = (gx * (p2[1] - p0[1]) - (p2[0] - p0[0]) * gy) / det
                    w = ((p1[0] - p0[0]) * gy - gx * (p1[1] - p0[1])) / det
                    if s < 0 or w < 0 or s + w > 1:
                        continue
                    z = p0[2] + s * (p1[2] - p0[2]) + w * (p2[2] - p0[2])
                    if z <= Z[yy, xx]:
                        continue
                    u = U[i, 0, 0] + s * (U[i, t, 0] - U[i, 0, 0]) + w * (U[i, t + 1, 0] - U[i, 0, 0])
                    o = U[i, 0, 1] + s * (U[i, t, 1] - U[i, 0, 1]) + w * (U[i, t + 1, 1] - U[i, 0, 1])
                    if not plein[min(h - 1, max(0, int(o))), min(l - 1, max(0, int(u)))]:
                        continue
                    Z[yy, xx], N[yy, xx] = z, i
    return N


@njit(cache=True)
def _vus(P, U, plein, taille, vues, c, r):
    """[vue, face] : points de l'image où cette face est la première devant l'œil."""
    out = np.zeros((len(vues), len(P)), np.int64)
    for v in range(len(vues)):
        N = _premieres(P, U, plein, taille, vues[v], c, r)
        for yy in range(taille):
            for xx in range(taille):
                if N[yy, xx] >= 0:
                    out[v, N[yy, xx]] += 1
    return out


@njit(cache=True)
def _iles(N, trou):
    """Numéro d'île de chaque point peint (-1 : ciel) ; deux points séparés de « trou » points au plus sont de la même île. Renvoie aussi la grandeur de chaque île."""
    h, l = N.shape
    I, pile, tailles = np.full((h, l), -1, np.int64), np.empty(h * l, np.int64), []
    for y0 in range(h):
        for x0 in range(l):
            if N[y0, x0] < 0 or I[y0, x0] >= 0:
                continue
            k, n, taille = len(tailles), 1, 0
            pile[0], I[y0, x0] = y0 * l + x0, k
            while n:
                n -= 1
                y, x = pile[n] // l, pile[n] % l
                taille += 1
                for b in range(max(0, y - trou), min(h, y + trou + 1)):
                    for a in range(max(0, x - trou), min(l, x + trou + 1)):
                        if N[b, a] >= 0 and I[b, a] < 0:
                            I[b, a] = k
                            pile[n] = b * l + a
                            n += 1
            tailles.append(taille)
    return I, np.array(tailles + [0])


COTES = np.array([(math.radians(y), math.radians(p)) for p in (-30, -12, -3, 8, 30, 80) for y in range(0, 360, 15 if p < 60 else 90)])      # d'où l'on cherche des feuilles détachées


def seules(P, U, plein, vue, c, r, trou=2, petite=5):
    """Image des premières faces vues, et les points qui flottent : ni rattachés au plus grand morceau, ni posés sur le sol (la tige d'un buisson)."""
    N = _premieres(P, U, plein, TAILLE, vue, c, r)
    I, n = _iles(N, trou)
    k = np.unique(I[N >= 0])
    if len(k) < 2:
        return N, np.zeros(N.shape, bool)
    sol = np.append(P[:, :, 1].min(1) <= 0.15, False)
    poses = set(np.unique(I[(N >= 0) & sol[N]]))
    return N, np.isin(I, [i for i in k if i != n.argmax() and n[i] >= petite and i not in poses])


def detachees(faces, planche, trou=2, petite=5):
    """[face] : points, sur la pire des vues, que cette face (feuillage ou bois) peint dans un morceau détaché de l'arbre : un trait, une touffe ou un bâton seul dans le ciel."""
    P = np.array([[f.p[i] for i in (0, 1, 2, len(f.p) - 1)] for f in faces], float) / 16
    U = np.array([[f.uv[i] for i in (0, 1, 2, len(f.p) - 1)] for f in faces], float)
    q = P.reshape(-1, 3)
    c = (q.min(0) + q.max(0)) / 2
    r = float(np.linalg.norm(q - c, axis=1).max()) + .05
    out = np.zeros(len(faces), np.int64)
    for v in COTES:
        N, s = seules(P, U, planche.a[..., 3] >= 0.5, v, c, r, trou, petite)
        out = np.maximum(out, np.bincount(N[s], minlength=len(faces)))
    return out


TRANCHE = 0.20                                                           # une carte vue à moins de onze degrés de son plan n'est plus des feuilles, c'est une lame


def _elargir(m, k):
    """Image pleine élargie de k points de chaque côté."""
    for a in (0, 1):
        t = np.cumsum(np.pad(m.astype(np.int32), [(k + 1, k) if i == a else (0, 0) for i in (0, 1)]), a)
        n = m.shape[a]
        m = np.take(t, np.arange(2 * k + 1, 2 * k + 1 + n), a) - np.take(t, np.arange(n), a) > 0
    return m


def pointes(faces, planche, trace=None):
    """[face] : points, sur la pire des vues, qu'une carte de feuilles vue par la tranche peint hors de la couronne : une pointe ou une lame, là où un arbre a des feuilles.
    La couronne : ce que l'on voit sans ces cartes, sans ses parties plus fines qu'un tiers de bloc, élargie d'autant."""
    P = np.array([[f.p[i] for i in (0, 1, 2, len(f.p) - 1)] for f in faces], float) / 16
    U = np.array([[f.uv[i] for i in (0, 1, 2, len(f.p) - 1)] for f in faces], float)
    n = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    feuille = np.array([getattr(f, "vers", None) is not None for f in faces])
    q = P.reshape(-1, 3)
    c = (q.min(0) + q.max(0)) / 2
    r = float(np.linalg.norm(q - c, axis=1).max()) + .05
    e, out = TAILLE / (2 * r), np.zeros(len(faces))
    k = max(1, int(round(e / 6)))
    for v in COTES[(COTES[:, 1] > -0.3) & (COTES[:, 1] < 0.6)]:
        y, p = v
        oeil = np.array([math.sin(y) * math.cos(p), math.sin(p), math.cos(y) * math.cos(p)])
        tranche = np.append(feuille & (np.abs(n @ oeil) < TRANCHE), False)
        N = _premieres(P, U, planche.a[..., 3] >= 0.5, TAILLE, v, c, r)
        plein = (N >= 0) & ~tranche[N]
        gras = _elargir(~_elargir(~plein, k), 3 * k)
        s = (N >= 0) & tranche[N] & ~gras
        b = np.bincount(N[s], minlength=len(faces)) / e ** 2             # en blocs carrés
        if trace is not None:
            trace.append((b.max(), v, N, s))
        out = np.maximum(out, b)
    return out


def garder(faces, planche, budget=0.06, visible=0.20, tours=4, fixes=None):
    """Numéros des faces à garder ; budget : part de tout ce que l'on voit qui peut changer de main (la face d'à côté, juste derrière, prend la place) ;
    fixes : faces retirées seulement si on ne les voit jamais (le bois : une branche en moins ouvrirait un trou dans la fourche)."""
    P = np.array([[f.p[i] for i in (0, 1, 2, len(f.p) - 1)] for f in faces], float) / 16
    U = np.array([[f.uv[i] for i in (0, 1, 2, len(f.p) - 1)] for f in faces], float)
    plein = planche.a[..., 3] >= 0.5
    a, b, d = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0], P[:, 3] - P[:, 0]
    aire = .5 * np.linalg.norm(np.cross(a, b), axis=1) + .5 * np.linalg.norm(np.cross(b, d), axis=1)
    q = P.reshape(-1, 3)
    c = (q.min(0) + q.max(0)) / 2
    r = float(np.linalg.norm(q - c, axis=1).max()) + .05
    k, reste, total = TAILLE / (2 * r), np.arange(len(P)), None
    for _ in range(tours):
        v = _vus(P[reste], U[reste], plein, TAILLE, VUES, c, r)
        s = aire[reste]
        total = total or v.sum()
        note = v.sum(0) / (s + .02)
        note[(v / (s * k * k + 1e-9)).max(0) > visible] = np.inf          # bien vue d'au moins un côté : gardée
        if fixes is not None:
            note[fixes[reste] & (v.sum(0) > 0)] = np.inf
        o = np.argsort(note)
        n = int(((np.cumsum(v.sum(0)[o]) < budget / tours * total) & np.isfinite(note[o])).sum())
        reste = np.delete(reste, o[:n])
    return reste, aire
