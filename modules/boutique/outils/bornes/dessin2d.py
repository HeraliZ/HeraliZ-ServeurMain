"""Outils de dessin des atlas des bornes : images en tableaux numpy (0..1), flous, dégradés, ombres portées, tuiles de symboles,
textes en relief, plaques et tôles éclairées (classe `Relief` : une carte de hauteur, des couleurs, des métaux)."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ICI = os.path.dirname(os.path.abspath(__file__))
POLICES = os.path.join(ICI, "../../../noyau/src/client/resources/assets/heraliz_noyau/font")
OSWALD = os.path.join(POLICES, "oswald_bold.ttf")
DMSANS = os.path.join(POLICES, "dmsans_bold.ttf")
SERIF = "/usr/share/fonts/truetype/freefont/FreeSerifBold.ttf"


def rgb(c):
    return np.array([(c >> 16) & 255, (c >> 8) & 255, c & 255], np.float32) / 255


def lire(chemin, taille=None):
    im = Image.open(chemin).convert("RGBA")
    if taille:
        # réduction sur couleurs prémultipliées : pas de liseré sombre
        a = np.asarray(im, np.float32) / 255
        a[..., :3] *= a[..., 3:]
        w, h = (taille, taille) if isinstance(taille, int) else taille
        c = [np.asarray(Image.fromarray(a[..., k]).resize((w, h), Image.LANCZOS)) for k in range(4)]
        a = np.stack(c, -1).clip(0, 1)
        a[..., :3] = np.where(a[..., 3:] > 1e-3, a[..., :3] / np.maximum(a[..., 3:], 1e-3), 0).clip(0, 1)
        return a
    return np.asarray(im, np.float32) / 255


def image(a):
    a = np.clip(a, 0, 1)
    return Image.fromarray((a * 255 + 0.5).astype(np.uint8), "RGBA" if a.shape[-1] == 4 else "RGB")


def reduire(a, w, h):
    if a.ndim == 2:
        return np.asarray(Image.fromarray(a.astype(np.float32)).resize((w, h), Image.LANCZOS))
    return np.stack([np.asarray(Image.fromarray(a[..., k].astype(np.float32)).resize((w, h), Image.LANCZOS)) for k in range(a.shape[-1])], -1)


def flou(a, r):
    """Flou gaussien (tableau 2D ou images)."""
    if r <= 0:
        return a
    if a.ndim == 3:
        return np.stack([flou(a[..., k], r) for k in range(a.shape[-1])], -1)
    n = int(math.ceil(r * 3))
    x = np.arange(-n, n + 1)
    k = np.exp(-x * x / (2 * r * r))
    k = (k / k.sum()).astype(np.float32)
    p = np.pad(a.astype(np.float32), ((n, n), (n, n)), mode="edge")
    # convolution séparable par sommes décalées (rapide pour des petits rayons)
    o = np.zeros((p.shape[0], a.shape[1]), np.float32)
    for i, w in enumerate(k):
        o += w * p[:, i:i + a.shape[1]]
    q = np.zeros(a.shape, np.float32)
    for i, w in enumerate(k):
        q += w * o[i:i + a.shape[0]]
    return q


def bruit(h, w, ech, graine=0, octaves=4):
    """Bruit doux 0..1 (valeurs interpolées, plusieurs échelles)."""
    r = np.random.RandomState(graine)
    s, a, t = np.zeros((h, w), np.float32), 1.0, 0.0
    for o in range(octaves):
        k = max(1, int(round(ech / 2 ** o)))
        n = int(math.ceil(max(h, w) / k)) + 2
        if n * k > 4 * max(h, w):
            k = max(1, max(h, w) // 2)
            n = 4
        g = r.rand(n, n).astype(np.float32)
        im = np.asarray(Image.fromarray(g).resize((n * k, n * k), Image.BICUBIC))
        s += a * im[:h, :w]
        t += a
        a *= 0.55
    s /= t
    lo, hi = np.percentile(s, 1), np.percentile(s, 99)
    return ((s - lo) / (hi - lo + 1e-6)).clip(0, 1)


def melange(f, a, x, y):
    """Pose l'image détourée a (RGBA) sur f (RGB) à la position (x, y)."""
    h, w = a.shape[:2]
    y0, x0, y1, x1 = max(0, y), max(0, x), min(f.shape[0], y + h), min(f.shape[1], x + w)
    if y1 <= y0 or x1 <= x0:
        return
    s = a[y0 - y:y1 - y, x0 - x:x1 - x]
    al = s[..., 3:]
    if f.shape[-1] == 4:
        d = f[y0:y1, x0:x1]
        oa = al + d[..., 3:] * (1 - al)
        d[..., :3] = np.where(oa > 1e-4, (s[..., :3] * al + d[..., :3] * d[..., 3:] * (1 - al)) / np.maximum(oa, 1e-4), s[..., :3])
        d[..., 3:] = oa
    else:
        f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - al) + s[..., :3] * al


def bouche_bords(a, n=6):
    """Étend la couleur dans les pixels transparents voisins (pas de liseré quand la texture est réduite)."""
    a = a.copy()
    al = (a[..., 3] > 0.02).astype(np.float32)
    c = a[..., :3] * al[..., None]
    for _ in range(n):
        b = flou(al, 1.2)
        d = flou(c, 1.2)
        m = al < 0.5
        k = m & (b > 1e-3)
        c[k] = (d / np.maximum(b[..., None], 1e-3))[k]
        al[k] = 1
    a[..., :3] = np.where(a[..., 3:] > 0.02, a[..., :3], c)
    return a


# ====================================================================== symboles
def vif(c, sat=1.18, contraste=1.10, gain=1.0):
    g = c.mean(-1, keepdims=True)
    c = g + (c - g) * sat
    return ((c - 0.5) * contraste + 0.5).clip(0, 1) * gain


def dilate(al, r):
    """Alpha élargi de r pixels (contour)."""
    return np.clip(flou(al, r * 0.75) * 3.2, 0, 1)


def fond_tuile(n, coul, force=0.42, sombre=(0.050, 0.056, 0.066), cadre=True):
    """Fond d'une case : profondeur sombre, lumière colorée derrière le symbole, fin liseré en creux."""
    y, x = np.mgrid[0:n, 0:n].astype(np.float32) / (n - 1)
    d = np.hypot((x - 0.5) * 1.05, (y - 0.46))
    f = np.array(sombre, np.float32) * (1.35 - 0.85 * y)[..., None]
    f = f + rgb(coul) * (np.exp(-(d / 0.33) ** 2) * force)[..., None]
    f *= (1 - 0.55 * np.clip((np.maximum(np.abs(x - 0.5), np.abs(y - 0.5)) - 0.34) / 0.16, 0, 1) ** 1.6)[..., None]
    if cadre:
        b = n / 192
        e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)) * n
        f[(e < 2.2 * b)] *= 0.25
        haut = (y * n > 2.2 * b) & (y * n < 3.6 * b)
        f[haut] += 0.055
        bas = ((1 - y) * n > 2.2 * b) & ((1 - y) * n < 3.4 * b)
        f[bas] += 0.018
    return f.clip(0, 1)


def tuile(sym, n, coul, force=0.42, ech=0.94, dy=0.0, contour=2.4, ombre=0.75, sat=1.15, contraste=1.08, gain=1.06, sombre=(0.050, 0.056, 0.066), bas=False):
    """Case complète : fond, ombre portée, halo coloré, contour foncé, symbole. `sym` : image détourée (chemin ou tableau).
    bas : le symbole touche le bas de la case (bustes)."""
    k = 2
    N = n * k
    f = fond_tuile(N, coul, force, sombre)
    s = lire(sym) if isinstance(sym, str) else sym
    t = int(round(N * ech))
    s = lire(sym, t) if isinstance(sym, str) else reduire(s, t, t)
    x = (N - t) // 2
    y = N - t if bas else (N - t) // 2 + int(round(dy * N))
    al = np.zeros((N, N), np.float32)
    im = np.zeros((N, N, 4), np.float32)
    melange(im, s, x, y)
    al = im[..., 3]
    b = N / 192
    om = flou(np.roll(al, (int(5 * b), int(2 * b)), (0, 1)), 5 * b)
    f = f * (1 - ombre * om)[..., None]
    f = f + rgb(coul) * (flou(al, 9 * b) * (1 - al) * 0.20)[..., None]
    if contour:
        c = dilate(al, contour * b)
        f = f * (1 - c[..., None] * 0.92)
    f = f * (1 - al[..., None]) + vif(im[..., :3], sat, contraste, gain) * al[..., None]
    if bas:
        e = np.arange(N)[:, None] / N
        f *= 1 - 0.45 * np.clip((e - 0.80) / 0.2, 0, 1)[..., None]
    r = reduire(f.clip(0, 1), n, n)
    return accentue(r, 0.35)


def accentue(a, k=0.4, r=1.0):
    return (a + (a - flou(a, r)) * k).clip(0, 1)


def file(t, w, h, r=0.085):
    """Symbole en mouvement : flou vertical, petite taille."""
    n = t.shape[0]
    p = max(1, int(n * r))
    s = np.zeros_like(t)
    m = 0
    q = np.pad(t, ((p * 3, p * 3), (0, 0), (0, 0)), mode="edge")
    for i in range(-p * 2, p * 2 + 1):
        g = math.exp(-(i / (1.1 * p)) ** 2)
        s += g * q[p * 3 + i:p * 3 + i + n]
        m += g
    return reduire(s / m, w, h).clip(0, 1)


def etiquette(f, texte, y0, y1, coul, fond=0x101216, bord=None, police=OSWALD, marge=0.045, ecart=0):
    """Plaque avec un nom, en bas d'une case (f : image n x n, modifiée)."""
    n = f.shape[0]
    k = 4
    W, H = n * k, int(round((y1 - y0) * n * k))
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    m = int(marge * W)
    r = int(H * 0.24)
    bo = tuple(int(v * 255) for v in rgb(bord if bord is not None else coul))
    d.rounded_rectangle((m, 2, W - m, H - 3), r, fill=(0, 0, 0, 255))
    d.rounded_rectangle((m + k, 2 + k, W - m - k, H - 3 - k), r - k, fill=bo + (255,))
    d.rounded_rectangle((m + 3 * k, 2 + 3 * k, W - m - 3 * k, H - 3 - 3 * k), r - 2 * k, fill=tuple(int(v * 255) for v in rgb(fond)) + (255,))
    t = H * 0.60
    po = ImageFont.truetype(police, int(t / 0.72))
    l = po.getlength(texte)
    mx = W - 2 * m - 12 * k
    if l > mx:
        po = ImageFont.truetype(police, int(t / 0.72 * mx / l))
    d.text((W / 2, H / 2 - k * 0.2), texte, font=po, anchor="mm", fill=tuple(int(v * 255) for v in rgb(coul)) + (255,), stroke_width=k, stroke_fill=(0, 0, 0, 255))
    a = np.asarray(im, np.float32) / 255
    # dégradé clair vers le haut sur la plaque
    g = np.linspace(1.12, 0.86, H)[:, None, None]
    a = np.concatenate([(a[..., :3] * g).clip(0, 1), a[..., 3:]], -1)
    a = reduire(a, n, int(round((y1 - y0) * n))).clip(0, 1)
    melange(f, a, 0, int(round(y0 * n)))
    return f


# ====================================================================== tôles et plaques éclairées
def ciel(e):
    """Reflet d'un atelier éclairé selon la hauteur visée (-1..1) : deux tubes, une ligne d'horizon."""
    xs = (-1.0, -0.45, -0.12, -0.03, 0.02, 0.09, 0.26, 0.36, 0.52, 0.66, 1.0)
    ys = (0.10, 0.20, 0.36, 0.42, 0.78, 0.46, 0.52, 1.35, 1.30, 0.60, 0.85)
    return np.interp(e, xs, ys).astype(np.float32)


class Relief:
    """Petite surface en relief : hauteur, couleur, part de métal, rugosité, lumière propre. Coordonnées en pixels finaux."""

    def __init__(self, w, h, coul=0x808080, metal=0.0, rug=0.4, ss=3):
        self.w, self.h, self.ss = w, h, ss
        W, H = w * ss, h * ss
        self.X, self.Y = np.meshgrid((np.arange(W, dtype=np.float32) + 0.5) / ss, (np.arange(H, dtype=np.float32) + 0.5) / ss)
        self.z = np.zeros((H, W), np.float32)
        self.c = np.broadcast_to(rgb(coul), (H, W, 3)).copy()
        self.m = np.full((H, W), metal, np.float32)
        self.r = np.full((H, W), rug, np.float32)
        self.l = np.zeros((H, W, 3), np.float32)
        self.a = np.ones((H, W), np.float32)

    # ---- formes (distances signées, en pixels)
    def rect(self, x0, y0, x1, y1, r=0.0):
        cx, cy, hx, hy = (x0 + x1) / 2, (y0 + y1) / 2, (x1 - x0) / 2, (y1 - y0) / 2
        qx, qy = np.abs(self.X - cx) - hx + r, np.abs(self.Y - cy) - hy + r
        return np.sqrt(np.maximum(qx, 0) ** 2 + np.maximum(qy, 0) ** 2) + np.minimum(np.maximum(qx, qy), 0) - r

    def rond(self, cx, cy, r):
        return np.hypot(self.X - cx, self.Y - cy) - r

    def trait(self, x0, y0, x1, y1, r):
        dx, dy = x1 - x0, y1 - y0
        t = np.clip(((self.X - x0) * dx + (self.Y - y0) * dy) / (dx * dx + dy * dy + 1e-9), 0, 1)
        return np.hypot(self.X - x0 - dx * t, self.Y - y0 - dy * t) - r

    def polygone(self, pts):
        im = Image.new("L", (self.w * self.ss, self.h * self.ss), 0)
        ImageDraw.Draw(im).polygon([(x * self.ss, y * self.ss) for x, y in pts], fill=255)
        return self.masque(np.asarray(im, np.float32) / 255)

    def masque(self, m):
        from scipy import ndimage
        b = m > 0.5
        return ((ndimage.distance_transform_edt(~b) - ndimage.distance_transform_edt(b)) / self.ss).astype(np.float32)

    def texte(self, t, cx, cy, taille, police=OSWALD, espace=0, ancre="mm"):
        im = Image.new("L", (self.w * self.ss, self.h * self.ss), 0)
        f = ImageFont.truetype(police, int(taille / 0.72 * self.ss))
        d = ImageDraw.Draw(im)
        if not espace:
            d.text((cx * self.ss, cy * self.ss), t, font=f, anchor=ancre, fill=255)
        else:
            l = sum(f.getlength(c) for c in t) + espace * self.ss * (len(t) - 1)
            x = cx * self.ss - l / 2
            for c in t:
                d.text((x, cy * self.ss), c, font=f, anchor="lm", fill=255)
                x += f.getlength(c) + espace * self.ss
        return self.masque(np.asarray(im, np.float32) / 255)

    # ---- matière
    def _k(self, d, doux=0.5):
        return np.clip(0.5 - d / (2 * doux) * 1.0, 0, 1)

    def peint(self, d, coul=None, metal=None, rug=None, lum=None, force=1.0, doux=0.5):
        k = self._k(d, doux) * force
        if coul is not None:
            self.c += (rgb(coul) - self.c) * k[..., None]
        if metal is not None:
            self.m += (metal - self.m) * k
        if rug is not None:
            self.r += (rug - self.r) * k
        if lum is not None:
            self.l += (rgb(lum) - self.l) * k[..., None]
        return self

    def bosse(self, d, h, biseau=2.0, rond=False, **k):
        """Monte (ou creuse si h < 0) la zone d < 0 de h pixels, avec un chanfrein."""
        t = np.clip(-d / biseau, 0, 1)
        t = np.sqrt(np.maximum(0, 1 - (1 - t) ** 2)) if rond else t * t * (3 - 2 * t)
        self.z += h * t
        if k:
            self.peint(d, **k)
        return self

    def rivets(self, pts, r=2.2, h=1.6, **k):
        for x, y in pts:
            d = self.rond(x, y, r)
            self.bosse(self.rond(x, y, r * 1.35), -0.5, 1.0)
            self.bosse(d, h, r, True, **k)
        return self

    def alpha(self, d, doux=0.5):
        self.a = np.minimum(self.a, self._k(d, doux))
        return self

    def grain(self, force=0.03, ech=60, graine=0, relief=0.0):
        b = bruit(self.z.shape[0], self.z.shape[1], ech * self.ss / 3, graine, 5) - 0.5
        self.c *= (1 + 2 * force * b)[..., None]
        if relief:
            self.z += relief * 0.30 * b
        return self

    def rayures(self, n=20, graine=0, force=0.10, longueur=(6, 30)):
        """Quelques rayures fines et claires, dans tous les sens : traces d'usage discrètes."""
        r = np.random.RandomState(graine)
        im = Image.new("L", (self.w * self.ss, self.h * self.ss), 0)
        d = ImageDraw.Draw(im)
        for _ in range(n):
            x, y, a, l = r.uniform(0, self.w), r.uniform(0, self.h), r.uniform(0, math.pi), r.uniform(*longueur)
            d.line([(x * self.ss, y * self.ss), ((x + l * math.cos(a)) * self.ss, (y + l * math.sin(a)) * self.ss)], fill=int(r.uniform(60, 255)), width=1)
        m = np.asarray(im, np.float32) / 255
        self.c += force * m[..., None]
        return self

    def usure(self, force=0.6, coul=0xC9C6BC, seuil=0.55, graine=3):
        """Peinture partie sur les arêtes vives, là où un bruit fin le décide."""
        r = 1.1 * self.ss
        cv = self.z - flou(self.z, r)
        k = np.clip(cv * 2.2 - 0.25, 0, 1) * np.clip((bruit(self.z.shape[0], self.z.shape[1], 9 * self.ss, graine, 4) - seuil) * 6, 0, 1) * force * (1 - self.m)
        self.c += (rgb(coul) - self.c) * k[..., None]
        return self

    def rendre(self, ambiance=0.42, soleil=0.72, creux=0.55, brillant=0.16, rvb=False):
        """Éclaire (lumière en haut à gauche), renvoie (couleur RGBA, lueur RGB) à la taille finale."""
        s = self.ss
        gy, gx = np.gradient(self.z * s)
        n = np.stack([-gx, gy, np.ones_like(gx)], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True)
        L = np.array([-0.42, 0.66, 0.62], np.float32)
        L /= np.linalg.norm(L)
        dif = np.clip((n * L).sum(-1), 0, None) / L[2]
        # creux assombris
        oc = np.clip((flou(self.z, 3.2 * s) - self.z) * 0.16 + (flou(self.z, 9 * s) - self.z) * 0.07, 0, 1) if s else 0
        ao = 1 - creux * np.clip(oc * 2.0, 0, 1)
        # reflet : direction renvoyée par la normale
        e = 2 * n[..., 2] * n[..., 1]
        h, w = self.z.shape
        ond = (bruit(h, w, 0.6 * max(h, w), 77, 2) - 0.5) * 0.16 + (0.5 - self.Y / self.h) * 0.16
        re = ciel(np.clip(e + ond, -1, 1))
        mat = np.clip(self.r, 0, 1)
        re = re * (1 - 0.55 * mat) + 0.55 * mat * (0.45 + 0.35 * dif)
        H = L + np.array([0, 0, 1.0])
        H /= np.linalg.norm(H)
        sp = np.clip((n * H).sum(-1), 0, 1) ** (8 + 90 * (1 - mat) ** 2)
        peinture = self.c * (ambiance + soleil * dif * 0.80)[..., None] + (brillant * (1 - mat) * (re - 0.42))[..., None] + (0.22 * (1 - mat) * sp)[..., None]
        metal = self.c * (re * 1.18)[..., None] + (0.35 * (1 - mat) * sp)[..., None] * (0.5 + 0.5 * self.c)
        c = peinture * (1 - self.m[..., None]) + metal * self.m[..., None]
        c = c * ao[..., None]
        c = c * (1 - self.l.max(-1, keepdims=True) * 0.8) + self.l * 0.9
        c = reduire(np.concatenate([c.clip(0, 1), self.a[..., None]], -1), self.w, self.h).clip(0, 1)
        g = reduire(self.l, self.w, self.h).clip(0, 1)
        return (c[..., :3] if rvb else c), g


LAITON, OR, ACIER, NOIR = 0xEDB94C, 0xFFC23A, 0xC4CAD0, 0x15171A


class Atlas:
    """Grande image où l'on range des tuiles, avec son calque lumineux (à une autre taille si on veut)."""

    def __init__(self, n=1024, h=None):
        self.c = np.zeros((h or n, n, 4), np.float32)
        self.c[..., 3] = 1
        self.g = np.zeros((h or n, n, 3), np.float32)

    def pose(self, r, c, g=None):
        x, y, w, h = r
        if c.shape[1] != w or c.shape[0] != h:
            c = reduire(c, w, h).clip(0, 1)
        if c.shape[-1] == 3:
            c = np.concatenate([c, np.ones((h, w, 1), np.float32)], -1)
        self.c[y:y + h, x:x + w] = c
        if g is not None:
            if g.shape[1] != w or g.shape[0] != h:
                g = reduire(g, w, h).clip(0, 1)
            self.g[y:y + h, x:x + w] = g[..., :3]

    def ecrire(self, base, glow, taille_glow=None):
        im = image(self.c)
        im.save(base, optimize=True)
        g = self.g
        if taille_glow:
            g = reduire(g, *taille_glow)
        image(g.clip(0, 1)).save(glow, optimize=True)
