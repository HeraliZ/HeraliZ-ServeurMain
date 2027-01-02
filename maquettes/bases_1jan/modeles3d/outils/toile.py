"""Peindre une matière : photos CC0 (ambientCG) pour le grain et le relief, nos couleurs, relief et creux cuits avec une lumière venant du haut à gauche, usure logique.
Unité : le bloc ; x vers la droite, y vers le bas. 64 points par bloc, peints au double puis réduits. Tout ce qui se répète se raccorde à gauche et à droite.
Dossier des photos : variable MATIERES (un sous-dossier par matière), rempli par telecharger.py ; elles ne vont jamais dans le dépôt."""
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

MAT = Path(os.environ.get("MATIERES", "matieres"))
POLICE = Path(__file__).resolve().parents[4] / "modules/noyau/src/client/resources/assets/heraliz_noyau/font/dmsans_bold.ttf"
D, SS = 64, 2
LUM = np.array([-0.42, 0.62, 0.66])
LUM /= np.linalg.norm(LUM)
_ph = {}


def hexa(c):
    return np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)]) / 255 if isinstance(c, str) else np.asarray(c, float)


def lisse(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mel(a, b, k):
    k = np.asarray(k, float)
    return a * (1 - k[..., None]) + b * k[..., None]


def photo(nom):
    if nom not in _ph:
        o = {}
        for k, m in (("c", "Color"), ("n", "NormalGL"), ("o", "AmbientOcclusion")):
            f = next(iter(sorted((MAT / nom).glob("*%s.jpg" % m))), None)
            if f is not None:
                o[k] = np.asarray(Image.open(f).convert("RGB" if k in "cn" else "L"), np.float32) / 255
        _ph[nom] = [o]
    return _ph[nom]


def _niveau(nom, k):
    l = photo(nom)
    while len(l) <= k:
        l.append({q: a.reshape(a.shape[0] // 2, 2, a.shape[1] // 2, 2, -1).mean((1, 3)).squeeze() for q, a in l[-1].items()})
    return l[k]


def _bil(a, u, v):
    h, w = a.shape[:2]
    x, y = u * w - .5, v * h - .5
    i, j = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - i, y - j
    if a.ndim == 3:
        fx, fy = fx[..., None], fy[..., None]
    i0, i1, j0, j1 = i % w, (i + 1) % w, j % h, (j + 1) % h
    return (a[j0, i0] * (1 - fx) + a[j0, i1] * fx) * (1 - fy) + (a[j1, i0] * (1 - fx) + a[j1, i1] * fx) * fy


def flou(a, r):
    """Moyenne glissante (r points), raccordée à gauche et à droite."""
    for ax, m in ((0, "edge"), (1, "wrap")):
        p = [(0, 0)] * a.ndim
        p[ax] = (r, r)
        q = np.pad(a, p, mode=m)
        c = np.cumsum(np.concatenate([np.zeros_like(q.take([0], ax)), q], ax), ax)
        n = a.shape[ax]
        a = (c.take(range(2 * r + 1, 2 * r + 1 + n), ax) - c.take(range(0, n), ax)) / (2 * r + 1)
    return a


class Toile:
    def __init__(self, l, h, coul="#808080", d=D):
        self.l, self.h_, self.d = l, h, d * SS
        W, H = int(round(l * d)) * SS, int(round(h * d)) * SS
        self.y, self.x = ((np.mgrid[0:H, 0:W] + .5) / self.d)
        self.c = np.ones((H, W, 3)) * hexa(coul)
        self.r = np.zeros((H, W))                                       # relief, en points
        self.a = np.ones((H, W))
        self.ombre = np.ones((H, W))
        self.brille = np.zeros((H, W))

    # ------------------------------------------------ bruit qui se raccorde en largeur
    def bruit(self, f, g=1, octaves=4, fy=None, p=.55):
        """Nuage doux 0..1 ; f : taches par bloc."""
        out, s, amp = 0, 0, 1.0
        al = np.random.default_rng(g)
        for o in range(octaves):
            nx, ny = max(1, int(round(f * self.l * 2 ** o))), max(1, int(round((fy or f) * self.h_ * 2 ** o)) + 2)
            t = al.random((ny + 2, nx))
            u, v = self.x / self.l * nx, self.y / self.h_ * (ny - 1)
            i, j = np.floor(u).astype(int), np.floor(v).astype(int)
            a, b = u - i, v - j
            a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
            i0, i1 = i % nx, (i + 1) % nx
            out = out + amp * ((t[j, i0] * (1 - a) + t[j, i1] * a) * (1 - b) + (t[j + 1, i0] * (1 - a) + t[j + 1, i1] * a) * b)
            s += amp
            amp *= p
        return np.clip((out / s - .5) * 1.7 + .5, 0, 1)

    # ------------------------------------------------ matière
    def matiere(self, nom, teinte=None, taille=1.0, contraste=1.0, vrai=.2, relief=.8, creux=.6, couche=False, dec=(0, 0), masque=None, clair=1.0):
        """Photo entière sur « taille » blocs. teinte : notre couleur (None : celle de la photo) ; vrai : part des écarts de couleur gardée ; couche : photo tournée d'un quart."""
        u, v = (self.y, self.x) if couche else (self.x, self.y)
        u, v = u / taille + dec[0], v / taille + dec[1]
        if nom.startswith("Corrugated"):                                 # son relief fait des rayures verticales : on n'en garde que le grain
            relief = creux = 0
        m = _niveau(nom, max(0, int(np.floor(np.log2(max(1, photo(nom)[0]["c"].shape[0] / taille / self.d)) + .3))))
        c, moy = _bil(m["c"], u, v), photo(nom)[0]["c"].mean((0, 1))
        g = c.mean(-1) / moy.mean()
        det = np.clip(g[..., None] * (1 - vrai) + c / moy * vrai, .05, 3) ** contraste
        q = (moy if teinte is None else hexa(teinte)) * clair * det
        if "n" in m and relief:
            n = _bil(m["n"], u, v) * 2 - 1
            if couche:
                n = np.stack([-n[..., 1], -n[..., 0], n[..., 2]], -1)
            q = q * np.clip(1 + relief * (n @ LUM - LUM[2]), .4, 1.7)[..., None]
        if "o" in m and creux:
            q = q * (1 - creux * (1 - _bil(m["o"], u, v)))[..., None]
        self.c = q if masque is None else mel(self.c, q, masque)
        return self

    # ------------------------------------------------ formes : distance signée, négative dedans
    def rect(self, x0, y0, x1, y1, r=0.0):
        dx = np.abs(self.x - (x0 + x1) / 2) - (x1 - x0) / 2 + r
        dy = np.abs(self.y - (y0 + y1) / 2) - (y1 - y0) / 2 + r
        return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r

    def disque(self, x, y, r):
        return np.hypot(self.x - x, self.y - y) - r

    def trait(self, x0, y0, x1, y1, e):
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((self.x - x0) * dx + (self.y - y0) * dy) / (dx * dx + dy * dy + 1e-12), 0, 1)
        return np.hypot(self.x - x0 - t * dx, self.y - y0 - t * dy) - e / 2

    def dans(self, d, doux=.5):
        return lisse(doux / self.d * 2, -doux / self.d * 2, d)

    def poser(self, d, coul=None, force=1.0, haut=0.0, rond=0.0, portee=0.0):
        """Peint la forme ; haut : relief en points (négatif : creux), rond : largeur du bord arrondi (blocs) ; portee : ombre portée en dessous."""
        if portee:
            k = np.roll(np.roll(self.dans(d, 2.5), int(portee * self.d), 0), int(portee * self.d * .5), 1) * (d > 0)
            self.ombre *= 1 - .5 * k
        k = self.dans(d) * force
        if coul is not None:
            self.c = mel(self.c, hexa(coul), k)
        if haut:
            self.r += haut * (lisse(0, -max(rond, 1e-3), d) if rond else self.dans(d))
        return self

    def joint(self, d, larg=.014, force=.75):
        """Joint ou pli : trait sombre, filet clair dessous."""
        self.ombre *= 1 - force * np.exp(-(np.abs(d) / larg) ** 2)
        self.r += -1.1 * np.exp(-(d / larg) ** 2)
        return self

    def rivet(self, x, y, r=.017, coul=None):
        d = self.disque(x, y, r)
        self.ombre *= 1 - .45 * np.exp(-np.maximum(self.disque(x + r * .5, y + r * .8, r), 0) / (r * .6)) * (d > 0)
        self.r += 2.2 * np.sqrt(np.clip(1 - ((d + r) / r) ** 2, 0, 1))
        if coul:
            self.c = mel(self.c, hexa(coul), self.dans(d) * .8)
        return self

    def rivets(self, x0, y0, x1, y1, pas=.16, **k):
        n = max(1, int(round(np.hypot(x1 - x0, y1 - y0) / pas)))
        for i in range(n):
            t = (i + .5) / n
            self.rivet(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, **k)
        return self

    # ------------------------------------------------ usure
    def ecailler(self, d, g=1, force=.5, large=.06, nu="#6d4a33", clair="#b9b6a8", f=7):
        """Peinture partie le long d'une arête (d : distance à l'arête) : liseré d'apprêt, métal ou bois dessous."""
        q = .6 * self.bruit(f, g, 4) + .4 * self.bruit(f * 4, g + 1, 2)
        s = q - (1.02 - force * np.exp(-np.maximum(np.abs(d), 0) / large))
        av = self.c
        self.c = mel(av, hexa(clair), lisse(-.035, 0, s) * .8)
        self.c = mel(self.c, hexa(nu) * (.75 + .5 * self.bruit(26, g + 2, 2))[..., None], lisse(.0, .03, s))
        self.r -= 1.0 * lisse(0, .03, s)
        return s

    def coulure(self, x, y, long=.5, larg=.02, coul="#6e4526", force=.6, g=1):
        """Traînée qui descend d'un boulon, d'un joint ou d'un coin."""
        dx = (self.x - x + self.l / 2) % self.l - self.l / 2
        w = larg * (1 + .8 * np.clip((self.y - y) / long, 0, 1))
        k = np.exp(-((dx - .006 * np.sin((self.y - y) * 21 + x * 9)) / w) ** 2) * (self.y > y) * lisse(y + long, y + long * .15, self.y)
        self.c = mel(self.c, hexa(coul), np.clip(force * k * (.5 + .8 * self.bruit(14, g, 3, 1.5)), 0, .9))
        return self

    def sale(self, y0, y1, coul="#5b4a33", force=.7, g=1, f=3.0):
        """Saleté qui monte du bas (y1) vers y0, en langues irrégulières."""
        q = self.bruit(f, g, 5)
        k = lisse(0, .35, (self.y - y0) / (y1 - y0) + (q - .55) * .9)
        k = k * lisse(y0, y0 + (y1 - y0) * .5, self.y)
        self.c = mel(self.c, hexa(coul) * (.75 + .5 * self.bruit(18, g + 5, 3))[..., None], force * k)
        return self

    def voile(self, coul="#4d4231", force=.3, g=1, f=1.2, seuil=.5):
        self.c = mel(self.c, hexa(coul), force * lisse(seuil, seuil + .4, self.bruit(f, g, 5)))
        return self

    def varier(self, force=.12, g=1, f=.8):
        self.c = self.c * (1 - force + 2 * force * self.bruit(f, g, 3))[..., None]
        return self

    def rayures(self, n=8, g=1, coul="#cfc8b4", force=.5, long=.3):
        al = np.random.default_rng(g)
        for _ in range(n):
            x, y, t, l = al.uniform(0, self.l), al.uniform(0, self.h_), al.normal(0, .5), al.uniform(.3, 1) * long
            self.poser(self.trait(x, y, x + l * np.cos(t), y + l * np.sin(t), .007), coul, force * al.uniform(.4, 1))
        return self

    def texte(self, t, x, y, h, coul="#22201c", force=.9, use=.4, g=1, centre=True):
        """Pochoir, usé ; h : hauteur des lettres en blocs."""
        im = Image.new("L", self.a.shape[::-1], 0)
        f = ImageFont.truetype(str(POLICE), int(h * self.d * 1.38))
        l = f.getlength(t) / self.d
        ImageDraw.Draw(im).text(((x - (l / 2 if centre else 0)) * self.d, y * self.d), t, fill=255, font=f, anchor="ls")
        k = np.asarray(im, float) / 255
        self.c = mel(self.c, hexa(coul), k * force * lisse(use - .15, use + .1, self.bruit(9, g, 4) + .25))
        return self

    # ------------------------------------------------ sortie
    def cuire(self, relief=1.0, contraste=1.0, sature=1.0):
        gy, gx = np.gradient(self.r)
        gx = (np.roll(self.r, -1, 1) - np.roll(self.r, 1, 1)) / 2
        k = np.clip(1 + relief * .55 * (gy * LUM[1] - gx * LUM[0]), .35, 1.75)
        c = self.c * (k * self.ombre)[..., None]
        if contraste != 1 or sature != 1:
            l = c.mean(-1, keepdims=True)
            m = c[self.a > .5].mean() if (self.a > .5).any() else .5
            c = (l + (c - l) * sature - m) * contraste + m
        c = np.clip(c, 0, 1)
        H, W = self.a.shape
        al = self.a.reshape(H // SS, SS, W // SS, SS).mean((1, 3))
        w = np.maximum(self.a, 1e-4)[..., None]
        c = (c * w).reshape(H // SS, SS, W // SS, SS, 3).sum((1, 3)) / w.reshape(H // SS, SS, W // SS, SS, 1).sum((1, 3))
        return np.dstack([c, al])
