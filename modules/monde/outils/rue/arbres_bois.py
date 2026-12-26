"""Bois des arbres modelés : troncs (droits, courbes, noueux, à contreforts), branches, cases et collisions du tronc, souches. Unités : pixels de modèle, pied en (8, 0, 8)."""
import math

import numpy as np

from geo import Face


SOL = -12                                                              # bas des troncs (px), sous la surface du sol


def rond(az):
    """Clarté d'une paroi verticale d'azimut az (0 = devant, +z), en continu : le tronc paraît rond quel que soit le sens de pose."""
    return 0.74 + 0.10 * math.cos(az - 0.5)


def tube(m, P, cle, pts, rayons, n, tour=1.0, v0=0.0, ech=2.0, clair=1.0, phase=0.0, bosses=0.0, lobes=0, alea=None):
    """Tronc ou branche : section à n côtés le long de pts ; l'écorce se répète (tour : nombre d'images sur le tour, ech : points d'image par pixel en hauteur).
    bosses : irrégularité de la section (tronc noueux) ; lobes : nombre de contreforts au pied (premiers anneaux plus larges par endroits). Renvoie les anneaux."""
    x, y, L, H = P.lieux[cle]                                         # image rangée plus grande que son motif : un pan ne sort jamais de l'image
    Lu, Hu = P.motif[cle]
    p, r = np.array(pts, float), np.array(rayons, float)
    t = np.gradient(p, axis=0)
    t /= np.linalg.norm(t, axis=1, keepdims=True)
    ref = np.array([0, 0, 1.0]) if abs(t[0][1]) > 0.7 else np.array([0, 1.0, 0])
    a = np.cross(ref, t[0])
    a /= np.linalg.norm(a)
    q = alea if alea is not None else np.random.default_rng(1)
    k = np.ones((len(p), n))
    if bosses:
        k = k + bosses * q.normal(0, 1, (len(p), n)).clip(-1.6, 1.6)
        k = (k + np.roll(k, 1, 1) * 0.5) / 1.5
    if lobes:                                                         # contreforts : quelques pans s'écartent au pied
        haut = np.full(n, 0.06)
        haut[(np.round(np.arange(lobes) * n / lobes).astype(int) + int(q.integers(n))) % n] = q.uniform(0.24, 0.44, lobes)
        for i in range(len(p)):
            k[i] += haut * min(1.0, max(0.0, 1 - (p[i][1] + 4) / 18.0)) ** 1.4
    anneaux = []
    for i in range(len(p)):
        a = a - t[i] * (a @ t[i])
        a /= np.linalg.norm(a)
        b = np.cross(a, t[i])
        l = []
        for j in range(n):
            w = 2 * math.pi * j / n + phase
            d = a * math.sin(w) + b * math.cos(w)
            l.append((p[i] + d * r[i] * k[i, j], d))
        anneaux.append(l)
    v, pan = v0, Lu * tour / n
    for i in range(len(p) - 1):
        h = np.linalg.norm(p[i + 1] - p[i]) * ech
        vs = v % Hu
        h = min(h, H - vs)
        for j in range(n):
            (A, da), (B, db), (C, dc), (D, dd) = anneaux[i + 1][j], anneaux[i][j], anneaux[i][(j + 1) % n], anneaux[i + 1][(j + 1) % n]
            u = (j * pan) % Lu
            u1 = min(u + pan, L)
            uv = [(x + u, y + vs), (x + u, y + vs + h), (x + u1, y + vs + h), (x + u1, y + vs)]
            f = Face([A, B, C, D], uv)
            q4, dirs = [A, B, C, D], [da, db, dc, dd]
            if f.normale() @ ((A + B + C + D) / 4 - (p[i] + p[i + 1]) / 2) < 0:
                q4, uv, dirs = q4[::-1], uv[::-1], dirs[::-1]
            vc = [[clair * (rond(math.atan2(e[0], e[2])) * (1 - abs(e[1])) + abs(e[1]) * (0.95 if e[1] > 0 else 0.62))] * 3 for e in dirs]
            m.bois(q4, uv, vc)
        v += h
    return [np.array([p for p, _ in l]) for l in anneaux]


def ligne(points):
    """Axe d'un tronc : passe en douceur par les points (hauteur, dx, dz) en blocs ; y en pixels -> centre en pixels."""
    q = np.array(points, float) * 16.0
    ys, p = q[:, 0], np.zeros((len(q), 2))
    for i in range(len(q)):
        a, b = max(0, i - 1), min(len(q) - 1, i + 1)
        p[i] = (q[b, 1:] - q[a, 1:]) / max(ys[b] - ys[a], 1e-6)

    def axe(y):
        i = int(np.clip(np.searchsorted(ys, y) - 1, 0, len(q) - 2))
        h = ys[i + 1] - ys[i]
        t = float(np.clip((y - ys[i]) / h, 0, 1))
        c = (2 * t ** 3 - 3 * t * t + 1) * q[i, 1:] + (t ** 3 - 2 * t * t + t) * h * p[i] + (3 * t * t - 2 * t ** 3) * q[i + 1, 1:] + (t ** 3 - t * t) * h * p[i + 1]
        if y < ys[0]:
            c = q[0, 1:]
        return np.array([8 + c[0], y, 8 + c[1]])
    return axe


def anneaux_tronc(F, pas=31.0):
    """Hauteurs des anneaux d'un tronc de 0 à F pixels : serrés au pied, puis réguliers, tous les 2 blocs au plus (chaque pan tient à portée d'une case).
    Le pied s'enfonce de trois quarts de bloc : dans une pente, il ne flotte pas du côté du vide."""
    n = max(1, int(math.ceil((F - 16) / pas)))
    return [SOL, 4, 16] + [16 + (F - 16) * (i + 1) / n for i in range(n)]


def cases_tronc(tiges, haut):
    """(cases, {case: collision}) : toutes les cases que touchent vraiment les tiges, de bas en haut, le pied (0, 0, 0) d'abord. tiges : [(axe, hauteurs, rayons)]."""
    o = {}
    for axe, ys, rs in tiges:
        for j in range(int(math.ceil(min(haut, ys[-1]) / 16 - 1e-6))):
            y = min(16 * j + 8, ys[-1])
            c, r = axe(y), max(float(np.interp(y, ys, rs)) * 0.90, 2.4 if j < 3 else 0)      # jusqu'à 3 blocs de haut, le tronc a toujours un corps : la hache et les balles le touchent
            milieu = (int(math.floor(c[0] / 16)), j, int(math.floor(c[2] / 16)))
            for i in range(int(math.floor((c[0] - r) / 16)), int(math.floor((c[0] + r) / 16)) + 1):
                for k in range(int(math.floor((c[2] - r) / 16)), int(math.floor((c[2] + r) / 16)) + 1):
                    b = [max(0, c[0] - r - 16 * i), max(0, c[2] - r - 16 * k), min(16, c[0] + r - 16 * i), min(16, c[2] + r - 16 * k)]
                    q = (i, j, k)
                    if q == milieu and r < 2.0:
                        o.setdefault(q, None)
                    elif q == milieu or (r >= 2.0 and b[2] - b[0] > 2.6 and b[3] - b[1] > 2.6):
                        v = o.get(q)
                        o[q] = b if v is None else [min(v[0], b[0]), min(v[1], b[1]), max(v[2], b[2]), max(v[3], b[3])]
    if (0, 0, 0) not in o:                                             # tronc très penché : le pied reste la première case
        r = max(2.0, float(tiges[0][2][0]) * 0.8)
        o[(0, 0, 0)] = [max(0, 8 - r), max(0, 8 - r), min(16, 8 + r), min(16, 8 + r)]
    l = sorted(o, key=lambda q: (q[1], abs(q[0]) + abs(q[2]), q))
    return l, {q: [round(o[q][0], 1), 0, round(o[q][1], 1), round(o[q][2], 1), 16, round(o[q][3], 1)] for q in l if o[q] is not None}


def decouper(pts, rayons):
    """Coupe en deux les tronçons trop longs : un pan doit tenir à portée d'une case."""
    p, r = list(pts), list(rayons)
    i = 0
    while i < len(p) - 1:
        if np.linalg.norm(p[i + 1] - p[i]) > 34 - max(r[i], r[i + 1]):
            p.insert(i + 1, (p[i] + p[i + 1]) / 2)
            r.insert(i + 1, (r[i] + r[i + 1]) / 2)
        else:
            i += 1
    return p, r


def courbe(a, b, tire, n):
    """Branche courbe de a à b, en n tronçons : part dans la direction « tire »."""
    a, b, c = np.array(a, float), np.array(b, float), np.array(a, float) + np.array(tire, float)
    return [a * (1 - t) ** 2 + 2 * c * t * (1 - t) + b * t * t for t in np.linspace(0, 1, n + 1)]


def branche_libre(m, P, cle, dep, vers, L, r0, r, n=3, cotes=4, tordu=0.35, r1=0.25, monte=0.10):
    """Branche qui part un peu de travers : chaque tronçon change de direction. Renvoie ses points."""
    d = np.array(vers, float)
    d /= np.linalg.norm(d)
    p, pts = np.array(dep, float), [np.array(dep, float)]
    n = max(n, int(math.ceil(L / 32.0)))
    for i in range(n):
        d = d + r.normal(0, tordu, 3) * (1.0 if i else 0.3) + np.array([0, monte, 0])
        d /= np.linalg.norm(d)
        p = p + d * L / n
        pts.append(p.copy())
    tube(m, P, cle, *decouper(pts, np.linspace(r0, max(0.45, r0 * r1), n + 1)), cotes, tour=1.0 if r0 > 2 else 0.5, v0=r.uniform(0, 60), clair=0.96)
    return pts


def rompu(m, P, eco, coupe, bord, vers, r, haut=14.0, fond=0.5, cote=None):
    """Bois rompu au bout d'un tronc (bord : points du dernier anneau, vers : sens de l'axe) : éclats de hauteurs inégales, bois clair à l'intérieur.
    cote : les éclats les plus longs sont de ce côté-là."""
    n, c = len(bord), bord.mean(0)
    vers = np.array(vers, float) / np.linalg.norm(vers)
    h = haut * r.uniform(0.10, 1.0, n) ** 1.3
    if cote is not None:
        k = (bord - c) @ np.array(cote, float)
        h *= 0.35 + 0.90 * (k - k.min()) / max(np.ptp(k), 1e-6)
    cime = c + (bord - c) * 0.90 + vers * h[:, None]
    creux = c + vers * h.min() * fond
    x, y, L, H = P.lieux[eco]
    X, Y, A, B = P.lieux[coupe]
    pan = min(L, P.motif[eco][0]) / n
    for j in range(n):
        k = (j + 1) % n
        q = [cime[j], bord[j], bord[k], cime[k]]
        uv = [(x + pan * j, y + 2), (x + pan * j, y + 2 + 2 * h[j]), (x + pan * (j + 1), y + 2 + 2 * h[k]), (x + pan * (j + 1), y + 2)]
        nn = np.cross(q[1] - q[0], q[2] - q[0])
        d = (bord[j] + bord[k]) / 2 - c
        if nn @ d < 0:
            q, uv = q[::-1], uv[::-1]
        m.bois(q, uv, [[rond(math.atan2(d[0], d[2]))] * 3] * 4)
        w0, w1 = 2 * math.pi * j / n, 2 * math.pi * k / n
        q = [creux, cime[j], cime[k]]
        uv = [(X + A / 2, Y + B / 2), (X + A / 2 + math.cos(w0) * (A / 2 - 1), Y + B / 2 + math.sin(w0) * (B / 2 - 1)), (X + A / 2 + math.cos(w1) * (A / 2 - 1), Y + B / 2 + math.sin(w1) * (B / 2 - 1))]
        if np.cross(q[1] - q[0], q[2] - q[0]) @ (vers * 0.3 - d / np.linalg.norm(d)) < 0:
            q, uv = [q[0], q[2], q[1]], [uv[0], uv[2], uv[1]]
        m.bois(q, uv, [[0.62] * 3, [0.94] * 3, [0.94] * 3])


def souche(m, P, eco, coupe, axe, rs, ys, g, lobes=4, bosses=0.04, n=8, h=8.0, v0=0.0):
    """Tronc coupé franc à h pixels du sol : même écorce, mêmes contreforts, dessus en bois clair avec ses cernes."""
    q = np.random.default_rng(g)
    r_ = lambda y: float(np.interp(y, ys, rs))  # noqa: E731
    a = len(m.f)
    tube(m, P, eco, [axe(SOL), axe(4), axe(h)], [r_(SOL), r_(4), r_(h) * 1.02], n, tour=2.0 if r_(4) > 6 and v0 == 0 else 1.0, v0=v0, lobes=lobes, bosses=bosses, alea=q)
    haut = [f.p[np.argsort(f.p[:, 1])[-2:]] for f in m.f[a + n:a + 2 * n]]    # bord du haut : les points du dernier anneau
    pts = np.unique(np.round(np.concatenate(haut), 3), axis=0)
    c = pts.mean(0)
    pts = pts[np.argsort(np.arctan2(pts[:, 0] - c[0], pts[:, 2] - c[2]))]
    x, y, L, H = P.lieux[coupe]
    R = np.hypot(pts[:, 0] - c[0], pts[:, 2] - c[2]).max()
    uv = lambda p: (x + L / 2 + (p[0] - c[0]) / R * (L / 2 - 1), y + H / 2 + (p[2] - c[2]) / R * (H / 2 - 1))  # noqa: E731
    for i in range(1, len(pts) - 1, 2):                                  # polygone en quadrilatères
        l = [pts[0], pts[i], pts[i + 1]] + ([pts[i + 2]] if i + 2 < len(pts) else [])
        f = Face(l, [uv(p) for p in l])
        if f.normale()[1] < 0:
            l = l[::-1]
        m.bois(l, [uv(p) for p in l], [[0.98] * 3] * len(l))
    return m
