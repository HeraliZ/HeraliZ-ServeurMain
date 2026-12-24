"""Élagage du feuillage de près : retire les faces que d'autres cachent presque toujours (vues de 48 côtés, d'un joueur au sol ou en hauteur). Méthode mise au point par l'équipe
des versions de loin ; ici, elle paie le feuillage ajouté sous les couronnes."""
import math

import numpy as np
from numba import njit

TAILLE = 288
VUES = np.array([(math.radians(y + 7.5 * k), math.radians(p)) for k, p in enumerate((-38, -14, 6, 32)) for y in range(0, 360, 30)])      # d'en dessous, de face, d'un toit


@njit(cache=True)
def _vus(P, U, plein, taille, vues, c, r):
    """[vue, face] : points de l'image où cette face est la première devant l'œil."""
    n, (h, l) = len(P), plein.shape
    out, k = np.zeros((len(vues), n), np.int64), taille / (2 * r)
    for v in range(len(vues)):
        a, b = vues[v]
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
        for yy in range(taille):
            for xx in range(taille):
                if N[yy, xx] >= 0:
                    out[v, N[yy, xx]] += 1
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
