"""Meubles de l'hôpital et du laboratoire (deuxième série)."""
import math

import numpy as np

from planches import (CARTON, CHROME, DRAP, EMAIL, GALVA, INOX, NOIR, P, PAPIER, PLAST, SKAI, STRATIFIE, TISSU, TOLE, Planche, Troue, neutre, pave, photo, relief,
                      salir, xy)

LISTE = []


def meuble(*a, **k):
    def d(f):
        LISTE.append((f, a, k))
        return f
    return d


# ==================================================================== images
def _rideau_plis(h, w):
    """Toile de paravent : plis verticaux souples, ourlet en haut et en bas. Neutre."""
    u, v = xy(h, w)
    ph = u * 5 + 0.10 * np.sin(v * 5 + 1) + 0.06 * P.bruit(h, w, w / 3, 501, 2)
    s = np.sin(2 * math.pi * ph)
    a = 0.80 + 0.13 * s + 0.05 * np.sin(2 * math.pi * ph * 2 + 1.2)
    a = a * (1 - 0.10 * ((v < 0.045) | (v > 0.955)))
    a = a * (1 - 0.22 * np.exp(-((v - 0.048) / 0.004) ** 2) - 0.22 * np.exp(-((v - 0.952) / 0.004) ** 2))
    a = np.repeat(np.clip(a, 0, 1)[..., None], 3, 2) * (1 + P.grain(h, w, 502, 0.8)[..., None] * 0.012)
    return salir(a, 503, 0.12, 0.10)


def _moniteur(h, w):
    """Moniteur éteint : tracé brûlé dans la dalle, molette, touches."""
    u, v = xy(h, w)
    a = P.plat(h, w, (0.72, 0.725, 0.70)) * (1 + (P.bruit(h, w, w / 2, 511, 3)[..., None] - 0.5) * 0.08)
    e = P.plat(h, w, (0.030, 0.040, 0.042)) + (0.028 * (1 - v))[..., None]
    x = u * 9
    pic = 0.10 * np.exp(-(((x % 1.7) - 0.7) / 0.05) ** 2) - 0.05 * np.exp(-(((x % 1.7) - 0.85) / 0.05) ** 2) + 0.02 * np.exp(-(((x % 1.7) - 1.25) / 0.10) ** 2)
    for y, c in ((0.27, (0.13, 0.34, 0.20)), (0.46, (0.34, 0.33, 0.14)), (0.62, (0.14, 0.29, 0.36))):
        e = P.meler(e, c, P.trait(v - y + pic * (1.0 if y < 0.3 else 0.5), 0.013, 0.008) * 0.75)
    z = u * 0.8 + v
    e = e + np.asarray((0.08, 0.09, 0.10)) * (P.lisse(0.45, 0.50, z) * (1 - P.lisse(0.66, 0.70, z)))[..., None]
    a = pave(a, 0.05, 0.07, 0.90, 0.66, e, ombre=0.7, e=w * 0.02, r=0.02, saillie=False)
    for i in range(5):
        a = pave(a, 0.08 + i * 0.105, 0.815, 0.075, 0.085, teinte=(0.40, 0.42, 0.43), e=w * 0.012, r=0.01)
    a = pave(a, 0.64, 0.815, 0.085, 0.085, teinte=(0.58, 0.17, 0.14), e=w * 0.012, r=0.01)
    d = np.hypot((u - 0.87) * w, (v - 0.86) * h) / w
    a = P.meler(a * (1 - 0.4 * np.exp(-((d - 0.052) / 0.012) ** 2) * (d > 0.05))[..., None], P.rampe(np.clip(0.7 - ((u - 0.87) + (v - 0.86) * h / w) * 6, 0, 1), P.ACIER), P.plein(d - 0.050, 1.5 / w))
    return a


def _poche(h, w):
    """Poche à perfusion : plastique clair, liquide aux deux tiers, graduations, étiquette sans texte."""
    u, v = xy(h, w)
    a = P.rampe(0.55 + 0.35 * np.cos((u - 0.35) * 5), [(0, (0.55, 0.60, 0.60)), (1, (0.90, 0.93, 0.92))])
    a = P.meler(a, a * np.array((0.80, 0.82, 0.62)), P.lisse(0.34, 0.36, v))
    a = pave(a, 0.18, 0.40, 0.64, 0.24, teinte=(0.88, 0.88, 0.84), ombre=0.2, e=w * 0.03)
    a = pave(a, 0.18, 0.40, 0.64, 0.055, teinte=(0.20, 0.42, 0.48), ombre=0, e=1)
    for i in range(3):
        a = pave(a, 0.25, 0.49 + i * 0.045, 0.40 - 0.1 * (i % 2), 0.014, teinte=(0.42, 0.42, 0.42), ombre=0, e=1)
    for i in range(8):
        a = pave(a, 0.86, 0.30 + i * 0.07, 0.09 if i % 2 else 0.05, 0.010, teinte=(0.30, 0.34, 0.36), ombre=0, e=1)
    d = np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v) * h / w)
    return np.clip(a * (0.80 + 0.20 * P.lisse(0.0, 0.05, d))[..., None], 0, 1)


def _pharmacie(h, w):
    """Dedans de l'armoire vitrée : quatre étagères de flacons, boîtes et ampoules ; des trous, deux flacons couchés."""
    u, v = xy(h, w)
    a = P.plat(h, w, (0.46, 0.49, 0.49)) * (0.55 + 0.35 * P.lisse(0, 0.10, np.minimum(u, 1 - u)))[..., None]
    r = np.random.default_rng(521)
    n = 4
    ambre, blanc, vert = (0.36, 0.17, 0.055), (0.80, 0.80, 0.76), (0.16, 0.34, 0.24)
    for k in range(n):
        y0, y1 = (k + 0.0) / n, (k + 1.0) / n
        sol = y1 - 0.024
        a = a * (1 - 0.45 * np.exp(-((v - y0 - 0.02) / 0.022) ** 2) * (v > y0))[..., None]
        x = 0.05
        while x < 0.90:
            t = r.random()
            if t < 0.17:
                x += 0.05 + 0.07 * r.random()
                continue
            if t < 0.62:                                             # flacon
                l, ht = 0.060 + 0.035 * r.random(), 0.085 + 0.055 * r.random()
                c = np.array([ambre, ambre, blanc, vert, (0.62, 0.68, 0.70)][int(r.integers(5))])
                d = P.d_rect(u * w, v * h, (x + l / 2) * w, (sol - ht / 2) * h, l * w, ht * h, l * w * 0.22)
                g = P.d_rect(u * w, v * h, (x + l / 2) * w, (sol - ht - 0.012) * h, l * w * 0.52, 0.030 * h, 1)
                s = np.clip(0.60 + 0.75 * np.exp(-(((u - x) / l - 0.30) / 0.16) ** 2) - 0.25 * ((u - x) / l > 0.75), 0, 1.4)
                a = P.meler(a, np.clip(c * s[..., None], 0, 1), P.plein(d, 1.5))
                a = P.meler(a, np.array((0.84, 0.84, 0.80)) * s[..., None] * 0.8, P.plein(g, 1.5))
                e = P.d_rect(u * w, v * h, (x + l / 2) * w, (sol - ht * 0.45) * h, l * w * 0.98, ht * h * 0.42, 1)
                a = P.meler(a, np.clip(np.array((0.84, 0.82, 0.74)) * (0.55 + 0.45 * s[..., None]), 0, 1), P.plein(e, 1.5))
                a = P.meler(a, np.array([(0.20, 0.40, 0.48), (0.58, 0.18, 0.14), (0.24, 0.42, 0.26)][int(r.integers(3))]), P.plein(P.d_rect(u * w, v * h, (x + l / 2) * w, (sol - ht * 0.58) * h, l * w * 0.98, ht * h * 0.10, 1), 1.5))
            else:                                                    # boîte
                l, ht = 0.075 + 0.075 * r.random(), 0.050 + 0.075 * r.random()
                c = np.array([(0.80, 0.80, 0.76), (0.70, 0.76, 0.76), (0.82, 0.76, 0.66)][int(r.integers(3))])
                a = pave(a, x, sol - ht, l, ht, teinte=c * 0.92, ombre=0.4, e=w * 0.01)
                a = pave(a, x, sol - ht, l * 0.30, ht, teinte=[(0.17, 0.40, 0.46), (0.56, 0.20, 0.16), (0.26, 0.44, 0.30), (0.62, 0.48, 0.18)][int(r.integers(4))], ombre=0, e=1)
                a = pave(a, x + l * 0.40, sol - ht * 0.66, l * 0.45, ht * 0.12, teinte=(0.40, 0.40, 0.42), ombre=0, e=1)
            x += l + 0.012 + 0.02 * r.random()
        a = pave(a, 0.0, sol, 1.0, 0.020, teinte=(0.74, 0.79, 0.78), ombre=0.5, e=w * 0.012)
    # vitre : reflets en biais, traces
    z = (u * w / h + v * 0.8) % 1.2
    a = np.clip(a + 0.12 * np.exp(-((z - 0.35) / 0.045) ** 2)[..., None] + 0.07 * np.exp(-((z - 0.47) / 0.015) ** 2)[..., None] + 0.10 * np.exp(-((z - 0.95) / 0.06) ** 2)[..., None], 0, 1)
    return salir(a, 522, 0.18, 0.08, (0.55, 0.55, 0.50))


def _roue(h, w):
    """Grande roue : pneu, jante chromée, rayons, main courante."""
    u, v = xy(h, w)
    x, y = (u - 0.5) * 2, (v - 0.5) * 2
    r, t = np.hypot(x, y), np.arctan2(y, x)
    a, al = P.plat(h, w, (0.10, 0.10, 0.105)), np.zeros((h, w), np.float32)
    aa = 2.5 / w
    n = 12
    d = np.abs(((t / (2 * math.pi) * n + r * 0.35) % 1) - 0.5) / n * 2 * math.pi * r
    ray = (d < 0.032) & (r < 0.84)
    a[ray], al[ray] = (0.58, 0.59, 0.60), 1
    for r0, r1, c in ((0.875, 0.995, (0.075, 0.075, 0.08)), (0.80, 0.88, (0.66, 0.67, 0.68)), (0.0, 0.16, (0.42, 0.43, 0.44)), (0.0, 0.08, (0.16, 0.16, 0.17))):
        m = (r >= r0) & (r <= r1)
        l = 1 + 0.35 * np.cos(t - 4.2) if r0 == 0.80 else np.ones_like(t)
        a[m], al[m] = (np.array(c) * l[..., None])[m], 1
    return np.clip(a, 0, 1), al


def _facade_paillasse(h, w):
    """Façade : deux portes, une rangée de trois tiroirs, poignées en barre."""
    a = salir(P.plat(h, w, (0.735, 0.75, 0.745)), 531, 0.10)
    def poignee(a, x, y, l, ht):
        return pave(a, x, y, l, ht, teinte=(0.42, 0.43, 0.44), ombre=0.6, e=h * 0.012, r=0.003)
    for x, l in ((0.012, 0.320), (0.340, 0.320)):
        a = pave(a, x, 0.05, l, 0.90, teinte=(0.80, 0.815, 0.81), ombre=0.7, e=h * 0.022, r=0.004)
    a = poignee(a, 0.300, 0.16, 0.012, 0.26)
    a = poignee(a, 0.360, 0.16, 0.012, 0.26)
    for y in (0.05, 0.36, 0.67):
        a = pave(a, 0.668, y, 0.320, 0.28, teinte=(0.80, 0.815, 0.81), ombre=0.7, e=h * 0.022, r=0.004)
        a = poignee(a, 0.755, y + 0.07, 0.145, 0.038)
    return salir(a, 532, 0.12, 0.14)


def _scialytique(h, w):
    """Dessous de la lampe : sept optiques rondes dans une coque claire."""
    u, v = xy(h, w)
    x, y = (u - 0.5) * 2, (v - 0.5) * 2
    r = np.hypot(x, y)
    a = P.plat(h, w, (0.76, 0.78, 0.77)) * (1.0 - 0.22 * P.lisse(0.75, 1.0, r))[..., None]
    a = a * (1 - 0.35 * np.exp(-((r - 0.90) / 0.02) ** 2))[..., None]
    for i in range(7):
        cx, cy = (0, 0) if i == 6 else (0.56 * math.cos(i * math.pi / 3), 0.56 * math.sin(i * math.pi / 3))
        d, t = np.hypot(x - cx, y - cy), np.arctan2(y - cy, x - cx)
        a = a * (1 - 0.35 * np.exp(-((d - 0.25) / 0.03) ** 2) * (d > 0.23))[..., None]
        a = P.meler(a, P.rampe(np.clip(0.55 + 0.4 * np.cos(t + 2.2), 0, 1), P.ACIER), P.plein(d - 0.24, 0.02))
        v1 = P.rampe(np.clip(d / 0.20, 0, 1), [(0, (0.80, 0.80, 0.70)), (0.35, (0.46, 0.49, 0.48)), (0.75, (0.24, 0.27, 0.28)), (1, (0.62, 0.65, 0.64))])
        v1 = v1 * (1 + 0.16 * np.cos(t * 14))[..., None]
        a = P.meler(a, np.clip(v1, 0, 1), P.plein(d - 0.195, 0.02))
    return salir(a, 541, 0.10)


def _verrerie(h, w):
    """Verre de laboratoire (tour complet) : clair, reflets verticaux, bord brillant en haut."""
    u, v = xy(h, w)
    k = 0.42 + 0.42 * np.exp(-((u - 0.22) / 0.05) ** 2) + 0.22 * np.exp(-((u - 0.70) / 0.09) ** 2)
    a = P.rampe(np.clip(k, 0, 1), [(0, (0.42, 0.52, 0.53)), (0.5, (0.66, 0.75, 0.75)), (1, (0.97, 1.0, 1.0))])
    a = P.meler(a, (0.93, 0.97, 0.97), np.exp(-((v - 0.02) / 0.025) ** 2))
    for y in (0.45, 0.58, 0.71, 0.84):
        a = P.meler(a, (0.90, 0.95, 0.95), P.trait(v - y, 0.018, 0.012) * (np.abs(u - 0.42) < 0.06))
    return a


def _tubes(h, w):
    """Portoir de tubes à essai vu de face : six tubes, liquides, deux places vides."""
    u, v = xy(h, w)
    a = P.plat(h, w, (0.055, 0.060, 0.062))
    coul = [(0.55, 0.13, 0.10), (0.20, 0.42, 0.28), None, (0.62, 0.52, 0.16), (0.18, 0.32, 0.52), None, (0.55, 0.13, 0.10), (0.60, 0.62, 0.60)]
    for i, c in enumerate(coul):
        if c is None:
            continue
        x = (i + 0.5) / len(coul)
        s = 0.62 + 0.55 * np.exp(-(((u - x) * len(coul) + 0.16) / 0.10) ** 2)
        m = P.plein(np.abs(u - x) - 0.036, 0.006) * (v > 0.02) * (v < 0.92)
        a = P.meler(a, np.where((v < 0.42)[..., None], np.array((0.66, 0.76, 0.77)), np.array(c)) * s[..., None], m)
    for y0, y1 in ((0.50, 0.64), (0.88, 1.0)):
        a = np.where(((v > y0) & (v < y1))[..., None], np.array((0.56, 0.41, 0.25)) * (0.86 + 0.2 * P.bruit(h, w, w / 6, 551, 3, 5, 1))[..., None], a)
    a = np.where(((u < 0.035) | (u > 0.965))[..., None], np.array((0.50, 0.36, 0.21)), a)
    return np.clip(a, 0, 1)


def _eclats(h, w):
    """Verre brisé et liquide séché, vus de dessus (troué)."""
    u, v = xy(h, w)
    k = w / h
    n = P.bruit(h, w, w / 6, 561, 4)
    d = np.hypot((u - 0.42) * k / 0.62, (v - 0.50) / 0.42) + (n - 0.5) * 0.9
    a = P.plat(h, w, (0.215, 0.250, 0.165)) * (0.8 + 0.5 * n)[..., None]
    a = P.meler(a, (0.34, 0.37, 0.23), np.exp(-((d - 0.74) / 0.05) ** 2) * 0.8)
    al = d < 0.78
    r = np.random.default_rng(562)
    from PIL import Image, ImageDraw
    im, cl = Image.new("L", (w, h), 0), Image.new("L", (w, h), 0)
    di, dc = ImageDraw.Draw(im), ImageDraw.Draw(cl)
    for _ in range(46):
        x, y, s, t = r.random() * w, r.random() * h, (0.012 + 0.045 * r.random() ** 2) * w, r.random() * 7
        p = [(x + s * math.cos(t + i * 2.1 + r.random()) * (0.5 + r.random()), y + s * math.sin(t + i * 2.1 + r.random()) * (0.5 + r.random())) for i in range(3)]
        di.polygon(p, fill=255)
        dc.polygon(p, fill=int(120 + 135 * r.random()))
    m, c = np.asarray(im, np.float32) / 255, np.asarray(cl, np.float32) / 255
    a = P.meler(a, P.rampe(c, [(0.4, (0.46, 0.57, 0.58)), (1, (0.93, 0.98, 0.98))]), m)
    return np.clip(a, 0, 1), (al | (m > 0.5)).astype(np.float32)


def _croix(h, w):
    """Plaque : croix blanche sur fond vert."""
    u, v = xy(h, w)
    a = P.plat(h, w, (0.075, 0.33, 0.20))
    d = np.minimum(np.maximum(np.abs(u - 0.5) - 0.30, np.abs(v - 0.5) - 0.11), np.maximum(np.abs(u - 0.5) - 0.11, np.abs(v - 0.5) - 0.30))
    return relief(P.meler(a, (0.90, 0.90, 0.87), P.plein(d, 0.02)), w * 0.05)


soins = Planche("soins", 512, 320)
PLIS = soins("rideau_plis", 72, 132, _rideau_plis, fit=True)
MONITEUR = soins("moniteur", 84, 68, _moniteur, fit=True, S=4)
POCHE = soins("poche", 32, 48, _poche, fit=True, S=4)
PHARMACIE = soins("pharmacie", 88, 176, _pharmacie, fit=True)
ROUE = soins("roue", 96, 96, Troue(_roue), fit=True)
FACADE = soins("facade_paillasse", 176, 68, _facade_paillasse, fit=True)
SCIALYTIQUE = soins("scialytique", 84, 84, _scialytique, fit=True, S=4)
VERRERIE = soins("verrerie", 40, 32, _verrerie, fit=True)
TUBES = soins("tubes", 64, 32, _tubes, fit=True, S=4)
ECLATS = soins("eclats", 112, 64, Troue(_eclats), fit=True)
CROIX = soins("croix", 28, 28, _croix, fit=True, S=4)
soins.ranger()

CREME, GRIS_M, BLEU_L, VERT_L = (0.96, 0.94, 0.86), (0.62, 0.66, 0.67), (0.36, 0.56, 0.60), (0.55, 0.72, 0.66)


# ==================================================================== modèles
def _roulette(m, x, z, h=1.6):
    m.b(x - 0.36, 0, z - 0.75, x + 0.36, h + 0.1, z + 0.75, NOIR, sauf="bh")


def _lit(m, tombe=False):
    # châssis, vérin en croix, roulettes
    m.b(2.4, 4.6, -13.0, 13.6, 5.7, 12.8, TOLE, teinte=GRIS_M)
    for z in (-10.6, 9.6):
        m.b(3.0, 1.7, z, 13.0, 2.5, z + 1.0, TOLE, teinte=GRIS_M)
        for x in (3.2, 12.8):
            _roulette(m, x, z + 0.5)
    m.b(5.4, 1.8, -9.6, 6.4, 2.5, 9.6, TOLE, teinte=GRIS_M, sauf="fa")
    m.b(9.6, 1.8, -9.6, 10.6, 2.5, 9.6, TOLE, teinte=GRIS_M, sauf="fa")
    for x, s in ((4.6, 1), (10.6, -1)):
        with m.t(pivot=(8, 3.5, 0), rx=16 * s):
            m.b(x, 3.1, -7.4, x + 0.8, 3.9, 7.4, TOLE, sauf="fa", teinte=(0.42, 0.45, 0.46))
    # têtes : panneaux de plastique crème aux coins coupés
    for z0, z1, y in ((-14.8, -13.8, 13.6), (13.8, 14.8, 10.6)):
        m.b(1.6, 4.4, z0, 14.4, y - 1.4, z1, PLAST, teinte=CREME, sauf="h")
        p = [(1.6, y - 1.4, z1), (14.4, y - 1.4, z1), (12.8, y, z1), (3.2, y, z1)]
        m.q(p, PLAST, CREME)
        m.q([(a, b, z0) for a, b, _ in (p[1], p[0], p[3], p[2])], PLAST, CREME)
        m.b(3.2, y - 0.01, z0, 12.8, y + 0.01, z1, PLAST, teinte=CREME, sauf="bfadg")
        for (a, b, _), (c, d, _) in ((p[1], p[2]), (p[3], p[0])):
            m.q([(a, b, z1), (a, b, z0), (c, d, z0), (c, d, z1)], PLAST, CREME)


def _barrieres(m, cotes=(0, 1)):
    for k in cotes:
        x = (1.5, 14.5)[k]
        m.tube([(x, 5.4, 8.6), (x, 11.2, 8.0), (x, 11.2, -4.4), (x, 5.4, -5.0)], 0.32, CHROME, n=4)
        m.b(x - 0.2, 8.2, -4.7, x + 0.2, 8.6, 8.3, CHROME, sauf="fa")


def _matelas(m):
    B = (0.72, 0.80, 0.80)
    m.b(2.2, 5.7, -4.0, 13.8, 8.2, 13.6, SKAI, sauf="bfah", teinte=BLEU_L)
    m.q([(2.2, 8.2, 5.2), (13.8, 8.2, 5.2), (13.8, 8.2, -4.0), (2.2, 8.2, -4.0)], DRAP, (0.94, 0.95, 0.94), libre=True)
    with m.t(pivot=(8, 5.7, -4.0), rx=26):                             # dossier relevé
        m.b(2.24, 5.7, -13.4, 13.76, 8.2, -4.0, SKAI, sauf="f", teinte=BLEU_L, h=(DRAP, (0.94, 0.95, 0.94)))
        m.coussin(3.4, 8.2, -13.0, 12.6, 10.0, -7.4, DRAP, r=1.35, teinte=(0.98, 0.98, 0.96))
    # couverture repoussée au pied
    m.b(1.9, 7.2, 5.2, 14.1, 8.9, 13.7, TISSU, sauf="b", teinte=(0.33, 0.50, 0.53))
    m.b(2.6, 8.9, 5.6, 13.2, 9.7, 9.4, TISSU, sauf="b", teinte=(0.38, 0.56, 0.59))


@meuble("lit_hopital", 1, 1, 2, son="metal", boites=[(1.2, 0, -14.8, 14.8, 9.4, 14.8), (1.4, 9.4, -14.8, 14.6, 13.6, -8)])
def lit_hopital(m):
    """Lit d'hôpital : dossier relevé, barrières chromées, couverture repoussée au pied, roulettes."""
    _lit(m)
    _matelas(m)
    _barrieres(m)


@meuble("lit_hopital_renverse", 1, 1, 2, son="metal", boites=[(1, 0, -14.8, 15, 14.4, 14.8)])
def lit_hopital_renverse(m):
    """Le même lit basculé sur le côté : châssis et roulettes en l'air, matelas qui glisse, drap au sol."""
    with m.t(x=14.6, y=-1.15, z=0, rz=90):
        _lit(m)
        _barrieres(m, (0,))
    with m.t(pivot=(4, 0, 0), y=0.1, rz=68, ry=4):
        m.coussin(4.0, 0.2, -11.6, 15.4, 2.6, 11.2, SKAI, r=0.5, teinte=BLEU_L, sauf="", h=DRAP)
    m.q([(0.7, 0.10, 12.6), (6.8, 0.12, 13.6), (6.2, 0.14, 2.6), (0.9, 0.10, 1.8)], DRAP, (0.86, 0.88, 0.87), libre=True)


@meuble("pied_perfusion", 1, 2, 1, son="metal", boites=[(4, 0, 4, 12, 2.5, 12), (7, 2.5, 7, 9, 31, 9)], traverse=False)
def pied_perfusion(m):
    """Pied à perfusion : étoile sur roulettes, mât chromé, poche entamée, tubulure qui pend."""
    x = z = 8
    for i in range(5):
        a = 2 * math.pi * (i + 0.25) / 5
        with m.t(pivot=(x, 0, z), ry=math.degrees(a)):
            m.b(x + 0.4, 1.35, z - 0.35, x + 4.3, 1.95, z + 0.35, INOX, sauf="gbd")
            m.b(x + 3.6, 0, z - 0.32, x + 4.8, 1.3, z + 0.32, NOIR, sauf="bh")
    m.cyl(x, 1.2, z, 0.95, 2.8, 6, CHROME, r2=0.6, dessus=False)
    m.cyl(x, 2.8, z, 0.36, 29.6, 5, CHROME, dessus=False)
    m.cyl(x, 16.6, z, 0.62, 18.2, 5, NOIR, dessous=True)
    m.tube([(4.4, 30.2, z), (4.8, 29.3, z), (11.2, 29.3, z), (11.6, 30.2, z)], 0.22, CHROME, n=4)
    with m.t(pivot=(4.9, 29.2, z), rz=2):
        m.b(3.3, 22.4, z - 0.55, 6.5, 28.2, z + 0.55, PLAST, f=POCHE, a=POCHE, teinte=(0.80, 0.86, 0.85))
        m.b(4.75, 28.2, z - 0.1, 5.05, 29.4, z + 0.1, CHROME, sauf="hb")
    m.tube([(4.9, 22.4, z), (4.0, 14.0, z + 1.4), (4.9, 9.0, z + 2.5), (6.4, 11.6, z + 2.0), (7.4, 15.8, z + 0.7)], 0.13, PLAST, n=3, teinte=(0.86, 0.92, 0.90))


@meuble("paravent_hopital", 2, 2, 1, son="metal", boites=[(1, 0, 5, 31, 29, 11)])
def paravent_hopital(m):
    """Paravent à trois panneaux, toile vert d'eau sur cadre de tube, roulettes."""
    P0 = [(1.2, 10.2), (11.2, 5.8), (20.8, 10.2), (30.8, 5.8)]
    for x, z in P0:
        m.tube([(x, 1.2, z), (x, 28.6, z)], 0.36, CHROME, n=4)
        m.b(x - 0.5, 0, z - 1.9, x + 0.5, 1.2, z + 1.9, NOIR, sauf="b")
    for (xa, za), (xb, zb) in zip(P0, P0[1:]):
        d = np.array([xb - xa, zb - za]) / math.hypot(xb - xa, zb - za)
        a, b = (xa + d[0] * 0.36, za + d[1] * 0.36), (xb - d[0] * 0.36, zb - d[1] * 0.36)
        for y in (3.0, 28.0):
            m.tube([(a[0], y, a[1]), (b[0], y, b[1])], 0.28, CHROME, n=4)
        e = 0.5
        a, b = (a[0] + d[0] * e, a[1] + d[1] * e), (b[0] - d[0] * e, b[1] - d[1] * e)
        q = [(a[0], 3.3, a[1]), (b[0], 3.3, b[1]), (b[0], 27.7, b[1]), (a[0], 27.7, a[1])]
        m.q(q, PLIS, VERT_L)
        m.q([q[1], q[0], q[3], q[2]], PLIS, tuple(c * 0.92 for c in VERT_L))


@meuble("moniteur_medical", 1, 2, 1, son="metal", boites=[(3, 0, 3, 13, 3, 13), (3.4, 11, 4, 12.6, 15, 12), (3, 18, 5, 13, 28, 10)])
def moniteur_medical(m):
    """Moniteur de surveillance sur chariot : écran mort, module et câbles, panier."""
    for r in (45, 135):
        with m.t(pivot=(8, 0, 8), ry=r):
            m.b(2.2, 1.6, 7.4, 13.8, 2.5 + (r > 90) * 0.06, 8.6, TOLE, teinte=GRIS_M, sauf="b")
            for x in (2.7, 13.3):
                m.b(x - 0.7, 0, 7.65, x + 0.7, 1.45, 8.35, NOIR, sauf="b")
    m.cyl(8, 2.5, 8, 0.75, 19.0, 6, CHROME, dessus=False)
    m.b(3.6, 11.4, 4.2, 12.4, 12.0, 11.8, TOLE, teinte=(0.80, 0.83, 0.83))
    m.b(4.3, 12.0, 5.0, 11.7, 14.6, 11.2, PLAST, sauf="b", teinte=(0.80, 0.82, 0.80), f=(STRATIFIE, (0.52, 0.55, 0.56)))
    for x, c in ((5.4, (0.58, 0.17, 0.14)), (7.2, (0.20, 0.36, 0.52)), (9.0, (0.72, 0.60, 0.22))):
        m.b(x, 12.9, 11.2, x + 0.9, 13.7, 11.7, PLAST, sauf="a", teinte=c)
    with m.t(pivot=(8, 19, 8), rx=-7):
        m.b(3.2, 18.6, 6.0, 12.8, 26.6, 9.4, PLAST, teinte=(0.86, 0.87, 0.83), f=MONITEUR)
        m.b(6.0, 26.6, 7.2, 10.0, 27.6, 7.9, PLAST, sauf="b", teinte=(0.42, 0.45, 0.46))
    m.tube([(7.6, 13.2, 11.6), (7.0, 9.4, 13.2), (4.2, 7.6, 12.4), (3.2, 10.6, 10.6), (3.8, 12.4, 9.6)], 0.14, NOIR, n=3)
    m.tube([(5.8, 13.2, 11.6), (5.6, 8.6, 13.0), (8.8, 5.6, 12.4), (10.8, 9.2, 11.6)], 0.14, PLAST, n=3, teinte=(0.62, 0.20, 0.16))
    m.b(4.4, 6.2, 8.7, 11.6, 6.5, 12.6, INOX, sauf="", teinte=(0.75, 0.77, 0.78))


@meuble("lampe_operation", 1, 1, 1, appui="plafond", son="metal", boites=[(2, 7, 2, 14, 16, 14)], traverse=True)
def lampe_operation(m):
    """Scialytique au plafond : platine, bras articulé, coque à sept optiques, poignée."""
    m.cyl(8, 15.0, 6.2, 2.2, 16.0, 8, PLAST, dessus=False, dessous=True, teinte=(0.88, 0.89, 0.87))
    m.tube([(8, 15.2, 6.2), (8, 12.8, 6.2), (8, 12.4, 8.6)], 0.48, PLAST, n=6, teinte=(0.84, 0.86, 0.85))
    with m.t(x=8, y=10.6, z=8.4, rx=17):
        c = lambda y, r: [(r * math.cos(2 * math.pi * (i + 0.5) / 12), y, -r * math.sin(2 * math.pi * (i + 0.5) / 12)) for i in range(12)]
        m.anneau(c(-0.7, 5.8), c(0.5, 5.6), PLAST, teinte=(0.92, 0.93, 0.91))
        m.anneau(c(0.5, 5.6), c(1.9, 2.0), PLAST, teinte=(0.92, 0.93, 0.91))
        m.disque(c(1.9, 2.0), PLAST, teinte=(0.92, 0.93, 0.91))
        m.disque(c(-0.7, 5.8), SCIALYTIQUE, dessous=True)
        m.cyl(0, -2.3, 0, 0.42, -0.7, 6, PLAST, dessus=False, dessous=True, teinte=(0.30, 0.46, 0.50))


def _erlen(m, x, z, y, ech, coul, n=5):
    """Fiole conique et son liquide."""
    with m.t(x=x, y=y, z=z, ech=ech):
        m.cyl(0, 0, 0, 1.15, 0.9, n, VERRERIE, r2=0.82, dessus=False, teinte=coul)
        m.cyl(0, 0.9, 0, 0.82, 1.9, n, VERRERIE, r2=0.40, dessus=False)
        m.cyl(0, 1.9, 0, 0.38, 2.8, n, VERRERIE, r2=0.42, dessus=(NOIR))


def _becher(m, x, z, y, r, h, coul, n=5):
    m.cyl(x, y, z, r, y + h * 0.45, n, VERRERIE, dessus=False, teinte=coul)
    m.cyl(x, y + h * 0.45, z, r, y + h, n, VERRERIE, r2=r * 1.05, dessus=False)
    c = lambda q, yy: [(x + q * math.cos(2 * math.pi * (i + 0.5) / n), yy, z - q * math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)]
    m.anneau(c(r, y + h * 0.45), c(r * 1.05, y + h), VERRERIE, dedans=True, teinte=(0.72, 0.78, 0.78))
    m.disque(c(r, y + h * 0.45), PLAST, teinte=coul)


RESINE = (0.155, 0.165, 0.175)


def _paillasse(m, H=11.9):
    m.b(1.0, 0, 3.0, 31.0, 1.2, 12.8, NOIR, sauf="hb")
    m.b(0.4, 1.2, 2.0, 31.6, H - 0.9, 13.6, STRATIFIE, sauf="hb", teinte=(0.92, 0.945, 0.94), f=FACADE)
    m.b(0.1, H - 0.9, 1.4, 31.9, H, 14.6, STRATIFIE, teinte=RESINE)
    m.b(0.1, H, 1.4, 31.9, H + 1.5, 2.0, STRATIFIE, sauf="b", teinte=RESINE)


@meuble("paillasse_labo", 2, 1, 1, son="plastique", boites=[(0, 0, 1.4, 32, 12, 14.6)])
def paillasse_labo(m):
    """Paillasse : plan en résine noire, robinet, fioles, bécher, portoir de tubes, cahier."""
    H = 11.9
    _paillasse(m)
    # évier et robinet col de cygne
    m.q([(3.0, H + 0.03, 11.8), (9.4, H + 0.03, 11.8), (9.4, H + 0.03, 5.2), (3.0, H + 0.03, 5.2)], INOX, (0.42, 0.44, 0.45))
    m.q([(3.7, H + 0.06, 11.1), (8.7, H + 0.06, 11.1), (8.7, H + 0.06, 5.9), (3.7, H + 0.06, 5.9)], NOIR)
    m.tube([(6.2, H, 4.0), (6.2, H + 3.6, 4.0), (6.2, H + 4.2, 5.4), (6.2, H + 3.2, 6.6)], 0.28, CHROME, n=4)
    m.b(7.2, H, 3.7, 8.0, H + 1.1, 4.4, CHROME, sauf="b")
    _erlen(m, 13.0, 5.4, H, 1.25, (0.66, 0.90, 0.62))
    _erlen(m, 16.0, 7.6, H, 1.0, (1.0, 0.72, 0.42))
    _becher(m, 12.6, 10.4, H, 1.15, 2.4, (0.52, 0.78, 0.96))
    m.b(18.6, H, 4.6, 25.0, H + 2.9, 6.6, CARTON, sauf="b", f=TUBES, a=TUBES, h=(NOIR, None), teinte=(1.0, 0.92, 0.82))
    with m.t(pivot=(24, H, 10), ry=-12):
        m.q([(21.0, H + 0.08, 12.6), (24.4, H + 0.20, 12.6), (24.4, H + 0.20, 8.2), (21.0, H + 0.08, 8.2)], PAPIER)
        m.q([(24.4, H + 0.20, 12.6), (27.8, H + 0.08, 12.6), (27.8, H + 0.08, 8.2), (24.4, H + 0.20, 8.2)], PAPIER, (0.95, 0.95, 0.95))
    m.b(28.2, H, 3.6, 30.6, H + 3.4, 6.2, PLAST, sauf="b", teinte=(0.86, 0.87, 0.85), f=(PLAST, (0.30, 0.46, 0.50)))


@meuble("paillasse_labo_cassee", 2, 1, 1, rendu="cutout_mipped", son="plastique", boites=[(0, 0, 1.4, 32, 12, 14.6)])
def paillasse_labo_cassee(m):
    """Paillasse saccagée : verre brisé, liquide séché, fiole couchée, tiroir sorti, porte dégondée."""
    H = 11.9
    m.b(1.0, 0, 3.0, 31.0, 1.2, 11.0, NOIR, sauf="hb")
    m.b(0.4, 1.2, 2.0, 31.6, H - 0.9, 12.0, STRATIFIE, sauf="hb", teinte=(0.92, 0.945, 0.94), f=FACADE)
    m.b(0.1, H - 0.9, 1.4, 31.9, H, 13.2, STRATIFIE, teinte=RESINE)
    m.b(0.1, H, 1.4, 31.9, H + 1.5, 2.0, STRATIFIE, sauf="b", teinte=RESINE)
    # placard ouvert : trou sombre et porte qui pend
    m.q([(1.0, 1.8, 12.05), (10.4, 1.8, 12.05), (10.4, 10.4, 12.05), (1.0, 10.4, 12.05)], NOIR)
    with m.t(pivot=(0.8, 1.7, 12.1), ry=-20, rz=-5):
        m.b(0.8, 1.7, 12.1, 10.6, 10.4, 12.7, PLAST, teinte=(0.99, 1.0, 1.0))
        m.b(9.5, 7.0, 12.7, 9.9, 9.4, 13.1, INOX, sauf="a")
    # tiroir sorti
    m.b(21.4, 7.9, 12.0, 30.8, 10.4, 15.5, PLAST, teinte=(0.99, 1.0, 1.0), h=(NOIR, None), sauf="a")
    m.b(24.2, 9.4, 15.5, 28.0, 9.8, 15.9, INOX, sauf="a")
    # dessus : flaque et éclats, fiole couchée, col cassé, portoir renversé
    m.q([(9.0, H + 0.05, 13.0), (25.6, H + 0.05, 13.0), (25.6, H + 0.05, 3.0), (9.0, H + 0.05, 3.0)], ECLATS, libre=True)
    with m.t(x=5.4, y=H + 1.25, z=8.6, rz=86, ry=24):
        _erlen(m, 0, 0, -1.4, 1.15, (0.86, 0.90, 0.88))
    with m.t(x=14.6, y=H, z=7.4, ry=18):
        m.cyl(0, 0, 0, 1.3, 1.3, 6, VERRERIE, r2=1.0, dessus=False, teinte=(0.74, 0.84, 0.70))
    with m.t(pivot=(26, H, 6), ry=-20, rx=90, y=0.0):
        m.b(22.6, H + 0.0, 4.6, 29.0, H + 2.9, 6.6, CARTON, f=TUBES, a=TUBES, h=(NOIR, None), teinte=(1.0, 0.92, 0.82))
    m.tube([(6.2, H, 4.0), (6.4, H + 2.6, 4.2), (8.4, H + 3.2, 5.0)], 0.28, CHROME, n=4)


@meuble("armoire_pharmacie", 1, 2, 1, son="metal", boites=[(0.8, 0, 1, 15.2, 29.6, 11.6)])
def armoire_pharmacie(m):
    """Armoire vitrée : étagères de flacons derrière la vitre, plaque à croix blanche sur vert, tiroir du bas."""
    B = (0.93, 0.95, 0.94)
    x0, x1, z0, z1, y1 = 1.0, 15.0, 1.0, 11.0, 29.4
    for x in (x0 + 0.2, x1 - 1.4):
        for z in (z0 + 0.3, z1 - 1.5):
            m.b(x, 0, z, x + 1.2, 1.6, z + 1.2, TOLE, sauf="hb", teinte=(0.45, 0.48, 0.49))
    m.b(x0, 1.6, z0, x1, y1, z1, TOLE, sauf="f", teinte=B)
    # bas plein, porte vitrée en retrait dans son cadre
    m.b(x0, 1.6, z1, x1, 6.6, z1 + 0.5, TOLE, sauf="a", teinte=B)
    m.b(6.4, 4.0, z1 + 0.5, 9.6, 4.5, z1 + 1.0, INOX, sauf="a")
    ya, yb, e = 6.9, y1 - 0.2, 0.9
    m.b(x0, ya, z1, x1, ya + e, z1 + 0.6, TOLE, sauf="a", teinte=B)
    m.b(x0, yb - e, z1, x1, yb, z1 + 0.6, TOLE, sauf="a", teinte=B)
    m.b(x0, ya + e, z1, x0 + e, yb - e, z1 + 0.6, TOLE, sauf="ahb", teinte=B)
    m.b(x1 - e, ya + e, z1, x1, yb - e, z1 + 0.6, TOLE, sauf="ahb", teinte=B)
    m.q([(x0 + e, ya + e, z1 + 0.12), (x1 - e, ya + e, z1 + 0.12), (x1 - e, yb - e, z1 + 0.12), (x0 + e, yb - e, z1 + 0.12)], PHARMACIE)
    m.b(x1 - 0.75, 15.4, z1 + 0.6, x1 - 0.25, 19.0, z1 + 1.1, INOX, sauf="a")
    m.b(2.2, 21.6, z1 + 0.30, 5.8, 25.2, z1 + 0.62, PLAST, sauf="a", teinte=(0.10, 0.30, 0.19), f=CROIX)
    with m.t(pivot=(5, y1, 5), ry=12):                                                 # cartons oubliés dessus
        m.b(3.0, y1, 3.0, 8.4, y1 + 2.2, 7.6, CARTON, sauf="b")


NOIR_S, BLEU_N = (0.17, 0.18, 0.20), (0.15, 0.22, 0.33)


def _fauteuil(m):
    """Fauteuil roulant plié pour personne : assise et dossier de toile bleu nuit, tube chromé."""
    for x, s in ((2.7, -1), (13.3, 1)):
        c = [(x, 5.0 + dy, 6.2 + dz) for dy, dz in ((-4.9, 4.9), (-4.9, -4.9), (4.9, -4.9), (4.9, 4.9))]
        m.q(c if s > 0 else [c[1], c[0], c[3], c[2]], ROUE, libre=True)
        xi = x - s * 0.55
        c = [(xi, a[1], a[2]) for a in c]
        m.q([c[1], c[0], c[3], c[2]] if s > 0 else c, ROUE, (0.72, 0.72, 0.72), libre=True)
        # bande de roulement
        n = 10
        an = [2 * math.pi * i / n for i in range(n)]
        for i in range(n):
            a, b = an[i], an[(i + 1) % n]
            p = lambda t, xx: (xx, 5.0 + 4.87 * math.sin(t), 6.2 + 4.87 * math.cos(t))
            q = [p(a, max(x, xi)), p(a, min(x, xi)), p(b, min(x, xi)), p(b, max(x, xi))]
            m.q(q[::-1], NOIR)
        # châssis d'un côté
        x2 = 8 + s * 4.3
        m.tube([(x2, 14.6, 2.0), (x2, 14.4, 3.6), (x2, 7.4, 4.2), (x2, 7.4, 11.8), (x2, 1.7, 14.4)], 0.34, CHROME, n=3)
        m.b(x2 - 0.45, 14.2, 0.9, x2 + 0.45, 15.0, 2.6, NOIR)
        m.tube([(x2, 10.5, 9.6), (x2, 7.4, 10.4)], 0.28, CHROME, n=4)
        m.b(x2 - 0.7, 10.6, 4.6, x2 + 0.7, 11.3, 10.0, SKAI, teinte=NOIR_S)
        m.b(x2 - 0.35, 0.0, 10.9, x2 + 0.35, 2.4, 13.1, NOIR, sauf="b")
        m.b(x2 - s * 3.4 if s > 0 else x2, 1.4, 13.6, x2 if s > 0 else x2 - s * 3.4, 1.75, 15.9, NOIR)
    m.b(3.9, 7.5, 4.4, 12.1, 8.0, 11.8, SKAI, teinte=BLEU_N)
    with m.t(pivot=(8, 8, 4.0), rx=-3):
        m.b(3.9, 8.6, 3.5, 12.1, 14.2, 4.0, SKAI, teinte=BLEU_N)


@meuble("fauteuil_roulant", 1, 1, 1, rendu="cutout_mipped", son="metal", boites=[(2, 0, 1.4, 14, 8.2, 14), (3.4, 8.2, 2.4, 12.6, 14.6, 4.4)])
def fauteuil_roulant(m):
    """Fauteuil roulant : toile bleu nuit, tube chromé, repose-pieds."""
    _fauteuil(m)


@meuble("fauteuil_roulant_renverse", 1, 1, 1, rendu="cutout_mipped", son="metal", boites=[(0.6, 0, 1.5, 15.6, 11, 15)])
def fauteuil_roulant_renverse(m):
    """Le même, tombé sur le côté, une roue en l'air."""
    with m.t(x=15.6, y=-2.05, z=0.2, rz=90, pivot=(0, 0, 0)):
        with m.t(pivot=(8, 5, 8), rx=7, ry=0):
            _fauteuil(m)
