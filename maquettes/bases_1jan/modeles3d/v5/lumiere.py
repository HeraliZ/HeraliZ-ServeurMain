"""Lumière cuite et images. La lumière (soleil, ciel, rebonds, lampes) est calculée une fois par lancer de rayons et rangée dans une image de lumière, quelques points par bloc ;
l'image finale n'est que « matière x teinte x lumière », ce que le jeu sait faire en deux passages. Aucun reflet, aucun effet ajouté après coup."""
import math
from collections import namedtuple

import numba as nb
import numpy as np

from forme import LAMPE

TABLES = namedtuple("TABLES", "v0 e1 e2 uv st quad bmin bmax g d genre tex teinte alb nor lw lh lo tw th to tn net pix dens zone lot")
J = dict(fastmath=True, cache=True, nogil=True)


# ------------------------------------------------------------------------------------------------ arbre des triangles
@nb.njit(cache=True)
def _arbre(lo, hi, feuille=4):
    n = len(lo)
    ordre = np.arange(n)
    c = (lo + hi) * .5
    N = 2 * n + 2
    bmin, bmax, g, d = np.zeros((N, 3)), np.zeros((N, 3)), np.zeros(N, np.int64), np.zeros(N, np.int64)
    pile = [(0, 0, n)]
    nn = 1
    while pile:
        k, a, b = pile.pop()
        m, M = np.full(3, 1e30), np.full(3, -1e30)
        cm, cM = np.full(3, 1e30), np.full(3, -1e30)
        for i in range(a, b):
            o = ordre[i]
            for x in range(3):
                m[x], M[x] = min(m[x], lo[o, x]), max(M[x], hi[o, x])
                cm[x], cM[x] = min(cm[x], c[o, x]), max(cM[x], c[o, x])
        bmin[k], bmax[k] = m, M
        best, bx, bs = 1e30, -1, 0.0
        if b - a > feuille:
            for x in range(3):
                e = cM[x] - cm[x]
                if e < 1e-9:
                    continue
                NB = 16
                cnt = np.zeros(NB, np.int64)
                L, H = np.full((NB, 3), 1e30), np.full((NB, 3), -1e30)
                for i in range(a, b):
                    o = ordre[i]
                    j = min(NB - 1, int((c[o, x] - cm[x]) / e * NB))
                    cnt[j] += 1
                    for y in range(3):
                        L[j, y], H[j, y] = min(L[j, y], lo[o, y]), max(H[j, y], hi[o, y])
                for s in range(1, NB):
                    cost = 0.0
                    for (p, q) in ((0, s), (s, NB)):
                        w = 0
                        l, h = np.full(3, 1e30), np.full(3, -1e30)
                        for j in range(p, q):
                            w += cnt[j]
                            for y in range(3):
                                l[y], h[y] = min(l[y], L[j, y]), max(h[y], H[j, y])
                        if w:
                            u = h - l
                            cost += w * (u[0] * u[1] + u[1] * u[2] + u[2] * u[0])
                        else:
                            cost = 1e30
                    if cost < best:
                        best, bx, bs = cost, x, cm[x] + e * s / NB
        if bx < 0:
            g[k], d[k] = -a - 1, b - a
            continue
        i, j = a, b - 1
        while i <= j:
            if c[ordre[i], bx] < bs:
                i += 1
            else:
                ordre[i], ordre[j] = ordre[j], ordre[i]
                j -= 1
        if i == a or i == b:
            i = (a + b) // 2
        g[k], d[k] = nn, nn + 1
        pile.append((nn, a, i))
        pile.append((nn + 1, i, b))
        nn += 2
    return ordre, bmin[:nn], bmax[:nn], g[:nn], d[:nn]


@nb.njit(**J)
def _alpha(S, k, u, v):
    """Le triangle k est-il plein au point (u, v) ?"""
    q = S.quad[k]
    w = 1 - u - v
    tu = w * S.uv[k, 0, 0] + u * S.uv[k, 1, 0] + v * S.uv[k, 2, 0]
    tv = w * S.uv[k, 0, 1] + u * S.uv[k, 1, 1] + v * S.uv[k, 2, 1]
    x = S.tex[q]
    W, H, o = S.tw[x, 0], S.th[x, 0], S.to[x, 0]
    i, j = int(math.floor(tu * W)) % W, int(math.floor(tv * H)) % H
    return S.pix[o + j * W + i, 3] > .5


@nb.njit(**J)
def tir(S, ox, oy, oz, dx, dy, dz, tmax, vue):
    """Premier triangle touché : (distance, triangle, u, v, de face). vue : dos ignorés et vitres vues ; sinon vitres traversées."""
    ix, iy, iz = 1 / (dx if abs(dx) > 1e-12 else 1e-12), 1 / (dy if abs(dy) > 1e-12 else 1e-12), 1 / (dz if abs(dz) > 1e-12 else 1e-12)
    pile = np.empty(64, np.int64)
    n, pile[0] = 1, 0
    bt, bk, bu, bv, bf = tmax, -1, 0.0, 0.0, True
    while n:
        n -= 1
        k = pile[n]
        t0, t1 = 0.0, bt
        a, b = (S.bmin[k, 0] - ox) * ix, (S.bmax[k, 0] - ox) * ix
        t0, t1 = max(t0, min(a, b)), min(t1, max(a, b))
        a, b = (S.bmin[k, 1] - oy) * iy, (S.bmax[k, 1] - oy) * iy
        t0, t1 = max(t0, min(a, b)), min(t1, max(a, b))
        a, b = (S.bmin[k, 2] - oz) * iz, (S.bmax[k, 2] - oz) * iz
        t0, t1 = max(t0, min(a, b)), min(t1, max(a, b))
        if t0 > t1 * 1.0000001:
            continue
        g = S.g[k]
        if g >= 0:
            pile[n], pile[n + 1] = g, S.d[k]
            n += 2
            continue
        for i in range(-g - 1, -g - 1 + S.d[k]):
            e1x, e1y, e1z, e2x, e2y, e2z = S.e1[i, 0], S.e1[i, 1], S.e1[i, 2], S.e2[i, 0], S.e2[i, 1], S.e2[i, 2]
            px, py, pz = dy * e2z - dz * e2y, dz * e2x - dx * e2z, dx * e2y - dy * e2x
            det = e1x * px + e1y * py + e1z * pz
            if abs(det) < 1e-14 or (vue and det <= 0):
                continue
            f = 1 / det
            sx, sy, sz = ox - S.v0[i, 0], oy - S.v0[i, 1], oz - S.v0[i, 2]
            u = f * (sx * px + sy * py + sz * pz)
            if u < 0 or u > 1:
                continue
            qx, qy, qz = sy * e1z - sz * e1y, sz * e1x - sx * e1z, sx * e1y - sy * e1x
            v = f * (dx * qx + dy * qy + dz * qz)
            if v < 0 or u + v > 1:
                continue
            t = f * (e2x * qx + e2y * qy + e2z * qz)
            if t < 1e-4 or t >= bt:
                continue
            G = S.genre[S.quad[i]]
            if G == 2 and not vue:
                continue
            if G == 1 and not _alpha(S, i, u, v):
                continue
            bt, bk, bu, bv, bf = t, i, u, v, det > 0
    return bt, bk, bu, bv, bf


@nb.njit(**J)
def _st(S, k, u, v):
    w = 1 - u - v
    return w * S.st[k, 0, 0] + u * S.st[k, 1, 0] + v * S.st[k, 2, 0], w * S.st[k, 0, 1] + u * S.st[k, 1, 1] + v * S.st[k, 2, 1]


@nb.njit(**J)
def _lum(S, L, q, s, t, o):
    """Lumière de la face q au point (s, t), lissée entre quatre points."""
    q = S.lot[q]
    W, H, k = S.lw[q], S.lh[q], S.lo[q]
    x, y = min(max(s * W - .5, 0.0), W - 1.0), min(max(t * H - .5, 0.0), H - 1.0)
    i, j = int(x), int(y)
    a, b = x - i, y - j
    i2, j2 = min(i + 1, W - 1), min(j + 1, H - 1)
    for c in range(3):
        o[c] = (L[k + j * W + i, c] * (1 - a) + L[k + j * W + i2, c] * a) * (1 - b) + (L[k + j2 * W + i, c] * (1 - a) + L[k + j2 * W + i2, c] * a) * b


@nb.njit(**J)
def ciel_diffus(C, dx, dy, dz, o):
    """Ce que le ciel envoie (sans le soleil) : bleu en haut, clair à l'horizon ; en dessous, la terre."""
    h = max(dy, 0.0)
    for c in range(3):
        o[c] = C[1, c] + (C[0, c] - C[1, c]) * math.sqrt(h) if dy > 0 else C[2, c]


@nb.njit(parallel=True, **J)
def _direct(S, P, N, T1, T2, nq, sun, sc, ns, lampes, nl, D, E):
    """Soleil (D) et lampes (E)."""
    for i in nb.prange(len(P)):
        np.random.seed(i % 100003)
        for c in range(3):
            D[i, c] = E[i, c] = 0
        cs = N[i, 0] * sun[0] + N[i, 1] * sun[1] + N[i, 2] * sun[2]
        if cs > 0 and sc[0] > 0:
            ok, vu = 0, 0
            for s in range(ns):
                a, b = (s % 4 + np.random.random()) / 4 - .5, (s // 4 % 4 + np.random.random()) / 4 - .5
                r, f = .012 * math.sqrt(np.random.random()), 6.2832 * np.random.random()
                dx, dy, dz = sun[0] + r * math.cos(f), sun[1] + r * math.sin(f) * .5, sun[2] + r * math.sin(f)
                x, y, z = P[i, 0] + N[i, 0] * .004 + T1[i, 0] * a + T2[i, 0] * b, P[i, 1] + N[i, 1] * .004 + T1[i, 1] * a + T2[i, 1] * b, P[i, 2] + N[i, 2] * .004 + T1[i, 2] * a + T2[i, 2] * b
                t, k, u, v, face = tir(S, x, y, z, dx, dy, dz, 200.0, False)
                if k >= 0 and not face:
                    continue
                ok += 1
                vu += k < 0
            if ok:
                for c in range(3):
                    D[i, c] += sc[c] * cs * vu / ok
        for l in range(len(lampes)):
            if lampes[l, 7] != S.zone[nq[i]]:
                continue
            e = 0.0
            for s in range(nl):
                th, ph = math.acos(1 - 2 * np.random.random()), 6.2832 * np.random.random()
                R = lampes[l, 6]
                dx, dy, dz = lampes[l, 0] + R * math.sin(th) * math.cos(ph) - P[i, 0], lampes[l, 1] + R * math.cos(th) - P[i, 1], lampes[l, 2] + R * math.sin(th) * math.sin(ph) - P[i, 2]
                d2 = dx * dx + dy * dy + dz * dz
                d = math.sqrt(d2)
                dx, dy, dz = dx / d, dy / d, dz / d
                cs = N[i, 0] * dx + N[i, 1] * dy + N[i, 2] * dz
                if cs <= 0:
                    continue
                t, k, u, v, face = tir(S, P[i, 0] + N[i, 0] * .004, P[i, 1] + N[i, 1] * .004, P[i, 2] + N[i, 2] * .004, dx, dy, dz, d - .02, False)
                if k < 0 or (S.genre[S.quad[k]] == 3):
                    e += cs / (d2 + .6)
            for c in range(3):
                E[i, c] += lampes[l, 3 + c] * e / nl


@nb.njit(parallel=True, **J)
def _recolte(S, P, N, T1, T2, L, C, n, graine, R, V, libre):
    """Lumière reçue de partout : ciel, et faces éclairées au tour d'avant."""
    for i in nb.prange(len(P)):
        np.random.seed((i * 7 + graine) % 1000003)
        o = np.empty(3)
        s0, s1, s2 = 0.0, 0.0, 0.0
        dedans, loin = 0, False
        nx, ny, nz = N[i, 0], N[i, 1], N[i, 2]
        # deux axes de la face
        if abs(nx) < .8:
            ax, ay, az = 0.0, nz, -ny
        else:
            ax, ay, az = -nz, 0.0, nx
        q = math.sqrt(ax * ax + ay * ay + az * az)
        ax, ay, az = ax / q, ay / q, az / q
        bx, by, bz = ny * az - nz * ay, nz * ax - nx * az, nx * ay - ny * ax
        k1 = int(math.sqrt(n))
        for s in range(k1 * k1):
            r2, f = (s % k1 + np.random.random()) / k1, 6.2831853 * (s // k1 + np.random.random()) / k1
            r = math.sqrt(r2)
            a, b, c = r * math.cos(f), r * math.sin(f), math.sqrt(max(0.0, 1 - r2))
            dx, dy, dz = ax * a + bx * b + nx * c, ay * a + by * b + ny * c, az * a + bz * b + nz * c
            ja, jb = np.random.random() - .5, np.random.random() - .5
            t, k, u, v, face = tir(S, P[i, 0] + nx * .004 + T1[i, 0] * ja + T2[i, 0] * jb, P[i, 1] + ny * .004 + T1[i, 1] * ja + T2[i, 1] * jb, P[i, 2] + nz * .004 + T1[i, 2] * ja + T2[i, 2] * jb, dx, dy, dz, 120.0, False)
            loin = loin or (t > .07 and (k < 0 or face))
            if k < 0:
                ciel_diffus(C, dx, dy, dz, o)
                s0 += o[0]
                s1 += o[1]
                s2 += o[2]
            elif not face:
                dedans += 1
            else:
                h = S.quad[k]
                if S.genre[h] == 3:                                      # une lampe : déjà comptée en direct
                    continue
                x, y = _st(S, k, u, v)
                _lum(S, L, h, x, y, o)
                s0 += o[0] * S.alb[h, 0]
                s1 += o[1] * S.alb[h, 1]
                s2 += o[2] * S.alb[h, 2]
        m = k1 * k1 - dedans
        libre[i] = loin
        V[i] = dedans < .30 * k1 * k1
        if m:
            R[i, 0], R[i, 1], R[i, 2] = s0 / m, s1 / m, s2 / m


@nb.njit(parallel=True, **J)
def _lisse(S, R, V, tours):
    """Bouche les points pris dans la matière avec leurs voisins, puis adoucit, face par face."""
    for q in nb.prange(len(S.lw)):
        W, H, o = S.lw[q], S.lh[q], S.lo[q]
        for _ in range(64):
            reste = 0
            w = V[o:o + W * H].copy()
            for j in range(H):
                for i in range(W):
                    if w[j * W + i]:
                        continue
                    n = 0
                    a0, a1, a2 = 0.0, 0.0, 0.0
                    for (dj, di) in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
                        y, x = j + dj, i + di
                        if 0 <= y < H and 0 <= x < W and w[y * W + x]:
                            n += 1
                            a0 += R[o + y * W + x, 0]
                            a1 += R[o + y * W + x, 1]
                            a2 += R[o + y * W + x, 2]
                    if n:
                        R[o + j * W + i, 0], R[o + j * W + i, 1], R[o + j * W + i, 2] = a0 / n, a1 / n, a2 / n
                        V[o + j * W + i] = True
                    else:
                        reste += 1
            if reste == 0 or reste == W * H:
                break
        for _ in range(tours):
            a = R[o:o + W * H].copy()
            for j in range(H):
                for i in range(W):
                    for c in range(3):
                        s, p = 0.0, 0.0
                        for dj in (-1, 0, 1):
                            for di in (-1, 0, 1):
                                y, x = j + dj, i + di
                                if 0 <= y < H and 0 <= x < W:
                                    f = (2 - abs(dj)) * (2 - abs(di))
                                    s += a[y * W + x, c] * f
                                    p += f
                        R[o + j * W + i, c] = s / p


@nb.njit(parallel=True, **J)
def _adoucit(S, R):
    """Ôte le grain du calcul sans effacer les ombres : moyennes de plus en plus larges, freinées par l'écart de lumière."""
    for q in nb.prange(len(S.lw)):
        W, H, o = S.lw[q], S.lh[q], S.lo[q]
        if W * H < 6:
            continue
        for pas in ((1, 2, 4, 2, 1) if S.zone[q] else (1, 2, 1, 1, 1)):
            a = R[o:o + W * H].copy()
            for j in range(H):
                for i in range(W):
                    k = j * W + i
                    l0 = a[k, 0] + a[k, 1] + a[k, 2] + 1e-4
                    s0, s1, s2, p = 0.0, 0.0, 0.0, 0.0
                    for dj in (-2, -1, 0, 1, 2):
                        for di in (-2, -1, 0, 1, 2):
                            y, x = j + dj * pas, i + di * pas
                            if 0 <= y < H and 0 <= x < W:
                                n = y * W + x
                                e = (a[n, 0] + a[n, 1] + a[n, 2]) / l0 - 1
                                f = (3 - abs(dj)) * (3 - abs(di)) * math.exp(-e * e * 14)
                                s0 += a[n, 0] * f
                                s1 += a[n, 1] * f
                                s2 += a[n, 2] * f
                                p += f
                    R[o + k, 0], R[o + k, 1], R[o + k, 2] = s0 / p, s1 / p, s2 / p


@nb.njit(**J)
def _pixel(S, x, niv, u, v, o):
    """Image x, niveau de réduction niv (à virgule), lissée ; l'image se répète."""
    n = min(max(niv, 0.0), S.tn[x] - 1.0)
    a = int(n)
    o[0] = o[1] = o[2] = o[3] = 0.0
    for k in range(2):
        m = min(a + k, S.tn[x] - 1)
        p = (1 - (n - a)) if k == 0 else n - a
        if p <= 0:
            continue
        W, H, d = S.tw[x, m], S.th[x, m], S.to[x, m]
        if S.net[x] and m == 0:
            fx, fy = math.floor(u * W) + .0, math.floor(v * H) + .0
        else:
            fx, fy = u * W - .5, v * H - .5
        i, j = int(math.floor(fx)), int(math.floor(fy))
        g, h = fx - i, fy - j
        for (dj, wj) in ((0, 1 - h), (1, h)):
            for (di, wi) in ((0, 1 - g), (1, g)):
                if wi * wj > 0:
                    r = d + (j + dj) % H * W + (i + di) % W
                    for c in range(4):
                        o[c] += S.pix[r, c] * p * wi * wj


@nb.njit(parallel=True, **J)
def _image(S, F, cam, R, W, H, f, ss, fond, out, seul):
    """F : facteur de lumière (déjà ramené à l'écran). fond : image du ciel, W x H."""
    px = 1 / f
    for j in nb.prange(H):
        o, l = np.empty(4), np.empty(3)
        for i in range(W):
            r0, r1, r2 = 0.0, 0.0, 0.0
            for s in range(ss * ss):
                X, Y = (i + (s % ss + .5) / ss - W / 2) * px, -(j + (s // ss + .5) / ss - H / 2) * px
                dx, dy, dz = R[0, 0] * X + R[0, 1] * Y + R[0, 2], R[1, 0] * X + R[1, 1] * Y + R[1, 2], R[2, 0] * X + R[2, 1] * Y + R[2, 2]
                n = 1 / math.sqrt(dx * dx + dy * dy + dz * dz)
                dx, dy, dz = dx * n, dy * n, dz * n
                x, y, z, reste, fait = cam[0], cam[1], cam[2], 1.0, 0.0
                for _ in range(12):
                    t, k, u, v, face = tir(S, x, y, z, dx, dy, dz, 1e9, True)
                    if k < 0:
                        r0 += reste * fond[j, i, 0]
                        r1 += reste * fond[j, i, 1]
                        r2 += reste * fond[j, i, 2]
                        break
                    fait += t
                    q = S.quad[k]
                    w = 1 - u - v
                    tu = w * S.uv[k, 0, 0] + u * S.uv[k, 1, 0] + v * S.uv[k, 2, 0]
                    tv = w * S.uv[k, 0, 1] + u * S.uv[k, 1, 1] + v * S.uv[k, 2, 1]
                    c = abs(S.nor[q, 0] * dx + S.nor[q, 1] * dy + S.nor[q, 2] * dz)
                    e = fait * px / max(.05, c) ** .6 * S.dens[q] / ss * 1.1
                    _pixel(S, S.tex[q], math.log2(max(e, 1e-6)), tu, tv, o)
                    a = o[3] if S.genre[q] == 2 else 1.0
                    if S.genre[q] == 1:
                        m = max(o[3], .05)
                        o[0], o[1], o[2] = o[0] / m, o[1] / m, o[2] / m
                    sx, sy = _st(S, k, u, v)
                    _lum(S, F, q, sx, sy, l)
                    if seul:
                        o[0] = o[1] = o[2] = .7
                    r0 += reste * a * o[0] * S.teinte[q, 0] * l[0]
                    r1 += reste * a * o[1] * S.teinte[q, 1] * l[1]
                    r2 += reste * a * o[2] * S.teinte[q, 2] * l[2]
                    reste *= 1 - a
                    if reste < .004:
                        break
                    x, y, z = x + dx * t, y + dy * t, z + dz * t
            g = 1 / (ss * ss)
            out[j, i, 0], out[j, i, 1], out[j, i, 2] = r0 * g, r1 * g, r2 * g


class Scene:
    """quads : ceux de Modele.q ; images : {nom: (pixels RGBA 0 à 1, (largeur, hauteur) en blocs, net)}"""

    def __init__(self, quads, images):
        noms = sorted({q[2] for q in quads})
        ids = {n: i for i, n in enumerate(noms)}
        tw, th, to = (np.zeros((len(noms), 12), np.int64) for _ in range(3))
        bouts, net, d, moy = [], [], 0, []
        tn = np.zeros(len(noms), np.int64)
        for n, i in ids.items():
            a = np.asarray(images[n][0], np.float32)
            al = a[..., 3:] > .5
            moy.append((a[..., :3] * al).sum((0, 1)) / max(1, al.sum()))
            a = a.copy()
            a[..., :3] *= np.where(a[..., 3:] > .02, 1, 0) if images[n][2] == "decoupe" else 1
            net.append(images[n][2] == "net")
            for m in range(12):
                tw[i, m], th[i, m], to[i, m], tn[i] = a.shape[1], a.shape[0], d, m + 1
                bouts.append(a.reshape(-1, 4))
                d += a.shape[0] * a.shape[1]
                if min(a.shape[:2]) < 2:
                    break
                a = a[:a.shape[0] // 2 * 2, :a.shape[1] // 2 * 2]
                a = (a[::2, ::2] + a[1::2, ::2] + a[::2, 1::2] + a[1::2, 1::2]) / 4
        self.moy = np.array(moy)
        P = np.array([q[0] for q in quads])
        uv = np.array([q[1] / np.array(images[q[2]][1]) for q in quads])
        Q = np.arange(len(quads))
        ST = np.broadcast_to(np.array([(0, 0), (0, 1), (1, 1), (1, 0)], float), (len(quads), 4, 2)).copy()
        lot, lots, B = np.zeros(len(quads), np.int64), {}, []           # cases de lumière : une par face, ou une pour tout un mur
        for i, q in enumerate(quads):
            k = (q[8][0], q[7]) if q[8] else -1 - i
            if k not in lots:
                lots[k] = len(B)
                B.append((q[8][1] if q[8] else q[0], i))
            lot[i] = lots[k]
            if q[8]:
                ST[i] = q[8][2]
        B, chef = np.array([b for b, _ in B]), np.array([i for _, i in B])
        T = np.concatenate([P[:, [0, 1, 2]], P[:, [0, 2, 3]]])
        U = np.concatenate([uv[:, [0, 1, 2]], uv[:, [0, 2, 3]]])
        S = np.concatenate([ST[:, [0, 1, 2]], ST[:, [0, 2, 3]]])
        quad = np.concatenate([Q, Q])
        aire = np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
        k = aire > 1e-10
        T, U, S, quad = T[k], U[k], S[k], quad[k]
        ordre, bmin, bmax, g, d = _arbre(T.min(1) - 1e-5, T.max(1) + 1e-5)
        T, U, S, quad = T[ordre], U[ordre], S[ordre], quad[ordre]
        nor = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 1])
        n2 = np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 2])
        nor = np.where(np.linalg.norm(nor, axis=1)[:, None] > 1e-10, nor, n2)
        nor /= np.linalg.norm(nor, axis=1)[:, None] + 1e-30
        dens = np.array([q[5] for q in quads], float)[chef]
        larg = np.maximum(np.linalg.norm(B[:, 2] - B[:, 1], axis=1), np.linalg.norm(B[:, 3] - B[:, 0], axis=1))
        haut = np.maximum(np.linalg.norm(B[:, 1] - B[:, 0], axis=1), np.linalg.norm(B[:, 2] - B[:, 3], axis=1))
        lw, lh = np.clip(np.ceil(larg * dens), 1, 400).astype(np.int64), np.clip(np.ceil(haut * dens), 1, 400).astype(np.int64)
        lo = np.concatenate([[0], np.cumsum(lw * lh)])
        teinte = np.array([q[3] for q in quads], float)
        tex = np.array([ids[q[2]] for q in quads])
        alb = np.minimum(.92, (self.moy[tex] * teinte)) ** 2.2
        alb = .5 * alb + .5 * alb.mean(1, keepdims=True)                 # les rebonds teintent moins que la matière
        champs = dict(v0=T[:, 0].copy(), e1=T[:, 1] - T[:, 0], e2=T[:, 2] - T[:, 0], uv=U, st=S.copy(), quad=quad, bmin=bmin, bmax=bmax, g=g, d=d, genre=np.array([q[4] for q in quads]), tex=tex, teinte=teinte,
                      alb=alb, nor=nor, lw=lw, lh=lh, lo=lo[:-1], tw=tw, th=th, to=to, tn=tn, net=np.array(net), pix=np.concatenate(bouts).astype(np.float32),
                      dens=np.array([images[n][0].shape[1] / images[n][1][0] for n in noms], float)[tex], zone=np.array([q[7] != "dehors" for q in quads]).astype(np.float64)[chef], lot=lot)
        self.S = TABLES(**champs)
        self.P, self.n = P, int(lo[-1])
        self.gain = np.repeat(np.array([q[6] for q in quads], float)[chef], lw * lh)
        self.chef = chef
        self.q = np.repeat(np.arange(len(chef)), lw * lh)
        i = np.arange(self.n) - lo[:-1][self.q]
        s, t = (i % lw[self.q] + .5) / lw[self.q], (i // lw[self.q] + .5) / lh[self.q]
        a, b, c, e = (B[self.q, k] for k in range(4))
        s, t = s[:, None], t[:, None]
        # même interpolation que les deux triangles
        self.pt = np.where(t >= s, a + (b - a) * t + (c - b) * s, a + (e - a) * s + (c - e) * t)
        self.N = nor[chef][self.q]
        self.Nr = self.N.copy()                                          # normale arrondie, pour le soleil et les lampes
        for k, i in enumerate(chef):
            if quads[i][8] and len(quads[i][8]) > 3:                     # surfaces rondes
                j = slice(lo[k], lo[k + 1])
                na, nb, nc, nd = quads[i][8][3]
                v = (na * (1 - t[j]) + nb * t[j]) * (1 - s[j]) + (nd * (1 - t[j]) + nc * t[j]) * s[j]
                self.Nr[j] = v / (np.linalg.norm(v, axis=1)[:, None] + 1e-9)
        self.T1 = ((c - b) + (e - a)) / 2 / lw[self.q][:, None]
        self.T2 = ((b - a) + (c - e)) / 2 / lh[self.q][:, None]

    def cuire(self, soleil, couleur, ciel, lampes=(), n=196, tours=2):
        """soleil : direction vers lui ; ciel : (zénith, horizon, terre) ; lampes : [(x, y, z, r, v, b, rayon, dedans)]."""
        so = np.array(soleil, float)
        so /= np.linalg.norm(so)
        la = np.array(lampes, float).reshape(-1, 8)
        D, E, V = np.zeros((self.n, 3)), np.zeros((self.n, 3)), np.ones(self.n, np.bool_)
        _direct(self.S, self.pt, self.Nr, self.T1, self.T2, self.q, so, np.array(couleur, float), 16, la, 36, D, E)
        L, C = D + E, np.array(ciel, float)
        R = np.zeros_like(D)
        libre = np.zeros(self.n, np.bool_)
        for k in range(tours):
            R = np.zeros_like(D)
            _recolte(self.S, self.pt, self.N, self.T1, self.T2, L, C, n if k == tours - 1 else max(36, n // 4), 1 + k * 977, R, V, libre)
            R += E
            _lisse(self.S, R, V.copy(), 1)
            _adoucit(self.S, R)
            D2 = D.copy()
            _lisse(self.S, D2, V.copy(), 0)
            L = D2 + R
        self.visible = np.bincount(self.q, libre, len(self.chef))[self.S.lot] > 0  # faces jamais vues : collées ou enfermées
        f = np.maximum(L * self.gain[:, None], 0) ** (1.12 / 2.2)             # un peu plus de contraste que la réalité
        self.F = np.where(f > .92, .92 + (1 - np.exp(-(f - .92) * 1.35)) * .36, f)  # les clairs s'arrondissent au lieu de brûler
        self.F[self.S.genre[self.chef[self.q]] == LAMPE] = 1.3
        return self

    def image(self, oeil, cible, L=1600, H=900, champ=60, ss=3, fond=None, seul=False):
        o, c = np.array(oeil, float), np.array(cible, float)
        av = c - o
        av /= np.linalg.norm(av)
        dr = np.cross(av, (0, 1, 0))
        dr /= np.linalg.norm(dr)
        R = np.stack([dr, np.cross(dr, av), av], 1)
        f = H / 2 / math.tan(math.radians(champ) / 2)
        if fond is None:
            fond = np.zeros((H, L, 3)) + .7
        elif callable(fond):
            X, Y = np.meshgrid((np.arange(L) + .5 - L / 2) / f, -(np.arange(H) + .5 - H / 2) / f)
            d = np.stack([X, Y, np.ones_like(X)], -1) @ R.T
            fond = fond(d / np.linalg.norm(d, axis=-1, keepdims=True))
        out = np.zeros((H, L, 3))
        _image(self.S, self.F, o, R, L, H, f, ss, np.asarray(fond, float), out, seul)
        from PIL import Image
        return Image.fromarray((np.clip(out, 0, 1) * 255 + .5).astype(np.uint8))
