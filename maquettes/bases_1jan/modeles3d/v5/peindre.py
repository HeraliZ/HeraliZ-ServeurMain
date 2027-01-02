"""Images des matières, version 5 : tout est peint par programme, 64 points par bloc. Une couleur franche par matière, des lames, bardeaux, panneaux et joints en relief doux, éclairés d'en haut à gauche ;
ni photo, ni grain, ni salissure. Chaque image se répète sans raccord. « neutre » : peinte en clair pour être teintée par le modèle."""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.ndimage import gaussian_filter, map_coordinates

IMAGES = {}                                                              # {nom: (peintre, largeur, hauteur, points par bloc, genre)}


def image(nom, l, h, d=64, genre=""):
    def f(p):
        IMAGES[nom] = (p, l, h, d, genre)
        return p
    return f


def hexa(c):
    return np.array([int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]) if isinstance(c, str) else np.array(c, float)


def lisse(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


class Toile:
    def __init__(self, l, h, d, graine):
        self.l, self.h, self.d, self.g = l, h, d, np.random.default_rng(graine)
        W, H = round(l * d), round(h * d)
        self.W, self.H = W, H
        self.x, self.y = np.meshgrid((np.arange(W) + .5) / d, (np.arange(H) + .5) / d)
        self.c = np.ones((H, W, 3))
        self.a = np.ones((H, W))
        self.r = np.zeros((H, W))                                        # relief, en points
        self.o = np.ones((H, W))                                         # ombre douce peinte

    def fond(self, c):
        self.c[:] = hexa(c)
        return self

    def bruit(self, fx, fy=None, k=3):
        """Variation douce de 0 à 1, fx et fy ondulations par image, qui se répète."""
        fy = fy or max(1, round(fx * self.h / self.l))
        fx, fy = max(1, round(fx)), max(1, round(fy))
        a = self.g.random((fy, fx))
        y, x = (np.arange(self.H) + .5) / self.H * fy - .5, (np.arange(self.W) + .5) / self.W * fx - .5
        b = map_coordinates(a, np.meshgrid(y, x, indexing="ij"), order=k, mode="grid-wrap")
        return (b - b.min()) / max(1e-9, b.max() - b.min())

    def mele(self, c, k):
        k = np.clip(k, 0, 1)[..., None]
        self.c = self.c * (1 - k) + hexa(c) * k

    def rect(self, x0, y0, x1, y1, r=0.0):
        """Distance au bord d'un rectangle arrondi, en blocs : négative dedans."""
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        dx, dy = np.abs(self.x - cx) - (x1 - x0) / 2 + r, np.abs(self.y - cy) - (y1 - y0) / 2 + r
        return np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r

    def rond(self, x, y, r):
        return np.hypot(self.x - x, self.y - y) - r

    def dans(self, d, flou=1.0):
        return np.clip(.5 - d * self.d / flou, 0, 1)

    def pose(self, d, c=None, h=0.0, bord=.02, k=1.0, ombre=0.0, dec=.025):
        """Pose une forme (distance d) : couleur, hauteur h en points avec un bord arrondi ; ombre portée en bas à droite."""
        if ombre:
            s = int(dec * self.d + .5)
            m = gaussian_filter(np.roll(self.dans(d), (s, s), (0, 1)), max(1, dec * self.d * .7), mode="wrap")
            self.o *= 1 - ombre * m * (1 - self.dans(d))
        m = self.dans(d)
        if c is not None:
            self.mele(c, m * k)
        if h:
            self.r += h * lisse(0, bord, -d)

    def rainure(self, d, l=.012, h=2.0, sombre=.45):
        """Joint creux autour de la ligne d = 0."""
        m = np.exp(-(d / l) ** 2)
        self.r -= h * m
        self.o *= 1 - sombre * m

    def veines(self, k=.08, fx=2, fy=26, debout=False):
        """Fil du bois : larges veines douces, sans bruit."""
        if debout:
            b = self.bruit(fy, fx)
            b2 = self.bruit(fy * 2.3, fx * 1.5)
        else:
            b = self.bruit(fx, fy)
            b2 = self.bruit(fx * 1.5, fy * 2.3)
        v = .62 * b + .38 * b2
        self.c *= (1 + k * 2 * (v - .5))[..., None]
        self.r += .5 * (v - .5)

    def lames(self, n, axe="y", bord=.03, k=.06, joint=.012, h=2.0, sombre=.5, teinte=.02, abouts=0, decale=True):
        """n lames par image, de tons un peu différents ; axe y : couchées ; abouts : coupes par lame."""
        q, L = (self.y, self.h) if axe == "y" else (self.x, self.l)
        w, W = (self.x, self.l) if axe == "y" else (self.y, self.h)
        p = L / n
        i = np.floor(q / p).astype(int) % n
        ton = self.g.uniform(-1, 1, (n, max(1, abouts)))
        chaud = self.g.uniform(-1, 1, (n, max(1, abouts)))
        m = np.zeros_like(i)
        if abouts:
            dec = np.array([(j * .382 + self.g.uniform(0, .08)) % 1 for j in range(n)])
            s = (w / W * abouts + (dec * abouts)[i]) % abouts
            m = np.floor(s).astype(int) % abouts
            e = np.abs((s + .5) % 1 - .5) * W / abouts
            self.rainure(e, joint * .8, h, sombre * .9)
        t = ton[i, m]
        self.c *= (1 + k * t)[..., None]
        self.c *= 1 + teinte * chaud[i, m][..., None] * np.array([1, 0, -1])
        e = np.abs((q / p + .5) % 1 - .5) * p
        self.rainure(e, joint, h, sombre)
        self.r += 1.4 * lisse(0, bord, e)
        return i, (q % p) / p

    def rendu(self, force=.55):
        """Éclaire le relief d'en haut à gauche."""
        r = gaussian_filter(self.r, .6, mode="wrap")
        gx, gy = (np.roll(r, -1, 1) - np.roll(r, 1, 1)) / 2, (np.roll(r, -1, 0) - np.roll(r, 1, 0)) / 2
        s = (-gx * -.45 * -1 + -gy * -.75 * -1)                          # la pente qui regarde en haut à gauche s'éclaire
        s = (gx * .45 + gy * .75)
        creux = np.clip(gaussian_filter(r, .05 * self.d, mode="wrap") - r, 0, 4)
        e = 1 + force * np.clip(s, -.75, .55) * .55 - creux * .035
        c = self.c * (e * self.o)[..., None]
        # une ombre peinte vire un peu au chaud saturé, jamais au gris
        k = np.clip(1 - e * self.o, 0, 1)[..., None]
        m = c.mean(-1, keepdims=True)
        c = m + (c - m) * (1 + .35 * k)
        return np.clip(c, 0, 1)


def texte(T, x, y, s, t, c, gras=True):
    """Lettres centrées en (x, y), hautes de s blocs."""
    im = Image.new("L", (T.W * 2, T.H * 2), 0)
    for f in ("DejaVuSans-Bold.ttf" if gras else "DejaVuSans.ttf", "LiberationSans-Bold.ttf"):
        try:
            p = ImageFont.truetype(f, int(s * T.d * 2.6))
            break
        except OSError:
            p = ImageFont.load_default()
    ImageDraw.Draw(im).text((x * T.d * 2, y * T.d * 2), t, 255, font=p, anchor="mm")
    T.mele(c, np.asarray(im.resize((T.W, T.H), Image.LANCZOS)) / 255)


# ================================================================================================ dehors
@image("peint", 1, 1)
def _(T):
    """Bois ou métal peint, uni : boiseries, meubles laqués (neutre)."""
    T.fond("#fbfaf6")
    T.c *= (1 + .018 * (T.bruit(2, 2) - .5))[..., None]


@image("clins", 4, 2)
def _(T):
    """Bardage à clins larges (neutre) : ombre douce sous chaque lame, fil du bois à peine visible."""
    T.fond("#f6f2e8")
    T.veines(.022, 2, 30)
    n = 8
    i, v = T.lames(n, k=.022, joint=.004, h=.2, sombre=.1, teinte=.008)
    T.o *= 1 - .48 * np.exp(-v * .25 / .017) - .10 * np.exp(-v * .25 / .07)
    T.o *= 1 + .05 * lisse(.80, .97, v) * (v < .985)
    T.r += 5 * v
    for j in range(n):                                                   # une coupe par lame
        x = (j * 1.57 + .7) % 4
        m = (i == j)
        T.rainure(np.where(m, (T.x - x + 2) % 4 - 2, 9), .006, .8, .26)


@image("bardeaux", 4, 2)
def _(T):
    """Bardeaux larges et réguliers, brun gris chaud, trois tons ; ombre franche sous chaque rang."""
    T.fond("#6b5d52")
    n, p = 8, .25
    j = np.floor(T.y / p).astype(int)
    v = T.y % p / p
    for r in range(n):
        x, dec = 0.0, .5 * (r % 2) * .5 + .11 * (r % 3)
        L = T.g.uniform(.36, .62, 9)
        L = np.append(L, 0)
        L = L[:np.searchsorted(np.cumsum(L), 3.7) + 1]
        L = L / L.sum() * 4
        for l in L:
            m = (j == r) & (((T.x - x - dec) % 4) < l)
            t = T.g.choice([-.065, -.02, .02, .055]) + T.g.uniform(-.015, .015)
            T.c = np.where(m[..., None], T.c * (1 + t) * np.array([1 + .03 * T.g.uniform(-1, 1), 1, 1 - .02 * T.g.uniform(-1, 1)]), T.c)
            T.rainure(np.where(j == r, (T.x - x - dec + 2) % 4 - 2, 9), .010, 1.4, .42)
            x += l
    T.o *= 1 - .58 * np.exp(-v * p / .020) - .16 * np.exp(-v * p / .08)
    T.o *= 1 + .10 * lisse(.72, .95, v)
    T.r += 4 * v


@image("soubassement", 2, 1)
def _(T):
    """Soubassement de béton peint, gris bleuté clair."""
    T.fond("#9fa6ab")
    T.c *= (1 + .05 * (T.bruit(3, 2) - .5))[..., None]


@image("dalle", 2, 2)
def _(T):
    """Dalle de béton claire : bord arrondi, joint large."""
    T.fond("#c2bdb2")
    T.c *= (1 + .07 * (T.bruit(3) - .5) + .03 * (T.bruit(9) - .5))[..., None]
    e = np.minimum(np.minimum(T.x, 2 - T.x), np.minimum(T.y, 2 - T.y))
    T.r += 3 * lisse(.012, .05, e)
    T.o *= 1 - .48 * np.exp(-(e / .014) ** 2)
    T.o *= 1 + .05 * np.exp(-((e - .045) / .02) ** 2)


@image("dalle_grande", 4, 4, 48)
def _(T):
    """Allée de béton coulée : grandes dalles de quatre blocs."""
    T.fond("#bdb7ab")
    T.c *= (1 + .08 * (T.bruit(3) - .5) + .035 * (T.bruit(13) - .5))[..., None]
    e = np.minimum(np.minimum(T.x, 4 - T.x), np.minimum(T.y, 4 - T.y))
    T.r += 2.5 * lisse(.015, .06, e)
    T.o *= 1 - .50 * np.exp(-(e / .018) ** 2)


@image("gravier", 4, 4, 48)
def _(T):
    """Gravier clair dessiné : petits cailloux ronds de trois tons."""
    T.fond("#b0a38c")
    n = 3600
    for k in range(n):
        x, y, r = T.g.uniform(0, 4), T.g.uniform(0, 4), T.g.uniform(.022, .046)
        i0, j0, s = int(x * T.d), int(y * T.d), int(r * T.d) + 2
        I, Jj = np.arange(i0 - s, i0 + s + 1), np.arange(j0 - s, j0 + s + 1)
        X, Y = np.meshgrid((I + .5) / T.d - x, (Jj + .5) / T.d - y)
        a = T.g.uniform(0, 3.1)
        d = np.hypot((X * math.cos(a) + Y * math.sin(a)), (-X * math.sin(a) + Y * math.cos(a)) * T.g.uniform(1, 1.45)) - r
        m = np.clip(.5 - d * T.d, 0, 1)
        g = np.ix_(Jj % T.H, I % T.W)
        c = hexa(("#c9bda5", "#bfb39b", "#d0c5ae", "#b6a991")[k % 4])
        T.c[g] = T.c[g] * (1 - m[..., None]) + c * m[..., None]
        T.r[g] = np.where(m > .4, 1.0 * np.sqrt(np.clip(1 - (d + r) ** 2 / (r * r + 1e-9), 0, 1)), T.r[g])
        T.o[g] = np.where(m > .4, 1, T.o[g] * (1 - .16 * np.clip(1 - np.abs(d) * T.d / 2.2, 0, 1)))


@image("pelouse", 4, 4, 48)
def _(T):
    """Gazon tondu : vert franc, touffes peintes en larges coups de pinceau."""
    T.fond("#8c9f56")
    T.c *= (1 + .16 * (T.bruit(4) - .5) + .10 * (T.bruit(14) - .5))[..., None]
    T.mele("#b3b36a", .35 * lisse(.58, .85, T.bruit(7)))
    for k in range(1700):
        x, y, l, a = T.g.uniform(0, 4), T.g.uniform(0, 4), T.g.uniform(.05, .11), T.g.uniform(-.5, .5)
        s = int(.13 * T.d) + 1
        i0, j0 = int(x * T.d), int(y * T.d)
        I, Jj = np.arange(i0 - s, i0 + s + 1), np.arange(j0 - s, j0 + s + 1)
        u, v = np.meshgrid((I + .5) / T.d - x, (Jj + .5) / T.d - y)
        p = u - a * v
        m = np.clip(1 - np.abs(p) * T.d / 1.5, 0, 1) * (np.abs(v) < l)
        g = np.ix_(Jj % T.H, I % T.W)
        T.c[g] *= (1 + (.17 if k % 2 else -.15) * m)[..., None]


@image("terre", 2, 2)
def _(T):
    """Paillis brun des massifs."""
    T.fond("#7a5b41")
    T.c *= (1 + .22 * (T.bruit(5) - .5) + .18 * (T.bruit(16) - .5))[..., None]
    T.r += 3 * T.bruit(15)


# ================================================================================================ bois, sols, murs
@image("bois", 2, 1)
def _(T):
    """Bois franc verni, fil couché (neutre, à teinter) : plateaux, meubles, portes."""
    T.fond("#f4ead9")
    T.veines(.11, 1, 9)
    T.veines(.05, 2, 26)


@image("planches", 2, 2)
def _(T):
    """Planches couchées, larges (neutre) : terrasse, caisses."""
    T.fond("#f2e8d8")
    T.veines(.10, 1, 16)
    T.lames(8, k=.055, joint=.011, h=2.2, sombre=.55, teinte=.02, abouts=1)


@image("parquet", 4, 4)
def _(T):
    """Parquet à larges lames, chêne doré."""
    T.fond("#b98a5e")
    T.veines(.075, 2, 40)
    T.lames(16, bord=.014, k=.06, joint=.007, h=1.3, sombre=.38, teinte=.02, abouts=2)


@image("mur_creme", 4, 4, 32)
def _(T):
    """Mur peint (neutre) : uni, à peine nuancé au rouleau."""
    T.fond("#fbf8f0")
    T.c *= (1 + .022 * (T.bruit(3) - .5))[..., None]


@image("lambris", 1, 1)
def _(T):
    """Lambris à rainures, debout (neutre)."""
    T.fond("#faf8f2")
    T.lames(5, axe="x", k=.012, joint=.010, h=2, sombre=.30, teinte=.004)


@image("lambris_bois", 2, 2)
def _(T):
    """Panneaux de bois debout (neutre, à teinter)."""
    T.fond("#f2e6d4")
    T.veines(.10, 1, 18, debout=True)
    T.lames(8, axe="x", k=.05, joint=.010, h=2, sombre=.5, teinte=.02)


@image("carreaux", 1, 1)
def _(T):
    """Crédence : carreaux biseautés, posés en quinconce, blanc crème."""
    T.fond("#efe9db")
    for j in range(8):
        for i in range(-1, 5):
            x0, y0 = i * .25 + (.125 if j % 2 else 0), j * .125
            d = T.rect(x0 + .004, y0 + .004, x0 + .246, y0 + .121, .01)
            T.pose(d, None, 2.2, .022)
    e = np.ones_like(T.x) * 9
    for j in range(8):
        for i in range(-1, 5):
            x0, y0 = i * .25 + (.125 if j % 2 else 0), j * .125
            e = np.minimum(e, T.rect(x0 + .004, y0 + .004, x0 + .246, y0 + .121, .01))
    T.mele("#c9c1b0", T.dans(-e - .001))


@image("tissu", 1, 1)
def _(T):
    """Toile de canapé (neutre) : trame douce."""
    T.fond("#f5f2ee")
    T.c *= (1 + .012 * np.sin(T.x * 2 * np.pi * 16) * np.sin(T.y * 2 * np.pi * 16) + .05 * (T.bruit(3) - .5))[..., None]


@image("tapis", 1, 1)
def _(T):
    """Tapis épais, uni (neutre) : côtes fines."""
    T.fond("#f4f0ea")
    v = .5 + .5 * np.cos(T.y * 2 * np.pi * 14)
    T.o *= .88 + .12 * v
    T.c *= (1 + .06 * (T.bruit(4) - .5))[..., None]


@image("rideau", 1, 2)
def _(T):
    """Rideau : larges plis tombants (neutre)."""
    T.fond("#f6f3ee")
    f = np.cos(T.x * 2 * np.pi * 4 + .35 * np.sin(T.y * 2 * np.pi * .5))
    T.o *= .74 + .30 * (.5 + .5 * f)
    T.c *= (1 + .02 * (T.bruit(3) - .5))[..., None]


# ================================================================================================ menuiseries
def _panneau(T, x0, y0, x1, y1, creux=3.0, b=.05):
    """Panneau mouluré : gorge, chanfrein, centre relevé."""
    d = T.rect(x0, y0, x1, y1)
    T.r -= creux * lisse(0, .018, -d)
    T.r += creux * 1.1 * lisse(b, b + .035, -d)
    T.o *= 1 - .22 * np.exp(-((d + .010) / .012) ** 2)


@image("porte_bois", 1.25, 2.375, 96)
def _(T):
    """Porte d'entrée en bois verni : deux grands panneaux, moulure, poignée à part."""
    T.fond("#a9713c")
    m = (T.x < .17) | (T.x > 1.08)
    m = m | (np.abs(T.y - 1.19) < 1.03) & (np.abs(T.y - 1.32) > .09)
    a, r = T.c.copy(), T.r.copy()
    T.veines(.10, 1, 20, debout=True)
    c1, r1, T.c, T.r = T.c, T.r, a, r
    T.veines(.10, 1, 22)
    T.c, T.r = np.where(m[..., None], c1, T.c), np.where(m, r1, T.r)
    _panneau(T, .18, .20, 1.07, 1.22, 4, .07)
    _panneau(T, .18, 1.42, 1.07, 2.15, 4, .07)
    for x in (.17, 1.08):
        T.rainure(T.x - x, .005, .8, .25)
    e = np.minimum(np.minimum(T.x, 1.25 - T.x), np.minimum(T.y, 2.375 - T.y))
    T.o *= .80 + .20 * lisse(0, .05, e)


@image("porte_blanche", 1.25, 2.375, 64)
def _(T):
    """Porte intérieure moulurée, quatre panneaux (neutre)."""
    T.fond("#f7f5ef")
    for x0, x1 in ((.14, .57), (.68, 1.11)):
        _panneau(T, x0, .16, x1, 1.15, 3, .05)
        _panneau(T, x0, 1.36, x1, 2.20, 3, .05)
    e = np.minimum(np.minimum(T.x, 1.25 - T.x), np.minimum(T.y, 2.375 - T.y))
    T.o *= .84 + .16 * lisse(0, .03, e)


@image("porte_garage", 1.125, .75)
def _(T):
    """Porte de garage : un panneau embouti d'une section (neutre)."""
    T.fond("#f6f4ee")
    _panneau(T, .10, .11, 1.025, .64, 4, .05)
    T.o *= 1 - .45 * np.exp(-(np.minimum(T.y, .75 - T.y) / .010) ** 2)
    T.r += 2 * lisse(0, .03, np.minimum(T.y, .75 - T.y))


@image("persienne", .5, 1)
def _(T):
    """Lamelles de persienne (neutre), à encadrer par le modèle."""
    T.fond("#f5f3ec")
    v = (T.y * 12) % 1
    T.o *= 1 - .55 * np.exp(-v / .22) + .0 * v
    T.r += 4 * v


@image("grille", .5, .5)
def _(T):
    """Grille d'aération : lames couchées, sombres entre elles."""
    T.fond("#f2f0e9")
    v = (T.y * 16) % 1
    T.o *= 1 - .62 * lisse(.45, .15, v)
    T.r += 3 * v


@image("store", 1, 1)
def _(T):
    """Store vénitien clair, lames couchées, deux échelles."""
    T.fond("#f3ead2")
    v = (T.y * 12) % 1
    T.o *= 1 - .40 * np.exp(-v / .18)
    T.r += 3 * v
    for x in (.18, .82):
        T.mele("#cdbf9f", np.exp(-((T.x - x) / .012) ** 2))


@image("vitre", 2, 2, 32, "vitre")
def _(T):
    """Vitre : bleu très clair, deux larges reflets peints en biais ; presque transparente."""
    T.fond("#cfe3ef")
    k = T.x + T.y
    r = lisse(.06, .0, np.abs(k - 1.35) - .16) + .8 * lisse(.05, 0, np.abs(k - 1.85) - .06)
    T.a = .10 + .16 * np.clip(r, 0, 1)
    T.mele("#ffffff", r)


# ================================================================================================ objets
@image("facade_meuble", 1, 1)
def _(T):
    """Façade de meuble de cuisine : cadre et panneau plat (neutre)."""
    T.fond("#f7f5ef")
    d = T.rect(.13, .13, .87, .87)
    T.r -= 3.5 * lisse(0, .012, -d)
    T.o *= 1 - .25 * np.exp(-((d + .008) / .012) ** 2)
    e = np.minimum(np.minimum(T.x, 1 - T.x), np.minimum(T.y, 1 - T.y))
    T.o *= 1 - .55 * np.exp(-(e / .010) ** 2)
    T.r += 1.5 * lisse(.0, .03, e)


@image("four", 1, 1)
def _(T):
    """Devant de cuisinière : bandeau d'acier, boutons, vitre du four."""
    T.fond("#d9dcdd")
    T.c *= (1 + .05 * (1 - T.y))[..., None]
    T.pose(T.rect(.10, .30, .90, .80, .04), "#23272c", -3, .015)
    k = T.x + T.y * .7
    T.mele("#55616b", .5 * lisse(.05, 0, np.abs(k - .95) - .07) * T.dans(T.rect(.13, .33, .87, .77, .03)))
    for i in range(5):
        T.pose(T.rond(.18 + i * .16, .13, .042), "#3a3f45", 4, .02, ombre=.3)
    T.rainure(T.y - .235, .008, 1.5, .4)
    T.rainure(T.y - .88, .008, 1.5, .4)


@image("plaques", 1, 1)
def _(T):
    """Dessus de cuisinière : verre noir, quatre foyers."""
    T.fond("#2b3036")
    for x in (.28, .72):
        for y in (.30, .70):
            for r in (.15, .09):
                T.mele("#7c858c", .8 * np.exp(-((np.hypot(T.x - x, T.y - y) - r) / .008) ** 2))
    e = np.minimum(np.minimum(T.x, 1 - T.x), np.minimum(T.y, 1 - T.y))
    T.mele("#c9cdcf", lisse(.03, .02, e))


@image("plan_bleu", 2, 1.25, 96)
def _(T):
    """Le plan de la base, déroulé : bleu franc, quadrillage, tracé blanc d'une maison (dessin à nous)."""
    T.fond("#3f74b8")
    T.c *= (1 + .07 * (T.bruit(2) - .5))[..., None]
    for p, k in ((.0625, .16), (.25, .22)):
        for q in (T.x, T.y):
            T.mele("#a9cbec", k * np.exp(-((np.abs((q / p + .5) % 1 - .5) * p) / .0045) ** 2))

    def trait(x0, y0, x1, y1, e=.006, k=.95):
        d = np.hypot(np.maximum(np.maximum(x0 - T.x, T.x - x1), 0), np.maximum(np.maximum(y0 - T.y, T.y - y1), 0))
        T.mele("#eef6ff", k * np.clip(1.2 - d / e, 0, 1))
    for l in ((.45, .35, 1.45, .35), (.45, .35, .45, .95), (.45, .95, .78, .95), (.78, .82, .78, .95), (.78, .82, 1.12, .82), (1.12, .82, 1.12, .95), (1.12, .95, 1.45, .95), (1.45, .35, 1.45, .95), (.78, .35, .78, .70), (1.12, .35, 1.12, .55), (1.12, .68, 1.12, .82), (1.12, .55, 1.45, .55)):
        trait(*l)
    for l in ((.25, .15, 1.75, .15), (.25, 1.12, 1.75, 1.12), (.25, .15, .25, 1.12), (1.75, .15, 1.75, 1.12)):
        trait(*l, e=.004, k=.7)
    for x, y, r in ((.62, .55, .07), (.33, .28, .05), (1.62, .95, .06), (1.60, .30, .05), (.34, 1.02, .05)):
        T.mele("#eef6ff", .8 * np.exp(-((T.rond(x, y, r)) / .006) ** 2))
    trait(1.50, 1.02, 1.72, 1.03), trait(1.50, 1.07, 1.66, 1.08)
    T.a[:] = 1


@image("ecran", 1, .625, 96)
def _(T):
    """Écran allumé : fond d'écran de collines (dessin à nous)."""
    T.fond("#8fd0ea")
    T.mele("#eaf7fb", lisse(.35, 0, np.abs(T.y - .32)))
    for y, a, c, f in ((.36, .05, "#5aa39a", 5), (.45, .05, "#2f7f84", 7.5), (.54, .04, "#1e5766", 4)):
        T.mele(c, T.dans(y + a * np.sin(T.x * f + y * 9) - T.y))


@image("livres", 1, .375, 96)
def _(T):
    """Une rangée de livres : dos unis, deux filets."""
    x = 0
    cs = ["#a8483c", "#e1c477", "#3e6a86", "#e9e0cc", "#5b7c54", "#31485e", "#c98a4a", "#8a3f4a"]
    T.fond("#2b211a")
    k = 0
    while x < .97:
        l = min(T.g.uniform(.055, .10), 1 - x)
        h = T.g.uniform(.27, .36)
        T.pose(T.rect(x + .003, .375 - h, x + l - .003, .39, .008), cs[k % 8], 3, .018)
        for y in (.06, h - .07):
            T.mele("#f4e6c0", .7 * T.dans(T.rect(x + .01, .375 - h + y, x + l - .01, .375 - h + y + .012)))
        x, k = x + l, k + 1


@image("tableau", 1, .75, 96)
def _(T):
    """Tableau : un paysage au soleil couchant, en aplats."""
    T.fond("#f0c98a")
    T.mele("#e9a36c", lisse(.25, .55, T.y))
    T.mele("#fff2cf", T.dans(T.rond(.68, .30, .08)))
    for y, a, f, p, c in ((.42, .05, 6, 0, "#b56a52"), (.52, .06, 4, 2, "#7d4a4c"), (.62, .03, 8, 1, "#3f3a4a")):
        T.mele(c, T.dans(y + a * np.sin(T.x * f + p) - T.y))


@image("eau", 1, 1, 32)
def _(T):
    T.fond("#8ab4c4")


@image("solaire", 1, .5, 96)
def _(T):
    """Panneau solaire : cellules bleu nuit, filets d'argent."""
    T.fond("#25426f")
    T.c *= (1.15 - .3 * T.y)[..., None]
    for q, p in ((T.x, .1667), (T.y, .1667)):
        T.mele("#b9c9d8", .8 * np.exp(-((np.abs((q / p + .5) % 1 - .5) * p) / .004) ** 2))


@image("tole_onde", 1, 1)
def _(T):
    """Flanc de caravane : côtes d'aluminium couchées, peint (neutre)."""
    T.fond("#f3f1ea")
    v = (T.y * 6) % 1
    T.o *= .80 + .24 * (.5 + .5 * np.cos((v - .32) * 2 * np.pi))
    T.o *= 1 - .22 * np.exp(-np.minimum(v, 1 - v) / .05)


@image("frigo", 1, 2)
def _(T):
    """Réfrigérateur : deux portes bombées (neutre)."""
    T.fond("#f6f4ee")
    for y0, y1 in ((.03, .62), (.66, 1.95)):
        d = T.rect(.03, y0, .97, y1, .05)
        T.r += 4 * lisse(0, .05, -d)
    T.o *= 1 - .55 * np.exp(-((T.y - .64) / .014) ** 2)


@image("boitier", .5, .75, 96)
def _(T):
    """Boîtier à fusibles fermé : gris clair, voyants, éclair jaune."""
    T.fond("#aeb5b8")
    T.pose(T.rect(.05, .05, .45, .70, .03), "#c0c6c8", 3, .02)
    T.pose(T.rect(.10, .12, .40, .28, .02), "#20272b", -2, .012)
    for x, c in ((.16, "#7be36c"), (.25, "#7be36c"), (.34, "#e6d35a")):
        T.pose(T.rond(x, .20, .024), c, 2, .01)
    T.pose(T.rect(.15, .38, .35, .58, .02), "#e8c33e", 1, .01)
    p = [(.27, .40), (.20, .50), (.25, .50), (.23, .56), (.31, .47), (.255, .47)]
    im = Image.new("L", (T.W * 4, T.H * 4))
    ImageDraw.Draw(im).polygon([(x * T.d * 4, y * T.d * 4) for x, y in p], fill=255)
    T.mele("#23272a", np.asarray(im.resize((T.W, T.H), Image.LANCZOS)) / 255)


@image("marque", 1, 1, 64, "decoupe")
def _(T):
    """Place vide au sol : cadre à pans coupés et une croix, à poser sur le plancher."""
    d = np.abs(T.rect(.05, .05, .95, .95, .06)) - .022
    coin = (np.abs(T.x - .5) > .22) & (np.abs(T.y - .5) > .22)
    plus = np.minimum(np.maximum(np.abs(T.x - .5) - .10, np.abs(T.y - .5) - .020), np.maximum(np.abs(T.y - .5) - .10, np.abs(T.x - .5) - .020))
    T.fond("#f6e7a8")
    T.a = ((((d < 0) & coin) | (plus < 0)) * 1.0)


# ================================================================================================ plantes
def _feuille(T, x0, y0, x1, y1, l, c1, c2, courbe=0.0, nerf=True):
    """Une feuille pointue de (x0, y0) à (x1, y1), large de l."""
    n = np.hypot(x1 - x0, y1 - y0)
    ux, uy = (x1 - x0) / n, (y1 - y0) / n
    s, w = ((T.x - x0) * ux + (T.y - y0) * uy) / n, -(T.x - x0) * uy + (T.y - y0) * ux
    w = w - courbe * np.sin(np.clip(s, 0, 1) * np.pi)
    e = l / 2 * np.sin(np.clip(s, 0, 1) ** .75 * np.pi) ** .8
    m = (np.abs(w) < e) & (s > 0) & (s < 1)
    k = np.clip(.5 + w / l, 0, 1)
    c = hexa(c1) * (1 - k[..., None]) + hexa(c2) * k[..., None]
    c = c * (.82 + .26 * np.clip(s, 0, 1))[..., None]
    if nerf:
        c = c * (1 - .18 * np.exp(-(w / .010) ** 2))[..., None]
    T.c = np.where(m[..., None], c, T.c)
    T.a = np.where(m, 1.0, T.a)


@image("buisson", 1, 1, 64, "decoupe")
def _(T):
    """Rameau de massif, feuilles rondes (neutre, à teinter)."""
    T.a[:] = 0
    T.fond("#8f8f8f")
    for k in range(70):
        a, r = T.g.uniform(0, 2 * np.pi), .40 * math.sqrt(T.g.random())
        x, y = .5 + r * math.cos(a), .5 + r * math.sin(a)
        b = a + T.g.uniform(-.7, .7)
        v = T.g.uniform(.66, 1.0) * (.72 + .28 * k / 70)
        _feuille(T, x, y, x + .15 * math.cos(b), y + .15 * math.sin(b), .095, (v, v, v), (v * .80, v * .80, v * .80))


@image("herbes", 1, 1, 64, "decoupe")
def _(T):
    """Touffe de graminées blondes."""
    T.a[:] = 0
    T.fond("#c9b46a")
    for k in range(34):
        x = T.g.uniform(.34, .66)
        q = T.g.uniform(-.42, .42)
        c = ("#d9c67c", "#b9a759", "#a7a452", "#e5d592")[k % 4]
        _feuille(T, x, 1.03, x + q, T.g.uniform(.05, .45), .040, c, c, q * .10, False)


@image("agave", 1, 1, 64)
def _(T):
    """Feuille charnue (neutre) : centre clair, bord jaune ; le modèle lui donne sa forme."""
    T.fond("#6f9a4a")
    d = np.abs(T.x - .5) * 2
    T.c *= (1.16 - .34 * d)[..., None]
    T.mele("#cdd68a", lisse(.84, .94, d))
    T.c *= (.72 + .36 * lisse(1, .2, T.y))[..., None]


@image("haie", 2, 2, 48)
def _(T):
    """Haie taillée : petites feuilles peintes, trois verts."""
    T.fond("#3f6132")
    for k in range(1300):
        x, y, a = T.g.uniform(0, 2), T.g.uniform(0, 2), T.g.uniform(0, 6.28)
        r = T.g.uniform(.05, .085)
        i0, j0, s = int(x * T.d), int(y * T.d), int(r * 1.4 * T.d) + 2
        I, Jj = np.arange(i0 - s, i0 + s + 1), np.arange(j0 - s, j0 + s + 1)
        u, v = np.meshgrid((I + .5) / T.d - x, (Jj + .5) / T.d - y)
        d = np.hypot((u * math.cos(a) + v * math.sin(a)) * .7, (-u * math.sin(a) + v * math.cos(a)) * 1.5) - r
        m = np.clip(.5 - d * T.d, 0, 1)[..., None]
        g = np.ix_(Jj % T.H, I % T.W)
        c = hexa(("#4f7a3c", "#62904a", "#456b36", "#79a558")[k % 4])
        T.c[g] = T.c[g] * (1 - m) + c * m
        T.o[g] = T.o[g] * (1 - m[..., 0]) + m[..., 0] * (.80 + .25 * np.clip(-d / r, 0, 1))


def toutes():
    """{nom: (pixels, (largeur, hauteur), genre)}"""
    o = {}
    for k, (n, (p, l, h, d, genre)) in enumerate(IMAGES.items()):
        T = Toile(l, h, d, 100 + k)
        p(T)
        c = np.concatenate([T.rendu(), T.a[..., None]], -1)
        if genre == "decoupe":                                           # la couleur du plein déborde dans le vide : pas de liseré
            m = T.a > .5
            f = gaussian_filter(c[..., :3] * m[..., None], (4, 4, 0)) / (gaussian_filter(m * 1.0, 4)[..., None] + 1e-6)
            c[..., :3] = np.where(m[..., None], c[..., :3], np.clip(f, 0, 1))
        o[n] = (c.astype(np.float32), (l, h), genre)
    return o


if __name__ == "__main__":
    import sys
    t = toutes()
    W = 1900
    x = y = 0
    lieux = []
    for n, (a, _, g) in t.items():
        b = Image.fromarray((a * 255).astype(np.uint8), "RGBA")
        b.thumbnail((256, 256))
        if x + 262 > W:
            x, y = 0, y + 284
        lieux.append((n, b, x, y))
        x += 262
    im = Image.new("RGB", (W, y + 284), (120, 120, 124))
    d = ImageDraw.Draw(im)
    for n, b, x, y in lieux:
        im.paste(b, (x, y), b)
        d.text((x + 4, y + 260), n, (255, 255, 255))
    im.save(sys.argv[1])
    print(sum(a.shape[0] * a.shape[1] for a, *_ in t.values()) / 2048 ** 2, "planche de 2048")
