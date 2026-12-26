"""Sang et verre étoilé posés sur les vitres pendant la cinématique (images percées, fines) : python traces.py DOSSIER_ASSETS."""
import os
import sys
import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../train'))
import matieres as M


def grille(w, h): y, x = np.mgrid[0:h, 0:w] + 0.5; return x, y


def sang(e, g):
    """Couleur et opacité d'une nappe de sang d'épaisseur e (0..1) : mince et claire au bord, sombre et luisante au cœur, liseré séché."""
    h, w = e.shape; x, y = grille(w, h); k = np.clip(e, 0, 1); n = M.fbm(x, y, 26.0, g, 5); c = M.melange(M.col(128, 12, 8) * np.ones((h, w, 1)), M.col(58, 4, 5) * np.ones((h, w, 1)), M.pas(0.15, 0.85, k + 0.4 * (n - 0.5)))
    c = c * (0.86 + 0.28 * M.fbm(x, y, 5.0, g + 1, 2))[..., None]; bord = np.exp(-((k - 0.10) / 0.06) ** 2); c = M.melange(c, M.col(44, 6, 6) * np.ones((h, w, 1)), 0.55 * bord); gy, gx = np.gradient(ndimage.gaussian_filter(k, 2.0)); l = np.clip((-gx * 0.6 - gy * 0.8) * 26, 0, 1); c = c + np.array([0.42, 0.30, 0.28]) * (l * M.pas(0.25, 0.6, k) * 0.55)[..., None]
    a = M.pas(0.02, 0.16, k) * (0.62 + 0.36 * M.pas(0.2, 0.7, k)); return np.concatenate([c, a[..., None]], 2)


def goutte(e, x, y, cx, cy, r, f=1.0): d = np.hypot((x - cx), (y - cy) / f); return np.maximum(e, np.clip((r - d) / (r * 0.45 + 1.0), 0, 1) * min(1, 0.45 + r / 14))


def coulures(e, x, y, r, base, n, long, larg):
    """Filets qui descendent, ondulent un peu et finissent par une goutte plus épaisse."""
    for _ in range(n):
        cx, cy = base(r); l, w = long * r.uniform(0.25, 1) ** 1.4, larg * r.uniform(0.5, 1.2); xx = cx + 2.6 * np.sin(y / 21.0 + r.uniform(0, 6)) * np.clip((y - cy) / 60, 0, 1); u = np.clip((y - cy) / l, 0, 1); d = np.abs(x - xx); e = np.maximum(e, np.clip((w * (1 - 0.45 * u) - d) / 1.8, 0, 1) * (y > cy) * (y < cy + l) * 0.62); e = goutte(e, x, y, cx + 2.6 * np.sin((cy + l) / 21.0), cy + l, w * 1.25, 1.5)
    return e


def impact(n=768):
    """Éclaboussure du choc : cœur plein aux bords déchirés, langues projetées, gouttelettes étirées vers l'extérieur, coulures."""
    x, y = grille(n, n); r = np.random.default_rng(5); cx, cy = n * 0.49, n * 0.43; dx, dy = x - cx, y - cy; a = np.arctan2(dy, dx); d = np.hypot(dx, dy); A = np.stack([np.cos(a), np.sin(a)]); f = M.fbm(A[0] * 60, A[1] * 60, 14.0, 21, 5); f2 = M.bruit(A[0] * 60, A[1] * 60, 2.4, 22); R = n * (0.105 + 0.12 * f + 0.17 * np.maximum(0, f2 - 0.62) * 2.0); e = np.clip((R - d) / (n * 0.055), 0, 1) * (0.55 + 0.6 * M.fbm(x, y, 40.0, 23, 4))
    for _ in range(620):
        an, q = r.uniform(0, 6.283), r.random() ** 0.7; q = n * (0.13 + 0.36 * q); s = max(0.8, r.exponential(2.4) * (1.35 - q / n)); et = r.uniform(1.0, 3.4); u, v = np.cos(an), np.sin(an); px, py = cx + u * q, cy + v * q; m = int(s * et + 6); X0, X1, Y0, Y1 = int(max(0, px - m)), int(min(n, px + m)), int(max(0, py - m)), int(min(n, py + m))
        if X1 <= X0 or Y1 <= Y0: continue
        X, Y = x[Y0:Y1, X0:X1] - px, y[Y0:Y1, X0:X1] - py; w = np.hypot((X * u + Y * v) / et, -X * v + Y * u); e[Y0:Y1, X0:X1] = np.maximum(e[Y0:Y1, X0:X1], np.clip((s - w) / 1.2, 0, 1) * min(0.8, 0.30 + s / 12))
    e = coulures(e, x, y, r, lambda r: (cx + r.normal(0, n * 0.085), cy + r.uniform(0.02, 0.14) * n), 17, n * 0.40, 4.2); return sang(e * M.pas(0, 14, np.minimum(np.minimum(x, n - x), np.minimum(y, n - y))), 24)


def trainee(w=1024, h=256):
    """Visage traîné sur le verre : bandes râpées, plus épaisses au départ, stries de peau, coulures fines."""
    x, y = grille(w, h); r = np.random.default_rng(8); m = h * 0.40 + 12 * M.fbm(x, y * 0, 180.0, 31, 3); l = h * (0.20 + 0.10 * M.fbm(x, y * 0, 120.0, 32, 4)); b = 1 - np.abs(y - m) / l; st = M.bruit(x, y, (240.0, 3.4), 33) * 0.6 + M.bruit(x, y, (90.0, 9.0), 34) * 0.4; e = np.clip(b * 1.5, 0, 1) * M.pas(0.34, 0.74, st + 0.20 * (1 - x / w)) * (0.40 + 0.45 * M.fbm(x, y, 60.0, 35, 4)); e = np.maximum(e, np.clip(b * 1.2, 0, 1) * 0.10 * M.pas(0.3, 0.6, st))
    e = coulures(e, x, y, r, lambda r: (r.uniform(0, w), h * 0.40 + r.uniform(0, 0.10) * h), 34, h * 0.42, 2.6); return sang(e, 36)


def lambeaux(w=1024, h=512):
    """Huit morceaux collés au verre : chair, peau, cheveux, dent."""
    o = np.zeros((h, w, 4)); s = w // 4
    for i in range(8):
        x, y = grille(s, s); u, v = (x - s / 2) / s, (y - s / 2) / s; a = np.arctan2(v, u); d = np.hypot(u, v * (1.0 + 0.4 * (i % 3))); f = M.fbm(np.cos(a) * 20, np.sin(a) * 20, 17.0, 40 + i, 3); R = 0.10 + 0.24 * f; k = np.clip((R - d) / 0.05, 0, 1); n = M.fbm(x, y, 16.0, 50 + i, 5); fi = M.crete(x, y, 13.0, 60 + i, 3) if hasattr(M, 'crete') else M.bruit(x, y, (4.0, 22.0), 60 + i)
        if i == 6: mask = (M.bruit(x + 30 * np.sin(y / 40.0), y, (2.6, 60.0), 70) > 0.62) & (d < 0.40 * (0.5 + f)); c = M.col(46, 30, 22) * (0.6 + 0.8 * n)[..., None]; A = mask * 1.0
        elif i in (2, 7): k = np.clip((0.12 - np.hypot(u, v * 0.62)) / 0.02, 0, 1); c = M.melange(M.col(222, 206, 160) * np.ones((s, s, 1)), M.col(150, 40, 30) * np.ones((s, s, 1)), M.pas(0.02, 0.16, v)) * (0.8 + 0.3 * n)[..., None]; A = k
        else: c = M.melange(M.col(148, 40, 32) * np.ones((s, s, 1)), M.col(64, 8, 8) * np.ones((s, s, 1)), M.pas(0.35, 0.7, n)); c = M.melange(c, M.col(196, 142, 116) * np.ones((s, s, 1)), 0.5 * M.pas(0.6, 0.8, fi) * (i % 2)); gy, gx = np.gradient(ndimage.gaussian_filter(k * 10 + n * 6, 1.5)); c = np.clip(c * (1 - (gx + gy) * 0.5)[..., None], 0, 1); A = M.pas(0.02, 0.25, k)
        o[(i // 4) * s:(i // 4 + 1) * s, (i % 4) * s:(i % 4 + 1) * s] = np.concatenate([c, (A * 0.97)[..., None]], 2)
    return o


def fissures(n=768):
    """Verre étoilé : pastille broyée, rayons brisés de plus en plus fins, arcs entre eux, liserés clairs."""
    x, y = grille(n, n); r = np.random.default_rng(3); c0 = np.array([n * 0.5, n * 0.5]); a = np.zeros((n, n))
    def trait(p, q, w, f):
        nonlocal a
        X0, X1, Y0, Y1 = [int(np.clip(v, 0, n)) for v in (min(p[0], q[0]) - 4, max(p[0], q[0]) + 4, min(p[1], q[1]) - 4, max(p[1], q[1]) + 4)]
        if X1 <= X0 or Y1 <= Y0: return
        X, Y = x[Y0:Y1, X0:X1], y[Y0:Y1, X0:X1]; d = q - p; l = max(1e-6, d @ d); t = np.clip(((X - p[0]) * d[0] + (Y - p[1]) * d[1]) / l, 0, 1); e = np.hypot(X - p[0] - d[0] * t, Y - p[1] - d[1] * t); a[Y0:Y1, X0:X1] = np.maximum(a[Y0:Y1, X0:X1], np.clip(w - e + 0.5, 0, 1) * f)
    R = []
    for k in range(19):
        an = (k + r.uniform(-0.35, 0.35)) / 19 * 6.283; L = n * r.uniform(0.24, 0.49); p = c0 + 0; P = [p]; m = 9
        for j in range(1, m + 1): an2 = an + r.normal(0, 0.011) * j ** 0.3 + 0.05 * (k % 3 - 1) * (j / m) ** 2; P.append(c0 + L * (j / m) * np.array([np.cos(an2), np.sin(an2)]))
        for j in range(m): trait(P[j], P[j + 1], 1.5 * (1 - 0.65 * j / m), 0.95 - 0.55 * j / m)
        if r.random() < 0.7: j = r.integers(3, 7); q = P[j] + n * 0.12 * np.array([np.cos(an + r.choice((-0.6, 0.6))), np.sin(an + r.choice((-0.6, 0.6)))]); trait(P[j], q, 0.8, 0.5)
        R.append(P)
    for j in (1, 2, 3, 5):
        for k in range(19):
            if r.random() < 0.80 - 0.09 * j: trait(R[k][j], R[(k + 1) % 19][j], 0.9, 0.62 - 0.07 * j)
    d = np.hypot(x - c0[0], y - c0[1]); po = M.pas(n * 0.055, n * 0.030, d + 14 * (M.bruit(x, y, 9.0, 80) - 0.5)); a = np.maximum(a, po * (0.45 + 0.5 * (M.bruit(x, y, 3.0, 81) > 0.5))); a = np.maximum(a, 0.16 * M.pas(n * 0.16, n * 0.04, d)); c = M.col(226, 236, 240) * (0.80 + 0.25 * M.bruit(x, y, 4.0, 82))[..., None]; return np.concatenate([c, a[..., None]], 2)


if __name__ == '__main__':
    v = sys.argv[1] + '/textures/cine/'; os.makedirs(v, exist_ok=True)
    for n, f in (('sang_impact', impact), ('sang_trainee', trainee), ('lambeaux', lambeaux), ('fissures', fissures)): o = np.clip(f(), 0, 1); o[o[..., 3] < 0.004, :3] = o[o[..., 3] > 0.5, :3].mean(0); Image.fromarray((o * 255 + 0.5).astype(np.uint8), 'RGBA').save(v + n + '.png', optimize=True)
