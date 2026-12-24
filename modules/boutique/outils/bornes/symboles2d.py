"""Dessins plats des bornes : trèfle biologique, néons, manomètre, marbre, frises, fonds d'écran, titres."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import dessin2d as d2
from dessin2d import LAITON, NOIR, OR, OSWALD, Relief, bruit, flou, rgb


def grille(h, w):
    return np.mgrid[0:h, 0:w].astype(np.float32)


# ====================================================================== Rotten
def biohazard_masque(n, r=0.94):
    """Trèfle « danger biologique » (0..1), tracé au compas."""
    k = 3
    N = n * k
    g = (np.arange(N) + 0.5) / N * 2 - 1
    X, Y = np.meshgrid(g, -g)
    u = r / 26.0
    X, Y = X / u, Y / u
    m, cr, q = np.zeros_like(X, bool), np.zeros_like(X, bool), np.hypot(X, Y)
    for i in range(3):
        a = math.radians(90 + 120 * i)
        cx, cy = math.cos(a), math.sin(a)
        m |= np.hypot(X - 11 * cx, Y - 11 * cy) < 15
        cr |= np.hypot(X - 15 * cx, Y - 15 * cy) < 10.5
    m &= ~cr
    for i in range(3):
        a = math.radians(90 + 120 * i)
        lx, ly = X * math.cos(a) + Y * math.sin(a), -X * math.sin(a) + Y * math.cos(a)
        m &= ~((np.abs(ly) < 2.0) & (lx > 20))
        m &= ~((np.abs(ly) < 0.8) & (lx > 0) & (lx < 9))
    m &= q > 3
    m |= (q > 9.6) & (q < 13.2) & cr
    return d2.reduire(m.astype(np.float32), n, n).clip(0, 1)


def neon_biohazard(n):
    """Disque d'émail noir cerclé de laiton ; le trèfle et l'anneau sont en néon vert."""
    r = Relief(n, n, 0x15181A, 0, 0.25)
    r.alpha(r.rond(n / 2, n / 2, n / 2 - 1))
    r.bosse(np.abs(r.rond(n / 2, n / 2, n / 2 - 5)) - 4, 4, 4, True, coul=LAITON, metal=1, rug=0.2)
    r.rivets([(n / 2 + (n / 2 - 5) * math.cos(math.radians(a)), n / 2 + (n / 2 - 5) * math.sin(math.radians(a))) for a in range(0, 360, 30)], 1.7, 1.4, coul=LAITON, metal=1, rug=0.2)
    c, _ = r.rendre()
    k = 4
    b = biohazard_masque(n * k, 0.70)
    e = Relief(n * k, n * k, ss=1).masque(b)
    y, x = grille(n * k, n * k)
    an = np.abs(np.hypot(x - n * k / 2, y - n * k / 2) - n * k * 0.405)
    d = np.minimum(np.abs(e) / k, an / k)          # contour lumineux du trèfle, et l'anneau
    coeur, halo = np.clip(1.6 - d, 0, 1), np.exp(-(d / 4.5) ** 1.3)
    plein = np.clip(-e / k, 0, 1) * 0.16
    v = rgb(0x6CFF1E)
    l = d2.reduire(((halo * 0.42 + plein)[..., None] * v + coeur[..., None] * np.array([0.88, 1.0, 0.72], np.float32)).astype(np.float32), n, n).clip(0, 1)
    c[..., :3] = (c[..., :3] + l * 0.75).clip(0, 1)
    l *= c[..., 3:]
    return c, l


def manometre(n):
    r = Relief(n, n, 0xF2ECDC, 0, 0.4)
    r.alpha(r.rond(n / 2, n / 2, n / 2 - 1))
    r.bosse(np.abs(r.rond(n / 2, n / 2, n / 2 - 4.5)) - 3.5, 4, 3.5, True, coul=LAITON, metal=1, rug=0.2)
    c = n / 2
    for i in range(11):
        a = math.radians(225 - 27 * i)
        r.peint(r.trait(c + (n * 0.30) * math.cos(a), c - (n * 0.30) * math.sin(a), c + (n * 0.37) * math.cos(a), c - (n * 0.37) * math.sin(a), 0.7), 0xC01818 if i > 7 else 0x202020)
    a = math.radians(5)
    r.bosse(r.trait(c, c, c + n * 0.30 * math.cos(a), c - n * 0.30 * math.sin(a), 1.1), 1.5, 1, coul=0xC01818)
    r.bosse(r.rond(c, c, 3.4), 2, 2, True, coul=0x303030, metal=1)
    k, _ = r.rendre()
    return k, np.zeros((n, n, 3), np.float32)


def cuve(rendus, w=440, h=348):
    """Façade de Rotten : le zombie enfermé dans une cuve de liquide vert éclairée par le fond."""
    y, x = grille(h, w)
    u, v = x / w, y / h
    n = bruit(h, w, 120, 3, 5)
    lum = np.exp(-(((u - 0.5) / 0.34) ** 2 + ((v - 0.42) / 0.55) ** 2))
    f = rgb(0x0B1A08) + rgb(0x58E81E) * (lum * (0.62 + 0.35 * n))[..., None]
    # rayons verticaux
    f *= (0.86 + 0.14 * np.sin(u * 60 + 6 * n) * np.sin(u * 23))[..., None]
    z = d2.lire(rendus + "/rotten/zombie_a.png", 330)
    im = np.zeros((h, w, 4), np.float32)
    d2.melange(im, z, (w - 330) // 2, h - 318)
    a = im[..., 3:]
    g = f * 0.75
    corps = im[..., :3] * 0.80 + rgb(0x3FB010) * 0.16
    f = f * (1 - flou(a[..., 0], 7)[..., None] * 0.45)
    f = f * (1 - a) + corps * a
    g = g * (1 - a) + corps * a * 0.45 + (im[..., 1:2] > 0.93) * (im[..., 0:1] > 0.55) * a * rgb(0xB6FF2A) * 0.8
    q = np.random.RandomState(8)
    for _ in range(70):
        bx, by, br = q.uniform(0, w), q.uniform(0, h), q.uniform(1.5, 7)
        d = np.hypot(x - bx, y - by)
        k = np.clip(1 - np.abs(d - br) / 1.3, 0, 1) * 0.42 + np.clip(1 - np.hypot(x - bx + br * 0.4, y - by + br * 0.4) / (br * 0.35), 0, 1) * 0.7
        f += k[..., None] * rgb(0xD8FFA0)
        g += k[..., None] * rgb(0xD8FFA0) * 0.6
    # bandeau de danger au pied de la cuve
    b = np.clip((v - 0.865) * h / 2, 0, 1)
    s = ((x + y) % 44) < 22
    ban = np.where(s[..., None], rgb(0xF2B414), rgb(0x141516)) * (1.05 - 0.4 * (v - 0.865) / 0.135)[..., None]
    f = f * (1 - b[..., None]) + ban * b[..., None]
    g = g * (1 - b[..., None]) + ban * b[..., None] * 0.35
    return f.clip(0, 1), g.clip(0, 1)


# ====================================================================== Olympe
def marbre_plan(h, w, graine=1, veine=0x9AA0AC, base=0xF1EDE4, f=1.0):
    """Marbre blanc : grandes veines grises et dorées, fines."""
    n1, n2, n3 = bruit(h, w, 0.8 * max(h, w) * f, graine, 5), bruit(h, w, 0.5 * max(h, w) * f, graine + 7, 5), bruit(h, w, 0.3 * max(h, w) * f, graine + 13, 5)
    c = rgb(base) * (0.93 + 0.09 * n3)[..., None]
    # les veines apparaissent et s'effacent : jamais une ligne continue de carte
    m1, m2 = np.clip((n3 - 0.45) * 4, 0, 1), np.clip((0.58 - n3) * 4, 0, 1)
    v1 = (np.exp(-np.abs(n1 - 0.5) / 0.010) * 0.50 + np.exp(-np.abs(n1 - 0.5) / 0.06) * 0.24) * m1
    v2 = np.exp(-np.abs(n2 - 0.42) / 0.010) * 0.30 * m2
    v3 = np.exp(-np.abs(n1 - 0.60) / 0.007) * 0.45 * m2
    c = c + (rgb(veine) - c) * np.clip(v1 + v2, 0, 0.8)[..., None]
    return (c + (rgb(0xC9A05A) - c) * np.clip(v3, 0, 0.6)[..., None]).clip(0, 1)


def marbre(w, h, graine=1):
    r = Relief(w, h, 0xFFFFFF, 0, 0.15)
    r.c = marbre_plan(h * r.ss, w * r.ss, graine)
    return r.rendre(0.50, 0.62)


def flanc_marbre():
    """Côté de la borne : marbre encadré d'or, foudre d'or en relief dans un médaillon bleu nuit."""
    r = Relief(128, 448, 0xFFFFFF, 0, 0.16)
    r.c = marbre_plan(448 * r.ss, 128 * r.ss, 5)
    o = dict(coul=OR, metal=1, rug=0.18)
    r.bosse(np.abs(r.rect(6, 6, 122, 442, 4)) - 2.0, 2.4, 2.0, True, **o)
    p = r.rect(16, 18, 112, 430, 4)
    r.bosse(p, -2.0, 2)
    r.bosse(np.abs(p) - 1.0, 1.4, 1.0, True, **o)
    q = r.rond(64, 150, 40)
    r.peint(q, 0x16265E, 0, 0.2)
    r.bosse(np.abs(q) - 2.6, 3.0, 2.6, True, **o)
    r.bosse(np.abs(q + 6) - 0.7, 1.0, 0.7, True, **o)
    e = [(-0.10, 0.36), (0.13, 0.36), (0.045, 0.10), (0.16, 0.10), (-0.10, -0.40), (-0.02, -0.06), (-0.14, -0.06)]
    r.bosse(r.polygone([(64 + x * 78, 150 - y * 78) for x, y in e]), 3.6, 3.0, **o)
    # deux palmes sous le médaillon
    for s in (-1, 1):
        for i in range(6):
            a = math.radians(-90 + s * (14 + i * 15))
            cx, cy = 64 + 50 * math.cos(a), 150 - 50 * math.sin(a)
            t = a + math.pi / 2 * s
            r.bosse(r.trait(cx, cy, cx + 9 * math.cos(t + s * 0.5), cy - 9 * math.sin(t + s * 0.5), 2.6), 2.4, 2.6, True, **o)
    # clef grecque verticale en bas
    for i in range(5):
        meandre(r, 40, 262 + i * 30, 48, 24, 2.3, o)
    return r.rendre(0.50, 0.62)


def meandre(r, x, y, w, h, e, o):
    """Un motif de clef grecque dans le rectangle donné."""
    p = [(0, 1), (0, 0), (1, 0), (1, 1), (0.36, 1), (0.36, 0.42), (0.68, 0.42), (0.68, 0.68)]
    d = None
    for (a, b), (c, f) in zip(p, p[1:]):
        t = r.trait(x + a * w, y + b * h, x + c * w, y + f * h, e)
        d = t if d is None else np.minimum(d, t)
    r.bosse(d, 1.8, 1.6, **o)


def frise_grecque(w, h):
    """Bande de clefs grecques dorées sur bleu nuit (se répète en hauteur)."""
    r = Relief(w, h, 0x14235A, 0, 0.22)
    r.grain(0.1, 30, 3, 0.2)
    o = dict(coul=OR, metal=1, rug=0.18)
    n = 4
    for i in range(n):
        meandre(r, 16, i * h / n + 8, w - 32, h / n - 16, 3.2, o)
    for x in (4, w - 4):
        r.bosse(r.rect(x - 2.5, -9, x + 2.5, h + 9, 2), 2.5, 2.5, True, **o)
    return r.rendre()


def colonne_cannelee(w, h):
    """Fût de colonne vu de face (demi-tour visible) : sept cannelures de marbre, galbe éclairé."""
    r = Relief(w, h, 0xFFFFFF, 0, 0.2)
    r.c = marbre_plan(h * r.ss, w * r.ss, 9, f=0.6)
    a = np.arcsin(np.clip(r.X / w * 2 - 1, -1, 1)) / np.pi + 0.5
    u = (a * 7) % 1.0
    s = np.sin(math.pi * u)
    r.c *= ((0.50 + 0.50 * (1 - s ** 2 * 0.85)) * (0.62 + 0.38 * np.sqrt(np.clip(1 - (r.X / w * 2 - 1.15) ** 2 / 1.6, 0, 1))))[..., None]
    r.z += -1.2 * s ** 0.7
    return r.rendre(0.72, 0.52, 0.25)


def fronton(w, h):
    """Fronton du temple : triangle de marbre bordé d'or, tympan bleu nuit, foudre et rayons d'or."""
    r = Relief(w, h, 0xFFFFFF, 0, 0.16)
    r.c = marbre_plan(h * r.ss, w * r.ss, 14, f=0.7)
    o = dict(coul=OR, metal=1, rug=0.18)
    t = r.polygone([(0, h), (w / 2, 0), (w, h)])
    t2 = t + 13
    r.peint(t2, 0x14235A, 0, 0.25)
    r.bosse(t2, -2.5, 2)
    a = np.arctan2(h * 0.62 - r.Y, r.X - w / 2)
    ra = np.sin(a * 22)
    r.peint(np.maximum(t2 + 3, -ra * 8), 0x24409A, 0, 0.25, force=0.8, doux=2)
    r.bosse(np.abs(t2 + 1) - 2.6, 3.0, 2.6, True, **o)
    r.bosse(np.abs(t + 3) - 2.2, 2.6, 2.2, True, **o)
    e = [(-0.10, 0.36), (0.13, 0.36), (0.045, 0.10), (0.16, 0.10), (-0.10, -0.40), (-0.02, -0.06), (-0.14, -0.06)]
    cy = h * 0.62
    r.bosse(r.polygone([(w / 2 + x * 88, cy - y * 78) for x, y in e]), 4.5, 3.5, **o)
    for s in (-1, 1):
        for i in range(7):
            x0 = w / 2 + s * (26 + i * 12.5)
            y0 = cy + 18 + i * 1.2
            r.bosse(r.trait(x0, y0, x0 + s * 10, y0 - 8, 2.5), 2.6, 2.5, True, **o)
            if i < 5:
                r.bosse(r.trait(x0, y0 + 5, x0 + s * 10, y0 + 9, 2.3), 2.4, 2.3, True, **o)
    c, _ = r.rendre(0.50, 0.62)
    f = d2.reduire(r._k(r.polygone([(w / 2 + x * 88, cy - y * 78) for x, y in e]), ), w, h)[..., None]
    g = flou(f[..., 0], 7)[..., None] * rgb(0x6AB8FF) * 0.55 + f * rgb(0xFFE9A8) * 0.55
    return c, g.clip(0, 1)


def nuages(h, w, graine, bas=0.55, ech=0.35, detail=6):
    """Mer de nuages (0..1) : dense en bas, bords boursouflés."""
    n = bruit(h, w, ech * w, graine, detail)
    y = np.linspace(0, 1, h)[:, None]
    return np.clip((n * 0.55 + (y - bas) * 3.4 - 0.20) * 2.2, 0, 1)


def ciel_olympe(w, h, graine=2):
    """Ciel de l'Olympe à l'heure dorée : dégradé bleu -> or, rayons, nuages éclairés par-dessous."""
    y, x = grille(h, w)
    u, v = x / w, y / h
    t = np.interp(v, (0, 0.35, 0.62, 0.80, 1.0), (0, 1, 2, 3, 4))
    pal = np.stack([rgb(c) for c in (0x0B1C54, 0x1F4AA8, 0x6A7ED0, 0xF6B65A, 0xFFE3A0)])
    i = np.clip(t.astype(int), 0, 3)
    k = (t - i)[..., None]
    f = pal[i] * (1 - k) + pal[i + 1] * k
    a = np.arctan2(v - 0.78, (u - 0.5) * w / h)
    r = np.hypot((u - 0.5) * w / h, v - 0.78)
    ra = (0.5 + 0.5 * np.sin(a * 17 + 1.3) * np.sin(a * 7 + 0.4)) ** 2
    f += rgb(0xFFE6A8) * (ra * np.exp(-r / 0.75) * 0.55)[..., None] + rgb(0xFFF0C8) * (np.exp(-(r / 0.22) ** 2) * 0.75)[..., None]
    for g, ba, cl, fo in ((graine + 2, 0.66, 0xFFD9A0, 0x7A5C9A), (graine + 9, 0.82, 0xFFF4DC, 0xC08A8A)):
        n = nuages(h, w, g, ba)
        re = np.clip((n - np.roll(n, int(h * 0.02), 0)) * 6 + 0.55, 0, 1)
        c = rgb(fo) + (rgb(cl) - rgb(fo)) * re[..., None]
        al = np.clip(n * 1.25, 0, 1)[..., None] * 0.92
        f = f * (1 - al) + c * al
    return f.clip(0, 1)


def portes(rendus, w=440, h=348):
    """Façade de l'Olympe : les grandes portes d'or entrouvertes, la lumière qui passe, les nuages au pied."""
    f = ciel_olympe(w, h, 4)
    r = Relief(w, h, 0x000000, 0, 0.3, ss=2)
    o = dict(coul=OR, metal=1, rug=0.2)
    r.a[:] = 0
    pl = None
    cx = w / 2
    for s in (-1, 1):
        # vantail en perspective
        p = [(cx + s * 26, 46), (cx + s * 118, 24), (cx + s * 118, h - 20), (cx + s * 26, h - 44)]
        d = r.polygone(p)
        r.a = np.maximum(r.a, r._k(d))
        r.bosse(d, 5, 4, **o)
        for j in range(3):
            y0 = 66 + j * 72
            q = r.polygone([(cx + s * 38, y0 + 2), (cx + s * 106, y0 - 6), (cx + s * 106, y0 + 54), (cx + s * 38, y0 + 50)])
            r.bosse(q, -4, 3)
            r.bosse(q + 6, 4, 4, True)
            r.bosse(r.rond(cx + s * 72, y0 + 25, 12), 4, 5, True)
        # colonnes de chaque côté
        x0, x1 = cx + s * 126, cx + s * 176
        c = r.rect(min(x0, x1), 40, max(x0, x1), h - 6, 2)
        r.a = np.maximum(r.a, r._k(c))
        r.peint(c, 0xF1EDE4, 0, 0.3)
        u = (r.X - min(x0, x1)) / 50
        r.z += np.where(c < 0, 9 * np.sqrt(np.clip(1 - (2 * u - 1) ** 2, 0, 1)) - 2.6 * np.abs(np.sin(u * math.pi * 6)), 0)
        for y in (30, h - 14):
            b = r.rect(min(x0, x1) - 7, y - 8, max(x0, x1) + 7, y + 10, 3)
            r.a = np.maximum(r.a, r._k(b))
            r.bosse(b, 6, 5, True, **o)
    ar = r.rect(cx - 190, 2, cx + 190, 24, 2)
    r.a = np.maximum(r.a, r._k(ar))
    r.peint(ar, 0xF1EDE4, 0, 0.3)
    r.bosse(ar, 6, 4)
    r.bosse(np.abs(r.rect(cx - 186, 6, cx + 186, 20, 1)) - 1.6, 2, 1.6, True, **o)
    c, _ = r.rendre()
    y, x = grille(h, w)
    # la lumière sort entre les portes
    d = np.abs(x - cx)
    li = np.exp(-(d / 24) ** 2) + 0.55 * np.exp(-d / 60)
    f = f * 0.75 + rgb(0xFFF1C4) * (li * np.clip(1.2 - np.abs(y / h - 0.5), 0, 1))[..., None]
    im = f * (1 - c[..., 3:]) + c[..., :3] * c[..., 3:]
    im += rgb(0xFFD98A) * (np.exp(-d / 46) * 0.32)[..., None] * c[..., 3:]
    n = nuages(h, w, 23, 0.86, 0.22)
    re = np.clip((n - np.roll(n, 7, 0)) * 5 + 0.6, 0, 1)
    im = im * (1 - n[..., None] * 0.95) + (rgb(0xB9A6C8) + (rgb(0xFFF6E4) - rgb(0xB9A6C8)) * re[..., None]) * n[..., None] * 0.95
    im = im.clip(0, 1)
    return im * np.array([0.98, 0.95, 0.88], np.float32), im * 0.36
