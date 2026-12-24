#!/usr/bin/env python3
"""Courbes 2D des lames : splines, longueur d'arc, décalages, projection d'un point sur une courbe."""
import numpy as np
from scipy.interpolate import CubicSpline, PchipInterpolator
from scipy.spatial import cKDTree


class Courbe:
    """Courbe lisse passant par des points (s, h), paramétrée par sa longueur (0 à self.L)."""

    def __init__(self, pts, tendu=False, n=4000, brut=False):
        pts = np.asarray(pts, float)
        if brut:
            fin = pts
        else:
            d = np.r_[0, np.cumsum(np.maximum(1e-9, np.linalg.norm(np.diff(pts, axis=0), axis=1) ** (0.5 if not tendu else 1.0)))]
            f = (PchipInterpolator if tendu else CubicSpline)
            u = np.linspace(0, d[-1], n)
            fin = np.stack([f(d, pts[:, 0])(u), f(d, pts[:, 1])(u)], 1)
        l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(fin, axis=0), axis=1))]
        garde = np.r_[True, np.diff(l) > 1e-12]
        self.p, self.l = fin[garde], l[garde]
        self.L = float(self.l[-1])
        self._arbre = None

    def en(self, x):
        x = np.asarray(x, float)
        return np.stack([np.interp(x, self.l, self.p[:, 0]), np.interp(x, self.l, self.p[:, 1])], -1)

    def tangente(self, x, h=0.02):
        x = np.asarray(x, float)
        a, b = self.en(np.clip(x - h, 0, self.L)), self.en(np.clip(x + h, 0, self.L))
        d = b - a
        return d / np.linalg.norm(d, axis=-1, keepdims=True)

    def normale(self, x):
        """À gauche du sens de marche."""
        t = self.tangente(x)
        return np.stack([-t[..., 1], t[..., 0]], -1)

    def decale(self, d, x0=0.0, x1=None):
        """Courbe parallèle : d > 0 à gauche. d peut être une fonction de l'abscisse."""
        x = np.linspace(x0, self.L if x1 is None else x1, 1600)
        dd = d(x) if callable(d) else np.full_like(x, d)
        return Courbe(self.en(x) + self.normale(x) * dd[:, None], brut=True)

    def projette(self, q):
        """(abscisse, distance) du point de la courbe le plus proche de chaque point q (n, 2) ; distance signée : + à gauche."""
        if self._arbre is None:
            self._x = np.linspace(0, self.L, 6000)
            self._q = self.en(self._x)
            self._n = self.normale(self._x)
            self._arbre = cKDTree(self._q)
        q = np.asarray(q, float).reshape(-1, 2)
        _, i = self._arbre.query(q)
        d = q - self._q[i]
        s = np.sign((d * self._n[i]).sum(1))
        return self._x[i], np.linalg.norm(d, axis=1) * np.where(s == 0, 1, s)

    def coupe_s(self, s):
        """Hauteur h de la courbe à l'abscisse s (courbe qui avance toujours vers la droite)."""
        return np.interp(s, self.p[:, 0], self.p[:, 1])

    def decoupe(self, n, x0=0.0, x1=None, tol=None, lmin=0.18, lmax=1.2):
        """Bornes des tronçons : n morceaux d'égale longueur, ou serrés là où la courbe tourne (tol = flèche admise)."""
        x1 = self.L if x1 is None else x1
        if tol is None:
            return np.linspace(x0, x1, n + 1)
        b = [x0]
        while b[-1] < x1 - 1e-6:
            a = b[-1]
            lo, hi = lmin, lmax
            for _ in range(24):
                m = (lo + hi) / 2
                e = min(a + m, x1)
                t = np.linspace(a, e, 24)
                p = self.en(t)
                c = p[-1] - p[0]
                c = c / max(np.linalg.norm(c), 1e-9)
                fl = np.abs((p - p[0]) @ np.array([-c[1], c[0]])).max()
                if fl > tol:
                    hi = m
                else:
                    lo = m
            b.append(min(a + lo, x1))
        # reste trop petit : réparti
        k = len(b) - 1
        b = np.array(b)
        if k > 1 and b[-1] - b[-2] < 0.5 * (b[-2] - b[-3]):
            b = x0 + (b - x0)
            b = np.r_[b[:-2], (b[-3] + b[-1]) / 2 if k == 2 else b[-3] + (b[-1] - b[-3]) / 2, b[-1]]
        return b
