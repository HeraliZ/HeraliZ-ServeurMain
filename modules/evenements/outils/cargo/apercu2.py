"""Aperçu fidèle au jeu (nouvelle version) : même calcul que cargo.fsh, point par point : image de couleur, image de relief et de brillance, carte d'éclairage, carte de lumière de Minecraft."""
import math

import numba as nb
import numpy as np
from PIL import Image


def minecraft(jour=1.0, gamma=.5):
    """Carte de lumière 16 × 16 (ciel en lignes, blocs en colonnes)."""
    f = lambda i: i / 15 / (4 - 3 * i / 15)
    m = np.zeros((16, 16, 3), np.float32)
    f2 = jour * .95 + .05
    c = np.array([jour, jour, 1.0]) * .65 + .35
    for s in range(16):
        for b in range(16):
            f7, f8 = f(s) * f2, f(b) * 1.5
            v = np.array([f8, f8 * ((f8 * .6 + .4) * .6 + .4), f8 * (f8 * f8 * .6 + .4)]) + c * f7
            v = np.clip(v + (.75 - v) * .04, 0, 1)
            v = v + ((1 - (1 - v) ** 4) - v) * gamma
            m[s, b] = np.clip(v + (.75 - v) * .04, 0, 1)
    return m


def reductions(a, n=7):
    L, pos, dim, o = [a], [], [], 0
    for _ in range(n - 1):
        h, w = L[-1].shape[:2]
        x = L[-1][:h // 2 * 2, :w // 2 * 2]
        L.append((x[0::2, 0::2] + x[1::2, 0::2] + x[0::2, 1::2] + x[1::2, 1::2]) / 4)
    for x in L:
        pos.append(o)
        dim.append(x.shape[:2])
        o += x.shape[0] * x.shape[1]
    return np.concatenate([x.reshape(-1, 4) for x in L]).astype(np.float32), np.array(pos, np.int64), np.array(dim, np.int64)


@nb.njit(cache=True, fastmath=True, inline="always")
def _lire(T, o, h, w, u, v, r):
    x, y = u * w - .5, v * h - .5
    i, j = int(math.floor(x)), int(math.floor(y))
    fx, fy = x - i, y - j
    for k in range(4):
        r[k] = 0
    for b in range(2):
        for a in range(2):
            p = o + min(h - 1, max(0, j + b)) * w + min(w - 1, max(0, i + a))
            f = (fx if a else 1 - fx) * (fy if b else 1 - fy)
            for k in range(4):
                r[k] += f * T[p, k]


@nb.njit(cache=True, fastmath=True)
def _tracer(X, Y, Z, A, TB, sorte, col, rel, pos, dim, lum, mc, img, prof, passe, brume, coul, ciel_h, ciel_b, forme):
    """A : par sommet u, v, lu, lv, r, v, b, nx, ny, nz, px, py, pz (monde, depuis l'œil) ; TB : tangente et bitangente par triangle."""
    H, W = prof.shape
    t0, t1, t2, q = np.zeros(4, np.float32), np.zeros(4, np.float32), np.zeros(4, np.float32), np.zeros(13)
    for t in range(len(X)):
        x0, x1, x2, y0, y1, y2 = X[t, 0], X[t, 1], X[t, 2], Y[t, 0], Y[t, 1], Y[t, 2]
        ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
        if ar >= -1e-9:
            continue
        xa, xb = max(0, int(min(x0, x1, x2))), min(W - 1, int(max(x0, x1, x2)) + 1)
        ya, yb = max(0, int(min(y0, y1, y2))), min(H - 1, int(max(y0, y1, y2)) + 1)
        if xa > xb or ya > yb:
            continue
        inv = 1 / ar
        z0, z1, z2 = Z[t, 0], Z[t, 1], Z[t, 2]
        texels = math.sqrt(abs((A[t, 1, 0] - A[t, 0, 0]) * (A[t, 2, 1] - A[t, 0, 1]) - (A[t, 2, 0] - A[t, 0, 0]) * (A[t, 1, 1] - A[t, 0, 1])) * dim[0, 0] * dim[0, 1] / -ar)
        zm = (z0 + z1 + z2) / 3
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                px, py = x + .5, y + .5
                b1 = ((px - x0) * (y2 - y0) - (x2 - x0) * (py - y0)) * inv
                b2 = ((x1 - x0) * (py - y0) - (px - x0) * (y1 - y0)) * inv
                b0 = 1 - b1 - b2
                if b0 < -1e-7 or b1 < -1e-7 or b2 < -1e-7:
                    continue
                zi = b0 * z0 + b1 * z1 + b2 * z2
                if zi <= prof[y, x] * (1 if passe == 0 else .99999):
                    continue
                c0, c1, c2 = b0 * z0 / zi, b1 * z1 / zi, b2 * z2 / zi
                for k in range(13):
                    q[k] = c0 * A[t, 0, k] + c1 * A[t, 1, k] + c2 * A[t, 2, k]
                # niveau de réduction (anisotropie comprise : un peu plus net que la moyenne)
                lod = math.log2(max(1e-6, texels * zm / zi)) - .35
                n = min(len(pos) - 1, max(0, int(lod + .5)))
                _lire(col, pos[n], dim[n, 0], dim[n, 1], q[0], q[1], t0)
                a = t0[3]
                if passe == 0:
                    if a < .5:
                        continue
                elif a < .01:
                    continue
                g = sorte[t]
                # lumière
                _lire(lum, 0, lum_h(lum, forme), forme[1], q[2] / forme[1], q[3] / forme[0], t2)
                sb, ss = t2[0] * 15, t2[1] * 15
                i, j = min(14, int(sb)), min(14, int(ss))
                fx, fy = sb - i, ss - j
                lr = lg = lb = 0.0
                m = (mc[j, i] * (1 - fx) + mc[j, i + 1] * fx) * (1 - fy) + (mc[j + 1, i] * (1 - fx) + mc[j + 1, i + 1] * fx) * fy
                ch = t2[3] * min(1.0, t2[0] * 1.6)
                lr, lg, lb = m[0], m[1] * (1 - .13 * ch), m[2] * (1 - .34 * ch)
                co = .40 + .60 * t2[2]
                if g == 3:
                    lr = lg = lb = co = 1.0
                r, v, b = t0[0] * q[4], t0[1] * q[5], t0[2] * q[6]
                # relief et brillance
                _lire(rel, pos[n], dim[n, 0], dim[n, 1], q[0], q[1], t1)
                nx, ny, nz = q[7], q[8], q[9]
                k1, k2 = (t1[0] - .5) * 2, (t1[1] - .5) * 2
                nx += TB[t, 0] * k1 + TB[t, 3] * k2
                ny += TB[t, 1] * k1 + TB[t, 4] * k2
                nz += TB[t, 2] * k1 + TB[t, 5] * k2
                l = 1 / math.sqrt(nx * nx + ny * ny + nz * nz)
                nx, ny, nz = nx * l, ny * l, nz * l
                d = math.sqrt(q[10] ** 2 + q[11] ** 2 + q[12] ** 2)
                vx, vy, vz = q[10] / d, q[11] / d, q[12] / d
                nv = -(vx * nx + vy * ny + vz * nz)
                ry = vy + 2 * nv * ny
                gl = 1 - t1[2]
                metal = t1[3]
                fr = (1 - max(0.0, min(1.0, nv))) ** 5
                F = .04 + (max(gl, .04) - .04) * fr
                # ce qui se reflète : clair en haut (lampes, ciel), sombre en bas ; plus net si la matière est lisse
                h = max(0.0, min(1.0, (ry * (.55 + .9 * gl) + .42 - .12 * gl)))
                e = h * h * (3 - 2 * h)
                s = F * e * (.55 + .85 * gl) * (1 - metal)
                if g == 2:                                            # verre
                    s = (.10 + .75 * fr) * e
                    a = min(.92, a + s * .55)
                dif = 1 - .55 * metal
                me = metal * (.25 + 1.55 * e)
                r = r * lr * co * (dif + me) + s * lr
                v = v * lg * co * (dif + me) + s * lg
                b = b * lb * co * (dif + me) + s * lb
                f = min(1.0, max(0.0, (d - brume[0]) / (brume[1] - brume[0]))) * brume[2]
                r, v, b = r + (coul[0] - r) * f, v + (coul[1] - v) * f, b + (coul[2] - b) * f
                if passe == 0:
                    a = 1.0
                    prof[y, x] = zi
                img[y, x, 0] += (r - img[y, x, 0]) * a
                img[y, x, 1] += (v - img[y, x, 1]) * a
                img[y, x, 2] += (b - img[y, x, 2]) * a


@nb.njit(cache=True, inline="always")
def lum_h(l, f):
    return f[0]


class Scene2:
    """D : P, N (n, 4, 3), UV (n, 4, 2) en 0..1, LU (n, 4, 2) en points, C (n, 3), G (n) ; couleur, relief : images (h, l, 4) 0..1 ; lum : octets (h, l, 4)."""

    def __init__(self, D, couleur, relief, lum):
        self.D = D
        self.col, self.pos, self.dim = reductions(couleur)
        self.rel, _, _ = reductions(relief)
        self.lum, self.forme = lum.reshape(-1, 4).astype(np.float32) / 255, np.array(lum.shape[:2], np.int64)

    def photo(self, oeil, vers, champ=70, taille=(1600, 900), jour=1.0, ss=2, brume=(60, 420, .75), mer=None, ciel=None, haut=(0, 1, 0)):
        D = self.D
        W, H = taille[0] * ss, taille[1] * ss
        o, f = np.array(oeil, float), np.array(vers, float) - oeil
        f /= np.linalg.norm(f)
        d = np.cross(f, haut)
        d /= np.linalg.norm(d)
        h = np.cross(d, f)
        k = H / 2 / math.tan(math.radians(champ) / 2)
        ch, cb = (np.array((.36, .55, .80)), np.array((.70, .80, .88))) if ciel is None else ciel
        ch, cb = ch * (.04 + .96 * jour), cb * (.06 + .94 * jour)
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = f[None, None] + ((xx + .5 - W / 2) / k)[..., None] * d + (-(yy + .5 - H / 2) / k)[..., None] * h
        r /= np.linalg.norm(r, axis=2, keepdims=True)
        img = (cb + (ch - cb) * np.clip(r[..., 1:2] * 1.7, 0, 1) ** .7).astype(np.float32)
        prof = np.zeros((H, W), np.float32)
        if mer is not None:                                           # la mer d'abord, derrière tout (vue de haut)
            q = r[..., 1] < -1e-4
            t = np.where(q, (mer - o[1]) / np.minimum(r[..., 1], -1e-4), 0)
            Xm, Zm = o[0] + r[..., 0] * t, o[2] + r[..., 2] * t
            on = (np.sin(Xm * .55 + Zm * .22) * .4 + np.sin(Xm * .21 - Zm * .63) * .4 + np.sin(Xm * 1.7 + Zm * 1.1) * .2) * np.clip(1 - t / 160, 0, 1)
            fr = .05 + .95 * (1 - np.clip(-r[..., 1], 0, 1)) ** 5
            c = np.array((.08, .24, .36)) * (.05 + .95 * jour) * (1 + .22 * on)[..., None] * (1 - fr)[..., None] + cb * fr[..., None]
            br = np.clip((t - brume[0]) / (brume[1] - brume[0]), 0, 1)[..., None]
            img = np.where(q[..., None], c + (cb - c) * br, img).astype(np.float32)
            self.fond_mer = (q, t)
        mc = minecraft(jour)
        P = D["P"].astype(float) - o
        x, y, z = P @ d, P @ h, P @ f
        A = np.concatenate([D["UV"], D["LU"], np.repeat(D["C"][:, None], 4, 1), D["N"], P], 2).astype(float)
        # repère du relief : dérivées de la place dans l'image
        for passe in (0, 1):
            m = (D["G"] == 0) | (D["G"] == 3) if passe == 0 else (D["G"] == 1) | (D["G"] == 2)
            if not m.any():
                continue
            idx = np.where(m)[0]
            if passe:
                idx = idx[np.argsort(-np.linalg.norm(P[idx].mean(1), axis=1), kind="stable")]
            V = np.concatenate([np.stack([x, y, z], 2), A], 2)[idx]
            tri = np.stack([V[:, [0, 1, 2]], V[:, [0, 2, 3]]], 1).reshape(-1, 3, 16)
            G = np.repeat(D["G"][idx], 2)
            pr = .05
            dv = tri[..., 2] > pr
            ok = dv.all(1)
            R, RG = [tri[ok]], [G[ok]]
            for t, g in zip(tri[dv.any(1) & ~ok], G[dv.any(1) & ~ok]):
                S = []
                for j in range(3):
                    a, b = t[j], t[(j + 1) % 3]
                    if a[2] > pr:
                        S.append(a)
                    if (a[2] > pr) != (b[2] > pr):
                        S.append(a + (b - a) * ((pr - a[2]) / (b[2] - a[2])))
                for j in range(1, len(S) - 1):
                    R.append(np.array([[S[0], S[j], S[j + 1]]]))
                    RG.append(np.array([g]))
            tri, G = np.concatenate(R), np.concatenate(RG)
            if not len(tri):
                continue
            e1, e2 = tri[:, 1, 13:] - tri[:, 0, 13:], tri[:, 2, 13:] - tri[:, 0, 13:]
            u1, u2 = tri[:, 1, 3:5] - tri[:, 0, 3:5], tri[:, 2, 3:5] - tri[:, 0, 3:5]
            de = u1[:, 0] * u2[:, 1] - u2[:, 0] * u1[:, 1]
            de = np.where(np.abs(de) < 1e-14, 1e-14, de)[:, None]
            T = (e1 * u2[:, 1:2] - e2 * u1[:, 1:2]) / de
            Bt = -(e2 * u1[:, 0:1] - e1 * u2[:, 0:1]) / de             # v vers le bas : retourné
            T /= np.linalg.norm(T, axis=1, keepdims=True) + 1e-12
            Bt /= np.linalg.norm(Bt, axis=1, keepdims=True) + 1e-12
            Zi = 1 / tri[..., 2]
            _tracer(W / 2 + tri[..., 0] * k * Zi, H / 2 - tri[..., 1] * k * Zi, Zi, tri[..., 3:], np.concatenate([T, Bt], 1), G.astype(np.int64), self.col, self.rel, self.pos, self.dim, self.lum, mc,
                    img, prof, passe, np.array(brume, float), cb, ch, cb, self.forme)
        # rendu : petit halo des lampes (en jeu : non) : aucun
        im = Image.fromarray((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8))
        return im.resize(taille, Image.LANCZOS) if ss > 1 else im
