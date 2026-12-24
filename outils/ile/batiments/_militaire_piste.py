"""Sols d'aérodrome : piste, voies de circulation, aire de stationnement, chiffres de seuil, balises, manche à air, clôture. Tout se peint dans un grand Volume « sol »
(y = 0 : le dernier bloc plein du terrain), que l'assembleur reçoit en points (villes/aerodrome.py) ; marche aussi dans un petit Volume pour un morceau de piste."""
import math

import numpy as np
from scipy import ndimage as nd

from _militaire import *  # noqa: F401,F403
from _militaire import B, Volume, avec, coin

ASPHALTE, BLANC, JAUNE, DALLE = "black_wool", "d:marquage_blanc", "d:marquage_jaune", "d:beton_piste"
CHIFFRES = {"0": ("01110", "11011", "11011", "11011", "11011", "11011", "11011", "11011", "01110"), "1": ("00110", "01110", "11110", "00110", "00110", "00110", "00110", "00110", "11111"),
            "2": ("01110", "11011", "00011", "00011", "00110", "01100", "11000", "11000", "11111"), "3": ("11110", "00011", "00011", "00011", "01110", "00011", "00011", "00011", "11110"),
            "7": ("11111", "00011", "00011", "00110", "00110", "01100", "01100", "01100", "01100"), "9": ("01110", "11011", "11011", "11011", "01111", "00011", "00011", "11011", "01110")}


class Terrain:
    """Toile : masques et matières sur un rectangle du monde (x0, z0) - (x1, z1)."""

    def __init__(self, x0, z0, x1, z1):
        self.x0, self.z0, self.x1, self.z1 = x0, z0, x1, z1
        self.forme = (z1 - z0 + 1, x1 - x0 + 1)
        self.zz, self.xx = np.mgrid[z0:z1 + 1, x0:x1 + 1]
        self.m = np.zeros(self.forme, np.uint16)

    def rect(self, x0, z0, x1, z1):
        return (self.xx >= x0) & (self.xx <= x1) & (self.zz >= z0) & (self.zz <= z1)

    def ruban(self, pts, l):
        """Cases à moins de l/2 d'une ligne brisée."""
        d = np.full(self.forme, 1e9)
        for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
            ux, uz = bx - ax, bz - az
            t = np.clip(((self.xx - ax) * ux + (self.zz - az) * uz) / max(ux * ux + uz * uz, 1e-9), 0, 1)
            d = np.minimum(d, np.hypot(self.xx - ax - t * ux, self.zz - az - t * uz))
        return d <= l / 2.0

    def conges(self, m, r):
        """Angles rentrants adoucis (fermeture par un disque)."""
        k = np.hypot(*np.mgrid[-r:r + 1, -r:r + 1]) <= r + 0.3
        g = np.pad(m, r)
        return nd.binary_erosion(nd.binary_dilation(g, k), k)[r:-r, r:-r] | m

    def peindre(self, m, e, part=1.0, alea=None, taille=3.0):
        if part < 1:
            g = nd.gaussian_filter(alea.normal(size=self.forme), taille)
            m = m & (g < np.quantile(g[m], part)) if m.any() else m
        self.m[m] = B.ID(e)


def catmull(pts, pas=4.0):
    """Points serrés d'une courbe douce qui passe par pts."""
    p = np.array([pts[0]] + list(pts) + [pts[-1]], float)
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        n = max(2, int(np.hypot(*(c - b)) / pas))
        for t in np.arange(n) / n:
            out.append(0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [[round(float(q[0]), 1), round(float(q[1]), 1)] for q in out + [p[-2]]]


def chiffre(t, c, x, z, sens, e=BLANC, k=1):
    """Peint un chiffre de 5 x 9 (fois k) ; sens : direction du haut du chiffre (« east » : lu par un pilote qui roule vers l'est)."""
    g = np.array([[int(q) for q in l] for l in CHIFFRES[c]])
    g = np.kron(g, np.ones((k, k), int))
    H, L = g.shape
    for i in range(H):
        for j in range(L):
            if g[i, j]:
                a, b = H - 1 - i, j                                 # a : vers le haut du chiffre, b : vers la droite
                p = {"east": (x + a, z + b), "west": (x - a, z - b), "north": (x + b, z - a), "south": (x - b, z + a)}[sens]
                if t.x0 <= p[0] <= t.x1 and t.z0 <= p[1] <= t.z1:
                    t.m[p[1] - t.z0, p[0] - t.x0] = B.ID(e)


def piste(t, xa, xb, zc, large, gauche="09", droite="27", alea=None, usure=0.06):
    """Piste est-ouest de xa à xb, axe zc (entre deux blocs), avec touches de piano, chiffres, axe, bords, zones de toucher, prolongements d'arrêt."""
    r = large // 2
    corps = t.rect(xa, zc - r, xb, zc + r - 1)
    t.peindre(corps, ASPHALTE)
    bouts = t.rect(xa - 14, zc - r, xa - 1, zc + r - 1) | t.rect(xb + 1, zc - r, xb + 14, zc + r - 1)
    t.peindre(bouts, ASPHALTE)
    if alea is not None:
        t.peindre(corps | bouts, "d:bitume_fissure", usure, alea, 2.5)
    # chevrons jaunes d'arrêt
    ab = np.abs(t.zz + 0.5 - zc)
    for s, x in ((1, xa - 14), (-1, xb + 14)):                       # pointe vers la piste
        a = (t.xx - x) * s
        t.peindre(bouts & (a >= 0) & (a < 14) & ((a + ab * 0.9 + 3) % 9 < 1.5), JAUNE)
    # bords
    t.peindre(t.rect(xa, zc - r + 1, xb, zc - r + 1) | t.rect(xa, zc + r - 2, xb, zc + r - 2), BLANC)
    for s, x in ((1, xa), (-1, xb)):
        a = (t.xx - x) * s                                           # distance depuis le seuil
        t.peindre(corps & (a >= 2) & (a <= 3) & (ab < r - 2), BLANC)
        t.peindre(corps & (a >= 6) & (a <= 18) & (ab > 1.5) & (ab < r - 3) & ((ab - 1.5) % 3 < 2), BLANC)     # touches de piano
        t.peindre(corps & (a >= 62) & (a <= 78) & (ab > 4) & (ab < 9), BLANC)                                   # point de visée
        for q in (42, 96, 122):
            t.peindre(corps & (a >= q) & (a <= q + 9) & (ab > 4) & (ab < 9) & ((ab - 4) % 2 < 1), BLANC)
    chiffre(t, gauche[0], xa + 23, zc - 6, "east")
    chiffre(t, gauche[1], xa + 23, zc + 1, "east")
    chiffre(t, droite[0], xb - 23, zc + 5, "west")
    chiffre(t, droite[1], xb - 23, zc - 2, "west")
    # axe
    t.peindre(corps & (ab < 1) & (t.xx > xa + 38) & (t.xx < xb - 38) & ((t.xx - xa) % 20 < 12), BLANC)
    # traces de pneus
    if alea is not None:
        for s, x in ((1, xa), (-1, xb)):
            a = (t.xx - x) * s
            t.peindre(corps & (a > 40) & (a < 150) & (ab > 1.2) & (ab < 4) & (t.m == B.ID(ASPHALTE)), "polished_blackstone", 0.10, alea, 2.0)
    return corps | bouts


def balises(v, t, xa, xb, zc, large, pas=20):
    """Feux encastrés des deux bords de la piste (blocs pleins, au ras du sol)."""
    r = large // 2
    for x in range(xa, xb + 1, pas):
        for z in (zc - r, zc + r - 1):
            v.pose(x - t.x0, 0, z - t.z0, "sea_lantern")


def manche_a_air(v, x, y, z, vers="east"):
    """Manche à air : mât de 7, manche orange et blanche de 4 blocs, immobile."""
    v.pose(x, y, z, "d:beton_banche")
    v.boite(x, y + 1, z, x, y + 6, z, "u:lampadaire_mat")
    dx, dz = VEC[vers]
    for k in range(1, 5):
        v.pose(x + dx * k, y + 6, z + dz * k, "d:panneau_polaire_orange" if k % 2 else "d:panneau_polaire_blanc")
    v.pose(x, y + 7, z, "d:lampe_rouge_fixe[facing=up]")


def cloture(v, pts, y=1, trous=(), haut=1, e="d:grillage_haut"):
    """Clôture le long d'une ligne brisée (cases voisines par les côtés, jamais par un coin) ; trous : numéros de cases laissées ouvertes (de, à)."""
    cases = []
    for (ax, az), (bx, bz) in zip(pts[:-1], pts[1:]):
        n = int(max(abs(bx - ax), abs(bz - az)))
        for i in range(n):
            q = (round(ax + (bx - ax) * i / n), round(az + (bz - az) * i / n))
            if cases and q != cases[-1]:
                if q[0] != cases[-1][0] and q[1] != cases[-1][1]:
                    cases.append((q[0], cases[-1][1]))
                cases.append(q)
            elif not cases:
                cases.append(q)
    for i, (x, z) in enumerate(cases):
        if any(a <= i <= b for a, b in trous):
            continue
        for k in range(haut):
            if v.dedans(x, y + k, z) and v.libre(x, y + k, z):
                v.pose(x, y + k, z, e if k == haut - 1 else "d:grillage")
    return cases


def vers_points(v, x0, y0, z0):
    """Blocs posés d'un Volume (coin nord-ouest en x0, z0 ; y = 0 à la hauteur y0 du monde) -> (points [n, 4], butin)."""
    v.raccords()
    y, z, x = np.nonzero(v.a)
    p = np.stack([x + x0, y - v.cave + y0, z + z0, v.a[y, z, x]], 1).astype(np.int64)
    return p, [[a + x0, b + y0, c + z0, n] for a, b, c, n in v.loot]
