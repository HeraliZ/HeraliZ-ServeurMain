"""Atlas de La Fusée (textures/machine/crash.png et crash_glow.png). Rectangles partagés avec CrashDesign.java.

    python atlas_crash.py DOSSIER_RENDUS DOSSIER_TEXTURES
"""
import math
import sys

import numpy as np

import atlas_plinko as ap
import atlas_rotten as ar
import dessin2d as d2
import feuille_bornes as fb
import symboles2d as s2
from dessin2d import LAITON, NOIR, OR, Relief, bruit, flou, rgb

R = dict(ecran=(0, 0, 640, 544), enseigne=(0, 544, 640, 152), pupitre=(0, 696, 1024, 64), bois=(640, 0, 256, 192), laiton=(896, 0, 128, 128), noir=(896, 128, 64, 64), sombre=(960, 128, 64, 64),
         rouge=(640, 192, 128, 128), ivoire=(768, 192, 128, 128), flamme=(896, 192, 128, 128), danger=(640, 320, 256, 64), led=(896, 320, 64, 64), chaud=(960, 320, 64, 64), tole=(640, 384, 256, 160),
         cible=(896, 384, 128, 128), ampoule=(896, 512, 64, 64), hublot=(960, 512, 64, 64), treillis=(640, 544, 128, 152), vitre=(768, 544, 128, 152), bande=(896, 576, 128, 16))
O = dict(coul=OR, metal=1, rug=0.18)


def ecran(w, h):
    """Écran de tir : ciel de nuit qui descend vers l'horizon vert, quadrillage fin, étoiles, trajectoire en pointillés, pas de tir."""
    k = 2
    W, H = w * k, h * k
    y, x = s2.grille(H, W)
    u, v = x / W, y / H
    f = rgb(0x03100C) * (1 - v)[..., None] + rgb(0x0C3A26) * (v ** 1.4)[..., None]
    f += rgb(0x1F8A4E) * (np.exp(-((v - 0.90) / 0.10) ** 2) * 0.42)[..., None]
    q = np.random.RandomState(3)
    for _ in range(120):
        sx, sy = q.uniform(0, W), q.uniform(0, 0.70 * H)
        ys, xs = int(sy), int(sx)
        a, b = slice(max(0, ys - 4), ys + 5), slice(max(0, xs - 4), xs + 5)
        f[a, b] += (np.exp(-((x[a, b] - sx) ** 2 + (y[a, b] - sy) ** 2) / 2.2) * q.uniform(0.15, 0.55))[..., None] * rgb(0xC8FFE0)
    # quadrillage
    for n, fo, e in ((40, 0.10, 0.8), (8, 0.20, 1.1)):
        gx, gy = np.abs((u * n + 0.5) % 1 - 0.5) * W / n, np.abs((v * n * h / w + 0.5) % 1 - 0.5) * W / n
        f += rgb(0x3AE07A) * ((np.clip(e * k - np.minimum(gx, gy), 0, 1)) * fo)[..., None]
    # relief de l'horizon et portique au loin
    ho = 0.905 + 0.010 * np.sin(u * 13) + 0.006 * np.sin(u * 31 + 1)
    m = np.clip((v - ho) * H / 2, 0, 1)[..., None]
    f = f * (1 - m) + rgb(0x041A10) * m
    f += rgb(0x5AFFA0) * (np.exp(-(np.abs(v - ho) * H / 2.4) ** 2) * 0.55)[..., None]
    # cercles de visée en haut à droite
    c0, c1 = 0.80 * W, 0.24 * H
    d = np.hypot(x - c0, y - c1)
    for r0 in (0.055, 0.105, 0.155):
        f += rgb(0x3AE07A) * (np.exp(-((d - r0 * W) / 1.8) ** 2) * 0.20)[..., None]
    cr = np.minimum(np.abs(x - c0), np.abs(y - c1))
    f += rgb(0x3AE07A) * (np.exp(-(cr / 1.6) ** 2) * (d < 0.18 * W) * 0.16)[..., None]
    a = (np.arctan2(y - c1, x - c0) + 2.2) % (2 * math.pi)
    f += rgb(0x3AE07A) * (np.clip(1 - a / 0.9, 0, 1) * (d < 0.155 * W) * 0.16)[..., None]
    f *= (0.94 + 0.06 * np.sin(y * 1.6))[..., None]
    b = np.minimum(np.minimum(u, 1 - u) * w / h, np.minimum(v, 1 - v))
    f *= np.clip(0.42 + b / 0.10, 0, 1)[..., None]
    return d2.reduire(f.clip(0, 1), w, h).clip(0, 1)


def petite_fusee(r, cx, cy, t, inc):
    """Fusée dessinée (ivoire et rouge), pour l'enseigne."""
    c, s = math.cos(inc), math.sin(inc)

    def P(x, y):
        return cx + t * (x * c - y * s), cy + t * (x * s + y * c)
    for sg in (-1, 1):
        d = r.polygone([P(sg * 0.20, 0.30), P(sg * 0.46, 0.62), P(sg * 0.46, 0.86), P(sg * 0.18, 0.62)])
        r.bosse(d, 3, 3, True, coul=0xD8201C, metal=0, rug=0.15)
    co = [P(-0.16, 0.66), P(-0.25, 0.30), P(-0.25, -0.10), P(-0.17, -0.42), P(0.17, -0.42), P(0.25, -0.10), P(0.25, 0.30), P(0.16, 0.66)]
    r.bosse(r.polygone(co), 6, 6, True, coul=0xF6EEDC, metal=0, rug=0.12)
    r.bosse(r.polygone([P(-0.175, -0.40), P(-0.10, -0.68), P(0, -0.92), P(0.10, -0.68), P(0.175, -0.40)]), 6, 5, True, coul=0xD8201C, metal=0, rug=0.12)
    x, y = P(0, 0.0)
    r.bosse(r.rond(x, y, 0.13 * t), 2, 2, True, **O)
    r.peint(r.rond(x, y, 0.085 * t), 0x3A9AE0, 0, 0.1)
    for a, b in ((0.74, 0xFFC83A), (0.88, 0xFF7A1A)):
        d = r.polygone([P(-0.11, 0.68), P(0.11, 0.68), P(0, a + 0.42)])
        r.peint(d, b, 0, 0.5, lum=b)


def enseigne():
    w, h = 640, 152
    r = Relief(w, h, 0x12204E, 0, 0.18)
    y, x = r.Y / h, r.X / w
    r.c = rgb(0x0C1638) * (1 - y)[..., None] + rgb(0x24408E) * y[..., None]
    q = np.random.RandomState(5)
    for _ in range(80):
        r.peint(r.rond(q.uniform(20, w - 20), q.uniform(14, h - 14), q.uniform(0.5, 1.3)), 0xFFF4D8, 0, 0.5, force=q.uniform(0.3, 0.9))
    e = r.rect(5, 5, w - 5, h - 5, 18)
    r.peint(-(e + 20), 0x8E1418, 0, 0.2)
    r.bosse(np.abs(e + 21) - 1.7, 2.0, 1.7, True, **O)
    r.bosse(np.abs(e) - 3, 3.4, 3, True, **O)
    d = ap.mot(r, "LA FUSÉE", w / 2, h / 2 + 5, 58, espace=9)
    petite_fusee(r, 92, h / 2, 42, 0.62)
    petite_fusee(r, w - 92, h / 2, 42, -0.62)
    c, g0 = r.rendre()
    c = c[..., :3]
    yy, xx = s2.grille(h, w)
    g = c * 0.22 + d2.reduire(r._k(d), w, h)[..., None] * rgb(0xFFC85A) * 0.55 + g0 * 0.7
    pts = [(16 + (w - 32) * i / 34, v) for i in range(35) for v in (15.5, h - 15.5)] + [(v, 15.5 + (h - 31) * i / 7) for i in range(1, 7) for v in (15.5, w - 15.5)]
    for px, py in pts:
        a, b = slice(max(0, int(py - 9)), min(h, int(py + 10))), slice(max(0, int(px - 9)), min(w, int(px + 10)))
        dd = np.hypot(xx[a, b] - px, yy[a, b] - py)
        k = np.clip(5.6 - dd, 0, 1)[..., None]
        v = rgb(0xFFE6A8) * np.interp(dd, (0, 3, 5.6), (1.0, 0.9, 0.62))[..., None]
        c[a, b] = c[a, b] * (1 - k) + v * k
        g[a, b] = g[a, b] * (1 - k) + v * k * 0.75 + rgb(0xFFB040) * (np.exp(-(dd / 4.8) ** 2) * 0.22)[..., None]
    return c.clip(0, 1), g.clip(0, 1)


def pupitre():
    """Bandeau de commandes : cadrans de laiton, interrupteurs, voyants, plaques gravées."""
    w, h = 1024, 64
    r = Relief(w, h, 0x1C1F23, 0.1, 0.26)
    r.grain(0.08, 60, 9, 0.3)
    r.bosse(np.abs(r.rect(4, 4, w - 4, h - 4, 6)) - 1.7, 2.0, 1.7, True, **O)
    g = np.zeros((h, w, 3), np.float32)
    yy, xx = s2.grille(h, w)
    # cadrans
    for i, a in enumerate((2.2, 1.2, 0.5, 1.8)):
        x = 60 + i * 66
        r.bosse(r.rond(x, 32, 23), 4, 4, True, **O)
        r.bosse(r.rond(x, 32, 19), -2, 1.5)
        r.peint(r.rond(x, 32, 18.6), 0xF6EEDC, 0, 0.3)
        for j in range(9):
            t = math.radians(210 - 30 * j)
            r.peint(r.trait(x + 13 * math.cos(t), 32 - 13 * math.sin(t), x + 16.5 * math.cos(t), 32 - 16.5 * math.sin(t), 0.6), 0xC01818 if j > 6 else 0x202020)
        r.peint(r.trait(x, 32, x + 13 * math.cos(a), 32 - 13 * math.sin(a), 0.9), 0xC01818)
        r.bosse(r.rond(x, 32, 3), 2, 2, True, coul=0x303030, metal=1)
        g += (np.exp(-(np.hypot(xx - x, yy - 32) / 13) ** 2) * 0.20)[..., None] * rgb(0xFFE6B0)
    # interrupteurs
    for i in range(10):
        x = 346 + i * 30
        r.bosse(r.rect(x - 9, 14, x + 9, 50, 4), 2, 2, True, **O)
        r.bosse(r.rect(x - 5, 18, x + 5, 46, 3), -2, 1.5)
        r.peint(r.rect(x - 5, 18, x + 5, 46, 3), 0x0A0A0B, 0, 0.6)
        y = 26 if i % 3 else 38
        r.bosse(r.trait(x, 32, x, y, 3.0), 6, 3, True, coul=0xE0E4E8, metal=1, rug=0.12)
    # voyants
    for i, c in enumerate((0x3AFF5A, 0xFFB02A, 0xFF3020, 0x3AFF5A, 0xFFB02A, 0x3AFF5A, 0xFF3020)):
        x = 676 + i * 34
        r.bosse(r.rond(x, 32, 11), 3, 3, True, **O)
        r.peint(r.rond(x, 32, 7.4), c, 0, 0.1)
        r.bosse(r.rond(x, 32, 7.4), 3, 7, True)
        on = 1.0 if i in (0, 3, 4, 5) else 0.25
        dd = np.hypot(xx - x, yy - 32)
        g += (np.clip(7.4 - dd, 0, 1) * 0.8 * on + np.exp(-(dd / 9) ** 2) * 0.35 * on)[..., None] * rgb(c)
    p = r.rect(922, 16, 1000, 48, 4)
    r.bosse(p, 2, 2, coul=LAITON, metal=1, rug=0.25)
    ap.enseigne_carte(r, 944, 32, 10, 0, 0x1A1408, -1.4)
    ap.enseigne_carte(r, 978, 32, 10, 1, 0x8E1418, -1.4)
    r.rivets([(14, 14), (14, 50), (1010, 14), (1010, 50), (312, 32), (650, 32), (908, 32)], 2.8, 2.0, **O)
    c, _ = r.rendre()
    return c[..., :3], g.clip(0, 1)


def email(coul, graine):
    r = Relief(128, 128, coul, 0, 0.10)
    r.c *= (0.95 + 0.10 * bruit(128 * r.ss, 128 * r.ss, 60 * r.ss, graine, 3))[..., None]
    return r.rendre(0.62, 0.45)


def tole():
    """Tôle larmée noire, propre."""
    w, h = 256, 160
    r = Relief(w, h, 0x3A3F45, 0.65, 0.35)
    p = 20.0
    for dx, dy, s in ((0, 0, 1), (p / 2, p / 2, -1)):
        u, v = (r.X + dx) % p - p / 2, (r.Y + dy) % p - p / 2
        a = (u + s * v) * 0.7071
        b = (u - s * v) * 0.7071
        d = np.hypot(np.maximum(np.abs(a) - 4.2, 0), b * 1.25) - 1.7
        r.bosse(d, 2.0, 2.0, True)
    c, g = r.grain(0.05, 24, 5).rayures(16, 5, 0.05).rendre()
    # même clarté partout : les panneaux de l'estrade se touchent sans raccord visible
    c[..., :3] = (c[..., :3] - flou(c[..., :3], 22) + c[..., :3].mean((0, 1))).clip(0, 1)
    return c, g


def cible():
    """Aire de tir peinte : anneau jaune et noir, filet blanc."""
    n = 128
    r = Relief(n, n, 0x33383E, 0.5, 0.4)
    r.alpha(r.rond(64, 64, 63))
    d = np.hypot(r.X - 64, r.Y - 64)
    a = np.arctan2(r.Y - 64, r.X - 64)
    an = np.maximum(d - 62, 50 - d)
    s = np.sin(a * 14)
    r.peint(np.maximum(an, -s * 6), 0xF2B414, 0, 0.35)
    r.peint(np.maximum(an, s * 6), 0x17181A, 0, 0.35)
    r.peint(np.abs(d - 47.5) - 0.9, 0xF4EEDC, 0, 0.4)
    return r.rendre()


def treillis():
    """Portique : deux montants, croisillons rouges (image ajourée)."""
    w, h = 128, 152
    r = Relief(w, h, 0xC22A20, 0, 0.28)
    r.a[:] = 0
    ds = [r.rect(2, -9, 20, h + 9, 2), r.rect(w - 20, -9, w - 2, h + 9, 2), r.rect(0, -7, w, 7), r.rect(0, h - 7, w, h + 7), r.trait(14, 8, w - 14, h - 8, 5.2), r.trait(w - 14, 8, 14, h - 8, 5.2)]
    for d in ds:
        r.a = np.maximum(r.a, r._k(d))
    for d in ds[4:] + ds[:4]:
        r.bosse(d, 4, 4, True)
    r.rivets([(11, 12), (w - 11, 12), (11, h - 12), (w - 11, h - 12), (w / 2, h / 2)], 3.4, 2.4, coul=0xE8D8B0, metal=1, rug=0.3)
    c, _ = r.rendre()
    return d2.bouche_bords(c)


def hublot():
    r = Relief(64, 64, 0x3A9AE0, 0, 0.05)
    r.alpha(r.rond(32, 32, 30))
    r.bosse(np.abs(r.rond(32, 32, 24)) - 5.5, 5, 5.5, True, **O)
    r.c = np.where((r.rond(32, 32, 19) < 0)[..., None], (rgb(0x0C3A6E) * (r.Y / 64)[..., None] + rgb(0x7AD0FF) * (1 - r.Y / 64)[..., None]), r.c)
    c, _ = r.rendre()
    y, x = s2.grille(64, 64)
    c[..., :3] += (np.exp(-(((x - 26) / 5) ** 2 + ((y - 24) / 3.4) ** 2)) * 0.7)[..., None]
    c = d2.bouche_bords(c.clip(0, 1))
    return c, c[..., :3] * c[..., 3:] * 0.35


def flamme():
    y, x = s2.grille(128, 128)
    v = y / 127
    c = rgb(0xFFF0B0) * (1 - v)[..., None] + rgb(0xFF5A10) * v[..., None]
    return c.astype(np.float32), (c * (1 - 0.5 * v)[..., None]).astype(np.float32)


def main():
    textures = sys.argv[2]
    A = d2.Atlas(1024)
    A.c[..., :3] = 0.03
    e = ecran(640, 544)
    A.pose(R["ecran"], e, e * 0.95)
    A.pose(R["enseigne"], *enseigne())
    A.pose(R["pupitre"], *pupitre())
    A.pose(R["bois"], *fb.bois_verni(256, 192, 33).rendre())
    A.pose(R["laiton"], d2.reduire(fb.laiton()[0][..., :3], 128, 128))
    A.pose(R["noir"], *fb.noir())
    A.pose(R["sombre"], np.zeros((64, 64, 3), np.float32) + 0.045)
    A.pose(R["rouge"], *email(0xD22A20, 2))
    A.pose(R["ivoire"], *email(0xF6EEDC, 3))
    A.pose(R["flamme"], *flamme())
    r = Relief(256, 64, 0xF2B414, 0, 0.3)
    r.peint(((r.X + r.Y) % 42.67) - 21.33, 0x17181A, 0, 0.3)
    A.pose(R["danger"], *r.grain(0.05, 40, 4).rayures(12, 4, 0.05).rendre())
    A.pose(R["led"], np.ones((64, 64, 3), np.float32), np.ones((64, 64, 3), np.float32))
    y, x = s2.grille(64, 64)
    c = (rgb(0xFFE6B0) * np.interp(np.hypot(x - 32, y - 32), (0, 20, 45), (1, 0.95, 0.7))[..., None]).astype(np.float32)
    A.pose(R["chaud"], c, c)
    A.pose(R["tole"], *tole())
    A.pose(R["cible"], *cible())
    A.pose(R["ampoule"], *fb.ampoule())
    A.pose(R["hublot"], *hublot())
    t = treillis()
    A.pose(R["treillis"], t, None)
    A.pose(R["vitre"], ar.vitre(128, 152), None)
    A.pose(R["bande"], fb.bande(LAITON)[0][:, ::2])
    m = A.c[..., :3]
    q = np.where(m < 0.5, m * 1.22, 0.61 + (m - 0.5) * 0.78).clip(0, 1)
    q[0:544, 0:640] = m[0:544, 0:640]
    A.c[..., :3] = q
    A.ecrire(textures + "/crash.png", textures + "/crash_glow.png", (512, 512))


if __name__ == "__main__":
    main()
