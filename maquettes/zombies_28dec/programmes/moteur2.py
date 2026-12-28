"""Moteur des maquettes de zombies démembrables : os articulés (coudes, genoux, doigts), boîtes de Minecraft, ombres cuites dans la texture.

Même projection et même lumière que ../../perso_28dec/programmes/moteur.py ; les textures sont lues au plus proche (pixels francs, comme en jeu).
Les ombres cuites (occlusion) sont calculées une fois dans l'image de chaque boîte, membres au repos : rien à calculer en jeu.
Rendus de programme, jamais des captures du jeu.
"""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI.parents[1] / "perso_28dec/programmes"))
import numpy as np
from numba import njit, prange
from PIL import Image
from moteur import (DESSUS, DESSOUS, DROITE, AVANT, GAUCHE, ARRIERE, COTES, TOUT, JOUR, NUIT, RACINE, PIVOTS, rot, fond, pol, etiquette,
                    peau_de_joueur, machoire_du_jeu)

# os : (parent, pivot dans le parent)
OS = {"bassin": (None, (0, 11.6, 0)), "torse": ("bassin", (0, 0, 0)), "tete": ("torse", (0, -11.6, -.2))}
for c, s in (("D", -1), ("G", 1)):
    OS["bras" + c] = ("torse", (s * 4.9, -10.2, 0))
    OS["avbras" + c] = ("bras" + c, (0, 5.0, 0))
    OS["main" + c] = ("avbras" + c, (0, 5.0, 0))
    OS["cuisse" + c] = ("bassin", (s * 1.9, .2, 0))
    OS["tibia" + c] = ("cuisse" + c, (0, 5.9, 0))
    OS["pied" + c] = ("tibia" + c, (0, 5.0, 0))


class Bt:
    """Boîte attachée à un os : coin et taille en unités (16 = un bloc), une image par face. loin : gardée dans la version de loin."""

    def __init__(self, os, x, y, z, w, h, d, img, faces=TOUT, piv=None, r=(0, 0, 0), lueur=False, nom="", loin=True, ombre=True):
        self.os, self.b, self.img, self.faces = os, (x, y, z, w, h, d), img, faces
        self.piv = np.array(piv if piv is not None else (x + w / 2, y, z + d / 2), float)
        self.r, self.lueur, self.nom, self.loin, self.ombre = r, lueur, nom, loin, ombre

    def nb(self):
        return bin(self.faces).count("1")


def faces(B, loin=False):
    return sum(b.nb() for b in B if b.loin or not loin)


def _quads(b):
    x0, y0, z0, w, h, d = b.b
    x1, y1, z1 = x0 + w, y0 + h, z0 + d
    return ((DESSUS, (x0, y0, z1), (w, 0, 0), (0, 0, -d), (0, -1, 0)), (DESSOUS, (x0, y1, z1), (w, 0, 0), (0, 0, -d), (0, 1, 0)),
            (DROITE, (x0, y0, z1), (0, 0, -d), (0, h, 0), (-1, 0, 0)), (AVANT, (x0, y0, z0), (w, 0, 0), (0, h, 0), (0, 0, -1)),
            (GAUCHE, (x1, y0, z0), (0, 0, d), (0, h, 0), (1, 0, 0)), (ARRIERE, (x1, y0, z1), (-w, 0, 0), (0, h, 0), (0, 0, 1)))


def reperes(pose=None, os=OS):
    """{os: (rotation, origine)} dans le monde."""
    pose, M = pose or {}, {}

    def de(n):
        if n not in M:
            par, piv = os[n]
            p = tuple(pose.get(n, (0, 0, 0))) + (0, 0, 0)
            R, o = de(par) if par else (np.eye(3), np.zeros(3))
            M[n] = (R @ rot(*p[:3]), R @ (np.array(piv, float) + p[3:6]) + o)
        return M[n]
    for n in os:
        de(n)
    return M


def surfaces(B, pose=None):
    """Toutes les faces dans le monde : (O, A, B, N, image, lueur, boîte, face)."""
    M, out = reperes(pose), []
    for b in B:
        R, o = M[b.os]
        L = rot(*b.r)
        RL = R @ L
        dec = R @ (b.piv - L @ b.piv) + o
        for f, O, A, Bb, N in _quads(b):
            if b.faces & f:
                out.append((RL @ np.array(O, float) + dec, RL @ np.array(A, float), RL @ np.array(Bb, float), RL @ np.array(N, float), b.img[f], b.lueur, b, f))
    return out


def anciennes(boites, pose):
    """Un modèle de l'ancien moteur (zombie du jeu) en surfaces, pour le dessiner avec celui-ci."""
    out = []
    for b in boites:
        p = tuple(pose.get(b.os, (0, 0, 0))) + (0, 0, 0)
        Ro, po, Rl = rot(*p[:3]), np.array(PIVOTS[b.os], float) + p[3:6], rot(*b.r)
        for f, O, A, Bb, N in _quads(b):
            if b.faces & f:
                out.append((Ro @ (Rl @ (np.array(O, float) - b.piv) + b.piv) + po, Ro @ Rl @ np.array(A, float), Ro @ Rl @ np.array(Bb, float), Ro @ Rl @ np.array(N, float), b.img[f], b.lueur, b, f))
    return out


def _paquet(S):
    """Images mises bout à bout."""
    off, dim, buf, k = [], [], [], 0
    for s in S:
        i = np.ascontiguousarray(s[4][..., :4], np.float32)
        off.append(k); dim.append(i.shape[:2]); buf.append(i.reshape(-1, 4)); k += i.shape[0] * i.shape[1]
    return np.array(off, np.int64), np.array(dim, np.int64), np.concatenate(buf)


@njit(cache=False, fastmath=True)
def _raster(O, A, B, I0, off, dim, tex, w, h, f, prof, col, plein):
    for n in range(O.shape[0]):
        x0, x1, y0, y1 = 1e9, -1e9, 1e9, -1e9
        for a in (0., 1.):
            for b in (0., 1.):
                P = O[n] + a * A[n] + b * B[n]
                sx, sy = w / 2 + f * P[0] / P[2], h / 2 + f * P[1] / P[2]
                x0, x1, y0, y1 = min(x0, sx), max(x1, sx), min(y0, sy), max(y1, sy)
        ix0, ix1, iy0, iy1 = max(0, int(x0)), min(w, int(x1) + 2), max(0, int(y0)), min(h, int(y1) + 2)
        a, b, o = A[n], B[n], O[n]
        det = a[0] * (b[1] * o[2] - o[1] * b[2]) - b[0] * (a[1] * o[2] - o[1] * a[2]) + o[0] * (a[1] * b[2] - b[1] * a[2])
        if abs(det) < 1e-7:
            continue
        i00, i01, i02 = (b[1] * o[2] - o[1] * b[2]) / det, (o[0] * b[2] - b[0] * o[2]) / det, (b[0] * o[1] - o[0] * b[1]) / det
        i10, i11, i12 = (o[1] * a[2] - a[1] * o[2]) / det, (a[0] * o[2] - o[0] * a[2]) / det, (o[0] * a[1] - a[0] * o[1]) / det
        i20, i21, i22 = (a[1] * b[2] - b[1] * a[2]) / det, (b[0] * a[2] - a[0] * b[2]) / det, (a[0] * b[1] - b[0] * a[1]) / det
        th, tw = dim[n]
        for y in range(iy0, iy1):
            dy = (y + .5 - h / 2) / f
            for x in range(ix0, ix1):
                dx = (x + .5 - w / 2) / f
                k = i20 * dx + i21 * dy + i22
                if k <= 1e-9:
                    continue
                q, r, z = (i00 * dx + i01 * dy + i02) / k, (i10 * dx + i11 * dy + i12) / k, 1 / k
                if q < 0 or q >= 1 or r < 0 or r >= 1 or z >= prof[y, x] or z < 1:
                    continue
                t = tex[off[n] + min(th - 1, int(r * th)) * tw + min(tw - 1, int(q * tw))]
                if t[3] <= .1:
                    continue
                prof[y, x] = z
                plein[y, x] = 1
                for c in range(3):
                    col[y, x, c] = t[c] * I0[n, c]


def rendre(S, W, H, yaw=0., pitch=6., cadre=36., centre=(0, 8, 0), lum=JOUR, ss=3, loin=95.):
    """Image W x H (RGBA) d'une liste de surfaces."""
    w, h = W * ss, H * ss
    cam = rot(np.radians(pitch), 0, 0) @ rot(0, np.radians(yaw), 0)
    f = h / cadre * loin
    c = np.asarray(centre, float)
    n = len(S)
    O, A, B, I0 = np.zeros((n, 3)), np.zeros((n, 3)), np.zeros((n, 3)), np.zeros((n, 3))
    Lk, L2 = np.array(lum["sens"]), np.array(lum["sens2"])
    Lk, L2 = Lk / np.linalg.norm(Lk), L2 / np.linalg.norm(L2)
    for i, s in enumerate(S):
        O[i], A[i], B[i], N = cam @ (s[0] - c) + (0, 0, loin), cam @ s[1], cam @ s[2], cam @ s[3]
        dos = N @ O[i] >= 0
        if dos:
            N = -N
        k = np.array(lum["amb"]) + max(0, N @ Lk) * np.array(lum["cle"]) + max(0, N @ L2) * np.array(lum["contre"]) + lum["haut"] * max(0, -N[1])
        if dos:
            k = k * .55
        I0[i] = np.maximum(k, 1. if lum["lueur"] else .9) if s[5] else k
    prof, col, plein = np.full((h, w), 1e9), np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.uint8)
    _raster(O, A, B, I0, *_paquet(S), w, h, f, prof, col, plein)
    p = plein.astype(np.float32)
    a = p.reshape(H, ss, W, ss).mean((1, 3))
    m = col.reshape(H, ss, W, ss, 3).sum((1, 3)) / np.maximum(p.reshape(H, ss, W, ss).sum((1, 3)), 1)[..., None]
    return Image.fromarray((np.clip(np.dstack([m, a]), 0, 1) * 255 + .5).astype(np.uint8), "RGBA")


# ------------------------------------------------------------------------------------------------ ombres cuites
@njit(cache=False, parallel=True, fastmath=True)
def _occ(P, N, D, sO, sA, sB, sN, sa, sb, sk, off, dim, alpha, port):
    out = np.ones(P.shape[0], np.float32)
    for i in prange(P.shape[0]):
        s, tot = 0., 0.
        for j in range(D.shape[0]):
            c = D[j, 0] * N[i, 0] + D[j, 1] * N[i, 1] + D[j, 2] * N[i, 2]
            if c <= .05:
                continue
            p = c * (.75 - .25 * D[j, 1])                 # la lumière vient un peu plus d'en haut
            tot += p
            best = port
            for k in range(sO.shape[0]):
                den = D[j, 0] * sN[k, 0] + D[j, 1] * sN[k, 1] + D[j, 2] * sN[k, 2]
                if abs(den) < 1e-6:
                    continue
                ox, oy, oz = sO[k, 0] - P[i, 0], sO[k, 1] - P[i, 1], sO[k, 2] - P[i, 2]
                t = (ox * sN[k, 0] + oy * sN[k, 1] + oz * sN[k, 2]) / den
                if t <= .03 or t >= best:
                    continue
                qx, qy, qz = D[j, 0] * t - ox, D[j, 1] * t - oy, D[j, 2] * t - oz
                u = (qx * sA[k, 0] + qy * sA[k, 1] + qz * sA[k, 2]) * sa[k]
                if u < 0 or u >= 1:
                    continue
                v = (qx * sB[k, 0] + qy * sB[k, 1] + qz * sB[k, 2]) * sb[k]
                if v < 0 or v >= 1:
                    continue
                if alpha[off[k] + int(v * dim[k, 0]) * dim[k, 1] + int(u * dim[k, 1])] > .1:
                    best = t
            s += p * min(1., best / port) ** .6
        out[i] = s / max(tot, 1e-6)
    return out


def _sphere(n):
    i = np.arange(n) + .5
    phi, th = np.arccos(1 - 2 * i / n), np.pi * (1 + 5 ** .5) * i
    return np.stack([np.cos(th) * np.sin(phi), np.cos(phi), np.sin(th) * np.sin(phi)], 1)


def cuire(B, deja=(), pose=None, port=5.5, k=.85, n=150):
    """Ombres douces dans les images (une fois). deja : boîtes déjà cuites, qui font seulement de l'ombre."""
    S = [s for s in surfaces(B, pose) if not s[5]]
    off, dim, tex = _paquet(S)
    arr = lambda i: np.array([s[i] for s in S], float)
    sO, sA, sB, sN = arr(0), arr(1), arr(2), arr(3)
    sa, sb = 1 / (sA ** 2).sum(1), 1 / (sB ** 2).sum(1)
    D = _sphere(n)
    vus = {id(b) for b in deja}
    for s in S:
        if id(s[6]) in vus or not s[6].ombre:
            continue
        im = s[4]
        h, w = im.shape[:2]
        v, u = np.nonzero(im[..., 3] > .1)
        if not len(v):
            continue
        P = s[0] + ((u + .5) / w)[:, None] * s[1] + ((v + .5) / h)[:, None] * s[2] + s[3] * .02
        o = _occ(P, np.repeat(s[3][None], len(P), 0), D, sO, sA, sB, sN, sa, sb, 0, off, dim, tex[:, 3], port)
        o = np.clip(o * 1.12, 0, 1)[:, None]
        im = im.copy()
        kk = .4 if s[6].nom == "cuisse" else k
        im[v, u, :3] *= (1 - kk) + kk * o ** np.array([.95, 1.25, 1.2])
        s[6].img[s[7]] = im
    return B


def atlas(B, taille=512):
    """Range toutes les faces dessinées dans une texture carrée : (image, part occupée) ou None si ça ne tient pas."""
    R = sorted({id(b.img[f]): b.img[f] for b in B for f in (1, 2, 4, 8, 16, 32) if b.faces & f}.values(), key=lambda i: (-i.shape[0], -i.shape[1]))
    a, hz, plein = np.zeros((taille, taille, 4), np.float32), np.zeros(taille, int), 0
    for i in R:
        h, w = i.shape[:2]
        ys = np.lib.stride_tricks.sliding_window_view(hz, w).max(1)
        x = int(np.argmin(ys)); y = int(ys[x])
        if y + h > taille:
            return None
        a[y:y + h, x:x + w] = i
        hz[x:x + w] = y + h
        plein += h * w
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8), "RGBA"), plein / taille ** 2
