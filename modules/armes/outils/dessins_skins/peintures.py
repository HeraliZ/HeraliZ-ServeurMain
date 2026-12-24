#!/usr/bin/env python3
"""Dessins des skins « peintures, camouflages, Noël » : canal alpha de la planche de dessins (canal 3).

    python peintures.py [sortie.png]

16 cases de 256 x 256 (4 x 4, case 0 en haut à gauche). Chaque dessin est tracé en formes vectorielles quatre fois plus grand, puis rangé en
distance signée au bord : 128 = bord, 255 = 24 texels à l'intérieur, 0 = 24 texels à l'extérieur. Besoin : numpy et Pillow.

 0, 1  branche de cerisier (deux cases qui se suivent et se bouclent)      8  forêt de sapins (se boucle de gauche à droite)
 2, 3  ses fleurs et ses pétales (mêmes repères)                           9  rayures de tigre (se bouclent)
 4     planche de signes techniques                                        10 grand flocon ciselé      11 flocon étoile
 5     pochoirs (2 x 2) : cocarde, 24, flèches, étoile à barres            12 grande roue dentée       13 petite roue
 6     fougère de givre : pousse de gauche à droite                        14 glaçage (se boucle)
 7     taches du woodland (se bouclent)                                    15 motif du pull (32 x 32 mailles, se boucle)
"""
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

E = 4                      # suréchantillonnage
N = 256 * E                # côté d'une case, en pixels de travail
PORTEE = 24 * E            # portée de la distance


# ------------------------------------------------------------------------------------------------------------------- distance signée
def edt(m):
    """Distance (pixels) de chaque pixel au plus proche pixel vrai de m, bornée à PORTEE (deux passes, une par axe)."""
    grand = PORTEE + 2.0
    g = np.where(m, 0.0, grand).astype(np.float32)
    for i in range(1, m.shape[0]):
        np.minimum(g[i], g[i - 1] + 1, out=g[i])
    for i in range(m.shape[0] - 2, -1, -1):
        np.minimum(g[i], g[i + 1] + 1, out=g[i])
    g *= g
    p = np.pad(g, ((0, 0), (PORTEE, PORTEE)), constant_values=grand * grand)
    d = g.copy()
    for k in range(1, PORTEE + 1):
        np.minimum(d, p[:, PORTEE - k:PORTEE - k + m.shape[1]] + k * k, out=d)
        np.minimum(d, p[:, PORTEE + k:PORTEE + k + m.shape[1]] + k * k, out=d)
    return np.sqrt(d)


def distance(m, boucle_x=False, boucle_y=False):
    """Case 256 x 256 (0..255) depuis un dessin noir et blanc N x N."""
    b = PORTEE
    m = np.pad(m, ((0, 0), (b, b)), mode="wrap" if boucle_x else "edge")
    m = np.pad(m, ((b, b), (0, 0)), mode="wrap" if boucle_y else "edge")
    s = edt(~m) - edt(m)
    s = s[b:-b, b:-b].reshape(256, E, 256, E).mean((1, 3)) / E          # texels
    return np.clip(np.round(128 + s * (127 / 24)), 0, 255).astype(np.uint8)


# ------------------------------------------------------------------------------------------------------------------- outils de dessin
class Toile:
    """Dessin noir et blanc, coordonnées de 0 à 1 (y vers le bas) ; lx cases de large."""

    def __init__(self, lx=1, boucle_x=False, boucle_y=False):
        self.lx, self.bx, self.by = lx, boucle_x, boucle_y
        self.im = Image.new("1", (N * lx, N), 0)
        self.d = ImageDraw.Draw(self.im)

    def copies(self):
        for i in ((-self.lx, 0, self.lx) if self.bx else (0,)):
            for j in ((-1, 0, 1) if self.by else (0,)):
                yield i, j

    def poly(self, pts, c=1):
        for i, j in self.copies():
            self.d.polygon([((x + i) * N, (y + j) * N) for x, y in pts], fill=c)

    def rond(self, x, y, r, c=1):
        for i, j in self.copies():
            self.d.ellipse([(x + i - r) * N, (y + j - r) * N, (x + i + r) * N, (y + j + r) * N], fill=c)

    def rect(self, x0, y0, x1, y1, c=1):
        self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], c)

    def trait(self, pts, w, c=1):
        """Trait arrondi ; w : largeur, ou liste (une par point)."""
        ws = w if isinstance(w, (list, tuple)) else [w] * len(pts)
        for (a, wa), (b, wb) in zip(zip(pts, ws), zip(pts[1:], ws[1:])):
            n = max(1, int(math.hypot(b[0] - a[0], b[1] - a[1]) * N / 5))
            for k in range(n + 1):
                t = k / n
                self.rond(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, (wa + (wb - wa) * t) / 2, c)

    def anneau(self, x, y, r, w, a0=0, a1=360, c=1):
        n = max(8, int(r * N / 6))
        pts = [(x + r * math.cos(math.radians(a0 + (a1 - a0) * k / n)), y + r * math.sin(math.radians(a0 + (a1 - a0) * k / n))) for k in range(n + 1)]
        self.trait(pts, w, c)

    def case(self, k=0):
        m = np.array(self.im, bool)
        if self.lx == 1:
            return distance(m, self.bx, self.by)
        # plusieurs cases côte à côte : distance calculée sur l'ensemble, puis découpée
        b = PORTEE
        m = np.pad(m, ((0, 0), (b, b)), mode="wrap" if self.bx else "edge")
        m = np.pad(m, ((b, b), (0, 0)), mode="wrap" if self.by else "edge")
        s = (edt(~m) - edt(m))[b:-b, b:-b]
        s = s.reshape(256, E, 256 * self.lx, E).mean((1, 3)) / E
        s = np.clip(np.round(128 + s * (127 / 24)), 0, 255).astype(np.uint8)
        return [s[:, 256 * i:256 * (i + 1)] for i in range(self.lx)]


def courbe(pts, n=24):
    """Courbe lisse (Catmull-Rom) par les points donnés."""
    p = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1], p[i], p[i + 1], p[i + 2]
        for k in range(n):
            t = k / n
            out.append(tuple(0.5 * (2 * b[q] + (c[q] - a[q]) * t + (2 * a[q] - 5 * b[q] + 4 * c[q] - d[q]) * t * t + (3 * b[q] - a[q] - 3 * c[q] + d[q]) * t ** 3) for q in range(len(b))))
    return out + [tuple(pts[-1])]


def tourne(pts, a, x=0.0, y=0.0, k=1.0):
    c, s = math.cos(a), math.sin(a)
    return [(x + k * (px * c - py * s), y + k * (px * s + py * c)) for px, py in pts]


# ------------------------------------------------------------------------------------------------------------------- 0 à 3 : cerisier
def petale(l=1.0, g=0.62):
    """Pétale vers +x : pied étroit, ventre large, bout échancré."""
    haut = courbe([(0.10, 0.015), (0.30, 0.17 * g / 0.55), (0.60, 0.44 * g), (0.86, 0.36 * g), (0.985, 0.17 * g), (0.90, 0.0)], 14)
    return [(x * l, y * l) for x, y in haut] + [(x * l, -y * l) for x, y in reversed(haut)]


def fleur(t, x, y, r, a, penche=1.0, etamines=True):
    """Fleur à cinq pétales ; un filet reste entre les pétales (rempli par la couleur du contour dans le programme)."""
    for k in range(5):
        p = tourne(petale(1.0, 0.655), a + k * TAU5)
        t.poly([(x + px * r, y + py * r * penche) for px, py in p])
    if etamines:
        t.rond(x, y, r * 0.15, 0)
        for k in range(10):
            b = a + (k + 0.5) * TAU5 / 2
            l = r * (0.40 if k % 2 else 0.30)
            t.trait([(x, y), (x + l * math.cos(b), y + l * math.sin(b) * penche)], r * 0.030, 0)
            t.rond(x + l * math.cos(b), y + l * math.sin(b) * penche, r * 0.040, 0)
        t.rond(x, y, r * 0.055, 1)


TAU5 = 2 * math.pi / 5


def bouton(t, x, y, r, a):
    p = courbe([(0, 0), (0.35, 0.36), (0.8, 0.30), (1.15, 0.0)], 12)
    t.poly(tourne(p + [(u, -v) for u, v in reversed(p)], a, x, y, r))


def cerisier():
    br, fl = Toile(2, True), Toile(2, True)
    # branche maîtresse : entre à gauche et sort à droite à la même hauteur (0,60)
    m = courbe([(0.0, 0.60), (0.22, 0.52), (0.42, 0.57), (0.62, 0.47), (0.86, 0.50), (1.06, 0.62), (1.28, 0.58), (1.50, 0.68), (1.74, 0.60), (2.0, 0.60)], 16)
    ep = [0.052 + 0.016 * math.sin(k * 0.31) + 0.008 * math.sin(k * 1.3 + 1) for k in range(len(m))]
    ep[-1] = ep[0]
    br.trait(m, ep)
    random.seed(5)
    for k in (14, 37, 52, 70, 88, 101, 120, 137):                         # noeuds de l'écorce
        br.rond(m[k][0], m[k][1] + random.choice((-0.014, 0.014)), 0.034)
    rameaux = [([(0.10, 0.57), (0.17, 0.42), (0.29, 0.33), (0.36, 0.18)], 0.030), ([(0.29, 0.33), (0.43, 0.30), (0.52, 0.20)], 0.018),
               ([(0.50, 0.53), (0.60, 0.66), (0.74, 0.72), (0.84, 0.86)], 0.026), ([(0.74, 0.72), (0.90, 0.72)], 0.015),
               ([(0.78, 0.49), (0.86, 0.34), (0.98, 0.27), (1.05, 0.13)], 0.028), ([(0.98, 0.27), (1.14, 0.30)], 0.015),
               ([(1.12, 0.61), (1.22, 0.77), (1.36, 0.83), (1.42, 0.94)], 0.024), ([(1.34, 0.60), (1.42, 0.44), (1.56, 0.36), (1.62, 0.20)], 0.028),
               ([(1.56, 0.36), (1.70, 0.36), (1.78, 0.27)], 0.016), ([(1.66, 0.62), (1.78, 0.74), (1.92, 0.80)], 0.022)]
    for pts, w in rameaux:
        c = courbe(pts, 12)
        br.trait(c, [w * (1 - 0.72 * k / len(c)) for k in range(len(c))])
    fleurs = [(0.355, 0.175, 0.128, 0.2), (0.165, 0.425, 0.105, 0.9), (0.545, 0.215, 0.090, 0.5), (0.62, 0.475, 0.150, 1.1), (0.84, 0.855, 0.112, 0.1),
              (0.915, 0.700, 0.080, 0.7), (1.05, 0.150, 0.135, 0.35), (0.865, 0.345, 0.082, 1.0), (1.165, 0.300, 0.075, 0.2), (1.24, 0.575, 0.120, 0.6),
              (1.405, 0.900, 0.092, 0.95), (1.625, 0.205, 0.140, 0.75), (1.43, 0.430, 0.088, 0.15), (1.80, 0.270, 0.078, 0.45), (1.90, 0.800, 0.125, 0.3),
              (1.70, 0.615, 0.082, 0.85), (0.04, 0.640, 0.088, 0.5)]
    for x, y, r, a in fleurs:
        fleur(fl, x, y, r, a, 0.93)
    for x, y, r, a in ((0.455, 0.300, 0.060, -0.6), (0.73, 0.735, 0.055, 1.2), (1.20, 0.770, 0.060, 1.5), (1.70, 0.375, 0.052, 0.5), (0.27, 0.330, 0.050, -1.2), (1.34, 0.700, 0.045, 1.9), (1.79, 0.690, 0.050, 0.4)):
        bouton(fl, x, y, r, a)
    # pétales qui s'envolent
    for x, y, r, a in ((0.20, 0.80, 0.075, 0.5), (0.45, 0.88, 0.060, 2.2), (0.70, 0.12, 0.060, 1.0), (1.05, 0.93, 0.055, 2.8), (1.32, 0.16, 0.065, 0.2), (1.60, 0.88, 0.070, 1.4), (1.93, 0.08, 0.060, 2.5), (0.06, 0.12, 0.062, 1.7), (1.98, 0.42, 0.055, 0.8)):
        fl.poly(tourne(petale(1.0, 0.60), a, x, y, r))
    return br.case() + fl.case()


# ------------------------------------------------------------------------------------------------------------------- chiffres de pochoir
CHIFFRES = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc", "8": "abcdefg", "9": "abcdfg"}


def chiffre(t, ch, x, y, h, c=1, e=0.20, pont=True):
    """Chiffre large à pans coupés, hauteur h ; pont : coupures de pochoir."""
    w, s, k = h * 0.62, h * e, h * 0.13
    seg = CHIFFRES[ch]
    X0, X1, Y0, Ym, Y1 = x, x + w, y, y + h / 2, y + h
    if ch == "1":
        t.poly([(X0 + w * 0.10, Y0 + k * 1.4), (X0 + w * 0.42, Y0), (X0 + w * 0.42 + s, Y0), (X0 + w * 0.42 + s, Y1), (X0 + w * 0.42, Y1), (X0 + w * 0.42, Y0 + k * 1.7), (X0 + w * 0.10, Y0 + k * 2.6)], c)
        return
    if ch == "7":
        t.poly([(X0, Y0), (X1, Y0), (X1, Y0 + s * 1.1), (X0 + w * 0.52, Y1), (X0 + w * 0.52 - s * 1.12, Y1), (X1 - s * 1.12, Y0 + s), (X0, Y0 + s)], c)
        return
    P = {"a": [(X0 + k, Y0), (X1 - k, Y0), (X1 - k * 0.2, Y0 + k * 0.8), (X1 - s, Y0 + s), (X0 + s, Y0 + s), (X0 + k * 0.2, Y0 + k * 0.8)],
         "d": [(X0 + k, Y1), (X1 - k, Y1), (X1 - k * 0.2, Y1 - k * 0.8), (X1 - s, Y1 - s), (X0 + s, Y1 - s), (X0 + k * 0.2, Y1 - k * 0.8)],
         "g": [(X0 + s * 0.4, Ym - s / 2), (X1 - s * 0.4, Ym - s / 2), (X1 - s * 0.4, Ym + s / 2), (X0 + s * 0.4, Ym + s / 2)],
         "f": [(X0, Y0 + k), (X0 + k * 0.6, Y0 + k * 0.4), (X0 + s, Y0 + s), (X0 + s, Ym + s / 2), (X0, Ym + s / 2)],
         "e": [(X0, Y1 - k), (X0 + k * 0.6, Y1 - k * 0.4), (X0 + s, Y1 - s), (X0 + s, Ym - s / 2), (X0, Ym - s / 2)],
         "b": [(X1, Y0 + k), (X1 - k * 0.6, Y0 + k * 0.4), (X1 - s, Y0 + s), (X1 - s, Ym + s / 2), (X1, Ym + s / 2)],
         "c": [(X1, Y1 - k), (X1 - k * 0.6, Y1 - k * 0.4), (X1 - s, Y1 - s), (X1 - s, Ym - s / 2), (X1, Ym - s / 2)]}
    for q in seg:
        t.poly(P[q], c)
    if ch == "4":
        t.poly([(X0, Y0), (X0 + s, Y0), (X0 + s, Y0 + s * 1.5), (X0, Y0 + s * 1.5)], c)
        t.poly([(X1 - s, Y0), (X1, Y0), (X1, Y0 + s * 1.5), (X1 - s, Y0 + s * 1.5)], c)
        t.poly([(X1 - s, Y1 - s * 1.5), (X1, Y1 - s * 1.5), (X1, Y1), (X1 - s, Y1)], c)
    if pont:
        g = h * 0.035
        t.rect(x + w / 2 - g, y - 0.01, x + w / 2 + g, y + s + 0.004, 1 - c) if ch in "0689" else None
        t.rect(x + w / 2 - g, y + h - s - 0.004, x + w / 2 + g, y + h + 0.01, 1 - c) if ch in "0689" else None


def fleche(t, x, y, l, h, c=1):
    """Chevron vers la droite."""
    e = l * 0.45
    t.poly([(x, y), (x + e, y), (x + l, y + h / 2), (x + e, y + h), (x, y + h), (x + l - e, y + h / 2)], c)


def etoile(t, x, y, r, n=5, k=0.42, a=-math.pi / 2, c=1):
    t.poly([(x + (r if i % 2 == 0 else r * k) * math.cos(a + i * math.pi / n), y + (r if i % 2 == 0 else r * k) * math.sin(a + i * math.pi / n)) for i in range(2 * n)], c)


def hachures(t, x0, y0, x1, y1, pas, k=0.5, pente=1.0):
    """Bande de hachures penchées, coupée net au rectangle."""
    m = Image.new("1", t.im.size, 0)
    d = ImageDraw.Draw(m)
    h = y1 - y0
    u = x0 - h * pente
    while u < x1:
        d.polygon([(a * N, b * N) for a, b in ((u, y1), (u + pas * k, y1), (u + pas * k + h * pente, y0), (u + h * pente, y0))], fill=1)
        u += pas
    b = Image.new("1", t.im.size, 0)
    ImageDraw.Draw(b).rectangle([x0 * N, y0 * N, x1 * N, y1 * N], fill=1)
    t.im.paste(1, (0, 0), Image.fromarray(np.array(m, bool) & np.array(b, bool)))
    t.d = ImageDraw.Draw(t.im)


def barres(t, x0, y0, x1, y1, graine, pas=0.011):
    random.seed(graine)
    x = x0
    while x < x1 - pas:
        w = pas * random.choice((1, 1, 2, 3))
        t.rect(x, y0, min(x + w, x1), y1)
        x += w + pas * random.choice((1, 1, 2))


def signes():
    """Planche de signes techniques (skin Arctique) : grands aplats, codes, repères. Se boucle de gauche à droite."""
    t = Toile(1, True)
    # grand aplat à pans coupés, chiffres ajourés
    t.poly([(0.06, 0.06), (0.50, 0.06), (0.56, 0.12), (0.56, 0.40), (0.50, 0.46), (0.06, 0.46)])
    chiffre(t, "0", 0.115, 0.125, 0.27, 0, 0.21)
    chiffre(t, "3", 0.325, 0.125, 0.27, 0, 0.21)
    # flèches
    for k in range(3):
        fleche(t, 0.62 + 0.095 * k, 0.08, 0.10, 0.16)
    # code, ligne de repères
    barres(t, 0.62, 0.29, 0.93, 0.38, 3)
    for k in range(6):
        t.rect(0.62 + 0.054 * k, 0.41, 0.62 + 0.054 * k + (0.036 if k % 3 else 0.040), 0.425 if k % 3 else 0.46)
    # mire
    t.anneau(0.185, 0.695, 0.105, 0.022)
    t.anneau(0.185, 0.695, 0.050, 0.016)
    for a, b in (((0.02, 0.695), (0.10, 0.695)), ((0.27, 0.695), (0.35, 0.695)), ((0.185, 0.53), (0.185, 0.61)), ((0.185, 0.78), (0.185, 0.86))):
        t.trait([a, b], 0.018)
    t.rond(0.185, 0.695, 0.017)
    # hachures, points, petit triangle
    hachures(t, 0.42, 0.56, 0.94, 0.655, 0.058)
    for i in range(7):
        for j in range(3):
            if (i * 7 + j * 5) % 4:
                t.rect(0.43 + i * 0.036, 0.70 + j * 0.036, 0.43 + i * 0.036 + 0.022, 0.70 + j * 0.036 + 0.022)
    t.poly([(0.835, 0.70), (0.935, 0.87), (0.735, 0.87)])
    t.poly([(0.835, 0.752), (0.890, 0.846), (0.780, 0.846)], 0)
    t.rect(0.828, 0.775, 0.842, 0.815)
    t.rond(0.835, 0.830, 0.008)
    t.rect(0.42, 0.835, 0.70, 0.85)
    t.rect(0.42, 0.87, 0.56, 0.90)
    t.rect(0.02, 0.945, 0.98, 0.957)
    return t.case()


def pochoirs(quatre):
    """Quatre pochoirs de 128 x 128 dans une case (à gauche puis à droite, en haut puis en bas)."""
    out = np.zeros((N, N), bool)
    for k, f in enumerate(quatre):
        t = Toile()
        f(t)
        p = t.im.resize((N // 2, N // 2), Image.LANCZOS) if False else Image.fromarray(np.array(t.im, np.uint8) * 255).resize((N // 2, N // 2), Image.LANCZOS)
        out[(k // 2) * N // 2:(k // 2 + 1) * N // 2, (k % 2) * N // 2:(k % 2 + 1) * N // 2] = np.array(p) > 127
    return distance(out)


def cocarde(t):
    t.anneau(0.5, 0.5, 0.36, 0.085)
    etoile(t, 0.5, 0.515, 0.265)
    for a in (45, 135, 225, 315):                                          # ponts du pochoir
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        t.trait([(0.5 + 0.28 * c, 0.5 + 0.28 * s), (0.5 + 0.44 * c, 0.5 + 0.44 * s)], 0.045, 0)


def nombre(a, b):
    def f(t):
        chiffre(t, a, 0.085, 0.17, 0.66, 1, 0.215)
        chiffre(t, b, 0.525, 0.17, 0.66, 1, 0.215)
    return f


def fleches(t):
    for k in range(3):
        fleche(t, 0.08 + 0.27 * k, 0.22, 0.30, 0.56)


def etoile_barres(t):
    t.rond(0.5, 0.5, 0.235)
    etoile(t, 0.5, 0.515, 0.215, c=0)
    for s in (-1, 1):
        t.poly([(0.5 + s * 0.27, 0.40), (0.5 + s * 0.43, 0.40), (0.5 + s * 0.43, 0.47), (0.5 + s * 0.285, 0.47)])
        t.poly([(0.5 + s * 0.285, 0.53), (0.5 + s * 0.43, 0.53), (0.5 + s * 0.43, 0.60), (0.5 + s * 0.27, 0.60)])


# ------------------------------------------------------------------------------------------------------------------- 6 : fougère de givre
def fougere():
    """Grande fougère de givre : la tige part du bord gauche, frondes recourbées de chaque côté, folioles sur chaque fronde."""
    t = Toile()

    def fronde(x, y, ang, l, w, n, rang, courbure):
        pts, a = [], ang
        for k in range(n + 1):
            pts.append((x, y, a, k / n))
            a += courbure / n
            x, y = x + l / n * math.cos(a), y + l / n * math.sin(a)
        t.trait([(p[0], p[1]) for p in pts], [w * (1 - 0.62 * p[3]) for p in pts])
        if not rang:
            return
        for k in range(1, n):
            px, py, a, s = pts[k]
            lf = l * (0.50 if rang == 2 else 0.23) * (1 - s) ** 0.70 * min(1.0, 0.50 + 2.2 * s)
            if lf < 0.022:
                continue
            for m in (1, -1):
                fronde(px, py, a + m * math.radians(66 - 20 * s), lf * (1.0 if m > 0 else 0.94), max(w * 0.58, 0.0112), max(3, int(lf / 0.052)), rang - 1, -m * (0.55 if rang == 2 else 0.30))
    fronde(-0.01, 0.56, math.radians(-9), 1.03, 0.022, 10, 2, 0.20)
    return t.case()


# ------------------------------------------------------------------------------------------------------------------- 7 : taches
def champ(graine, kx, ky, larg):
    """Champ lisse aléatoire qui se boucle : somme d'ondes entières autour de la fréquence (kx, ky)."""
    r = np.random.default_rng(graine)
    u = np.arange(256) / 256
    s = np.zeros((256, 256))
    for a in range(-14, 15):
        for b in range(0, 15):
            f = math.hypot(a / kx, b / ky)
            p = math.exp(-((f - 1) / larg) ** 2)
            if p < 0.02:
                continue
            z = r.normal() * p
            s += z * np.cos(2 * np.pi * (a * u[None, :] + b * u[:, None]) + r.uniform(0, 2 * np.pi))
    return (s - s.mean()) / s.std()


def agrandir(s):
    """Champ 256 x 256 qui se boucle -> N x N (interpolation douce)."""
    p = np.pad(s, 8, mode="wrap").astype(np.float32)
    im = Image.fromarray(p).resize(((256 + 16) * E, (256 + 16) * E), Image.BICUBIC)
    return np.array(im)[8 * E:-8 * E, 8 * E:-8 * E]


def nettoyer(m, mini):
    """Retire les îlots et les trous de moins de mini pixels de travail (le dessin se boucle)."""
    for sens in (True, False):
        v = m == sens
        vu = np.zeros_like(v)
        h, l = v.shape
        for y0, x0 in np.argwhere(v[::8, ::8]) * 8:
            if vu[y0, x0]:
                continue
            pile, pris = [(y0, x0)], [(y0, x0)]
            vu[y0, x0] = True
            while pile:
                y, x = pile.pop()
                for a, b in ((y + 4, x), (y - 4, x), (y, x + 4), (y, x - 4)):
                    a, b = a % h, b % l
                    if v[a, b] and not vu[a, b]:
                        vu[a, b] = True
                        pile.append((a, b))
                        pris.append((a, b))
            if len(pris) * 16 < mini:
                for y, x in pris:
                    c = m[np.ix_(np.arange(y - 6, y + 10) % h, np.arange(x - 6, x + 10) % l)]
                    m[np.ix_(np.arange(y - 6, y + 10) % h, np.arange(x - 6, x + 10) % l)] = np.where(c == sens, not sens, c)
    return m


def taches():
    s = champ(41, 2.6, 4.2, 0.42) + 0.20 * champ(42, 8.0, 10.0, 0.30)
    m = agrandir(s) > 0.28
    return distance(nettoyer(m, 26 * 26 * E * E), True, True)


# ------------------------------------------------------------------------------------------------------------------- 8 : forêt
def sapin(t, x, y, h, l, n):
    """Sapin de pied y, hauteur h, demi-largeur l : n étages larges et tombants, pointes relevées."""
    t.rect(x - h * 0.030, y - h * 0.14, x + h * 0.030, y + 0.02)
    for k in range(n):
        a, b = k / n, (k + 1) / n
        haut, bas = y - h * (1 - a * 0.90), y - h * (1 - b * 0.90) + h * 0.035
        w = l * (0.30 + 0.70 * b)
        for s in (-1, 1):
            t.poly([(x, haut - h * 0.055)] + [(x + s * u, v) for u, v in courbe([(0.0, haut - h * 0.055), (w * 0.34, haut + (bas - haut) * 0.42), (w * 0.72, haut + (bas - haut) * 0.80), (w, bas - h * 0.012)], 8)]
                   + [(x + s * w * 0.80, bas + h * 0.006), (x + s * w * 0.62, bas - h * 0.018), (x + s * w * 0.42, bas + h * 0.012), (x + s * w * 0.22, bas - h * 0.010), (x, bas + h * 0.012)])


def foret():
    t = Toile(1, True)
    for x, h, l, n in ((0.055, 0.60, 0.135, 4), (0.27, 0.84, 0.185, 5), (0.475, 0.46, 0.115, 4), (0.665, 0.68, 0.155, 5), (0.865, 0.50, 0.120, 4)):
        sapin(t, x, 0.965, h, l, n)
    t.poly([(-0.1, 0.955)] + [(x / 40, 0.945 + 0.012 * math.sin(x / 40 * 2 * math.pi) + 0.006 * math.sin(x / 40 * 6 * math.pi + 1)) for x in range(-4, 45)] + [(1.1, 1.05), (-0.1, 1.05)])
    return t.case()


# ------------------------------------------------------------------------------------------------------------------- 9 : tigre
def griffe(t, pts, w, bout=0.0):
    """Rayure au pinceau : épaisse au tiers, effilée aux bouts."""
    c = courbe(pts, 20)
    n = len(c) - 1
    t.trait(c, [max(0.004, w * (math.sin(math.pi * min(1.0, (k / n) ** 0.72 * (1 - bout) + bout)) ** 0.85)) for k in range(n + 1)])


def tigre():
    t = Toile(1, True, True)
    # rayures du dos vers le ventre, en deux rangs décalés, avec fourches
    R = [([(0.02, -0.06), (0.06, 0.14), (0.00, 0.34), (0.05, 0.52)], 0.090), ([(0.06, 0.16), (0.13, 0.28), (0.12, 0.42)], 0.045),
         ([(0.21, -0.10), (0.23, 0.08), (0.18, 0.24), (0.22, 0.40), (0.19, 0.55)], 0.080),
         ([(0.38, -0.05), (0.36, 0.14), (0.41, 0.30), (0.36, 0.50)], 0.095), ([(0.37, 0.16), (0.30, 0.27), (0.31, 0.40)], 0.042),
         ([(0.55, -0.10), (0.57, 0.10), (0.52, 0.26), (0.56, 0.44)], 0.075), ([(0.71, -0.04), (0.69, 0.16), (0.74, 0.34), (0.70, 0.56)], 0.095),
         ([(0.70, 0.18), (0.63, 0.30), (0.64, 0.44)], 0.044), ([(0.87, -0.10), (0.89, 0.10), (0.84, 0.28), (0.88, 0.46)], 0.080),
         ([(0.10, 0.47), (0.13, 0.64), (0.08, 0.80), (0.12, 0.96)], 0.085), ([(0.29, 0.50), (0.27, 0.66), (0.32, 0.82), (0.28, 0.94)], 0.078),
         ([(0.31, 0.70), (0.38, 0.80), (0.36, 0.92)], 0.040), ([(0.46, 0.44), (0.48, 0.62), (0.43, 0.78), (0.47, 0.95)], 0.090),
         ([(0.62, 0.52), (0.60, 0.68), (0.65, 0.82), (0.61, 0.96)], 0.080), ([(0.79, 0.48), (0.81, 0.66), (0.76, 0.80), (0.80, 0.95)], 0.088),
         ([(0.80, 0.68), (0.88, 0.77), (0.87, 0.90)], 0.042), ([(0.96, 0.54), (0.94, 0.70), (0.98, 0.84), (0.95, 0.93)], 0.070)]
    for pts, w in R:
        griffe(t, pts, w)
    return t.case()


# ------------------------------------------------------------------------------------------------------------------- 10, 11 : flocons
def six(t, f):
    """Dessin d'une branche (le long de +x, rayon 1) répété six fois autour du centre."""
    for k in range(6):
        for m in (1, -1):
            f(lambda pts, w, c=1: t.trait([(0.5 + 0.47 * a, 0.5 + 0.47 * b) for a, b in tourne([(x, y * m) for x, y in pts], k * math.pi / 3)], w * 0.47, c),
              lambda pts, c=1: t.poly([(0.5 + 0.47 * a, 0.5 + 0.47 * b) for a, b in tourne([(x, y * m) for x, y in pts], k * math.pi / 3)], c))


def flocon_royal():
    t = Toile()

    def f(trait, poly):
        trait([(0.0, 0.0), (0.93, 0.0)], 0.062)
        for x, l, w in ((0.36, 0.20, 0.050), (0.52, 0.30, 0.052), (0.69, 0.22, 0.046), (0.82, 0.13, 0.040)):
            trait([(x, 0.0), (x + l * 0.5, l * 0.866)], w)
        poly([(0.93, 0.0), (0.885, 0.045), (0.955, 0.075), (1.03, 0.0)])
        poly([(0.67 + 0.0, 0.26), (0.70, 0.222), (0.735, 0.262), (0.70, 0.302)])
        # étoile du centre, ajourée
        poly([(0.0, 0.0), (0.33, 0.0), (0.245, 0.1415), (0.165, 0.2858 * 1.0)])
        poly([(0.105, 0.030), (0.235, 0.018), (0.20, 0.085), (0.135, 0.115)], 0)
    six(t, f)
    t.rond(0.5, 0.5, 0.030, 0)
    return t.case()


def flocon_etoile():
    t = Toile()

    def f(trait, poly):
        poly([(0.0, 0.0), (0.98, 0.0), (0.42, 0.075), (0.20, 0.1155)])
        trait([(0.0, 0.0), (0.62 * 0.866, 0.62 * 0.5)], 0.040)
        poly([(0.62 * 0.866 - 0.055, 0.31), (0.62 * 0.866 + 0.01, 0.31 - 0.05), (0.62 * 0.866 + 0.075, 0.31 + 0.043), (0.62 * 0.866 - 0.005, 0.31 + 0.055)])
        trait([(0.56, 0.0), (0.665, 0.182)], 0.040)
        trait([(0.70, 0.0), (0.765, 0.113)], 0.034)
        poly([(0.16, 0.012), (0.36, 0.010), (0.30, 0.038), (0.17, 0.060)], 0)
    six(t, f)
    return t.case()


# ------------------------------------------------------------------------------------------------------------------- 12, 13 : roues dentées
def denture(t, n, r, h, plein=0.46, tete=0.28):
    """Couronne de n dents : pied r, hauteur h."""
    p = 2 * math.pi / n
    pts = []
    for k in range(n):
        a = k * p
        for q, u in ((-plein / 2 - 0.05, 0), (-plein / 2, 0.25), (-tete / 2, 1), (tete / 2, 1), (plein / 2, 0.25), (plein / 2 + 0.05, 0)):
            pts.append((0.5 + (r + h * u) * math.cos(a + q * p), 0.5 + (r + h * u) * math.sin(a + q * p)))
    t.poly(pts)


def grande_roue():
    t = Toile()
    denture(t, 30, 0.430, 0.050)
    t.rond(0.5, 0.5, 0.352, 0)
    # cinq bras galbés
    for k in range(5):
        a = k * TAU5
        g = courbe([(0.05, 0.030), (0.16, 0.052), (0.27, 0.030), (0.37, 0.060)], 14)
        d = courbe([(0.37, -0.012), (0.27, -0.014), (0.16, 0.004), (0.05, -0.030)], 14)
        t.poly(tourne(g + d, a, 0.5, 0.5))
    t.rond(0.5, 0.5, 0.098)
    t.rond(0.5, 0.5, 0.030, 0)
    for k in range(5):
        a = (k + 0.5) * TAU5
        t.rond(0.5 + 0.066 * math.cos(a), 0.5 + 0.066 * math.sin(a), 0.011, 0)
    t.anneau(0.5, 0.5, 0.392, 0.008, c=0)
    return t.case()


def petite_roue():
    t = Toile()
    denture(t, 15, 0.385, 0.090, 0.50, 0.26)
    for k in range(6):
        a = k * math.pi / 3
        t.rond(0.5 + 0.225 * math.cos(a), 0.5 + 0.225 * math.sin(a), 0.078, 0)
    t.anneau(0.5, 0.5, 0.338, 0.012, c=0)
    t.rond(0.5, 0.5, 0.040, 0)
    return t.case()


# ------------------------------------------------------------------------------------------------------------------- 14 : glaçage
def glacage():
    """Décor de sucre à la poche, se boucle : festons, points, bonshommes, coeurs, étoiles."""
    t = Toile(1, True, True)
    W = 0.026
    # feston du haut et ses points
    n = 4
    for k in range(n):
        x0 = k / n
        t.trait(courbe([(x0, 0.045), (x0 + 0.05, 0.105), (x0 + 0.125, 0.130), (x0 + 0.20, 0.105), (x0 + 0.25, 0.045)], 12), W)
        t.rond(x0 + 0.125, 0.062, 0.020)
        t.rond(x0, 0.105, 0.017)
    t.trait([(0.0, 0.010), (1.0, 0.010)], W * 0.8)
    # bonhomme (contour), sapin, étoile, coeur
    def contour(pts, w=W, ferme=True):
        t.trait(courbe(pts + ([pts[0]] if ferme else []), 10), w)
    bx, by = 0.20, 0.40
    t.anneau(bx, by - 0.115, 0.068, W * 0.9)
    contour([(bx - 0.05, by - 0.052), (bx - 0.155, by - 0.055), (bx - 0.165, by - 0.005), (bx - 0.068, by + 0.022), (bx - 0.105, by + 0.150), (bx - 0.045, by + 0.165), (bx, by + 0.085),
             (bx + 0.045, by + 0.165), (bx + 0.105, by + 0.150), (bx + 0.068, by + 0.022), (bx + 0.165, by - 0.005), (bx + 0.155, by - 0.055), (bx + 0.05, by - 0.052)], W * 0.9, False)
    for dx, dy in ((-0.022, -0.128), (0.022, -0.128), (0, -0.015), (0, 0.035)):
        t.rond(bx + dx, by + dy, 0.0115)
    t.trait(courbe([(bx - 0.026, by - 0.098), (bx, by - 0.086), (bx + 0.026, by - 0.098)], 8), 0.012)
    sx, sy = 0.70, 0.40
    contour([(sx, sy - 0.185), (sx + 0.075, sy - 0.075), (sx + 0.040, sy - 0.070), (sx + 0.115, sy + 0.035), (sx + 0.065, sy + 0.040), (sx + 0.150, sy + 0.140), (sx, sy + 0.150),
             (sx - 0.150, sy + 0.140), (sx - 0.065, sy + 0.040), (sx - 0.115, sy + 0.035), (sx - 0.040, sy - 0.070), (sx - 0.075, sy - 0.075)], W * 0.9)
    for dx, dy in ((0, -0.095), (-0.030, -0.010), (0.035, 0.010), (-0.065, 0.085), (0.010, 0.080), (0.070, 0.090)):
        t.rond(sx + dx, sy + dy, 0.014)
    t.rond(sx, sy + 0.185, 0.018)
    # rang du bas : torsade, coeur, étoile
    for k in range(4):
        x0 = k / 4
        t.trait(courbe([(x0, 0.660), (x0 + 0.0625, 0.630), (x0 + 0.125, 0.660), (x0 + 0.1875, 0.690), (x0 + 0.25, 0.660)], 10), W)
        t.rond(x0 + 0.0625, 0.680, 0.014)
        t.rond(x0 + 0.1875, 0.640, 0.014)
    for hx in (0.25, 0.75):
        hy = 0.835
        contour([(hx, hy + 0.090), (hx - 0.085, hy), (hx - 0.080, hy - 0.060), (hx - 0.036, hy - 0.070), (hx, hy - 0.028), (hx + 0.036, hy - 0.070), (hx + 0.080, hy - 0.060), (hx + 0.085, hy)], W * 0.9)
    for ex in (0.0, 0.5):
        for k in range(6):
            a = k * math.pi / 3 + math.pi / 6
            c, s = math.cos(a), math.sin(a)
            t.trait([(ex, 0.835), (ex + 0.095 * c, 0.835 + 0.095 * s)], W * 0.72)
            for m in (-1, 1):
                b = a + m * math.pi / 3
                t.trait([(ex + 0.052 * c, 0.835 + 0.052 * s), (ex + 0.052 * c + 0.032 * math.cos(b), 0.835 + 0.052 * s + 0.032 * math.sin(b))], W * 0.60)
    return t.case()


# ------------------------------------------------------------------------------------------------------------------- 15 : pull
RENNE = ["..X.X......X.X..", "..X.X.X..X.X.X..", "..XXX.X..X.XXX..", "....XXX..XXX....", "......X..X......", ".....XXXXXX.....", ".....X.XX.X.....", ".....XXXXXX.....", "......XXXX......", ".......XX......."]
CERF = ["..X.X...........", ".X.X.X..........", ".XXXXX..........", "...XX...........", ".XXXXX.........X", "..XXXXXXXXXXXXX.", "....XXXXXXXXXXX.", "....XXXXXXXXXX..", "....XX......XX..", "....X.X....X.X..", "....X.X....X.X..", "...X..X...X..X.."]
SAPIN = [".....X.....", "....XXX....", "...XXXXX...", "....XXX....", "...XXXXX...", "..XXXXXXX..", "...XXXXX...", "..XXXXXXX..", ".XXXXXXXXX.", ".....X.....", ".....X....."]
FLOCON = ["...X...X...", "...XX.XX...", "...XX.XX...".replace("XX.XX", "X...X"), "XX...X...XX", ".XX.XXX.XX.".replace("XX.XXX.XX", "X..XXX..X"), "...XXXXX...", ".X..XXX..X.", "XX...X...XX", "...X...X...", "...XX.XX...", "...X...X..."]


def pull():
    g = np.zeros((32, 32), bool)

    def pose(x, y, dessin):
        for j, l in enumerate(dessin):
            for i, c in enumerate(l):
                if c == "X":
                    g[(y + j) % 32, (x + i) % 32] = True
    for x in range(32):                                                    # frises
        g[0, x] = True
        g[1 + (abs(x % 4 - 2)), x] = True
        g[4, x] = x % 2 == 0
        g[18, x] = True
        g[19 + (abs((x + 2) % 4 - 2)), x] = True
    pose(0, 6, CERF)
    pose(19, 6, SAPIN)
    for x in range(32):                                                    # semis nordique et petits coeurs sous la frise
        g[24, x] = x % 4 == 0
        g[30, x] = x % 4 == 2
    for x in range(2, 32, 8):
        pose(x, 25, [".X.X.", "XXXXX", ".XXX.", "..X.."])
    m = np.repeat(np.repeat(g, N // 32, 0), N // 32, 1)
    return distance(m, True, True)


# ------------------------------------------------------------------------------------------------------------------- planche
def main():
    sortie = Path(sys.argv[1] if len(sys.argv) > 1 else "motifs.png")
    c = cerisier()
    cases = [c[0], c[1], c[2], c[3], signes(), pochoirs([cocarde, nombre("2", "4"), fleches, etoile_barres]), fougere(), taches(),
             foret(), tigre(), flocon_royal(), flocon_etoile(), grande_roue(), petite_roue(), glacage(), pull()]
    p = np.zeros((1024, 1024), np.uint8)
    for k, x in enumerate(cases):
        p[(k // 4) * 256:(k // 4 + 1) * 256, (k % 4) * 256:(k % 4 + 1) * 256] = x
    Image.fromarray(p).save(sortie, optimize=True)


if __name__ == "__main__":
    main()
