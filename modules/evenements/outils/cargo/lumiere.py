"""Carte d'éclairage du cargo. Chaque face a son petit carré de points dans une image à part (une face de n × m blocs : assez de points pour des flaques de lumière et des ombres douces ;
une petite face : 2 × 2, c'est-à-dire un par sommet). Les coordonnées tombent au centre des points : aucune bavure d'une face à l'autre, aucune couture.
Lancer de rayons : lampes (ombres douces), ciel vu par les ouvertures, un rebond de lumière sur ce qui entoure, ombre de contact.
Points : R lampes, V ciel, B contact, A chaleur de la lumière des lampes."""
import math

import numba as nb
import numpy as np

from forme import _arbre


@nb.njit(cache=True, fastmath=True)
def premier(T, nlo, nhi, deb, fin, droite, ordre, o0, o1, o2, d0, d1, d2, tmax, court):
    """Premier triangle touché : (indice, distance, u, v) ; court : n'importe lequel suffit."""
    i0, i1, i2 = 1 / (d0 if abs(d0) > 1e-9 else 1e-9), 1 / (d1 if abs(d1) > 1e-9 else 1e-9), 1 / (d2 if abs(d2) > 1e-9 else 1e-9)
    pile = np.empty(72, np.int32)
    pile[0] = 0
    n = 1
    bt, bu, bv, bi = tmax, 0.0, 0.0, -1
    while n:
        n -= 1
        k = pile[n]
        a, b = (nlo[k, 0] - o0) * i0, (nhi[k, 0] - o0) * i0
        t0, t1 = min(a, b), max(a, b)
        a, b = (nlo[k, 1] - o1) * i1, (nhi[k, 1] - o1) * i1
        t0, t1 = max(t0, min(a, b)), min(t1, max(a, b))
        a, b = (nlo[k, 2] - o2) * i2, (nhi[k, 2] - o2) * i2
        t0, t1 = max(t0, min(a, b)), min(t1, max(a, b))
        if t1 < max(t0, 0) or t0 > bt:
            continue
        if droite[k]:
            g = droite[k]
            # le plus proche d'abord
            ax = 0
            da = (nlo[g, 0] + nhi[g, 0]) * d0 + (nlo[g, 1] + nhi[g, 1]) * d1 + (nlo[g, 2] + nhi[g, 2]) * d2
            db = (nlo[g + 1, 0] + nhi[g + 1, 0]) * d0 + (nlo[g + 1, 1] + nhi[g + 1, 1]) * d1 + (nlo[g + 1, 2] + nhi[g + 1, 2]) * d2
            if da < db:
                pile[n], pile[n + 1] = g + 1, g
            else:
                pile[n], pile[n + 1] = g, g + 1
            n += 2
            continue
        for i in range(deb[k], fin[k]):
            t = ordre[i]
            e10, e11, e12 = T[t, 3], T[t, 4], T[t, 5]
            e20, e21, e22 = T[t, 6], T[t, 7], T[t, 8]
            p0, p1, p2 = d1 * e22 - d2 * e21, d2 * e20 - d0 * e22, d0 * e21 - d1 * e20
            det = e10 * p0 + e11 * p1 + e12 * p2
            if abs(det) < 1e-9:
                continue
            f = 1 / det
            s0, s1, s2 = o0 - T[t, 0], o1 - T[t, 1], o2 - T[t, 2]
            u = (s0 * p0 + s1 * p1 + s2 * p2) * f
            if u < 0 or u > 1:
                continue
            q0, q1, q2 = s1 * e12 - s2 * e11, s2 * e10 - s0 * e12, s0 * e11 - s1 * e10
            v = (d0 * q0 + d1 * q1 + d2 * q2) * f
            if v < 0 or u + v > 1:
                continue
            w = (e20 * q0 + e21 * q1 + e22 * q2) * f
            if 1e-4 < w < bt:
                bt, bu, bv, bi = w, u, v, t
                if court:
                    return bi, bt, bu, bv
    return bi, bt, bu, bv


@nb.njit(cache=True)
def _points(P, N, W, H, X, Y, n):
    """Position et normale de chaque point de la carte."""
    p, m, a = np.zeros((n, 3), np.float32), np.zeros((n, 3), np.float32), np.zeros((n, 2), np.int32)
    k = 0
    for q in range(len(P)):
        for j in range(H[q]):
            for i in range(W[q]):
                s, t = i / (W[q] - 1), j / (H[q] - 1)           # sommet 0 : (0,0), 1 : (1,0), 2 : (1,1), 3 : (0,1)
                if s >= t:
                    w0, w1, w2, w3 = 1 - s, s - t, t, 0.0
                else:
                    w0, w1, w2, w3 = 1 - t, 0.0, s, t - s
                for d in range(3):
                    p[k, d] = P[q, 0, d] * w0 + P[q, 1, d] * w1 + P[q, 2, d] * w2 + P[q, 3, d] * w3
                    m[k, d] = N[q, 0, d] * w0 + N[q, 1, d] * w1 + N[q, 2, d] * w2 + N[q, 3, d] * w3
                l = math.sqrt(m[k, 0] ** 2 + m[k, 1] ** 2 + m[k, 2] ** 2) + 1e-9
                for d in range(3):
                    m[k, d] /= l
                a[k, 0], a[k, 1] = X[q] + i, Y[q] + j
                k += 1
    return p, m, a


@nb.njit(parallel=True, cache=True, fastmath=True)
def _direct(p, m, T, nlo, nhi, deb, fin, droite, ordre, D, L, G, dx, dy, dz):
    """Lampes (ombres douces), ciel (rayons qui sortent), contact ; et la grille des lampes proches."""
    n = len(p)
    r = np.zeros((n, 4), np.float32)
    for i in nb.prange(n):
        nx, ny, nz = m[i]
        ox, oy, oz = p[i, 0] + nx * .008, p[i, 1] + ny * .008, p[i, 2] + nz * .008
        b = c = 0.0
        for k in range(len(L)):
            vx, vy, vz = L[k, 0] - ox, L[k, 1] - oy, L[k, 2] - oz
            d2 = vx * vx + vy * vy + vz * vz
            R = L[k, 3]
            if d2 > R * R:
                continue
            d = math.sqrt(d2) + 1e-6
            co = (vx * nx + vy * ny + vz * nz) / d
            if co < -.12:
                continue
            co = max(0.0, (co + .12) / 1.12)
            vis = 0
            for q in range(7):
                h = i * 7 + q * 13 + k * 3
                wx = vx + ((h * .618034) % 1.0 * 2 - 1) * L[k, 4]
                wy = vy + (((h + 5) * .754878) % 1.0 * 2 - 1) * L[k, 4] * .5
                wz = vz + (((h + 11) * .569840) % 1.0 * 2 - 1) * L[k, 4]
                w = math.sqrt(wx * wx + wy * wy + wz * wz)
                if premier(T, nlo, nhi, deb, fin, droite, ordre, ox, oy, oz, wx / w, wy / w, wz / w, w - .16, True)[0] < 0:
                    vis += 1
            if vis:
                f = 1 - d2 / (R * R)
                e = L[k, 5] * co * f * f / (.45 + d2) * vis / 7
                b += e
                c += e * L[k, 6]
        r[i, 0], r[i, 3] = b, c
        # ciel et contact
        if abs(ny) < .9:
            tx, ty, tz = nz, 0.0, -nx
        else:
            tx, ty, tz = 0.0, -nz, ny
        q = 1 / math.sqrt(tx * tx + ty * ty + tz * tz)
        tx, ty, tz = tx * q, ty * q, tz * q
        bx, by, bz = ny * tz - nz * ty, nz * tx - nx * tz, nx * ty - ny * tx
        t = (i * .618034) % 1.0 * 6.2832
        ct, st = math.cos(t), math.sin(t)
        s = o = 0.0
        for k in range(len(D)):
            ux, uy, uz = D[k, 0] * ct - D[k, 1] * st, D[k, 0] * st + D[k, 1] * ct, D[k, 2]
            ex, ey, ez = tx * ux + bx * uy + nx * uz, ty * ux + by * uy + ny * uz, tz * ux + bz * uy + nz * uz
            tri, w, u, v = premier(T, nlo, nhi, deb, fin, droite, ordre, ox, oy, oz, ex, ey, ez, 95.0, False)
            if tri < 0:
                s += 1.0 if ey > 0 else .42 * (1 + ey)             # sous l'horizon : reflet de la mer
                o += 1
            else:
                o += min(1.0, w / .9) ** .7
        r[i, 1], r[i, 2] = s / len(D), o / len(D)
    return r


@nb.njit(parallel=True, cache=True, fastmath=True)
def _rebond(p, m, T, nlo, nhi, deb, fin, droite, ordre, D, quad, Wq, Hq, debut, r, alb, tour):
    """Lumière renvoyée par ce que voit chaque point (sa lumière × sa clarté)."""
    n = len(p)
    out = np.zeros((n, 3), np.float32)
    for i in nb.prange(n):
        nx, ny, nz = m[i]
        ox, oy, oz = p[i, 0] + nx * .008, p[i, 1] + ny * .008, p[i, 2] + nz * .008
        if abs(ny) < .9:
            tx, ty, tz = nz, 0.0, -nx
        else:
            tx, ty, tz = 0.0, -nz, ny
        q = 1 / math.sqrt(tx * tx + ty * ty + tz * tz)
        tx, ty, tz = tx * q, ty * q, tz * q
        bx, by, bz = ny * tz - nz * ty, nz * tx - nx * tz, nx * ty - ny * tx
        t = (i * .7548777 + tour * .37) % 1.0 * 6.2832
        ct, st = math.cos(t), math.sin(t)
        a = b = c = 0.0
        for k in range(len(D)):
            ux, uy, uz = D[k, 0] * ct - D[k, 1] * st, D[k, 0] * st + D[k, 1] * ct, D[k, 2]
            ex, ey, ez = tx * ux + bx * uy + nx * uz, ty * ux + by * uy + ny * uz, tz * ux + bz * uy + nz * uz
            tri, w, u, v = premier(T, nlo, nhi, deb, fin, droite, ordre, ox, oy, oz, ex, ey, ez, 60.0, False)
            if tri < 0:
                continue
            g = quad[tri]
            # triangle 1 : sommets 0, 1, 2 (s = u + v, t = v) ; triangle 2 : 0, 2, 3 (s = u, t = u + v)
            if quad[tri + len(quad) // 2] == 0:
                s, h = u + v, v
            else:
                s, h = u, u + v
            x = debut[g] + int(h * (Hq[g] - 1) + .5) * Wq[g] + int(s * (Wq[g] - 1) + .5)
            f = alb[g]
            a += r[x, 0] * f
            b += r[x, 1] * f
            c += r[x, 3] * f
        out[i, 0], out[i, 1], out[i, 2] = a / len(D), b / len(D), c / len(D)
    return out


@nb.njit(parallel=True, cache=True)
def _adoucir(r, W, H, debut):
    """Moyenne douce dans chaque face (deux passages) : plus de grain du lancer de rayons, sans rien mélanger d'une face à l'autre."""
    for q in nb.prange(len(W)):
        w, h, o = W[q], H[q], debut[q]
        if w < 4 and h < 4:
            continue
        t = np.empty(max(w, h), np.float32)
        for _ in range(2):
            for c in range(4):
                if w >= 4:
                    for j in range(h):
                        for i in range(w):
                            t[i] = (r[o + j * w + max(0, i - 1), c] + 2 * r[o + j * w + i, c] + r[o + j * w + min(w - 1, i + 1), c]) / 4
                        for i in range(w):
                            r[o + j * w + i, c] = t[i]
                if h >= 4:
                    for i in range(w):
                        for j in range(h):
                            t[j] = (r[o + max(0, j - 1) * w + i, c] + 2 * r[o + j * w + i, c] + r[o + min(h - 1, j + 1) * w + i, c]) / 4
                        for j in range(h):
                            r[o + j * w + i, c] = t[j]


def directions(n):
    k = np.arange(n) + .5
    r, f = np.sqrt(k / n), k * math.pi * (3 - math.sqrt(5))
    return np.stack([r * np.cos(f), r * np.sin(f), np.sqrt(1 - r * r)], 1).astype(np.float32)


def ranger(W, H, largeur):
    """Étagères : place de chaque carré."""
    X, Y = np.zeros(len(W), np.int64), np.zeros(len(W), np.int64)
    x = y = rang = 0
    for i in np.lexsort((-W, -H)):
        if x + W[i] > largeur:
            x, y, rang = 0, y + rang, 0
        X[i], Y[i] = x, y
        x += W[i]
        rang = max(rang, H[i])
    return X, Y, y + rang


def eclairer(P, N, lampes, bouche, albedo, dens, sol_lum=None, rayons=64, largeur=1024, dehors=None, lueur=None, rebonds=2):
    """P (n, 4, 3), N (n, 4, 3) ; lampes (x, y, z, portée, taille, force, chaleur) ; bouche : faces qui arrêtent la lumière ; albedo : clarté moyenne de chaque face ;
    dens : points par bloc de chaque face. Rend (image (h, l, 4) en 0..1, coordonnées (n, 4, 2) en points)."""
    a = np.maximum(np.linalg.norm(P[:, 1] - P[:, 0], axis=1), np.linalg.norm(P[:, 2] - P[:, 3], axis=1))
    b = np.maximum(np.linalg.norm(P[:, 3] - P[:, 0], axis=1), np.linalg.norm(P[:, 2] - P[:, 1], axis=1))
    W, H = [np.clip(np.ceil(v * dens).astype(np.int64) + 1, 2, 220) for v in (a, b)]
    X, Y, haut = ranger(W, H, largeur)
    nt = W * H
    debut = np.concatenate([[0], np.cumsum(nt)[:-1]])
    p, m, ou = _points(P.astype(np.float64), N.astype(np.float64), W, H, X, Y, int(nt.sum()))
    # points un peu ramenés vers le milieu de leur face : jamais dans le mur d'à côté
    c = np.repeat(P.mean(1), nt, 0)
    d = c - p
    l = np.linalg.norm(d, axis=1, keepdims=True)
    p2 = (p + d * np.minimum(.12, .02 / np.maximum(l, 1e-6))).astype(np.float32)
    g = np.where(bouche)[0]
    T = np.concatenate([P[g][:, [0, 1, 2]], P[g][:, [0, 2, 3]]]).astype(np.float32)
    ok = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1) > 1e-8
    q = np.concatenate([g, g])[ok]
    qui = np.concatenate([np.zeros(len(g), np.int64), np.ones(len(g), np.int64)])[ok]
    T = T[ok]
    lo, hi = T.min(1), T.max(1)
    ordre = np.arange(len(T), dtype=np.int64)
    A = _arbre(lo, hi, (lo + hi) / 2, ordre, 4)
    E = np.concatenate([T[:, 0], T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]], 1)
    L = np.array(lampes, np.float32).reshape(-1, 7)
    r = _direct(p2, m, E, *A, ordre, directions(rayons), L, 0, 0, 0, 0)
    base = r.copy()
    q2 = np.concatenate([q, qui])
    for k in range(rebonds):
        e = _rebond(p2, m, E, *A, ordre, directions(max(24, rayons // 2)), q2, W, H, debut, r, albedo.astype(np.float32), k)
        r = base.copy()
        r[:, 0] += e[:, 0]
        r[:, 1] += e[:, 1]
        r[:, 3] += e[:, 2]
    _adoucir(r, W, H, debut)
    im = np.zeros((haut, largeur, 4), np.float32)
    im[ou[:, 1], ou[:, 0]] = np.stack([r[:, 0], r[:, 1], r[:, 2], r[:, 3] / np.maximum(r[:, 0], 1e-4)], 1)
    U = np.stack([np.stack([X + .5, Y + .5], 1), np.stack([X + W - .5, Y + .5], 1), np.stack([X + W - .5, Y + H - .5], 1), np.stack([X + .5, Y + H - .5], 1)], 1)
    return im, U.astype(np.float32), int(nt.sum())


def coder(im):
    """Lumière calculée -> octets de l'image du jeu : R et V sont des places dans la carte de lumière de Minecraft."""
    b, s = im[..., 0], im[..., 1]
    b = 1.18 * b / (1 + .72 * b)                                       # doux dans les fortes lumières
    b = np.clip(b, 0, 1)
    # inverse de la courbe des blocs de Minecraft : clarté voulue -> niveau (f / (4 - 3 f))
    f = np.clip(b ** 1.15 / 1.35, 0, 1)
    nb_ = 4 * f / (1 + 3 * f)
    s = np.clip(s / .46, 0, 1) ** .62
    # contact et chaleur : leur effet final, rien à recalculer par point dans le jeu
    contact, chaud = .40 + .60 * np.clip(im[..., 2], 0, 1) ** .8, np.clip(im[..., 3], 0, 1) * np.minimum(1, nb_ * 1.6)
    return (np.clip(np.stack([nb_, s, contact, chaud], -1), 0, 1) * 255 + .5).astype(np.uint8)
