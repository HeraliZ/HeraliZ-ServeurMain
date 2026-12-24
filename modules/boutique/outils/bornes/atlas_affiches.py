"""Les huit affiches de la salle (textures/machine/decor_affiches.png) : impressions nettes dans le goût des affiches de casino
d'époque, à encadrer. Mêmes textes et mêmes cases que les anciennes affiches de papier déchiré (DecorAtlas.poster).

    python atlas_affiches.py DOSSIER_RENDUS DOSSIER_TEXTURES
"""
import math
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

import dessin2d as d2
import feuille_bornes as fb
from dessin2d import DMSANS, OSWALD, bruit, flou, rgb

W, H, K = 256, 352, 4
OR_, OR_CLAIR, OR_SOMBRE = (232, 178, 74), (255, 224, 140), (150, 98, 30)


class Affiche:
    def __init__(self, fond):
        self.im = Image.new("RGB", (W * K, H * K), fond)
        self.d = ImageDraw.Draw(self.im)

    def pts(self, p):
        return [(x * K, y * K) for x, y in p]

    def poly(self, p, c):
        self.d.polygon(self.pts(p), fill=c)

    def rect(self, x0, y0, x1, y1, c=None, bord=None, e=0, r=0):
        b = [x0 * K, y0 * K, x1 * K, y1 * K]
        self.d.rounded_rectangle(b, r * K, fill=c, outline=bord, width=int(e * K))

    def rond(self, x, y, r, c=None, bord=None, e=0):
        self.d.ellipse([(x - r) * K, (y - r) * K, (x + r) * K, (y + r) * K], fill=c, outline=bord, width=int(e * K))

    def trait(self, p, c, e):
        self.d.line(self.pts(p), fill=c, width=int(e * K), joint="curve")

    def rayons(self, cx, cy, n, c, r=520, dec=0.0):
        for i in range(n):
            a, b = 2 * math.pi * (i + dec) / n, 2 * math.pi * (i + 0.5 + dec) / n
            self.poly([(cx, cy), (cx + r * math.cos(a), cy + r * math.sin(a)), (cx + r * math.cos(b), cy + r * math.sin(b))], c)

    def texte(self, t, x, y, h, c, police=OSWALD, larg=None, espace=0, contour=0, cc=(0, 0, 0), ombre=None, degrade=None):
        """Texte centré ; h = hauteur des capitales ; larg = largeur maximale ; degrade = (haut, bas)."""
        f = ImageFont.truetype(police, int(h / 0.72 * K))
        l = sum(f.getlength(q) for q in t) + espace * K * (len(t) - 1)
        if larg and l > larg * K:
            f = ImageFont.truetype(police, int(h / 0.72 * K * larg * K / l))
            l = sum(f.getlength(q) for q in t) + espace * K * (len(t) - 1)
        m = Image.new("L", self.im.size, 0)
        dm = ImageDraw.Draw(m)
        mc = Image.new("L", self.im.size, 0)
        dc = ImageDraw.Draw(mc)
        px = x * K - l / 2
        for q in t:
            dm.text((px, y * K), q, font=f, anchor="lm", fill=255)
            if contour:
                dc.text((px, y * K), q, font=f, anchor="lm", fill=255, stroke_width=int(contour * K))
            px += f.getlength(q) + espace * K
        if ombre:
            self.im.paste(ombre[2], (int(ombre[0] * K), int(ombre[1] * K)), mc if contour else m)
        if contour:
            self.im.paste(cc, (0, 0), mc)
        if degrade:
            g = np.zeros((H * K, W * K, 3), np.uint8)
            v = np.clip((np.arange(H * K) / K - (y - h / 2)) / h, 0, 1)[:, None]
            # métal : clair, foncé à mi-hauteur, clair, foncé
            q = np.interp(v[:, 0], (0, 0.40, 0.52, 0.60, 1), (1, 0.55, 0.05, 0.75, 0.30))[:, None]
            g[:] = (np.array(degrade[1]) + (np.array(degrade[0]) - np.array(degrade[1])) * q)[:, None, :]
            self.im.paste(Image.fromarray(g), (0, 0), m)
        else:
            self.im.paste(c, (0, 0), m)

    def cadre(self, c, m=8, e=1.6, c2=None):
        self.rect(m, m, W - m, H - m, None, c, e, 3)
        if c2:
            self.rect(m + 4, m + 4, W - m - 4, H - m - 4, None, c2, 0.8, 2)

    def signe(self, k, x, y, t, c):
        """Pique, cœur, carreau, trèfle ; t = demi-hauteur."""
        if k in (0, 1):
            s = -1 if k == 0 else 1
            self.rond(x - 0.45 * t, y - s * 0.32 * t, 0.50 * t, c)
            self.rond(x + 0.45 * t, y - s * 0.32 * t, 0.50 * t, c)
            self.poly([(x - 0.90 * t, y - s * 0.08 * t), (x + 0.90 * t, y - s * 0.08 * t), (x, y + s * 0.98 * t)], c)
            self.poly([(x - 0.45 * t, y - s * 0.32 * t), (x + 0.45 * t, y - s * 0.32 * t), (x + 0.6 * t, y), (x - 0.6 * t, y)], c)
        elif k == 2:
            self.poly([(x, y - t), (x + 0.74 * t, y), (x, y + t), (x - 0.74 * t, y)], c)
        else:
            for a, b in ((-0.48, 0.18), (0.48, 0.18), (0, -0.48)):
                self.rond(x + a * t, y + b * t, 0.46 * t, c)
            self.rond(x, y, 0.3 * t, c)
        if k in (0, 3):
            self.poly([(x - 0.10 * t, y + 0.2 * t), (x + 0.10 * t, y + 0.2 * t), (x + 0.42 * t, y + 1.05 * t), (x - 0.42 * t, y + 1.05 * t)], c)

    def jeton(self, x, y, r, c, c2=(250, 244, 230)):
        self.rond(x + r * 0.06, y + r * 0.10, r, (0, 0, 0))
        self.rond(x, y, r, c)
        for i in range(8):
            a = i * math.pi / 4
            q = 0.17
            self.poly([(x + r * math.cos(a - q), y + r * math.sin(a - q)), (x + r * math.cos(a + q), y + r * math.sin(a + q)), (x + 0.74 * r * math.cos(a + q), y + 0.74 * r * math.sin(a + q)),
                       (x + 0.74 * r * math.cos(a - q), y + 0.74 * r * math.sin(a - q))], c2)
        self.rond(x, y, 0.68 * r, c2)
        self.rond(x, y, 0.60 * r, c)
        self.signe(0, x, y - 0.03 * r, 0.30 * r, c2)

    def carte(self, x, y, a, v, k):
        """Carte à jouer penchée de a degrés."""
        w, h = 66, 94
        c = Affiche.__new__(Affiche)
        c.im = Image.new("RGBA", (int((w + 40) * K), int((h + 40) * K)), (0, 0, 0, 0))
        c.d = ImageDraw.Draw(c.im)
        c.rect(23, 25, 23 + w, 25 + h, (0, 0, 0, 90), r=7)
        c.rect(20, 20, 20 + w, 20 + h, (252, 249, 241, 255), (196, 188, 170, 255), 0.8, 7)
        co = (196, 24, 30, 255) if k in (1, 2) else (22, 23, 28, 255)
        f = ImageFont.truetype(OSWALD, int(20 * K))
        c.d.text((32 * K, 36 * K), v, font=f, anchor="mm", fill=co)
        c.signe(k, 32, 55, 6.5, co)
        c.signe(k, 20 + w / 2 + 3, 20 + h / 2 + 5, 23, co)
        r = c.im.rotate(a, Image.BICUBIC)
        self.im.paste(r, (int(x * K - r.width / 2), int(y * K - r.height / 2)), r)

    def de(self, x, y, t, a, faces):
        """Dé rouge en perspective simple : trois faces, points blancs."""
        ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a))

        def P(u, v):
            u, v = u * t, v * t
            return x + u * ca - v * sa, y + u * sa + v * ca
        h, dx, dy = 0.5, 0.36, -0.30
        self.poly([P(-h, -h), P(-h + dx, -h + dy), P(h + dx, -h + dy), P(h, -h)], (232, 70, 58))
        self.poly([P(h, -h), P(h + dx, -h + dy), P(h + dx, h + dy), P(h, h)], (138, 14, 18))
        self.poly([P(-h, -h), P(h, -h), P(h, h), P(-h, h)], (204, 30, 32))
        T = {1: [(0, 0)], 2: [(-.24, -.24), (.24, .24)], 3: [(-.26, -.26), (0, 0), (.26, .26)], 5: [(-.26, -.26), (.26, -.26), (0, 0), (-.26, .26), (.26, .26)], 6: [(-.25, -.27), (-.25, 0), (-.25, .27), (.25, -.27), (.25, 0), (.25, .27)]}
        for u, v in T[faces[0]]:
            px, py = P(u, v)
            self.rond(px, py, 0.085 * t, (255, 250, 240))
        for u, v in T[faces[1]]:
            px, py = P(u + dx * (0.5 - v), -h + dy * (0.5 - v))
            self.rond(px, py, 0.058 * t, (255, 240, 232))
        for u, v in T[faces[2]]:
            px, py = P(h + dx * (u + 0.5), v + dy * (u + 0.5))
            self.rond(px, py, 0.056 * t, (238, 196, 190))

    def crane(self, x, y, t, c=(244, 236, 216), n=(24, 20, 24)):
        self.rond(x, y - 0.12 * t, 0.86 * t, c)
        self.rect(x - 0.50 * t, y + 0.30 * t, x + 0.50 * t, y + 1.02 * t, c, r=0.16 * t)
        for s in (-1, 1):
            self.poly([(x + s * 0.80 * t, y + 0.05 * t), (x + s * 0.52 * t, y + 0.62 * t), (x + s * 0.2 * t, y + 0.4 * t)], c)
            self.rond(x + s * 0.36 * t, y + 0.02 * t, 0.26 * t, n)
            self.rond(x + s * 0.32 * t, y - 0.05 * t, 0.06 * t, (255, 96, 60))
        self.poly([(x, y + 0.24 * t), (x - 0.13 * t, y + 0.50 * t), (x + 0.13 * t, y + 0.50 * t)], n)
        for i in range(-2, 3):
            self.trait([(x + i * 0.17 * t, y + 0.68 * t), (x + i * 0.17 * t, y + 1.02 * t)], n, 0.035 * t)
        self.trait([(x - 0.42 * t, y + 0.80 * t), (x + 0.42 * t, y + 0.80 * t)], n, 0.03 * t)

    def fini(self, grain=0.05):
        a = np.asarray(self.im.convert("RGB").resize((W, H), Image.LANCZOS), np.float32) / 255
        b = bruit(H, W, 160, 3, 3) - 0.5
        f = np.random.RandomState(2).rand(H, W).astype(np.float32) - 0.5
        a = a * (1 + grain * 1.2 * b + grain * 0.5 * f)[..., None]
        # papier imprimé sous verre : léger reflet en biais
        y, x = np.mgrid[0:H, 0:W].astype(np.float32)
        d = (x + y * 0.55 - 150) / 46
        a = a + (np.exp(-d * d) * 0.05 + np.exp(-((x + y * 0.55 - 235) / 12) ** 2) * 0.035)[..., None]
        return (0.02 + a * 0.98).clip(0, 1)


def casino():
    A = Affiche((16, 20, 30))
    A.rayons(W / 2, 214, 32, (30, 38, 58))
    A.cadre(OR_, 8, 2, OR_SOMBRE)
    A.texte("CASINO", W / 2, 62, 50, OR_, larg=206, espace=3, contour=2, cc=(8, 8, 12), ombre=(2, 3, (0, 0, 0)), degrade=(OR_CLAIR, OR_SOMBRE))
    A.texte("HERALIZ", W / 2, 105, 13, (244, 236, 214), espace=9)
    for s in (-1, 1):
        A.trait([(W / 2 + s * 62, 105), (W / 2 + s * 100, 105)], OR_, 1.4)
    A.jeton(W / 2 - 52, 184, 38, (176, 24, 30))
    A.jeton(W / 2 + 52, 184, 38, (28, 84, 58))
    A.jeton(W / 2, 200, 46, (24, 26, 34))
    A.rect(18, 262, W - 18, 290, (166, 22, 28), OR_, 1.2, 3)
    A.texte("OUVERT AUX SURVIVANTS", W / 2, 276, 12, (255, 244, 220), larg=200, espace=1.2)
    A.texte("ROULETTE · BLACKJACK · MACHINES À SOUS", W / 2, 307, 8, OR_, larg=208, espace=0.6)
    A.texte("ARMES INTERDITES · JETONS À LA CAISSE", W / 2, 324, 7.4, (214, 208, 196), larg=200, espace=0.6)
    return A.fini()


def jackpot():
    A = Affiche((150, 16, 24))
    A.rayons(W / 2, 172, 28, (186, 30, 32))
    pts = []
    for i in range(48):
        a, r = 2 * math.pi * i / 48, (118 if i % 4 == 0 else 96 if i % 2 == 0 else 74)
        pts.append((W / 2 + r * math.cos(a), 172 + r * 0.92 * math.sin(a)))
    A.poly([(x + 3, y + 4) for x, y in pts], (92, 6, 14))
    A.poly(pts, (250, 190, 50))
    A.rond(W / 2, 172, 64, (255, 226, 130))
    A.cadre((255, 214, 110), 8, 2, (108, 8, 16))
    A.texte("JACKPOT", W / 2, 52, 42, (255, 240, 200), larg=208, espace=2, contour=2.5, cc=(70, 4, 10), ombre=(2, 3, (50, 2, 8)))
    A.texte("777", W / 2, 172, 74, (0, 0, 0), espace=3, contour=5, cc=(96, 8, 14), ombre=(3, 4, (120, 60, 10)), degrade=((255, 90, 60), (176, 10, 18)))
    for x, y, r in ((38, 118, 13), (218, 112, 12), (30, 226, 11), (226, 232, 14), (60, 262, 10), (198, 266, 9)):
        A.rond(x + 1, y + 2, r, (92, 6, 14))
        A.rond(x, y, r, (240, 176, 50), (255, 232, 150), 1.6)
        A.texte("H", x, y, r * 0.95, (150, 90, 20))
    A.texte("TENTE TA CHANCE !", W / 2, 298, 20, (255, 236, 190), larg=206, espace=1.4, contour=1.6, cc=(70, 4, 10))
    A.texte("MACHINES À SOUS · SALLE DU FOND", W / 2, 324, 8, (255, 214, 130), larg=200, espace=0.8)
    return A.fini()


def maison():
    A = Affiche((22, 22, 28))
    A.rayons(W / 2, 150, 24, (36, 34, 42))
    A.rond(W / 2, 150, 84, (128, 16, 24))
    A.rond(W / 2, 150, 84, None, OR_, 2)
    A.cadre(OR_, 8, 2, (90, 14, 20))
    A.texte("LA MAISON", W / 2, 42, 27, (246, 238, 218), larg=200, espace=3)
    A.crane(W / 2, 142, 56)
    A.de(58, 232, 46, -14, (5, 3, 2))
    A.de(188, 238, 46, 12, (3, 6, 1))
    A.texte("GAGNE", W / 2, 284, 24, OR_, larg=200, espace=6, contour=1.6, cc=(8, 8, 10), degrade=(OR_CLAIR, OR_SOMBRE))
    A.texte("TOUJOURS", W / 2, 318, 24, OR_, larg=206, espace=4, contour=1.6, cc=(8, 8, 10), degrade=(OR_CLAIR, OR_SOMBRE))
    return A.fini()


def recherche():
    A = Affiche((226, 204, 160))
    A.rect(9, 9, W - 9, H - 9, None, (84, 54, 30), 2.4, 2)
    A.rect(14, 14, W - 14, H - 14, None, (84, 54, 30), 0.9, 1)
    A.texte("RECHERCHÉ", W / 2, 44, 32, (70, 40, 22), larg=206, espace=3)
    A.texte("TRICHEUR", W / 2, 76, 15, (158, 26, 26), espace=8)
    A.rect(56, 94, W - 56, 218, (196, 170, 122), (84, 54, 30), 2, 1)
    # silhouette au chapeau, cartes dans la manche
    s = (58, 38, 26)
    A.rond(W / 2, 148, 21, s)
    A.poly([(W / 2 - 34, 136), (W / 2 + 34, 136), (W / 2 + 34, 131), (W / 2 - 34, 131)], s)
    A.poly([(W / 2 - 20, 132), (W / 2 + 20, 132), (W / 2 + 17, 110), (W / 2 + 4, 113), (W / 2 - 17, 109)], s)
    A.poly([(W / 2 - 52, 216), (W / 2 - 40, 182), (W / 2 - 14, 170), (W / 2 + 14, 170), (W / 2 + 40, 182), (W / 2 + 52, 216)], s)
    A.poly([(W / 2 - 7, 170), (W / 2 + 7, 170), (W / 2, 196)], (226, 204, 160))
    A.texte("?", W / 2, 152, 18, (226, 204, 160))
    A.texte("MORT OU VIF", W / 2, 240, 21, (70, 40, 22), larg=190, espace=3)
    A.trait([(40, 257), (W - 40, 257)], (84, 54, 30), 1)
    A.texte("RÉCOMPENSE", W / 2, 270, 9, (70, 40, 22), espace=4)
    A.texte("10 000 JETONS", W / 2, 294, 24, (158, 26, 26), larg=196, espace=1.5)
    A.texte("S'ADRESSER AUX VIDEURS", W / 2, 322, 8.4, (70, 40, 22), larg=180, espace=1.4)
    return A.fini(0.08)


def reglement():
    A = Affiche((244, 238, 222))
    A.rect(9, 9, W - 9, H - 9, None, (30, 34, 44), 2, 3)
    A.rect(9, 9, W - 9, 58, (158, 24, 30), None, 0, 3)
    A.texte("RÈGLEMENT", W / 2, 27, 18, (255, 246, 226), espace=4)
    A.texte("DU CASINO", W / 2, 46, 8.6, (255, 216, 150), espace=5)
    L = ["ARMES DÉPOSÉES À L'ENTRÉE", "PAS DE MORSURE", "PAS DE CRÉDIT", "LE CROUPIER A TOUJOURS RAISON", "TRICHEUR = DEHORS", "INFECTÉS INTERDITS"]
    f = ImageFont.truetype(OSWALD, int(9.4 / 0.72 * K))
    for i, t in enumerate(L):
        y = 86 + i * 32
        A.rond(33, y, 10.5, (30, 34, 44))
        A.texte(str(i + 1), 33, y, 10, (255, 224, 140))
        g = f
        if g.getlength(t) > 184 * K:
            g = ImageFont.truetype(OSWALD, int(9.4 / 0.72 * K * 184 * K / g.getlength(t)))
        A.d.text((52 * K, y * K), t, font=g, anchor="lm", fill=(30, 34, 44))
        A.trait([(52, y + 16), (W - 24, y + 16)], (206, 196, 170), 0.8)
    c = Image.new("RGBA", (150 * K, 60 * K), (0, 0, 0, 0))
    q = ImageDraw.Draw(c)
    q.rounded_rectangle([6 * K, 10 * K, 144 * K, 50 * K], 5 * K, outline=(176, 24, 30, 235), width=int(3 * K))
    q.text((75 * K, 30 * K), "APPROUVÉ", font=ImageFont.truetype(OSWALD, 27 * K), anchor="mm", fill=(176, 24, 30, 235))
    c = c.rotate(9, Image.BICUBIC, expand=True)
    A.im.paste(c, (int(98 * K), int(270 * K)), c)
    A.d.text((24 * K, 312 * K), "La Direction", font=ImageFont.truetype(d2.SERIF.replace("SerifBold", "SerifItalic"), 15 * K), anchor="lm", fill=(36, 60, 130))
    return A.fini(0.05)


def roulette():
    A = Affiche((14, 74, 50))
    A.rayons(W / 2, 176, 30, (18, 90, 60))
    A.cadre(OR_, 8, 2, (8, 46, 32))
    A.texte("ROULETTE", W / 2, 44, 33, OR_, larg=206, espace=3, contour=1.8, cc=(4, 30, 20), degrade=(OR_CLAIR, OR_SOMBRE))
    cx, cy, r = W / 2, 172, 92
    A.rond(cx + 3, cy + 5, r, (4, 36, 24))
    A.rond(cx, cy, r, (104, 54, 24), OR_, 3)
    A.rond(cx, cy, r * 0.86, OR_)
    n = 37
    for i in range(n):
        a, b = 2 * math.pi * i / n - math.pi / 2, 2 * math.pi * (i + 1) / n - math.pi / 2
        c = (24, 132, 66) if i == 0 else (186, 24, 28) if i % 2 else (24, 24, 28)
        o = [(cx + r * 0.83 * math.cos(a + (b - a) * j / 4), cy + r * 0.83 * math.sin(a + (b - a) * j / 4)) for j in range(5)]
        A.poly(o + [(cx + r * 0.58 * math.cos(b), cy + r * 0.58 * math.sin(b)), (cx + r * 0.58 * math.cos(a), cy + r * 0.58 * math.sin(a))], c)
        A.trait([(cx + r * 0.58 * math.cos(a), cy + r * 0.58 * math.sin(a)), (cx + r * 0.83 * math.cos(a), cy + r * 0.83 * math.sin(a))], OR_CLAIR, 0.7)
    A.rond(cx, cy, r * 0.58, (122, 66, 30), OR_, 1.8)
    for i in range(8):
        a = i * math.pi / 4
        A.trait([(cx, cy), (cx + r * 0.52 * math.cos(a), cy + r * 0.52 * math.sin(a))], (150, 88, 42), 1.2)
    for i in range(4):
        a = i * math.pi / 2 + 0.4
        x, y = cx + r * 0.36 * math.cos(a), cy + r * 0.36 * math.sin(a)
        A.trait([(cx, cy), (x, y)], OR_SOMBRE, 6)
        A.trait([(cx, cy), (x, y)], OR_, 4)
        A.rond(x, y, 6, OR_CLAIR, OR_SOMBRE, 1)
    A.rond(cx, cy, 14, OR_, OR_SOMBRE, 1.4)
    A.rond(cx - 3, cy - 4, 5, OR_CLAIR)
    A.rond(cx + r * 0.70 * math.cos(-0.6), cy + r * 0.70 * math.sin(-0.6), 5.4, (250, 250, 250), (120, 120, 120), 0.8)
    A.texte("FAITES VOS JEUX", W / 2, 294, 19, (255, 244, 216), larg=206, espace=2)
    A.texte("RIEN NE VA PLUS", W / 2, 322, 9, OR_, espace=4)
    return A.fini()


def blackjack():
    A = Affiche((104, 14, 26))
    A.rayons(W / 2, 170, 30, (124, 20, 32))
    A.cadre(OR_, 8, 2, (60, 6, 14))
    A.texte("BLACKJACK", W / 2, 44, 32, OR_, larg=208, espace=2, contour=1.8, cc=(44, 4, 10), degrade=(OR_CLAIR, OR_SOMBRE))
    A.carte(104, 146, 13, "A", 0)
    A.carte(158, 150, -12, "K", 1)
    A.jeton(56, 226, 26, (24, 84, 160))
    A.jeton(204, 228, 24, (30, 112, 64))
    A.jeton(80, 244, 24, (28, 28, 34))
    A.texte("21", W / 2 + 8, 256, 52, OR_, espace=2, contour=3.5, cc=(44, 4, 10), ombre=(2, 3, (30, 2, 6)), degrade=(OR_CLAIR, OR_SOMBRE))
    A.texte("BATS LE CROUPIER", W / 2, 316, 16, (255, 240, 214), larg=206, espace=2)
    return A.fini()


def change():
    A = Affiche((20, 52, 96))
    A.rayons(W / 2, 162, 28, (26, 64, 116))
    A.cadre(OR_, 8, 2, (10, 28, 56))
    A.texte("TON LOOT", W / 2, 44, 32, (252, 246, 230), larg=200, espace=3)
    # caisse de ravitaillement
    x0, y0, x1, y1 = 26, 110, 116, 184
    A.poly([(x0 + 4, y1 + 6), (x1 + 5, y1 + 6), (x1 + 5, y0 + 10), (x0 + 4, y0 + 10)], (8, 24, 48))
    A.poly([(x0, y0), (x0 + 12, y0 - 14), (x1 + 12, y0 - 14), (x1, y0)], (112, 128, 74))
    A.poly([(x1, y0), (x1 + 12, y0 - 14), (x1 + 12, y1 - 14), (x1, y1)], (54, 66, 36))
    A.rect(x0, y0, x1, y1, (82, 98, 54))
    A.rect(x0 + 5, y0 + 6, x1 - 5, y1 - 6, None, (112, 128, 74), 1.6, 2)
    A.rect(x0 + 34, y0 - 5, x1 - 34, y0 + 12, OR_, OR_SOMBRE, 1, 2)
    A.texte("LOOT", (x0 + x1) / 2, (y0 + y1) / 2 + 8, 17, (240, 232, 204), espace=2)
    A.poly([(132, 138), (150, 138), (150, 126), (172, 148), (150, 170), (150, 158), (132, 158)], OR_, )
    A.jeton(204, 172, 24, (24, 84, 160))
    A.jeton(212, 146, 24, (30, 112, 64))
    A.jeton(198, 124, 26, (182, 26, 32))
    A.texte("DES JETONS", W / 2, 232, 33, OR_, larg=206, espace=2, contour=1.8, cc=(8, 22, 46), degrade=(OR_CLAIR, OR_SOMBRE))
    A.rect(22, 262, W - 22, 290, (166, 22, 28), OR_, 1.2, 3)
    A.texte("À LA CAISSE DU CASINO", W / 2, 276, 12, (255, 244, 220), larg=196, espace=1)
    A.texte("TAUX DU JOUR AFFICHÉS AU GUICHET", W / 2, 314, 8, (206, 220, 240), larg=196, espace=0.8)
    return A.fini()


def main():
    textures = sys.argv[2]
    P = d2.Atlas(1024)
    P.c[..., :3] = 0.04
    for k, f in enumerate((casino, jackpot, maison, recherche, reglement, roulette, blackjack, change)):
        a = f()
        a = np.where(a < 0.5, a * 1.16, 0.58 + (a - 0.5) * 0.84)
        P.pose(((k % 4) * 256, (k // 4) * 352, 256, 352), a.clip(0, 1).astype(np.float32))
    # moulure de noyer et filet de laiton du cadre
    P.pose((512, 704, 128, 128), fb.bois_verni(128, 128, 51, 0x8E4A22, 0x5A2A14).rendre()[0])
    P.pose((640, 704, 64, 64), d2.reduire(fb.laiton()[0][..., :3], 64, 64))
    d2.image(P.c).save(textures + "/decor_affiches.png", optimize=True)


if __name__ == "__main__":
    main()
