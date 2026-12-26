"""Objets tournés (fûts, jarres, lanternes) : peau légère à n pans et vrai volume lisse pour la photo."""
import math

import numpy as np


def cercle(r, y, n, dec=0.5, c=(8.0, 8.0)):
    return [(c[0] + r * math.cos(2 * math.pi * (i - dec) / n), y, c[1] + r * math.sin(2 * math.pi * (i - dec) / n)) for i in range(n)]


def bandes(nom, prof, n, dec=0.5, c=(8.0, 8.0), dedans=False):
    """{nom_k_i: 4 points} : un anneau par couple de (rayon, y) successifs, du haut vers le bas, vu du dehors. Rayon nul : triangle."""
    P = {}
    for k, ((r0, y0), (r1, y1)) in enumerate(zip(prof, prof[1:])):
        A, B = cercle(r0, y0, n, dec, c), cercle(r1, y1, n, dec, c)
        for i in range(n):
            j = (i + 1) % n
            q = [A[j], B[j], B[i], A[i]]
            P[f"{nom}{k}_{i}"] = q[::-1] if dedans else q
    return P


def disque(nom, r, y, n, dec=0.5, c=(8.0, 8.0), haut=True):
    """Polygone plein en quadrilatères, vu du dessus (ou du dessous)."""
    v = cercle(r, y, n, dec, c)
    P = {}
    for j in range((n - 2) // 2):
        q = [v[j], v[j + 1], v[n - 2 - j], v[n - 1 - j]]
        p = np.array(q, float)
        if (np.cross(p[1] - p[0], p[2] - p[1])[1] > 0) != haut:
            q = q[::-1]
        P[f"{nom}_{j}"] = q
    return P


def tourne(A, prof, m, n=96, c=(8.0, 8.0), lisse=True, fil="y"):
    """Solide de révolution lisse : prof = [(rayon, y)]."""
    p, f = [], []
    for r, y in prof:
        p += [(c[0] + r * math.cos(2 * math.pi * i / n), y, c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for j in range(len(prof) - 1):
        for i in range(n):
            a, b = j * n + i, j * n + (i + 1) % n
            f.append((a, b, b + n, a + n))
    return A.forme(p, f, m, fil, lisse=lisse)


def adouci(prof, k=6):
    """Profil lissé (Catmull-Rom) : la photo est ronde là où la peau est à pans."""
    q = [np.array(v, float) for v in prof]
    q = [2 * q[0] - q[1]] + q + [2 * q[-1] - q[-2]]
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1:i + 3]
        for t in np.linspace(0, 1, k, endpoint=False):
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    out.append(tuple(q[-2]))
    return [(max(0.0, float(r)), float(y)) for r, y in out]


def poser_facettes(o, P, uniques, ordre=None, **k):
    """Ajoute les facettes P à l'objet ; uniques = {préfixe: nombre d'images différentes} (les suivantes reprennent les mêmes)."""
    for n, p in P.items():
        g, _, i = n.rpartition("_")
        u = uniques.get(g)
        q = dict(k)
        if u and i.isdigit() and int(i) >= u:
            q["pareil"] = f"{g}_{int(i) % u}"
        o.F(n, p, **q)
