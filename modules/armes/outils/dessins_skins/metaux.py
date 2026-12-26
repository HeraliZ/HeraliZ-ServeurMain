#!/usr/bin/env python3
"""Dessins des skins « métaux et joyaux » : canal rouge de la planche de dessins (canal 0).

    python metaux.py [sortie.png]

Cases (4 x 4, case 0 en haut à gauche), toutes raccordées à elles-mêmes sauf 2 et 6 :
 0  rinceaux d'armurier, volutes et acanthes (Or)          3  veines blanches du marbre        5  coutures d'or du kintsugi (Or craquelé)
 1  sarment et feuilles (Genesis)                          4  veines d'or du marbre            2  fleuron impérial (libre)    6  guilloché en soleil (Joyau impérial)
Tracé en formes vectorielles quatre fois plus grand, puis champ de distance (champ.py). Besoin : numpy et Pillow."""
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

ICI = Path(__file__).resolve().parent
sys.path.insert(0, str(ICI))
from champ import planche                                                    # noqa: E402

N = 1024


class Toile:
    """Dessin noir et blanc, coordonnées de 0 à 1 (y vers le bas) ; se boucle dans les deux sens si boucle."""

    def __init__(self, boucle=True):
        self.im = Image.new("L", (N, N), 0)
        self.d = ImageDraw.Draw(self.im)
        self.b = boucle

    def disque(self, x, y, r, v=255):
        for ox in ((-1, 0, 1) if self.b else (0,)):
            for oy in ((-1, 0, 1) if self.b else (0,)):
                a, b = (x + ox) * N, (y + oy) * N
                q = r * N
                if -q < a < N + q and -q < b < N + q:
                    self.d.ellipse((a - q, b - q, a + q, b + q), fill=v)

    def trait(self, pts, w0, w1=None, v=255, profil=None):
        """Trait le long de pts ; demi-largeur de w0 à w1, ou profil(t)."""
        w1 = w0 if w1 is None else w1
        lon = [0.0]
        for a, b in zip(pts, pts[1:]):
            lon.append(lon[-1] + math.dist(a, b))
        total = lon[-1] or 1.0
        for k, (a, b) in enumerate(zip(pts, pts[1:])):
            n = max(1, int(math.dist(a, b) * N / 1.5))
            for i in range(n + (k == len(pts) - 2)):
                f = i / n
                t = (lon[k] + (lon[k + 1] - lon[k]) * f) / total
                w = profil(t) if profil else w0 + (w1 - w0) * t
                if w > 0.0004:
                    self.disque(a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, w, v)


def bezier(a, b, c, d, n=28):
    out = []
    for i in range(n + 1):
        t = i / n
        u = 1 - t
        out.append(tuple(u ** 3 * a[k] + 3 * u * u * t * b[k] + 3 * u * t * t * c[k] + t ** 3 * d[k] for k in (0, 1)))
    return out


def feuille(T, x, y, ang, l, large, courbe=0.35, nervure=True, dents=0, creux=0.16):
    """Feuille en goutte : base (x, y), direction ang, longueur l, demi-largeur large, courbure ; nervure creusée."""
    pts = []
    for i in range(33):
        t = i / 32
        a = ang + courbe * (t - 0.15)
        pts.append((x, y) if i == 0 else (pts[-1][0] + math.cos(a) * l / 32, pts[-1][1] + math.sin(a) * l / 32))

    def profil(t):
        w = large * math.sin(math.pi * min(1.0, t ** 0.62)) ** 0.85 if 0 < t < 1 else 0.0
        if dents and 0.18 < t < 0.92:
            w *= 1.0 - 0.20 * ((t * dents) % 1.0)
        return w
    T.trait(pts, 0, profil=profil)
    if nervure:
        T.trait(pts[2:25], large * creux, large * 0.03, v=0)
        if dents:
            for k in range(1, 5):
                i = 4 + k * 4
                a = ang + courbe * (i / 32 - 0.15)
                for s in (-1, 1):
                    bx, by = pts[i]
                    ll = profil(i / 32) * 0.78
                    T.trait([(bx, by), (bx + math.cos(a + s * 0.85) * ll * 1.25, by + math.sin(a + s * 0.85) * ll * 1.25)], large * 0.075, large * 0.02, v=0)
    return pts


# ----------------------------------------------------------------------------------------------------------------- 0 rinceaux d'armurier
def fleur(T, x, y, r, n=5, a0=0.3):
    """Petite fleur ronde : pétales séparés par un trait creux, coeur en bouton."""
    for k in range(n):
        a = a0 + k * 2 * math.pi / n
        T.trait([(x + math.cos(a) * r * (0.25 + 0.75 * i / 12), y + math.sin(a) * r * (0.25 + 0.75 * i / 12)) for i in range(13)], 0,
                profil=lambda t: r * 0.44 * math.sin(math.pi * min(1.0, 0.18 + 0.74 * t)) ** 0.8)
    T.disque(x, y, r * 0.42, 0)
    T.disque(x, y, r * 0.28)


def rinceaux():
    T = Toile()
    for y0, dec in ((0.25, 0.0), (0.75, 0.5)):
        A = 0.182
        vague = [(x / 160 + dec, y0 - A * math.sin(2 * math.pi * x / 160)) for x in range(161)]
        T.trait(vague, 0, profil=lambda t: 0.0115 + 0.0040 * abs(math.sin(2 * math.pi * t)))
        for k in (0, 1):
            sx = 1 if k == 0 else -1                        # crête en haut, puis en bas
            cx, cy = 0.268 + 0.5 * k + dec, y0 + 0.024 * sx
            R, tours = 0.140, 1.50
            a0 = math.pi * (1.22 if k == 0 else 0.78)
            n = 140

            def pos(s):
                th = a0 + sx * s * tours * 2 * math.pi
                r = R * (1 - s) ** 0.85 + 0.040 * s
                return cx + r * math.cos(th), cy + r * math.sin(th), th, r
            pts = [pos(i / n)[:2] for i in range(n + 1)]
            # la branche quitte la tige sans angle
            xw = 0.005
            p0 = (xw + 0.5 * k + dec, y0 - sx * A * math.sin(2 * math.pi * xw))
            g = 0.085
            T.trait(bezier(p0, (p0[0] + 0.66 * g, p0[1] - sx * 0.75 * g), (pts[0][0] - 0.62 * g, pts[0][1] + sx * 0.78 * g * 0.6), pts[0], 24), 0.0100, 0.0130)
            T.trait(pts, 0.0130, 0.0062)
            fleur(T, cx, cy, 0.043, a0=k * 0.6)
            # acanthes sur le dos de la volute : elles s'ouvrent vers l'extérieur
            for s, gl in ((0.05, 0.80), (0.155, 0.95), (0.26, 1.0), (0.365, 1.05), (0.47, 1.0), (0.575, 0.85)):
                x, y, th, r = pos(s)
                tan = th + sx * math.pi / 2
                for dphi, l, lw in ((1.05, 0.050, 0.27), (0.52, 0.074, 0.22)):
                    feuille(T, x, y, tan - sx * dphi, l * gl, l * gl * lw, courbe=sx * 0.55, creux=0.12)
        # bouquets sur le dos de la tige
        for k in (0, 1):
            sx = 1 if k == 0 else -1
            x, y = 0.25 + 0.5 * k + dec, y0 - sx * A
            for da, l in ((-0.78, 0.062), (0.0, 0.070), (0.78, 0.062)):
                feuille(T, x, y, -sx * math.pi / 2 + da, l, l * 0.25, courbe=da * 0.9, creux=0.13)
            for s2, xx in ((-1, 0.075), (1, 0.425)):
                yy = y0 - sx * A * math.sin(2 * math.pi * xx)
                feuille(T, xx + 0.5 * k + dec, yy, -sx * (math.pi / 2 - s2 * 0.62), 0.082, 0.0190, courbe=s2 * sx * 0.9, creux=0.13)
                feuille(T, xx + 0.5 * k + dec, yy, -sx * (math.pi / 2 + s2 * 0.25), 0.050, 0.0135, courbe=s2 * sx * -0.6, creux=0.13)
    return T.im


# ----------------------------------------------------------------------------------------------------------------- 1 sarment et feuilles
def feuillage():
    T = Toile()
    h = random.Random(8)
    for y0, dec in ((0.27, 0.0), (0.77, 0.41)):
        A = 0.085

        def tige(x):
            return x + dec, y0 - A * math.sin(2 * math.pi * x) - 0.018 * math.sin(4 * math.pi * x + 0.7)
        T.trait([tige(i / 200) for i in range(201)], 0.0068, 0.0068)
        n = 7
        for k in range(n):
            x = (k + 0.5) / n
            a, b = tige(x - 0.004), tige(x + 0.004)
            tan = math.atan2(b[1] - a[1], b[0] - a[0])
            c = 1 if k % 2 == 0 else -1
            px, py = tige(x)
            l = 0.185 + 0.035 * h.random()
            ang = tan + c * (0.78 + 0.18 * h.random())
            q = 0.022                                        # queue puis limbe
            T.trait([(px, py), (px + math.cos(ang) * q, py + math.sin(ang) * q)], 0.0055, 0.0045)
            feuille(T, px + math.cos(ang) * q, py + math.sin(ang) * q, ang, l, l * 0.265, courbe=-c * 0.55, dents=7, creux=0.085)
            if k % 3 == 1:
                feuille(T, px, py, tan - c * 0.75, 0.085, 0.0215, courbe=c * 0.7, creux=0.12)
            elif k % 3 == 2:                                 # baies
                for dl, da in ((0.050, 0.55), (0.066, 0.95), (0.044, 1.35)):
                    bx, by = px + math.cos(tan - c * da) * dl, py + math.sin(tan - c * da) * dl
                    T.trait([(px, py), (bx, by)], 0.0034)
                    T.disque(bx, by, 0.0125)
            else:                                            # vrille
                pts = []
                for i in range(60):
                    s = i / 59
                    r = 0.030 * (1 - s) ** 0.9 + 0.003
                    th = tan - c * (0.3 + s * 7.6)
                    pts.append((px + math.cos(tan - c * 0.9) * 0.055 + r * math.cos(th), py + math.sin(tan - c * 0.9) * 0.055 + r * math.sin(th)))
                T.trait([(px, py), pts[0]], 0.0042)
                T.trait(pts, 0.0042, 0.0030)
    return T.im


# ----------------------------------------------------------------------------------------------------------------- 2 fleuron impérial
def fleuron():
    T = Toile(boucle=False)
    c = 0.5
    for k in range(4):
        a = k * math.pi / 2 - math.pi / 2
        u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))

        def P(x, y):
            return c + u[0] * x + v[0] * y, c + u[1] * x + v[1] * y
        # pétale central en fer de lance
        T.trait([P(0.135 + 0.315 * i / 40, 0) for i in range(41)], 0, profil=lambda t: 0.060 * math.sin(math.pi * t ** 0.72) ** 1.15 if 0 < t < 1 else 0.0)
        T.trait([P(0.19 + 0.15 * i / 20, 0) for i in range(21)], 0.0075, 0.002, v=0)
        # deux crosses de part et d'autre
        for s in (-1, 1):
            arc = bezier(P(0.115, 0.012 * s), P(0.20, 0.035 * s), P(0.285, 0.090 * s), P(0.262, 0.155 * s), 30)
            fin = []
            e, f = arc[-1], arc[-2]
            th = math.atan2(e[1] - f[1], e[0] - f[0])
            x, y = e
            for i in range(46):
                th += s * (0.10 + 0.0040 * i)
                x += math.cos(th) * 0.0060
                y += math.sin(th) * 0.0060
                fin.append((x, y))
            T.trait(arc + fin, 0.0165, 0.0075)
            T.disque(*fin[-1], 0.0165)
        # bague
        T.trait([P(0.128, -0.052), P(0.128, 0.052)], 0.0125)
        # petite palme en diagonale
        b = a + math.pi / 4
        T.trait([(c + math.cos(b) * (0.075 + 0.165 * i / 24), c + math.sin(b) * (0.075 + 0.165 * i / 24)) for i in range(25)], 0,
                profil=lambda t: 0.027 * math.sin(math.pi * t ** 0.7) if 0 < t < 1 else 0.0)
        T.disque(c + math.cos(b) * 0.272, c + math.sin(b) * 0.272, 0.0125)
    T.disque(c, c, 0.074)
    T.disque(c, c, 0.049, 0)
    T.disque(c, c, 0.030)
    return T.im


# ----------------------------------------------------------------------------------------------------------------- 3, 4 veines du marbre
def chemin(a, b, rug, h, n=8, fin=0.80):
    """Ligne brisée au hasard, de plus en plus douce dans le détail."""
    pts = [a, b]
    for _ in range(n):
        out = []
        for p, q in zip(pts, pts[1:]):
            l = math.dist(p, q)
            d = max(-2.0, min(2.0, h.gauss(0, 1))) * rug * l
            out += [p, ((p[0] + q[0]) / 2 - (q[1] - p[1]) / (l + 1e-9) * d, (p[1] + q[1]) / 2 + (q[0] - p[0]) / (l + 1e-9) * d)]
        pts = out + [pts[-1]]
        rug *= fin
    return pts


def largeur(h, base, mini=0.22):
    """Épaisseur qui respire lentement ; périodique (la veine se raccorde)."""
    c = [(1.0, 2, h.random()), (0.7, 5, h.random()), (0.35, 11, h.random())]

    def f(t):
        s = sum(a * math.sin(2 * math.pi * (k * t + p)) for a, k, p in c) / 2.05
        return base * (mini + (1 - mini) * (0.5 + 0.5 * s) ** 1.5)
    return f


def veines(graine, troncs, base, branches, rug=0.15, brins=1):
    T = Toile()
    h = random.Random(graine)
    for (a, b, g) in troncs:
        p = chemin(a, b, rug, h)
        # la veine part fine, s'ouvre, puis se perd
        f, o = largeur(h, 1.0, 0.45), h.uniform(0.38, 0.62)
        T.trait(p, 0, profil=lambda t, f=f, o=o, g=g: base * g * f(t) * (0.10 + 1.25 * math.exp(-((t - o) / 0.20) ** 2)))
        n = len(p)
        for _ in range(brins):                               # brins qui quittent la veine et la rejoignent plus loin
            i = h.randint(0, n - n // 5 - 1)
            j = min(n - 1, i + h.randint(n // 8, n // 5))
            w = base * g * 0.15
            T.trait(chemin(p[i], p[j], rug * 1.5, h, 7), 0, profil=lambda t, w=w: w * (0.35 + 0.65 * math.sin(math.pi * t)))
        for _ in range(branches):
            i = h.randint(8, n - 9)
            d = math.atan2(p[i + 8][1] - p[i - 8][1], p[i + 8][0] - p[i - 8][0]) + h.choice((-1, 1)) * h.uniform(0.40, 0.95)
            l = h.uniform(0.14, 0.40)
            q = chemin(p[i], (p[i][0] + math.cos(d) * l, p[i][1] + math.sin(d) * l), rug, h, 7)
            w = base * g * h.uniform(0.16, 0.36)
            T.trait(q, 0, profil=lambda t, w=w: w * max(0.0, 1 - t) ** 0.8)
            if h.random() < 0.7:
                m = len(q) // 2
                d2 = d + h.choice((-1, 1)) * h.uniform(0.4, 0.8)
                q2 = chemin(q[m], (q[m][0] + math.cos(d2) * l * 0.55, q[m][1] + math.sin(d2) * l * 0.55), rug, h, 6)
                T.trait(q2, 0, profil=lambda t, w=w: w * 0.6 * max(0.0, 1 - t))
    return T.im


# ----------------------------------------------------------------------------------------------------------------- 5 kintsugi
def kintsugi(graine=5, cases=3):
    h = np.random.default_rng(graine)
    y, x = (np.mgrid[0:N, 0:N] + 0.5) / N

    def onde(freqs, amp):
        s = np.zeros((N, N), np.float32)
        for f in freqs:
            for _ in range(3):
                kx, ky = h.integers(-f, f + 1), h.integers(-f, f + 1)
                if kx == ky == 0:
                    kx = f
                s += (np.sin(2 * np.pi * (kx * x + ky * y + h.random())) / f ** 0.9).astype(np.float32)
        return s * amp
    wx = x + onde((2, 3), 0.018) + onde((9, 14, 21), 0.0125)
    wy = y + onde((2, 3), 0.018) + onde((9, 14, 21), 0.0125)
    c = np.array([[(i + 0.12 + 0.76 * h.random()) / cases, (j + 0.12 + 0.76 * h.random()) / cases] for i in range(cases) for j in range(cases)])
    dist = []
    for cx, cy in c:
        dx, dy = wx - cx, wy - cy
        dx -= np.round(dx)
        dy -= np.round(dy)
        dist.append(np.sqrt(dx * dx + dy * dy))
    d = np.stack(dist)
    o = np.argsort(d, 0)[:3]
    f1, f2, f3 = (np.take_along_axis(d, o[k:k + 1], 0)[0] for k in range(3))
    a, b = np.minimum(o[0], o[1]), np.maximum(o[0], o[1])
    tirage = h.random((len(c), len(c)))
    t = tirage[a, b]
    sep = np.sqrt(((c[a] - c[b] - np.round(c[a] - c[b])) ** 2).sum(-1)) + 1e-6
    bord = (f2 * f2 - f1 * f1) / (2 * sep)                                    # distance à la fracture
    noeud = np.maximum(f3 - f1, 0)                                            # 0 aux carrefours
    large = np.where(t < 0.20, 0.0, 0.0050 + 0.0085 * np.maximum((t - 0.2) / 0.8, 0) ** 1.4)
    # l'or s'amasse aux carrefours ; une fracture sans or s'arrête en pointe
    large = large * (1 + 1.0 * np.exp(-noeud / 0.035)) + np.where(t < 0.20, 0.0085, 0.0) * np.exp(-noeud / 0.050)
    large = large * np.clip(1.0 + onde((5, 8, 13), 0.20), 0.45, 1.9)
    return Image.fromarray(((bord < large) * 255).astype(np.uint8))


# ----------------------------------------------------------------------------------------------------------------- 6 guilloché
def soleil(rayons=40):
    """Rayons ondés partant du centre (guilloché en soleil sous l'émail)."""
    y, x = (np.mgrid[0:N, 0:N] + 0.5) / N - 0.5
    r = np.hypot(x, y)
    t = np.arctan2(y, x) / (2 * np.pi) * rayons + 0.30 * np.sin(r * 2 * np.pi * 5.5)
    return Image.fromarray((((t - np.floor(t)) < 0.5) & (r > 0.03) | (np.abs(r - 0.030) < 0.006)).astype(np.uint8) * 255)


def cases():
    blanc = veines(3, [((0.0, 0.10), (1.0, 1.10), 1.0), ((0.0, 0.62), (1.0, 1.62), 0.45)], 0.0140, 10)
    or_ = veines(12, [((0.0, 0.92), (1.0, -0.08), 1.0)], 0.0175, 6)
    return [(rinceaux(), True), (feuillage(), True), fleuron(), (blanc, True), (or_, True), (kintsugi(), True), soleil()] + [None] * 9


if __name__ == "__main__":
    planche(cases(), sys.argv[1] if len(sys.argv) > 1 else "motifs.png")
