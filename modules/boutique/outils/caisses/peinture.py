"""Matières peintes des caisses du spawn : marbre, laiton, laque, velours, bois, béton, briques, verre, enseignes.

Chaque caisse a une image de 1024 x 1024 découpée en tuiles (mesh/Mat.java). On peint chaque tuile au double de sa taille, puis on la
réduit. Toutes les matières se raccordent à leurs bords (le bruit est périodique) : aucune couture quand une tuile se répète.
"""
import os
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

RACINE = Path(__file__).resolve().parents[4]
POLICES = RACINE / "modules/noyau/src/client/resources/assets/heraliz_noyau/font"
SORTIE = RACINE / "modules/boutique/src/client/resources/assets/heralizcrates/textures/crate"
# photos CC0 (domaine public) d'ambientCG, 1024 points : Wood049, Wood060, Concrete030, chacune dans son dossier. Prises dans le dossier
# donné par la variable MATIERES, sinon work/matieres/ (jamais dans Git) ; modules/bases/outils/objets_v4/matieres.py sait les télécharger.
PHOTOS = Path(os.environ.get("MATIERES") or RACINE / "work" / "matieres")
D = 2   # la peinture est faite au double de la taille finale

# tuiles de l'atlas : x, y, largeur, hauteur (mesh/Mat.java)
TUILES = {"MAIN": (0, 0, 512, 512), "MAIN2": (512, 0, 512, 512), "TRIM": (0, 512, 256, 256), "ACCENT": (256, 512, 256, 256), "EMBLEM": (512, 512, 256, 256),
          "LOCK": (768, 512, 256, 256), "DECAL_A": (0, 768, 256, 256), "DECAL_B": (256, 768, 256, 256), "INTERIOR": (512, 768, 256, 256), "GEM": (768, 768, 128, 128),
          "DARK": (896, 768, 128, 128), "SPECIAL": (768, 896, 128, 128), "WHITE": (896, 896, 128, 128)}


def rvb(*c):
    if len(c) == 1 and isinstance(c[0], str):
        h = c[0].lstrip("#")
        c = [int(h[i:i + 2], 16) for i in (0, 2, 4)]
    return np.array(c, np.float32) / 255


def doux(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def mel(a, b, m):
    m = m[..., None] if np.ndim(m) == 2 else m
    return a * (1 - m) + b * m


def _reseau(h, w, fy, fx, g):
    t = np.random.default_rng(g).random((fy, fx)).astype(np.float32)
    y, x = (np.arange(h) + .5) * fy / h, (np.arange(w) + .5) * fx / w
    iy, ix = np.floor(y).astype(int), np.floor(x).astype(int)
    v, u = y - iy, x - ix
    v, u = (v * v * (3 - 2 * v))[:, None], (u * u * (3 - 2 * u))[None]
    a, b = t[iy % fy][:, ix % fx], t[iy % fy][:, (ix + 1) % fx]
    c, d = t[(iy + 1) % fy][:, ix % fx], t[(iy + 1) % fy][:, (ix + 1) % fx]
    return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v


def bruit(h, w, fy, fx, g, o=4, gain=.5):
    """Bruit doux entre 0 et 1, qui se raccorde."""
    r, amp, tot = 0, 1.0, 0.0
    fy, fx = min(fy, h // 2), min(fx, w // 2)
    for k in range(o):
        a, b = fy * 2 ** k, fx * 2 ** k
        if a > h // 2 or b > w // 2:
            break
        r = r + amp * _reseau(h, w, a, b, g * 97 + k)
        tot += amp
        amp *= gain
    return r / tot


def flou(a, s):
    """Flou gaussien qui se raccorde (s en points)."""
    h, w = a.shape[:2]
    k = np.exp(-2 * (np.pi * s) ** 2 * (np.fft.fftfreq(h)[:, None] ** 2 + np.fft.rfftfreq(w)[None] ** 2))
    if a.ndim == 3:
        return np.dstack([np.fft.irfft2(np.fft.rfft2(a[..., i]) * k, (h, w)) for i in range(a.shape[2])]).astype(np.float32)
    return np.fft.irfft2(np.fft.rfft2(a) * k, (h, w)).astype(np.float32)


def relief(c, h, force=1.0, lum=(-.40, -.72, .80), brille=0.0, dur=24):
    """Éclaire une couleur par un relief (h en points de peinture) : lumière d'en haut à gauche, reflet éventuel."""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / 2
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / 2
    L = np.array(lum) / np.linalg.norm(lum)
    n = 1 / np.sqrt(gx * gx + gy * gy + 1)
    d = (-gx * L[0] - gy * L[1] + L[2]) * n / L[2]
    r = c * np.clip(1 + (d - 1) * force, .25, 1.9)[..., None]
    if brille:
        H = L + np.array([0, 0, 1])
        H /= np.linalg.norm(H)
        s = np.clip((-gx * H[0] - gy * H[1] + H[2]) * n, 0, 1) ** dur
        r = r + (brille * np.clip(s - .1, 0, 1))[..., None]
    return r


def grille(h, w):
    y, x = np.mgrid[0:h, 0:w]
    return (x + .5) / w, (y + .5) / h


# ------------------------------------------------------------------------------------------------ matières
def marbre(h, w, fond, veine, g, force=1.0, finesse=1.0, eclat=None):
    """Marbre poli : nuages doux, grandes veines obliques qui naissent et s'effacent (jamais de lignes fermées)."""
    x, y = grille(h, w)
    n1, n2, n3 = bruit(h, w, 2, 2, g, 6, .46), bruit(h, w, 2, 2, g + 1, 6, .46), bruit(h, w, 4, 4, g + 2, 3)
    c = np.ones((h, w, 3), np.float32) * fond
    c = c * (1 + (n1 - .5) * .10)[..., None]
    for i, (kx, ky, a, l, k) in enumerate(((2, 1, 5.2, .060, 1.0), (1, -2, 4.6, .034, .60), (3, 2, 5.6, .024, .42))):
        s = np.abs(np.sin(np.pi * (kx * x + ky * y) + a * (n2 if i % 2 == 0 else n1) + i * 1.7))
        fo = doux(.40, .66, np.roll(n3, 211 * (i + 1) * h // 1024, i % 2))
        halo = np.exp(-(s / (l * 3.4 * finesse)) ** 1.1) * .42
        coeur = np.exp(-(s / (l * .42 * finesse)) ** 1.2)
        c = mel(c, veine, np.clip((halo + coeur * .85) * fo * k * force, 0, 1))
        if eclat is not None:
            c = mel(c, eclat, np.clip(np.exp(-(s / (l * .16 * finesse)) ** 2) * fo * k * force, 0, 1) * .8)
    return c


def laiton(h, w, g, base=(246, 198, 100), brosse=.028, sens=0):
    """Laiton brossé : fil fin dans un sens, nuances chaudes très douces."""
    b = rvb(*base)
    f = bruit(h, w, 160, 3, g, 2) if sens == 0 else bruit(h, w, 3, 160, g, 2)
    n = bruit(h, w, 3, 3, g + 1, 2)
    c = np.ones((h, w, 3), np.float32) * b
    c = c * (1 + (f - .5) * brosse * 2 + (n - .5) * .14)[..., None]
    return mel(c, rvb(255, 232, 170), doux(.62, .95, n) * .30)


def laque(h, w, couleur, g, reflet=.10):
    """Métal laqué : couleur franche, léger reflet oblique, aucune tache."""
    x, y = grille(h, w)
    c = np.ones((h, w, 3), np.float32) * np.asarray(couleur, np.float32)
    n = bruit(h, w, 2, 2, g, 2)
    c = c * (1 + (n - .5) * .10)[..., None]
    b = .5 + .5 * np.cos(2 * np.pi * (x + y))
    return c + (reflet * b ** 6)[..., None] * (.35 + .65 * np.asarray(couleur, np.float32))


def velours(h, w, couleur, g):
    """Velours ras à plat : poil fin, reflets doux."""
    n, f = bruit(h, w, 3, 3, g, 3), bruit(h, w, 90, 90, g + 1, 2)
    c = np.ones((h, w, 3), np.float32) * np.asarray(couleur, np.float32)
    return c * (1 + (n - .5) * .22 + (f - .5) * .16)[..., None]


def drape(h, w, couleur, g, plis=8, profond=1.0, evase=.35, clair=None):
    """Velours tombant en plis ronds : crêtes satinées, creux profonds ; les plis s'ouvrent vers le bas."""
    x, y = grille(h, w)
    n1, n2 = bruit(h, w, 2, max(2, plis // 2), g, 2), bruit(h, w, 2, plis, g + 1, 2)
    ph = 2 * np.pi * (plis * x) + (n1 - .5) * (2.0 + evase * 6 * y)
    s = np.sin(ph) + .35 * np.sin(2 * ph + 1.3 + n2 * 3)
    v = .5 + .5 * np.clip(s / 1.25, -1, 1)
    creux = v ** .85
    c = np.ones((h, w, 3), np.float32) * np.asarray(couleur, np.float32)
    c = c * (1 - .72 * profond * (1 - creux))[..., None]
    satin = np.exp(-((v - .86) / .13) ** 2)                                  # le velours s'éclaire au bord du pli
    c = mel(c, np.asarray(couleur if clair is None else clair, np.float32), satin * (.55 if clair is not None else 0))
    f = bruit(h, w, 8, 200, g + 2, 1)
    return c * (1 + (f - .5) * .10)[..., None]


def photo(nom, h, w, teinte=None, k=1.0, contraste=1.0, tourne=False, zoom=1.0, x0=0, y0=0):
    """Photo CC0 remise à la bonne taille ; teinte = couleur moyenne voulue."""
    d = PHOTOS / nom
    if not d.is_dir():
        raise SystemExit(f"photo absente : {d} (voir PHOTOS dans peinture.py)")
    im = Image.open(next(d.glob("*Color*"))).convert("RGB")
    if tourne:
        im = im.transpose(Image.ROTATE_90)
    if zoom != 1:
        l = int(1024 / zoom)
        im = im.crop((x0, y0, x0 + l, y0 + l))
    a = np.asarray(im.resize((w, h), Image.LANCZOS), np.float32) / 255
    m = a.mean((0, 1))
    if teinte is not None:
        lum = a.mean(-1, keepdims=True) / m.mean()
        t = np.asarray(teinte, np.float32)
        a = mel(a, (1 + (lum - 1) * contraste) * t, np.full(a.shape[:2], k, np.float32))
    elif contraste != 1:
        a = m + (a - m) * contraste
    return np.clip(a, 0, 1)


def briques(h, w, g, rangs=14, cols=5, teintes=((150, 62, 44), (128, 48, 36), (170, 78, 52), (112, 44, 36)), joint=(176, 168, 156), ep=.075):
    """Mur de briques : appareil décalé, arêtes arrondies, joints en creux, nuances d'une brique à l'autre."""
    x, y = grille(h, w)
    r = np.floor(y * rangs)
    u = x * cols + .5 * (r % 2)
    k = np.floor(u) % cols
    fu, fv = u - np.floor(u), y * rangs - r
    rg = np.random.default_rng(g)
    choix, val = rg.integers(0, len(teintes), (rangs, cols)), rg.uniform(.84, 1.14, (rangs, cols))
    ri, ki = r.astype(int) % rangs, k.astype(int)
    T = np.stack([rvb(*t) for t in teintes])
    c = T[choix[ri, ki]] * val[ri, ki][..., None]
    ry = (h / rangs) / (w / cols)
    n = bruit(h, w, 24, 24, g + 1, 4)
    e = ep * (1 + (n - .5) * .5)
    dx, dy = np.minimum(fu, 1 - fu) / ry, np.minimum(fv, 1 - fv)
    q = np.minimum(dx, dy) - e
    m = doux(0, .07, q)
    grain = bruit(h, w, 60, 60, g + 2, 3)
    c = c * (1 + (grain - .5) * .34 + (n - .5) * .22)[..., None]
    j = np.ones_like(c) * rvb(*joint) * (1 + (grain - .5) * .20)[..., None]
    H = m * 5.5 * (h / 1024) + (grain - .5) * 1.4 * m
    return relief(mel(j, c, m), flou(H, 1.2 * h / 1024), .95)


def beton(h, w, g, teinte=(170, 168, 162), dalles=0, joint=.006):
    c = photo("Concrete030", h, w, rvb(*teinte), .92, .8)
    H = np.zeros((h, w), np.float32)
    if dalles:
        x, y = grille(h, w)
        d = np.minimum(np.abs((x * dalles) % 1 - .5), np.abs((y * dalles) % 1 - .5))
        d = .5 - np.maximum(np.abs((x * dalles) % 1 - .5), np.abs((y * dalles) % 1 - .5))
        m = doux(joint * dalles * 1.6, joint * dalles * .4, d)
        c = c * (1 - .62 * m)[..., None]
        H = -flou(m, 1.5) * 6
    return relief(c, H, .8) if dalles else c


# ------------------------------------------------------------------------------------------------ dessin net (texte, symboles)
def police(taille, gras=True):
    return ImageFont.truetype(str(POLICES / ("dmsans_bold.ttf" if gras else "dmsans_medium.ttf")), taille)


class Dessin:
    """Masque dessiné au trait net (4 fois plus fin), à poser sur une matière."""

    def __init__(self, h, w, f=2):
        self.h, self.w, self.f = h, w, f
        self.im = Image.new("L", (w * f, h * f), 0)
        self.d = ImageDraw.Draw(self.im)

    def _p(self, pts):
        return [(x * self.w * self.f, y * self.h * self.f) for x, y in pts]

    def poly(self, pts, v=255):
        self.d.polygon(self._p(pts), fill=v)
        return self

    def rect(self, x0, y0, x1, y1, r=0, v=255):
        a, b = self._p([(x0, y0), (x1, y1)])
        self.d.rounded_rectangle([a, b], radius=r * self.h * self.f, fill=v)
        return self

    def rond(self, x, y, rx, ry=None, v=255):
        ry = rx * self.w / self.h if ry is None else ry
        a, b = self._p([(x - rx, y - ry), (x + rx, y + ry)])
        self.d.ellipse([a, b], fill=v)
        return self

    def ligne(self, pts, e, v=255):
        self.d.line(self._p(pts), fill=v, width=max(1, int(e * self.h * self.f)), joint="curve")
        return self

    def etoile(self, x, y, r, v=255, n=5, creux=.42, tourne=0):
        a = [(np.pi * i / n - np.pi / 2 + tourne) for i in range(2 * n)]
        q = self.w / self.h
        return self.poly([(x + np.cos(t) * r * (1 if i % 2 == 0 else creux) / q, y + np.sin(t) * r * (1 if i % 2 == 0 else creux)) for i, t in enumerate(a)], v)

    def texte(self, s, x, y, hauteur, largeur=None, esp=0.0, gras=True, v=255):
        """Texte centré en (x, y), hauteur des capitales et largeur maximale en parts de la tuile (étiré ou resserré pour la remplir)."""
        t = int(hauteur * self.h * self.f / .70)
        p = police(t, gras)
        l = sum(p.getlength(ch) for ch in s) + esp * t * (len(s) - 1)
        im = Image.new("L", (int(l) + 8, int(t * 1.4)), 0)
        d = ImageDraw.Draw(im)
        cx = 4.0
        for ch in s:
            d.text((cx, 0), ch, font=p, fill=v)
            cx += p.getlength(ch) + esp * t
        b = im.getbbox()
        im = im.crop(b)
        L = int((largeur * self.w * self.f) if largeur else im.width)
        H = int(hauteur * self.h * self.f * (b[3] - b[1]) / (.70 * t))
        im = im.resize((max(1, L), max(1, H)), Image.LANCZOS)
        q = Image.new("L", self.im.size, 0)
        q.paste(im, (int(x * self.w * self.f - L / 2), int(y * self.h * self.f - H / 2)))
        self.im = Image.fromarray(np.maximum(np.asarray(self.im), np.asarray(q)))
        self.d = ImageDraw.Draw(self.im)
        return self

    def m(self):
        return np.asarray(self.im.resize((self.w, self.h), Image.LANCZOS), np.float32) / 255


def pose_relief(c, m, couleur, haut=3.0, ombre=.45, brille=.25):
    """Pose un motif en relief (lettres de laiton...) : matière, arêtes éclairées, ombre portée."""
    o = np.roll(flou(m, 5), (6, 4), (0, 1)) * (1 - m)
    c = c * (1 - np.clip(o * 1.3, 0, 1) * ombre)[..., None]
    f = np.asarray(couleur, np.float32)
    if f.ndim == 1:
        f = np.ones_like(c) * f
    return mel(c, relief(f, flou(m, 1.6) * haut * 2, 1.0, brille=brille), m)


# ------------------------------------------------------------------------------------------------ atlas
class Atlas:
    """Image d'une caisse : on pose des tuiles peintes ; transparence et lumière à part."""

    def __init__(self):
        self.c = np.zeros((1024 * D, 1024 * D, 3), np.float32)
        self.a = np.ones((1024 * D, 1024 * D), np.float32)
        self.l = np.zeros((1024 * D, 1024 * D, 3), np.float32)
        self.gardees = []

    def taille(self, t):
        x, y, w, h = TUILES[t] if isinstance(t, str) else t
        return h * D, w * D

    def pose(self, t, c, alpha=None, lueur=None):
        x, y, w, h = (v * D for v in (TUILES[t] if isinstance(t, str) else t))
        self.c[y:y + h, x:x + w] = np.clip(c, 0, 1)
        if alpha is not None:
            self.a[y:y + h, x:x + w] = np.clip(alpha, 0, 1)
        if lueur is not None:
            self.l[y:y + h, x:x + w] = np.clip(lueur, 0, 1)
        return self

    def garde(self, nom, *tuiles):
        """Tuiles reprises telles quelles, au point près, de l'image déjà en place (chiffres du compteur, tampon... jamais repeints)."""
        a, l = Image.open(SORTIE / f"{nom}.png").convert("RGBA"), Image.open(SORTIE / f"{nom}_glow.png").convert("RGB")
        for t in tuiles:
            x, y, w, h = TUILES[t] if isinstance(t, str) else t
            b = (x, y, x + w, y + h)
            self.gardees.append((b, a.crop(b), l.crop(b)))
        return self

    def ecrire(self, nom, dossier=None, alpha=True):
        d = Path(dossier or SORTIE)
        d.mkdir(parents=True, exist_ok=True)
        def petit(a):
            return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)
        im = petit(self.c)
        if alpha:
            im = im.convert("RGBA")
            im.putalpha(petit(self.a))
        li = petit(self.l)
        for b, c, l in self.gardees:
            im.paste(c.convert(im.mode), b[:2])
            li.paste(l, b[:2])
        im.save(d / f"{nom}.png", optimize=True)
        li.save(d / f"{nom}_glow.png", optimize=True)
        print("écrit", nom, (d / f"{nom}.png").stat().st_size, (d / f"{nom}_glow.png").stat().st_size)
