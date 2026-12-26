"""Meubles de la maison (deuxième série) : ce qui manquait pour des chambres et un séjour qui ont vécu."""
import math

import numpy as np

from atelier import Meuble
from planches import (BOIS_PEINT, CHENE, CHROME, DRAP, EMAIL, INOX, NOIR, NOYER, P, PAPIER, PIN, PLAST, SKAI, TERRACUITE, TERRE, TISSU, Planche, Troue, pave,
                      photo, relief, salir, teinter, xy)

LISTE = []


def meuble(*a, **k):
    def d(f):
        LISTE.append((f, a, k))
        return f
    return d


# ==================================================================== images
def _frigo_dedans(h, w):
    """Dedans du réfrigérateur : cuve blanche jaunie, trois clayettes, un bac, un vieux pot."""
    u, v = xy(h, w)
    a = P.plat(h, w, (0.74, 0.74, 0.70)) * (0.62 + 0.38 * np.clip(np.minimum(np.minimum(u, 1 - u) / 0.14, np.minimum(v, 1 - v) / 0.09), 0, 1))[..., None]
    a = salir(a, 201, 0.35, 0.25, (0.40, 0.33, 0.20))
    for y in (0.24, 0.45, 0.66):
        a = pave(a, 0.05, y, 0.90, 0.020, teinte=(0.80, 0.84, 0.84), e=3)
        a = a * (1 - 0.34 * np.exp(-((v - y - 0.045) / 0.030) ** 2) * (v > y + 0.01))[..., None]
    a = pave(a, 0.09, 0.76, 0.82, 0.19, teinte=(0.62, 0.68, 0.70), e=4, r=0.02)
    a = pave(a, 0.62, 0.345, 0.16, 0.105, teinte=(0.46, 0.17, 0.12), e=3, r=0.03)
    a = pave(a, 0.60, 0.325, 0.20, 0.030, teinte=(0.70, 0.62, 0.35), e=2, r=0.01)
    return pave(a, 0.16, 0.585, 0.24, 0.065, teinte=(0.70, 0.66, 0.52), e=3, r=0.02)


def _photo_famille(h, w):
    """Photo de famille passée : quatre silhouettes devant une maison et des arbres, couleurs délavées."""
    u, v = xy(h, w)
    ciel = P.rampe(v, [(0, (0.62, 0.70, 0.72)), (0.55, (0.86, 0.82, 0.70)), (1, (0.86, 0.80, 0.66))])
    n = P.bruit(h, w, w / 12, 211, 4)
    a = P.meler(ciel, P.rampe(n, [(0, (0.17, 0.22, 0.13)), (1, (0.44, 0.47, 0.28))]), P.lisse(0.0, 0.05, 0.48 - 0.20 * P.bruit(h, w, w / 5, 212, 3) - 0.16 + v * 1.0 - 0.32))
    a = P.meler(a, (0.70, 0.60, 0.48), P.plein(P.d_rect(u, v, 0.23, 0.44, 0.34, 0.30), 0.012))          # maison
    toit = np.maximum(np.abs(u - 0.23) * 0.75 + (v - 0.29) * 0.5 * -1 - 0.02, v - 0.30)
    a = P.meler(a, (0.36, 0.22, 0.17), P.plein(np.maximum(np.abs(u - 0.23) - (v - 0.13) * 1.35, v - 0.30), 0.012) * (v > 0.13))
    for x in (0.14, 0.30):
        a = P.meler(a, (0.24, 0.27, 0.29), P.plein(P.d_rect(u, v, x, 0.45, 0.07, 0.11), 0.01))
    a = P.meler(a, P.rampe(P.bruit(h, w, w / 20, 213, 3), [(0, (0.26, 0.31, 0.15)), (1, (0.52, 0.53, 0.29))]), P.lisse(0.60, 0.64, v))
    k = w / h
    for x, y0, t, ht, bas, peau in ((0.44, 0.36, 1.0, (0.24, 0.30, 0.42), (0.20, 0.20, 0.22), (0.80, 0.60, 0.47)), (0.60, 0.40, 0.94, (0.62, 0.24, 0.20), (0.62, 0.24, 0.20), (0.84, 0.65, 0.52)),
                                    (0.745, 0.56, 0.68, (0.80, 0.68, 0.32), (0.27, 0.32, 0.42), (0.84, 0.65, 0.52)), (0.865, 0.63, 0.55, (0.40, 0.52, 0.40), (0.36, 0.28, 0.22), (0.84, 0.65, 0.52))):
        s = lambda d: P.plein(d, 0.010)
        a = P.meler(a, a * 0.55, s(np.hypot((u - x - 0.03) / (0.10 * t), (v - 0.93) / 0.03) - 1) * 0.7)
        a = P.meler(a, bas, s(P.d_rect(u, v, x, y0 + 0.44 * t, 0.095 * t, 0.26 * t, 0.02)))
        a = P.meler(a, ht, s(P.d_rect(u, v, x, y0 + 0.235 * t, 0.115 * t, 0.26 * t, 0.045 * t)))
        a = P.meler(a, (0.20, 0.13, 0.09), s(np.hypot((u - x) * k, (v - y0 - 0.042 * t)) - 0.052 * t))
        a = P.meler(a, peau, s(np.hypot((u - x) * k * 1.2, (v - y0 - 0.056 * t)) - 0.044 * t))
    a = P.flouter(a, w / 130)
    g = a.mean(-1, keepdims=True)
    a = g * np.array((1.06, 0.97, 0.80)) * 0.62 + a * 0.38                          # tirage passé, presque sépia
    a = np.clip((a - 0.45) * 1.12 + 0.47 + P.grain(h, w, 215, 1.2)[..., None] * 0.018, 0, 1)
    a = a * (1 - 0.25 * np.clip(np.hypot(u - 0.5, v - 0.5) * 1.5 - 0.35, 0, 1))[..., None]
    # passe-partout crème
    d = np.minimum(np.minimum(u, 1 - u) * k, np.minimum(v, 1 - v))
    a = P.meler(P.plat(h, w, (0.80, 0.765, 0.67)), a, P.lisse(0.085, 0.10, d))
    a = a * (1 - 0.40 * np.exp(-((d - 0.105) / 0.012) ** 2))[..., None]
    # reflet de la vitre et poussière
    z = (u + v * 0.5) % 1.5
    return np.clip(salir(a, 214, 0.12) + 0.10 * np.exp(-((z - 0.55) / 0.06) ** 2)[..., None] + 0.05 * np.exp(-((z - 0.70) / 0.02) ** 2)[..., None], 0, 1)


def _cadran(h, w):
    """Cadran d'horloge arrêtée à trois heures dix-sept."""
    u, v = xy(h, w)
    x, y = (u - 0.5) * 2, (v - 0.5) * 2
    r, an = np.hypot(x, y), np.degrees(np.arctan2(x, -y)) % 360
    a = P.rampe(np.clip(r, 0, 1), [(0, (0.90, 0.87, 0.78)), (0.8, (0.86, 0.82, 0.71)), (1, (0.62, 0.56, 0.44))])
    a = salir(a, 221, 0.22, 0.0, (0.45, 0.36, 0.22))
    aa = 2.4 / w
    for k in range(60):
        d = np.abs((an - k * 6 + 180) % 360 - 180) * math.pi / 180 * r
        gros = k % 5 == 0
        a = P.meler(a, (0.12, 0.11, 0.10), P.trait(d, 0.045 if gros else 0.014, aa) * (r > (0.76 if gros else 0.86)) * (r < 0.93))
    c = np.zeros((h, w), np.float32)
    for s, t in (("12", 0), ("3", 90), ("6", 180), ("9", 270)):
        c = P.texte(c, s, w / 2 + 0.60 * w / 2 * math.sin(math.radians(t)), h / 2 - 0.60 * h / 2 * math.cos(math.radians(t)), h * 0.115, P.GRAS)
    a = P.meler(a, (0.12, 0.11, 0.10), c)
    for t, l, e, coul in ((98.5, 0.48, 0.060, (0.10, 0.10, 0.10)), (102, 0.74, 0.040, (0.10, 0.10, 0.10)), (221, 0.80, 0.016, (0.60, 0.12, 0.09))):
        dx, dy = math.sin(math.radians(t)), -math.cos(math.radians(t))
        s, d = x * dx + y * dy, np.abs(x * dy - y * dx)
        for om in (1, 0):
            dd = np.abs((x - 0.02 * om) * dy - (y - 0.035 * om) * dx)
            a = P.meler(a, a * 0.62 if om else coul, P.plein(np.maximum(dd - e * (1 - 0.45 * np.clip(s / l, 0, 1)), np.maximum(-0.13 - s, s - l)), aa) * (0.8 if om else 1))
    a = P.meler(a, (0.16, 0.15, 0.14), P.plein(r - 0.055, aa))
    z = (u + v * 0.6) % 1.6
    return np.clip(a + 0.10 * np.exp(-((z - 0.50) / 0.07) ** 2)[..., None], 0, 1)


def _tapis(h, w):
    """Tapis tissé : champ rouge sombre, médaillon et bordure ; usé au milieu, franges aux bouts."""
    u, v = xy(h, w)
    k = h / w
    x, y = (u - 0.5), (v - 0.5) * k                                 # unités : largeur du tapis
    ROUGE, BLEU, CREME, OCRE = (0.34, 0.085, 0.070), (0.090, 0.125, 0.185), (0.70, 0.61, 0.45), (0.56, 0.375, 0.165)
    bord = np.minimum(0.5 - np.abs(x), 0.5 * k - np.abs(y))
    a = P.plat(h, w, ROUGE)
    aa = 1.5 / w
    m = lambda d: P.plein(d, aa)
    # semis de petits losanges dans le champ
    gx, gy = (np.abs(x) * 11) % 1 - 0.5, (np.abs(y) * 11 + 0.5 * np.floor(np.abs(x) * 11)) % 1 - 0.5
    a = P.meler(a, OCRE, m((np.abs(gx) + np.abs(gy) - 0.20) / 11) * 0.8)
    # écoinçons bleus et médaillon à degrés
    marche = lambda z, p: np.floor(z / p) * p
    coin = marche(0.34 - np.abs(x), 0.02) + marche(0.5 * k - 0.16 - np.abs(y), 0.02)
    a = P.meler(a, BLEU, (coin < 0.10).astype(np.float32))
    a = P.meler(a, CREME, ((coin >= 0.10) & (coin < 0.115)).astype(np.float32))
    dm = marche(np.abs(x), 0.018) / 0.23 + marche(np.abs(y), 0.018) / 0.37
    for s, c in ((1.0, CREME), (0.94, BLEU), (0.66, CREME), (0.60, ROUGE), (0.34, OCRE), (0.24, BLEU)):
        a = P.meler(a, c, (dm < s).astype(np.float32))
    rosace = np.hypot(x, y) * (1 + 0.22 * np.cos(8 * np.arctan2(y, x)))
    a = P.meler(a, CREME, m(rosace - 0.030))
    # bordures
    a = P.meler(a, BLEU, (bord < 0.125).astype(np.float32))
    s = np.where(0.5 - np.abs(x) < 0.5 * k - np.abs(y), np.abs(y), np.abs(x))
    z = np.abs((s * 13) % 1 - 0.5)
    a = P.meler(a, ROUGE, ((np.abs(bord - 0.080) < 0.030 * (1 - z * 1.7)) & (bord < 0.125)).astype(np.float32))
    a = P.meler(a, CREME, ((np.abs(bord - 0.080) < 0.012 * (1 - z * 1.7))).astype(np.float32))
    for b0, b1, c in ((0.118, 0.127, CREME), (0.036, 0.046, OCRE), (0.0, 0.020, ROUGE)):
        a = P.meler(a, c, ((bord >= b0) & (bord < b1)).astype(np.float32))
    # tissage, usure au milieu
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    a = a * (0.90 + 0.10 * np.sin(yy * 2 * math.pi / 5.0))[..., None] * (1 + (P.bruit(h, w, w / 60, 231, 2)[..., None] - 0.5) * 0.30)
    us = P.lisse(0.45, 0.85, P.bruit(h, w, w / 3, 232, 4) + 0.20 * np.exp(-(x * x + y * y) / 0.10))
    a = P.meler(a, (0.47, 0.375, 0.285), us * 0.36)
    # franges
    f = (0.5 * k - np.abs(y)) < 0.0
    return salir(a, 233, 0.16)


def _couette(h, w):
    """Couette d'enfant : bleu passé, étoiles et voiliers crème."""
    u, v = xy(h, w)
    a = P.plat(h, w, (0.235, 0.335, 0.44))
    a = P.meler(a, (0.30, 0.41, 0.52), P.plein(np.abs((v * 5) % 1 - 0.5) - 0.25, 0.02))
    r = np.random.default_rng(241)
    for i in range(5):
        for j in range(5):
            cx, cy = (j + (0.5 if i % 2 else 0.12)) / 5 + 0.02, (i + 0.5) / 5
            x, y = (u - cx) * 5 / 0.30, (v - cy) * 5 / 0.30
            if (i * 3 + j * 2) % 5 in (0, 3):                         # voilier
                coque = np.maximum(np.maximum(-(y - 0.35), (y - 0.75)), np.abs(x) - (0.95 - (y - 0.35) * 0.8))
                voile = np.maximum(np.maximum(y - 0.18, -x + 0.06), x * 0.95 - (y + 0.95) * 0.75)
                foc = np.maximum(np.maximum(y - 0.18, x + 0.06), -x * 0.85 - (y + 0.70) * 0.70)
                a = P.meler(a, (0.80, 0.765, 0.66), P.plein(np.minimum(voile, foc), 0.05))
                a = P.meler(a, (0.60, 0.23, 0.17), P.plein(coque, 0.05))
            else:
                an = np.arctan2(x, -y)
                rr = np.hypot(x, y) * np.cos(((an + math.pi / 5) % (2 * math.pi / 5)) - math.pi / 5) / 0.42
                a = P.meler(a, (0.83, 0.73, 0.43), P.plein(np.hypot(x, y) - 0.62 / (1 + 0.95 * np.abs(((an * 5 / (2 * math.pi)) % 1) - 0.5) * 2 * 0.62), 0.05))
    d = photo("Wood062", h, w, 5, 5, 300) * 0 + 1
    n = P.bruit(h, w, w / 2.2, 242, 3)
    gy, gx = np.gradient(P.flouter(np.abs(n - 0.5), w / 60))
    l = np.clip((gy + gx * 0.7) * w / 5, -1, 1)
    return salir(np.clip(a * d * (1 + l[..., None] * 0.30), 0, 1), 243, 0.14)


def _livres(h, w):
    """Rangée de livres vus de dos."""
    a = P.plat(h, w, (0.05, 0.045, 0.04))
    r = np.random.default_rng(251)
    coul = [(0.40, 0.11, 0.09), (0.13, 0.20, 0.29), (0.60, 0.50, 0.33), (0.16, 0.25, 0.17), (0.28, 0.17, 0.10), (0.68, 0.63, 0.51), (0.50, 0.32, 0.12), (0.20, 0.13, 0.20)]
    x = 0.0
    while x < 0.985:
        l = min(0.055 + 0.055 * r.random(), 1 - x)
        ht = 0.80 + 0.19 * r.random()
        c = np.array(coul[int(r.integers(len(coul)))]) * (0.85 + 0.3 * r.random())
        i0, i1, j0 = int(x * w), int((x + l) * w) - 1, int((1 - ht) * h)
        n = max(1, i1 - i0)
        s = np.linspace(0, 1, n)[None, :]
        t = 0.55 + 0.75 * np.sin(np.pi * np.clip(s * 0.92 + 0.02, 0, 1)) ** 0.8
        b = np.ones((h - j0, n, 3)) * c * t[..., None]
        for y, e in ((0.10, 0.02), (0.16, 0.012), (0.84, 0.02)):
            if r.random() < 0.7:
                q0 = int(y * (h - j0))
                b[q0:q0 + max(2, int(e * h))] = np.array((0.74, 0.60, 0.32)) * t[..., None][0] * 0.9
        if r.random() < 0.6:
            q0, q1 = int(0.28 * (h - j0)), int((0.45 + 0.2 * r.random()) * (h - j0))
            b[q0:q1, int(n * 0.36):int(n * 0.64)] = b[q0:q1, int(n * 0.36):int(n * 0.64)] * 0.35 + np.array((0.78, 0.72, 0.56)) * 0.55
        a[j0:, i0:i0 + n] = b
        x += l
    return salir(a, 252, 0.15)


def _tiroirs(h, w):
    """Trois tiroirs de bureau en chêne, boutons ronds."""
    a = teinter(photo("Wood049", h, w, 422, 194, 420), (0.42, 0.305, 0.195))
    u, v = xy(h, w)
    for i, (y, ht) in enumerate(((0.035, 0.27), (0.345, 0.27), (0.655, 0.31))):
        f = teinter(photo("Wood049", h, w, 150 + 217 * i, 90 + 181 * i, 420), np.array((0.475, 0.345, 0.220)) * (1.02 - 0.03 * i))
        a = pave(a, 0.055, y, 0.89, ht, f, ombre=0.75, e=w * 0.022, r=0.008)
        for om in (1, 0):
            d = np.hypot((u - 0.5) * w - om * 2, (v - y - ht / 2) * h - om * 5) - w * 0.042
            t = np.clip(0.62 - ((u - 0.5) * w + (v - y - ht / 2) * h) / (w * 0.10), 0, 1)
            a = P.meler(a, a * 0.45 if om else P.rampe(t, P.LAITON) * 0.8, P.plein(d, 1.5) * (0.8 if om else 1))
    return salir(a, 262, 0.12)


def _feuille(seche):
    """Une grande feuille (caoutchouc) : pointe en haut, nervure ; sèche : brune, recroquevillée, déchirée."""
    def f(h, w):
        u, v = xy(h, w)
        x, t = (u - 0.5) * 2, 1 - v
        larg = np.clip(np.sin(np.pi * np.clip(t, 0, 1) ** 0.80), 0, 1) ** 0.72 * 0.94
        larg = np.where(t > 0.90, larg * np.clip((1 - t) / 0.10, 0, 1) ** 0.6, larg)
        if seche:
            larg = larg * (0.72 + 0.30 * P.bruit(h, w, h / 9, 271, 3, 9, 1)[:, w // 2:w // 2 + 1]) + 0.02
        al = ((np.abs(x) < larg) | ((np.abs(x) < 0.10) & (t < 0.10))).astype(np.float32)
        n = P.bruit(h, w, w / 3, 272, 4)
        nerv = np.abs(((t * 9 - np.abs(x) * 2.1) % 1) - 0.5)
        if seche:
            a = P.rampe(np.clip(n * 1.1 - 0.05 + 0.14 * nerv, 0, 1), [(0, (0.150, 0.092, 0.050)), (0.5, (0.36, 0.240, 0.125)), (1, (0.60, 0.450, 0.255))])
            m = P.bruit(h, w, w / 3.2, 273, 3)
            al = al * (m > 0.24)
        else:
            a = P.rampe(np.clip(0.36 + (n - 0.5) * 0.5 + 0.22 * nerv + 0.16 * (x < 0) - 0.10 * (np.abs(x) / np.maximum(larg, 0.05)) ** 3, 0, 1),
                        [(0, (0.045, 0.105, 0.040)), (0.5, (0.115, 0.225, 0.075)), (1, (0.29, 0.42, 0.155))])
        a = P.meler(a, (0.46, 0.50, 0.27) if not seche else (0.42, 0.29, 0.16), P.trait(x, 0.10 * (1.1 - t), 0.06) * 0.9)
        return a, al
    return Troue(f)


def _tas_terre(h, w):
    """Terre répandue, vue de dessus."""
    u, v = xy(h, w)
    a = P.rampe(np.clip(P.bruit(h, w, w / 9, 281, 5) * 1.25 - 0.12 + P.grain(h, w, 282, 1.0) * 0.12, 0, 1), [(0, (0.070, 0.048, 0.034)), (0.5, (0.175, 0.122, 0.082)), (1, (0.34, 0.25, 0.17))])
    d = np.hypot((u - 0.46) / 0.40, (v - 0.52) / 0.38) + (P.bruit(h, w, w / 6, 283, 4) - 0.5) * 0.95
    r = np.random.default_rng(284)
    al = d < 0.86
    for _ in range(46):
        x, y, q = r.random(), r.random(), 0.006 + 0.012 * r.random()
        al |= np.hypot(u - x, v - y) < q
    return a, al.astype(np.float32)


def _abat_jour(h, w):
    """Toile d'abat-jour allumée : plus claire au milieu, coutures, ganse en haut et en bas."""
    u, v = xy(h, w)
    k = 0.62 + 0.45 * np.exp(-((v - 0.55) / 0.34) ** 2)
    tr = 1 + 0.035 * np.sin(u * w * 2 * math.pi / 4) + 0.035 * np.sin(v * h * 2 * math.pi / 4)
    a = P.rampe(np.clip(k * tr, 0, 1.1) / 1.1, [(0, (0.50, 0.28, 0.12)), (0.6, (0.93, 0.70, 0.39)), (1, (1.0, 0.90, 0.64))])
    a = a * (1 - 0.42 * ((v < 0.055) | (v > 0.945)))[..., None]
    return a * (1 - 0.14 * np.exp(-((u % 0.25 - 0.125) / 0.008) ** 2))[..., None]


def _ourson(h, w):
    u, v = xy(h, w)
    a = P.rampe(P.bruit(h, w, w / 14, 291, 4) * 0.7 + 0.15 + P.grain(h, w, 292, 1.0) * 0.05, [(0, (0.26, 0.16, 0.085)), (1, (0.62, 0.44, 0.26))])
    a = P.meler(a, (0.70, 0.55, 0.36), P.plein(np.hypot((u - 0.5) / 0.26, (v - 0.63) / 0.20) - 1, 0.06))
    for x in (0.30, 0.70):
        a = P.meler(a, (0.03, 0.025, 0.02), P.plein(np.hypot(u - x, v - 0.38) - 0.062, 0.03))
    a = P.meler(a, (0.06, 0.04, 0.03), P.plein(np.hypot((u - 0.5) / 0.09, (v - 0.55) / 0.06) - 1, 0.1))
    return P.meler(a, (0.12, 0.08, 0.05), P.trait(np.where(v > 0.60, np.abs(u - 0.5) - (v - 0.60) * 1.1, 1), 0.03, 0.02) * (v < 0.74))


maison = Planche("maison")
FRIGO = maison("frigo_dedans", 88, 128, _frigo_dedans, fit=True)
FAMILLE = maison("photo_famille", 104, 84, _photo_famille, fit=True, S=4)
CADRAN = maison("cadran", 96, 96, _cadran, fit=True, S=4)
TAPIS = maison("tapis", 160, 240, _tapis, fit=True, dens=5)
COUETTE = maison("couette", 112, 112, _couette, fit=True)
LIVRES = maison("livres", 96, 48, _livres, fit=True)
TIROIRS = maison("tiroirs", 64, 84, _tiroirs, fit=True)
FEUILLE = maison("feuille", 48, 96, _feuille(False), fit=True)
FEUILLE_SECHE = maison("feuille_seche", 48, 96, _feuille(True), fit=True)
TAS = maison("tas_terre", 112, 96, Troue(_tas_terre), fit=True)
ABAT_JOUR = maison("abat_jour", 96, 48, _abat_jour, fit=True)
OURSON = maison("ourson", 40, 40, _ourson, fit=True)
maison.ranger()

BLANC, NOIRCI = (0.98, 0.98, 0.95), (0.28, 0.28, 0.29)
BORDEAUX = (0.53, 0.17, 0.145)


# ==================================================================== modèles
@meuble("refrigerateur_tombe", 1, 1, 2, son="metal", boites=[(1, 0, -15, 15, 11, 15)])
def refrigerateur_tombe(m):
    """Réfrigérateur couché sur le dos : porte du bas entrouverte, cuve vide et sale, pieds et grille du bas devant."""
    J = (0.80, 0.78, 0.70)
    with m.t(pivot=(8, 0, 0), ry=4):
        X0, X1, Z0, Z1, Y = 1.6, 14.4, -14.8, 13.9, 9.4
        m.b(X0, 0, Z0, X1, Y, Z1, EMAIL, sauf="hb", teinte=BLANC)
        zc = -5.4
        # porte du congélateur, fermée, joint sombre, poignée à droite
        m.b(X0 + 0.25, Y, Z0 + 0.25, X1 - 0.25, Y + 0.3, zc - 0.1, NOIR, sauf="hb")
        m.b(X0, Y + 0.3, Z0, X1, Y + 2.0, zc - 0.25, EMAIL, sauf="b", teinte=BLANC)
        m.b(X1 - 1.9, Y + 2.0, zc - 6.6, X1 - 1.0, Y + 2.8, zc - 1.4, INOX, sauf="b")
        # cuve
        e = 0.9
        m.q([(X0, Y, Z1), (X1, Y, Z1), (X1 - e, Y, Z1 - e), (X0 + e, Y, Z1 - e)], PLAST, (0.50, 0.50, 0.48))
        m.q([(X1, Y, Z1), (X1, Y, zc), (X1 - e, Y, zc + e), (X1 - e, Y, Z1 - e)], PLAST, (0.50, 0.50, 0.48))
        m.q([(X0, Y, zc), (X0, Y, Z1), (X0 + e, Y, Z1 - e), (X0 + e, Y, zc + e)], PLAST, (0.50, 0.50, 0.48))
        a, b, c, d, f = X0 + e, X1 - e, zc + e, Z1 - e, Y - 4.6
        m.q([(a, f, d), (b, f, d), (b, f, c), (a, f, c)], FRIGO)
        m.q([(b, Y, d), (a, Y, d), (a, f, d), (b, f, d)][::-1], EMAIL, J)
        m.q([(a, f, c), (b, f, c), (b, Y, c), (a, Y, c)], EMAIL, J)
        m.q([(a, f, d), (a, f, c), (a, Y, c), (a, Y, d)], EMAIL, J)
        m.q([(b, f, c), (b, f, d), (b, Y, d), (b, Y, c)], EMAIL, J)
        # porte du bas : charnière à gauche, relevée ; balconnets dedans, poignée à droite
        with m.t(pivot=(X0, Y, 0), rz=23):
            m.b(X0, Y + 0.1, zc + 0.15, X1, Y + 1.8, Z1, EMAIL, teinte=BLANC, b=(FRIGO, (0.92, 0.92, 0.90)))
            m.b(X1 - 1.9, Y + 1.8, zc + 1.6, X1 - 1.0, Y + 2.6, zc + 7.6, INOX, sauf="b")
            m.b(4.0, Y + 1.80, 3.0, 5.4, Y + 1.98, 4.6, PLAST, sauf="b", teinte=(0.62, 0.20, 0.16))
        # bas de l'appareil : grille et pieds
        m.b(X0 + 1.2, 6.4, Z1, X1 - 1.2, 8.2, Z1 + 0.25, NOIR, sauf="a")
        for x in (X0 + 1.0, X1 - 2.2):
            m.b(x, 1.2, Z1, x + 1.2, 2.4, Z1 + 0.6, NOIR, sauf="a")


@meuble("table_renversee", 2, 1, 1, boites=[(1.5, 0, 2, 30.5, 15, 5), (1.5, 0, 5, 30.5, 13, 15)])
def table_renversee(m):
    """Table de cuisine basculée sur le côté : on voit le dessous, la ceinture et les quatre pieds."""
    with m.t(z=-0.2, pivot=(16, 0, 4), ry=-3.5):
        m.b(2, 0, 2.2, 30, 15.2, 3.5, CHENE, a=(CHENE, (1.06, 1.06, 1.06)), sauf="b")
        c = (0.86, 0.86, 0.86)
        m.b(4.4, 1.5, 3.5, 27.6, 2.4, 6.1, CHENE, sauf="ab", teinte=c)
        m.b(4.4, 12.8, 3.5, 27.6, 13.7, 6.1, CHENE, sauf="a", teinte=c)
        m.b(4.0, 2.4, 3.5, 4.9, 12.8, 6.1, CHENE, sauf="ahb", teinte=c)
        m.b(27.1, 2.4, 3.5, 28.0, 12.8, 6.1, CHENE, sauf="ahb", teinte=c)
        for x in (3.4, 26.8):
            for y in (0.9, 12.3):
                m.b(x, y, 3.5, x + 1.8, y + 1.8, 15.0, CHENE, sauf="a", teinte=(0.95, 0.95, 0.95))


@meuble("tabouret_bar", 1, 1, 1, son="metal", boites=[(3.5, 0, 3.5, 12.5, 14, 12.5)])
def tabouret_bar(m):
    """Tabouret haut : assise ronde en skaï, pied chromé, repose-pieds."""
    x = z = 8
    m.cyl(x, 0, z, 4.3, 0.45, 10, NOIR, r2=4.2, dessus=False)
    c = lambda y, r, n=10: [(x + r * math.cos(2 * math.pi * (i + 0.5) / n), y, z - r * math.sin(2 * math.pi * (i + 0.5) / n)) for i in range(n)]
    m.anneau(c(0.45, 4.2), c(1.3, 0.9), CHROME, tours=2, teinte=(0.92, 0.92, 0.93))
    m.cyl(x, 1.2, z, 0.62, 11.4, 5, CHROME, dessus=False)
    m.anneau(c(4.7, 3.0, 8), c(5.3, 2.9, 8), INOX)
    m.anneau(c(5.3, 2.9, 8), c(5.0, 2.3, 8), INOX)
    m.b(5.4, 4.85, 7.7, 10.6, 5.2, 8.3, INOX, sauf="dgb")
    m.cyl(x, 11.4, z, 3.4, 12.0, 10, NOIR, r2=4.1, dessus=False)
    m.cyl(x, 12.0, z, 4.2, 13.2, 10, SKAI, dessus=False, teinte=BORDEAUX)
    m.cyl(x, 13.2, z, 4.2, 13.7, 10, SKAI, r2=3.7, teinte=BORDEAUX)


@meuble("lit_enfant", 1, 1, 2, boites=[(0.8, 0, -15.5, 15.2, 8, 15.5), (0.8, 8, -15.5, 15.2, 13, -14)])
def lit_enfant(m):
    """Lit d'enfant en bois peint, couette à voiliers défaite, ours sur l'oreiller."""
    B = (0.50, 0.62, 0.68)
    m.b(1.0, 0, -15.4, 15.0, 11.0, -14.2, BOIS_PEINT, sauf="b", teinte=B)               # tête de lit, dessus en pan coupé
    m.q([(1.0, 11.0, -14.2), (15.0, 11.0, -14.2), (12.4, 13.2, -14.2), (3.6, 13.2, -14.2)], BOIS_PEINT, B)
    m.q([(15.0, 11.0, -15.4), (1.0, 11.0, -15.4), (3.6, 13.2, -15.4), (12.4, 13.2, -15.4)], BOIS_PEINT, B)
    m.b(3.4, 13.0, -15.5, 12.6, 13.5, -14.1, BOIS_PEINT, teinte=(0.92, 0.92, 0.88), sauf="b")
    m.b(1.0, 0, 14.2, 15.0, 7.6, 15.4, BOIS_PEINT, sauf="b", teinte=B)                    # pied de lit
    m.b(0.8, 7.6, 14.0, 15.2, 8.2, 15.6, BOIS_PEINT, sauf="b", teinte=(0.92, 0.92, 0.88))
    for x in (1.0, 14.0):
        m.b(x, 2.2, -14.2, x + 1.0, 4.8, 14.2, BOIS_PEINT, sauf="fa", teinte=B)
    m.coussin(2.0, 3.2, -14.2, 14.0, 6.6, 14.2, DRAP, r=0.7, teinte=(0.93, 0.91, 0.84), sauf="fab")
    # couette : rabattue en biais, un pan qui tombe à droite
    m.q([(1.4, 7.4, 13.6), (14.6, 7.4, 13.6), (14.6, 7.7, -4.2), (1.4, 7.4, -1.6)], COUETTE)
    m.q([(1.4, 4.0, 13.4), (1.4, 7.4, 13.6), (1.4, 7.4, -1.6), (1.4, 4.4, -1.2)], COUETTE, (0.86, 0.86, 0.86), tourne=1)
    m.q([(15.3, 2.4, 13.0), (15.3, 1.8, -4.0), (14.6, 7.7, -4.2), (14.6, 7.4, 13.6)], COUETTE, (0.90, 0.90, 0.90), double=True)
    m.q([(1.4, 7.4, -1.6), (14.6, 7.7, -4.2), (14.4, 8.1, -5.6), (1.6, 7.9, -3.2)], DRAP, (0.80, 0.84, 0.86))
    m.q([(1.6, 7.9, -3.2), (14.4, 8.1, -5.6), (14.2, 6.7, -6.4), (1.7, 6.7, -4.2)], DRAP, (0.72, 0.76, 0.78))
    with m.t(pivot=(7, 6.6, -10), ry=8, rx=8):
        m.coussin(3.0, 6.5, -13.2, 12.6, 8.7, -7.4, DRAP, r=1.4, teinte=(0.97, 0.96, 0.92))
    with m.t(x=10.4, y=7.7, z=-9.4, ry=-24, rx=-14, ech=0.92):                        # ourson
        F = (0.88, 0.80, 0.70)
        m.b(-1.3, 0.0, -0.9, 1.3, 2.3, 0.9, OURSON, sauf="b", f=(OURSON, (0.70, 0.64, 0.58)), teinte=F)
        m.b(-1.2, 2.3, -0.9, 1.2, 4.4, 1.1, OURSON, f=(OURSON, (1, 1, 1)), teinte=F, sauf="b")
        for s in (-1, 1):
            m.b(s * 1.3 - 0.45, 4.1, -0.4, s * 1.3 + 0.45, 5.0, 0.2, OURSON, sauf="b", teinte=F)
            m.b(s * 1.0 - 0.5, 0.0, 0.9, s * 1.0 + 0.5, 0.95, 2.5, OURSON, sauf="ba", teinte=F)


@meuble("lit_superpose_bois", 1, 2, 2, boites=[(0.6, 0, -15.5, 15.4, 8, 15.5), (0.6, 18, -15.5, 15.4, 24.5, 15.5), (0.6, 8, -15.5, 2.4, 18, -13.7), (13.6, 8, -15.5, 15.4, 18, -13.7), (0.6, 8, 13.7, 2.4, 18, 15.5), (13.6, 8, 13.7, 15.4, 18, 15.5)])
def lit_superpose_bois(m):
    """Lits superposés en pin : échelle au pied, barrière en haut, couvertures de laine."""
    for x in (0.7, 13.7):
        for z in (-15.4, 13.8):
            m.b(x, 0, z, x + 1.6, 28.6, z + 1.6, PIN, sauf="b")
    for y, coul in ((4.2, (0.42, 0.20, 0.16)), (18.6, (0.22, 0.31, 0.27))):
        for x in (0.95, 14.05):                                      # longs pans
            m.b(x, y, -13.8, x + 1.0, y + 2.6, 13.8, PIN, sauf="fa" + ("b" if y < 10 else ""), teinte=(0.96, 0.96, 0.96))
        for z in (-15.0, 14.2):
            m.b(2.3, y, z, 13.7, y + 2.6, z + 0.8, PIN, sauf="dg" + ("b" if y < 10 else ""), teinte=(0.96, 0.96, 0.96))
        m.b(1.95, y + 0.5, -14.2, 14.05, y + 1.0, 14.2, PIN, sauf="hdgfa", teinte=(0.62, 0.62, 0.62))
        m.coussin(1.95, y + 1.2, -14.2, 14.05, y + 4.0, 14.2, DRAP, r=0.6, teinte=(0.90, 0.88, 0.80), sauf="bfa")
        m.b(1.8, y + 3.0, -6.2, 14.2, y + 4.5, 13.9, TISSU, teinte=coul, sauf="ba")
        m.q([(1.8, y + 3.6, -6.2), (14.2, y + 3.6, -6.2), (14.2, y + 4.5, -6.2), (1.8, y + 4.5, -6.2)][::-1], TISSU, tuple(c * 1.35 for c in coul))
        with m.t(pivot=(8, y + 4, -10.4), ry=4 if y < 10 else -6):
            m.coussin(3.4, y + 3.9, -13.4, 12.8, y + 5.7, -8.6, DRAP, r=1.2, teinte=(0.95, 0.94, 0.90))
    # barrière du haut (deux lisses) et dosserets
    for x in (0.95, 14.25):
        for y in (24.6, 27.0):
            m.b(x, y, -13.8, x + 0.8, y + 1.3, 5.0 if x > 8 else 13.8, PIN, sauf="a" if x > 8 else "fa")
    m.b(14.33, 21.2, 3.85, 14.97, 28.2, 4.95, PIN, sauf="b")
    for z in (-15.0, 14.3):
        for y in (26.6,):
            m.b(2.3, y, z, 13.7, y + 1.3, z + 0.7, PIN, sauf="dg")
    # échelle au pied du lit
    for y in (8.6, 12.0, 15.4):
        m.b(2.3, y, 14.35, 13.7, y + 0.9, 15.25, PIN, sauf="dg", teinte=(0.90, 0.88, 0.86))


@meuble("bureau_chambre", 2, 1, 1, boites=[(1, 0, 2, 31, 11, 15)])
def bureau_chambre(m):
    """Petit bureau en chêne : trois tiroirs, livres, cahier ouvert, pot à crayons, lampe articulée."""
    H = 10.9
    m.b(1, H - 1.1, 2.0, 31, H, 15.0, CHENE)
    m.b(21.5, 1.0, 2.8, 30.2, H - 1.1, 14.2, CHENE, f=TIROIRS, sauf="hb", teinte=(0.92, 0.92, 0.92))
    m.b(22.0, 0, 3.3, 29.7, 1.0, 13.6, CHENE, sauf="hba", teinte=(0.55, 0.55, 0.55))
    m.b(1.8, 0, 2.8, 3.0, H - 1.1, 14.2, CHENE, sauf="hb", teinte=(0.92, 0.92, 0.92))
    m.b(3.0, 3.8, 3.0, 21.5, H - 1.1, 3.8, CHENE, sauf="hdg", teinte=(0.80, 0.80, 0.80))
    # livres debout, deux livres couchés
    m.b(2.4, H, 3.0, 9.4, H + 3.7, 6.2, LIVRES, h=(PAPIER, (0.62, 0.58, 0.48)), d=(SKAI, (0.17, 0.27, 0.34)), g=(SKAI, (0.42, 0.14, 0.11)), sauf="b", f=LIVRES)
    with m.t(pivot=(12, H, 5), ry=14):
        m.b(10.0, H, 3.4, 13.4, H + 0.9, 6.2, SKAI, sauf="b", teinte=(0.17, 0.27, 0.34))
        m.b(10.1, H + 0.9, 3.5, 13.0, H + 1.6, 6.0, SKAI, sauf="b", teinte=(0.55, 0.36, 0.14))
    with m.t(pivot=(12, H, 11), ry=-9):                                               # cahier ouvert
        m.q([(8.6, H + 0.06, 13.2), (12.0, H + 0.22, 13.2), (12.0, H + 0.22, 8.8), (8.6, H + 0.06, 8.8)], PAPIER)
        m.q([(12.0, H + 0.22, 13.2), (15.4, H + 0.06, 13.2), (15.4, H + 0.06, 8.8), (12.0, H + 0.22, 8.8)], PAPIER, (0.95, 0.95, 0.95))
    m.cyl(18.2, H, 5.2, 1.0, H + 2.0, 6, PLAST, teinte=(0.26, 0.30, 0.33), dessus=NOIR)
    for dx, dz, t, c in ((-0.4, 0.2, 9, (0.80, 0.56, 0.16)), (0.35, -0.3, -13, (0.55, 0.16, 0.13))):
        with m.t(x=18.2 + dx, y=H + 1.4, z=5.2 + dz, rz=t, rx=t / 2):
            m.b(-0.17, 0, -0.17, 0.17, 2.0, 0.17, PLAST, sauf="b", teinte=c)
    # lampe articulée
    V = (0.20, 0.36, 0.31)
    m.cyl(27.4, H, 5.4, 1.7, H + 0.55, 8, PLAST, r2=1.45, teinte=V)
    m.tube([(27.4, H + 0.5, 5.4), (28.6, H + 3.4, 5.0), (24.6, H + 4.9, 6.6)], 0.2, CHROME, n=4)
    with m.t(x=24.2, y=H + 4.6, z=6.9, rx=22, rz=16):
        c = lambda y, r: [(r * math.cos(2 * math.pi * (i + 0.5) / 8), y, -r * math.sin(2 * math.pi * (i + 0.5) / 8)) for i in range(8)]
        m.anneau(c(-1.3, 1.75), c(0.55, 0.7), PLAST, teinte=V)
        m.disque(c(0.55, 0.7), PLAST, teinte=V)
        m.anneau(c(-1.3, 1.68), c(0.45, 0.62), PLAST, teinte=(0.80, 0.78, 0.70), dedans=True)


@meuble("lampadaire_salon", 1, 2, 1, son="metal", lumiere=13, boites=[(4.5, 0, 4.5, 11.5, 29, 11.5)])
def lampadaire_salon(m):
    """Lampe sur pied allumée : socle en fonte, mât de laiton, abat-jour de toile."""
    LAIT = (0.86, 0.66, 0.34)
    m.cyl(8, 0, 8, 3.6, 0.8, 10, NOIR, r2=3.3, teinte=(1.6, 1.5, 1.4) and (1, 1, 1))
    m.cyl(8, 0.8, 8, 1.1, 2.0, 6, CHROME, r2=0.5, dessus=False, teinte=LAIT)
    m.cyl(8, 2.0, 8, 0.42, 21.0, 6, CHROME, dessus=False, teinte=LAIT)
    m.cyl(8, 12.4, 8, 0.75, 13.3, 6, CHROME, teinte=LAIT, dessous=True)
    c = lambda y, r: [(8 + r * math.cos(2 * math.pi * i / 12), y, 8 - r * math.sin(2 * math.pi * i / 12)) for i in range(12)]
    m.anneau(c(20.0, 4.9), c(28.0, 3.3), ABAT_JOUR, lum=True, libre=True)
    m.anneau(c(20.0, 4.75), c(28.0, 3.2), ABAT_JOUR, lum=True, dedans=True, libre=True, teinte=(1, 0.97, 0.9))
    m.b(4.9, 26.6, 7.85, 11.1, 26.9, 8.15, CHROME, teinte=LAIT)
    m.cyl(8, 21.0, 8, 0.9, 24.2, 6, PLAST, r2=1.0, lum=True, teinte=(1.0, 0.93, 0.74), libre=True)


@meuble("cadre_mural", 1, 1, 1, appui="mur", boites=[(2, 4, 0, 14, 14, 1.2)], traverse=True)
def cadre_mural(m):
    """Photo de famille sous verre, cadre en noyer, un peu de travers."""
    with m.t(pivot=(8, 12.5, 0), rz=-3.2):
        x0, x1, y0, y1, e = 2.3, 13.7, 4.4, 13.6, 0.85
        m.b(x0, y0, 0.05, x1, y0 + e, 1.0, NOYER, sauf="a", teinte=(1, 1, 1))
        m.b(x0, y1 - e, 0.05, x1, y1, 1.0, NOYER, sauf="a")
        m.b(x0, y0 + e, 0.05, x0 + e, y1 - e, 1.0, NOYER, sauf="ahb")
        m.b(x1 - e, y0 + e, 0.05, x1, y1 - e, 1.0, NOYER, sauf="ahb")
        m.q([(x0 + e, y0 + e, 0.55), (x1 - e, y0 + e, 0.55), (x1 - e, y1 - e, 0.55), (x0 + e, y1 - e, 0.55)], FAMILLE)


@meuble("horloge_murale", 1, 1, 1, appui="mur", son="metal", boites=[(3, 4, 0, 13, 14, 1.6)], traverse=True)
def horloge_murale(m):
    """Horloge ronde arrêtée, cercle de métal noir."""
    n = 16
    c = lambda r, z: [(8 + r * math.cos(2 * math.pi * (i + 0.5) / n), 9 + r * math.sin(2 * math.pi * (i + 0.5) / n), z) for i in range(n)]
    K = (0.30, 0.31, 0.32)
    m.anneau(c(5.0, 0.05), c(5.0, 1.5), PLAST, teinte=K)
    m.anneau(c(5.0, 1.5), c(4.45, 1.5), PLAST, teinte=(0.36, 0.37, 0.38))
    m.anneau(c(4.45, 0.9), c(4.45, 1.5), PLAST, teinte=K, dedans=True)
    m.disque(c(4.45, 0.9), CADRAN)


def _rideau(m, gauche):
    """Rideau de lin épais tiré d'un côté, serré par une embrasse ; tringle sur toute la largeur (elle se raccorde au voisin)."""
    s = (lambda x: x) if gauche else (lambda x: 16 - x)
    C = (0.66, 0.225, 0.185)
    # tringle et anneaux
    m.b(0, 30.0, 2.0, 16, 30.8, 2.8, INOX, sauf="dg", teinte=(0.98, 0.76, 0.42))
    x = s(0.5)
    m.b(x - 0.6, 29.75, 1.75, x + 0.6, 31.05, 3.05, NOYER)
    larg = [(30.2, 9.4), (20.0, 7.0), (12.2, 3.9), (10.8, 3.8), (0.6, 7.2)]       # hauteur, largeur du pan
    n = 8
    pts = []
    for y, l in larg:
        prof = 0.55 + 0.75 * min(1.0, 5.0 / l)
        pts.append([(s(0.7 + l * i / n), y, 2.3 + (prof if i % 2 else -prof) * (0.6 if y > 30 else 1.0)) for i in range(n + 1)])
    for k in range(len(larg) - 1):
        if k == 2:
            continue
        for i in range(n):
            a, b = pts[k + 1], pts[k]
            p = [a[i], a[i + 1], b[i + 1], b[i]] if gauche else [a[i + 1], a[i], b[i], b[i + 1]]
            t = 1.0 if i % 2 == (0 if gauche else 1) else 0.80
            m.q(p, TISSU, tuple(c * t for c in C))
            m.q([p[1], p[0], p[3], p[2]], TISSU, tuple(c * t * 0.82 for c in C))
    # embrasse
    a, b = sorted((s(0.45), s(4.9)))
    m.b(a, 10.7, 0.9, b, 12.3, 3.9, TISSU, teinte=(0.66, 0.49, 0.25))


@meuble("rideau_gauche", 1, 2, 1, appui="mur", son="laine", boites=[(0, 0, 0.6, 9, 31, 4)], traverse=True)
def rideau_gauche(m):
    _rideau(m, True)


@meuble("rideau_droit", 1, 2, 1, appui="mur", son="laine", boites=[(7, 0, 0.6, 16, 31, 4)], traverse=True)
def rideau_droit(m):
    _rideau(m, False)


@meuble("store_venitien", 1, 1, 1, appui="mur", son="metal", boites=[(0, 0, 0.4, 16, 16, 2.8)], traverse=True)
def store_venitien(m):
    """Store vénitien : caisson, lames inclinées ; le bas a lâché d'un côté, deux lames pliées."""
    B, D = (0.79, 0.75, 0.665), (0.53, 0.50, 0.44)                    # soutenu : trop pâle, il disparaissait contre un mur clair
    m.b(0.2, 14.4, 0.6, 15.8, 16.0, 2.7, PLAST, teinte=(0.86, 0.84, 0.77))
    for i in range(12):
        y = 13.6 - i * 0.90
        chute = max(0, i - 6) * 0.58                                  # le côté droit s'est affaissé
        plie = {4: (6.0, -1.0), 7: (10.5, -1.3)}.get(i)
        xs = [0.4, plie[0], 15.6] if plie else [0.4, 15.6]
        ys = [y, y - chute * plie[0] / 16 + plie[1], y - chute] if plie else [y, y - chute]
        for (xa, xb), (ya, yb) in zip(zip(xs, xs[1:]), zip(ys, ys[1:])):
            p = [(xa, ya - 0.47, 2.3), (xb, yb - 0.47, 2.3), (xb, yb + 0.47, 1.05), (xa, ya + 0.47, 1.05)]
            m.q(p, PLAST, B, libre=True)
            m.q([p[1], p[0], p[3], p[2]], PLAST, D, libre=True)
    for x, b in ((3.2, 2.6), (12.8, 0.6)):
        m.b(x - 0.11, b, 1.6, x + 0.11, 14.4, 1.82, PLAST, teinte=(0.78, 0.74, 0.62), sauf="h")
    with m.t(pivot=(0.4, 3.0, 1.6), rz=-9.6):
        m.b(0.4, 2.6, 1.1, 15.6, 3.2, 2.3, PLAST, teinte=(0.86, 0.84, 0.77))


@meuble("tapis_salon", 2, 1, 3, son="laine", boites=[(0.8, 0, -31, 31.2, 0.7, 15)], traverse=True)
def tapis_salon(m):
    """Tapis tissé à plat, un coin replié."""
    x0, x1, z0, z1, y = 1.0, 31.0, -30.6, 14.6, 0.45
    c = 5.6                                                          # coin avant droit replié
    U = lambda x, z: TAPIS.abs((x - x0) / (x1 - x0), (z - z0) / (z1 - z0))
    def pan(p):
        m.q([(a, y, b) for a, b in p], TAPIS, uv=[U(*q) for q in p])
    pan([(x0, z1), (x1 - c, z1), (x1 - c, z0), (x0, z0)])
    pan([(x1 - c, z1), (x1, z1 - c), (x1, z0), (x1 - c, z0)])
    dos = (0.60, 0.50, 0.40)
    m.q([(x1 - c, y + 0.02, z1), (x1, y + 0.02, z1 - c), (x1 - c + 0.6, y + 0.75, z1 - c - 0.2), (x1 - c + 0.2, y + 0.75, z1 - c + 0.4)], TISSU, dos)
    m.b(x0, 0, z0, x1 - c, y, z1, TISSU, sauf="hbd", teinte=(0.42, 0.20, 0.16))
    m.b(x1 - c, 0, z0, x1, y, z1 - c, TISSU, sauf="hbgf", teinte=(0.42, 0.20, 0.16))
    # franges aux deux bouts
    for za, zb, s in ((z1, z1 + 1.1, 1), (z0 - 1.1, z0, -1)):
        xb = x1 - c if s > 0 else x1
        m.q([(x0 + 0.1, 0.12, zb), (xb - 0.1, 0.12, zb), (xb - 0.1, 0.30, za), (x0 + 0.1, 0.30, za)], TISSU, (0.74, 0.66, 0.50))


def _pot(m, x=8.0, z=8.0, h=6.2, terre=True, teinte=(1, 1, 1)):
    m.cyl(x, 0, z, 2.7, h - 1.4, 8, TERRACUITE, r2=3.6, dessus=False, teinte=teinte)
    m.cyl(x, h - 1.4, z, 4.0, h, 8, TERRACUITE, dessus=False, dessous=True, teinte=teinte)
    c = lambda y, r: [(x + r * math.cos(2 * math.pi * (i + 0.5) / 8), y, z - r * math.sin(2 * math.pi * (i + 0.5) / 8)) for i in range(8)]
    m.anneau(c(h, 4.0), c(h, 3.4), TERRACUITE, teinte=teinte)
    if terre:
        m.anneau(c(h - 0.8, 3.4), c(h, 3.4), TERRACUITE, dedans=True, teinte=teinte)
        m.disque(c(h - 0.8, 3.4), TERRE)


def _feuilles(m, l, tex, x=8.0, y=5.6, z=8.0):
    """l : (azimut, longueur, montée, retombée, largeur, teinte) ; chaque feuille en deux parties, visible des deux côtés."""
    for az, lg, mont, ret, larg, t in l:
        a = math.radians(az)
        d, c = np.array([math.sin(a), 0, math.cos(a)]), np.array([math.cos(a), 0, -math.sin(a)])
        p0 = np.array([x, y, z]) + d * 0.5
        p1 = p0 + d * lg * 0.50 + np.array([0, mont, 0])
        p2 = p0 + d * lg + np.array([0, mont - ret, 0])
        w0, w1, w2 = c * larg * 0.55, c * larg * 0.62, c * larg * 0.45
        ab = tex.abs
        for q, uv, k in (([p0 - w0, p0 + w0, p1 + w1, p1 - w1], [ab(0, 1), ab(1, 1), ab(1, 0.5), ab(0, 0.5)], 0.80), ([p1 - w1, p1 + w1, p2 + w2, p2 - w2], [ab(0, 0.5), ab(1, 0.5), ab(1, 0), ab(0, 0)], 1.0)):
            m.q(q, tex, tuple(v * k for v in t), uv=uv, double=True, libre=True)


@meuble("plante_pot", 1, 1, 1, rendu="cutout_mipped", son="terre", boites=[(4, 0, 4, 12, 6.2, 12), (3, 6.2, 3, 13, 15, 13)])
def plante_pot(m):
    """Plante verte en pot de terre cuite, grandes feuilles arquées."""
    _pot(m)
    m.tube([(8, 5.4, 8), (8.2, 11.6, 7.9)], 0.28, NOYER, n=4, teinte=(0.85, 1.0, 0.65))
    j, k = (1, 1, 1), (0.86, 0.95, 0.86)
    _feuilles(m, [(10, 6.6, 4.6, 3.0, 3.6, j), (82, 6.4, 4.2, 3.4, 3.4, k), (155, 6.2, 4.8, 2.8, 3.4, k), (228, 6.6, 4.3, 3.2, 3.6, j), (300, 6.4, 4.8, 2.8, 3.5, j)], FEUILLE, y=6.6)
    _feuilles(m, [(48, 5.4, 6.2, 1.6, 3.2, j), (190, 5.2, 6.0, 1.8, 3.1, k), (268, 5.0, 6.5, 1.2, 3.0, j), (335, 4.2, 6.6, 0.6, 2.8, (1.0, 1.0, 0.85))], FEUILLE, y=8.4)


@meuble("plante_morte", 1, 1, 1, rendu="cutout_mipped", son="terre", boites=[(4, 0, 4, 12, 6.2, 12), (4, 6.2, 4, 12, 12, 12)])
def plante_morte(m):
    """La même, morte depuis longtemps : feuilles brunes qui pendent, deux par terre."""
    _pot(m, teinte=(0.90, 0.88, 0.86))
    m.tube([(8, 5.4, 8), (7.6, 9.0, 8.2), (8.4, 13.4, 7.7)], 0.24, NOYER, n=4, teinte=(1, 0.95, 0.85))
    j, k = (1, 1, 1), (0.82, 0.80, 0.78)
    _feuilles(m, [(25, 4.6, 1.6, 5.6, 2.9, j), (118, 4.4, 1.2, 6.0, 2.7, k), (205, 4.8, 1.8, 5.2, 2.9, j), (290, 4.4, 1.4, 6.0, 2.7, k)], FEUILLE_SECHE, y=9.6)
    _feuilles(m, [(70, 3.4, 1.8, 3.4, 2.4, k), (250, 3.4, 1.6, 3.6, 2.4, j)], FEUILLE_SECHE, x=8.4, y=12.4, z=7.7)
    for x, z, r in ((3.2, 12.6, 30), (12.8, 11.6, 200)):
        with m.t(x=x, y=0.25, z=z, ry=r):
            m.q([(-1.2, 0, 2.2), (1.2, 0, 2.2), (1.2, 0.35, -2.2), (-1.2, 0.35, -2.2)], FEUILLE_SECHE, (0.9, 0.86, 0.82), libre=True)


@meuble("plante_renversee", 1, 1, 1, rendu="cutout_mipped", son="terre", boites=[(1, 0, 3, 15, 5, 13)])
def plante_renversee(m):
    """Pot tombé et cassé, terre répandue, plante couchée."""
    m.q([(1.0, 0.10, 15.2), (15.4, 0.10, 15.2), (15.4, 0.10, 2.6), (1.0, 0.10, 2.6)], TAS, libre=True)
    with m.t(x=4.6, y=3.35, z=7.4, rz=-84, ry=-24):
        c = lambda y, r: [(r * math.cos(2 * math.pi * (i + 0.5) / 8), y, -r * math.sin(2 * math.pi * (i + 0.5) / 8)) for i in range(8)]
        ext, inte = (c(-3.6, 2.5), c(1.6, 3.4)), (c(-3.4, 2.2), c(1.6, 3.0))
        for i in range(8):                                            # il manque deux morceaux
            if i in (4, 5):
                continue
            k = (i + 1) % 8
            m.q([ext[0][i], ext[0][k], ext[1][k], ext[1][i]], TERRACUITE)
            m.q([inte[0][k], inte[0][i], inte[1][i], inte[1][k]], TERRACUITE, (0.75, 0.75, 0.75))
            m.q([ext[1][i], ext[1][k], inte[1][k], inte[1][i]], TERRACUITE)
        m.disque(c(-3.6, 2.5), TERRACUITE, dessous=True)
    m.cyl(8.0, 0.0, 9.4, 3.1, 1.7, 7, TERRE, r2=1.4)                             # motte
    m.cyl(5.4, 0.6, 8.2, 2.2, 2.2, 6, TERRE, r2=1.2)
    for x, z, r, ry, e in ((3.4, 13.4, 24, 40, 1.0), (12.4, 4.6, -18, 110, 0.8), (1.9, 4.6, 14, 200, 0.7)):          # tessons
        with m.t(x=x, y=0.1, z=z, ry=ry, rx=r, ech=e):
            m.b(-1.3, 0, -0.9, 1.2, 0.45, 1.0, TERRACUITE, sauf="b")
    m.tube([(7.0, 1.6, 8.9), (11.4, 1.9, 8.2)], 0.26, NOYER, n=4, teinte=(0.9, 1.0, 0.7))
    j, k = (0.88, 0.86, 0.60), (0.74, 0.74, 0.55)
    _feuilles(m, [(70, 5.2, 2.2, 3.4, 3.0, j), (110, 5.4, 1.4, 2.7, 3.0, k), (25, 4.6, 2.0, 3.2, 2.8, k), (150, 4.4, 2.4, 3.4, 2.8, j)], FEUILLE, x=9.6, y=1.7, z=8.4)
