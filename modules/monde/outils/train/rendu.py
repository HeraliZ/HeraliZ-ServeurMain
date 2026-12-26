"""Petit moteur de rendu fidèle aux shaders du train et de la cinématique : mêmes sommets, mêmes images, même éclairage que
dans le jeu (éclairage directionnel de Minecraft, carte de lumière, brume), pour juger les modèles sans lancer le jeu.

    r = Rendu(1600, 900, oeil, vise, champ=60)
    r.dessiner(sommets, image, matrice, lumiere=(bloc, ciel))
    r.image().save(...)
"""
import numpy as np
from numba import njit, prange
from PIL import Image

L0 = np.array([0.2, 1.0, -0.7]); L0 /= np.linalg.norm(L0)
L1 = np.array([-0.2, 1.0, 0.7]); L1 /= np.linalg.norm(L1)


def carte_lumiere(bloc, ciel, jour=1.0, gamma=0.5):
    """Couleur de la carte de lumière de Minecraft 1.20.1 (monde principal) : bloc et ciel de 0 à 15, jour 0,2 (nuit) à 1."""
    def b(i):
        f = i / 15.0
        return f / (4 - 3 * f)
    f2 = jour * 0.95 + 0.05
    c = np.array([jour, jour, 1.0]); c = c + (1 - c) * 0.35
    f7, f8 = b(ciel) * f2, b(bloc) * 1.5
    v = np.array([f8, f8 * ((f8 * 0.6 + 0.4) * 0.6 + 0.4), f8 * (f8 * f8 * 0.6 + 0.4)]) + c * f7
    v = v + (0.75 - v) * 0.04
    v = np.clip(v, 0, 1)
    v = v + ((1 - (1 - v) ** 4) - v) * gamma
    v = v + (0.75 - v) * 0.04
    return np.clip(v, 0, 1)


def mipmaps(im):
    """Pile d'images réduites (comme glGenerateMipmap) dans un seul tableau ; niveaux 0 à 5."""
    a = np.asarray(im.convert('RGBA'), np.float32) / 255.0
    niv = [a]
    for _ in range(5):
        h, w = niv[-1].shape[:2]
        if h < 2 or w < 2:
            break
        x = niv[-1][:h // 2 * 2, :w // 2 * 2]
        niv.append((x[0::2, 0::2] + x[1::2, 0::2] + x[0::2, 1::2] + x[1::2, 1::2]) / 4)
    pos, dims, o = [], [], 0
    for n in niv:
        pos.append(o); dims.append(n.shape[:2]); o += n.shape[0] * n.shape[1]
    return np.concatenate([n.reshape(-1, 4) for n in niv]).astype(np.float32), np.array(pos, np.int64), np.array(dims, np.int64)


@njit(fastmath=True, cache=True)
def _tex(T, pos, dims, niv, u, v, out):
    h, w = dims[niv, 0], dims[niv, 1]
    x, y = u * w - 0.5, v * h - 0.5
    x0, y0 = int(np.floor(x)), int(np.floor(y))
    fx, fy = x - x0, y - y0
    xa, xb, ya, yb = x0 % w, (x0 + 1) % w, y0 % h, (y0 + 1) % h
    o = pos[niv]
    for k in range(4):
        a = T[o + ya * w + xa, k] * (1 - fx) + T[o + ya * w + xb, k] * fx
        b = T[o + yb * w + xa, k] * (1 - fx) + T[o + yb * w + xb, k] * fx
        out[k] = a * (1 - fy) + b * fy


@njit(fastmath=True, cache=True, parallel=True)
def _tri(img, zb, SX, SY, IW, ZC, UV, COL, DIST, POSM, NOR, T, pos, dims, mode, lum, fog, fogc, lampes, nl, amb, cull, tm, biais):
    """Triangles déjà projetés ; mode 0 opaque, 1 transparent, 2 additif. lampes : x, y, z, rayon, r, v, b (cinématique)."""
    H, W = zb.shape
    nt = SX.shape[0]
    B = 16
    for bande in prange((H + B - 1) // B):
        yb0, yb1 = bande * B, min(H, (bande + 1) * B)
        t = np.zeros(4, np.float32); t2 = np.zeros(4, np.float32); c = np.zeros(3, np.float32); li = np.zeros(3, np.float32)
        for i in range(nt):
            y0, y1, y2 = SY[i, 0], SY[i, 1], SY[i, 2]
            lo = max(yb0, int(np.ceil(min(y0, y1, y2) - 0.5))); hi = min(yb1 - 1, int(np.floor(max(y0, y1, y2) - 0.5)))
            if lo > hi:
                continue
            x0, x1, x2 = SX[i, 0], SX[i, 1], SX[i, 2]
            ar = (x1 - x0) * (y2 - y0) - (x2 - x0) * (y1 - y0)
            if ar == 0 or (cull and ar > 0):
                continue
            xl = max(0, int(np.ceil(min(x0, x1, x2) - 0.5))); xh = min(W - 1, int(np.floor(max(x0, x1, x2) - 0.5)))
            if xl > xh:
                continue
            # niveau de réduction : dérivées exactes de u et v à l'écran (comme la carte graphique)
            U0, U1, U2 = UV[i, 0, 0] * IW[i, 0], UV[i, 1, 0] * IW[i, 1], UV[i, 2, 0] * IW[i, 2]
            V0, V1, V2 = UV[i, 0, 1] * IW[i, 0], UV[i, 1, 1] * IW[i, 1], UV[i, 2, 1] * IW[i, 2]
            ax, bx, gx = (y1 - y2) / ar, (y2 - y0) / ar, (y0 - y1) / ar
            ay, by, gy = (x2 - x1) / ar, (x0 - x2) / ar, (x1 - x0) / ar
            Ux, Uy = ax * U0 + bx * U1 + gx * U2, ay * U0 + by * U1 + gy * U2
            Vx, Vy = ax * V0 + bx * V1 + gx * V2, ay * V0 + by * V1 + gy * V2
            Wx, Wy = ax * IW[i, 0] + bx * IW[i, 1] + gx * IW[i, 2], ay * IW[i, 0] + by * IW[i, 1] + gy * IW[i, 2]
            tw, th = dims[0, 1] * 1.0, dims[0, 0] * 1.0
            for y in range(lo, hi + 1):
                py = y + 0.5
                for x in range(xl, xh + 1):
                    px = x + 0.5
                    a = ((x1 - px) * (y2 - py) - (x2 - px) * (y1 - py)) / ar
                    b = ((x2 - px) * (y0 - py) - (x0 - px) * (y2 - py)) / ar
                    g = 1 - a - b
                    if a < 0 or b < 0 or g < 0:
                        continue
                    iw = a * IW[i, 0] + b * IW[i, 1] + g * IW[i, 2]
                    z = 1 / iw
                    if z >= zb[y, x] * (1.0 if mode == 0 else 1.0001):
                        continue
                    pa, pb, pg = a * IW[i, 0] * z, b * IW[i, 1] * z, g * IW[i, 2] * z
                    u = pa * UV[i, 0, 0] + pb * UV[i, 1, 0] + pg * UV[i, 2, 0]
                    v = pa * UV[i, 0, 1] + pb * UV[i, 1, 1] + pg * UV[i, 2, 1]
                    dux, duy, dvx, dvy = (Ux - u * Wx) * z * tw, (Uy - u * Wy) * z * tw, (Vx - v * Wx) * z * th, (Vy - v * Wy) * z * th
                    d = max(dux * dux + dvx * dvx, duy * duy + dvy * dvy) * biais
                    lod = min(max(0.5 * np.log2(max(d, 1e-9)), 0.0), pos.shape[0] - 1.001)
                    n0 = int(lod); fr = lod - n0
                    _tex(T, pos, dims, n0, u, v, t)
                    if fr > 0.02:
                        _tex(T, pos, dims, n0 + 1, u, v, t2)
                        for k in range(4):
                            t[k] = t[k] * (1 - fr) + t2[k] * fr
                    al = t[3] * (pa * COL[i, 0, 3] + pb * COL[i, 1, 3] + pg * COL[i, 2, 3])
                    if al < 0.05:
                        continue
                    li[0] = lum[0]; li[1] = lum[1]; li[2] = lum[2]
                    if nl > 0:
                        nx = pa * NOR[i, 0, 0] + pb * NOR[i, 1, 0] + pg * NOR[i, 2, 0]
                        ny = pa * NOR[i, 0, 1] + pb * NOR[i, 1, 1] + pg * NOR[i, 2, 1]
                        nz = pa * NOR[i, 0, 2] + pb * NOR[i, 1, 2] + pg * NOR[i, 2, 2]
                        wx = pa * POSM[i, 0, 0] + pb * POSM[i, 1, 0] + pg * POSM[i, 2, 0]
                        wy = pa * POSM[i, 0, 1] + pb * POSM[i, 1, 1] + pg * POSM[i, 2, 1]
                        wz = pa * POSM[i, 0, 2] + pb * POSM[i, 1, 2] + pg * POSM[i, 2, 2]
                        for l in range(nl):
                            dx, dy, dz = lampes[l, 0] - wx, lampes[l, 1] - wy, lampes[l, 2] - wz
                            d2 = dx * dx + dy * dy + dz * dz
                            dl = np.sqrt(d2) + 1e-4
                            nd = (nx * dx + ny * dy + nz * dz) / dl
                            nd = max(0.0, nd * 0.75 + 0.25)
                            r = lampes[l, 3]
                            at = max(0.0, 1 - d2 / (r * r)); at = at * at / (1 + 6 * d2 / (r * r))
                            for k in range(3):
                                li[k] += lampes[l, 4 + k] * nd * at
                    di = pa * DIST[i, 0] + pb * DIST[i, 1] + pg * DIST[i, 2]
                    f = min(max((di - fog[0]) / (fog[1] - fog[0]), 0.0), 1.0) if fog[1] > 0 else 0.0
                    for k in range(3):
                        c[k] = t[k] * (pa * COL[i, 0, k] + pb * COL[i, 1, k] + pg * COL[i, 2, k]) * li[k]
                        if tm:
                            c[k] = c[k] / (c[k] + 0.155) * 1.019 if False else c[k]
                    if mode == 2:
                        for k in range(3):
                            img[y, x, k] += c[k] * al * (1 - f)
                    else:
                        for k in range(3):
                            q = c[k] * (1 - f) + fogc[k] * f
                            img[y, x, k] = img[y, x, k] * (1 - al) + q * al if mode == 1 else q
                    if mode == 0:
                        zb[y, x] = z


class Rendu:
    def __init__(s, w, h, oeil, vise, champ=70.0, fond=(0.5, 0.6, 0.7), brume=(0, 0), couleur_brume=None, sur=2, haut=(0, 1, 0), roulis=0.0):
        s.w, s.h, s.sur = w * sur, h * sur, sur
        s.oeil = np.asarray(oeil, float)
        f = np.asarray(vise, float) - s.oeil; f /= np.linalg.norm(f)
        d = np.cross(f, np.asarray(haut, float)); d /= np.linalg.norm(d)
        u = np.cross(d, f)
        if roulis:
            c, si = np.cos(np.radians(roulis)), np.sin(np.radians(roulis))
            d, u = d * c + u * si, u * c - d * si
        s.R = np.stack([d, u, f])
        s.foc = (s.h / 2) / np.tan(np.radians(champ) / 2)
        s.img = np.zeros((s.h, s.w, 3), np.float32) + np.asarray(fond, np.float32)
        s.z = np.full((s.h, s.w), 1e9, np.float32)
        s.fog = np.array(brume, float)
        s.fogc = np.asarray(couleur_brume if couleur_brume is not None else fond, np.float32)
        s.cache = {}

    def _im(s, im):
        k = id(im)
        if k not in s.cache:
            s.cache[k] = (mipmaps(im), im)
        return s.cache[k][0]

    def dessiner(s, v, im, M=None, lumiere=(15, 15), jour=1.0, gamma=0.5, couleur=None, mode=0, dirige=True, lampes=None, cull=True, teinte=(1, 1, 1, 1)):
        """v : sommets (dtype du format HZT1), quatre par face. couleur : lumière imposée (r, v, b) au lieu de la carte."""
        if len(v) == 0:
            return
        P = v['p'].astype(np.float64); N = v['n'].astype(np.float64) / 127.0
        if M is not None:
            P = P @ M[:3, :3].T + M[:3, 3]; N = N @ M[:3, :3].T
        N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
        C = v['c'].astype(np.float64) / 255.0 * np.asarray(teinte)
        if dirige:
            a = np.minimum(1, (np.maximum(0, N @ L0) + np.maximum(0, N @ L1)) * 0.6 + 0.4)
            C[:, :3] *= a[:, None]
        lum = np.asarray(couleur if couleur is not None else carte_lumiere(*lumiere, jour, gamma), np.float64)
        Q = (P - s.oeil) @ s.R.T
        dist = np.linalg.norm(Q, axis=1)
        idx = np.arange(len(v)).reshape(-1, 4)
        tri = np.concatenate([idx[:, [0, 1, 2]], idx[:, [0, 2, 3]]])
        tri = np.stack([idx[:, [0, 1, 2]], idx[:, [0, 2, 3]]], 1).reshape(-1, 3)
        A = np.concatenate([Q, v['uv'], C, dist[:, None], P, N], 1)[tri]            # nt, 3, 3+2+4+1+3+3
        A = _couper(A, 0.05)
        if len(A) == 0:
            return
        iw = 1 / A[:, :, 2]
        SX = s.w / 2 + A[:, :, 0] * iw * s.foc; SY = s.h / 2 - A[:, :, 1] * iw * s.foc
        g = (SX.max(1) > 0) & (SX.min(1) < s.w) & (SY.max(1) > 0) & (SY.min(1) < s.h)
        A, SX, SY, iw = A[g], SX[g], SY[g], iw[g]
        if len(A) == 0:
            return
        T, pos, dims = s._im(im)
        la = np.zeros((1, 7)) if lampes is None or len(lampes) == 0 else np.asarray(lampes, float)
        _tri(s.img, s.z, SX, SY, iw, A[:, :, 2], A[:, :, 3:5].copy(), A[:, :, 5:9].copy(), A[:, :, 9].copy(), A[:, :, 10:13].copy(), A[:, :, 13:16].copy(),
             T, pos, dims, mode, lum, s.fog, s.fogc, la, 0 if lampes is None else len(lampes), 0.0, cull, False, float(s.sur * s.sur))

    def image(s, grain=0.0):
        a = np.clip(s.img, 0, 1)
        k = s.sur
        a = a.reshape(s.h // k, k, s.w // k, k, 3).mean((1, 3))
        return Image.fromarray((a * 255 + 0.5).astype(np.uint8))


def _couper(A, pres):
    """Triangles coupés par le plan proche."""
    z = A[:, :, 2]
    n = (z > pres).sum(1)
    out = [A[n == 3]]
    for i in np.nonzero((n > 0) & (n < 3))[0]:
        T = A[i]; poly = []
        for k in range(3):
            a, b = T[k], T[(k + 1) % 3]
            if a[2] > pres:
                poly.append(a)
            if (a[2] > pres) != (b[2] > pres):
                t = (pres - a[2]) / (b[2] - a[2]); poly.append(a + (b - a) * t)
        for k in range(1, len(poly) - 1):
            out.append(np.stack([poly[0], poly[k], poly[k + 1]])[None])
    return np.concatenate(out)


def mat(x=0, y=0, z=0, lacet=0, roulis=0, tangage=0):
    """Matrice du jeu : déplacement puis rotateY(-lacet) rotateX(roulis) rotateZ(tangage), en degrés."""
    a, b, c = np.radians([-lacet, roulis, tangage])
    Ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]])
    Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]])
    Rz = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]])
    M = np.eye(4); M[:3, :3] = Ry @ Rx @ Rz; M[:3, 3] = x, y, z
    return M
