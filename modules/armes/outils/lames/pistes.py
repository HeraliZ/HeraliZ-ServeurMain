#!/usr/bin/env python3
"""Pistes d'animation : clés posées à la main, courbes lisses (vitesse continue), arrêts francs là où on les demande.

Une clé : (temps, valeur[, élan]). élan : part de la vitesse naturelle gardée au passage de la clé (1 = on passe sans
s'arrêter, 0 = la pose est tenue, > 1 = coup de fouet). Les rotations suivent la même règle, sur des quaternions."""
import bisect
import math

import numpy as np

import moteur as M


def normer(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


# --- quaternions (w, x, y, z)


def q_de_mat(r):
    t = np.trace(r)
    if t > 0:
        s = math.sqrt(t + 1.0) * 2
        q = [0.25 * s, (r[2, 1] - r[1, 2]) / s, (r[0, 2] - r[2, 0]) / s, (r[1, 0] - r[0, 1]) / s]
    else:
        i = int(np.argmax(np.diag(r)))
        j, k = (i + 1) % 3, (i + 2) % 3
        s = math.sqrt(max(1e-12, r[i, i] - r[j, j] - r[k, k] + 1.0)) * 2
        q = [0.0] * 4
        q[0] = (r[k, j] - r[j, k]) / s
        q[1 + i] = 0.25 * s
        q[1 + j] = (r[j, i] + r[i, j]) / s
        q[1 + k] = (r[k, i] + r[i, k]) / s
    q = np.array(q)
    return q / np.linalg.norm(q)


def mat_de_q(q):
    w, x, y, z = q / np.linalg.norm(q)
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)],
                     [2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)],
                     [2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)]])


def q_mul(a, b):
    w1, x1, y1, z1 = a
    w2, x2, y2, z2 = b
    return np.array([w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2, w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2,
                     w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2])


def q_inv(q):
    return np.array([q[0], -q[1], -q[2], -q[3]])


def q_log(q):
    """Vecteur rotation (radians) du quaternion unité, par le chemin le plus court."""
    if q[0] < 0:
        q = -q
    n = np.linalg.norm(q[1:])
    if n < 1e-9:
        return 2 * q[1:]
    return 2 * math.atan2(n, q[0]) * q[1:] / n


def q_exp(v):
    a = np.linalg.norm(v)
    if a < 1e-9:
        return np.array([1.0, *(np.asarray(v) / 2)])
    return np.array([math.cos(a / 2), *(math.sin(a / 2) * np.asarray(v) / a)])


# --- pistes


class Piste:
    """Nombre ou vecteur dans le temps."""

    def __init__(self, cles):
        self.t = [float(c[0]) for c in cles]
        self.v = [np.atleast_1d(np.asarray(c[1], float)) for c in cles]
        e = [float(c[2]) if len(c) > 2 else 1.0 for c in cles]
        n = len(cles)
        self.m = []
        for i in range(n):
            if i == 0 or i == n - 1:
                j, k = (0, 1) if i == 0 else (n - 2, n - 1)
                pente = (self.v[k] - self.v[j]) / (self.t[k] - self.t[j]) if n > 1 else 0 * self.v[0]
                el = e[i] if len(cles[i]) > 2 else 0.0          # par défaut, départ et arrivée arrêtés
                self.m.append(pente * el)
                continue
            h0, h1 = self.t[i] - self.t[i - 1], self.t[i + 1] - self.t[i]
            d0, d1 = (self.v[i] - self.v[i - 1]) / h0, (self.v[i + 1] - self.v[i]) / h1
            self.m.append((d0 * h1 + d1 * h0) / (h0 + h1) * e[i])

    def en(self, t):
        T = self.t
        if t <= T[0]:
            return self.v[0]
        if t >= T[-1]:
            return self.v[-1]
        i = bisect.bisect_right(T, t) - 1
        h = T[i + 1] - T[i]
        u = (t - T[i]) / h
        u2, u3 = u * u, u * u * u
        return ((2 * u3 - 3 * u2 + 1) * self.v[i] + (u3 - 2 * u2 + u) * h * self.m[i]
                + (-2 * u3 + 3 * u2) * self.v[i + 1] + (u3 - u2) * h * self.m[i + 1])

    def nombre(self, t):
        return float(self.en(t)[0])


class PisteRot:
    """Orientation dans le temps (matrices 3 x 3 en clés)."""

    def __init__(self, cles):
        self.t = [float(c[0]) for c in cles]
        self.q = [q_de_mat(np.asarray(c[1], float)) for c in cles]
        for i in range(1, len(self.q)):
            if self.q[i] @ self.q[i - 1] < 0:
                self.q[i] = -self.q[i]
        e = [float(c[2]) if len(c) > 2 else 1.0 for c in cles]
        n = len(cles)
        d = [q_log(q_mul(q_inv(self.q[i]), self.q[i + 1])) / (self.t[i + 1] - self.t[i]) for i in range(n - 1)]
        self.w = []
        for i in range(n):
            if n == 1:
                self.w.append(np.zeros(3))
            elif i == 0 or i == n - 1:
                el = e[i] if len(cles[i]) > 2 else 0.0
                self.w.append((d[0] if i == 0 else d[-1]) * el)
            else:
                h0, h1 = self.t[i] - self.t[i - 1], self.t[i + 1] - self.t[i]
                self.w.append((d[i - 1] * h1 + d[i] * h0) / (h0 + h1) * e[i])

    def q_en(self, t):
        T = self.t
        if t <= T[0]:
            return self.q[0]
        if t >= T[-1]:
            return self.q[-1]
        i = bisect.bisect_right(T, t) - 1
        h = T[i + 1] - T[i]
        u = (t - T[i]) / h
        w1, w3 = self.w[i] * h / 3, self.w[i + 1] * h / 3
        w2 = q_log(q_mul(q_mul(q_inv(q_exp(w1)), q_mul(q_inv(self.q[i]), self.q[i + 1])), q_inv(q_exp(w3))))
        b1, b2, b3 = 1 - (1 - u) ** 3, 3 * u * u - 2 * u ** 3, u ** 3
        return q_mul(q_mul(q_mul(self.q[i], q_exp(w1 * b1)), q_exp(w2 * b2)), q_exp(w3 * b3))

    def en(self, t):
        return mat_de_q(self.q_en(t))


def repere(d, f):
    """Orientation d'une lame : d = direction vers la pointe, f = direction du tranchant (redressée). Colonnes : images des axes
    s, h, e du repère de la lame (h = dos)."""
    s = normer(d)
    h = -np.asarray(f, float)
    h = normer(h - s * (h @ s))
    return np.stack([s, h, np.cross(s, h)], 1)


def repere_bras(d, x):
    """Orientation d'un bras : d = direction du coude vers le poing, x = côté droit du bras (redressé). Colonnes : x, y, z."""
    y = normer(d)
    x = np.asarray(x, float)
    x = normer(x - y * (x @ y))
    return np.stack([x, y, np.cross(x, y)], 1)
