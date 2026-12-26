"""Matières du cargo : deux images (dehors, dedans) rangées en carreaux, faites de photos libres (CC0 : ambientCG) repeintes, rouillées et mises en relief.
  python matieres.py <dossier des photos> <dossier de sortie>      ->  dehors.png, dedans.png, carreaux.json
Chaque carreau : [image, x, y, largeur, hauteur en points, largeur, hauteur en blocs]. 8 points de marge autour (bords prolongés) : pas de couture au loin."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

PHOTOS, SORTIE = Path(sys.argv[1]) if len(sys.argv) > 1 else None, Path(sys.argv[2]) if len(sys.argv) > 2 else None
MARGE, COTE = 8, 2048
ECH = 2                                       # finesse : 1 = 64 points par bloc, 2 = 128
_cache = {}


def photo(nom, suf="Color"):
    k = nom, suf
    if k not in _cache:
        f = next((PHOTOS / nom).glob("*_" + suf + ".jpg"))
        _cache[k] = np.asarray(Image.open(f).convert("RGB"), np.float32) / 255
    return _cache[k]


def flou(a, r):
    """Flou carré répété (le carreau se répète : bords enroulés)."""
    r = int(max(1, r))
    for _ in range(3):
        for ax in (0, 1):
            c = np.cumsum(np.concatenate([np.take(a, range(-r - 1, 0), ax), a, np.take(a, range(0, r), ax)], ax), ax)
            n = a.shape[ax]
            a = (np.take(c, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, range(0, n), ax)) / (2 * r + 1)
    return a


class Toile:
    """Un carreau en cours : couleur, relief (en points), rouille, brillance ; tout est peint 2 fois plus grand puis réduit."""

    def __init__(self, l, h, ppb=64, graine=0):
        ppb = min(160, ppb * ECH)
        self.l, self.h, self.ppb = l, h, ppb
        self.w, self.t = round(l * ppb), round(h * ppb)
        self.k = 2
        self.W, self.T = self.w * 2, self.t * 2
        self.c = np.ones((self.T, self.W, 3), np.float32) * .6
        self.z = np.zeros((self.T, self.W), np.float32)
        self.a = np.ones((self.T, self.W), np.float32)
        self.q = np.ones((self.T, self.W), np.float32) * .45     # rugosité
        self.m = np.zeros((self.T, self.W), np.float32)          # métal nu
        self.peint = False
        self.r = np.random.default_rng(graine)

    def p(self, b):
        return b * self.ppb * self.k

    def prendre(self, nom, blocs, suf="Color", tourne=False):
        """Morceau de photo de « blocs » blocs de côté pour l'image entière, pris au hasard, à l'échelle du carreau."""
        im = photo(nom, suf)
        n = im.shape[1]
        e = n / (blocs * self.ppb * self.k)
        self.coin = getattr(self, "fixe", None) or (self.r.random(), self.r.random())
        ox, oy = int(self.coin[0] * n), int(self.coin[1] * im.shape[0])
        X = ((np.arange(self.W) * e + ox) % n).astype(np.float32)
        Y = ((np.arange(self.T) * e + oy) % im.shape[0]).astype(np.float32)
        x0, y0 = X.astype(int), Y.astype(int)
        fx, fy = (X - x0)[None, :, None], (Y - y0)[:, None, None]
        x1, y1 = (x0 + 1) % n, (y0 + 1) % im.shape[0]
        if e > 1.5:
            from PIL import Image as I
            q = I.fromarray((im * 255).astype(np.uint8)).resize((round(n / e), round(im.shape[0] / e)), I.LANCZOS)
            q = np.asarray(q, np.float32) / 255
            return q[np.ix_((np.arange(self.T) + int(oy / e)) % q.shape[0], (np.arange(self.W) + int(ox / e)) % q.shape[1])]
        return (im[np.ix_(y0, x0)] * (1 - fx) + im[np.ix_(y0, x1)] * fx) * (1 - fy) + (im[np.ix_(y1, x0)] * (1 - fx) + im[np.ix_(y1, x1)] * fx) * fy

    def prendre_pareil(self, nom, blocs, suf):
        """Une autre image de la même photo (relief, rugosité), au même endroit que la dernière prise."""
        self.fixe = self.coin
        try:
            return self.prendre(nom, blocs, suf)
        finally:
            self.fixe = None

    # ------------------------------------------------------------------ fonds
    def bruit(self, blocs, octaves=4, tuile=True):
        """Bruit doux 0..1 (taille des plus grosses taches : blocs)."""
        o = np.zeros((self.T, self.W), np.float32)
        s, amp = 0, 1.0
        for i in range(octaves):
            nx, ny = max(1, round(self.l / blocs * 2 ** i)), max(1, round(self.h / blocs * 2 ** i))
            g = self.r.random((ny, nx)).astype(np.float32)
            x, y = np.arange(self.W) / self.W * nx, np.arange(self.T) / self.T * ny
            x0, y0 = x.astype(int), y.astype(int)
            fx, fy = x - x0, y - y0
            fx, fy = (fx * fx * (3 - 2 * fx))[None], (fy * fy * (3 - 2 * fy))[:, None]
            x1, y1 = (x0 + 1) % nx, (y0 + 1) % ny
            o += amp * ((g[np.ix_(y0, x0)] * (1 - fx) + g[np.ix_(y0, x1)] * fx) * (1 - fy) + (g[np.ix_(y1, x0)] * (1 - fx) + g[np.ix_(y1, x1)] * fx) * fy)
            s += amp
            amp *= .55
        return o / s

    def peinture(self, rvb, grain="Metal021", blocs=3.0, force=.45, delave=.12):
        """Tôle peinte : couleur franche, nuancée par le grain d'une vraie tôle, un peu passée par endroits."""
        g = self.prendre(grain, blocs).mean(2)
        g = g / g.mean()
        g = 1 + (g - 1) * force
        d = (self.bruit(1.6) - .5) * 2 * delave
        c = np.array(rvb, np.float32)[None, None] * g[..., None]
        # la peinture passe par endroits (plus claire, un peu moins franche) sans jamais grisonner
        self.c = np.clip(c * (1 + d[..., None] * .9) + np.clip(d, 0, 1)[..., None] * np.array((.10, .09, .07)), 0, 1)
        self.z += (g - 1) * .9 + (self.bruit(.035, 2) - .5) * .35  # grain du rouleau
        self.q = np.clip(.40 + d * .5 + (g - 1) * .25, .2, .8)
        self.peint = True
        return self

    def matiere(self, nom, blocs, teinte=(1, 1, 1), val=1.0, sat=1.0):
        c = self.prendre(nom, blocs)
        m = c.mean(2, keepdims=True)
        self.c = np.clip((m + (c - m) * sat) * np.array(teinte, np.float32) * val, 0, 1)
        try:                                                      # le vrai relief de la photo, quand elle en a un
            self.z += (self.prendre_pareil(nom, blocs, "Displacement").mean(2) - .5) * 5
        except StopIteration:
            pass
        try:
            self.q = self.prendre_pareil(nom, blocs, "Roughness").mean(2)
        except StopIteration:
            self.q[:] = .75
        return self

    def rouiller(self, masque, sombre=1.0):
        """Rouille (vraie photo) là où le masque dépasse : bord net, léger creux, auréole tout autour."""
        m = np.clip(masque, 0, 1)
        r = self.prendre("Rust009", 2.6)
        r = np.clip(r * np.array((1.02, .86, .74)) * sombre, 0, 1)
        halo = np.clip(flou(m, self.p(.045)) * 1.3, 0, 1) * .45
        self.c = self.c * (1 - halo[..., None] * (1 - np.array((.80, .60, .45))))
        self.c = self.c * (1 - m[..., None]) + r * m[..., None]
        self.z -= m * 1.1
        self.z += (r.mean(2) - .3) * m * 2.2                      # la rouille est grumeleuse
        self.q = self.q * (1 - m) + .88 * m
        self.m *= 1 - m
        return self

    def eclats(self, quantite, blocs=1.2, seuil_doux=.05, zone=None):
        """Éclats de peinture : quantite 0..1 de la surface environ ; zone : multiplie la chance (0..1)."""
        n = self.bruit(blocs, 6) + (self.bruit(.12, 2) - .5) * .22
        if zone is not None:
            n = n - (1 - zone) * .5
        s = np.quantile(n, 1 - quantite) if zone is None else .5 + (1 - quantite) * .35
        return self.rouiller(np.clip((n - s) / seuil_doux, 0, 1))

    def coulures(self, points, largeur=.10, longueur=1.2, force=.7, teinte=(.42, .21, .10)):
        """Coulures de rouille sous des points (x, y en blocs, y vers le bas)."""
        X, Y = np.meshgrid(np.arange(self.W) / (self.ppb * self.k), np.arange(self.T) / (self.ppb * self.k))
        g = self.bruit(.10, 3)
        for x, y in points:
            l = largeur * self.r.uniform(.6, 1.4)
            lo = longueur * self.r.uniform(.5, 1.3)
            d = (Y - y) / lo
            dx = np.abs(X - x + .03 * np.sin(Y * 5 + x * 9))
            m = np.where((d > 0) & (d < 1), np.clip(1 - dx / (l * (1 - .5 * d)), 0, 1) * np.clip(1 - d, 0, 1) ** .8, 0) * force * (.55 + .9 * g)
            m = np.clip(m, 0, 1)[..., None]
            self.c = self.c * (1 - m) + (self.c * .25 + np.array(teinte, np.float32) * .75) * m
        return self

    def joint_rouille(self, y, force=.6, epais=.05, coule=.5, seuil=.52):
        """Rouille qui mord une soudure horizontale par endroits et coule dessous."""
        Y = np.arange(self.T)[:, None] / (self.ppb * self.k) - y
        ou = np.clip((self.bruit(1.1, 4)[:1] - seuil) * 7, 0, 1)
        n = self.bruit(.16, 4)
        self.rouiller(np.clip((ou * np.clip(1 - np.abs(Y) / epais, 0, 1) * 1.6 + (n - .62) * 1.2 * ou * (np.abs(Y) < epais * 2.4)) * 1.3, 0, 1) * force)
        X = self.r.random((1, max(8, round(self.l * 9)))).astype(np.float32)
        X = np.interp(np.arange(self.W) / self.W * X.shape[1], np.arange(X.shape[1]), X[0])[None]
        lo = coule * (.35 + 1.3 * X)
        m = np.where(Y > 0, np.clip(1 - Y / lo, 0, 1) ** 1.3, 0) * ou * np.clip((X - .35) * 2.2, 0, 1) * (.4 + n) * .62 * force
        m = np.clip(m, 0, .8)[..., None]
        self.c = self.c * (1 - m) + (self.c * .25 + np.array((.44, .22, .11), np.float32) * .75) * m
        return self

    def salir(self, haut=0.0, bas=0.0, teinte=(.30, .25, .20), hauteur=.7):
        Y = np.arange(self.T)[:, None] / (self.ppb * self.k)
        n = .5 + self.bruit(.6)
        m = (np.clip(1 - (self.h - Y) / hauteur, 0, 1) ** 1.6 * bas + np.clip(1 - Y / hauteur, 0, 1) ** 1.6 * haut) * n
        m = np.clip(m, 0, 1)[..., None]
        self.c = self.c * (1 - m) + self.c * np.array(teinte, np.float32) * 1.3 * m
        return self

    # ------------------------------------------------------------------ dessins (en blocs, y vers le bas)
    def _masque(self, dessin):
        im = Image.new("L", (self.W, self.T), 0)
        dessin(ImageDraw.Draw(im))
        return np.asarray(im, np.float32) / 255

    def rect(self, x0, y0, x1, y1, c=None, z=0.0, rayon=0.0, a=None, doux=0.0, q=None, m=None):
        P = self.p
        k = self._masque(lambda d: d.rounded_rectangle((P(x0), P(y0), P(x1) - 1, P(y1) - 1), P(rayon), fill=255))
        return self.poser(k, c, z, a, doux, q, m)

    def rond(self, x, y, r, c=None, z=0.0, a=None, r2=None, doux=0.0):
        P = self.p

        def f(d):
            d.ellipse((P(x - r), P(y - r), P(x + r), P(y + r)), fill=255)
            if r2:
                d.ellipse((P(x - r2), P(y - r2), P(x + r2), P(y + r2)), fill=0)
        return self.poser(self._masque(f), c, z, a, doux)

    def trait(self, pts, ep, c=None, z=0.0, a=None):
        P = self.p
        return self.poser(self._masque(lambda d: d.line([(P(x), P(y)) for x, y in pts], fill=255, width=max(1, round(P(ep))), joint="curve")), c, z, a)

    def poly(self, pts, c=None, z=0.0, a=None):
        P = self.p
        return self.poser(self._masque(lambda d: d.polygon([(P(x), P(y)) for x, y in pts], fill=255)), c, z, a)

    def poser(self, m, c=None, z=0.0, a=None, doux=0.0, q=None, metal=None):
        if doux:
            m = flou(m, self.p(doux))
        if q is not None:
            self.q = self.q * (1 - m) + q * m
        if metal is not None:
            self.m = self.m * (1 - m) + metal * m
        if c is not None:
            self.c = self.c * (1 - m[..., None]) + np.array(c, np.float32) * m[..., None]
        if z:
            self.z = self.z + m * z
        if a is not None:
            self.a = self.a * (1 - m) + a * m
        return self

    def texte(self, s, x, y, h, c=(.9, .9, .88), z=0.0, force=1.0, gras=True):
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if gras else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", round(self.p(h)))
        im = Image.new("L", (self.W, self.T), 0)
        ImageDraw.Draw(im).text((self.p(x), self.p(y)), s, fill=255, font=f, anchor="mm")
        return self.poser(np.asarray(im, np.float32) / 255 * force, c, z)

    def rivets(self, pts, r=.022, z=1.6):
        for x, y in pts:
            self.rond(x, y, r, None, z, doux=.006)
        return self

    def soudure(self, pts, ep=.03, z=1.4):
        self.trait(pts, ep, None, z)
        self.trait([(x, y + ep * .9) for x, y in pts], ep * .4, None, -.6)
        return self

    # ------------------------------------------------------------------ fin
    def finir(self, relief=1.0, creux=1.0, usure=1.0, **_):
        """Rend (couleur, matière) en flottants. Arêtes écaillées et creux sales tirés du relief lui-même (comme sur une vraie tôle) ; la lumière, elle, se calcule dans le jeu."""
        z = flou(self.z, 1) * ECH                                  # pentes gardées quelle que soit la finesse
        fin, large = flou(z, self.p(.012)), flou(z, self.p(.045))
        c, q, met = self.c, self.q, self.m
        if creux:
            sale = np.clip((large - z) * .055 * creux / ECH * 2 - .02, 0, .62) * (.55 + .9 * self.bruit(.25, 4))
            c = c * (1 - sale[..., None]) + c * np.array((.34, .27, .20), np.float32) * sale[..., None]
            q = np.clip(q + sale * .5, 0, 1)
        usure *= .66
        if self.peint and usure:                                   # éclats aux arêtes : apprêt clair, puis métal nu
            n = self.bruit(.10, 4)
            bord = np.clip((z - fin) * .30 / ECH * 2, 0, 1)
            e = np.clip((bord - .16) * usure + (n - .5) * 1.5 * np.clip(bord * 6, 0, 1) - .10, 0, 1)   # aux arêtes seulement, jamais au milieu d'une tôle
            e = np.clip(e * 2.6, 0, 1)
            met2 = np.clip((e - .75) * 4, 0, 1)
            c = c * (1 - e[..., None]) + (np.array((.62, .57, .50)) * (1 - met2[..., None]) + np.array((.46, .42, .39)) * met2[..., None]) * e[..., None]
            met = np.maximum(met, met2 * .8)
            q = q * (1 - e) + .42 * e
        dx = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) * .5 * relief
        dy = (np.roll(z, -1, 0) - np.roll(z, 1, 0)) * .5 * relief
        l = np.sqrt(dx * dx + dy * dy + 1)
        N = np.stack([-dx / l, -dy / l], 2)
        o = np.clip((large - z) * .035 / ECH * 2, -.10, .40) * (1 if relief else 0)   # ombre propre des creux
        c = np.clip(c * (1 - o)[..., None], 0, 1)

        def reduire(a):
            t, w = a.shape[:2]
            return a.reshape(self.t, t // self.t, self.w, w // self.w, -1).mean((1, 3))
        c = reduire(c)
        c = np.clip(c + (c - flou_doux(c)) * .55, 0, 1)            # netteté
        a = reduire(np.clip(self.a, 0, 1))
        N = reduire(N) * .5 + .5
        return (np.concatenate([c, a], 2).astype(np.float32), np.concatenate([N, reduire(np.clip(q, .06, 1)), reduire(np.clip(met, 0, 1))], 2).astype(np.float32))


def flou_doux(c):
    return (np.roll(c, 1, 0) + np.roll(c, -1, 0) + np.roll(c, 1, 1) + np.roll(c, -1, 1) + 4 * c) / 8


class Atlas:
    """Les carreaux : nom, couleur, matière, largeur et hauteur en blocs (rangés dans l'image du navire par assembler.py)."""

    def __init__(self):
        self.L = []

    def mettre(self, image, nom, t, **f):
        self.L.append((nom, *t.finir(**f), t.l, t.h))

    def mettre_troue(self, nom, t):
        """Image trouée : chaque point plein ou vide."""
        c, m = t.finir(usure=0)
        c[..., 3] = c[..., 3] > .5
        self.L.append((nom, c, m, t.l, t.h))


# ====================================================================== les carreaux
BLEU, CARENE, BLANC = (.065, .205, .390), (.52, .115, .070), (.90, .865, .76)
PONT, OCRE, GRIS, VERT_CALE = (.46, .165, .105), (.88, .52, .09), (.33, .38, .42), (.20, .40, .33)
CONTENEURS = {"bleu": (.055, .27, .52), "rouge": (.60, .105, .065), "vert": (.075, .37, .21), "ocre": (.88, .47, .075), "gris": (.78, .77, .70), "brun": (.42, .155, .085)}


def coque(A):
    for i in range(6):
        t = Toile(4, 2, 64, 10 + i).peinture(BLEU, "Metal021", 3, .5, .10)
        t.eclats(.007 + .006 * (i % 3), .45)
        t.joint_rouille(.03, .75, .045, .8, .50 + .04 * (i % 2))
        t.joint_rouille(1.99, .5, .03, 0.01, .52)
        t.soudure([(0, .015), (4, .015)])
        t.soudure([(.015, 0), (.015, 2)])
        t.coulures([(t.r.uniform(.2, 3.8), t.r.uniform(-.2, .8)) for _ in range(3 + i % 2)], .05, 1.4, .55)
        t.z += (t.bruit(.9, 2) - .5) * 9      # tôle un peu bosselée entre les membrures
        A.mettre("dehors", "coque_%d" % i, t, relief=.8)
    for i in range(4):
        t = Toile(4, 2, 64, 30 + i).peinture(CARENE, "Metal022", 3, .28, .12)
        t.eclats(.03, 1.0)
        t.soudure([(0, .015), (4, .015)])
        t.soudure([(.015, 0), (.015, 2)])
        v = np.clip((t.bruit(.8, 4) - .52) * 3, 0, 1)[..., None] * .5     # algues
        t.c = t.c * (1 - v) + np.array((.20, .22, .13)) * v
        t.z += (t.bruit(.9, 2) - .5) * 7
        A.mettre("dehors", "carene_%d" % i, t, relief=.8)
    t = Toile(4, .5, 64, 40).peinture((.82, .80, .76), "Metal021", 3, .4)     # filet blanc de la ligne de charge
    t.eclats(.10, .6)
    A.mettre("dehors", "filet", t)


def ponts(A):
    for i in range(3):
        t = Toile(4, 4, 64, 50 + i).peinture(PONT, "Metal022", 3.5, .30, .14)
        t.z += t.bruit(.05, 1) * .9
        usure = np.clip((t.bruit(1.8, 4) - .55) * 4, 0, 1)[..., None] * .45     # passages usés, plus clairs
        t.c = t.c * (1 - usure) + np.array((.42, .33, .28)) * usure
        t.eclats(.02, .5)
        t.joint_rouille(.03, .6, .05, .1, .5)
        t.soudure([(0, .02), (4, .02)])
        t.soudure([(.02, 0), (.02, 4)])
        A.mettre("dehors", "pont_%d" % i, t, relief=.7)
    t = Toile(4, 4, 64, 55).matiere("DiamondPlate008D", 2, (1.0, .98, .94), 1.05)
    t.z += t.prendre("DiamondPlate008D", 2).mean(2) * 0
    t.eclats(.03, .9)
    A.mettre("dehors", "strie", t)
    A.mettre("dedans", "strie_d", Toile(4, 4, 64, 56).matiere("DiamondPlate008D", 2, (.98, 1.0, 1.0), 1.1))


def chateau(A):
    for i in range(4):
        t = Toile(4, 3.5, 64, 60 + i).peinture(BLANC, "CorrugatedSteel005", 3.4, .35, .05)
        t.soudure([(0, .02), (4, .02)], .028, 1.2)
        t.soudure([(.02, 0), (.02, 3.5)], .028, 1.2)
        t.salir(.25, .55)
        t.eclats(.004 + .003 * (i % 2), .4)
        t.joint_rouille(.03, .7, .04, .9, .52)
        t.coulures([(t.r.uniform(.2, 3.8), t.r.uniform(0, 1.6)) for _ in range(3)], .035, 1.5, .45)
        A.mettre("dehors", "blanc_%d" % i, t, relief=.8)
    t = Toile(4, 4, 64, 66).peinture(OCRE, "Metal021", 3, .45, .08)
    t.eclats(.012, .45)
    t.joint_rouille(.03, .7, .04, .7, .52)
    t.soudure([(0, .02), (4, .02)])
    A.mettre("dehors", "ocre", t)
    t = Toile(4, 4, 64, 67).peinture(GRIS, "Metal021", 3, .5, .10)
    t.eclats(.05, .9)
    t.soudure([(0, .02), (4, .02)])
    A.mettre("dehors", "gris", t)
    t = Toile(4, 4, 64, 68).peinture((.115, .12, .125), "Metal021", 3, .5, .15)
    t.eclats(.02, .9)
    A.mettre("dehors", "noir", t)
    t = Toile(4, 4, 64, 69).matiere("Rust009", 3, (.62, .55, .52), .95)
    A.mettre("dehors", "rouille", t)
    t = Toile(4, 4, 64, 70).peinture((.20, .31, .29), "Metal021", 3, .45, .10)      # panneaux de cale : vert de gris
    t.eclats(.018, .5)
    t.joint_rouille(.05, .7, .05, .5, .5)
    for x in (.02, 1, 2, 3):
        t.rect(x, 0, x + .10, 4, None, 5, doux=.012)
    t.soudure([(0, .02), (4, .02)])
    A.mettre("dehors", "panneau", t)
    t = Toile(4, 4, 64, 71).matiere("Planks037A", 3, (1.15, 1.1, 1.05), 1.25, .8)
    A.mettre("dehors", "bois", t)
    # canot de sauvetage : orange passé par le soleil
    t = Toile(4, 2, 64, 72).peinture((.66, .30, .16), "CorrugatedSteel005", 3, .25, .16).salir(.1, .5)
    A.mettre("dehors", "canot", t)
    t = Toile(2, 1, 64, 73).matiere("Rope001", 1.4, (1, .97, .92), 1.05)
    A.mettre("dehors", "corde", t)


def conteneurs(A):
    for i, (n, c) in enumerate(CONTENEURS.items()):
        t = Toile(3, 3, 64, 80 + i).peinture(c, "Metal021", 3, .35, .10)
        X = (np.arange(t.W) / t.p(1)) % .375
        onde = np.clip(np.minimum(X, .375 - X) / .055, 0, 1.7) - np.clip((np.minimum(X, .375 - X) - .115) / .055, 0, 1.7)
        t.z += np.broadcast_to(onde[None] * 6.5, t.z.shape)
        t.c = t.c * (1 - .16 * np.broadcast_to(np.clip(1.7 - onde, 0, 1.7)[None, :, None] / 1.7, t.c.shape))
        t.rect(0, 0, 3, .16, np.array(c) * .92, 9)
        t.rect(0, 2.78, 3, 3, np.array(c) * .80, 9)
        t.salir(.15, .5)
        t.eclats(.014 + .008 * (i % 3), .38)
        t.joint_rouille(.16, .75, .05, .8, .48)
        t.joint_rouille(2.80, .8, .06, .2, .46)
        t.coulures([(t.r.uniform(.2, 2.8), t.r.uniform(0, 1.5)) for _ in range(4)], .06, 1.3, .55)
        for x0 in (0, 2.84):                                          # coins moulés, montants
            for y0 in (0, 2.84):
                t.rect(x0, y0, x0 + .16, y0 + .16, (.20, .22, .24), 10)
                t.rond(x0 + .08, y0 + .08, .035, (.05, .05, .05), -8)
        A.mettre("dehors", "cont_" + n, t, relief=.9, usure=.10)
        p = Toile(3, 3, 64, 90 + i).peinture(c, "Metal021", 3, .35, .10)
        p.rect(0, 0, 3, 3, None, 4)
        for x0, x1 in ((.14, 1.47), (1.53, 2.86)):
            p.rect(x0, .16, x1, 2.84, None, -5, .03)
            for k in range(4):
                y = .38 + k * .62
                p.rect(x0 + .12, y, x1 - .12, y + .44, None, 3, .04, doux=.01)
        p.trait([(1.5, .1), (1.5, 2.9)], .035, np.array(c) * .25, -5)
        for x in (.45, 1.15, 1.85, 2.55):
            p.trait([(x, .1), (x, 2.92)], .055, (.52, .53, .52), 7)
            for y in (.25, 1.05, 2.0, 2.75):
                p.rect(x - .07, y, x + .07, y + .09, (.42, .43, .43), 5)
        for x in (.45, 1.15, 1.85, 2.55):
            p.rect(x - .02, 1.52, x + .30, 1.60, (.55, .56, .55), 8, .02)
        p.salir(.1, .5)
        p.eclats(.016, .36)
        p.joint_rouille(2.82, .8, .06, .15, .46)
        p.texte("%s %06d" % (("HLZU", "SBVU", "KRNU", "TMOU", "BLTU", "OSRU")[i], 240517 + i * 91733 % 700000), 2.18, .28, .13, (.86, .86, .82), force=.8)
        for x0 in (0, 2.84):
            for y0 in (0, 2.84):
                p.rect(x0, y0, x0 + .16, y0 + .16, (.20, .22, .24), 10)
                p.rond(x0 + .08, y0 + .08, .035, (.05, .05, .05), -8)
        A.mettre("dehors", "contp_" + n, p, relief=.9, usure=.5)
    t = Toile(3, 3, 64, 99).matiere("Planks037A", 2.2, (1.1, 1.0, .92), 1.0, .8)
    A.mettre("dehors", "cont_sol", t)
    t = Toile(3, 3, 64, 100).peinture((.52, .53, .50), "Metal021", 3, .4, .12)
    X = (np.arange(t.W) / t.p(1)) % .375
    t.z += np.broadcast_to((np.clip(np.minimum(X, .375 - X) / .055, 0, 1.7) - np.clip((np.minimum(X, .375 - X) - .115) / .055, 0, 1.7))[None] * -5, t.z.shape)
    t.joint_rouille(.10, .9, .08, .9, .46)
    t.joint_rouille(2.85, .9, .08, .0, .44)
    t.salir(.2, .7)
    A.mettre("dehors", "cont_dedans", t)


def ouvertures(A):
    def porte(n, c, hublot, graine, image="dehors", volant=False):
        t = Toile(1, 2.25, 96, graine).peinture(c, "Metal021", 2, .3, .05)
        t.rect(.0, .0, 1, 2.25, None, 6)
        t.rect(.10, .10, .90, 2.13, np.array(c) * .30, -10, .16)
        t.rect(.125, .125, .875, 2.10, np.array(c) * 1.02, 11, .15)
        t.rect(.19, .19, .81, 2.04, None, 3, .11, doux=.012)
        for y in (.42, 1.72):
            t.rect(.80, y, .95, y + .10, (.30, .30, .30), 6, .02)
        if hublot:
            t.rond(.5, .62, .20, (.55, .50, .36), 8)
            t.rond(.5, .62, .145, (.10, .15, .18), -9)
            t.poly([(.41, .66), (.52, .53), (.57, .56), (.45, .71)], (.35, .42, .45))
            for k in range(8):
                t.rond(.5 + .172 * np.cos(k * .785), .62 + .172 * np.sin(k * .785), .014, (.35, .31, .22), 3)
        if volant:
            t.rond(.5, 1.20, .20, (.62, .12, .10), 9, r2=.145)
            for k in range(3):
                q = k * 2.094 + .4
                t.trait([(.5, 1.20), (.5 + .17 * np.cos(q), 1.20 + .17 * np.sin(q))], .035, (.62, .12, .10), 7)
            t.rond(.5, 1.20, .045, (.3, .3, .3), 10)
        else:
            t.rect(.17, 1.13, .30, 1.21, (.60, .60, .58), 8, .02)
            t.rect(.16, 1.10, .20, 1.36, (.50, .50, .48), 5, .01)
        for y in (.3, .95, 1.55, 1.95):
            t.rect(.135, y, .20, y + .055, (.38, .38, .38), 7, .01)
        t.salir(0, .6, hauteur=.4)
        t.coulures([(.86, .5), (.86, 1.8), (.17, 1.0)], .03, .6, .5)
        A.mettre(image, n, t)
    porte("porte_blanche", (.74, .73, .68), True, 110)
    porte("porte_etanche", (.36, .40, .38), False, 111, volant=True)
    porte("porte_cabine", (.56, .48, .36), False, 112, "dedans")
    porte("porte_machine", (.40, .47, .44), False, 113, "dedans", volant=True)
    # fenêtre (vue de dehors et de dedans) : cadre, verre à part
    t = Toile(1, 1, 96, 114).peinture((.70, .69, .64), "Metal021", 2, .3, .05)
    t.rect(0, 0, 1, 1, None, 5)
    t.rect(.10, .10, .90, .90, (.13, .13, .12), -8, .12)
    t.rect(.135, .135, .865, .865, (.10, .14, .17), 2, .10, a=1)
    t.joint_rouille(.90, .6, .03, .3, .5)
    A.mettre("dehors", "fenetre", t)
    t = Toile(1, 1, 96, 1140).peinture((.70, .69, .64), "Metal021", 2, .3, .05)      # la même, allumée
    t.rect(0, 0, 1, 1, None, 5)
    t.rect(.10, .10, .90, .90, (.13, .13, .12), -8, .12)
    g = (np.arange(t.T) / t.T)[:, None, None]
    m = t._masque(lambda d: d.rounded_rectangle([t.p(v) for v in (.135, .135, .865, .865)], t.p(.10), fill=255))[..., None]
    t.c = t.c * (1 - m) + (np.array((1.0, .84, .52)) * (1 - g) + np.array((.80, .56, .28)) * g) * m
    t.rect(.135, .135, .33, .865, (.70, .44, .24), 0, .08)
    A.mettre("dehors", "fenetre_allumee", t)
    t = Toile(1, 1, 64, 115)
    g = np.linspace(0, 1, t.T)[:, None, None]
    t.c = np.broadcast_to(np.array((.30, .39, .44)) * (1 - g) + np.array((.12, .17, .20)) * g, t.c.shape).astype(np.float32).copy()
    t.poly([(.10, .95), (.55, .05), (.72, .05), (.27, .95)], (.52, .60, .64))
    t.a[:] = .42
    A.mettre("dehors", "verre", t, relief=0)
    # caillebotis (troué) : fil net, jamais à moitié transparent
    t = Toile(2, 2, 64, 116).peinture((.33, .34, .33), "Metal021", 2, .5)
    t.eclats(.12, .5)
    t.a[:] = 0
    for k in range(8):
        t.rect(k * .25, 0, k * .25 + .07, 2, None, 4, a=1)
    for k in range(4):
        t.rect(0, k * .5, 2, k * .5 + .07, None, 2, a=1)
    A.mettre_troue("caillebotis", t)
    # danger, marquages
    t = Toile(2, .5, 64, 117).peinture((.74, .56, .10), "Metal021", 2, .4)
    for k in range(-1, 5):
        t.poly([(k * .5, .5), (k * .5 + .25, 0), (k * .5 + .5, 0), (k * .5 + .25, .5)], (.09, .09, .09))
    t.eclats(.10, .4)
    A.mettre("dehors", "danger", t)
    t = Toile(1, 1, 64, 118).peinture((.80, .80, .78), "Metal021", 2, .3)      # blanc uni (teinté par les sommets : tuyaux, lampes, bouées)
    A.mettre("dehors", "uni", t)
    A.mettre("dedans", "uni_d", Toile(1, 1, 64, 119).peinture((.80, .80, .78), "Metal021", 2, .3))
    A.mettre("dedans", "noir_d", Toile(2, 2, 64, 120).peinture((.10, .10, .105), "Metal021", 2, .4))
    A.mettre("dedans", "gris_d", Toile(2, 2, 64, 121).peinture((.40, .42, .43), "Metal021", 2, .4).salir(0, .25))
    A.mettre("dehors", "lampe", _lampe())


def _lampe():
    t = Toile(1, .5, 64, 122)
    t.c[:] = (1, .96, .86)
    t.rect(0, 0, 1, .06, (.75, .72, .66))
    t.rect(0, .44, 1, .5, (.75, .72, .66))
    return t


def decalques(A):
    """Décalcomanies (transparentes) posées sur la coque et le château : coulures de rouille, nom, tirants d'eau."""
    for i in range(6):
        t = Toile(1.5, 3, 48, 130 + i)
        t.c = t.prendre("Rust009", 3) * np.array((.62, .52, .46))
        X, Y = np.meshgrid(np.arange(t.W) / t.p(1), np.arange(t.T) / t.p(1))
        m = np.zeros((t.T, t.W), np.float32)
        for _ in range(5 + i):
            x, l, lo = t.r.uniform(.3, 1.2), t.r.uniform(.04, .16), t.r.uniform(1.0, 2.9)
            d = Y / lo
            m = np.maximum(m, np.where(d < 1, np.clip(1 - np.abs(X - x - .02 * np.sin(Y * 4 + x * 20)) / (l * (1 - .45 * d)), 0, 1) ** .8 * np.clip(1 - d, 0, 1) ** .7, 0) * t.r.uniform(.5, 1))
        m *= .45 + .75 * t.bruit(.12, 4)
        t.a = np.clip(m * .85, 0, .85) * np.clip(Y / .04, 0, 1)
        A.mettre("dehors", "coulure_%d" % i, t, relief=0)
    t = Toile(12, 1.5, 48, 140)
    t.c[:] = (.86, .85, .80)
    t.a[:] = 0
    im = Image.new("L", (t.W, t.T), 0)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", round(t.p(1.22)))
    x = t.p(.35)
    for ch in "BELCOURT":
        ImageDraw.Draw(im).text((x, t.T / 2), ch, fill=255, font=f, anchor="lm")
        x += t.p(1.43)
    m = np.asarray(im, np.float32) / 255
    n = t.bruit(.5, 5)
    t.a = m * np.clip((n - .24) * 7, .35, 1) * .95
    A.mettre("dehors", "nom", t, relief=0)
    t = Toile(.8, 6, 48, 141)                          # tirants d'eau
    t.c[:] = (.88, .87, .82)
    t.a[:] = 0
    im = Image.new("L", (t.W, t.T), 0)
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", round(t.p(.42)))
    for k in range(6):
        d.text((t.p(.4), t.p(k + .5)), str(82 - 6 * k), fill=255, font=f, anchor="mm")
        d.rectangle((t.p(.1), t.p(k + .92), t.p(.7), t.p(k + .97)), fill=255)
    t.a = np.asarray(im, np.float32) / 255 * np.clip((t.bruit(.4, 4) - .3) * 8, 0, 1) * .9
    A.mettre("dehors", "tirants", t, relief=0)
    t = Toile(4, 2, 48, 142)                           # écume (sillage, vague d'étrave)
    t.c[:] = (.90, .95, .96)
    n = t.bruit(.55, 6)
    t.a = np.clip((n - .44) * 5.5, 0, 1) * .85
    A.mettre("dehors", "ecume", t, relief=0)
    for i in range(3):                                 # huile et crasse au sol
        t = Toile(2, 2, 48, 145 + i)
        t.c[:] = (.07, .06, .05)
        X, Y = np.meshgrid(np.linspace(-1, 1, t.W), np.linspace(-1, 1, t.T))
        t.a = np.clip((1 - np.hypot(X, Y)) * 1.7 - (1 - t.bruit(.7, 5)) * 1.15, 0, .62)
        A.mettre("dedans", "flaque_%d" % i, t, relief=0)


def membrures(t, X, h):
    """Couples de la coque dessinés en relief : une âme et sa semelle."""
    for x in X:
        t.c *= (1 - .30 * flou(t._masque(lambda d: d.rectangle((t.p(x - .30), 0, t.p(x + .30), t.T), fill=255)), t.p(.06)))[..., None]
        t.rect(x - .17, 0, x + .17, h, None, 12, doux=.010)
        t.c *= (1 + .34 * t._masque(lambda d: d.rectangle((t.p(x - .16), 0, t.p(x + .16), t.T), fill=255)))[..., None]
        t.rivets([(x + q, .12 + .25 * k) for k in range(int(h / .25)) for q in (-.11, .11)], .018, 2.5)


def interieurs(A):
    for i in range(2):                                 # murs des cabines : crème en haut, vert d'eau en bas, baguette
        t = Toile(4, 3.1, 64, 150 + i).peinture((.74, .71, .60), "CorrugatedSteel005", 3, .25, .05)
        t.rect(0, 1.95, 4, 3.1, (.36, .47, .42))
        t.c *= (.92 + .16 * t.bruit(.9))[..., None]
        t.rect(0, 1.90, 4, 1.98, (.42, .34, .22), 4)
        t.rect(0, 2.94, 4, 3.1, (.20, .21, .21), 4)
        for x in (0, 1, 2, 3):
            t.trait([(x + .01, 0), (x + .01, 2.94)], .018, None, -3)
        t.salir(.12, .45)
        t.joint_rouille(2.93, .55, .03, .06, .60)
        A.mettre("dedans", "mur_%d" % i, t)
    t = Toile(4, 3.5, 64, 153).peinture((.62, .74, .66), "Metal021", 3, .3, .08)       # murs de la salle des machines : vert d'eau, membrures
    t.salir(.15, .35, (.30, .24, .18))
    t.joint_rouille(.03, .7, .035, .9, .52)
    membrures(t, (1, 3), 3.5)
    A.mettre("dedans", "mur_machine", t, usure=.5)
    t = Toile(4, 4, 64, 154).peinture((.76, .75, .70), "CorrugatedSteel005", 3, .2, .05)
    for k in range(4):
        t.trait([(k + .01, 0), (k + .01, 4)], .02, None, -3)
    t.trait([(0, 2.01), (4, 2.01)], .02, None, -3)
    u = np.clip((t.bruit(1.7, 4) - .60) * 3, 0, 1)[..., None] * .16               # humidité : auréoles pâles, pas de taches
    t.c = t.c * (1 - u) + np.array((.60, .54, .42)) * u
    t.joint_rouille(2.01, .5, .022, .0, .60)
    A.mettre("dedans", "plafond", t)
    t = Toile(4, 4, 64, 155).peinture((.30, .20, .165), "Concrete030", 3, .4, .08)      # lino brun rouge
    t.c *= (.9 + .2 * t.bruit(.05, 1))[..., None]
    t.salir(0, 0)
    u = np.clip((t.bruit(1.6, 4) - .5) * 3, 0, 1)[..., None] * .3
    t.c = t.c * (1 - u) + np.array((.40, .32, .27)) * u
    A.mettre("dedans", "lino", t)
    t = Toile(4, 4, 64, 156).peinture((.62, .63, .60), "Concrete042A", 3, .4, .06)      # carrelage de la cuisine
    for k in range(16):
        t.trait([(k * .25, 0), (k * .25, 4)], .012, (.32, .31, .29), -2)
        t.trait([(0, k * .25), (4, k * .25)], .012, (.32, .31, .29), -2)
    t.c *= (.86 + .28 * t.bruit(.7))[..., None]
    A.mettre("dedans", "carrelage", t)
    for i in range(3):                                 # cale : tôle, membrures peintes à part
        t = Toile(4, 4, 64, 158 + i).peinture((.24, .39, .33), "Metal021", 3.4, .40, .12)
        t.salir(.1, .6)
        t.joint_rouille(.04, .95, .07, 1.7, .42)
        t.joint_rouille(2.0, .7, .04, .8, .50)
        t.joint_rouille(3.95, .9, .09, .0, .44)
        t.soudure([(0, .02), (4, .02)])
        t.soudure([(.02, 0), (.02, 4)])
        membrures(t, (1, 3), 4)
        A.mettre("dedans", "cale_%d" % i, t, usure=.5)
    A.mettre("dedans", "cale_sol", Toile(4, 4, 64, 162).matiere("Planks037A", 3.2, (1.12, 1.05, .98), 1.15, .75).salir(.2, .2))
    A.mettre("dedans", "rouille_d", Toile(4, 4, 64, 163).matiere("Metal041C", 3, (.72, .68, .66), .95))
    # moteur : fonte verte, laiton, inox, bois verni, skaï, draps
    A.mettre("dedans", "moteur", Toile(2, 2, 64, 164).peinture((.30, .40, .34), "Metal021", 2, .35, .08).salir(.1, .5, (.2, .16, .12)))
    A.mettre("dedans", "laiton", Toile(1, 1, 64, 165).peinture((.62, .46, .20), "Metal021", 1.5, .4, .10))
    A.mettre("dedans", "inox", Toile(2, 2, 64, 166).peinture((.62, .64, .65), "CorrugatedSteel005", 2, .4, .05))
    t = Toile(2, 2, 64, 167).matiere("Wood060", 1.0, (1.12, .74, .56), 1.0, 1.1)          # acajou verni du bord, couché puis debout
    t.q = np.clip(t.q * .55, .2, .6)
    A.mettre("dedans", "bois_d", t)
    d = Toile(2, 2, 64, 1671)
    d.c, d.z, d.q = np.transpose(t.c, (1, 0, 2)).copy(), t.z.T.copy(), t.q.T.copy()
    A.mettre("dedans", "bois_v", d)
    A.mettre("dedans", "bois_clair", Toile(2, 2, 64, 168).matiere("Wood049", 2, (1, .97, .92), 1.05))
    t = Toile(1, 1, 96, 169).peinture((.52, .11, .07), "Concrete044D", 1, .35, .10)       # banquettes : cuir rouge capitonné
    t.peint = False
    for k in range(4):
        t.trait([(k * .25 + .125, 0), (k * .25 + .125, 1)], .016, (.20, .04, .03), -6)
    t.z += np.abs(np.sin((np.arange(t.W) / t.W * 4 + .5) * np.pi))[None] * 9
    for x in range(4):
        for y in (.25, .75):
            t.rond(x * .25 + .125, y, .022, (.30, .06, .04), -5)
    t.q[:] = .34
    A.mettre("dedans", "skai", t)
    t = Toile(2, 1, 64, 170).peinture((.70, .69, .64), "Concrete030", 2, .25, .05)       # matelas, draps
    t.z += t.bruit(.35, 3) * 14
    t.rect(0, 0, .5, 1, (.80, .79, .75), 5, .08, doux=.02)
    t.rect(.55, 0, 2, 1, (.27, .33, .38), 4, .03, doux=.01)
    t.c *= (.8 + .4 * t.bruit(.4, 3))[..., None]
    A.mettre("dedans", "couchette", t)


def tissus(A):
    """Bâche, filet, toile de jute, couvertures, papiers, photos."""
    t = Toile(4, 4, 64, 200).peinture((.27, .31, .25), "Concrete030", 2.2, .35, .10)
    t.z += t.bruit(.9, 4) * 34 + t.bruit(.25, 2) * 7
    for k in range(4):
        t.trait([(0, k + .5), (4, k + .5)], .02, (.18, .21, .17), 2)
    for x in range(4):
        for y in range(4):
            t.rond(x + .5, y + .06, .045, (.62, .58, .45), 4)
            t.rond(x + .5, y + .06, .022, (.08, .08, .08), -4)
    A.mettre("dedans", "bache", t, relief=1.2)
    t = Toile(2, 2, 64, 201)                                       # filet d'arrimage : mailles nettes, jamais à moitié transparentes
    t.c = t.prendre("Rope001", .5) * np.array((.80, .74, .60))
    t.a[:] = 0
    for k in range(-8, 9):
        t.trait([(k * .5, 0), (k * .5 + 2, 2)], .055, None, 5, a=1)
        t.trait([(k * .5, 2), (k * .5 + 2, 0)], .055, None, 5, a=1)
    A.mettre_troue("filet_d", t)
    t = Toile(2, 1, 64, 202).peinture((.58, .48, .32), "Concrete042A", 1, .3, .06)         # sac de jute
    X, Y = np.meshgrid(np.arange(t.W), np.arange(t.T))
    t.c *= (1 + .10 * np.sign(np.sin(X * .8)) * np.sign(np.sin(Y * .8)))[..., None]
    t.rect(.6, .3, 1.4, .62, (.34, .25, .16), 0, .04)
    t.salir(.1, .3)
    A.mettre("dedans", "jute", t)
    for i, c in enumerate(((.24, .31, .38), (.40, .20, .17), (.36, .36, .28), (.68, .66, .60))):       # couvertures, draps
        t = Toile(2, 2, 64, 203 + i).peinture(c, "Concrete030", 1.4, .3, .06)
        t.z += t.bruit(.5, 4) * 26
        if i < 3:
            for y in (.18, .30, 1.70, 1.82):
                t.rect(0, y, 2, y + .05, np.clip(np.array(c) * 1.8, 0, .85))
        A.mettre("dedans", "drap_%d" % i, t, relief=1.1)
    t = Toile(1, 1.4, 64, 210)                                     # feuille imprimée
    t.c[:] = (.86, .85, .79)
    t.rect(.10, .08, .55, .14, (.20, .22, .26))
    for k in range(16):
        t.rect(.10, .24 + k * .066, .10 + t.r.uniform(.45, .80), .255 + k * .066, (.42, .43, .45))
    t.rect(.60, 1.18, .90, 1.30, (.62, .20, .18), 0, .02)
    A.mettre("dedans", "papier", t, relief=.2)
    t = Toile(2, 1.2, 96, 211)                                     # tableau de liège : vraies vues de l'île, tirages à bord blanc, un peu passés, posés de travers
    t.c = np.clip(t.prendre("Concrete030", 1.2) * np.array((1.05, .74, .42)) * 1.15, 0, 1)
    t.c *= (.80 + .4 * t.bruit(.03, 2))[..., None]
    t.z += t.bruit(.03, 2) * 3
    t.q[:] = .9
    t.rect(0, 0, 2, .05, (.36, .19, .09), 6)
    t.rect(0, 1.15, 2, 1.2, (.36, .19, .09), 6)
    t.rect(0, 0, .05, 1.2, (.36, .19, .09), 6)
    t.rect(1.95, 0, 2, 1.2, (.36, .19, .09), 6)
    vues = sorted((Path(__file__).resolve().parents[4] / "maquettes/visuel_24dec/page").glob("ciel_*_apres.jpg"))
    for k, (x, y, l, q, cote) in enumerate(((.38, .34, .52, -5, .5), (1.00, .30, .56, 3, .3), (1.60, .36, .50, -2, .6), (.36, .84, .46, 4, .2), (.98, .82, .58, -4, .7), (1.62, .85, .50, 6, .45))):
        if not vues:
            break
        im = Image.open(vues[(k * 2 + 1) % len(vues)]).convert("RGB")
        w = min(im.size[0], im.size[1] * 4 // 3)
        o = int((im.size[0] - w) * cote)
        im = im.crop((o, 0, o + w, w * 3 // 4)).resize((round(t.p(l)), round(t.p(l * .75))), Image.LANCZOS)
        d = np.asarray(im, np.float32) / 255
        g = d.mean(2, keepdims=True)
        d = np.clip((d * .78 + g * .22) * np.array((1.10, 1.0, .82)) * .92 + .07, 0, 1)
        e = round(t.p(.026))
        p = Image.new("RGB", (im.size[0] + 2 * e, im.size[1] + 2 * e + e), (228, 221, 200))
        p.paste(Image.fromarray((d * 255).astype(np.uint8)), (e, e))
        r = p.convert("RGBA").rotate(q, Image.BICUBIC, expand=True)
        a = np.asarray(r, np.float32) / 255
        h, w = a.shape[:2]
        i, j = round(t.p(y)) - h // 2, round(t.p(x)) - w // 2
        ombre = np.zeros((t.T, t.W), np.float32)
        ombre[i + 5:i + 5 + h, j + 4:j + 4 + w] = a[..., 3]
        t.c *= (1 - .45 * flou(ombre, t.p(.012)))[..., None]
        z = t.c[i:i + h, j:j + w]
        z[:] = z * (1 - a[..., 3:]) + a[..., :3] * a[..., 3:]
        t.q[i:i + h, j:j + w] = t.q[i:i + h, j:j + w] * (1 - a[..., 3]) + .28 * a[..., 3]
        t.z[i:i + h, j:j + w] = t.z[i:i + h, j:j + w] * (1 - a[..., 3]) + 3 * a[..., 3]
        t.rond(x, y - l * .40, .017, ((.75, .10, .08), (.10, .30, .55), (.85, .62, .12))[k % 3], 5)
    A.mettre("dedans", "photos", t, relief=.4)
    t = Toile(1, 1, 64, 212)                                       # lampe chaude
    t.c[:] = (1, .80, .48)
    A.mettre("dedans", "abat_jour", t, relief=0)
    A.mettre("dedans", "bois_palette", Toile(2, 2, 64, 213).matiere("Planks037A", 1.6, (1.25, 1.18, 1.05), 1.3, .7))


def instruments(A):
    N, R, V, J, B = (.09, .10, .105), (.75, .12, .09), (.25, .75, .40), (.92, .68, .20), (.86, .88, .86)

    def pupitre(n, graine, ecrans, cadrans, boutons):
        t = Toile(2, 1, 112, graine).peinture((.38, .42, .41), "Metal021", 2, .2, .04)
        t.rect(.03, .03, 1.97, .97, None, 4, .03)
        for x, y, l, h, sorte in ecrans:
            t.rect(x - .03, y - .03, x + l + .03, y + h + .03, N, 5, .02)
            t.rect(x, y, x + l, y + h, (.03, .07, .06), -5, .02)
            if sorte == "radar":
                cx, cy, r = x + l / 2, y + h / 2, min(l, h) / 2 * .92
                for k in (.33, .66, 1):
                    t.rond(cx, cy, r * k, (.14, .48, .30), r2=r * k - .006)
                t.trait([(cx, cy), (cx + r * .7, cy - r * .7)], .012, (.35, .95, .55))
                for _ in range(9):
                    q, d = t.r.uniform(0, 6.28), t.r.uniform(.2, .9) * r
                    t.rond(cx + d * np.cos(q), cy + d * np.sin(q), .012, (.45, .95, .60))
            else:
                for k in range(5):
                    t.rect(x + .03, y + .04 + k * h / 6, x + .03 + t.r.uniform(.3, .9) * (l - .06), y + .055 + k * h / 6, (.30, .80, .50))
        for x, y, r in cadrans:
            t.rond(x, y, r + .018, (.55, .52, .42), 5)
            t.rond(x, y, r, B, -3)
            for k in range(9):
                q = 2.4 + k * .55
                t.trait([(x + r * .72 * np.cos(q), y + r * .72 * np.sin(q)), (x + r * .9 * np.cos(q), y + r * .9 * np.sin(q))], .008, N)
            q = t.r.uniform(2.6, 6.4)
            t.trait([(x, y), (x + r * .7 * np.cos(q), y + r * .7 * np.sin(q))], .012, R)
        for x, y, c in boutons:
            t.rond(x, y, .022, {"r": R, "v": V, "j": J, "n": N, "b": B}[c], 5)
        A.mettre("dedans", n, t)
    pupitre("pupitre_0", 180, [(.10, .12, .62, .62, "radar"), (.86, .12, .46, .34, "texte")], [(1.52, .28, .11), (1.80, .28, .11), (1.52, .62, .11), (1.80, .62, .11)],
            [(.88 + .09 * k, .62, "rvjb"[k % 4]) for k in range(6)] + [(.88 + .09 * k, .76, "nnvrjn"[k]) for k in range(6)])
    pupitre("pupitre_1", 181, [(1.28, .12, .60, .60, "radar")], [(.20 + .26 * k, .24, .10) for k in range(4)] + [(.20 + .26 * k, .56, .10) for k in range(4)],
            [(.12 + .085 * k, .84, "vvrjbnnvrj"[k % 10]) for k in range(13)])
    pupitre("pupitre_2", 182, [(.10, .12, .50, .36, "texte"), (.70, .12, .50, .36, "texte")], [(1.42, .30, .15), (1.78, .30, .15)],
            [(.12 + .10 * k, .64, "rnvjbnrvnj"[k % 10]) for k in range(17)] + [(.12 + .10 * k, .80, "nnnvrnjnnb"[k % 10]) for k in range(17)])
    t = Toile(1, 2, 80, 183).peinture((.44, .47, .46), "Metal021", 2, .25, .04)          # armoire électrique
    t.rect(.04, .04, .96, 1.94, None, 6, .02)
    t.rect(.10, .12, .90, .62, (.12, .13, .13), -4, .02)
    for k in range(3):
        t.rond(.25 + .25 * k, .30, .09, B, 3)
        t.trait([(.25 + .25 * k, .30), (.25 + .25 * k + .05, .24)], .012, R)
    for k in range(7):
        t.rond(.18 + .107 * k, .52, .022, (R, V, V, J, V, R, V)[k], 4)
    for k in range(3):
        for j in range(4):
            t.rect(.14 + .19 * j, .76 + .26 * k, .27 + .19 * j, .94 + .26 * k, (.14, .15, .15), 3, .01)
            t.rect(.18 + .19 * j, .79 + .26 * k, .23 + .19 * j, .87 + .26 * k, (R if (j + k) % 3 == 0 else (.55, .56, .55)), 4)
    t.rect(.80, 1.60, .86, 1.80, (.62, .62, .60), 7, .02)
    A.mettre("dedans", "armoire", t)
    t = Toile(.5, 2, 80, 184).peinture((.34, .40, .44), "Metal021", 2, .25, .05)         # vestiaire
    t.rect(.02, .02, .48, 1.96, None, 6, .015)
    for k in range(5):
        t.rect(.13, .16 + k * .05, .37, .18 + k * .05, (.10, .11, .12), -4)
    t.rect(.38, .95, .42, 1.10, (.62, .62, .60), 7, .01)
    t.rect(.16, .55, .34, .64, (.78, .77, .70), 2)
    t.salir(0, .5)
    A.mettre("dedans", "casier", t)
    t = Toile(2, 1.2, 96, 185)                                                          # carte marine
    t.c[:] = (.80, .80, .72)
    e = t.bruit(.9, 5)
    t.c = np.where((e > .56)[..., None], np.array((.80, .70, .46)), np.where((e > .50)[..., None], np.array((.60, .74, .76)), t.c * .98)).astype(np.float32)
    for k in range(9):
        t.trait([(k * .25, 0), (k * .25, 1.2)], .004, (.45, .45, .42))
        t.trait([(0, k * .15), (2, k * .15)], .004, (.45, .45, .42))
    t.trait([(.1, 1.0), (.5, .8), (.9, .85), (1.4, .5), (1.85, .2)], .012, (.70, .12, .10))
    t.rond(1.45, .85, .16, (.35, .35, .35), r2=.152)
    t.c *= (.9 + .2 * t.bruit(.5))[..., None]
    A.mettre("dedans", "carte_marine", t, relief=.2)
    t = Toile(1.1, 1.9, 80, 1860).peinture((.33, .43, .37), "Metal021", 2, .35, .06)    # trappe de visite du moteur
    t.rect(.03, .03, 1.07, 1.87, None, 6, .10)
    t.rect(.16, .16, .94, 1.74, None, -4, .08, doux=.012)
    t.rect(.20, .20, .90, 1.70, None, 5, .07, doux=.012)
    t.rivets([(.095 + .13 * k, y) for k in range(8) for y in (.095, 1.805)] + [(x, .095 + .19 * k) for k in range(1, 9) for x in (.095, 1.005)], .030, 7)
    t.rect(.34, .84, .76, .92, (.62, .62, .60), 9, .03)
    t.rect(.36, .40, .74, .60, (.80, .68, .34), 3, .02)
    for k in range(3):
        t.rect(.40, .45 + .045 * k, .70 - .05 * k, .463 + .045 * k, (.25, .20, .10))
    t.salir(.1, .4, (.2, .16, .12))
    A.mettre("dedans", "trappe", t)
    t = Toile(1, 1.4, 96, 186)                                                          # plan de sécurité affiché
    t.c[:] = (.84, .84, .78)
    t.rect(.06, .06, .94, .20, (.14, .40, .26))
    t.texte("SECURITE", .5, .13, .10, (.9, .9, .86))
    for k in range(3):
        y = .36 + k * .32
        t.poly([(.10, y + .20), (.90, y + .20), (.84, y + .26), (.18, y + .26)], (.35, .40, .44))
        t.rect(.14, y + .06, .34, y + .20, (.55, .58, .60))
        t.rect(.38, y + .13, .80, y + .20, (.70, .55, .35))
        for x in (.20, .45, .66):
            t.rond(x, y + .12, .022, (.75, .12, .10))
    t.salir(.1, .3)
    A.mettre("dedans", "affiche", t, relief=.2)
    t = Toile(2, .5, 80, 187).peinture((.22, .17, .12), "Wood060", 1, .3)                  # rayon : classeurs et livres
    x = .03
    while x < 1.9:
        l = t.r.uniform(.05, .12)
        t.rect(x, .5 - t.r.uniform(.32, .44), x + l, .5, np.array([(.45, .12, .10), (.14, .25, .38), (.20, .34, .24), (.72, .66, .50), (.30, .30, .32)][t.r.integers(0, 5)]) * t.r.uniform(.8, 1.1), 5)
        x += l + .008
    A.mettre("dedans", "livres", t)


def _vide(l, h, ppb, graine, c=(.90, .89, .84)):
    t = Toile(l, h, ppb, graine).peinture(c, "Metal021", 2, .3, .05)
    t.a[:] = 0
    return t


def _barreau(t, x0, y0, x1, y1, r, c=None):
    """Barre ronde de rayon r, droite, de (x0, y0) à (x1, y1)."""
    X, Y = np.meshgrid((np.arange(t.W) + .5) / t.p(1), (np.arange(t.T) + .5) / t.p(1))
    dx, dy = x1 - x0, y1 - y0
    k = np.clip(((X - x0) * dx + (Y - y0) * dy) / (dx * dx + dy * dy), 0, 1)
    d = np.hypot(X - x0 - k * dx, Y - y0 - k * dy) / r
    m = d < 1
    t.a[m] = 1
    t.z[m] = np.maximum(t.z[m], np.sqrt(np.clip(1 - d[m] ** 2, 0, 1)) * r * t.p(1) / ECH)
    if c is not None:
        t.c[m] = c


def decoupes(A):
    """Images découpées (chaque point plein ou vide) : garde-corps, échelles, treillis, volants, bouée, chaîne."""
    t = _vide(4, 1.15, 64, 300)                                        # garde-corps : blanc, teinté par le plan
    for x in (.04, 1.35, 2.68):
        _barreau(t, x, 0, x, 1.15, .040)
    for y, r in ((.05, .050), (.42, .030), (.78, .030)):
        _barreau(t, 0, y, 4, y, r)
    A.mettre_troue("lisse", t)
    t = _vide(.6, 2.28, 96, 301)                                       # échelle de fer
    for x in (.05, .55):
        _barreau(t, x, 0, x, 2.28, .032)
    for k in range(6):
        _barreau(t, .05, .19 + k * .38, .55, .19 + k * .38, .026)
    A.mettre_troue("echelle", t)
    t = _vide(.6, 2.28, 96, 302, (.62, .50, .30))                      # échelle de corde à barreaux de bois
    for x in (.06, .54):
        _barreau(t, x, 0, x, 2.28, .024)
    t.c = t.c * (.8 + .4 * (np.sin(np.arange(t.T) * .22)[:, None, None] > 0))
    for k in range(6):
        _barreau(t, .02, .19 + k * .38, .58, .19 + k * .38, .034, (.40, .23, .11))
    A.mettre_troue("echelle_corde", t)
    t = _vide(4, 1.2, 64, 303, OCRE)                                   # treillis de la grue
    for y in (.06, 1.14):
        _barreau(t, 0, y, 4, y, .06)
    for k in range(4):
        _barreau(t, k, .06, k + .5, 1.14, .038)
        _barreau(t, k + .5, 1.14, k + 1, .06, .038)
    A.mettre_troue("treillis", t)
    t = _vide(.4, .4, 128, 304)                                        # volant de vanne
    A_ = np.linspace(0, 2 * np.pi, 25)
    for a, b in zip(A_, A_[1:]):
        _barreau(t, .2 + .165 * np.cos(a), .2 + .165 * np.sin(a), .2 + .165 * np.cos(b), .2 + .165 * np.sin(b), .024)
    for k in range(3):
        _barreau(t, .2, .2, .2 + .16 * np.cos(k * 2.094), .2 + .16 * np.sin(k * 2.094), .018)
    _barreau(t, .199, .2, .201, .2, .035)
    A.mettre_troue("volant", t)
    t = _vide(.8, .8, 96, 305)                                         # bouée couronne
    for k, (a, b) in enumerate(zip(A_, A_[1:])):
        _barreau(t, .4 + .30 * np.cos(a), .4 + .30 * np.sin(a), .4 + .30 * np.cos(b), .4 + .30 * np.sin(b), .088, (.92, .90, .82) if k % 6 == 0 else (.86, .17, .07))
    A.mettre_troue("bouee", t)
    t = _vide(1.6, .24, 96, 306, (.16, .16, .17))                      # chaîne d'ancre
    for k in range(5):
        if k % 2:
            _barreau(t, k * .32 + .02, .12, k * .32 + .30, .12, .038)
        else:
            for y in (.05, .19):
                _barreau(t, k * .32 + .02, y, k * .32 + .30, y, .034)
            for x in (.03, .29):
                _barreau(t, k * .32 + x, .05, k * .32 + x, .19, .034)
    A.mettre_troue("chaine", t)
    t = _vide(2.1, 1.05, 64, 307)                                      # potelets et sangles rouges
    _barreau(t, .04, 0, .04, 1.05, .040, (.86, .62, .10))
    for y in (.08, .48):
        for a, b in ((0, 1.05), (1.05, 2.1)):
            _barreau(t, a, y + (0 if a == 0 else .06), b, y + (.06 if a == 0 else 0), .032, (.74, .12, .06))
    A.mettre_troue("sangle", t)


def charges(A):
    """Ce qu'on empile à bord, en volumes simples : caisse de bois, sacs, fût, palette."""
    for i, v in enumerate((1.25, .95)):
        t = Toile(1.2, 1.2, 96, 320 + i).matiere("Planks037A", 1.5, (1.18, 1.0, .74), v * 1.25, .9)
        for k in range(1, 6):
            t.trait([(0, k * .2), (1.2, k * .2)], .012, (.08, .05, .03), -5)
        t.c *= (.94 + .14 * t.bruit(.4))[..., None]
        k_ = t.c.copy()
        for q in ((0, 0, 1.2, .13), (0, 1.07, 1.2, 1.2), (0, 0, .13, 1.2), (1.07, 0, 1.2, 1.2)):
            t.rect(*q, None, 9)
            m = t._masque(lambda d: d.rectangle([t.p(x) for x in q], fill=255))[..., None]
            t.c = t.c * (1 - m) + np.clip(np.transpose(k_, (1, 0, 2))[:t.T, :t.W] * 1.16, 0, 1) * m
        t.poly([(.13, .96), (.96, .13), (1.07, .13), (1.07, .24), (.24, 1.07), (.13, 1.07)], None, 7)
        t.rivets([(x, y) for x in (.065, 1.135) for y in (.065, .32, .60, .88, 1.135)] + [(x, y) for y in (.065, 1.135) for x in (.32, .60, .88)], .016, 3)
        t.texte("FRAGILE" if i else "BELCOURT", .60, .60, .11, (.12, .10, .08), force=.75)
        t.salir(0, .4)
        A.mettre("dedans", "caisse_%d" % i, t)
    t = Toile(1.3, 1.0, 96, 325).peinture((.66, .50, .28), "Concrete042A", 1, .3, .08)      # pile de sacs de jute vue de côté
    t.peint = False
    X, Y = np.meshgrid(np.arange(t.W) / t.p(1), np.arange(t.T) / t.p(1))
    t.c *= (1 + .10 * np.sign(np.sin(X * 380)) * np.sign(np.sin(Y * 380)))[..., None]
    t.q[:] = .95
    for k in range(4):
        for j in range(3):
            x0, x1 = (j - (k % 2) * .5) * .65 + .02 * np.sin(k * 5 + j * 3), (j + 1 - (k % 2) * .5) * .65 + .02 * np.sin(k * 5 + j * 3 + 3)
            u, v = np.clip((X - x0) / (x1 - x0), 0, 1), np.clip(Y / .25 - k, 0, 1)
            m = (X >= x0) & (X < x1) & (Y >= k * .25) & (Y < (k + 1) * .25)
            v = np.clip(v + .10 * np.sin(u * 3.1 + j) * (.5 - v), 0, 1)
            b = np.clip(1 - np.abs(2 * u - 1) ** 3.2, 0, 1) ** .5 * np.clip(1 - np.abs(2 * v - 1) ** 2.4, 0, 1) ** .5
            pli = .05 * np.sin(u * 34 + 5 * v + k) * np.clip(np.abs(2 * u - 1) * 1.6 - .7, 0, 1)
            t.z[m] += ((b + pli) * 30)[m]
            t.c[m] *= (np.clip(.62 + .42 * b + pli, 0, 1.05) * t.r.uniform(.84, 1.14))[m][:, None]
    A.mettre("dedans", "sacs", t)
    t = Toile(1.89, .9, 96, 326).peinture((.92, .92, .90), "Metal021", 1.5, .35, .08)       # fût d'acier, teinté par le plan
    for y in (0, .28, .60, .86):
        t.rect(0, y, 1.89, y + .045, None, 7, doux=.008)
    t.eclats(.02, .3)
    t.joint_rouille(.86, .8, .04, 0, .45)
    t.salir(0, .4)
    A.mettre("dedans", "fut", t)
    t = Toile(1.2, .2, 96, 327).matiere("Planks037A", 1.4, (1.18, 1.02, .78), 1.4, .9)       # chant de palette
    t.rect(0, .05, 1.2, .16, (.04, .03, .02), -12)
    for x in (0, .5, 1.0):
        t.rect(x, .05, x + .2, .16, (.52, .38, .24), 12)
    A.mettre("dedans", "palette", t)


TOUS = (decoupes, charges, coque, ponts, chateau, conteneurs, ouvertures, decalques, interieurs, tissus, instruments)


def main():
    """Planche de contrôle : chaque carreau éclairé de biais."""
    A = Atlas()
    for f in [g for g in TOUS if len(sys.argv) < 4 or g.__name__ in sys.argv[3].split(",")]:
        f(A)
    SORTIE.mkdir(parents=True, exist_ok=True)
    x = y = rang = 0
    W = Image.new("RGB", (4096, 4096), (30, 30, 34))
    for n, c, m, l, h in sorted(A.L, key=lambda t: (-t[1].shape[0], -t[1].shape[1])):
        N = m[..., :2] * 2 - 1
        e = np.clip(.62 + N[..., 0] * -.45 + N[..., 1] * -.65, .15, 1.6)[..., None]
        v = (np.clip(c[..., :3] * e, 0, 1) * c[..., 3:] + .15 * (1 - c[..., 3:])) * 255
        im = Image.fromarray(v.astype(np.uint8))
        if x + im.size[0] > 4096:
            x, y, rang = 0, y + rang + 6, 0
        W.paste(im, (x, y))
        x += im.size[0] + 6
        rang = max(rang, im.size[1])
    W.crop((0, 0, 4096, min(4096, y + rang))).save(SORTIE / "planche.jpg", quality=90)


if __name__ == "__main__":
    main()
